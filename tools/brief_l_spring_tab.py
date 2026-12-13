#!/usr/bin/env python3
"""brief_l_spring_tab.py -- Brief L forward-lug hold-down: size the 301 stainless spring tab.

Model: a straight cantilever strip, clamped on the forward cover boss under the cover, loaded at its
tip by the forward CM07 lug (radial).  Bending about the strip's thickness:
    rate k = E b t^3 / (4 L^3),   stress sigma = 6 P L / (b t^2)     (Roark, cantilever, end load)
The real tab is bent along its route (tools/brief_l_cover_options_fig.py: about 20 mm free length
from the boss edge to the lug); treating it as straight is an ESTIMATE to be checked by test.

Loads (Brief L, from tools/nozzle64_f1_drive.py servo free body):
  limit outward reaction, forward lug = 1.59 N (peak radial) + 0.35 N (inertia, ASSUMED) = 1.94 N
  design (ultimate) load                       = 2.25 x limit = 4.37 N         (MATSPEC sec. 2.3)
Criteria (declared judgement, ENGINEERING REVIEW REQUIRED):
  * preload at the worst print stack (installed deflection - 0.4 mm, Stratasys Direct tolerance)
    must stay >= the limit load, so the lug never lifts;
  * stress at the design load <= the A666 Full Hard minimum yield, 965 MPa;
  * stress at the nominal preload <= 0.5 x the A666 Full Hard minimum tensile (1275 MPa)
    = 638 MPa, against relaxation and vibration fatigue (no fatigue data held: TEST).
Material: Atlas Steels 301/301L/301LN Grade Data Sheet (rev. 23/04/2021), ASTM A666 Full Hard:
  tensile 1275 MPa min, 0.2 % proof 965 MPa min; E 193 GPa (annealed, typical).
  airframe/datasheets/AtlasSteels-301-301L-301LN-Grade-Data-Sheet-2021.pdf

Usage:  python tools/brief_l_spring_tab.py
Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP (GitHub Stab-Rabbit-coding) -- owner direction.
AI note: Tool by Claude (Claude Opus 5.5, Anthropic), 2026-12-06, per AGENTS.md sec. 3.
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""

from __future__ import annotations

E, SY, SU = 193000.0, 965.0, 1275.0          # MPa
LIMIT, DESIGN, TOL = 1.94, 2.25 * 1.94, 0.4  # N, N, mm
SHIM_IN = (0.008, 0.010, 0.012, 0.015)       # common shim thicknesses, inch


def check(t: float, b: float, L: float, d0: float) -> dict:
    k = E * b * t ** 3 / (4 * L ** 3)
    s = lambda P: 6 * P * L / (b * t ** 2)  # noqa: E731
    p0, pmin = k * d0, k * (d0 - TOL)
    ok = pmin >= LIMIT and s(DESIGN) <= SY and s(p0) <= 0.5 * SU
    return {"t_mm": round(t, 3), "b_mm": b, "L_mm": L, "k_N_per_mm": round(k, 3),
            "install_defl_mm": d0, "preload_N": round(p0, 2), "worst_preload_N": round(pmin, 2),
            "sigma_preload_MPa": round(s(p0)), "sigma_design_MPa": round(s(DESIGN)), "ok": ok}


def main() -> int:
    rows = []
    for tin in SHIM_IN:
        t = tin * 25.4
        for b in (4.0, 5.0, 6.0, 8.0):
            for L in (17.0, 20.0):
                for d0 in (1.5, 2.0, 2.5, 3.0):
                    rows.append(check(t, b, L, d0))
    good = [r for r in rows if r["ok"]]
    good.sort(key=lambda r: (r["b_mm"], -r["install_defl_mm"], r["sigma_preload_MPa"]))
    print(f"limit {LIMIT} N, design {DESIGN:.2f} N; {len(good)} of {len(rows)} pass")
    for r in good[:12]:
        print(r)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
