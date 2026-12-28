"""Rev U4c S2K RGMII fan-out (2026-12-27).

The six S2K pads on U_SOM's A column (B.Cu, x 241.088, rows 158.605..161.605) lie
UNDER U2 (KSZ9477, F.Cu).  South of U2's pin row the K2S In3 rows (k2s_echelon.py)
leave no via room, so the S2K pins exit NORTH from their inner pad ends (y 161.505)
into the clear ring between the pins and U2's exposed pad, drop through a via on
(or beside) their own A-pad row, run straight east on In3 to an A-side via, and
reach the A pad on a short B.Cu stub.  A-side vias are staggered on two columns
(x 242.6: rows 161.605/160.605/159.105, x 243.3: 161.105/160.105/158.605), 0.5 mm
row pitch, so every run clears every other via by 0.5 - 0.25 - 0.075 = 0.175 mm
(FINE 0.15).  S2K_D0 is U2 pin 65 on the east column: F.Cu stub straight to its
A-side via.  Text-level writes (PCB_VIA.SetWidth is a no-op in 9.0.2).  usage: BOARD

Written by Claude Opus 5.5 (AI), 2026-12-27, for the cargo Observer Rev U4 routing.  MIT license.
"""
import sys, re, uuid
B = sys.argv[1]; s = open(B).read()
nid = {m.group(2): m.group(1) for m in re.finditer(r'\(net (\d+) "([^"]*)"\)', s)}
YI = 161.505            # inner end of U2 south-row pads (centre 162.005, length 1.0)
AX = 241.088            # U_SOM A-column pad centre
# net: (pin x, pin-side via, In3 polyline from that via to the A-side via)
JOBS = {
    'RGMII_S2K_C':   (237.345, (236.95, 160.95), [(236.95, 160.95), (237.605, 161.605), (242.6, 161.605)]),
    'RGMII_S2K_CTL': (237.745, (237.745, 160.95), [(237.745, 160.95), (237.9, 161.105), (243.3, 161.105)]),
    'RGMII_S2K_D1':  (240.145, (240.6, 160.105), [(240.6, 160.105), (243.3, 160.105)]),
    'RGMII_S2K_D2':  (239.745, (240.0, 159.105), [(240.0, 159.105), (242.6, 159.105)]),
    'RGMII_S2K_D3':  (239.345, (239.4, 158.605), [(239.4, 158.605), (243.3, 158.605)]),
}
def seg(a, b_, L, n, w=0.15):
    return (f'\t(segment\n\t\t(start {a[0]:.4f} {a[1]:.4f})\n\t\t(end {b_[0]:.4f} {b_[1]:.4f})\n\t\t(width {w})\n'
            f'\t\t(layer "{L}")\n\t\t(net {n})\n\t\t(uuid "{uuid.uuid4()}")\n\t)\n')
def via(p, n):
    return (f'\t(via\n\t\t(at {p[0]:.4f} {p[1]:.4f})\n\t\t(size 0.5)\n\t\t(drill 0.3)\n\t\t(layers "F.Cu" "B.Cu")\n'
            f'\t\t(net {n})\n\t\t(uuid "{uuid.uuid4()}")\n\t)\n')
# 2026-12-27 trial: the pin-side vias inside U2's ring land on U_SOM's B-column pads
# (x 238.42..239.78) - the B/A inter-column channel is 0.6 mm, too narrow for a via.
# So only the A-side half is fixed here (staggered vias + B.Cu stubs); the router
# connects each U2 pin to its A-side via (A_ONLY = True).
A_ONLY = True
add = ''
for net, (px, pv, pl) in JOBS.items():
    n = nid[net]; av = pl[-1]
    if not A_ONLY:
        add += seg((px, 162.005), (px, YI - 0.2), 'F.Cu', n) + seg((px, YI - 0.2), pv, 'F.Cu', n) + via(pv, n)
        for a, b_ in zip(pl, pl[1:]):
            add += seg(a, b_, 'In3.Cu', n)
    add += via(av, n) + seg((AX, av[1]), av, 'B.Cu', n)
# S2K_D0: U2 pin 65 (east column, 241.645 160.505) -> A-side via (242.6, 160.605) -> A27
n = nid['RGMII_S2K_D0']
add += seg((241.645, 160.505), (242.5, 160.505), 'F.Cu', n) + seg((242.5, 160.505), (242.6, 160.605), 'F.Cu', n)
add += via((242.6, 160.605), n) + seg((AX, 160.605), (242.6, 160.605), 'B.Cu', n)
k = s.find('\n\t(via\n') + 1
open(B, 'w').write(s[:k] + add + s[k:]); print('S2K fan-out written')
