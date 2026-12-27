#!/usr/bin/env python3
"""brief_h3_thrust.py -- numbers and figure for Brief H3: more thrust from the tandem nacelle.

Reads the duct curves solved by tools/nacelle_tandem_thrust_cfd.py (docs/figures/
nacelle_tandem_thrust_cfd.json) and matches each option's fans and motors to them.

  X1  stock rotors, hover nozzle at 1.18 in exit radius, first stator over-turned (counter-swirl)
  X2  stock rotors, second rotor of the other hand, plain struts between, nozzle at 1.18 in
  X3  custom rotors on the present motors at the maker's 57 A row, nozzle open
  X4  custom rotors on the HET 2W-30 motor, present 6S bus, 62 A per motor, nozzle open
  X5  as X4 on 8S at the maker's 1,600 W, rotors re-cut for that speed

X1 and X2 are throttled until the harder-worked motor 2 is back at its 60 A limit.  HET publishes no
resistance or no-load current for the 2W-30: X4 and X5 use the sister 2W-25 (0.016 ohm, 2.2 A,
87 % maximum efficiency; REF-EDF-004), ASSUMED to carry over.

Rotor stress is a screening value: a radial blade of constant section on a rim, plus gas bending.

    python3 tools/brief_h3_thrust.py [--fig docs/figures/brief_h3_six_checks.png]

Author: Claude (Claude Opus 5.6, Anthropic) under the direction of Stab-Rabbit-coding, 2026-12-27.
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import nacelle_tandem_thrust_cfd as t  # noqa: E402
from fdm_materials import PA12_CF  # noqa: E402

RATED_N = t.MAKER[-1][2] * t.G0 / 1000.0
PAYLOAD_G = 226.8
FLOOR = 1.2
ESC_SUSTAINED_A, MOTOR_A = 44.0, 60.0        # OD-3 (tools/esc70_design.json); REF-EDF-003
P_HET_W = 1600.0                             # REF-EDF-004, 2W-30 on 8S
HET = {"R": 0.016, "I0": 2.2, "kv": 2200.0}   # KV of the 2W-30; R and I0 of the 2W-25, ASSUMED
HET_EFF, HET_AMPS_6S, V_8S = 0.87, 62.0, 29.6
PACK_WH, USABLE = 4.4 * 22.2, 0.80           # two 6S 2,200 mAh cells (docs/flight_envelope.md)
MOTOR_G, HET_G = 140.0, 130.0                # REF-EDF-003, REF-EDF-004
N_BLADES, R_TIP = 12, 31.7                   # [mm] bore 32.0 less 0.3 running gap, ASSUMED
ROOT_CHORD, ROOT_T = 12.0, 2.0               # [mm] ASSUMED blade root section


def ducts() -> dict[str, dict[str, float]]:
    """Thrust and flow constants of every solved duct."""
    j = json.loads((ROOT / "docs/figures/nacelle_tandem_thrust_cfd.json").read_text())["cases"]
    return {n: {"kT": r["thrust_N"] / r["dp_Pa"], "km": r["mdot"] / math.sqrt(r["dp_Pa"])}
            for n, r in j.items()}


def loaded_rotor(k: dict[str, float], fan: dict[str, float], amps: float,
                 volts: float = 24.0) -> dict[str, float]:
    """Both rotors re-cut (exit slope c) until each motor draws `amps` at `volts`."""
    lo, hi = 0.0, 2.5
    for _ in range(40):
        c = 0.5 * (lo + hi)
        m = t.match(k, {**fan, "c": c}, volts)
        lo, hi = (c, hi) if m["amps"] > amps else (lo, c)
    return {**m, "c": c}


def held_to_limit(k: dict[str, float], fan: dict[str, float], swirl: float) -> dict[str, float]:
    """Stock rotors, both throttled together until motor 2 draws no more than its limit."""
    volts = 24.0
    m = t.match(k, fan, volts, 2, swirl)
    while m["amps_max"] > MOTOR_A:
        volts -= 0.05
        m = t.match(k, fan, volts, 2, swirl)
    return {**m, "volts": volts}


def het(amps: float, volts: float, fan: dict[str, float]) -> dict[str, float]:
    """The fan on a HET 2W-30, set to HET's quoted efficiency at this point."""
    ideal = (1 - amps * HET["R"] / volts) * (1 - HET["I0"] / amps)
    return {**fan, **HET, "loss": 1.0 - HET_EFF / ideal}


