"""Generic coupled-pair router (same A* core as do_pair.py / do_pair2.py) for
pairs whose ends are arbitrary pad pairs, e.g. the MIPI CSI-2 lanes.

Each end is (Ppad, Npad, layer, heading, offset): the pair centreline starts
(or ends) 'offset' mm from the pad-pair midpoint along 'heading' (start: the
escape direction; goal: the arrival direction), and the P/N side is derived
from the pad positions.  The emitter joins pads to the conductors with
straight fan-in stubs ('approach': 'GEN').

Pair geometry: FINE netclass diff pair 0.20 / 0.25 mm (= ETH), so do_pair's
W/G/C and masks are reused; extra all-layer keep-outs come from KEEPOUT.
usage (library): build(board, job, out_json) -> path or None
"""
import sys, json, math
sys.path.insert(0, 'tools')
import pcbnew, obst, pair_router as pr, do_pair as dp

def pad_xy(b, ref, num):
    p = dp.pad_of(b, ref, num)
    return (pcbnew.ToMM(p.GetPosition().x), pcbnew.ToMM(p.GetPosition().y)), p.GetNetname()

def _side(P, N, d):
    nx, ny = pr.right_of(d)
    mx, my = (P[0] + N[0]) / 2, (P[1] + N[1]) / 2
    return +1 if (P[0] - mx) * nx + (P[1] - my) * ny > 0 else -1

def _endpoint(P, N, d, off, start):
    dx, dy = pr.DIRS[d]; n = math.hypot(dx, dy); dx, dy = dx / n, dy / n
    mx, my = (P[0] + N[0]) / 2, (P[1] + N[1]) / 2
    # start: move out along the escape heading; goal: back off against the arrival heading
    s = 1 if start else -1
    return mx + s * dx * off, my + s * dy * off

def _paint_lines(free, lines, infl, keep_xy, keep_r):
    """Block the cells within 'infl' of an already-routed segment of this same
    pair (own-net copper is otherwise invisible to the router, so a branch could
    lay its P conductor across the trunk's N), except within keep_r of keep_xy."""
    from PIL import Image, ImageDraw
    import numpy as np
    G = dp.GRID; H_, W_ = free[0].shape
    for i, L in enumerate(dp.LAYERS):
        img = Image.new('1', (W_, H_), 0); d = ImageDraw.Draw(img)
        for k in ('P', 'N'):
            for LL, pts in lines[k]:
                if LL != L: continue
                q = [((x - obst.X0) / G, (y - obst.Y0) / G) for x, y in pts]
                d.line(q, fill=1, width=max(1, int(round(2 * infl / G))))
                for x, y in q:
                    r = infl / G; d.ellipse((x - r, y - r, x + r, y + r), fill=1)
        a = np.array(img, dtype=bool)
        yy, xx = np.mgrid[0:H_, 0:W_]
        for (kx, ky) in keep_xy:
            a &= ((xx * G + obst.X0 - kx) ** 2 + (yy * G + obst.Y0 - ky) ** 2) > keep_r ** 2
        free[i] &= ~a

def build(board, job, out_json, keepout=(), window_pad=6.0, min_run=4):
    b = pcbnew.LoadBoard(board)
    if 'branch_of' in job:     # T-branch from the trunk's first via pair
        return _build_branch(b, board, job, out_json, keepout, window_pad, min_run)
    (sP, nP), (sN, nN) = pad_xy(b, *job['start'][0]), pad_xy(b, *job['start'][1])
    Pn, Nn = job['P'], job['N']
    assert nP == Pn and nN == Nn, (nP, nN)
    sL, sd, soff = job['start'][2:]
    sx, sy = _endpoint(sP, sN, sd, soff, True)
    sside = _side(sP, sN, sd)
    goals = []; gpads = None
    for g in job['goals']:
        (gP, a), (gN, c) = pad_xy(b, *g[0]), pad_xy(b, *g[1])
        assert a == Pn and c == Nn
        gL, gd, goff = g[2:]
        gx, gy = _endpoint(gP, gN, gd, goff, False)
        goals.append((gx, gy, gL, gd, _side(gP, gN, gd))); gpads = gpads or {}
        gpads[(round(gx, 3), round(gy, 3))] = (gP, gN)
    saved = dp.KEEPOUT_ALL, dp.KEEPOUT_B
    dp.KEEPOUT_ALL = list(keepout); dp.KEEPOUT_B = []
    try:
        free, vf, soft, vs = dp.masks(b, {Pn, Nn})
    finally:
        dp.KEEPOUT_ALL, dp.KEEPOUT_B = saved
    xs = [sx] + [g[0] for g in goals]; ys = [sy] + [g[1] for g in goals]
    win = (min(xs) - window_pad, min(ys) - window_pad, max(xs) + window_pad, max(ys) + window_pad)
    path, n = pr.route_cpp(free, vf, soft, (sx, sy), goals, dp.GRID, obst.X0, obst.Y0, dp.LAYERS,
                           start_layer=sL, start_dir=sd, start_side=sside, min_run=min_run,
                           viasoft=vs, viasoft_cost=60.0, window=win)
    print(job['name'], 'expanded', n, 'found' if path else 'NO PATH')
    if not path:
        return None
    end = path[-1]
    best = min(gpads, key=lambda k: math.hypot(k[0] - end[0], k[1] - end[1]))
    gP, gN = gpads[best]
    json.dump({'name': job['name'], 'P': Pn, 'N': Nn, 'path': path, 'approach': 'GEN',
               'sp': [list(sP), list(sN)], 'gp': [list(gP), list(gN)]}, open(out_json, 'w'))
    return path


