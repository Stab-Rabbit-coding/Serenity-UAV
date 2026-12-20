import re,sys
s=open('/home/user/Serenity-UAV/avionics/kicad/Observer/kicads/Observer.kicad_pcb').read()
fps=[m.start() for m in re.finditer(r'\n\t\(footprint ',s)]
tot={'F.Cu':0.0,'B.Cu':0.0};rows=[]
M=0.25 # courtyard margin per side, mm
for i,a in enumerate(fps):
    b=fps[i+1] if i+1<len(fps) else s.find('\n\t(gr_',a); blk=s[a:b]
    mref=re.search(r'\(property "Reference" "([^"]*)"',blk)
    mlay=re.search(r'\(layer "([^"]+)"',blk)
    if mref is None or mlay is None: continue
    ref=mref.group(1);lay=mlay.group(1)
    xs=[];ys=[]
    for m in re.finditer(r'\(pad .*?\(at ([-\d.]+) ([-\d.]+)[^)]*\)\s*\(size ([-\d.]+) ([-\d.]+)\)',blk,re.S):
        x,y,w,h=map(float,m.groups());xs+=[x-w/2,x+w/2];ys+=[y-h/2,y+h/2]
    if not xs: continue
    w=max(xs)-min(xs)+2*M;h=max(ys)-min(ys)+2*M
    if ref.startswith('MH'): continue
    tot[lay]+=w*h;rows.append((w*h,ref,lay))
print({k:round(v) for k,v in tot.items()})
rows.sort(reverse=True)
for r in rows[:14]: print(round(r[0]),r[1],r[2])
# outline area (shoelace)
P=[(243.743,164.559),(187.743,179.009),(177.743,174.309),(177.743,128.309),(187.743,123.609),(243.743,138.059)]
A=abs(sum(P[i][0]*P[(i+1)%6][1]-P[(i+1)%6][0]*P[i][1] for i in range(6)))/2
print('outline area',round(A),'mm2 =',round(A/645.16,2),'in2')
