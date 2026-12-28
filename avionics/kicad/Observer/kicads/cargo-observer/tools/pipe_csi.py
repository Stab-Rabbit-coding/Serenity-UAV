"""Reroute the MIPI CSI-2 lanes (CLK, D0) as coupled pairs away from U2's west
edge (owner request 2026-12-27).  Each lane is two pair segments from the SoM
pads: U_SOM -> J_CAM1 (south) and U_SOM -> J_CAM_DS (north direct-solder land,
DNP alternative - so one branch is always a stub).
Keep-out: the whole west block x < 225.05, y 147.6..176 on every layer (U2-U3
corridor, under U3, transformer pockets) so the Ethernet IN pairs keep it.
DRC-gated: soft (slow-control) nets in the way are ripped for later reroute;
any hard conflict rolls the segment back.  usage: pipe_csi.py BOARD [job ...]"""
import sys, json, shutil, subprocess
sys.path.insert(0, 'tools')
import pcbnew, do_pair as dp, do_pair_gen as g, emit_pair as ep
import os, obst
# Rev U4: no CSI trunk via pair under U2: the J_CAM_DS branch leaves from the trunk's
# first via pair on a layer the trunk does not use, and F.Cu there is U2's body.
# Env CSI_NOVIA="x0,y0,x1,y1" sets the box (Rev U4c runs: CLK 226.75,146,250,190;
# D0 226.75,146,242.75,163).
_NOVIA = tuple(map(float, os.environ.get('CSI_NOVIA', '226.75,146.0,242.75,163.0').split(',')))
_orig_keep = dp.apply_keepouts


def _keep(free, vf):
    _orig_keep(free, vf)
    x0_, y0_, x1_, y1_ = _NOVIA
    r0 = max(0, int((y0_ - obst.Y0) / dp.GRID)); r1 = int((y1_ - obst.Y0) / dp.GRID) + 1
    c0 = max(0, int((x0_ - obst.X0) / dp.GRID)); c1 = int((x1_ - obst.X0) / dp.GRID) + 1
    vf[r0:r1, c0:c1] = False


dp.apply_keepouts = _keep
dp.C = 0.15   # FINE netclass clearance (CSI_*), .kicad_pro
E_, SE, S, SW, W, NW, N, NE = range(8)
KEEP = [(199.0, 147.6, 212.0, 176.0)]   # Rev U4: ETH already routed (real obstacles); keep only the line side
JOBS: dict[str, dict[str, object]] = {
    'CLK_CAM1': dict(P='CSI_CLK_P', N='CSI_CLK_N', start=(('U_SOM', 'B31'), ('U_SOM', 'B32'), 'B.Cu', W, 1.7),
                     goals=[(('J_CAM1', '1'), ('J_CAM1', '2'), 'F.Cu', S, 1.5)]),
    'D0_CAM1': dict(P='CSI_D0_P', N='CSI_D0_N', start=(('U_SOM', 'A35'), ('U_SOM', 'A36'), 'B.Cu', E_, 2.7),  # Rev U4: 1.7 self-clashed at the split
                    goals=[(('J_CAM1', '3'), ('J_CAM1', '4'), 'F.Cu', S, 1.5)]),
    # J_CAM_DS branches T off each trunk's first via pair (do_pair_gen._build_branch)
    'CLK_DS': dict(P='CSI_CLK_P', N='CSI_CLK_N', branch_of='path_csi_CLK_CAM1.json',
                   goals=[(('J_CAM_DS', '1'), ('J_CAM_DS', '2'), 'F.Cu', W, 1.4),
                          (('J_CAM_DS', '1'), ('J_CAM_DS', '2'), 'F.Cu', E_, 1.4)]),
    'D0_DS': dict(P='CSI_D0_P', N='CSI_D0_N', branch_of='path_csi_D0_CAM1.json',
                  goals=[(('J_CAM_DS', '3'), ('J_CAM_DS', '4'), 'F.Cu', W, 1.4),
                         (('J_CAM_DS', '3'), ('J_CAM_DS', '4'), 'F.Cu', E_, 1.4)]),
}
COPPER = ('clearance', 'shorting_items', 'tracks_crossing', 'hole_clearance', 'hole_to_hole', 'annular_width',
          'via_diameter', 'copper_edge_clearance')
def drc(B):
    subprocess.run(['kicad-cli', 'pcb', 'drc', '--severity-all', '--format', 'json', '-o', 'drc_csi.json', B], capture_output=True)
    return json.load(open('drc_csi.json'))
B = sys.argv[1]; names = sys.argv[2:] or list(JOBS)
for nm in names:
    job = dict(JOBS[nm], name=nm); mine = {job['P'], job['N']}
    shutil.copy(B, B + '.csibak')
    base = [v for v in drc(B)['violations'] if v['type'] in COPPER]
    pj = f'path_csi_{nm}.json'
    if not g.build(B, job, pj, keepout=KEEP, window_pad=8.0):
        continue
    J = json.load(open(pj)); lines, vias = ep.build_lines(J)
    lp, ln = ep.length(lines['P']), ep.length(lines['N'])
    ep.emit(B, J, lines, vias, width=0.20)
    ok = True; ripped = set()
    for it in range(4):
        d = drc(B); bad = set(); hard = []
        for v in d['violations']:
            if v['type'] not in COPPER or v in base: continue
            ns = {i['description'].split('[')[1].split(']')[0] for i in v['items'] if '[' in i['description']}
            if not ns & mine and v['type'] != 'via_diameter': continue
            other = ns - mine
            if other and other <= dp.SOFT: bad |= other
            else: hard.append((v['type'], [i['description'][:55] for i in v['items']]))
        if hard:
            print(f'  {nm}: HARD conflicts -> roll back', hard[:4]); ok = False; break
        if not bad: break
        b = pcbnew.LoadBoard(B); k = [t for t in list(b.GetTracks()) if t.GetNetname() in bad]
        for t in k: b.Remove(t)
        pcbnew.ZONE_FILLER(b).Fill(b.Zones()); pcbnew.SaveBoard(B, b); ripped |= bad
    if not ok:
        shutil.copy(B + '.csibak', B); continue
    print(f'  {nm}: P {lp:.2f}  N {ln:.2f}  skew {lp - ln:+.3f} mm  vias {len(vias)}  ripped {sorted(ripped)}')
