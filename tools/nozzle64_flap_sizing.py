#!/usr/bin/env python3
"""nozzle64_flap_sizing.py -- iris-nozzle flap thickness by material: stiffness, strength,
fatigue (blade-pass and throttle), natural frequency, and hinge / cam-pin wear.

Load: per-flap hinge moment M and resultant F at s_cp from tools/nozzle64_flap_loads.py
(design: const thrust, V_NE, closed), multiplied by --cfd-ratio (CFD/1-D moment ratio from
tools/nozzle64_cfd/post.py).  Flap: cantilever from the hinge, width 26 mm, length L.
Stiffness limit: tip deflection <= 0.17 mm (0.0067 in), the exit-radius error that
docs/NOZZLE_64MM_LOAD_STUDY.md section 3 Finding 2 accepted as negligible.
Usage: python3 tools/nozzle64_flap_sizing.py --M 116.0 --F 7.57 --scp 15.3 --L 46.4
       [--cfd-ratio R] [--json OUT]
License: MIT (SPDX-License-Identifier: MIT).
Author: Claude (Anthropic) for Stab-Rabbit-coding, 2026-12-13.
"""
import argparse
import json
import math

# name: (rho g/cc, E_bend MPa, E basis, strength MPa, strength basis, HDT@1.82 C, source)
_SEL = "docs/SLS_MATERIAL_SELECTION_3DSYSTEMS.md"
MATS = {
    "PA12 (DuraForm PA12 Black)": (1.00, 1500, "flex", 39, "tensile XY column", 84, "REF-MAT-017"),
    "PA11 (DuraForm PA11 Black)": (1.03, 1500, "flex", 51, "tensile", 58, "REF-MAT-016"),
    "PA12-HST (DuraForm HST, sPro)": (1.20, 5475, "tensile, low end", None, "not in repo", 179,
                                      _SEL + " (3DS-30101D)"),
    "PA12-GF (DuraForm ProX GF)": (1.33, 3720, "tensile", None, "not in repo", 129,
                                   _SEL + " (3DS-30101D)"),
    "PA12-AF (DuraForm ProX AF+)": (1.31, 3710, "flex", 37, "tensile", 174,
                                    _SEL + " (AF+ sheet 10-17)"),
    "PA12-CF (DuraForm PA CF)": (1.11, 7000, "flex", 84, "tensile", 177, "REF-MAT-015"),
    "PEEK (EOS PEEK HP3)": (1.315, 4250, "tensile", 90, "tensile", 165,
                            "UNVERIFIED: EOS datasheet, host blocked here"),
}
B, DLIM, FOS = 26.0, 0.17, 1.5
# Z/XY modulus and strength factors, docs/SLS_MIN_WALL_THICKNESS.md (CF proxy)
Z_E, Z_S = 0.35, 0.44
FLOOR = 1.5                      # mm, process floor, docs/SLS_MIN_WALL_THICKNESS.md


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--M", type=float, required=True)
    ap.add_argument("--F", type=float, required=True)
    ap.add_argument("--scp", type=float, required=True)
    ap.add_argument("--L", type=float, required=True)
    ap.add_argument("--cfd-ratio", type=float, default=1.0)
    ap.add_argument("--json")
    a = ap.parse_args()
    M, F = a.M * a.cfd_ratio, a.F * a.cfd_ratio
    rows = []
    for name, (rho, E, eb, S, sb, hdt, src) in MATS.items():
        for orient, ke, ks in (("XY", 1.0, 1.0), ("any", Z_E, Z_S)):
            Ee = E * ke
            # stiffness: point load F at scp on a cantilever of length L, tip deflection
            k = F * a.scp ** 2 * (3 * a.L - a.scp) / 6.0
            t_stiff = (12 * k / (Ee * B * DLIM)) ** (1 / 3)
            t = max(t_stiff, FLOOR)
            sig = 6 * M / (B * t * t)
            ms = (S * ks / (FOS * sig) - 1) if S else None
            mass = rho * B * a.L * t / 1000 * 8          # g per nozzle (8 flaps, plain plate)
            fn = (1.875 ** 2 / (2 * math.pi)) * math.sqrt(Ee * 1e6 * (t / 1000) ** 2 /
                                                          (12 * rho * 1000 * (a.L / 1000) ** 4))
            rows.append(dict(material=name, orient=orient, E=Ee, t_stiff_mm=t_stiff, t_mm=t,
                             t_in=t / 25.4, sigma_MPa=sig, MS_static=ms, mass_g=mass, fn_Hz=fn,
                             hdt_C=hdt, src=src))
    for r in rows:
        ms = "n/a" if r["MS_static"] is None else f"{r['MS_static']:+.1f}"
        print(f"{r['material'][:30]:30} {r['orient']:3}  t {r['t_in']:.3f} in ({r['t_mm']:.2f} mm)"
              f"  stiff-only {r['t_stiff_mm']:.2f}  sigma {r['sigma_MPa']:.1f} MPa  MS {ms:>6}"
              f"  8 flaps {r['mass_g']:5.1f} g  fn {r['fn_Hz']:6.0f} Hz  HDT {r['hdt_C']} C")
    if a.json:
        json.dump({"M_Nmm": M, "F_N": F, "rows": rows}, open(a.json, "w"), indent=1)


if __name__ == "__main__":
    main()
