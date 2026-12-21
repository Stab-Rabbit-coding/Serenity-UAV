#!/usr/bin/env python3
"""Part-area budget for the Observer PCB (OBS-CARGO-RESIZE).

Sums pad-extent area plus a 0.25 mm margin per side for each footprint, by board face.
Run: python3 -I avionics/kicad/Observer/scripts/area_budget.py
"""
import re
from pathlib import Path

PCB = Path(__file__).resolve().parents[1] / "kicads" / "Observer.kicad_pcb"
MARGIN = 0.25  # mm per side
text = PCB.read_text()
starts = [m.start() for m in re.finditer(r"\n\t\(footprint ", text)]
totals = {"F.Cu": 0.0, "B.Cu": 0.0}
rows = []
for i, a in enumerate(starts):
    b = starts[i + 1] if i + 1 < len(starts) else text.find("\n\t(gr_", a)
    blk = text[a:b]
    mref = re.search(r'\(property "Reference" "([^"]*)"', blk)
    mlay = re.search(r'\(layer "([^"]+)"', blk)
    if mref is None or mlay is None:
        continue
    ref, lay = mref.group(1), mlay.group(1)
    xs: list = []
    ys: list = []
    pad = r"\(pad .*?\(at ([-\d.]+) ([-\d.]+)[^)]*\)\s*\(size ([-\d.]+) ([-\d.]+)\)"
    for m in re.finditer(pad, blk, re.S):
        x, y, w, h = map(float, m.groups())
        xs += [x - w / 2, x + w / 2]
        ys += [y - h / 2, y + h / 2]
    if not xs or ref.startswith("MH"):
        continue
    area = (max(xs) - min(xs) + 2 * MARGIN) * (max(ys) - min(ys) + 2 * MARGIN)
    totals[lay] += area
    rows.append((area, ref, lay))
print({k: round(v) for k, v in totals.items()})
for area, ref, lay in sorted(rows, reverse=True)[:14]:
    print(round(area), ref, lay)
