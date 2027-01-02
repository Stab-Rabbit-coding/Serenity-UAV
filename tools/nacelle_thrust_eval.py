#!/usr/bin/env python3
"""nacelle_thrust_eval.py -- score one nacelle design: f = thrust / (2 x 83.60 ozf).

The design file names a tube family, one vane row per position and the iris nozzle stays FREE: the
nozzle servo trims it, so each design is scored at its own best exit radius inside the built range
(0.945 to 1.316 in, 24.0 to 33.4 mm) at which neither motor passes the current limit.
Flow results come from docs/figures/nacelle_thrust_opt.json (tools/nacelle_vane_cfd.py rows and
tools/nacelle_tube_cfd.py tubes); the purchased rotor and QF2822-2300KV motor are the calibrated
model of tools/nacelle_thrust_rank.py, now with separate swirl ahead of each rotor.

LIMITS  Screening.  The rotor's blade shape has not been measured.  Its work and efficiency are
fixed to the maker's 24 V row; how they CHANGE with speed and inlet swirl comes from CFD of stand-in
rotors (A: 0.39 in chord, B: 0.55 in chord).  Swirl still in the jet is charged as lost.  Vane wakes
do not reach the rotor model.  Nothing here has been on a thrust stand.

    python3 tools/nacelle_thrust_eval.py --design tools/nacelle_thrust_design.json
Author: Claude (Claude Opus 5.6, Anthropic) under the direction of Stab-Rabbit-coding, 2027-01-02.
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import nacelle_tandem_thrust_cfd as t  # noqa: E402
import nacelle_thrust_rank as rank  # noqa: E402

DATA = ROOT / "docs/figures/nacelle_thrust_opt.json"
R_MEAN = 22.95                                 # [mm] radius at which row angles are quoted
RMS = R_MEAN / (t.R_RMS * 1000)                # free vortex: tan(swirl) at the rotor's rms radius
R_EXIT = (24.01, 33.43)                        # [mm] iris range, nozzle_iris_64mm
ROWS = ("front", "interstage", "last")


def area(r0: float) -> float:
    """Annulus from hub radius r0 [mm] to the bore [m2]."""
    return math.pi * (t.R_BORE ** 2 - r0 ** 2) * 1e-6


def tube_k(family: dict[str, Any], r_exit: float) -> tuple[float, float]:
    """(thrust / dp, mass flow / sqrt dp) at an exit radius, from the family's CFD points."""
    p = sorted(family["points"], key=lambda q: float(q["r_exit_mm"]))
    x = [q["r_exit_mm"] for q in p]
    deg = min(len(x) - 1, 2)
    kt = np.polyfit(x, [q["thrust_N"] / q["dp_Pa"] for q in p], deg)
    km = np.polyfit(x, [q["mdot"] / math.sqrt(q["dp_Pa"]) for q in p], deg)
    return float(np.polyval(kt, r_exit)), float(np.polyval(km, r_exit))


def rotor_fit(data: dict[str, Any], name: str) -> dict[str, Any]:
    """Stand-in rotor: exit-angle shift and loss ratio against its own maker duty (phi 0.689)."""
    p = data["rotors"][name]
    ref = next(q for q in p if q["maker"])
    x = np.array([[1, q["phi"] - ref["phi"], q["tan_in"], (q["phi"] - ref["phi"]) ** 2,
                   q["tan_in"] ** 2, (q["phi"] - ref["phi"]) * q["tan_in"]] for q in p])
    n = 6 if len(p) > 7 else 3
    w = np.diag([20.0 if q["maker"] else 1.0 for q in p])
    c = np.linalg.lstsq(w @ x[:, :n], w @ np.array([q["c"] - ref["c"] for q in p]), rcond=None)[0]
    z = np.linalg.lstsq(w @ x[:, :n], w @ np.array([q["zeta"] / ref["zeta"] for q in p]),
                        rcond=None)[0]
    return {"phi": ref["phi"], "c": [*c, *[0.0] * (6 - n)], "z": [*z, *[0.0] * (6 - n)]}


def stage(fan: dict[str, Any], volts: float, vx: float, tan_in: float
          ) -> tuple[float, float, float, float]:
    """(work J/kg, amps, blade speed m/s, rotor loss Pa) of one fan."""
    lo, hi = 0.0, volts / fan["R"]
    mdot, rot = t.RHO * t.A_DISC * vx, fan["rotor"]
    dh = u = z = i = 0.0
    for _ in range(40):
        i = 0.5 * (lo + hi)
        u = 2 * math.pi * fan["kv"] * (volts - i * fan["R"]) / 60.0 * t.R_RMS
        d = min(max(vx / u - rot["phi"], -0.05), 0.35)
        x = (1.0, d, tan_in, d * d, tan_in ** 2, d * tan_in)
        c = fan["c"] + sum(a * b for a, b in zip(rot["c"], x))
        z = max(sum(a * b for a, b in zip(rot["z"], x)), 0.3)
        dh = u * (u - (c + tan_in) * vx)
        lo, hi = (i, hi) if (volts - i * fan["R"]) * (i - fan["I0"]) < mdot * dh else (lo, i)
    zeta = z * (1 - fan["eta"]) * 2 * fan["psi"] / fan["phi"] ** 2
    return dh, i, u, zeta * 0.5 * t.RHO * vx ** 2


