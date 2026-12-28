"""ripup.py NET [NET ...] -- rip-up and reroute for signal opens the plain router
cannot reach (cargo Observer Rev U4 open-net pass, 2026-12-28).

For each target net:
  1. Route it with every other *ordinary* signal net marked soft (crossable at a
     cost) -- Ethernet, RGMII, CSI, ETH-line and power/GND copper stay hard.
  2. The soft nets the trial path comes within clearance of are the blockers.
  3. Rip the blockers, route the target hard, then reroute every blocker hard
     (pad-to-pad from the live DRC unconnected list, widths 0.15 -> 0.10 mm).
  4. Keep the result only if DRC adds no copper error and the unconnected count
     drops; otherwise restore the board.
Grid A* router: tools/do_net.py / net_astar.cpp [REF-ALG-001].

Written by Claude Opus 5.5 (AI), 2026-12-28, for the cargo Observer Rev U4
routing, at the owner's direction (GitHub Stab-Rabbit-coding).  MIT license.
"""
import sys, math, shutil, subprocess
sys.path.insert(0, 'tools')
import pcbnew
import do_net
from step2 import drc, BOARD

LAYERS = ['F.Cu', 'In2.Cu', 'In3.Cu', 'B.Cu']
# Power-tie tracks (+1V2, +2V5 ...) may be ripped and rerouted; plane fills are zones, not tracks.
PROTECT_PREFIX = ('ETH_', 'RGMII_', 'CSI_', 'GND', 'ISO_GND', 'RS485_A', 'RS485_B')
WIDTHS = ((0.15, 0.10, 30.0), (0.12, 0.10, 15.0), (0.10, 0.10, 8.0))


def lay(desc):
    for L in LAYERS:
        if 'on ' + L in desc:
            return L


def ends(d, net):
    """First unconnected pair of NET in DRC report d, as router start/goal."""
    for u in d['unconnected_items']:
        a, b_ = u['items']
        if f'[{net}]' in a['description']:
            return ([(a['pos']['x'], a['pos']['y'], lay(a['description']))],
                    [(b_['pos']['x'], b_['pos']['y'], lay(b_['description']))])
    return None


def seg_dist(p, a, b_):
    ax, ay = a; bx, by = b_; px, py = p
    dx, dy = bx - ax, by - ay
    L2 = dx * dx + dy * dy
    t = 0.0 if L2 == 0 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / L2))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def seg_seg(a, b_, c, d):
    # sampled minimum distance (segments are short; 0.05 mm sampling is enough here)
    n = max(2, int(math.hypot(b_[0] - a[0], b_[1] - a[1]) / 0.05))
    return min(seg_dist((a[0] + (b_[0] - a[0]) * i / n, a[1] + (b_[1] - a[1]) * i / n), c, d) for i in range(n + 1))


def blockers(net, path, w, c):
    b = pcbnew.LoadBoard(BOARD)
    mm = pcbnew.ToMM
    hit = set()
    # (b is dropped on return)
    vias = path['via_xy']
    for t in b.GetTracks():
        n = t.GetNetname()
        if n == net or not n or n.startswith(PROTECT_PREFIX):
            continue
        s = (mm(t.GetStart().x), mm(t.GetStart().y)); e = (mm(t.GetEnd().x), mm(t.GetEnd().y))
        tw = mm(t.GetWidth()) if t.Type() != pcbnew.PCB_VIA_T else 0.5
        lim = w / 2 + c + tw / 2 + 0.1  # raster inflation (+0.04) and grid slack
        if t.Type() == pcbnew.PCB_VIA_T:
            for L, pts in path['tracks']:
                if any(seg_dist(s, p, q) < lim for p, q in zip(pts, pts[1:])):
                    hit.add(n)
            continue
        Ln = b.GetLayerName(t.GetLayer())
        for L, pts in path['tracks']:
            if L == Ln and any(seg_seg(p, q, s, e) < lim for p, q in zip(pts, pts[1:])):
                hit.add(n)
        if any(seg_dist(v, s, e) < 0.25 + c + tw / 2 + 0.1 for v in vias):
            hit.add(n)
    return hit


def route(net, d, tries=6):
    """Route every open pair of NET (a ripped net may have several)."""
    for _ in range(tries):
        se = ends(d, net)
        if not se:
            return True
        if not any(do_net.connect(BOARD, net, se[0], goals=se[1], width=w, clear=c, layers=LAYERS,
                                  via_cost=vc, min_run=1) for w, c, vc in WIDTHS):
            return False
        _, _, d = drc('ru_step')
    return ends(d, net) is None


def rip(nets):
    # own process: several live BOARD objects in one interpreter upset KiCad 9.0.2 SWIG
    subprocess.run([sys.executable, 'tools/rip_nets.py', BOARD] + sorted(nets), check=True, capture_output=True)


bad0, unc0, d = drc('ru_base')
print('baseline', len(bad0), unc0)
for net in sys.argv[1:]:
    se = ends(d, net)
    if not se:
        print(f'[{net}] already connected'); continue
    b = pcbnew.LoadBoard(BOARD)
    soft = {str(n) for n in b.GetNetsByName().keys()}
    soft = {n for n in soft if n and n != net and not n.startswith(PROTECT_PREFIX)}
    del b
    trial = None
    for w, c, vc in WIDTHS:
        trial = do_net.connect(BOARD, net, se[0], goals=se[1], width=w, clear=c, layers=LAYERS,
                               via_cost=vc, min_run=1, soft_nets=frozenset(soft), soft_cost=6.0, write=False)
        if trial:
            break
    if not trial:
        print(f'[{net}] no path even with soft nets'); continue
    blk = blockers(net, trial, w, c)
    print(f'[{net}] blockers {sorted(blk)}')
    shutil.copy(BOARD, BOARD + '.ru')
    rip(blk)
    _, _, d1 = drc('ru_rip')
    ok = route(net, d1)
    if ok:
        for n in sorted(blk):
            _, _, d1 = drc('ru_rr')
            if not route(n, d1):
                print(f'   reroute {n} failed')
    bad, unc, d2 = drc('ru_job')
    if not ok or len(bad) > len(bad0) or unc >= unc0:
        print(f'[{net}] rolled back (ok={ok} bad {len(bad0)}->{len(bad)} unc {unc0}->{unc})')
        shutil.copy(BOARD + '.ru', BOARD); continue
    print(f'[{net}] kept  unc {unc0}->{unc}')
    bad0, unc0, d = bad, unc, d2
