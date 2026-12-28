"""pin_escape.py [RADIUS_MM] -- free trapped pins, then reroute (cargo Observer Rev U4 tab).

Diagnosis (2026-12-28): many "no path" signal opens are pins walled in on their
own layer by a neighbouring net's track (e.g. TPM_SPI_MISO running along U3's
bottom pin row sealed pins 17-19).  The soft-net rip-up (ripup.py) does not find
these because its trial path never leaves the pocket.

For each open signal endpoint that is a pad:
  1. Collect tracks/vias of other ordinary signal nets with any point within
     RADIUS_MM of the pad on the pad's copper layer (protected nets excluded:
     Ethernet, RGMII, CSI, ETH line side, isolated domains, power, GND).
  2. Rip those nets whole, route the target net first, then reroute every
     ripped net (step3 order: target, then blockers).
  3. Keep the result only if DRC adds no copper error and the unconnected
     count drops; otherwise restore the board.
Grid A* router: tools/do_net.py / net_astar.cpp [REF-ALG-001].

Written by Claude Opus 5.5 (AI), 2026-12-28, for the cargo Observer Rev U4
routing, at the owner's direction (GitHub Stab-Rabbit-coding).  MIT license.
"""
import math
import shutil
import subprocess
import sys

sys.path.insert(0, 'tools')
from step2 import drc, BOARD  # noqa: E402

RADIUS = float(sys.argv[1]) if len(sys.argv) > 1 else 0.8
PROTECT = ('ETH_', 'RGMII_', 'CSI_', 'ISO_GND', 'RS485_A', 'RS485_B', 'GND',
           '+1V2', '+2V5', '+3V3', '+5V', 'PGND', 'CANFD_V', 'MCU_VCORE')
POWER = ('GND', '+1V2', '+2V5', '+3V3', '+5V', 'PGND')
PY = '/usr/bin/python3'


def net_of(desc):
    return desc.split('[')[1].split(']')[0]


def near_nets(x, y, layer, own):
    """Ordinary signal nets with copper within RADIUS of (x, y) on layer (subprocess:
    KiCad 9.0.2 SWIG is unstable with several live boards in one process)."""
    code = f'''
import pcbnew, math
b = pcbnew.LoadBoard({BOARD!r}); L = b.GetLayerID({layer!r}); out = set()
for t in b.GetTracks():
    if not t.IsOnLayer(L) or t.GetNetname() in ('', {own!r}):
        continue
    a, e = t.GetStart(), t.GetEnd()
    ax, ay, ex, ey = (pcbnew.ToMM(v) for v in (a.x, a.y, e.x, e.y))
    dx, dy = ex - ax, ey - ay; L2 = dx * dx + dy * dy
    u = 0 if L2 == 0 else max(0, min(1, (({x} - ax) * dx + ({y} - ay) * dy) / L2))
    d = math.hypot(ax + u * dx - {x}, ay + u * dy - {y}) - pcbnew.ToMM(t.GetWidth()) / 2
    if d < {RADIUS}:
        out.add(t.GetNetname())
print('|'.join(sorted(out)))
'''
    r = subprocess.run([PY, '-c', code], capture_output=True, text=True)
    line = [ln for ln in r.stdout.splitlines() if ln and 'swig' not in ln]
    nets = line[-1].split('|') if line and line[-1] else []
    return [n for n in nets if n and not n.startswith(PROTECT)]


def main():
    bad0, unc0, d = drc('pe_base')
    print('baseline', len(bad0), unc0, flush=True)
    seen = set()
    for u in d['unconnected_items']:
        for it in u['items'][:2]:
            net = net_of(it['description'])
            if net.startswith(POWER) or not it['description'].startswith('Pad '):
                continue
            layer = next((k for k in ('F.Cu', 'B.Cu') if 'on ' + k in it['description']), None)
            key = (net, round(it['pos']['x'], 2), round(it['pos']['y'], 2))
            if layer is None or key in seen:
                continue
            seen.add(key)
            blk = near_nets(it['pos']['x'], it['pos']['y'], layer, net)
            if not blk:
                continue
            shutil.copy(BOARD, BOARD + '.pe')
            subprocess.run([PY, 'tools/rip_nets.py', BOARD] + blk, capture_output=True)
            subprocess.run([PY, 'tools/step3.py', net] + blk, capture_output=True)
            bad, unc, d2 = drc('pe_job')
            if len(bad) > len(bad0) or unc >= unc0:
                shutil.copy(BOARD + '.pe', BOARD)
                print(f'[{net}] rip {blk} rolled back (unc {unc0}->{unc})', flush=True)
                continue
            print(f'[{net}] rip {blk} kept unc {unc0}->{unc}', flush=True)
            bad0, unc0 = bad, unc
    print('FINAL', unc0)


if __name__ == '__main__':
    main()
