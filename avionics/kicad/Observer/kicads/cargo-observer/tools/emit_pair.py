"""Turn a routed pair centreline (path_*.json from do_pair.py) into copper.

P/N conductors are miter offsets of the centreline at +/- D.  At the via pair
the conductors jog from pitch 2D (0.45 mm) out to the via pitch 2*VIA_HALF
(0.8 mm) with 45-degree jogs, symmetric on P and N so the jogs add no skew.
Transformer end: the pair splits at 45 degrees to the two THT pins (2.54 mm
pitch); U2 end: 0.4 mm pin pitch -> 0.45 mm pair pitch with a 0.025 mm jog.

Returns per-line lengths so skew can be tuned (tune_pair.py).
"""
import sys, json, math
sys.path.insert(0, 'tools')
import pcbnew
import pair_router as pr

D = 0.225
VH = 0.4
JOG = VH - D           # 0.175 mm, 45-degree jog length on each axis


def unit(d):
    dx, dy = pr.DIRS[d]
    n = math.hypot(dx, dy)
    return dx / n, dy / n


def legs(path):
    """split path into per-layer legs: [(layer, side, [nodes...]), ...]"""
    out = []
    cur = None
    for nd in path:
        x, y, L, d, s, isvia = nd
        if cur is None or L != cur[0]:
            if cur is not None:
                out.append(cur)
            cur = (L, s, [])
        cur[2].append(nd)
    out.append(cur)
    return out


def build_lines(J):
    path = [tuple(p) for p in J['path']]
    lg = legs(path)
    lines = {'P': [], 'N': []}       # list of (layer, [pts])
    vias = []
    for i, (L, side, nodes) in enumerate(lg):
        simp = pr.simplify(nodes)
        pts = [(n[0], n[1]) for n in simp]
        # drop duplicate consecutive points
        q = [pts[0]]
        for p in pts[1:]:
            if math.hypot(p[0] - q[-1][0], p[1] - q[-1][1]) > 1e-6:
                q.append(p)
        pts = q
        Pl = pr.offset_polyline(pts, D * side)
        Nl = pr.offset_polyline(pts, -D * side)
        din = simp[-1][3]
        dfirst = simp[0][3] if i == 0 else nodes[0][3]
        if i > 0:               # leg starts at the PREVIOUS leg's via pair (read before
                                # this leg appends its own end pair - multi-via fix)
            ux, uy = unit(nodes[0][3])
            pv = vias[-2][1]; nv = vias[-1][1]
            Pl[0] = (Pl[0][0] + ux * JOG, Pl[0][1] + uy * JOG); Pl.insert(0, pv)
            Nl[0] = (Nl[0][0] + ux * JOG, Nl[0][1] + uy * JOG); Nl.insert(0, nv)
        if i < len(lg) - 1:     # leg ends at via pair
            ux, uy = unit(din)
            nx, ny = pr.right_of(din)
            cxv, cyv = pts[-1]
            pv = (cxv + nx * VH * side, cyv + ny * VH * side)
            nv = (cxv - nx * VH * side, cyv - ny * VH * side)
            Pl[-1] = (Pl[-1][0] - ux * JOG, Pl[-1][1] - uy * JOG); Pl.append(pv)
            Nl[-1] = (Nl[-1][0] - ux * JOG, Nl[-1][1] - uy * JOG); Nl.append(nv)
            vias.append(('P', pv)); vias.append(('N', nv))
        lines['P'].append((L, Pl)); lines['N'].append((L, Nl))
    if J.get('approach') == 'GEN':
        # generic endpoints (do_pair_gen.py): straight fan-in from each start pad
        # centre to its conductor's first point, and from the last point to each
        # goal pad centre
        for k, pad in (('P', J['sp'][0]), ('N', J['sp'][1])):
            L, pl = lines[k][0]; lines[k][0] = (L, [tuple(pad)] + pl)
        for k, pad in (('P', J['gp'][0]), ('N', J['gp'][1])):
            L, pl = lines[k][-1]; lines[k][-1] = (L, pl + [tuple(pad)])
        return lines, vias
    # U2 fan-in (first leg, F.Cu)
    (upx, upy), (unx, uny) = J['u2']
    sx, cy = J['start']
    for k, (px, py) in (('P', (upx, upy)), ('N', (unx, uny))):
        L, pl = lines[k][0]
        first = pl[0]
        stub = [(px, py), (sx + abs(first[1] - py), py), first]
        lines[k][0] = (L, stub + pl[1:])
    # transformer split (last leg)
    (tpx, tpy), (tnx, tny) = J['t']
    for k, (px, py) in (('P', (tpx, tpy)), ('N', (tnx, tny))):
        L, pl = lines[k][-1]
        ex, ey = pl[-1]
        if J.get('approach') == 'W':
            # horizontal approach (Rev 2 placement, T at 180 deg): 45-deg split in y,
            # then straight west onto the pad centre
            dyp = py - ey
            lines[k][-1] = (L, pl + [(ex - abs(dyp), py), (px, py)])
        else:
            dxs = px - ex
            dy = math.copysign(abs(dxs), py - ey)
            lines[k][-1] = (L, pl + [(px, ey + dy), (px, py)])
    return lines, vias


