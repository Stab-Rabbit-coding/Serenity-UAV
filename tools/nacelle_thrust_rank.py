#!/usr/bin/env python3
"""nacelle_thrust_rank.py -- fast ranking of tandem nacelle thrust changes (tier 0 of the plan).

Takes the purchased rotor and the QF2822-2300KV motor exactly as calibrated by
tools/nacelle_tandem_thrust_cfd.py and adds two things that model leaves out:
  * the total-pressure loss of every vane row (from vane passage CFD), and
  * swirl given to the air ahead of each rotor.  Swirl against rotation makes a stock rotor do
    more work, so the motor can take its rated current without a new rotor.
Inputs: docs/figures/nacelle_thrust_rank.json (CFD results), current-specification/auw_ledger.json.

LIMITS  Screening only.  The rotor is a fixed exit flow angle and a constant efficiency; its blade
shape has not been measured.  The same swirl is given to both rotors.  Vane loss was computed for
the straightening duty and is ASSUMED equal for every row.  The pressure a row costs is charged to
the duct, not to the rotor's incidence.  Nothing here has been on a thrust stand.

    python3 tools/nacelle_thrust_rank.py --table
    python3 tools/nacelle_thrust_rank.py --json --tube r1.260in_tail1.77in \\
        --vanes airfoil_2.6mm_7 --rows 3 --amps 57 --added-oz 0.7

Author: Claude (Claude Opus 5.6, Anthropic) under the direction of Stab-Rabbit-coding, 2027-01-02.
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import nacelle_tandem_thrust_cfd as t  # noqa: E402

R_VANE_HUB = 14.3                       # [mm] edf_motor_mount_64mm.scad HUB_R
PAYLOAD_KG = 0.2268                     # 0.5 lbm
OZ_KG, LBF_N = 0.0283495, 4.44822
RATED_N = float(t.MAKER[-1][2]) * t.G0 / 1000.0     # one fan, maker's 24 V row [REF-EDF-003]
DATA = json.loads((ROOT / "docs/figures/nacelle_thrust_rank.json").read_text())


def fan_model(eff: float | None) -> dict[str, float]:
    """Fan constants from the maker's table; eff replaces the fitted efficiency (0.97)."""
    c = json.loads((ROOT / "docs/figures/nacelle_tandem_thrust_cfd.json").read_text())["cases"]
    s = c["stock"]
    k = {"stock": {"kT": s["thrust_N"] / s["dp_Pa"], "km": s["mdot"] / math.sqrt(s["dp_Pa"])}}
    fan = t.calibrate(k)
    return fan if eff is None else {**fan, "eta": eff}


def row_loss(vanes: str) -> float:
    """Loss of one vane row over the dynamic pressure at the rotor disc, wall friction removed."""
    if vanes == "none":
        return 0.0
    area = math.pi * (t.R_BORE ** 2 - R_VANE_HUB ** 2) * 1e-6
    return float((DATA["vanes"][vanes]["loss_coarse"] - DATA["bare_loss"])
                 * (t.A_DISC / area) ** 2)


def stage(fan: dict[str, float], volts: float, vx: float, tan_in: float
          ) -> tuple[float, float, float]:
    """(work J/kg, amps, blade speed m/s) of one fan; tan_in = inlet swirl, + with rotation."""
    lo, hi = 0.0, volts / fan["R"]
    mdot = t.RHO * t.A_DISC * vx
    dh = u = 0.0
    for _ in range(45):
        i = 0.5 * (lo + hi)
        u = 2 * math.pi * fan["kv"] * (volts - i * fan["R"]) / 60.0 * t.R_RMS
        dh = u * (u - (fan["c"] + tan_in) * vx)
        lo, hi = (i, hi) if (volts - i * fan["R"]) * (i - fan["I0"]) < mdot * dh else (lo, i)
    return dh, 0.5 * (lo + hi), u


def nacelle(tube: str, fan: dict[str, float], loss: float, swirl_deg: float, volts: float
            ) -> dict[str, float]:
    """Operating point of the two-fan nacelle; the same inlet swirl at both rotors."""
    d = DATA["tubes"][tube]
    kt, km = d["thrust_N"] / d["dp_Pa"], d["mdot"] / math.sqrt(d["dp_Pa"])
    tan_in = math.tan(math.radians(swirl_deg))
    a, b = 1.0, 300.0
    dp = amps = u = dh = vx = 0.0
    for _ in range(45):
        vx = 0.5 * (a + b)
        dh, amps, u = stage(fan, volts, vx, tan_in)
        dp = 2 * fan["eta"] * t.RHO * dh - loss * 0.5 * t.RHO * vx ** 2
        a, b = (vx, b) if dp > (t.RHO * t.A_DISC * vx / km) ** 2 else (a, vx)
    return {"thrust_N": kt * dp, "amps": amps, "rpm": u / t.R_RMS * 30 / math.pi,
            "exit_swirl_deg": math.degrees(math.atan(dh / u / vx + tan_in)),
            "blade_inlet_deg": math.degrees(math.atan(u / vx - tan_in))}


