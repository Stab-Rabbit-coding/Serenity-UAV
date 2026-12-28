"""refill.py BOARD - refill all zones and save (run after any text-level copper edit).

Written by Claude Opus 5.5 (AI), 2026-12-27.  MIT license.
"""
import sys
import pcbnew
b = pcbnew.LoadBoard(sys.argv[1]); pcbnew.ZONE_FILLER(b).Fill(b.Zones()); pcbnew.SaveBoard(sys.argv[1], b)
