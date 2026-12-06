#!/usr/bin/env python3
"""brief_j_aft_lug_fig.py -- Brief J figure: retaining the KST CM07's aft lug in the F1-B drive.

Six-check sheet for docs/THEME_N_DECISION_BRIEFS.md Brief J (owner request 2026-11-29).  Every
input below is a measured or computed value with its source; nothing is typed from memory.

Options (re-issued 2026-12-05 under Brief K K1, CLR 0.6, with the distance web gate)
  J1a  Re-solved F1-B with floor pedestals under both lugs (tools/nozzle64_f1b_search.py
       --lug-z-min 117.4 --keepout-extra 2.5 --seed 2, the 2026-11-29 search); forward land
       3.4 mm under K1.
  J2   Keep the committed F1-B (b55ce29c); pedestal under the forward lug only; a pad on the inside
       of the servo cover holds the aft end down.

Sources
  Drive figures: docs/figures/brief_j/drive_<option>.json, written by tools/nozzle64_f1_drive.py
    --json (J1a: --design design_J1a.json; J2: committed DESIGN, --pedestals 1,0), read below.
  Walls and pedestal volume: docs/figures/brief_j/measure_<option>.json, written by
    tools/brief_j_measure.py on the F1 pod render (read below, not typed).
  CM07: stall 1.80 kgf.cm at 6.0 V, holes on 24.5 mm, mass 7 g +/-10 % (KST sheet 2026-05,
    REF-ACT-006; avionics/datasheets/extracted/KST_CM07.json).
  ESC A areas per face: rigid-panel outline vs the printed covers (WBS NAC-64-ESC-OUTLINE,
    nacelle64_esc_outline.py): power 1,440, logic 1,035 mm2.  70 A need per face: power 1,198
    (2,396 both faces, Open-Secure-ESC builds/6s/70A/.../README sec. 4.2, bus wire), logic 1,282
    (issue #23).  Neither option changes the bays.
  J2 ring error: body turning atan(0.6 / 24.5) about the forward screw moves the shaft 0.43 mm
    sideways; re-solving the chain with the link set at closed gives 1.29 deg of ring at open.

Usage:  /usr/bin/python3 tools/brief_j_aft_lug_fig.py [--out docs/figures/brief_j_aft_lug.png]

Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP (GitHub Stab-Rabbit-coding) -- owner direction.
AI note: Figure tool by Claude (Claude Opus 5.5, Anthropic), 2026-11-29, per AGENTS.md sec. 3.
         ENGINEERING REVIEW REQUIRED before any result is applied.
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyArrowPatch, Rectangle  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
LBF = 4.448222
OPTS = ["J1a", "J2"]
COL = {"J1a": "#2e86c1", "J2": "#ca6f1e"}
MEAS = {o: json.loads((REPO / f"docs/figures/brief_j/measure_{o}.json").read_text()) for o in OPTS}

# ── computed inputs (see the docstring) ─────────────────────────────────────────────────────────
T_STALL = 1.80 * 0.0980665          # N.m, 6.0 V
HOLE_S = 24.5e-3                    # m, lug hole spacing
DRV = {o: json.loads((REPO / f"docs/figures/brief_j/drive_{o}.json").read_text()) for o in OPTS}
F_LINK = {o: DRV[o]["forces_peak"]["F_link"] for o in OPTS}          # N, peak link force at horn
DC = {o: min(DRV[o]["dead_centre_margin_deg"].values()) for o in OPTS}  # deg, worst joint
SWEEP = {o: DRV[o]["servo_sweep_deg"] for o in OPTS}                 # deg servo sweep (gate 115)
CONT_CLOSED = {o: DRV[o]["cont_margin_closed"] for o in OPTS}        # continuous at closed (gate 1)
STALL = {o: DRV[o]["stall6_margin_min"] for o in OPTS}               # 6 V stall, worst (gate 1)
WALL_BAY = {o: MEAS[o]["wall_to_esc_bay_mm"] for o in OPTS}
PED_G = {o: MEAS[o]["pedestal_g"] for o in OPTS}
PAD_G = {"J1a": 0.0, "J2": 0.10}              # g, ESTIMATE (cover pad)
# Brief K K1 (2026-11-30): forward land = servo opening edge (forward lug - NSV_CLR 0.6) to ESC A's
# logic-bay cover rebate edge, Z 113.4; forward lug = shaft Z - (L - stub) + L / 2 - lugs / 2.
LUG_FWD = {o: DRV[o]["design"]["servo_shaft_z_mm"] - (20.5 - 4.99) + 20.5 / 2 - 28.5 / 2
           for o in OPTS}
LAND = {o: LUG_FWD[o] - 0.6 - 113.4 for o in OPTS}
WEB_K1 = 2.0 + 2 * 0.3                        # mm, Brief K K1 web (land + 2 x SLS tolerance)
RING_ERR = {"J1a": 0.0, "J2": 1.29}           # deg of ring at open if the body shifts wall to wall
ESC_A = {"power": 1440 - 1198, "logic": 1035 - 1282}   # mm2 per face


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
         f"sweep {SWEEP['J1a']:.1f}/{SWEEP['J2']:.1f} deg (<= 115); closed "
         f"continuous {CONT_CLOSED['J1a']:.2f}; 6 V stall {STALL['J1a']:.2f}/{STALL['J2']:.2f}",
         fmt="{:.1f}")

    # 3 Structural: wall from the servo pocket to ESC A's bay cut
    bars(ax[0, 2], WALL_BAY, WEB_K1, "mm", "3 Structural -- measured web, servo cuts to\n"
         "ESC A bay cut (Brief K K1: 2.0 land + 2 x 0.3 = 2.6 mm)")
    ax[0, 2].text(0.02, -0.85, "Both: dia 1.6 pilots for a thread-forming M2 (a dia 3.2\n"
                  "heat-set insert breaks 0.2 mm into the case pocket)", fontsize=8,
                  transform=ax[0, 2].get_yaxis_transform())

    # 4 Mechanism: aft retention and play
    m = ax[1, 0]
    bars(m, RING_ERR, 0.5, "deg", "4 Mechanism -- ring error at open if the servo body moves\n"
         "across its 0.6 mm clearance (0.5 deg line ASSUMED); pedestal clashes 0 / 0",
         higher_ok=False)

    # 5 Weight and balance
    wb = {o: PED_G[o] + PAD_G[o] for o in OPTS}
    bars(m.figure.axes[4], wb, 1.0, "g", "5 Weight and balance -- added per nacelle\n"
         "(pedestals measured, pad ESTIMATE); pivot converges after S5", higher_ok=False)

    # 6 ESC fit and canonical shape
    e = ax[1, 2]
    esc = {o: ESC_A["power"] + ESC_A["logic"] for o in OPTS}
    bars(e, esc, 0.0, "mm2", "6 Canonical shape / ESC fit -- OML unchanged in all;\n"
         "ESC A area margin per face (70 A, bus wire); forward land (K1 >= 2.6)",
         fmt="{:+.0f}")
    for i, o in enumerate(OPTS):
        e.text(e.get_xlim()[0], i - 0.3, f"  forward land {LAND[o]:.1f} mm", fontsize=8)

    fig.tight_layout(rect=(0, 0, 1, 0.96))
    a.out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(a.out, dpi=90)
    print(f"wrote {a.out}")
    for o in OPTS:
        print(o, f"screw {screw_force(o):.1f} N, esc {esc[o]:+.0f} mm2, mass {wb[o]:.2f} g, "
              f"wall {WALL_BAY[o]:.2f} mm, land {LAND[o]:.1f} mm, ring {RING_ERR[o]:.2f} deg")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