def rotor_stress(rpm: float, thrust_per_fan_n: float) -> dict[str, float]:
    """[MPa] blade-root pull and gas bending of a printed rotor; hub rim hoop scale."""
    w, rho = rpm * math.pi / 30, PA12_CF["rho_g_cc"] * 1000.0
    rh, rt = t.R_HUB / 1000, R_TIP / 1000
    pull = rho * w ** 2 * (rt ** 2 - rh ** 2) / 2 / 1e6
    arm = (2 / 3) * (rt ** 3 - rh ** 3) / (rt ** 2 - rh ** 2) - rh
    bend = (thrust_per_fan_n / N_BLADES * arm) / (ROOT_CHORD * ROOT_T ** 2 / 6 * 1e-9) / 1e6
    # Rim: own hoop stress plus the blades' pull round the hub wall (6 mm deep, ASSUMED).
    blade_n = pull * ROOT_CHORD * ROOT_T
    rim = rho * (w * rh) ** 2 / 1e6 + N_BLADES * blade_n / (2 * math.pi) / (6.0 * ROOT_CHORD)
    return {"pull": pull, "bend": bend, "root": pull + bend, "rim": rim,
            "tip_ms": w * rt, "kJ_per_g": 0.5 * (w * rt) ** 2 / 1e6}


def options() -> list[dict[str, Any]]:
    """Operating point of today's build and the four options."""
    k = ducts()
    fan = t.calibrate(k)
    led = json.loads((ROOT / "current-specification/auw_ledger.json").read_text())
    m0 = led["configs"]["hover_twin_2200"]["mass_g"] + PAYLOAD_G
    ko = k["pod_open"]
    x3 = loaded_rotor(ko, fan, 57.0)
    f4, a5 = het(HET_AMPS_6S, 24.0, fan), P_HET_W / V_8S
    f5 = het(a5, V_8S, fan)
    x4, x5 = loaded_rotor(ko, f4, HET_AMPS_6S), loaded_rotor(ko, f5, a5, V_8S)
    dm = 4 * (HET_G - MOTOR_G)
    sag = 22.2 / 24.0
    rows = [("Today", t.match(ko, fan, 24.0), 0.0, 24.0, t.match(ko, fan, 22.2)),
            ("X1", held_to_limit(k["pod_r30"], fan, -0.5), 0.0, 24.0,
             t.match(k["pod_r30"], fan, 22.2, 2, -0.5)),
            ("X2", held_to_limit(k["pod_r30"], fan, -1.0), 0.0, 24.0,
             t.match(k["pod_r30"], fan, 22.2, 2, -1.0)),
            ("X3", x3, 0.0, 24.0, t.match(ko, {**fan, "c": x3["c"]}, 22.2)),
            ("X4", x4, dm, 24.0, t.match(ko, {**f4, "c": x4["c"]}, 22.2)),
            ("X5", x5, dm, V_8S, t.match(ko, {**f5, "c": x5["c"]}, V_8S * sag))]
    out = []
    for name, m, dm, volts, low in rows:
        total = 2 * m["thrust_N"] / t.G0 * 1000
        mass = m0 + dm
        tw = total / mass
        out.append({"name": name, "factor": m["thrust_N"] / 2 / RATED_N,
                    "nacelle_N": m["thrust_N"], "tw": tw, "mass_g": mass,
                    "tw_sag": 2 * low["thrust_N"] / t.G0 * 1000 / mass, "amps_max": m["amps_max"],
                    "c": m.get("c", fan["c"]),
                    "hover_s": (PACK_WH * USABLE * 3600 / (4 * m["amps"] * volts / tw ** 1.5)
                                if tw >= 1 else 0.0),
                    "cut_g": mass - total / FLOOR,
                    "amps": m["amps"], "volts": volts, "rpm": m["rpm"],
                    "hover_amps": m["amps"] / tw ** 1.5 if tw >= 1 else float("nan"),
                    **rotor_stress(m["rpm"], m["thrust_N"] / 2)})
    return out


