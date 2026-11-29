#!/usr/bin/env python3
"""brief_j_aft_lug_fig.py -- Brief J figure: retaining the KST CM07's aft lug in the F1-B drive.

Six-check sheet for docs/THEME_N_DECISION_BRIEFS.md Brief J (owner request 2026-11-29).  Every
input below is a measured or computed value with its source; nothing is typed from memory.

Options
  J1a  Re-solved F1-B with floor pedestals under both lugs (search --lug-z-min 117.4
       --keepout-extra 2.5 --seed 2); servo cover-to-ESC-A buffer 8 mm (owner rule 10 mm).
  J1b  Same drive and pedestals; keep the 10 mm buffer by ending ESC A's logic bay 2 mm sooner
       (Z 105.4 -> 103.4); re-issue Open-Secure-ESC #23.
  J2   Keep the committed F1-B (b55ce29c); pedestal under the forward lug only; a pad on the inside
       of the servo cover holds the aft end down.

Sources
  Drive figures: tools/nozzle64_f1_drive.py solve()/checks()/forces() on each design (2026-11-29).
  Walls and pedestal volume: F1 pod renders (P64_NOZ_LAYOUT="F1"), trimesh signed distance from
    the servo cut set to esc_bay_cut(), and pod volume with NSV_PEDESTALS [1,1] minus [0,0].
  CM07: stall 1.80 kgf.cm at 6.0 V, holes on 24.5 mm, mass 7 g +/-10 % (KST sheet 2026-05,
    REF-ACT-006; avionics/datasheets/extracted/KST_CM07.json).
  ESC A areas per face: rigid-panel outline vs the printed covers (WBS NAC-64-ESC-OUTLINE,
    nacelle64_esc_outline.py): power 1,440, logic 1,035 mm2.  70 A need per face: power 1,198
    (2,396 both faces, Open-Secure-ESC builds/6s/70A/.../README sec. 4.2, bus wire), logic 1,282
    (issue #23).  The 2 mm logic-bay cut is charged to the 14 mm signal panel only (the power panel
    carries no board at Z 100-105): ESTIMATE.

Usage:  /usr/bin/python3 tools/brief_j_aft_lug_fig.py [--out docs/figures/brief_j_aft_lug.png]

Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP (GitHub Stab-Rabbit-coding) -- owner direction.
AI note: Figure tool by Claude (Claude Opus 5.5, Anthropic), 2026-11-29, per AGENTS.md sec. 3.
         ENGINEERING REVIEW REQUIRED before any result is applied.
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""

from __future__ import annotations

import argparse
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyArrowPatch, Rectangle  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
LBF = 4.448222
OPTS = ["J1a", "J1b", "J2"]
COL = {"J1a": "#2e86c1", "J1b": "#17a589", "J2": "#ca6f1e"}

# ── measured / computed inputs (see the docstring) ──────────────────────────────────────────────
T_STALL = 1.80 * 0.0980665          # N.m, 6.0 V
HOLE_S = 24.5e-3                    # m, lug hole spacing
F_LINK = {"J1a": 9.74, "J1b": 9.74, "J2": 10.10}         # N, peak link force at the horn
DC = {"J1a": 26.1, "J1b": 26.1, "J2": 25.9}             # deg from dead centre, worst joint
SWEEP = {"J1a": 108.9, "J1b": 108.9, "J2": 109.1}       # deg servo sweep (gate 115)
CONT_CLOSED = {"J1a": 1.30, "J1b": 1.30, "J2": 1.30}    # continuous margin at closed (gate 1)
STALL = {"J1a": 1.81, "J1b": 1.81, "J2": 1.78}          # 6 V stall margin, worst (gate 1)
WALL_BAY = {"J1a": 2.57, "J1b": 2.57, "J2": 2.23}       # mm, servo pocket to ESC A bay cut
BOSS_CLASH = {"J1a": 0, "J1b": 0, "J2": 0}              # J2 has no aft pedestal (444 if it did)
PED_G = {"J1a": 0.28, "J1b": 0.28, "J2": 0.13}          # g; J2 = forward pedestal, half of J0's
PAD_G = {"J1a": 0.0, "J1b": 0.0, "J2": 0.10}            # g, ESTIMATE (cover pad)
BUFFER = {"J1a": 8.0, "J1b": 10.0, "J2": 10.0}          # mm, servo cover to ESC A logic bay
CASE_GAP = 0.6                                           # mm, pocket clearance (NSV_CLR)
ESC_A = {"power": 1440 - 1198, "logic": 1035 - 1282}     # mm2 per face
CUT_J1B = 2.0 * 14.0                                     # mm2 per face, ESTIMATE


def screw_force(opt: str) -> float:
    """Worst lug-screw shear (N): half the link force plus the stall couple across the holes; J2's
    single forward screw takes the whole link force plus the couple (aft end reacts on the wall)."""
    couple = T_STALL / HOLE_S
    return (F_LINK[opt] if opt == "J2" else F_LINK[opt] / 2) + couple


def lbf(n: float) -> str:
    return f"{n / LBF:.2f} lbf ({n:.1f} N)"


def bars(ax, vals: dict, limit: float, unit: str, title: str, higher_ok=True, fmt="{:.2f}"):
    y = range(len(OPTS))
    for i, o in enumerate(OPTS):
        v = vals[o]
        ok = v >= limit if higher_ok else v <= limit
        ax.barh(i, v, color=COL[o] if ok else "#c0392b", alpha=0.85)
        ax.text(v, i, " " + fmt.format(v) + f" {unit}", va="center", fontsize=9)
    ax.axvline(limit, color="k", ls="--", lw=1)
    ax.text(limit, len(OPTS) - 0.4, f" limit {limit:g} {unit}", fontsize=8)
    ax.set_yticks(list(y))
    ax.set_yticklabels(OPTS)
    ax.set_title(title, fontsize=9, loc="left")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, default=REPO / "docs/figures/brief_j_aft_lug.png")
    a = ap.parse_args(argv)
    fig, ax = plt.subplots(2, 3, figsize=(19, 11.5))
    fig.suptitle("Brief J -- retaining the KST CM07 aft lug (F1-B nozzle drive, starboard)   "
                 "ANALYTICAL; ENGINEERING REVIEW REQUIRED", fontsize=12, fontweight="bold")

    # 1 Statics: free-body diagram of the servo, lug screws reacting the link force and stall couple
    p = ax[0, 0]
    p.add_patch(Rectangle((-10.25, 0), 20.5, 19, fc="#d5d8dc", ec="k"))
    p.add_patch(Rectangle((-14.25, 13.4 - 1.2), 28.5, 1.2, fc="#808b96", ec="k"))
    for x, lab in ((-12.25, "fwd screw"), (12.25, "aft screw")):
        p.plot([x], [12.8], "ko")
        p.text(x, 15.2, lab, ha="center", fontsize=8)
    p.add_patch(FancyArrowPatch((5.26, 19), (5.26 + 9, 19), arrowstyle="-|>", mutation_scale=15,
                                color="#c0392b", lw=2))
    p.text(6, 21, f"link {lbf(F_LINK['J1a'])} at the horn", fontsize=8, color="#c0392b")
    p.text(-14, -4, f"stall couple {T_STALL * 1000 / 112.985:.2f} lbf.in ({T_STALL:.3f} N.m) "
           f"over {HOLE_S * 1000:.1f} mm = {lbf(T_STALL / HOLE_S)} per screw", fontsize=8)
    for i, o in enumerate(OPTS):
        p.text(-14, -7 - 2.4 * i, f"{o}: worst screw {lbf(screw_force(o))}"
               + ("  (single screw; aft end on the pocket wall)" if o == "J2" else ""),
               fontsize=8, color=COL[o])
    p.text(-14, 24, "inertia at n = 10: 7 g -> 0.15 lbf (0.69 N), negligible", fontsize=8)
    p.set_xlim(-16, 24)
    p.set_ylim(-15, 27)
    p.set_aspect("equal")
    p.axis("off")
    p.set_title("1 Statics and dynamics -- CM07 free body (lug plane)", fontsize=9, loc="left")

    # 2 Function: drive margins (dead centre)
    bars(ax[0, 1], DC, 20.0, "deg", "2 Function -- worst joint angle from dead centre\n"
         f"sweep {SWEEP['J1a']:.1f}/{SWEEP['J1b']:.1f}/{SWEEP['J2']:.1f} deg (<= 115); closed "
         f"continuous {CONT_CLOSED['J1a']:.2f}; 6 V stall {STALL['J1a']:.2f}/{STALL['J2']:.2f}",
         fmt="{:.1f}")

    # 3 Structural: wall from the servo pocket to ESC A's bay cut
    bars(ax[0, 2], WALL_BAY, 2.0, "mm", "3 Structural -- measured wall, servo pocket to\n"
         "ESC A bay cut (AGENTS.md sec. 7: 2.0 mm)")
    ax[0, 2].text(0.02, -0.85, "All options: an M2 heat-set insert (dia 3.2) breaks 0.2 mm into\n"
                  "the case pocket at each lug hole -> dia 1.6 pilot, thread-forming M2",
                  fontsize=8, transform=ax[0, 2].get_yaxis_transform())

    # 4 Mechanism: aft retention and play
    m = ax[1, 0]
    play = {o: 0.0 if o != "J2" else math.degrees(math.atan(CASE_GAP / (HOLE_S * 1000)))
            for o in OPTS}
    bars(m, play, 0.5, "deg", "4 Mechanism -- servo rotation free under stall torque\n"
         f"(case clearance {CASE_GAP} mm); pedestal clashes with the sweep: "
         + "/".join(str(BOSS_CLASH[o]) for o in OPTS), higher_ok=False)

    # 5 Weight and balance
    wb = {o: PED_G[o] + PAD_G[o] for o in OPTS}
    bars(m.figure.axes[4], wb, 1.0, "g", "5 Weight and balance -- added per nacelle\n"
         "(pedestals measured, pad ESTIMATE); pivot converges after S5", higher_ok=False)

    # 6 ESC fit and canonical shape
    e = ax[1, 2]
    esc = {o: ESC_A["power"] + ESC_A["logic"] - (CUT_J1B if o == "J1b" else 0) for o in OPTS}
    bars(e, esc, 0.0, "mm2", "6 Canonical shape / ESC fit -- OML unchanged in all;\n"
         "ESC A area margin per face (70 A, bus wire), buffer", fmt="{:+.0f}")
    for i, o in enumerate(OPTS):
        e.text(e.get_xlim()[0], i - 0.3, f"  buffer {BUFFER[o]:.0f} mm", fontsize=8)

    fig.tight_layout(rect=(0, 0, 1, 0.96))
    a.out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(a.out, dpi=90)
    print(f"wrote {a.out}")
    for o in OPTS:
        print(o, f"screw {screw_force(o):.1f} N, esc {esc[o]:+.0f} mm2, mass {wb[o]:.2f} g, "
              f"play {play[o]:.2f} deg")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
