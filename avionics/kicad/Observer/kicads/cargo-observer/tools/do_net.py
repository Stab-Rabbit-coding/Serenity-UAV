import re
"""Single-net connector built on tools/net_astar (C++).

connect(board, net, starts, goals=None, plane_layer=None, ...)
  starts / goals : lists of (x_mm, y_mm, layer_name)
  plane_layer    : 'In1.Cu' / 'In4.Cu' - finish by dropping a via inside the
                   net's own filled zone on that layer (eroded so the via pad
                   sits wholly inside the fill).
Writes the tracks/vias into the board (in place), refills zones, returns info.
Track geometry: 45-degree grid at GRID, min straight run between bends.
"""
import sys, os, json, math, subprocess, tempfile, shutil
sys.path.insert(0, 'tools')
import numpy as np, pcbnew
from PIL import Image, ImageDraw
import obst

GRID = 0.05
SIGL = ['F.Cu', 'In2.Cu', 'In3.Cu', 'B.Cu']
LID = {'F.Cu': pcbnew.F_Cu, 'In1.Cu': pcbnew.In1_Cu, 'In2.Cu': pcbnew.In2_Cu, 'In3.Cu': pcbnew.In3_Cu,
       'In4.Cu': pcbnew.In4_Cu, 'B.Cu': pcbnew.B_Cu}
VIA_D, VIA_DR = 0.5, 0.3


def plane_mask(b, net, layer, erode_mm):
    img = Image.new('1', (obst.NX, obst.NY), 0); d = ImageDraw.Draw(img)
    for z in b.Zones():
        if z.GetNetname() != net or not z.IsOnLayer(LID[layer]) or z.GetIsRuleArea():
            continue
        fp = z.GetFilledPolysList(LID[layer])
        for i in range(fp.OutlineCount()):
            o = fp.Outline(i)
            d.polygon([obst.px(pcbnew.ToMM(o.CPoint(j).x), pcbnew.ToMM(o.CPoint(j).y)) for j in range(o.PointCount())], fill=1)
            for h in range(fp.HoleCount(i)):
                hh = fp.Hole(i, h)
                d.polygon([obst.px(pcbnew.ToMM(hh.CPoint(j).x), pcbnew.ToMM(hh.CPoint(j).y)) for j in range(hh.PointCount())], fill=0)
    a = np.array(img, dtype=bool)
    k = int(math.ceil(erode_mm / obst.RES))
    e = a.copy()
    for dy in range(-k, k + 1):
        for dx in range(-k, k + 1):
            if dx * dx + dy * dy <= k * k:
                e &= np.roll(np.roll(a, dy, 0), dx, 1)
    return e


