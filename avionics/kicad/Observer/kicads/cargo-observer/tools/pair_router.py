"""Coupled differential-pair centreline router on a 45-degree grid.

Method (scripted equivalent of KiCad's interactive diff-pair router):
  * The pair is routed as ONE centreline.  The obstacle raster for each layer is
    inflated by  w + g/2 + clearance (+ grid margin), so any centreline cell that
    is free guarantees both offset conductors keep >= clearance to foreign copper.
  * Moves are the 8 compass directions only (0/45/90/135 deg geometry), with a
    minimum straight run between bends so the offset lines never form acute
    miters (a 45-degree miter grows the outer line by d/cos(22.5) - d ~ 0.08 d).
  * One optional layer change is modelled as a VIA PAIR placed perpendicular to
    the arriving direction.  Leaving the via pair in the reverse half-plane
    flips which conductor is on the right-hand side - the classic "polarity
    swap at a layer transition"; this lets the pair meet pads whose P/N order is
    mirrored relative to the start without crossing the conductors.
  * A soft cost near foreign copper pushes the pair toward >= 3W spacing
    (crosstalk guideline, kicad-highspeed pack section 4).

State = (row, col, layer, side, dir, run).  side = +1 when P is on the
right-hand side of the direction of travel (screen coords, y down).
"""
import heapq, math
import numpy as np

DIRS = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]  # (dx,dy), y down
NAMES = ['E', 'SE', 'S', 'SW', 'W', 'NW', 'N', 'NE']


def right_of(d):
    dx, dy = DIRS[d]
    n = math.hypot(dx, dy)
    return (-dy / n, dx / n)


def route(free, viafree, soft, start, goals, res, x0, y0, layers, *,
          start_layer, start_dir, start_side, via_half=0.4, via_cost=60.0,
          turn_cost=3.0, min_run=6, max_vias=1, window=None, max_expand=6_000_000, viasoft=None, viasoft_cost=400.0):
    """free[L], viafree, soft[L]: bool/float grids indexed [row, col].
    start=(x,y) mm; goals = list of (x, y, layer or None, dir, side).
    Returns list of nodes [(x, y, layer, dir, side, is_via)] or None."""
    NY, NX = viafree.shape
    def cell(x, y):
        return (int(round((y - y0) / res)), int(round((x - x0) / res)))
    def xy(r, c):
        return (x0 + c * res, y0 + r * res)
    r0, c0 = cell(*start)
    L0 = layers.index(start_layer)
    goalset = {}
    for gx, gy, gl, gd, gs in goals:
        gr, gc = cell(gx, gy)
        for li, ln in enumerate(layers):
            if gl is None or gl == ln:
                goalset[(gr, gc, li, gs, gd)] = True
    gcells = [cell(g[0], g[1]) for g in goals]
    def h(r, c):
        return min(math.hypot(r - gr, c - gc) for gr, gc in gcells)
    if window:
        wx0, wy0, wx1, wy1 = window
        rmin, cmin = cell(wx0, wy0); rmax, cmax = cell(wx1, wy1)
    else:
        rmin, cmin, rmax, cmax = 0, 0, NY - 1, NX - 1
    vh = via_half / res
    s0 = (r0, c0, L0, start_side, start_dir, min_run, 0)
    g = {s0: 0.0}
    parent = {s0: None}
    pq = [(h(r0, c0), 0.0, s0)]
    n = 0
    while pq:
        f, gc_, s = heapq.heappop(pq)
        if gc_ > g.get(s, 1e18) + 1e-9:
            continue
        r, c, L, sd, d, run, nv = s
        if (r, c, L, sd, d) in goalset:
            out = []
            while s is not None:
                rr, cc, LL, ss, dd, _, nvv = s
                p = parent[s]
                isvia = p is not None and p[2] != LL
                x, y = xy(rr, cc)
                out.append((x, y, layers[LL], dd, ss, isvia))
                s = p
            return out[::-1], n
        n += 1
        if n > max_expand:
            return None, n
        # moves
        for dd, tc in ((d, 0.0), ((d + 1) % 8, turn_cost), ((d - 1) % 8, turn_cost)):
            if dd != d and run < min_run:
                continue
            dx, dy = DIRS[dd]
            rr, cc = r + dy, c + dx
            if not (rmin <= rr <= rmax and cmin <= cc <= cmax):
                continue
            if not free[L][rr, cc]:
                continue
            step = math.hypot(dx, dy)
            ng = gc_ + step * (1.0 + soft[L][rr, cc]) + tc
            ns = (rr, cc, L, sd, dd, min(run + 1, min_run) if dd == d else 1, nv)
            if ng < g.get(ns, 1e18):
                g[ns] = ng; parent[ns] = s
                heapq.heappush(pq, (ng + h(rr, cc), ng, ns))
        # via pair (layer change) - only after a full straight run
        if nv < max_vias and run >= min_run:
            nx_, ny_ = right_of(d)
            ra, ca = int(round(r + ny_ * vh)), int(round(c + nx_ * vh))
            rb, cb = int(round(r - ny_ * vh)), int(round(c - nx_ * vh))
            if 0 <= ra < NY and 0 <= rb < NY and 0 <= ca < NX and 0 <= cb < NX and viafree[ra, ca] and viafree[rb, cb]:
                for L2 in range(len(layers)):
                    if L2 == L or not free[L2][r, c]:
                        continue
                    for k in (0, 1, -1, 4, 3, 5):
                        d2 = (d + k) % 8
                        s2 = -sd if k in (3, 4, 5) else sd
                        ns = (r, c, L2, s2, d2, 0, nv + 1)
                        ng = gc_ + via_cost + (viasoft_cost if viasoft is not None and (viasoft[ra, ca] or viasoft[rb, cb]) else 0.0)
                        if ng < g.get(ns, 1e18):
                            g[ns] = ng; parent[ns] = s
                            heapq.heappush(pq, (ng + h(r, c), ng, ns))
    return None, n


