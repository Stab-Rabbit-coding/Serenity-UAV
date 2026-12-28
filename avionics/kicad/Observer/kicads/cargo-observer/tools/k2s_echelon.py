"""Rev U4c K2S RGMII echelon fan-out (2026-12-27).

U2 (KSZ9477, F.Cu) south pins 48-54 sit over U_SOM's A column (B.Cu, 0.5 mm pitch).
Each K2S net gets: F.Cu stub from its U2 pad down to a via placed ON its own A-pad
row, then a straight inner-layer run east to its A-side via (pre_odd.py).  With one
via per 0.5 mm row, a run never passes another via closer than 0.5 mm
(0.5 - 0.25 via r - 0.075 half-track = 0.175 >= 0.15 FINE clearance).
D0 and the six S2K nets are left to the router.  ISO_GND_485 / ISO_3V3_485 F.Cu
copper in the stub window is ripped first and re-routed afterwards.
Text-level writes (KiCad 9.0.2 PCB_VIA.SetWidth is a no-op).  usage: BOARD

Written by Claude Opus 5.5 (AI), 2026-12-27, for the cargo Observer Rev U4 routing.  MIT license.
"""
import sys, re, uuid


def _m(pat, txt):
    """re.search that fails loudly instead of returning None (mypy union-attr)."""
    m = re.search(pat, txt)
    if m is None:
        raise ValueError(f'pattern {pat!r} not found')
    return m
B = sys.argv[1]; s = open(B).read()
nid = {m.group(2): m.group(1) for m in re.finditer(r'\(net (\d+) "([^"]*)"\)', s)}
# rip ISO copper in the window
out, last, n = [], 0, 0
for m in re.finditer(r'\n\t\((segment|via)\n(.*?)\n\t\)', s, re.S):
    body = m.group(2); nn = _m(r'\(net (\d+)', body).group(1)
    pts = [(float(a), float(b)) for a, b in re.findall(r'\((?:start|end|at) ([\d.]+) ([\d.]+)', body)]
    if nn in (nid['ISO_GND_485'], nid['ISO_3V3_485']) and any(232.5 <= x <= 236.8 and 163.3 <= y <= 167.0 for x, y in pts):
        out.append(s[last:m.start() + 1]); last = m.end(); n += 1
out.append(s[last:]); s = ''.join(out)
print('ripped ISO items', n)
Y0 = 162.005
# net: (pin x, via (x, y), inner layer, A-side via x)
JOBS = {'RGMII_K2S_D1': (236.145, (236.145, 163.105), 'In3.Cu', 243.3),
        'RGMII_K2S_D2': (235.745, (235.45, 163.605), 'In3.Cu', 242.0),
        'RGMII_K2S_D3': (235.345, (234.6, 164.105), 'In3.Cu', 243.3),
        'RGMII_K2S_CTL': (234.145, (233.9, 164.0), 'In2.Cu', 242.0),
        'RGMII_K2S_C': (233.745, (233.0, 165.105), 'In3.Cu', 242.65)}
# inner-layer polylines that are not a straight run along the via's own row:
#  CTL: its via sits above C_ADM2 (pads y 164.57..165.19) and U6 pad 13 (top y 165.75),
#       so it drops on In2 to its row y 165.605 west of everything else;
#  C:   jogs 0.5 mm north round the U_SOM GND via at (238.252, 165.105).
PATHS = {'RGMII_K2S_CTL': [(233.9, 164.0), (233.9, 165.0), (234.505, 165.605), (242.0, 165.605)],
         'RGMII_K2S_C': [(233.0, 165.105), (237.4, 165.105), (237.9, 164.605), (238.6, 164.605),
                         (239.1, 165.105), (242.65, 165.105)]}
def seg(a, b_, L, n, w=0.15):
    return (f'\t(segment\n\t\t(start {a[0]:.4f} {a[1]:.4f})\n\t\t(end {b_[0]:.4f} {b_[1]:.4f})\n\t\t(width {w})\n'
            f'\t\t(layer "{L}")\n\t\t(net {n})\n\t\t(uuid "{uuid.uuid4()}")\n\t)\n')
def via(p, n):
    return (f'\t(via\n\t\t(at {p[0]:.4f} {p[1]:.4f})\n\t\t(size 0.5)\n\t\t(drill 0.3)\n\t\t(layers "F.Cu" "B.Cu")\n'
            f'\t\t(net {n})\n\t\t(uuid "{uuid.uuid4()}")\n\t)\n')
add = ''
for net, (px, (vx, vy), L, ax) in JOBS.items():
    net_id = nid[net]
    knee = (px, 162.7)
    add += seg((px, Y0), knee, 'F.Cu', net_id) + seg(knee, (vx, vy), 'F.Cu', net_id) + via((vx, vy), net_id)
    pl = PATHS.get(net, [(vx, vy), (ax, vy)])
    for a, b_ in zip(pl, pl[1:]):
        add += seg(a, b_, L, n)
k = s.find('\n\t(via\n') + 1
open(B, 'w').write(s[:k] + add + s[k:]); print('echelon written')