def point(k: tuple[float, float], fan: dict[str, Any], rows: list[dict[str, Any]], volts: float
          ) -> dict[str, float]:
    """Operating point; rows = front, interstage, last, each {loss (walls removed), a_out_air}."""
    tan_out = [math.tan(math.radians(r["a_out_air"])) * RMS for r in rows]
    loss = sum(r["loss"] * (t.A_DISC / area(r["r0"])) ** 2 for r in rows)
    loss += tan_out[2] ** 2                    # swirl left in the jet
    a, b = 20.0, 200.0
    st: list[tuple[float, float, float, float]] = []
    dp = vx = 0.0
    for _ in range(40):
        vx = 0.5 * (a + b)
        st = [stage(fan, volts, vx, tn) for tn in tan_out[:2]]
        dp = t.RHO * (st[0][0] + st[1][0]) - st[0][3] - st[1][3] - loss * 0.5 * t.RHO * vx ** 2
        a, b = (vx, b) if dp > (t.RHO * t.A_DISC * vx / k[1]) ** 2 else (a, vx)
    out = {"thrust_N": k[0] * dp, "vx": vx, "row_loss_total": loss}
    for i, (dh, amps, u, _) in enumerate(st):
        out[f"amps_{i + 1}"] = amps
        out[f"swirl_out_{i + 1}_deg"] = math.degrees(math.atan((dh / u / vx + tan_out[i]) / RMS))
        out[f"blade_in_{i + 1}_deg"] = math.degrees(math.atan(u / vx - tan_out[i]))
        out[f"rpm_{i + 1}"] = u / t.R_RMS * 30 / math.pi
    return out


def best(data: dict[str, Any], design: dict[str, Any], limit: float, eff: float | None,
         volts: float = 24.0) -> dict[str, float]:
    """Nozzle trim with the most thrust at or under the current limit, throttled if needed."""
    fan: dict[str, Any] = {**rank.fan_model(eff),
                           "rotor": rotor_fit(data, design.get("rotor", "A"))}
    rows = [dict(data["rows"][design["rows"][r]]) for r in ROWS]
    for r in rows:
        r["loss"] += r.get("lead_vane_extra", 0.0)
    family = data["tubes"][design["tube"]]
    lo = max(R_EXIT[0], min(q["r_exit_mm"] for q in family["points"]))
    top: dict[str, float] = {"thrust_N": 0.0}
    for rx in np.linspace(lo, R_EXIT[1], 12):
        k = tube_k(family, float(rx))
        v, p = volts, point(k, fan, rows, volts)
        if max(p["amps_1"], p["amps_2"]) > limit:      # throttle back to the limit
            a, b = 5.0, volts
            for _ in range(18):
                v = 0.5 * (a + b)
                p = point(k, fan, rows, v)
                a, b = (a, v) if max(p["amps_1"], p["amps_2"]) > limit else (v, b)
        if p["thrust_N"] > top["thrust_N"]:
            top = {**p, "r_exit_mm": float(rx), "volts": v}
    top["f"] = top["thrust_N"] / 2 / rank.RATED_N
    return top


def score(data: dict[str, Any], design: dict[str, Any]) -> dict[str, float]:
    """All metrics of one design."""
    a, b = best(data, design, 57.0, None), best(data, design, 44.0, None)
    c, d = best(data, design, 57.0, 0.80), best(data, design, 44.0, 0.80)
    ref = math.degrees(math.atan(1.0 / rank.fan_model(None)["phi"]))
    out = {"f": a["f"], "f_44A": b["f"], "f_eff80": c["f"], "f_44A_eff80": d["f"],
           "nacelle_thrust_lbf": a["thrust_N"] / rank.LBF_N, "volts_at_57A": a["volts"],
           "volts_at_44A": b["volts"], "nozzle_r_exit_in": a["r_exit_mm"] / 25.4,
           "nozzle_r_exit_44A_in": b["r_exit_mm"] / 25.4}
    for i in (1, 2):
        out[f"amps_{i}"] = a[f"amps_{i}"]
        out[f"swirl_out_{i}_deg"] = a[f"swirl_out_{i}_deg"]
        out[f"blade_angle_shift_{i}_deg"] = a[f"blade_in_{i}_deg"] - ref
    out["row_loss_total"] = a["row_loss_total"]
    return out


def main() -> int:
    """Command line."""
    ap = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    ap.add_argument("--design", type=Path, default=ROOT / "tools/nacelle_thrust_design.json")
    a = ap.parse_args()
    r = score(json.loads(DATA.read_text()), json.loads(a.design.read_text()))
    print(json.dumps({k: round(float(v), 4) for k, v in r.items()}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
