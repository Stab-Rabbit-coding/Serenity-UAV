"""Rip copper that conflicts with the re-placed Ethernet parts.
Signal nets: whole-net rip (rerouted pad-to-pad later).  Power/GND: only the
conflicting via/track is removed (planes reconnect; leftovers rerouted).
Then dangling tracks/vias are pruned iteratively."""
import sys, json, subprocess, re, pcbnew
B = sys.argv[1]; PWR = {'GND', '+5V', '+3V3', '+2V5', '+1V2', 'PGND', 'ISO_GND_485'}
def drc():
    subprocess.run(['kicad-cli', 'pcb', 'drc', '--severity-all', '--format', 'json', '-o', 'drc_rip.json', B], capture_output=True)
    return json.load(open('drc_rip.json'))
nm = lambda s: s[s.index('[') + 1:s.index(']')] if '[' in s else None
whole: set = set()
spots: list = []
for it in range(6):
    d = drc(); whole_n = set(); spots = []
    for v in d['violations']:
        if v['type'] in ('shorting_items', 'clearance', 'hole_clearance', 'tracks_crossing', 'solder_mask_bridge'):
            its = v['items']
            if not any((nm(i['description']) or '').startswith('ETH_') for i in its): continue
            for i in its:
                n = nm(i['description'])
                if not n or n.startswith('ETH_') or i['description'].startswith('Pad'): continue
                if n in PWR: spots.append((n, i['pos']['x'], i['pos']['y'], i['description']))
                else: whole_n.add(n)
        if v['type'] in ('track_dangling', 'via_dangling'):
            i = v['items'][0]; spots.append((nm(i['description']), i['pos']['x'], i['pos']['y'], i['description']))
    if not whole_n and not spots: break
    b = pcbnew.LoadBoard(B); kill = []
    for t in b.GetTracks():
        n = t.GetNetname()
        if n in whole_n: kill.append(t); continue
        for (sn, x, y, desc) in spots:
            if sn != n: continue
            isvia = t.GetClass() == 'PCB_VIA'
            if desc.startswith('Via') != isvia: continue
            if isvia:
                hit = abs(pcbnew.ToMM(t.GetPosition().x) - x) < 0.01 and abs(pcbnew.ToMM(t.GetPosition().y) - y) < 0.01
            else:
                hit = t.HitTest(pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y)), 1000)
            if hit: kill.append(t); break
    for t in kill: b.Remove(t)
    pcbnew.ZONE_FILLER(b).Fill(b.Zones()); pcbnew.SaveBoard(B, b)
    whole |= whole_n
    print(f'pass {it}: whole-net {sorted(whole_n)}  spot items {len(kill) - 0}')
json.dump(sorted(whole), open('eth_ripped.json', 'w'))
