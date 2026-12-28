"""Rev U4c: hand fan-out for RGMII_S2K_C and RGMII_S2K_CTL inside U2's pin ring
(2026-12-27).  The router placed the other S2K pin vias at x 237.6..238.0 west of
U_SOM's B column; CTL never found room, so C's via moves 0.6 mm west to make it.
  C:   F stub pin 57 -> via (237.0, 160.95); In2 45-deg to its A row y 161.605 -> A via (242.6, 161.605)
  CTL: F stub pin 58 -> via (237.7, 160.95); In3 to its A row y 161.105 -> A via (243.3, 161.105)
C's diagonal clears the CTL via by 0.495 - 0.25 - 0.075 = 0.17 mm.  CTL's A-side via and B.Cu
stub already exist (s2k_echelon.py, A_ONLY); C's are re-written here.  usage: BOARD

Written by Claude Opus 5.5 (AI), 2026-12-27, for the cargo Observer Rev U4 routing.  MIT license.
"""
import sys, re, uuid
B = sys.argv[1]; s = open(B).read()
nid = {m.group(2): m.group(1) for m in re.finditer(r'\(net (\d+) "([^"]*)"\)', s)}
def seg(a, b_, L, n, w=0.15):
    return (f'\t(segment\n\t\t(start {a[0]:.4f} {a[1]:.4f})\n\t\t(end {b_[0]:.4f} {b_[1]:.4f})\n\t\t(width {w})\n'
            f'\t\t(layer "{L}")\n\t\t(net {n})\n\t\t(uuid "{uuid.uuid4()}")\n\t)\n')
def via(p, n):
    return (f'\t(via\n\t\t(at {p[0]:.4f} {p[1]:.4f})\n\t\t(size 0.5)\n\t\t(drill 0.3)\n\t\t(layers "F.Cu" "B.Cu")\n'
            f'\t\t(net {n})\n\t\t(uuid "{uuid.uuid4()}")\n\t)\n')
add = ''
for net, px, v, L, pl in (('RGMII_S2K_C', 237.345, (237.0, 160.95), 'In2.Cu',
                           [(237.0, 160.95), (237.655, 161.605), (242.6, 161.605)]),
                          ('RGMII_S2K_CTL', 237.745, (237.7, 160.95), 'In3.Cu',
                           [(237.7, 160.95), (237.855, 161.105), (243.3, 161.105)])):
    n = nid[net]
    add += seg((px, 162.005), (px, 161.305), 'F.Cu', n) + seg((px, 161.305), v, 'F.Cu', n) + via(v, n)
    for a, b_ in zip(pl, pl[1:]):
        add += seg(a, b_, L, n)
    if net == 'RGMII_S2K_C':   # ripping C for this re-route also removed its A-side via + stub
        add += via(pl[-1], n) + seg((241.088, pl[-1][1]), pl[-1], 'B.Cu', n)
k = s.find('\n\t(via\n') + 1
open(B, 'w').write(s[:k] + add + s[k:]); print('C + CTL written')
