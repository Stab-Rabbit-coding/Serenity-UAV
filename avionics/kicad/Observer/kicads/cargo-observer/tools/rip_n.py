"""Written by Claude Opus 5.5 (AI), 2026-12-27, for the cargo Observer Rev U4 routing.  MIT license."""
import sys; sys.path.insert(0,'tools'); import pcbnew
b=pcbnew.LoadBoard(sys.argv[1]); nets=set(sys.argv[2].split(',')); n=0
for t in list(b.GetTracks()):
    if t.GetNetname() in nets: b.Remove(t); n+=1
pcbnew.ZONE_FILLER(b).Fill(b.Zones()); pcbnew.SaveBoard(sys.argv[1],b); print('ripped',n)