def simplify(nodes):
    """Collapse grid nodes to corner vertices; keep via nodes."""
    out = [nodes[0]]
    for i in range(1, len(nodes) - 1):
        a, b, c = nodes[i - 1], nodes[i], nodes[i + 1]
        if b[5] or c[5] or b[3] != c[3] or b[2] != c[2]:
            out.append(b)
    out.append(nodes[-1])
    return out


def offset_polyline(pts, d):
    """Offset a polyline (list of (x,y)) to the RIGHT by d (y-down screen coords)
    with miter joins.  Negative d offsets left."""
    res = []
    segs = []
    for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
        L = math.hypot(xb - xa, yb - ya)
        ux, uy = (xb - xa) / L, (yb - ya) / L
        nx, ny = -uy, ux
        segs.append(((xa + nx * d, ya + ny * d), (xb + nx * d, yb + ny * d), (ux, uy)))
    res.append(segs[0][0])
    for (a0, a1, ua), (b0, b1, ub) in zip(segs, segs[1:]):
        cr = ua[0] * ub[1] - ua[1] * ub[0]
        if abs(cr) < 1e-9:
            res.append(a1); continue
        # intersect line a0 + t ua with b0 + s ub
        t = ((b0[0] - a0[0]) * ub[1] - (b0[1] - a0[1]) * ub[0]) / cr
        res.append((a0[0] + ua[0] * t, a0[1] + ua[1] * t))
    res.append(segs[-1][1])
    return res


def plen(pts):
    return sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:]))


def route_cpp(free, viafree, soft, start, goals, res, x0, y0, layers, *,
              start_layer, start_dir, start_side, via_half=0.4, via_cost=60.0,
              turn_cost=3.0, min_run=6, window=None, max_expand=400_000_000, start_run=0,
              viasoft=None, viasoft_cost=400.0, tag='pa'):
    """Same contract as route(), executed by tools/pair_astar (C++)."""
    import os, subprocess, tempfile
    if window:   # crop every grid to the window so the C++ state space stays small
        NYf, NXf = viafree.shape
        c0_ = max(0, int((window[0] - x0) / res)); r0_ = max(0, int((window[1] - y0) / res))
        c1_ = min(NXf - 1, int((window[2] - x0) / res)); r1_ = min(NYf - 1, int((window[3] - y0) / res))
        sl = (slice(r0_, r1_ + 1), slice(c0_, c1_ + 1))
        free = [f[sl] for f in free]; soft = [s[sl] for s in soft]; viafree = viafree[sl]
        viasoft = viasoft[sl] if viasoft is not None else None
        x0 = x0 + c0_ * res; y0 = y0 + r0_ * res
        window = None
    NY, NX = viafree.shape
    tmp = tempfile.mkdtemp(prefix=tag + '_', dir='.')
    def cell(x, y):
        return (int(round((y - y0) / res)), int(round((x - x0) / res)))
    fn = []
    for i in range(len(layers)):
        a = os.path.join(tmp, f'free{i}.u8'); b_ = os.path.join(tmp, f'soft{i}.f32')
        free[i].astype(np.uint8).tofile(a); soft[i].astype(np.float32).tofile(b_); fn.append((a, b_))
    vfn = os.path.join(tmp, 'vf.u8'); vsn = os.path.join(tmp, 'vs.u8')
    viafree.astype(np.uint8).tofile(vfn)
    (viasoft if viasoft is not None else np.zeros_like(viafree)).astype(np.uint8).tofile(vsn)
    r0, c0 = cell(*start)
    if window:
        (rmin, cmin), (rmax, cmax) = cell(window[0], window[1]), cell(window[2], window[3])
    else:
        rmin, cmin, rmax, cmax = 0, 0, NY - 1, NX - 1
    lines = [f'{NX} {NY} {len(layers)}'] + [f'{a} {b_}' for a, b_ in fn] + [f'{vfn} {vsn}',
             f'{r0} {c0} {layers.index(start_layer)} {start_side} {start_dir}',
             f'{via_half / res} {via_cost} {viasoft_cost} {turn_cost} {min_run} {len(goals)}']
    for gx, gy, gl, gd, gs in goals:
        gr, gc = cell(gx, gy)
        lines.append(f'{gr} {gc} {-1 if gl is None else layers.index(gl)} {gd} {gs}')
    lines.append(f'{rmin} {cmin} {rmax} {cmax}'); lines.append(str(max_expand)); lines.append(str(start_run))
    pfile = os.path.join(tmp, 'params.txt'); open(pfile, 'w').write('\n'.join(lines) + '\n')
    ofile = os.path.join(tmp, 'path.txt')
    subprocess.run(['tools/pair_astar', pfile, ofile], check=False)
    rows = open(ofile).read().split('\n')
    n = int(rows[0]); out = []
    prevL = None
    for ln in rows[1:]:
        if not ln.strip():
            continue
        r, c, L, s, d = map(int, ln.split())
        x, y = x0 + c * res, y0 + r * res
        out.append((x, y, layers[L], d, s, prevL is not None and L != prevL)); prevL = L
    import shutil; shutil.rmtree(tmp)
    return (out if out else None), n
