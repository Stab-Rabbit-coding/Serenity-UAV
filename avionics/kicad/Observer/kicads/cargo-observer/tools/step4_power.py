"""Power/GND opens after the Ethernet re-placement: plane drop from each open
endpoint (GND -> In1, +3V3/+1V2 -> In4 plane / island); nets without a plane
(+5V, +2V5) pad-to-pad.  DRC-gated per job."""
import sys, json, shutil
sys.path.insert(0, 'tools')
import do_net
from step2 import drc, BOARD
PLANE = {'GND': 'In1.Cu', '+3V3': 'In4.Cu', '+1V2': 'In4.Cu'}
lay = lambda d: next(k for k in ('F.Cu', 'In2.Cu', 'In3.Cu', 'B.Cu') if 'on ' + k in d)
L = ['F.Cu', 'In2.Cu', 'In3.Cu', 'B.Cu']
bad0, unc0, d = drc('p4_base'); print('baseline', len(bad0), unc0)
for u in [u['items'] for u in d['unconnected_items']]:
    net = u[0]['description'].split('[')[1].split(']')[0]
    if net not in PLANE and net not in ('+5V', '+2V5'): continue
    tries = []
    if net in PLANE:
        for it in u:
            tries.append(dict(starts=[(it['pos']['x'], it['pos']['y'], lay(it['description']))], plane_layer=PLANE[net]))
    tries.append(dict(starts=[(u[0]['pos']['x'], u[0]['pos']['y'], lay(u[0]['description']))],
                      goals=[(u[1]['pos']['x'], u[1]['pos']['y'], lay(u[1]['description']))]))
    ok = False
    for kw in tries:
        for w, c in ((0.25, 0.2), (0.15, 0.10), (0.12, 0.10), (0.10, 0.10)):  # rev4: fine-pitch U2 pin ties
            shutil.copy(BOARD, BOARD + '.bak')
            info = do_net.connect(BOARD, net, width=w, clear=c, layers=L, via_cost=10.0, min_run=1, **kw)
            if not info: continue
            bad, unc, _ = drc('p4_job')
            if len(bad) > len(bad0) or unc >= unc0:
                shutil.copy(BOARD + '.bak', BOARD); continue
            mode = f"plane {kw['plane_layer']}" if 'plane_layer' in kw else 'pad-pad'
            print(f"[{net}] ok {mode} len {info['length']} vias {info['vias']} w {w}  unc {unc0}->{unc}")
            bad0, unc0 = bad, unc; ok = True; break
        if ok: break
    if not ok: print(f'[{net}] not resolved', [(i['description'][:45], i['pos']['x'], i['pos']['y']) for i in u])
