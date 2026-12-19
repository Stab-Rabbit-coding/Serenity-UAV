#!/usr/bin/env python3
"""brief_h1_fig.py -- six-check figure for Theme H Brief H1 (winch on the belly panel; fairlead
station), docs/THEME_H_DECISION_BRIEFS.md.

Every number drawn here is a constant below with its source. Geometry comes from
tools/cargo_duct_layout_fit.py (run on main a5f63b0, 2026-12-19); masses and CG from
current-specification/auw_ledger.json; loads from docs/CARGO_WINCH_SPECIFICATION.md.

    python3 tools/brief_h1_fig.py docs/figures/brief_h1_six_checks.png

License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
AI note: written by Claude (Anthropic, Claude Opus 5.5) for the owner, 2026-12-19.
"""

from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.join(HERE, "..", "..", "SecureControllers", ".claude", "skills", "decision-brief",
                     "scripts")
sys.path.insert(0, SKILL)
import brief_fig as bf  # type: ignore[import-not-found]  # noqa: E402
from matplotlib.patches import Circle, Rectangle  # noqa: E402

# --- geometry, hull frame mm (cargo_duct_layout_fit.py, main a5f63b0) --------------------------
PIVOT_Y = 339.4            # hull_datums.SPAR_Y
BAY_Y0, BAY_Y1 = 288.0, 432.0
PANEL_NOW = (-42.5, 42.5, 296.0, 424.0)   # tool panel_field(): door-field width (ASSUMED there)
PANEL_GROWN_X = 85.0       # FE split plan R12: flat bottom edge to edge (raster limit used)
WINCH = (-66.0, 24.0, 342.0, 392.0)       # winch stack plan envelope
DRUM_Y, DRUM_Z, DRUM_R = 356.5, 119.0, 10.0
BELLY_Z = 89.0
FAIRLEAD_MOUTH_Z = 99.0
FE_POWER = (-39.0, 6.0, 308.0, 378.0)     # one greedy FE-split packing (illustrative, OQ6 open)
# --- ledger (auw_ledger.json configs) ----------------------------------------------------------
CG_TWIN2200 = 346.8        # hover_twin_2200, 6,906 g
CG_4000 = 355.8            # hover_4000, 6,888 g
M_TWIN, M_4000 = 6906.3, 6888.3
PAYLOAD_G = 226.8          # tools/auw_ledger.py PAYLOAD_G (8.0 oz)
WINCH_G = 130.5            # sum of the eight winch rows in rows_hover
# --- loads -------------------------------------------------------------------------------------
SHED_N = 8.0               # slip-clutch shed point, CARGO_WINCH_SPECIFICATION.md (T_slip table)
SNATCH = 2.0               # ASSUMED dynamic factor on the line
N_Z = 3.0                  # ASSUMED vertical load factor on the winch mass (verify vs V-n)
G = 9.80665


def loaded_cg(m, cg, y_fair):
    return (m * cg + PAYLOAD_G * y_fair) / (m + PAYLOAD_G)


