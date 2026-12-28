"""Step 2 - power/GND opens on work.kicad_pcb (see conversation plan).
Each job is checked by DRC before the next; a job that adds any
clearance/short/crossing error is rolled back."""
import sys, json, subprocess, shutil, collections
sys.path.insert(0, 'tools')
import do_net

BOARD = 'work.kicad_pcb'
def drc(tag):
    subprocess.run(['kicad-cli', 'pcb', 'drc', '--severity-all', '--format', 'json', '-o', f'drc_{tag}.json', BOARD], capture_output=True)
    d = json.load(open(f'drc_{tag}.json'))
    bad = [v for v in d['violations'] if v['type'] in ('clearance', 'shorting_items', 'tracks_crossing', 'hole_clearance', 'hole_to_hole', 'copper_edge_clearance', 'via_dangling', 'track_dangling', 'solder_mask_bridge', 'annular_width', 'items_not_allowed')]
    return bad, len(d['unconnected_items']), d

U2R = 241.395   # U2 east pad tips (x); U2 south pad tips at y 162.505
U2RI = 240.395 - 0.30   # inward stub end, right column (pads span x 240.395..241.395)
U2BI = 161.505 - 0.30   # inward stub end, bottom row (pads span y 161.505..162.505)
def rstub(y):
    return [('F.Cu', [(240.895, y), (U2RI, y)])]
JOBS = [
    ('+5V  U_REG_3V3 p5->p3', dict(net='+5V', starts=[(213.395, 144.6425, 'F.Cu')], goals=[(213.895, 146.0675, 'F.Cu')], width=0.15, clear=0.15)),
    ('+5V  U_REG_1V2 p5->trk', dict(net='+5V', starts=[(241.3575, 167.105, 'F.Cu')], goals=[(239.9325, 167.605, 'F.Cu')], width=0.15, clear=0.15)),
    ('GND  T2_D1 p2 -> In1', dict(net='GND', starts=[(201.595, 159.565, 'F.Cu')], plane_layer='In1.Cu', width=0.15, clear=0.15)),
    ('GND  U_REG_1V2 p2 -> In1', dict(net='GND', starts=[(239.9325, 167.105, 'F.Cu')], plane_layer='In1.Cu', width=0.15, clear=0.15)),
    ('+2V5 U2.83 -> U2.72 (inner U)', dict(net='+2V5', starts=[(U2RI, 153.305, 'F.Cu')], prefix=rstub(153.305) + rstub(157.705), goals=[(U2RI, 157.705, 'F.Cu')], layers=['F.Cu'], width=0.15, clear=0.2)),
    ('+2V5 U2.83 -> top-row via 233.795,147.405', dict(net='+2V5', starts=[(U2RI, 153.305, 'F.Cu')], goals=[(233.795, 147.405, 'F.Cu')], layers=['F.Cu'], width=0.15, clear=0.2)),
    ('+1V2 U2.87 -> U2.84', dict(net='+1V2', starts=[(U2RI, 151.705, 'F.Cu')], prefix=rstub(151.705) + rstub(152.905), goals=[(U2RI, 152.905, 'F.Cu')], layers=['F.Cu'], width=0.15, clear=0.2)),
    ('+1V2 U2.84 -> U2.71 (outer U)', dict(net='+1V2', starts=[(U2RI, 152.905, 'F.Cu')], prefix=rstub(158.105), goals=[(U2RI, 158.105, 'F.Cu')], layers=['F.Cu'], width=0.15, clear=0.2)),
    ('+3V3 U2.68 -> In4 +3V3', dict(net='+3V3', starts=[(U2RI, 159.305, 'F.Cu')], prefix=rstub(159.305), plane_layer='In4.Cu', width=0.15, clear=0.2)),
    ('+3V3 U2.61 -> U2.68 / plane', dict(net='+3V3', starts=[(238.195, 162.005, 'F.Cu')], plane_layer='In4.Cu', goals=[(U2RI, 159.305, 'F.Cu')], width=0.15, clear=0.2)),
]
if __name__ == '__main__':
    base_bad, base_unc, _ = drc('s2_base')
    print('baseline copper errors', len(base_bad), 'unconnected', base_unc)
    log: list[tuple] = []
    only = sys.argv[1:] if len(sys.argv) > 1 else None
    for name, kw in JOBS:
        if only and not any(o in name for o in only):
            continue
        shutil.copy(BOARD, BOARD + '.bak')
        info = do_net.connect(BOARD, **kw)
        if info is None:
            print(f'[{name}] NO PATH'); log.append((name, 'no path')); continue
        bad, unc, d = drc('s2_job')
        if len(bad) > len(base_bad):
            new = [ [i['description'][:50] for i in v['items']] for v in bad][:6]
            print(f'[{name}] REJECTED, adds {len(bad)-len(base_bad)} copper errors: {new}')
            shutil.copy(BOARD + '.bak', BOARD); log.append((name, 'rejected')); continue
        print(f"[{name}] ok  len {info['length']} mm  vias {info['vias']}  plane_drop {info['plane_drop']}  unconnected {base_unc}->{unc}")
        base_unc = unc; log.append((name, 'ok', info['length'], info['vias']))
    json.dump(log, open('step2_log.json', 'w'), indent=1)

