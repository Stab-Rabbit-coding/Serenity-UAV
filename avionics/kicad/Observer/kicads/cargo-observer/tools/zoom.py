"""zoom.py BOARD x0,x1,y0,y1 out.png [net,net...]  - all signal layers, nets labelled at track midpoints."""
import sys; sys.path.insert(0,'tools')
import numpy as np, pcbnew, obst
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
b=pcbnew.LoadBoard(sys.argv[1]); x0,x1,y0,y1=[float(v) for v in sys.argv[2].split(',')]
hl=set(sys.argv[4].split(',')) if len(sys.argv)>4 else set()
LAY=[('F.Cu',pcbnew.F_Cu),('In2.Cu',pcbnew.In2_Cu),('In3.Cu',pcbnew.In3_Cu),('B.Cu',pcbnew.B_Cu)]
o=obst.build(b,set(),0.0,dict(LAY),edge=False)
oh=obst.build(b,set(n for n in [str(x) for x in b.GetNetsByName().keys()] if n not in hl),0.0,dict(LAY),edge=False) if hl else None
mm=pcbnew.ToMM; ext=(obst.X0,obst.X0+obst.NX*obst.RES,obst.Y0+obst.NY*obst.RES,obst.Y0)
fig,ax=plt.subplots(1,4,figsize=(32,9))
for a,(ln,lid) in zip(ax,LAY):
    img=np.ones(o[ln].shape+(3,)); img[o[ln]]=(.35,.35,.35)
    if oh is not None: img[oh[ln]]=(.9,.1,.1)
    a.imshow(img,extent=ext,interpolation='nearest'); a.set_title(ln)
    for t in b.GetTracks():
        if t.Type()==pcbnew.PCB_VIA_T or not t.IsOnLayer(lid): continue
        mx,my=(mm(t.GetStart().x)+mm(t.GetEnd().x))/2,(mm(t.GetStart().y)+mm(t.GetEnd().y))/2
        if x0<mx<x1 and y0<my<y1 and t.GetLength()>pcbnew.FromMM(0.6): a.annotate(t.GetNetname()[:12],(mx,my),fontsize=5,color='b')
    for f in b.GetFootprints():
        for p in f.Pads():
            px,py=mm(p.GetPosition().x),mm(p.GetPosition().y)
            if x0<px<x1 and y0<py<y1 and p.IsOnLayer(lid) and p.GetNetname(): a.annotate(f"{f.GetReference()}.{p.GetNumber()}:{p.GetNetname()[:8]}",(px,py),fontsize=4.5,color='g')
    a.set_xlim(x0,x1); a.set_ylim(y1,y0); a.grid(True,lw=.3)
plt.tight_layout(); plt.savefig(sys.argv[3],dpi=75)
