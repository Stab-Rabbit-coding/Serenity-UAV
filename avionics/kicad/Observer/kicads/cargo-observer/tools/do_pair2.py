"""Ethernet chip-side pair router for the Rev 2 placement (T1/T2 at 180 deg).

Same coupled-pair A* as do_pair.py (w 0.20 / g 0.25 / c 0.20 mm, ETH netclass),
but the pair lands on the transformer from the EAST, heading W on B.Cu, P
(pins 1/3) north = right-hand side.  The goal centre sits SPLIT_X east of the
pad centres so the 45-degree split (lateral 1.045 mm) ends inside the pads.

Keep-outs: the whole line-side territory (x < LINE_X, all layers, over the
jack / CMC / transformer band) so chip-side copper never crosses the
transformer isolation barrier; the In4 +1V2 island on B.Cu; IC bodies on F.Cu.
usage: do_pair2.py BOARD NAME OUT_JSON
"""
import sys, json
sys.path.insert(0, 'tools')
import pcbnew, obst, pair_router as pr, do_pair as dp

SPLIT_X = 1.20          # goal 1.2 mm east of the pad centre: the 1.045 mm 45-deg split ends
                        # inside the pad (pad x +-0.9); leaves room for the via pair east of it
SPLITS = (1.20, 1.50, 1.80, 2.10)
LINE_X = 210.45          # chip pads start at x 210.5 (T centre 206.40 + 5 - 0.9)
dp.KEEPOUT_ALL = [(199.0, 149.5, LINE_X, 182.0)]
# Optional per-run F.Cu reservations, env ETH_RESERVE_F="x0,y0,x1,y1;..." - used to
# keep the U2-U3 corridor below the IN pins free for the OUT-port escapes (the IN
# pairs must drop to In2 above them so the four pairs stay planar).
import os
_RES_F = [tuple(map(float, r.split(','))) for r in os.environ.get('ETH_RESERVE_F', '').split(';') if r.strip()]
_orig_apply = dp.apply_keepouts
def _apply(free, vf):
    _orig_apply(free, vf)
    fi = dp.LAYERS.index('F.Cu')
    for (x0_, y0_, x1_, y1_) in _RES_F:
        r0 = max(0, int((y0_ - obst.Y0) / dp.GRID)); r1 = int((y1_ - obst.Y0) / dp.GRID) + 1
        c0 = max(0, int((x0_ - obst.X0) / dp.GRID)); c1 = int((x1_ - obst.X0) / dp.GRID) + 1
        free[fi][r0:r1, c0:c1] = False
dp.apply_keepouts = _apply

def build(board, name, out_json, min_run=4):
    b = pcbnew.LoadBoard(board)
    Pn, Nn, tref, tp, tn = dp.PAIRS[name]
    up, un = dp.u2_pad_for(b, Pn), dp.u2_pad_for(b, Nn)
    (upx, upy), (unx, uny) = dp.mmxy(up), dp.mmxy(un)
    TP, TN = dp.pad_of(b, tref, tp), dp.pad_of(b, tref, tn)
    (tpx, tpy), (tnx, tny) = dp.mmxy(TP), dp.mmxy(TN)
    assert TP.GetNetname() == Pn and TN.GetNetname() == Nn
    assert tpy < tny and abs(tpx - tnx) < 1e-3 and upy < uny
    cy = (upy + uny) / 2
    sx = upx - 0.50 - 0.45
    gy = (tpy + tny) / 2
    gx = tpx + SPLIT_X
    free, vf, soft, vs = dp.masks(b, {Pn, Nn}, start=(sx, cy))
    # The pair's OWN transformer pads are invisible to masks() (own nets excluded),
    # so an N via or conductor could land on the P pad (seen on IN_RX, 2026-12-27).
    # The 45-deg split onto the pads is emitted separately, so the routed centreline
    # never needs them: paint both pads (inflated like any obstacle) into B.Cu + vias.
    import numpy as np
    from PIL import Image, ImageDraw
    infl = pcbnew.FromMM(dp.W + dp.G / 2 + dp.C + 0.04)
    for pad in (TP, TN):
        ps = pcbnew.SHAPE_POLY_SET()
        pad.TransformShapeToPolygon(ps, pcbnew.B_Cu, infl, pcbnew.FromMM(0.005), pcbnew.ERROR_OUTSIDE)
        img = Image.new('1', (free[0].shape[1], free[0].shape[0]), 0); d = ImageDraw.Draw(img)
        for i in range(ps.OutlineCount()):
            o = ps.Outline(i)
            pts = [((pcbnew.ToMM(o.CPoint(j).x) - obst.X0) / dp.GRID, (pcbnew.ToMM(o.CPoint(j).y) - obst.Y0) / dp.GRID)
                   for j in range(o.PointCount())]
            if len(pts) >= 3: d.polygon(pts, fill=1)
        a = np.array(img, dtype=bool)
        free[dp.LAYERS.index('B.Cu')] &= ~a; vf &= ~a
    # re-open the goal approach strip (it lies east of LINE_X, so only the pads'
    # own keep-off could close it - those are own-net and already excluded)
    # several landing offsets: the 45-deg split arms open away from the centreline,
    # so a longer offset can straddle an obstacle sitting between the two pads
    goals = [(tpx + sx_, gy, 'B.Cu', 4, +1) for sx_ in SPLITS]
    path, n = pr.route_cpp(free, vf, soft, (sx, cy), goals, dp.GRID, obst.X0, obst.Y0, dp.LAYERS,
                           start_layer='F.Cu', start_dir=4, start_side=+1, min_run=min_run, start_run=min_run, viasoft=vs,
                           viasoft_cost=60.0,
                           window=(LINE_X - 0.5, min(cy, gy) - 8, sx + 2, max(cy, gy) + 8))
    print(name, 'expanded', n, 'found' if path else 'NO PATH')
    if not path:
        return None
    json.dump({'name': name, 'P': Pn, 'N': Nn, 'path': path, 'approach': 'W',
               'u2': [[upx, upy], [unx, uny]], 't': [[tpx, tpy], [tnx, tny]],
               'start': [sx, cy]}, open(out_json, 'w'))
    return path

if __name__ == '__main__':
    build(sys.argv[1], sys.argv[2], sys.argv[3])
