#!/usr/bin/env python3
"""nozzle64_f1b_search.py -- re-solve the F1-B nozzle drive with the CM07 lugs in the case model.

WHY THIS EXISTS
---------------
The 2026-11-22 F1-B search boxed only the CM07 body.  The published drawing (KST CM07 sheet
2026-05, REF-ACT-006) adds mounting lugs 28.5 mm over (4 mm past each body end); the aft lug then
ran through the bellcrank (394 arm samples, 2026-11-29).  Moving the servo 4 mm forward cleared it
but pushed the servo keep-out 6 mm into ESC A's logic bay.  Owner direction 2026-11-29: re-solve
F1-B.  The original search code was not committed; this is its repeatable replacement.

METHOD
  Differential evolution (scipy) over the 11 DESIGN variables of tools/nozzle64_f1_drive.py.
  Every gate that tool applies is a penalty (sweep <= 115 deg, >= 20 deg from dead centre at every
  joint, ear transmission <= 60 deg, continuous and 6 V stall margins >= 1 at the stroke ends,
  inside skin and cover, outside the pocket floor, forward of the housing, rod only in the ear
  window, push only, monotonic, servo body and lugs >= 2 mm from the housing, zero body or lug
  clearance violations, every servo-to-ESC web >= 2.6 mm as a distance on the rendered ESC
  bay cut (nozzle64_f1_drive.esc_webs, Brief K K1; was a 244/249-298 deg azimuth band until
  2026-12-05, code review P1-2 / P2-1), plus the layout
  limit: the forward lug end at or aft of --lug-z-min (default 116.6: the Brief K stack, see
  main()), so the G1 ESC bays and Open-Secure-ESC issue #23 stand.  Among feasible designs it
  maximises the smallest normalised margin.  The winner is re-checked by nozzle64_f1_drive.main().

Usage:  /usr/bin/python3 tools/nozzle64_f1b_search.py [--lug-z-min 116.6] [--seed 1]
            [--maxiter 300] [--json PATH]

Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP (GitHub Stab-Rabbit-coding) -- owner direction.
AI note: Tool by Claude (Claude Opus 5.5, Anthropic), 2026-11-29, per AGENTS.md sec. 3.
         Analytical; ENGINEERING REVIEW REQUIRED before any result is applied to hardware.
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import differential_evolution

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nozzle64_f1_drive as f  # noqa: E402

KEYS = list(f.DESIGN)
WEB_EXTRA = 0.0  # extra web (mm) beyond the drive tool's WEB_ESC (--web-extra; default 0)
BOUNDS = {
    "pivot_az_deg": (252.0, 292.0),
    "pivot_z_mm": (138.0, 158.0),
    "pivot_r_mm": (36.8, 45.0),  # floor gate (36.4 + 0.2 + parts) is the real limit
    "out_arm_mm": (6.0, 14.0),
    "out_phase_rad": (0.0, 2 * math.pi),
    "in_arm_mm": (6.0, 14.0),
    "in_offset_rad": (-math.pi, math.pi),
    "horn_mm": (5.0, 10.0),
    "horn_closed_rad": (-math.pi, math.pi),
    "servo_az_deg": (252.0, 296.0),
    "servo_shaft_z_mm": (130.0, 156.0),
}


def lug_fwd_z(d: dict[str, float]) -> float:
    """Forward end of the CM07 lugs (body centred on its own length, lugs 'lugs' over)."""
    z0 = d["servo_shaft_z_mm"] - (f.CM07["L"] - f.CM07["stub"])
    return z0 + f.CM07["L"] / 2 - f.CM07["lugs"] / 2


def evaluate(d: dict[str, float], grid, lug_z_min: float) -> tuple[float, float, dict]:
    """(penalty, margin, detail): penalty 0 = every gate met; margin = smallest normalised one."""
    try:
        k = f.solve(d)
        ck = f.checks(k, grid, d)
    except (ValueError, FloatingPointError):
        return 1e6, -1e3, {}
    gas = f.loads(k["ring"])
    req = f.FS * (f.SPRING + gas)
    cont, stall = k["MA"] * f.T_CONT / req, k["MA"] * f.T_STALL6 / req
    dc = min(float(np.min(k[x])) for x in ("dc_out", "dc_in", "dc_horn"))
    aft_z = float(np.max(np.concatenate(
        [f.seg(k["C"], k["O"]), f.seg(k["C"], k["I"]), f.seg(k["H"], k["I"])])[:, 2]))
    viol = sum(ck["case_clearance_violations"].values())
    terms = {
        "sweep": max(0.0, k["servo_sweep_deg"] - 115.0) / 5,
        "dead_centre": max(0.0, 20.0 - dc) / 5,
        "ear_tx": max(0.0, float(np.max(k["ear_tx_deg"])) - 60.0) / 5,
        "cont_closed": max(0.0, 1.0 - cont[0]) * 4,
        "cont_open": max(0.0, 1.0 - cont[-1]) * 4,
        "stall": max(0.0, 1.0 - float(stall.min())) * 4,
        "skin": max(0.0, -ck["min_skin_margin_mm"]),
        "floor": 0.0 if ck["outside_pocket_floor"] else 1.0,
        "housing": max(0.0, aft_z - (f.Z0N - 1.75)) + (0.0 if ck["forward_of_housing"] else 0.2),
        "window": 0.0 if ck["rod_only_in_ear_window"] else 1.0,
        "push": 0.0 if ck["push_only"] else 1.0,
        "monotonic": 0.0 if k["monotonic"] else 2.0,
        "aft_face": max(0.0, 2.0 - ck["servo_aft_face_to_housing_mm"]),
        "case": 0.05 * viol,
        "boss": 0.05 * sum(ck["boss_clearance_violations"].values()),
        "lug_z": max(0.0, lug_z_min - lug_fwd_z(d)),
        "esc_web": max(0.0, WEB_EXTRA - ck["esc_web_margin_mm"]),
    }
    margin = min(
        (dc - 20.0) / 20.0,
        (115.0 - k["servo_sweep_deg"]) / 20.0,
        float(cont[0]) - 1.0,
        float(cont[-1]) - 1.0,
        float(stall.min()) - 1.0,
        ck["min_skin_margin_mm"] / 3.0,
        ck["esc_web_margin_mm"] / 2.0,
    )
    detail = {"terms": terms, "violations": viol, "dc": dc, "sweep": k["servo_sweep_deg"],
              "lug_fwd_z": lug_fwd_z(d), "cont_ends": [float(cont[0]), float(cont[-1])],
              "stall_min": float(stall.min()), "esc_web_margin_mm": ck["esc_web_margin_mm"],
              "aft_face": ck["servo_aft_face_to_housing_mm"]}
    return sum(terms.values()), margin, detail


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    # 116.6 (Brief K, 2026-11-30; standoff audit): ESC A logic board end Z 105.4 + its cover rebate
    # ESC_LEDGE_W 8.0 + a 2.0 mm land (AGENTS.md sec. 7, convention) + 2 x 0.3 mm SLS tolerance +
    # NSV_CLR 0.6 (servo opening ahead of the lug).  Replaces the 10 mm "owner buffer", which was a
    # reserve for the then-undesigned linkage (owner 2026-10-04), not a physical requirement.
    ap.add_argument("--lug-z-min", type=float, default=116.6)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--maxiter", type=int, default=300)
    ap.add_argument("--json", type=Path)
    ap.add_argument("--web-extra", type=float, default=0.0,
                    help="extra servo-to-ESC web (mm) over WEB_ESC; brief_j_measure re-measures it")
    a = ap.parse_args(argv)
    global WEB_EXTRA
    WEB_EXTRA = a.web_extra
    grid = f.oml_grid()

    def cost(x):
        pen, mar, _ = evaluate(dict(zip(KEYS, x)), grid, a.lug_z_min)
        return 100.0 * pen - (min(mar, 1.0) if pen == 0 else 0.0)

    x0 = np.array([min(max(f.DESIGN[k], BOUNDS[k][0]), BOUNDS[k][1]) for k in KEYS])
    res = differential_evolution(cost, [BOUNDS[k] for k in KEYS], seed=a.seed, maxiter=a.maxiter,
                                 popsize=20, tol=1e-8, polish=False, x0=x0, workers=1)
    best = dict(zip(KEYS, (float(v) for v in res.x)))
    pen, mar, det = evaluate(best, grid, a.lug_z_min)
    print(f"lug-z-min {a.lug_z_min}: penalty {pen:.4f}, min margin {mar:.3f}, "
          f"{'FEASIBLE' if pen == 0 else 'INFEASIBLE'}")
    print(json.dumps({"design": best, **det}, indent=1))
    if a.json:
        a.json.write_text(json.dumps({"lug_z_min": a.lug_z_min, "penalty": pen, "margin": mar,
                                      "design": best, **det}, indent=1))
    return 0 if pen == 0 else 2


if __name__ == "__main__":
    sys.exit(main())