def figure(rows: list[dict[str, Any]], path: Path) -> None:
    """Six-check sheet."""
    sys.path.insert(0, str(ROOT.parent / "SecureControllers/.claude/skills/decision-brief/scripts"))
    import brief_fig as bf  # type: ignore[import-not-found]  # noqa: PLC0415
    fig, ax = bf.sheet("Brief H3 - more thrust from the tandem nacelle")
    names = [r["name"] for r in rows]

    a = ax[0, 0]                                  # free-body diagram, one bar pair per option
    a.set_xlim(0, 10.5)
    a.set_ylim(-1.25, 1.75)
    a.axhline(0, color="k", lw=0.8)
    a.axis("off")
    for i, r in enumerate(rows):
        x, w_n = 0.5 + 1.75 * i, r["mass_g"] * t.G0 / 1000
        for y, n, c in ((r["tw"], 2 * r["nacelle_N"], "#2e7d32"), (-1.0, w_n, "#c0392b")):
            a.annotate("", (x, y), (x, 0), arrowprops={"arrowstyle": "-|>", "color": c, "lw": 2.2})
            a.text(x + 0.08, y * 0.55, f"{n / 4.44822:.1f} lbf\n({n:.0f} N)", color=c, fontsize=8)
        a.text(x, 1.55, f"{r['name']}\nT/W {r['tw']:.2f}", ha="center", fontsize=9, weight="bold")
    a.text(0.2, -1.2, "green: thrust of both nacelles; red: weight with payload", fontsize=8.5)

    bf.margins(ax[0, 1], names, [round(r["tw"], 2) for r in rows], FLOOR, "", "floor")
    ax[0, 1].set_xlabel("function: hover T/W with payload")

    allow = PA12_CF["tensile_ult_mpa"]
    cut = [r for r in rows if r["name"] in ("X3", "X4", "X5")]
    bf.margins(ax[0, 2], [r["name"] for r in cut], [round(r["root"], 1) for r in cut],
               allow / 4, "MPa", "in-plane strength / 4 =", higher_is_ok=False)
    ax[0, 2].set_xlabel("printed blade root stress, custom rotors only (static, room temperature)")

    a = ax[1, 0]                                  # section of the pod with each option's parts
    g = t.geometry("pod_open")
    duct, hub = g["duct"], g["hub"]
    for s in (1, -1):
        a.fill([p[0] for p in duct], [s * p[1] for p in duct], color="#b0bec5")
        a.fill([p[0] for p in hub], [s * p[1] for p in hub], color="#78909c")
        for z, c in ((36.0, "#c0392b"), (109.5, "#c0392b")):
            a.plot([z, z], [s * t.R_HUB, s * t.R_BORE], color=c, lw=4)
        for z in (51.2, 124.9):
            a.plot([z - 9, z + 9], [s * 23, s * 23], color="#1565c0", lw=6, alpha=0.7)
    a.annotate("rotor 1", (36, 33), (15, 58), arrowprops={"arrowstyle": "->"}, fontsize=8.5)
    a.annotate("stator 1 holds motor 1\n(X1 re-cambers it, X2 makes it plain)", (51, -24),
               (-2, -70),
               arrowprops={"arrowstyle": "->"}, fontsize=8.5)
    a.annotate("rotor 2 (X2: other hand)", (109.5, 33), (125, 58),
               arrowprops={"arrowstyle": "->"}, fontsize=8.5)
    a.annotate("nozzle flaps\n(X1, X2: 30 mm exit radius)", (205, -34), (120, -66),
               arrowprops={"arrowstyle": "->"}, fontsize=8.5)
    a.set_xlim(-5, 235)
    a.set_ylim(-75, 80)
    a.set_aspect("equal")
    a.set_xlabel("nacelle station, mm (section used in the CFD)")

    over = [round(r["cut_g"] / 28.3495, 1) for r in rows]
    bf.margins(ax[1, 1], names, over, 0.0, "oz",
               "limit", higher_is_ok=False)
    ax[1, 1].set_xlabel("weight: mass over (+) or under (-) what T/W 1.20 allows, with payload")
    ax[1, 2].axis("off")
    ax[1, 2].text(0.02, 0.6, "Internal only: every option stays inside the present\nduct and "
                  "shell.\n\n"
                  "The nozzle flaps move within their built stroke\n"
                  "(24.0 to 33.4 mm exit radius).\n\n"
                  "Side-by-side or larger fans would change the outer\nshape, so they are not "
                  "offered (owner, 2026-12-27).", fontsize=10, va="top")
    bf.save(fig, path)


def main() -> int:
    """Print the option table; draw the figure on request."""
    ap = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    ap.add_argument("--fig", type=Path)
    a = ap.parse_args()
    rows = options()
    print("opt    factor  lbf/pod  T/W   T/W@22.2V*  cut oz  A/fan  A max  hover A  hover s  "
          "rpm    exit deg  root MPa  rim MPa  tip m/s")
    for r in rows:
        print(f"{r['name']:6s} {r['factor']:.3f}   {r['nacelle_N'] / 4.44822:5.2f}   "
              f"{r['tw']:.2f}  {r['tw_sag']:.2f}      {r['cut_g'] / 28.3495:7.1f}   "
              f"{r['amps']:5.1f}  "
              f"{r['amps_max']:5.1f}  {r['hover_amps']:5.1f}   {r['hover_s']:5.0f}   "
              f"{r['rpm']:6.0f}  {math.degrees(math.atan(r['c'])):5.1f}    {r['root']:5.1f}    "
              f"{r['rim']:5.1f}    {r['tip_ms']:.0f}")
    print("* sagged pack at full throttle: 22.2 V on 6S, 27.4 V on 8S")
    print(f"limits: ESC {ESC_SUSTAINED_A:.0f} A sustained, motor {MOTOR_A:.0f} A for 10 s, PA12-CF "
          f"in-plane {PA12_CF['tensile_ult_mpa']:.0f} MPa (static, REF-MAT-019)")
    if a.fig:
        figure(rows, a.fig)
    return 0


if __name__ == "__main__":
    sys.exit(main())
