#!/usr/bin/env python3
"""Figure for docs/OBSERVER_RESIZE_DECISION_BRIEF.md: area budget per option and zone sketch.

Inputs are the pad-extent areas from avionics/kicad/Observer/scripts/area_budget.py plus 0.01 in
(0.25 mm) margin per side. Run: /usr/bin/python3 tools/brief_observer_fig.py OUT.png
"""
import sys

import matplotlib
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

matplotlib.use("Agg")

SOM_W, SOM_H = 32.0, 43.0  # mm, PHYTEC L-1038e.A5 via the PCM-071 placement footprint note
PARTS_NON_SOM = 1670.0  # mm2, area_budget.py
SAVED_B = 88.0  # mm2: J_SWD and the three DS_ footprints (55 + 19 + 5 + 9)
opts = {
    "Option 1: 46 x 58 mm, parts unchanged": (46.0, 58.0, 0.0),
    "Option 3: 36 x 60 mm, SWD and DS_ trimmed": (36.0, 60.0, SAVED_B),
}
fig, (a, b) = plt.subplots(1, 2, figsize=(11, 4.6))
names, req, avail = [], [], []
for n, (w, h, s) in opts.items():
    names.append(n)
    req.append(PARTS_NON_SOM - s)
    avail.append(2 * w * h - SOM_W * SOM_H)
names.append("Option 2: two boards, each 46 x 58")
req.append(PARTS_NON_SOM + 0.0)
avail.append(2 * 46 * 58 * 2 - SOM_W * SOM_H)
for i, (r, v) in enumerate(zip(req, avail)):
    a.barh(i, v, color="#cfd8dc")
    a.barh(i, r, color="#1565c0")
    a.text(v + 40, i, f"{100 * r / v:.0f}%", va="center")
a.set_yticks(range(3))
a.set_yticklabels(names, fontsize=8)
a.set_xlabel("mm2 (grey: free face area outside the SoM; blue: other part area)")
a.set_title("Part density before routing")
a.invert_yaxis()
b.add_patch(Rectangle((0, 0), 46, 58, fill=False, lw=2))
b.add_patch(Rectangle((7, 8), SOM_W, SOM_H, fill=True, color="#ffe0b2"))
b.text(23, 30, "SoM 32 x 43 mm\n(back face)", ha="center")
b.add_patch(Rectangle((0, 0), 46, 6, color="#c8e6c9"))
b.text(23, 2.5, "panel edge: CAM1/2, ToF, laser", ha="center", fontsize=8)
b.add_patch(Rectangle((0, 50), 46, 8, color="#bbdefb"))
b.text(23, 53, "forward edge: harness", ha="center", fontsize=8)
b.annotate("", xy=(50, 58), xytext=(50, 0), arrowprops=dict(arrowstyle="<->"))
b.text(51, 29, "62 mm tall\n(board 58)", rotation=90, va="center", fontsize=8)
b.set_xlim(-2, 56)
b.set_ylim(-3, 63)
b.set_aspect("equal")
b.set_title("Option 1 zones (flow: left to right)")
fig.tight_layout()
fig.savefig(sys.argv[1], dpi=150)
