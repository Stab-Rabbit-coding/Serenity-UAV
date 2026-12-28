"""Written by Claude Opus 5.5 (AI), 2026-12-27, for the cargo Observer Rev U4 routing.  MIT license."""
import sys; sys.path.insert(0,'tools')
import pcbnew, obst, do_pair as dp
b=pcbnew.LoadBoard(sys.argv[1])
for name in dp.PAIRS:
    Pn,Nn,*_=dp.PAIRS[name]
    up,un=dp.u2_pad_for(b,Pn),dp.u2_pad_for(b,Nn)
    (ux,uy),(vx,vy)=dp.mmxy(up),dp.mmxy(un)
    sx=ux-0.95; cy=(uy+vy)/2
    free,vf,soft,vs=dp.masks(b,{Pn,Nn},start=(sx,cy))
    c=int((sx-obst.X0)/dp.GRID); r=int((cy-obst.Y0)/dp.GRID)
    print(name,(ux,uy),(vx,vy),'start',round(sx,3),round(cy,3),[bool(free[i][r,c]) for i in range(len(dp.LAYERS))], free[0].shape)
    # scan west along row on F.Cu
    print('  F row free cols west:', ''.join('1' if free[0][r,c-k] else '0' for k in range(0,40)))
