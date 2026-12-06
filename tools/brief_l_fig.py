#!/usr/bin/env python3
"""brief_l_fig.py -- Brief L figure: the wall between each CM07 lug hole and the servo case pocket.

Reads docs/figures/brief_l/lug_wall.json (tools/brief_l_lug_wall.py) and writes
docs/figures/brief_l_lug_wall.png (six checks, decision-brief layout).

Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP (GitHub Stab-Rabbit-coding) -- owner direction.
AI note: Figure tool by Claude (Claude Opus 5.5, Anthropic), 2026-12-06, per AGENTS.md sec. 3.
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Circle, Rectangle  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
DATA = json.loads((REPO / "docs/figures/brief_l/lug_wall.json").read_text())
OUT = REPO / "docs/figures/brief_l_lug_wall.png"
TAGS = [r["tag"] for r in DATA]
COL = {"L0": "#7f8c8d", "L1": "#2e86c1", "L2": "#d68910", "L3": "#27ae60"}
TOL = 0.3  # MATSPEC sec. 5 tolerance on the printed pedestal face
F_SCREW = 12.1   # N, J1a worst screw (Brief J)
LIMITS = [(1.5, "floor 1.5 "), (2.0, "rule 2.0")]


def bars(ax, vals, limits, unit, title_note=""):
    y = range(len(TAGS))
    ax.barh(list(y), vals, color=[COL[t] for t in TAGS])
    for i, v in enumerate(vals):
        ax.text(v, i, f" {v:.2f} {unit}", va="center", fontsize=9)
    for x, lab in limits:
        ax.axvline(x, color="#c0392b", ls="--", lw=1)
        ax.text(x, -0.62, lab, color="#c0392b", fontsize=8, ha="right", va="bottom")
    ax.set_yticks(list(y), TAGS)
    ax.invert_yaxis()
    if title_note:
        ax.set_xlabel(title_note)


def section(ax, tag, wall, hole_d, x0, shift=0.0):
    """Axial section at one lug hole: case end, end clearance, pedestal, hole (mm)."""
    clr = 2.0 + shift - hole_d / 2 - wall
    ax.add_patch(Rectangle((x0 - 4, 0), 4, 6, color="#bdc3c7"))            # servo case
    ax.add_patch(Rectangle((x0 + clr, 0), 5.5 - clr, 6, color="#f5cba7"))   # pedestal
    ax.add_patch(Circle((x0 + 2.0 + shift, 3.0), hole_d / 2, color="white", ec="k"))
    ax.annotate("", (x0 + clr, 1.0), (x0 + 2.0 + shift - hole_d / 2, 1.0),
                arrowprops=dict(arrowstyle="<->", color="k"))
    ax.text(x0 + 1.0, 0.3, f"{wall:.1f}", ha="center", fontsize=8)
    ax.text(x0 + 1.5, 6.3, tag, ha="center", color=COL[tag], fontweight="bold")
    # screw load toward the case (worst direction for the wall), and the case reaction if backed
    ax.annotate("", (x0 + 2.0 + shift - hole_d / 2 - 0.1, 3.0), (x0 + 3.9, 3.0),
                arrowprops=dict(arrowstyle="-|>", color="#c0392b", lw=2))
    if clr < 1e-6:
        ax.annotate("", (x0 + 0.05, 4.8), (x0 - 2.0, 4.8),
                    arrowprops=dict(arrowstyle="-|>", color="#27ae60", lw=2))


def main() -> int:
    fig, ax = plt.subplots(2, 3, figsize=(19, 11.5),
                           gridspec_kw={"width_ratios": [1.4, 1, 1]})
    titles = ["1  Statics and dynamics", "2  Function", "3  Structural integrity",
              "4  Mechanism and component interactions", "5  Weight and balance",
              "6  Canonical shape"]
    for a, t in zip(ax.flat, titles):
        a.set_title(t, loc="left", fontweight="bold")
    a = ax[0, 0]
    for i, r in enumerate(DATA):
        d = float(r["overrides"]["NSV_M2_INSERT"][1:].split(",")[0])
        section(a, r["tag"], r["wall_mesh_mm"]["aft"], d, i * 11.0,
                float(r["overrides"].get("NSV_LUG_PILOT_SHIFT", 0)))
    a.set_xlim(-5, 41)
    a.set_ylim(-1.5, 7.5)
    a.set_aspect("equal")
    a.set_xlabel("axial section at the aft lug hole (mm); grey = servo case, tan = pedestal")
    a.text(-4.5, -1.2, "red: screw load 6.1 lbf (27.2 N) design, toward the case;"
           " green: case reaction when the end clearance is 0", fontsize=8)
    a = ax[0, 1]
    clr = [float(r["overrides"]["NSV_LUG_END_CLR"]) for r in DATA]
    bars(a, clr, [(0.3, "SLS tolerance 0.3")], "mm", "case-end clearance under the lugs (mm)")
    a.text(0.02, -0.18, "0 = sand-to-fit; the case end bears on the pedestal",
           transform=a.transAxes, fontsize=8)
    a = ax[0, 2]
    w = [r["wall_mesh_mm"]["aft"] for r in DATA]
    bars(a, w, LIMITS, "mm", "hole-to-pocket wall, nominal; whisker = -0.3 mm tolerance (mm)")
    for i, (r, v) in enumerate(zip(DATA, w)):
        lo = v - TOL
        hi = v + (TOL if float(r["overrides"]["NSV_LUG_END_CLR"]) >= TOL else 0.0)
        a.plot([max(lo, 0), hi], [i, i], color="k", lw=1.5)
    a = ax[1, 0]
    web = [r["esc_web_mm"] for r in DATA]
    bars(a, web, [(2.6, "K1 web 2.6")], "mm", "servo cuts to ESC A cuts, render (mm)")
    a.text(0.02, -0.18, "no option changes the drive cuts but the bore; spread = sampling noise",
           transform=a.transAxes, fontsize=8)
    a = ax[1, 1]
    bars(a, [r["pedestal_g"] for r in DATA], [], "g", "both pedestals, per nacelle (g)")
    a = ax[1, 2]
    a.axis("off")
    a.text(0.05, 0.5, "Internal only: every option is inside the pod.\nOML unchanged.",
           fontsize=13, va="center")
    fig.suptitle("Brief L - CM07 lug-hole wall (J1a drive)", fontsize=15, fontweight="bold")
    fig.text(0.5, 0.005, "Analytical, unreviewed - ENGINEERING REVIEW REQUIRED", ha="center",
             color="#c0392b")
    fig.tight_layout(rect=(0, 0.02, 1, 0.96))
    fig.savefig(OUT, dpi=90)
    print("wrote", OUT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