def connect(board, net, starts, goals=None, plane_layer=None, width=0.3, clear=0.2,
            layers=SIGL, soft_nets=frozenset(), soft_cost=4.0, via_cost=30.0, min_run=3,
            window=None, write=True, extra_block=None, layer_cost=None, prefix=None, via_span=None):
    """prefix: [(layer, [pts])] fixed escape stubs written as-is (router starts at their ends).
    via_span: None for through vias, or (top, bottom) layer names for blind vias
              (Rev U4e, owner decision 2026-12-28): the via mask then covers only
              the layers the via drills through, and vias are written blind.
              Pass layers inside the span only (e.g. ['F.Cu', 'In2.Cu']).
    """
    b = pcbnew.LoadBoard(board)
    step = int(round(GRID / obst.RES))
    lay = {k: LID[k] for k in layers}
    hard = lambda n: n not in soft_nets
    softf = lambda n: n in soft_nets
    cl = obst.build(b, {net}, width / 2 + clear + 0.04, lay, track_ok=hard)
    scl = obst.build(b, {net}, width / 2 + clear + 0.04, lay, track_ok=softf, pads=False, edge=False)
    if via_span:
        _ord = ['F.Cu', 'In1.Cu', 'In2.Cu', 'In3.Cu', 'In4.Cu', 'B.Cu']
        _i, _j = sorted((_ord.index(via_span[0]), _ord.index(via_span[1])))
        vl = {k: LID[k] for k in _ord[_i:_j + 1] if k in SIGL}
    else:
        vl = {k: LID[k] for k in SIGL}
    vi = obst.build(b, {net}, VIA_D / 2 + clear + 0.03, vl, track_ok=hard)
    free = [~cl[k][::step, ::step] for k in layers]
    soft = [np.where(scl[k][::step, ::step], soft_cost, 0.0).astype(np.float32) for k in layers]
    if layer_cost:
        for i, k in enumerate(layers):
            soft[i] += layer_cost.get(k, 0.0)
    vf = np.ones_like(free[0])
    for k in vl:
        vf &= ~vi[k][::step, ::step]
    # No via-in-pad: block vias over the routed net's OWN SMD pads too (the
    # obstacle build excludes own-net copper).  Via-in-pad needs filled/capped
    # vias, which is not part of the JLCPCB/PCBWay common standard build.
    own = Image.new('1', (obst.NX, obst.NY), 0); od = ImageDraw.Draw(own)
    for fp_ in b.GetFootprints():
        for pd in fp_.Pads():
            if pd.GetNetname() != net or pd.GetAttribute() != pcbnew.PAD_ATTRIB_SMD:
                continue
            ps = pcbnew.SHAPE_POLY_SET()
            pd.TransformShapeToPolygon(ps, pd.GetPrincipalLayer(), pcbnew.FromMM(VIA_D / 2 + 0.05),
                                       pcbnew.FromMM(0.005), pcbnew.ERROR_OUTSIDE)
            obst.paint(od, ps)
    vf &= ~np.array(own, dtype=bool)[::step, ::step]
    # vias must also respect other nets' plane fills? (planes are refilled around new vias - OK)
    if extra_block:
        for (x0_, y0_, x1_, y1_, lname) in extra_block:
            r0 = max(0, int((y0_ - obst.Y0) / GRID)); r1 = int((y1_ - obst.Y0) / GRID) + 1
            c0 = max(0, int((x0_ - obst.X0) / GRID)); c1 = int((x1_ - obst.X0) / GRID) + 1
            for i, k in enumerate(layers):
                if lname in (None, k):
                    free[i][r0:r1, c0:c1] = False
            if lname is None:
                vf[r0:r1, c0:c1] = False
    pg = np.zeros_like(vf)
    if plane_layer:
        pm = plane_mask(b, net, plane_layer, VIA_D / 2 + 0.05)
        pg = pm[::step, ::step]
    NY, NX = vf.shape
    cell = lambda x, y: (int(round((y - obst.Y0) / GRID)), int(round((x - obst.X0) / GRID)))
    # crop to window
    if window is None:
        pts = [(s[0], s[1]) for s in starts] + [(g[0], g[1]) for g in (goals or [])]
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        m = 6.0
        window = (min(xs) - m, min(ys) - m, max(xs) + m, max(ys) + m)
    c0_ = max(0, int((window[0] - obst.X0) / GRID)); r0_ = max(0, int((window[1] - obst.Y0) / GRID))
    c1_ = min(NX - 1, int((window[2] - obst.X0) / GRID)); r1_ = min(NY - 1, int((window[3] - obst.Y0) / GRID))
    sl = (slice(r0_, r1_ + 1), slice(c0_, c1_ + 1))
    tmp = tempfile.mkdtemp(prefix='net_', dir='.')
    fn = []
    for i in range(len(layers)):
        a = os.path.join(tmp, f'f{i}.u8'); s_ = os.path.join(tmp, f's{i}.f32')
        # open the start/goal cells (inside own pads, possibly under the mask edge)
        fr_ = free[i][sl].copy()
        for (x, y, L) in list(starts) + list(goals or []):
            if L == layers[i]:
                r, c = cell(x, y); r -= r0_; c -= c0_
                if 0 <= r < fr_.shape[0] and 0 <= c < fr_.shape[1]:
                    fr_[r, c] = True
        fr_.astype(np.uint8).tofile(a); soft[i][sl].astype(np.float32).tofile(s_); fn.append((a, s_))
    for nm, arr in (('vf', vf), ('vs', np.zeros_like(vf)), ('pg', pg)):
        arr[sl].astype(np.uint8).tofile(os.path.join(tmp, nm + '.u8'))
    lines = [f'{c1_ - c0_ + 1} {r1_ - r0_ + 1} {len(layers)}'] + [f'{a} {s_}' for a, s_ in fn]
    lines.append(' '.join(os.path.join(tmp, nm + '.u8') for nm in ('vf', 'vs', 'pg')))
    lines.append(str(len(starts)))
    for (x, y, L) in starts:
        r, c = cell(x, y); lines.append(f'{r - r0_} {c - c0_} {layers.index(L)}')
    lines.append(f'{via_cost} 0 2.0 {min_run} {via_cost}')
    gl = goals or []
    lines.append(str(len(gl)))
    for (x, y, L) in gl:
        r, c = cell(x, y); lines.append(f'{r - r0_} {c - c0_} {layers.index(L)}')
    lines.append('300000000')
    pfile = os.path.join(tmp, 'p.txt'); open(pfile, 'w').write('\n'.join(lines) + '\n')
    of = os.path.join(tmp, 'o.txt')
    res = subprocess.run(['tools/net_astar', pfile, of], check=False)
    if res.returncode != 0 or not os.path.exists(of):
        # Router crashed or found nothing to write (e.g. a start cell outside the
        # window): treat as "no path" so callers fall through to the next try.
        shutil.rmtree(tmp, ignore_errors=True)
        return None
    rows = [r for r in open(of).read().split('\n') if r.strip()]
    n, planedrop = map(int, rows[0].split())
    shutil.rmtree(tmp)
    if len(rows) < 2:
        return None
    nodes = []
    for ln in rows[1:]:
        r, c, L, d = map(int, ln.split())
        nodes.append((obst.X0 + (c + c0_) * GRID, obst.Y0 + (r + r0_) * GRID, layers[L]))
    # simplify into segments per layer; vias where layer changes
    segs, vias = [], []
    cur = [nodes[0]]
    for nd in nodes[1:]:
        if nd[2] != cur[-1][2]:
            vias.append((nd[0], nd[1])); segs.append(cur); cur = [nd]
        else:
            cur.append(nd)
    segs.append(cur)
    if planedrop:
        vias.append((nodes[-1][0], nodes[-1][1]))
    # de-duplicate vias (a layer change and a plane drop can coincide)
    vv = []
    for v in vias:
        if all(math.hypot(v[0] - w[0], v[1] - w[1]) > 0.01 for w in vv):
            vv.append(v)
    vias = vv
    def simp(pts):
        out = [pts[0]]
        for i in range(1, len(pts) - 1):
            a, b_, c = pts[i - 1], pts[i], pts[i + 1]
            if abs((b_[0] - a[0]) * (c[1] - b_[1]) - (b_[1] - a[1]) * (c[0] - b_[0])) > 1e-9:
                out.append(b_)
        out.append(pts[-1]); return out
    tracks = []
    for sgm in segs:
        L = sgm[0][2]
        pts = simp([(p[0], p[1]) for p in sgm])
        tracks.append((L, pts))
    # exact stubs to the start/goal anchor points
    sx, sy, sL = min(starts, key=lambda s: math.hypot(s[0] - nodes[0][0], s[1] - nodes[0][1]))
    tracks[0] = (tracks[0][0], [(sx, sy)] + tracks[0][1])
    if goals and not planedrop:
        gx, gy, gL = min(goals, key=lambda g: math.hypot(g[0] - nodes[-1][0], g[1] - nodes[-1][1]))
        tracks[-1] = (tracks[-1][0], tracks[-1][1] + [(gx, gy)])
    if prefix:
        tracks = list(prefix) + tracks
    length = sum(math.hypot(b_[0] - a[0], b_[1] - a[1]) for _, p in tracks for a, b_ in zip(p, p[1:]))
    info = {'net': net, 'expanded': n, 'plane_drop': bool(planedrop), 'vias': len(vias), 'length': round(length, 3), 'tracks': tracks, 'via_xy': vias}
    if write:
        nt = b.FindNet(net)
        V = lambda x, y: pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y))
        for L, pts in tracks:
            for a, c in zip(pts, pts[1:]):
                if math.hypot(c[0] - a[0], c[1] - a[1]) < 1e-4:
                    continue
                t = pcbnew.PCB_TRACK(b); t.SetStart(V(*a)); t.SetEnd(V(*c)); t.SetWidth(pcbnew.FromMM(width))
                t.SetLayer(LID[L]); t.SetNet(nt); b.Add(t)
        for x, y in vias:
            v = pcbnew.PCB_VIA(b); v.SetPosition(V(x, y)); v.SetDrill(pcbnew.FromMM(VIA_DR))
            if via_span:
                v.SetViaType(pcbnew.VIATYPE_BLIND_BURIED); v.SetLayerPair(LID[via_span[0]], LID[via_span[1]])
            else:
                v.SetViaType(pcbnew.VIATYPE_THROUGH); v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
            for _L in (pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.In3_Cu, pcbnew.In4_Cu, pcbnew.B_Cu):
                v.SetWidth(pcbnew.FromMM(VIA_D), _L)  # KiCad 9 padstack: set every layer
            if not via_span:
                v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
            v.SetNet(nt); b.Add(v)
        pcbnew.ZONE_FILLER(b).Fill(b.Zones())
        pcbnew.SaveBoard(board, b)
        # KiCad 9.0.2 SWIG: PCB_VIA.SetWidth() is a no-op -> vias saved with size ~0 (observed 0 and 0.000002).
        # Patch the saved text: every size-0 via becomes VIA_D.
        _t = open(board).read()
        _t = re.sub(r'(\(via(?: blind| buried)?\s*\n\s*\(at [^)]*\)\s*\n\s*)\(size ([0-9.e-]+)\)', lambda m: m.group(1) + (f'(size {VIA_D})' if float(m.group(2)) < 0.1 else f'(size {m.group(2)})'), _t)
        open(board, 'w').write(_t)
        # refill planes AFTER the size patch: the first fill cut clearance around a
        # size-~0 via, leaving In1/In4 copper inside the real 0.5 mm via's clearance
        b2 = pcbnew.LoadBoard(board); pcbnew.ZONE_FILLER(b2).Fill(b2.Zones()); pcbnew.SaveBoard(board, b2)
    return info
