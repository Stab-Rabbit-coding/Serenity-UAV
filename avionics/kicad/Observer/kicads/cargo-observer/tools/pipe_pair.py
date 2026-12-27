"""Route + emit + rip-soft for one pair.  usage: pipe_pair.py BOARD NAME
BOARD must have matching .kicad_pro/.kicad_dru so DRC uses the project rules.
Appends ripped soft nets to ripped.json (step-3 reroute list)."""
import sys, json, subprocess, os, collections
sys.path.insert(0, 'tools')
import pcbnew, do_pair, emit_pair
import do_pair2

board, name = sys.argv[1], sys.argv[2]
pj = f'path_{name}.json'
if not do_pair2.build(board, name, pj):
    sys.exit(1)
J = json.load(open(pj))
lines, vias = emit_pair.build_lines(J)
lp, ln = emit_pair.length(lines['P']), emit_pair.length(lines['N'])
print(f'{name}: P {lp:.3f}  N {ln:.3f}  skew {lp-ln:+.3f} mm  vias {len(vias)}')
emit_pair.emit(board, J, lines, vias)
mine = {J['P'], J['N']}
ripped = json.load(open('ripped.json')) if os.path.exists('ripped.json') else []
for it in range(4):
    subprocess.run(['kicad-cli', 'pcb', 'drc', '--severity-all', '--format', 'json', '-o', 'drc_pipe.json', board],
                   capture_output=True)
    d = json.load(open('drc_pipe.json'))
    bad = set(); hard = []
    for v in d['violations']:
        if v['type'] not in ('clearance', 'shorting_items', 'tracks_crossing', 'hole_clearance', 'hole_to_hole'):
            continue
        ns = set()
        for i in v['items']:
            ds = i['description']
            if '[' in ds:
                ns.add(ds[ds.index('[') + 1:ds.index(']')])
        if not ns & mine:
            continue
        other = ns - mine
        if other and other <= do_pair.SOFT:
            bad |= other
        else:
            hard.append((v['type'], [i['description'][:60] for i in v['items']]))
    if hard:
        print('HARD conflicts (not auto-resolvable):'); [print('  ', h) for h in hard]
    if not bad:
        break
    b = pcbnew.LoadBoard(board)
    n = 0
    for t in list(b.GetTracks()):
        if t.GetNetname() in bad:
            b.Remove(t); n += 1
    pcbnew.ZONE_FILLER(b).Fill(b.Zones()); pcbnew.SaveBoard(board, b)
    print('ripped soft nets', sorted(bad), n, 'items')
    ripped = sorted(set(ripped) | bad)
json.dump(ripped, open('ripped.json', 'w'))
print('ripped so far:', ripped)