def evaluate(tube: str, vanes: str, rows: int, amps: float | None, eff: float | None,
             added_oz: float, volts: float = 24.0) -> dict[str, float]:
    """All metrics of one design.  amps = None leaves the inlet flow straight."""
    fan, loss = fan_model(eff), rows * row_loss(vanes)
    swirl = 0.0
    if amps is not None:                          # swirl that loads the motors to the set current
        lo, hi = -30.0, 10.0
        for _ in range(22):
            swirl = 0.5 * (lo + hi)
            low = nacelle(tube, fan, loss, swirl, volts)["amps"] < amps
            lo, hi = (lo, swirl) if low else (swirl, hi)
    p = nacelle(tube, fan, loss, swirl, volts)
    led = json.loads((ROOT / "current-specification/auw_ledger.json").read_text())
    mass = led["configs"]["hover_twin_2200"]["mass_g"] / 1000 + PAYLOAD_KG + added_oz * OZ_KG
    weight = mass * t.G0
    hover = float("nan")
    if 2 * p["thrust_N"] > weight:                # current per motor when thrust equals weight
        lo, hi = 5.0, volts
        for _ in range(22):
            v = 0.5 * (lo + hi)
            short = 2 * nacelle(tube, fan, loss, swirl, v)["thrust_N"] < weight
            lo, hi = (v, hi) if short else (lo, v)
        hover = nacelle(tube, fan, loss, swirl, 0.5 * (lo + hi))["amps"]
    maker_angle = math.degrees(math.atan(1.0 / fan["phi"]))
    return {"tw_payload": 2 * p["thrust_N"] / weight,
            "nacelle_thrust_lbf": p["thrust_N"] / LBF_N,
            "tandem_factor": p["thrust_N"] / 2 / RATED_N, "amps_per_motor": p["amps"],
            "hover_amps_per_motor": hover, "preswirl_deg": swirl,
            "exit_swirl_deg": p["exit_swirl_deg"], "rpm": p["rpm"],
            "blade_angle_shift_deg": p["blade_inlet_deg"] - maker_angle,
            "row_loss_total": loss, "auw_payload_lbm": mass / 0.45359237}


STEPS = [("booked today: vanes left out", "open_1.316in", "none", 0, None),
         ("as drawn: 2 rows, 11 square 0.079 in", "open_1.316in", "square_2mm_11", 2, None),
         ("13 square 0.079 in instead", "open_1.316in", "square_2mm_13", 2, None),
         ("11 airfoil 0.079 in", "open_1.316in", "airfoil_2mm_11", 2, None),
         ("13 airfoil 0.079 in", "open_1.316in", "airfoil_2mm_13", 2, None),
         ("7 airfoil 0.079 in", "open_1.316in", "airfoil_2mm_7", 2, None),
         ("7 airfoil 0.102 in", "open_1.316in", "airfoil_2.6mm_7", 2, None),
         ("  + nozzle 1.18 in, tail cone", "r1.181in_tail1.77in", "airfoil_2.6mm_7", 2, None),
         ("7 airfoil 0.102 in, 3 rows, swirl", "open_1.316in", "airfoil_2.6mm_7", 3, 57.0),
         ("  + nozzle 1.26 in, tail cone", "r1.260in_tail1.77in", "airfoil_2.6mm_7", 3, 57.0),
         ("  same with 11 vanes", "r1.260in_tail1.77in", "airfoil_2.6mm_11", 3, 57.0),
         ("  same with 13 vanes", "r1.260in_tail1.77in", "airfoil_2.6mm_13", 3, 57.0)]


def main() -> int:
    """Command line."""
    ap = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    ap.add_argument("--table", action="store_true", help="rank the standard steps")
    ap.add_argument("--json", action="store_true", help="one design, JSON on stdout")
    ap.add_argument("--tube", default="open_1.316in", choices=list(DATA["tubes"]))
    ap.add_argument("--vanes", default="square_2mm_11", choices=["none", *DATA["vanes"]])
    ap.add_argument("--rows", type=int, default=2, help="vane rows per nacelle")
    ap.add_argument("--amps", type=float, help="set the inlet swirl to draw this current")
    ap.add_argument("--fan-eff", type=float, help="fan efficiency (default: maker's table, 0.97)")
    ap.add_argument("--added-oz", type=float, default=0.0, help="mass added, whole aircraft")
    a = ap.parse_args()
    if a.table:
        print(f"{'step':38s} {'eff':>4s} {'lbf':>5s} {'factor':>6s} {'T/W':>5s} {'A':>4s} "
              f"{'hover A':>7s} {'swirl':>6s}")
        for eff in (None, 0.80):
            for name, tube, vanes, rows, amps in STEPS:
                r = evaluate(tube, vanes, rows, amps, eff, 0.0)
                print(f"{name:38s} {eff or 0.97:4.2f} {r['nacelle_thrust_lbf']:5.2f} "
                      f"{r['tandem_factor']:6.3f} {r['tw_payload']:5.2f} "
                      f"{r['amps_per_motor']:4.0f} {r['hover_amps_per_motor']:7.0f} "
                      f"{r['preswirl_deg']:6.1f}")
    if a.json:
        r = evaluate(a.tube, a.vanes, a.rows, a.amps, a.fan_eff, a.added_oz)
        print(json.dumps({k: (None if v != v else round(float(v), 4)) for k, v in r.items()}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
