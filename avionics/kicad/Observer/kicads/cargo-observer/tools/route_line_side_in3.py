"""Route the Ethernet LINE side (transformer line pins -> CMC -> jack pins / ESD)
single-ended from the live DRC unconnected list, kept inside the line-side
territory (x < LINE_MAX on every layer) so the transformer isolation gap holds.
Each connection is DRC-gated (rolled back if it adds copper errors)."""
import sys, json, shutil
sys.path.insert(0, 'tools')
import do_net
from step2 import drc, BOARD
LINE_MAX = 209.5
L = ['F.Cu', 'In2.Cu', 'In3.Cu', 'B.Cu']   # fallback pass: In3 allowed
lay = lambda d: next(k for k in ('F.Cu', 'In2.Cu', 'In3.Cu', 'B.Cu') if 'on ' + k in d)
LINE = lambda n: n.startswith('ETH_') and '_KSZ_' not in n
import math, pcbnew
def nudge(board, desc, x, y):
    """Pad endpoint next to a close other-net pad of the same footprint (0201 ESD
    diodes: 0.14 mm gap): land 0.055 mm toward the far edge so a 0.2 mm track's end
    cap keeps the 0.2 mm ETH clearance to the neighbour."""
    if not desc.startswith('Pad'): return x, y
    ref = desc.split(' of ')[1].split(' on ')[0]
    f = pcbnew.LoadBoard(board).FindFootprintByReference(ref); me = None; best = None
    for p in f.Pads():
        px, py = pcbnew.ToMM(p.GetPosition().x), pcbnew.ToMM(p.GetPosition().y)
        if abs(px - x) < 1e-3 and abs(py - y) < 1e-3: me = p; continue
        d = math.hypot(px - x, py - y)
        if p.GetNetname() and (best is None or d < best[0]): best = (d, px, py)
    if not best or best[0] > 0.6: return x, y
    ux, uy = (x - best[1]) / best[0], (y - best[2]) / best[0]
    return x + 0.055 * ux, y + 0.055 * uy
for rnd in range(3):
    bad0, unc0, d = drc('ls_base')
    todo = [u['items'] for u in d['unconnected_items'] if LINE(u['items'][0]['description'].split('[')[1].split(']')[0])]
    # TX nets first, then shortest-first: a long early route can ring-fence the
    # jack pins / ESDs of the others (seen with ETH_OUT_RXP, 2026-12-27)
    import math as _m
    todo.sort(key=lambda it: ('TX' not in it[0]['description'],
                              _m.hypot(it[0]['pos']['x'] - it[1]['pos']['x'], it[0]['pos']['y'] - it[1]['pos']['y'])))
    print('round', rnd, 'line-side opens', len(todo))
    if not todo: break
    done = 0
    for a, b_ in todo:
        net = a['description'].split('[')[1].split(']')[0]
        s = [(*nudge(BOARD, a['description'], a['pos']['x'], a['pos']['y']), lay(a['description']))]
        g = [(*nudge(BOARD, b_['description'], b_['pos']['x'], b_['pos']['y']), lay(b_['description']))]
        shutil.copy(BOARD, BOARD + '.bak'); info = None
        for w, c in ((0.20, 0.20), (0.15, 0.15)):
            info = do_net.connect(BOARD, net, s, goals=g, width=w, clear=c, layers=L, via_cost=20.0, min_run=2,
                                  window=(200.0, 145.0, LINE_MAX + 1.0, 186.5),
                                  extra_block=[(LINE_MAX, 140.0, 250.0, 190.0, None)])
            if info: break
        if not info: print(f'  [{net}] NO PATH'); continue
        bad, unc, _ = drc('ls_job')
        if len(bad) > len(bad0):
            print(f'  [{net}] REJECTED', [[i['description'][:40] for i in v['items']] for v in bad if v not in bad0][:2])
            shutil.copy(BOARD + '.bak', BOARD); continue
        print(f"  [{net}] ok {info['length']} mm vias {info['vias']} w {w}"); done += 1
        bad0 = bad
    if not done: break
