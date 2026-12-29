"""Per-layer obstacle raster for scripted routing (KiCad 9.0.2 pcbnew SWIG).

For each copper layer, every copper item NOT on an excluded net is turned into
its KiCad polygon, inflated by (clearance + extra), and painted into a boolean
grid. A path through False cells is then DRC-clean for a conductor whose
half-width is 'extra' - clearance below is the per-item max(clearance) as KiCad
resolves it (we use a conservative constant). Zones on plane layers are skipped
(we never route on In1/In4); outer/inner signal layers carry no pours here.
"""
import pcbnew, numpy as np
from PIL import Image, ImageDraw
RES = 0.025  # mm per pixel
# Grid covers the Rev U4 tabbed outline: x 200-250, y 120-188 (tab y 120-130).
X0, Y0, W, H = 199.95, 129.95, 50.1, 58.1
NX, NY = int(W/RES)+1, int(H/RES)+1
SIG = {'F.Cu': pcbnew.F_Cu, 'In2.Cu': pcbnew.In2_Cu, 'In3.Cu': pcbnew.In3_Cu, 'B.Cu': pcbnew.B_Cu}

def px(x, y):
    return ((x - X0)/RES, (y - Y0)/RES)

def paint(draw, poly):
    for i in range(poly.OutlineCount()):
        o = poly.Outline(i)
        pts = [px(pcbnew.ToMM(o.CPoint(j).x), pcbnew.ToMM(o.CPoint(j).y)) for j in range(o.PointCount())]
        if len(pts) >= 3:
            draw.polygon(pts, fill=1)

_EDGE: dict = {}  # (board id, edge px) -> off-board mask


def edge_mask(b, e_px):
    """True outside the real Edge.Cuts outline, grown inward by e_px pixels.

    The board is no longer rectangular (Rev U4 top tab), so a frame-border band
    is not enough: the off-board corners beside the tab must be blocked too.
    Outside = complement of the filled outline; the inward band is drawn as
    thick lines along every outline edge (width 2*e_px), which matches a
    morphological erosion to within one pixel at the corners."""
    key = (id(b), e_px)
    if key in _EDGE:
        return _EDGE[key]
    ps = pcbnew.SHAPE_POLY_SET()
    b.GetBoardPolygonOutlines(ps)
    img = Image.new('1', (NX, NY), 1); d = ImageDraw.Draw(img)
    for i in range(ps.OutlineCount()):
        o = ps.Outline(i)
        pts = [px(pcbnew.ToMM(o.CPoint(j).x), pcbnew.ToMM(o.CPoint(j).y)) for j in range(o.PointCount())]
        d.polygon(pts, fill=0)
        for j in range(len(pts)):
            d.line([pts[j], pts[(j + 1) % len(pts)]], fill=1, width=2 * e_px + 1)
    m = np.array(img, dtype=bool)
    m[:e_px, :] = m[-e_px:, :] = True; m[:, :e_px] = m[:, -e_px:] = True
    _EDGE[key] = m
    return m


def build(b, exclude_nets, inflate_mm, layers=SIG, edge_mm=0.5, track_ok=None, pads=True, edge=True):
    """exclude_nets: names whose copper is NOT an obstacle (the nets being routed).
    track_ok(net)->bool: when given, only tracks/vias with track_ok(net) True are painted.
    pads=False skips pads (used to paint soft, rippable copper alone)."""
    out = {}
    infl = pcbnew.FromMM(inflate_mm)
    err = pcbnew.FromMM(0.005)
    for lname, lid in layers.items():
        img = Image.new('1', (NX, NY), 0); d = ImageDraw.Draw(img)
        for f in (b.GetFootprints() if pads else []):
            for p in f.Pads():
                if p.GetNetname() in exclude_nets: continue
                if not p.IsOnLayer(lid) and not p.HasHole(): continue
                ps = pcbnew.SHAPE_POLY_SET()
                if p.IsOnLayer(lid):
                    p.TransformShapeToPolygon(ps, lid, infl, err, pcbnew.ERROR_OUTSIDE)
                    paint(d, ps)
                if p.HasHole():  # drilled hole blocks every layer
                    ps2 = pcbnew.SHAPE_POLY_SET()
                    p.TransformHoleToPolygon(ps2, infl + pcbnew.FromMM(0.05), err, pcbnew.ERROR_OUTSIDE)
                    paint(d, ps2)
        for t in b.GetTracks():
            if t.GetNetname() in exclude_nets: continue
            if track_ok is not None and not track_ok(t.GetNetname()): continue
            if t.Type() == pcbnew.PCB_VIA_T or t.IsOnLayer(lid):
                ps = pcbnew.SHAPE_POLY_SET()
                # vias: always the full F.Cu annulus - vias with unused inner pads removed
                # return an EMPTY shape on inner layers, but DRC still sees the barrel
                L = pcbnew.F_Cu if t.Type() == pcbnew.PCB_VIA_T else lid
                t.TransformShapeToPolygon(ps, L, infl, err, pcbnew.ERROR_OUTSIDE)
                paint(d, ps)
        a = np.array(img, dtype=bool)
        e = int(np.ceil((edge_mm + inflate_mm - 0.2) / RES))  # inflate already holds clearance
        e = max(e, int(np.ceil((edge_mm + inflate_mm)/RES)))
        if edge:
            a |= edge_mask(b, e)
        out[lname] = a
    return out