def _build_branch(b, board, job, out_json, keepout, window_pad, min_run):
    import emit_pair as ep
    T = json.load(open(job['branch_of']))
    lines, vias = ep.build_lines(T)
    assert len(vias) >= 2, 'trunk has no via pair to branch from'
    pv, nv = vias[0][1], vias[1][1]
    # trunk centreline node at its first via pair: arrival heading + layers on each side
    k = next(i for i in range(1, len(T['path'])) if T['path'][i][2] != T['path'][i - 1][2])
    cx, cy, Lafter, dafter, _s, _v = T['path'][k]
    Lbefore, dbefore = T['path'][k - 1][2], T['path'][k - 1][3]
    Pn, Nn = job['P'], job['N']
    goals = []; gpads = {}
    for g in job['goals']:
        (gP, a), (gN, c) = pad_xy(b, *g[0]), pad_xy(b, *g[1])
        gL, gd, goff = g[2:]
        gx, gy = _endpoint(gP, gN, gd, goff, False)
        goals.append((gx, gy, gL, gd, _side(gP, gN, gd))); gpads[(round(gx, 3), round(gy, 3))] = (gP, gN)
    saved = dp.KEEPOUT_ALL, dp.KEEPOUT_B
    dp.KEEPOUT_ALL = list(keepout); dp.KEEPOUT_B = []
    try:
        free, vf, soft, vs = dp.masks(b, {Pn, Nn})
    finally:
        dp.KEEPOUT_ALL, dp.KEEPOUT_B = saved
    infl = dp.W + dp.G / 2 + dp.C + 0.04
    _paint_lines(free, lines, infl + 0.225, [(cx, cy)], 0.9)
    # no new via pair next to the trunk's own (hole_to_hole 2026-12-27 Rev U4): the
    # branch must leave on its start layer, so ban vias within 1.2 mm of the node
    import numpy as _np
    _rr, _cc = _np.ogrid[:vf.shape[0], :vf.shape[1]]
    _r0 = (cy - obst.Y0) / dp.GRID; _c0 = (cx - obst.X0) / dp.GRID
    vf &= ~(((_rr - _r0) ** 2 + (_cc - _c0) ** 2) <= (1.2 / dp.GRID) ** 2)
    best = None
    for L in dp.LAYERS:            # branch leaves on a layer the trunk does not use at that via pair
        if L in (Lbefore, Lafter): continue
        for d0 in (dbefore, (dbefore + 4) % 8):
            side = _side(pv, nv, d0)
            xs = [cx] + [g[0] for g in goals]; ys = [cy] + [g[1] for g in goals]
            win = (min(xs) - window_pad, min(ys) - window_pad, max(xs) + window_pad, max(ys) + window_pad)
            path, n = pr.route_cpp(free, vf, soft, (cx, cy), goals, dp.GRID, obst.X0, obst.Y0, dp.LAYERS,
                                   start_layer=L, start_dir=d0, start_side=side, min_run=min_run,
                                   viasoft=vs, viasoft_cost=60.0, window=win)
            print(job['name'], L, pr.NAMES[d0], 'expanded', n, 'found' if path else 'NO PATH')
            if path and (best is None or len(path) < len(best)):
                best = path
    if not best:
        return None
    end = best[-1]
    kk = min(gpads, key=lambda q: math.hypot(q[0] - end[0], q[1] - end[1]))
    json.dump({'name': job['name'], 'P': Pn, 'N': Nn, 'path': best, 'approach': 'GEN',
               'sp': [list(pv), list(nv)], 'gp': [list(gpads[kk][0]), list(gpads[kk][1])]}, open(out_json, 'w'))
    return best
