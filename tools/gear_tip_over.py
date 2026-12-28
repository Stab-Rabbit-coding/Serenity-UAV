#!/usr/bin/env python3
"""gear_tip_over.py -- static tip-over angles of the parked aircraft on the 3.0 in gear (LG-29).

Level ground, rigid gear, foot centers, nacelles upright.  The balance point comes from every
loaded configuration in current-specification/auw_ledger.json; the worst one is printed.  The feet
come from the canonical hip stations (canonical_leg_r6_3_0in.scad) and an 80 mm foot reach.

    python3 tools/gear_tip_over.py [--aft-hip-y 422.16]
"""
import argparse
import json
import math
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SCAD = REPO / "airframe/openscad/fuselage/canonical_leg_r6_3_0in.scad"
LEDGER = REPO / "current-specification/auw_ledger.json"
FOOT_REACH = 80.0            # mm, hip axis to foot center in plan (gear down)
SKID_TIP = (689.8, 119.2)    # mm, hull Y, Z (docs/TAIL_STRIKE_AND_LG_SLS_MATERIALS.md)
MIN_MASS_G = 6000.0          # skips configurations without packs


def hip(name: str) -> list[float]:
    """Hip X, Y, Z and splay from the leg source."""
    m = re.search(rf"^{name}\s*=\s*\[([^\]]+)\]", SCAD.read_text(encoding="utf-8"), re.M)
    if not m:
        sys.exit(f"{name} not found in {SCAD}")
    return [float(v) for v in m.group(1).split(",")]


def foot(h: list[float]) -> tuple[float, float]:
    a = math.radians(h[3])
    return h[0] + FOOT_REACH * math.cos(a), h[1] + FOOT_REACH * math.sin(a)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--aft-hip-y", type=float, help="override the aft hip station, mm")
    a = ap.parse_args()
    fore, aft = hip("LG_FORE_PORT"), hip("LG_AFT_PORT")
    if a.aft_hip_y:
        aft[1] = a.aft_hip_y
    f, r = foot(fore), foot(aft)
    print(f"Feet: fore X {f[0]:.1f} Y {f[1]:.1f}, aft X {r[0]:.1f} Y {r[1]:.1f} mm "
          f"(wheelbase {(r[1] - f[1]) / 25.4:.2f} in, aft track {2 * r[0] / 25.4:.2f} in)")
    worst: dict[str, tuple[float, str]] = {}
    ex, ey = r[0] - f[0], r[1] - f[1]
    for name, c in json.loads(LEDGER.read_text(encoding="utf-8"))["configs"].items():
        if "cg" not in c or c.get("mass_g", 0.0) < MIN_MASS_G:
            continue
        _, y, z = c["cg"]
        side = abs(ex * (y - f[1]) + ey * f[0]) / math.hypot(ex, ey)
        for case, arm in (("over the nose", y - f[1]), ("over the tail", r[1] - y),
                          ("over the side", side)):
            deg = math.degrees(math.atan2(arm, z))
            worst[case] = min(worst.get(case, (90.0, "")), (deg, name))
    for case, (deg, name) in worst.items():
        print(f"  {case}: {deg:.1f} deg ({name})")
    skid = math.degrees(math.atan2(SKID_TIP[1], SKID_TIP[0] - r[1]))
    print(f"  skid tips touch at {skid:.1f} deg nose-up")
    ok = skid < worst["over the tail"][0]
    print("RESULT:", "PASS" if ok else "FAIL", "-- skids touch before the tail tip-over")
    return 0 if ok else 2


if __name__ == "__main__":
    sys.exit(main())
