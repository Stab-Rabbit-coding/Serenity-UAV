"""rip_nets.py BOARD NET [NET...] - remove all tracks/vias of the named nets."""
import sys, pcbnew
b = pcbnew.LoadBoard(sys.argv[1]); nets = set(sys.argv[2:])
k = [t for t in list(b.GetTracks()) if t.GetNetname() in nets]
for t in k: b.Remove(t)
pcbnew.ZONE_FILLER(b).Fill(b.Zones()); pcbnew.SaveBoard(sys.argv[1], b); print('ripped', len(k))
