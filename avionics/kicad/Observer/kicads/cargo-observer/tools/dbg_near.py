"""Written by Claude Opus 5.5 (AI), 2026-12-27, for the cargo Observer Rev U4 routing.  MIT license."""
import sys; sys.path.insert(0,'tools'); import pcbnew
b=pcbnew.LoadBoard(sys.argv[1]); X0,X1,Y0,Y1=map(float,sys.argv[2:6])
for t in b.GetTracks():
    bb=t.GetBoundingBox(); x0,x1,y0,y1=[pcbnew.ToMM(v) for v in (bb.GetLeft(),bb.GetRight(),bb.GetTop(),bb.GetBottom())]
    if x1>=X0 and x0<=X1 and y1>=Y0 and y0<=Y1:
        print(t.GetClass(), t.GetNetname(), t.GetLayerName(), round(x0,3),round(y0,3),round(x1,3),round(y1,3))
for f in b.GetFootprints():
    for p in f.Pads():
        x,y=[pcbnew.ToMM(v) for v in p.GetPosition()]
        if X0-0.5<=x<=X1+0.5 and Y0-0.5<=y<=Y1+0.5: print('PAD',f.GetReference(),p.GetNumber(),p.GetNetname(),round(x,3),round(y,3))
