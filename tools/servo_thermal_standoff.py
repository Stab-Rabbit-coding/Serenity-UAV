#!/usr/bin/env python3
"""servo_thermal_standoff.py -- ESTIMATED thermal standoff between ESC A's power bay and the CM07.

WHY THIS EXISTS
---------------
Owner, 2026-11-30: "Remove unnecessary standoff limitations ... only legitimately required spacing
... includes best estimate thermal requirements ... labeled appropriately."  ESC A's power bay sits
BESIDE the F1 servo pocket (Brief K).  This tool estimates the wall t between them that keeps the
CM07 case at or below its rated maximum, so any thermal standoff is a number with a basis, not a
buffer.  EVERY RESULT IS AN ESTIMATE.

MODEL (steady state, one node = the CM07 case)
  T_case = (sum G_i T_i + P) / sum G_i, three paths, each through the 0.6 mm air gap round the case:
  1. to ESC A's power-bay air, through the PA CF wall t (the standoff being sized);
     face = the case's -az side, L x W;
  2. to the fan duct, through the 1.7 mm pocket floor (r 36.4 - 34.7), duct-side forced convection
     (flat plate at the hover duct velocity, nacelle_esc_thermal.py functions); face = L x H;
  3. to outside air, through the 1.6 mm servo cover; face = L x H.
  The air gaps are conduction only (no internal convection or radiation): conservative.

INPUTS -- labelled
  CM07: L 20.5, W 7.5, H 19.0 mm; operating max 65 C (149 F) [REF-ACT-006, KST_CM07.json].
  Servo holding dissipation 1.27 W: Brief D upper value (ESTIMATE).
  ESC A power-bay air 71.3 C at 25 C ambient: Open-Secure-ESC issue #23 (ESTIMATE, analytical, on
    the pre-correction skin; the repo optimiser gives 68.1 C -- the higher is used).  Scaled with
    ambient: T_bay = 71.3 + (T_amb - 25).
  Ambient 40 C (104 F): ASSUMED hot day, the repo's other thermal tool's value
    (node_thermal_forced_air.py, owner to confirm BAYA-FWD-T2).  Duct air = ambient (ASSUMED).
  Outside h: hover 8 W/m2K (ASSUMED, near-still air); 40 kt cruise from the flat-plate correlation.
  PA CF through-plane k: not published -> swept 0.15-1.2 W/m.K, as nacelle_esc_thermal.py does.

Usage:  /usr/bin/python3 tools/servo_thermal_standoff.py [--t-amb 40] [--json OUT]

Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP (GitHub Stab-Rabbit-coding) -- owner direction.
AI note: Tool by Claude (Claude Opus 5.5, Anthropic), 2026-11-30, per AGENTS.md sec. 3.
         ESTIMATE; ENGINEERING REVIEW REQUIRED before any result is applied.
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nacelle_esc_thermal as et  # noqa: E402

L, W, H = 20.5e-3, 7.5e-3, 19.0e-3      # m, CM07 body
T_MAX = 65.0                            # C, CM07 operating max
P_SERVO = 1.27                          # W, holding (ESTIMATE, Brief D)
T_BAY_25 = 71.3                         # C at 25 C ambient (ESTIMATE, issue #23)
GAP = 0.6e-3                            # m, case clearance (NSV_CLR)
T_FLOOR, T_COVER = 1.7e-3, 1.6e-3       # m
H_HOVER_OUT = 8.0                       # W/m2K, ASSUMED
V_CRUISE = 40 * 0.514444                # m/s (40 kt)


PAD_T = 0.5e-3                          # m, thermal pad (variant "pad"), k = et.K_TIM (typical)


def path(k: float, t: float, area: float, h: float | None, pad: bool = False) -> float:
    """Conductance (W/K): air gap (or a thermal pad) + PA CF wall t + optional convection h."""
    r = (PAD_T / (et.K_TIM * area) if pad else GAP / (et.K_AIR * area)) + t / (k * area)
    if h:
        r += 1.0 / (h * area)
    return 1.0 / r


def case_temp(k: float, t_wall: float, t_amb: float, h_out: float, pad: bool = False) -> float:
    h_duct, _, _ = et.h_flat_plate(et.duct_velocity(), L)
    g_bay = path(k, t_wall, L * W, None)            # bay air reached through the wall alone
    g_duct = path(k, T_FLOOR, L * H, h_duct, pad)   # pad variant: case seated on the floor
    g_out = path(k, T_COVER, L * H, h_out)
    t_bay = T_BAY_25 + (t_amb - 25.0)
    return (g_bay * t_bay + g_duct * t_amb + g_out * t_amb + P_SERVO) / (g_bay + g_duct + g_out)


def min_wall(k: float, t_amb: float, h_out: float, pad: bool = False) -> float | None:
    """Smallest wall (mm) keeping the case <= T_MAX; None if even 20 mm does not."""
    for tw in [x / 10 for x in range(5, 201)]:
        if case_temp(k, tw * 1e-3, t_amb, h_out, pad) <= T_MAX:
            return tw
    return None


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--t-amb", type=float, default=40.0)
    ap.add_argument("--json", type=Path)
    a = ap.parse_args(argv)
    h_cruise, _, _ = et.h_flat_plate(V_CRUISE, 0.04)
    h_duct, _, _ = et.h_flat_plate(et.duct_velocity(), L)
    out = {"t_amb_C": a.t_amb, "h_duct": h_duct, "h_cruise_out": h_cruise, "rows": []}
    print(f"ESTIMATE -- CM07 case vs ESC A power-bay wall t; ambient {a.t_amb:.0f} C "
          f"({a.t_amb * 9 / 5 + 32:.0f} F, ASSUMED); bay air "
          f"{T_BAY_25 + a.t_amb - 25:.1f} C; duct h {h_duct:.0f} W/m2K")
    print(f"{'k W/mK':>7} {'case @2.0 hover':>16} {'case @3.0 hover':>16} {'min wall hover':>15}"
          f" {'min wall cruise':>16}")
    for k in (0.15, 0.25, 0.45, 0.8, 1.2):
        t2 = case_temp(k, 2.0e-3, a.t_amb, H_HOVER_OUT)
        t3 = case_temp(k, 3.0e-3, a.t_amb, H_HOVER_OUT)
        mh, mc = min_wall(k, a.t_amb, H_HOVER_OUT), min_wall(k, a.t_amb, h_cruise)
        out["rows"].append({"k": k, "case_2mm_hover": t2, "case_3mm_hover": t3,
                            "min_wall_hover_mm": mh, "min_wall_cruise_mm": mc})
        print(f"{k:7.2f} {t2:16.1f} {t3:16.1f} {str(mh):>15} {str(mc):>16}")
    print("variant: case seated on the duct-cooled floor through a 0.5 mm pad (k 3, typical)")
    print(f"{'k W/mK':>7} {'case @2.0 hover':>16} {'case @3.0 hover':>16} {'min wall hover':>15}")
    for k in (0.15, 0.25, 0.45, 0.8, 1.2):
        t2 = case_temp(k, 2.0e-3, a.t_amb, H_HOVER_OUT, True)
        t3 = case_temp(k, 3.0e-3, a.t_amb, H_HOVER_OUT, True)
        mh = min_wall(k, a.t_amb, H_HOVER_OUT, True)
        out["rows"].append({"variant": "pad", "k": k, "case_2mm_hover": t2,
                            "case_3mm_hover": t3, "min_wall_hover_mm": mh})
        print(f"{k:7.2f} {t2:16.1f} {t3:16.1f} {str(mh):>15}")
    if a.json:
        a.json.write_text(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
