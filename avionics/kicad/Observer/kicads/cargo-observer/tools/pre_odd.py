"""Rev U4c: pre-place the staggered B.Cu fan-out for the odd U_SOM A-column K2S pads
(A22 D1 y163.1, A20 D3 y164.1, A18 C y165.1): 0.15 mm stub east from the pad to a
via at x 243.3, one column outboard of the even pads' x 242.0 vias, so the router
cannot seal the odd rows.  Text-level (PCB_VIA.SetWidth is a no-op in 9.0.2).
usage: pre_odd.py BOARD

Written by Claude Opus 5.5 (AI), 2026-12-27, for the cargo Observer Rev U4 routing.  MIT license.
"""
import sys, re, uuid
B = sys.argv[1]; s = open(B).read()
nid = {m.group(2): m.group(1) for m in re.finditer(r'\(net (\d+) "([^"]*)"\)', s)}
add = ''
# C's via sits at x 242.65: x 243.3 would land on R_FB1B pad 2 (R_FB1B moved +0.25 mm east)
for net, y, vx in (('RGMII_K2S_D1', 163.105, 243.3), ('RGMII_K2S_D3', 164.105, 243.3), ('RGMII_K2S_C', 165.105, 242.65),
                    # even rows on the inner x 242.0 column (A23 D0, A21 D2, A17 CTL)
                    ('RGMII_K2S_D0', 162.605, 242.0), ('RGMII_K2S_D2', 163.605, 242.0), ('RGMII_K2S_CTL', 165.605, 242.0)):
    n = nid[net]
    add += (f'\t(segment\n\t\t(start 241.088 {y})\n\t\t(end {vx} {y})\n\t\t(width 0.15)\n\t\t(layer "B.Cu")\n'
            f'\t\t(net {n})\n\t\t(uuid "{uuid.uuid4()}")\n\t)\n'
            f'\t(via\n\t\t(at {vx} {y})\n\t\t(size 0.5)\n\t\t(drill 0.3)\n\t\t(layers "F.Cu" "B.Cu")\n'
            f'\t\t(net {n})\n\t\t(uuid "{uuid.uuid4()}")\n\t)\n')
k = s.find('\n\t(via\n') + 1
open(B, 'w').write(s[:k] + add + s[k:]); print('placed 6 stubs + vias')
