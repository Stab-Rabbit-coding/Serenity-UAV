"""Delete DRC-reported dangling tracks/vias (one pass per process: KiCad 9.0.2
SWIG crashes iterating Tracks() after Remove() in a long-lived session)."""
import sys, json, subprocess, pcbnew
B = sys.argv[1]
subprocess.run(['kicad-cli', 'pcb', 'drc', '--severity-all', '--format', 'json', '-o', 'drc_pr.json', B], capture_output=True)
d = json.load(open('drc_pr.json'))
sp = [(v['items'][0]['description'], v['items'][0]['pos']) for v in d['violations'] if v['type'] in ('track_dangling', 'via_dangling')]
if not sp: print('0'); sys.exit()
b = pcbnew.LoadBoard(B); kill = []
for t in list(b.GetTracks()):
    isvia = t.GetClass() == 'PCB_VIA'
    for desc, p in sp:
        if desc.startswith('Via') != isvia or f'[{t.GetNetname()}]' not in desc: continue
        P = pcbnew.VECTOR2I(pcbnew.FromMM(p['x']), pcbnew.FromMM(p['y']))
        if (isvia and (t.GetPosition() - P).EuclideanNorm() < 20000) or (not isvia and t.HitTest(P, 2000)):
            kill.append(t); break
for t in kill: b.Remove(t)
pcbnew.ZONE_FILLER(b).Fill(b.Zones()); pcbnew.SaveBoard(B, b); print(len(kill))
