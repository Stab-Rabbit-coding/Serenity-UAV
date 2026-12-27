"""Re-place the Ethernet chain (owner request 2026-12-27):
T1/T2 (749010012A, B.Cu) at 180 deg -> chip side (pins 1-4) east toward U2,
line side (pins 5-8) west under the jacks.  CMCs on F.Cu in the free bands beside
each jack (see moves).  B.Cu test points / R_485TERM displaced out of the transformer
bodies to the nearest free B.Cu spot.  All ETH_* copper is removed for reroute."""
import sys, pcbnew, numpy as np
sys.path.insert(0, 'tools'); import obst, crtyd
CY = crtyd.boxes(sys.argv[1])
B = sys.argv[1]
b = pcbnew.LoadBoard(B); F = pcbnew.FromMM; mm = pcbnew.ToMM
V = lambda x, y: pcbnew.VECTOR2I(F(float(x)), F(float(y)))
# x = 206.40: T courtyard (+-6.0) ends at 212.40 = U_SOM courtyard edge (zero margin) (the SoM
# module hangs under the board there); line pads (x-5.9) sit exactly 0.50 mm from the Edge.Cuts line at x 200.00.
# South transformer (T2 after the N/S swap) courtyard ends y 173.2 < J_RS485_IN courtyard 173.25.
# Owner decision 2026-12-27: swap the IN/OUT chains north<->south so KSZ9477
# port 1 (pins 1-5, north) feeds the NORTH transformer and port 2 (pins 12-16)
# the SOUTH one - the chip-side pairs no longer have to cross in front of U2.
# J_ETH_IN + T1_D* take the J_ETH_OUT / T2_D* slots and vice versa.
SWAP = [('J_ETH_IN', 'J_ETH_OUT'), ('T1_D1', 'T2_D1'), ('T1_D1N', 'T2_D1N'),
        ('T1_D2', 'T2_D2'), ('T1_D2N', 'T2_D2N')]
_pos = {r: (b.FindFootprintByReference(r).GetPosition(), b.FindFootprintByReference(r).GetOrientationDegrees())
        for pr_ in SWAP for r in pr_}
for a_, c_ in SWAP:
    for src, dst in ((a_, c_), (c_, a_)):
        f = b.FindFootprintByReference(dst); f.SetPosition(_pos[src][0]); f.SetOrientationDegrees(_pos[src][1])
moves = {'T1': (206.40, 159.6, 180), 'T2': (206.40, 168.7, 180),
         # CMCs (SRF2012, F.Cu) at 90 deg (2.94 x 1.88 mm courtyard) in the free
         # F.Cu bands beside each jack, all west of x 208.5 so the line side keeps
         # ~2 mm from the transformers' chip-side pads (x >= 210.5, B.Cu).
         # Jack rows run RXN/RXP (north) then TXN/TXP (south) in both jacks:
         #   north jack (IN):  RX CMC above it (y 150.6..153.16), TX CMC in the middle band
         #   south jack (OUT): RX CMC in the middle band (y 163.85..167.66), TX CMC below it
         'T1_CMC2': (205.0, 151.9, 90), 'T1_CMC1': (204.0, 165.75, 90),
         'T2_CMC2': (207.0, 165.75, 90), 'T2_CMC1': (205.0, 179.55, 90)}
for r, (x, y, o) in moves.items():
    f = b.FindFootprintByReference(r); f.SetPosition(V(x, y)); f.SetOrientationDegrees(o)
# remove all Ethernet copper
dead = [t for t in b.GetTracks() if t.GetNetname().startswith('ETH_')]
for t in dead: b.Remove(t)
print('removed ETH items', len(dead))
# displace B.Cu parts inside the transformer keep-box
box = (200.3, 155.0, 212.5, 173.3)   # union of the new T1/T2 courtyards (T at y 159.6 / 168.7)
for r in ('T1', 'T2'):
    sd, *_ = CY[r]; xx, yy, _o = moves[r]; CY[r] = (sd, xx - 6.0, yy - 4.5, xx + 6.0, yy + 4.5)
inside = lambda x, y: box[0] <= x <= box[2] and box[1] <= y <= box[3]
for f in list(b.GetFootprints()):
    if f.GetLayer() != pcbnew.B_Cu or f.GetReference() in ('T1', 'T2'): continue
    x, y = mm(f.GetPosition().x), mm(f.GetPosition().y)
    if not inside(x, y): continue
    nets = {p.GetNetname() for p in f.Pads()}
    # free-spot search on B.Cu: grid of candidates, outside box, not over any other copper (+0.3)
    obs: np.ndarray = obst.build(b, set(), 0.3, {'B.Cu': pcbnew.B_Cu})['B.Cu']
    fb = f.GetBoundingBox(False, False); hw, hh = mm(fb.GetWidth()) / 2, mm(fb.GetHeight()) / 2
    best = None
    for dx in np.arange(-14, 14.01, 0.25):
        for dy in np.arange(-14, 14.01, 0.25):
            nx, ny = x + dx, y + dy
            if inside(nx, ny) or nx - hw < 200.6 or ny - hh < 130.6 or ny + hh > 187.4: continue
            c0 = int((nx - hw - obst.X0) / obst.RES); c1 = int((nx + hw - obst.X0) / obst.RES)
            r0 = int((ny - hh - obst.Y0) / obst.RES); r1 = int((ny + hh - obst.Y0) / obst.RES)
            if c0 < 0 or r0 < 0 or r1 >= obs.shape[0] or c1 >= obs.shape[1]: continue
            # own-net copper is allowed under the part (it reconnects)
            if obs[r0:r1 + 1, c0:c1 + 1].any(): continue
            me = CY.get(f.GetReference())
            if me:   # courtyard must not overlap another B-side courtyard
                ox, oy = nx - x, ny - y
                m0, m1, m2, m3 = me[1] + ox, me[2] + oy, me[3] + ox, me[4] + oy
                if any(v[0] == 'B' and k != f.GetReference() and m0 < v[3] and m2 > v[1] and m1 < v[4] and m3 > v[2]
                       for k, v in CY.items()): continue
            d = dx * dx + dy * dy
            if best is None or d < best[0]: best = (d, nx, ny)
    if best is None: print('NO SPOT for', f.GetReference()); continue
    f.SetPosition(V(best[1], best[2]))
    if me: CY[f.GetReference()] = (me[0], me[1] + best[1] - x, me[2] + best[2] - y, me[3] + best[1] - x, me[4] + best[2] - y)
    print('moved', f.GetReference(), nets, (round(x, 2), round(y, 2)), '->', (round(best[1], 2), round(best[2], 2)))
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(B, b)