def length(lines_k):
    return sum(pr.plen(pts) for _, pts in lines_k)


def emit(board, J, lines, vias, width=0.20, out=None):
    b = pcbnew.LoadBoard(board)
    nets = {'P': b.FindNet(J['P']), 'N': b.FindNet(J['N'])}
    LID = {'F.Cu': pcbnew.F_Cu, 'In2.Cu': pcbnew.In2_Cu, 'In3.Cu': pcbnew.In3_Cu, 'B.Cu': pcbnew.B_Cu}
    V = lambda x, y: pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y))
    for k in ('P', 'N'):
        for L, pts in lines[k]:
            for a, c in zip(pts, pts[1:]):
                if math.hypot(c[0] - a[0], c[1] - a[1]) < 1e-4:
                    continue
                t = pcbnew.PCB_TRACK(b)
                t.SetStart(V(*a)); t.SetEnd(V(*c)); t.SetWidth(pcbnew.FromMM(width))
                t.SetLayer(LID[L]); t.SetNet(nets[k]); b.Add(t)
    for k, (x, y) in vias:
        v = pcbnew.PCB_VIA(b)
        v.SetPosition(V(x, y)); v.SetDrill(pcbnew.FromMM(0.3)); v.SetWidth(pcbnew.FromMM(0.5), pcbnew.F_Cu)
        v.SetViaType(pcbnew.VIATYPE_THROUGH); v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
        v.SetNet(nets[k]); b.Add(v)
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    pcbnew.SaveBoard(out or board, b)
    # KiCad 9.0.2 SWIG: PCB_VIA.SetWidth() does not take -> vias saved with size ~0.
    # Patch the saved text so every such via is 0.5 mm.
    import re
    fn = out or board
    t = open(fn).read()
    t = re.sub(r'(\(via\s*\n\s*\(at [^)]*\)\s*\n\s*)\(size ([0-9.e-]+)\)',
               lambda m: m.group(1) + ('(size 0.5)' if float(m.group(2)) < 0.1 else f'(size {m.group(2)})'), t)
    open(fn, 'w').write(t)
    # refill planes after the size patch (the first fill cleared around a size-~0 via)
    b2 = pcbnew.LoadBoard(fn); pcbnew.ZONE_FILLER(b2).Fill(b2.Zones()); pcbnew.SaveBoard(fn, b2)


if __name__ == '__main__':
    J = json.load(open(sys.argv[2]))
    lines, vias = build_lines(J)
    lp, ln = length(lines['P']), length(lines['N'])
    print(f"{J['name']}: P {lp:.3f} mm  N {ln:.3f} mm  skew {lp-ln:+.3f} mm  vias {len(vias)}")
    if len(sys.argv) > 3 and sys.argv[3] == 'write':
        emit(sys.argv[1], J, lines, vias)
        print('written')
