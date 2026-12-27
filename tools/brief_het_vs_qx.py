#!/usr/bin/env python3
"""brief_het_vs_qx.py -- numbers for Brief H4: HET 2W-30 against the QX QF2822, on 6S and on 8S.

Every option keeps the PURCHASED QX 12-blade rotor (owner, 2026-12-27: no printed or SLS rotors).
Both fans of a nacelle use the same motor.  The duct, the fan constants and the tandem match are
those of tools/nacelle_tandem_thrust_cfd.py and tools/brief_h3_thrust.py.

  QX-6S, QX-8S   QF2822-2300KV (fit to the maker's rows, REF-EDF-003)
  HET-6S, HET-8S 2W-30, 2200 KV, 80 A max, 1600 W on 8S (REF-EDF-004); resistance 0.016 ohm and
                 no-load current 2.2 A are the 2W-25's, ASSUMED to carry over; 87 % efficiency
                 ASSUMED (the 2W-25's maximum)

Voltage bases: 6S at 24.0 V and 8S at 32.0 V on the motor (4.0 V per cell, the ledger's basis),
and the nominal-sag rows 22.2 V and 29.6 V (3.7 V per cell).  A motor is throttled until its
current is at its limit.

    python3 tools/brief_het_vs_qx.py
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import brief_h3_thrust as h  # noqa: E402
import nacelle_tandem_thrust_cfd as t  # noqa: E402

ESC_PEAK_A = 70.0                 # OD-3 peak (docs/ESC_RATING_OD3_BRIEF.md)
# QX: maker's 60 A for 10 s; HET: the ESC's 70 A peak (the motor itself is 80 A).
LIMIT = {"QX": 60.0, "HET": 70.0}
# Rated electrical power per motor, W.  QX: the maker's highest row, 24 V x 57 A (REF-EDF-003).
# HET 2W-30: 1,600 W on 8S (REF-EDF-004).  None = no cap (shows what the motor does out of rating).
HET_EFF = 0.87


def fan_for(motor: str, base: dict[str, float], volts: float, amps: float) -> dict[str, float]:
    """Fan constants with the motor swapped; the rotor (exit slope c) stays the purchased one."""
    if motor == "QX":
        return base
    return h.het(amps, volts, base)


def point(k: dict[str, float], motor: str, base: dict[str, float], volts: float,
          p_cap: float | None = None) -> dict[str, float]:
    """Operating point at `volts`, throttled until current and (if given) power are at limit."""
    v, guess = volts, 60.0
    for _ in range(300):
        fan = fan_for(motor, base, v, guess)
        m = t.match(k, fan, v)
        guess = m["amps"]
        if m["amps_max"] > LIMIT[motor] or (p_cap and v * m["amps_max"] > p_cap):
            v -= 0.1
        else:
            break
    return {**m, "volts_eff": v, "limited": v < volts - 1e-6, "watts": v * m["amps_max"]}


def hover(motor: str, base: dict[str, float], cap: float | None, mass: float) -> dict[str, float]:
    """Volts and current per fan at which both nacelles just carry the weight (T/W = 1)."""
    ko = h.ducts()["pod_open"]
    lo, hi = 10.0, 32.0
    for _ in range(40):
        v = 0.5 * (lo + hi)
        p = point(ko, motor, base, v, cap)
        lo, hi = (lo, v) if 2 * p["thrust_N"] / t.G0 * 1000 / mass > 1.0 else (v, hi)
    return {**point(ko, motor, base, v, cap), "v_hover": v}


def sensitivity(base: dict[str, float], m0: float) -> None:
    """T/W and oz over (+) or under (-) the 1.20 limit for fan efficiency and for QX windings."""
    ko = h.ducts()["pod_open"]
    het_m = m0 + 4 * (h.HET_G - h.MOTOR_G)
    print("fan efficiency (fan eta scaled, not re-fitted to the maker's table: a bound)")
    for eta in (base["eta"], 0.85, 0.80, 0.66):
        bb = {**base, "eta": eta}
        out = []
        for n, mo, v, cap, mass in (("QX-6S", "QX", 24.0, None, m0),
                                    ("HET-6S", "HET", 24.0, None, het_m),
                                    ("QX-8S rated", "QX", 32.0, 1368.0, m0),
                                    ("HET-8S rated", "HET", 32.0, 1600.0, het_m)):
            p = point(ko, mo, bb, v, cap)
            tot = 2 * p["thrust_N"] / t.G0 * 1000
            out.append(f"{n} {tot / mass:.2f} ({(mass - tot / h.FLOOR) / 28.3495:+.0f} oz)")
        print(f"  eta {eta:.2f}: " + "; ".join(out))
    print("QX winding on 6S at 24 V, R and I0 held at the 2300 KV fit (crude)")
    for kv in (2300, 2400, 3300, 3500):
        p = point(ko, "QX", {**base, "kv": float(kv)}, 24.0)
        tot = 2 * p["thrust_N"] / t.G0 * 1000
        print(f"  {kv} KV: {p['amps']:.1f} A, {p['watts']:.0f} W, T/W {tot / m0:.2f}, "
              f"{(m0 - tot / h.FLOOR) / 28.3495:+.0f} oz, throttled {p['limited']}")
    print("HET resistance (ASSUMED 0.016 ohm), HET-6S at 24 V")
    for r in (0.016, 0.030, 0.045, 0.065):
        h.HET["R"] = r
        p = point(ko, "HET", base, 24.0)
        print(f"  R {r:.3f}: T/W {2 * p['thrust_N'] / t.G0 * 1000 / het_m:.2f}")
    h.HET["R"] = 0.016


def rows() -> list[dict[str, Any]]:
    """The six cases at the ledger voltage basis (6S 24.0 V, 8S 32.0 V), throttled to limits."""
    ko = h.ducts()["pod_open"]
    base = t.calibrate(h.ducts())
    led = json.loads((ROOT / "current-specification/auw_ledger.json").read_text())
    m0 = led["configs"]["hover_twin_2200"]["mass_g"] + h.PAYLOAD_G
    spec = [("QX-6S", "QX", 24.0, None, 1368.0), ("QX-8S rated", "QX", 32.0, 1368.0, 1368.0),
            ("QX-8S over", "QX", 32.0, None, 1368.0), ("HET-6S", "HET", 24.0, None, 1600.0),
            ("HET-8S rated", "HET", 32.0, 1600.0, 1600.0),
            ("HET-8S over", "HET", 32.0, None, 1600.0)]
    out = []
    for name, motor, v, cap, rated in spec:
        p = point(ko, motor, base, v, cap)
        mass = m0 + (4 * (h.HET_G - h.MOTOR_G) if motor == "HET" else 0.0)
        tot = 2 * p["thrust_N"] / t.G0 * 1000
        out.append({"name": name, "motor": motor, "rated_w": rated, "mass_g": mass,
                    "tw": tot / mass, "cut_oz": (mass - tot / h.FLOOR) / 28.3495,
                    "total_n": 2 * p["thrust_N"], **p})
    return out


def figure(rs: list[dict[str, Any]], path: Path) -> None:
    """Six-check sheet (power-electrical set; thermal is in the text)."""
    sys.path.insert(0, str(ROOT.parent / "SecureControllers/.claude/skills/decision-brief/scripts"))
    import brief_fig as bf  # type: ignore[import-not-found]  # noqa: PLC0415
    checks = ("1  Electrical: power per fan against its rating",
              "2  Function: hover T/W with payload",
              "3  Structural integrity: purchased rotor load vs today",
              "4  Mechanism and component interactions",
              "5  Weight and balance: mass over (+) / under (-) the T/W 1.20 limit",
              "6  Wire harness, fastener and mounting fit")
    fig, ax = bf.sheet("Brief H4 - HET 2W-30 against QX QF2822, 6S and 8S", checks)
    names = [r["name"] for r in rs]
    a = ax[0, 0]
    a.barh(range(len(rs)), [r["watts"] for r in rs],
           color=["#3a9a5a" if r["watts"] <= r["rated_w"] + 1 else "#d03030" for r in rs])
    for i, r in enumerate(rs):
        a.plot([r["rated_w"]] * 2, [i - 0.4, i + 0.4], "k--")
        a.text(r["watts"], i, f" {r['watts']:.0f} W ({r['amps']:.0f} A)", va="center", fontsize=8)
    a.set_yticks(range(len(rs)), names, fontsize=8.5)
    a.set_xlabel("dashed: rating (QX 1,368 W maker's top row; HET 1,600 W on 8S). "
                 "red = over rating")
    a.set_xlim(0, 2600)
    bf.margins(ax[0, 1], names, [round(r["tw"], 2) for r in rs], h.FLOOR, "", "floor")
    base_rpm = rs[0]["rpm"]
    bf.margins(ax[0, 2], names, [round((r["rpm"] / base_rpm) ** 2, 2) for r in rs], 1.0, "x",
               "today (6S)", higher_is_ok=False)
    ax[0, 2].set_xlabel("rotor stress and burst energy scale with rpm squared; rotor limit unknown")
    ax[1, 0].axis("off")
    ax[1, 0].text(0.0, 0.95, "Purchased QX rotor on every option; stators and duct unchanged.\n\n"
                  "HET: 4 mm shaft against the QX hub bore, adapter needed.\n"
                  "Motor can 2.05 in (52 mm) long against 2.28 in (58 mm):\nfits the pod.\n\n"
                  "8S: bus 33.6 V full against ESC FETs rated 40 V; the\nFlight Engineer regulators"
                  " already sit over their rating at 25.2 V.", fontsize=9.5, va="top")
    bf.margins(ax[1, 1], names, [round(r["cut_oz"], 1) for r in rs], 0.0, "oz", "limit",
               higher_is_ok=False)
    ax[1, 2].axis("off")
    ax[1, 2].text(0.0, 0.95,
                  "QX QF2822: 4 x M3 on 0.630 in (16.0 mm) circle, 3 mm shaft\n[REF-EDF-003].\n"
                  "HET 2W-30: no mounting pattern published [REF-EDF-004]:\nUNVERIFIED.\n\n"
                  "Wire: 8S halves nothing at the motor; it adds volts, and the\n"
                  "same 10 AWG feeders carry the current.", fontsize=9.5, va="top")
    bf.save(fig, path)


def main() -> int:
    """Print the table; draw the figure on request."""
    ap = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0],
                                 epilog="example: python3 tools/brief_het_vs_qx.py --fig out.png")
    ap.add_argument("--fig", type=Path, help="write the six-check sheet here")
    a = ap.parse_args()
    ko = h.ducts()["pod_open"]
    base = t.calibrate(h.ducts())
    led = json.loads((ROOT / "current-specification/auw_ledger.json").read_text())
    m0 = led["configs"]["hover_twin_2200"]["mass_g"] + h.PAYLOAD_G
    cases = [("QX-6S", "QX", 24.0, 22.2, None), ("QX-8S-rated", "QX", 32.0, 29.6, 1368.0),
             ("QX-8S-over", "QX", 32.0, 29.6, None),
             ("HET-6S", "HET", 24.0, 22.2, None), ("HET-8S-rated", "HET", 32.0, 29.6, 1600.0),
             ("HET-8S-over", "HET", 32.0, 29.6, None)]
    print(f"mass today with payload {m0 / 453.592:.2f} lbm; ledger configuration hover_twin_2200")
    print("case          V    V_eff  A/fan  W/fan  lbf/pod  factor  rpm    Mrel   T/W   "
          "cut oz  hover A")
    for name, motor, v_full, v_nom, cap in cases:
        for v in (v_full, v_nom):
            p = point(ko, motor, base, v, cap)
            mass = m0 + (4 * (h.HET_G - h.MOTOR_G) if motor == "HET" else 0.0)
            tot = 2 * p["thrust_N"] / t.G0 * 1000
            tw = tot / mass
            cut = (mass - tot / h.FLOOR) / 28.3495
            print(f"{name:13s}{v:5.1f} {p['volts_eff']:6.1f} {p['amps']:6.1f} {p['watts']:6.0f} "
                  f"{p['thrust_N'] / 4.44822:7.2f}"
                  f"  {p['thrust_N'] / 2 / h.RATED_N:6.3f} {p['rpm']:7.0f} "
                  f"{p['tip_mach_rel']:5.2f} {tw:6.2f} {cut:7.1f}"
                  f"  {p['amps'] / tw ** 1.5 if tw >= 1 else float('nan'):6.1f}")
    print("hover (T/W = 1, both nacelles carry the weight), current per fan from the model:")
    for n, mo, cap, mass in (("QX-8S rated", "QX", 1368.0, m0),
                             ("HET-8S rated", "HET", 1600.0, m0 + 4 * (h.HET_G - h.MOTOR_G))):
        hv = hover(mo, base, cap, mass)
        print(f"  {n}: {hv['v_hover']:.1f} V, {hv['amps_max']:.1f} A per fan (ESC sustained 44 A)")
    sensitivity(base, m0)
    if a.fig:
        figure(rows(), a.fig)
    return 0


if __name__ == "__main__":
    sys.exit(main())
