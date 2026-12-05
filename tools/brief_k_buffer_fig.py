#!/usr/bin/env python3
"""brief_k_buffer_fig.py -- Brief K figure: grounding the servo-cover-to-ESC-A standoff.

Owner question 2026-11-29: "I can't remember the reason for the 10 mm buffer. Is there a first
principles reason for it or is it arbitrary?"  This sheet shows the axial stack between ESC A's
logic board and the CM07 servo's cover opening built from sourced terms, the ways the 10 mm has
been read, and where J1a / J2 (Brief J) land.  Every term carries its source below.

Sources
  Origin of the 10 mm: WBS NAC-64 2026-10-04 follow-up ("owner: Z buffer for unfinished linkage";
    keep-out "from Z 128 (pocket 138, minus a 10 mm buffer)"), CLAUDE-MEMORY.md ("a 10 mm buffer
    for the unfinished linkage"), carried into tools/esc70_design_f1.json ("cover 4 mm ahead,
    10 mm owner buffer -> Z 107.35").
  ESC A logic board end Z 105.4: nacelle_pod_64mm_tandem.scad ESC_BAYS (G1).
  ESC cover landing band 8.0 mm: ESC_LEDGE_W (pod SCAD); the opening ends at board end + 8.0.
  Skin web >= 2.0 mm: AGENTS.md sec. 7 (SLS walls, category not stated).
  SLS tolerance +/-0.3 mm per edge: docs/MATSPEC_SLS_PA_CF.md (design value until the bureau states
    its own; uncited there).
  Running clearance 0.6 mm: NSV_CLR (nacelle_nozzle_servo_64mm.scad).
  CM07 operating -10..+65 C: KST CM07 sheet 2026-05 [REF-ACT-006] (KST_CM07.json).
  ESC A channel 71.3 C: Open-Secure-ESC issue #23 (G1, analytical, UNVERIFIED, on the pre-correction
    skin).
  Lug stations: J1a 117.4 (docs/figures/brief_j/design_J1a.json), J2 119.4 (committed F1-B).

Usage:  /usr/bin/python3 tools/brief_k_buffer_fig.py [--out docs/figures/brief_k_buffer.png]

Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP (GitHub Stab-Rabbit-coding) -- owner direction.
AI note: Figure tool by Claude (Claude Opus 5.5, Anthropic), 2026-11-30, per AGENTS.md sec. 3.
         ENGINEERING REVIEW REQUIRED before any result is applied.
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
BOARD_END = 105.4
LEDGE = 8.0
WEB = 2.0
TOL = 0.3
CLR = 0.6
KEEPOUT = 107.35
LUG = {"J1a": 117.4, "J2": 119.4}
CM07_MAX_C, ESC_A_C = 65.0, 71.3


def stack() -> dict:
    esc_open = BOARD_END + LEDGE
    opening_min = esc_open + WEB + 2 * TOL  # both rebate edges can move (review cycle 1, M2)
    return {
        "esc_open": esc_open,
        "opening_min": opening_min,
        "lug_min_grounded": opening_min + CLR,
        "lug_min_10_to_board": BOARD_END + 10.0 + CLR,
        "lug_min_10_to_keepout": KEEPOUT + 10.0 + CLR,
    }


def f2c(c: float) -> str:
    return f"{c * 9 / 5 + 32:.0f} F ({c:.1f} C)"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, default=REPO / "docs/figures/brief_k_buffer.png")
    a = ap.parse_args(argv)
    s = stack()
    fig, ax = plt.subplots(2, 3, figsize=(19, 11.5))
    fig.suptitle("Brief K -- servo cover to ESC A standoff, from first principles   "
                 "ANALYTICAL; ENGINEERING REVIEW REQUIRED", fontsize=12, fontweight="bold")

    # 1+2 (wide) Function / structural: the axial stack (nacelle Z, mm)
    ax[0, 0].remove()
    ax[0, 1].remove()
    p = fig.add_subplot(2, 3, (1, 2))
    y = 0
    segs = [(BOARD_END, s["esc_open"], "#aed6f1", f"ESC A cover landing band {LEDGE:.1f} mm"),
            (s["esc_open"], s["esc_open"] + WEB, "#7f8c8d", f"land {WEB:.1f} mm (sec. 7)"),
            (s["esc_open"] + WEB, s["opening_min"], "#f5b041", f"SLS tol 2 x {TOL} mm"),
            (s["opening_min"], s["lug_min_grounded"], "#f9e79f", f"clearance {CLR} mm")]
    for i, (z0, z1, c, lab) in enumerate(segs):
        p.barh(y, z1 - z0, left=z0, color=c, ec="k")
        yl = 0.45 if i == 0 else 0.45 + 0.35 * i
        p.annotate(lab, ((z0 + z1) / 2, y + 0.4), (z0 if i else (z0 + z1) / 2, y + 0.6 + yl),
                   ha="center" if i == 0 else "right", fontsize=8,
                   arrowprops=None if i == 0 else {"arrowstyle": "-", "lw": 0.6})
    p.axvline(BOARD_END, color="#2e86c1", lw=2)
    p.text(BOARD_END, 1.2, "ESC A logic\nboard end\nZ 105.4", ha="center", fontsize=8)
    marks = [(s["lug_min_grounded"], "grounded: lug >= Z %.1f" % s["lug_min_grounded"], "#117a65"),
             (s["lug_min_10_to_board"], "10 mm to board: lug >= Z %.1f" % s["lug_min_10_to_board"],
              "#6c3483"),
             (s["lug_min_10_to_keepout"],
              "10 mm to keep-out line Z 107.35: lug >= Z %.2f" % s["lug_min_10_to_keepout"],
              "#c0392b")]
    for i, (z, lab, c) in enumerate(marks):
        p.axvline(z, color=c, ls="--")
        p.text(z, -1.0 - 0.45 * i, " " + lab, color=c, fontsize=8)
    for nm, z in LUG.items():
        p.plot([z], [0], "kv", ms=11)
        p.text(z, 0.55, f"{nm} lug\nZ {z}", ha="center", fontsize=9)
    p.set_xlim(103, 122)
    p.set_ylim(-2.6, 2.0)
    p.set_yticks([])
    p.set_xlabel("nacelle Z from the intake face, mm")
    p.set_title("2 Function / 3 Structural -- axial stack, ESC A logic board -> servo lug "
                "(terms sourced in brief_k_buffer_fig.py)", fontsize=9, loc="left")

    # 1 Statics: the web is a skin web between two cover openings -- statics owned by the skin study
    q = ax[0, 2]
    q.axis("off")
    q.text(0, 0.95, "1 Statics and dynamics", fontsize=10, fontweight="bold", va="top")
    q.text(0, 0.82, "The 2.0 mm land sits between two cover rebates over continuous\n"
           "skin and carries no screw load (each cover lands on its own rebate).\n"
           "Its failure modes are edge chipping and cover-edge bearing during\n"
           "removal: not computed (no cited allowable).  2.0 mm is a\n"
           "convention (AGENTS.md sec. 7), not a derived load requirement.",
           fontsize=9, va="top")

    # 4 Mechanism: lug-to-opening clearance and servo removal
    r = ax[1, 0]
    r.axis("off")
    r.text(0, 0.95, "4 Mechanism", fontsize=10, fontweight="bold", va="top")
    r.text(0, 0.82, f"The servo lifts out radially through its opening: the opening starts\n"
           f"{CLR} mm ahead of the forward lug (NSV_CLR).  Brief J cycle-2 review: both\n"
           "options lift out (lift.py).  Moving parts never cross the web.", fontsize=9,
           va="top")

    # 5 Thermal (not an axial-standoff driver, but the real proximity risk)
    t = ax[1, 1]
    t.barh([1, 0], [ESC_A_C, CM07_MAX_C], color=["#c0392b", "#2e86c1"])
    t.set_yticks([1, 0])
    t.set_yticklabels(["ESC A power channel\n(issue #23, UNVERIFIED)", "CM07 operating max"])
    for yy, v in ((1, ESC_A_C), (0, CM07_MAX_C)):
        t.text(v, yy, " " + f2c(v), va="center", fontsize=9)
    t.set_xlim(0, 90)
    t.set_xlabel("C")
    t.set_title("5 Thermal -- channel AIR estimate, not a case temperature (ESTIMATE);\n"
                "case model: tools/servo_thermal_standoff.py (standoff audit)", fontsize=9,
                loc="left")

    # 6 Weight and balance / canonical shape
    u = ax[1, 2]
    u.axis("off")
    u.text(0, 0.95, "6 Weight and balance / canonical shape", fontsize=10, fontweight="bold",
           va="top")
    u.text(0, 0.82, "No mass or OML change: the rule moves no material, it sets\n"
           "where the servo may sit.  Its effect is through Brief J's choice\n"
           "(J1a vs J2) and any re-solve.", fontsize=9, va="top")

    fig.tight_layout(rect=(0, 0, 1, 0.96))
    a.out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(a.out, dpi=90)
    print(f"wrote {a.out}")
    for k, v in s.items():
        print(f"{k}: Z {v:.2f}")
    for nm, z in LUG.items():
        print(f"{nm}: web to ESC opening {z - CLR - s['esc_open']:.2f} mm; "
              f"10 mm to board {'pass' if z >= s['lug_min_10_to_board'] else 'FAIL'}, "
              f"10 mm to keep-out {'pass' if z >= s['lug_min_10_to_keepout'] else 'FAIL'}, "
              f"grounded {'pass' if z >= s['lug_min_grounded'] else 'FAIL'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