def main(out: str) -> None:
    fig, ax = bf.sheet("Brief H1 - winch on the belly panel, and the fairlead station")
    line_n = SHED_N * SNATCH
    wt_n = WINCH_G / 1000.0 * G * N_Z

    # 1 statics: side view, winch on the panel, loads down, fastener reactions up
    a = ax[0, 0]
    a.add_patch(Rectangle((296, 84), 128, 5, color="#95a5a6"))
    a.add_patch(Rectangle((342, 109), 50, 25, fill=False, ec="#2c3e50"))
    bf.force(a, (PIVOT_Y, 84), (0, -30), line_n, f"line, shed x {SNATCH:.0f} (ASSUMED)")
    bf.force(a, (367, 121), (0, -28), wt_n, f"winch {WINCH_G:.0f} g x {N_Z:.0f} g (ASSUMED)",
             color="#e67e22")
    tot = line_n + wt_n
    for y_edge in (300.0, 420.0):
        bf.force(a, (y_edge, 40), (0, 40), tot / 2, "edge fasteners", color="#27ae60")
    a.set_xlim(280, 440)
    a.set_ylim(20, 160)
    a.set_xlabel("Y, hull frame (mm)")
    a.set_ylabel("Z (mm)")

    # 2 function: plan view of the bay, panel, winch, fairlead stations
    a = ax[0, 1]
    a.add_patch(Rectangle((BAY_Y0, -85), BAY_Y1 - BAY_Y0, 170, fill=False, ls=":", ec="grey"))
    x0, x1, y0, y1 = PANEL_NOW
    a.add_patch(Rectangle((y0, x0), y1 - y0, x1 - x0, fill=False, ec="#2980b9", lw=2,
                          label="panel today (tool)"))
    a.add_patch(Rectangle((y0, -PANEL_GROWN_X + 8), y1 - y0, 2 * PANEL_GROWN_X - 16, fill=False,
                          ec="#2980b9", ls="--", label="panel grown (FE plan R12)"))
    x0, x1, y0, y1 = WINCH
    a.add_patch(Rectangle((y0, x0), y1 - y0, x1 - x0, color="#e67e22", alpha=0.4,
                          label="winch stack"))
    x0, x1, y0, y1 = FE_POWER
    a.add_patch(Rectangle((y0, x0), y1 - y0, x1 - x0, color="#8e44ad", alpha=0.25,
                          label="FE power module above (one packing)"))
    marks = ((PIVOT_Y, "pivot", "k", 30), (CG_TWIN2200, "CG twin 2200", "#c0392b", -30),
             (CG_4000, "CG 4000", "#d35400", -60))
    for y, lab, col, dy in marks:
        a.plot([y], [0], marker="o", color=col)
        a.annotate(lab, (y, 0), (y - 30, dy), fontsize=7, color=col,
                   arrowprops={"arrowstyle": "-", "color": col})
    a.set_xlim(280, 440)
    a.set_ylim(-95, 95)
    a.set_xlabel("Y (mm)")
    a.set_ylabel("X (mm), + port")
    a.legend(fontsize=6, loc="upper right")

    # 3 structural: per-fastener load, even share vs two-fastener worst case
    a = ax[0, 2]
    lb = [round(v / bf.N_PER_LBF, 2) for v in (tot / 10, tot / 2)]
    bf.margins(a, ["10 fasteners share", "2 fasteners carry all"], lb,
               limit=lb[1] * 1.0001, unit="lbf", limit_label="no allowable: fastener unsourced",
               higher_is_ok=False)

    # 4 mechanism: line from drum to fairlead at the pivot vs at the CG
    a = ax[1, 0]
    a.add_patch(Circle((DRUM_Y, DRUM_Z), DRUM_R, fill=False, ec="#2c3e50"))
    a.add_patch(Rectangle((300, BELLY_Z - 5), 110, 5, color="#95a5a6"))
    a.plot([347.0, PIVOT_Y], [122.1, FAIRLEAD_MOUTH_Z], color="k", label="to pivot: 0.96 in")
    a.plot([CG_TWIN2200, CG_TWIN2200], [DRUM_Z, FAIRLEAD_MOUTH_Z], color="#c0392b",
           label="to CG twin: about vertical")
    a.set_xlim(320, 380)
    a.set_ylim(80, 140)
    a.set_aspect("equal")
    a.legend(fontsize=7)
    a.set_xlabel("Y (mm)")

    # 5 weight and balance: loaded CG offset from the pivot by fairlead station
    a = ax[1, 1]
    labs, vals = [], []
    for nm, m, cg in (("twin 2200", M_TWIN, CG_TWIN2200), ("4000", M_4000, CG_4000)):
        for st, y in (("pivot (H1-A/B)", PIVOT_Y), ("Y 346.8 (H1-C)", CG_TWIN2200)):
            labs.append(f"{nm}, fairlead at {st}")
            vals.append(round((loaded_cg(m, cg, y) - PIVOT_Y) / 25.4, 2))
    bf.margins(a, labs, vals, limit=0.8, unit="in aft", limit_label="lower is better (AE6)",
               higher_is_ok=False)

    # 6 canonical shape
    bf.not_applicable(ax[1, 2], "Internal. The fairlead and hook recess stay on the flush belly;\n"
                      "moving them into the panel shifts them at most 0.29 in (7.4 mm) aft.")
    bf.save(fig, out)


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0],
                                 epilog="example: python3 tools/brief_h1_fig.py "
                                        "docs/figures/brief_h1_six_checks.png")
    ap.add_argument("out", nargs="?", default="docs/figures/brief_h1_six_checks.png")
    main(ap.parse_args().out)
