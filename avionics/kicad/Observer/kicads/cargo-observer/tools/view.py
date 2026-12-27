import sys, pcbnew, numpy as np, json
sys.path.insert(0, 'tools'); import obst
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
b = pcbnew.LoadBoard(sys.argv[1]); out = sys.argv[2]
hl = json.loads(sys.argv[3]) if len(sys.argv) > 3 else []
win = json.loads(sys.argv[4]) if len(sys.argv) > 4 else None
o = obst.build(b, set(), 0.0)
fig, ax = plt.subplots(1, 4, figsize=(28, 10))
for a, (ln, g) in zip(ax, o.items()):
    a.imshow(g, cmap='Greys', extent=(obst.X0, obst.X0+obst.NX*obst.RES, obst.Y0+obst.NY*obst.RES, obst.Y0), interpolation='nearest')
    a.set_title(ln)
    for f in b.GetFootprints():
        for p in f.Pads():
            if p.GetNetname() in hl:
                x, y = pcbnew.ToMM(p.GetPosition().x), pcbnew.ToMM(p.GetPosition().y)
                a.plot(x, y, 'r.', ms=6); a.annotate(p.GetNetname().replace('ETH_', '')[:10], (x, y), fontsize=5, color='r')
        r = f.GetReference()
        if r in ('U2', 'T1', 'T2', 'U3', 'U5', 'J_ETH_IN', 'J_ETH_OUT', 'U_SOM'):
            a.annotate(r, (pcbnew.ToMM(f.GetPosition().x), pcbnew.ToMM(f.GetPosition().y)), color='b', fontsize=9)
    if win: a.set_xlim(win[0], win[1]); a.set_ylim(win[3], win[2])
plt.tight_layout(); plt.savefig(out, dpi=110)
