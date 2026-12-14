#!/usr/bin/env python3
"""od17_fairing_section.py -- one source for the OD-17 tilt-joint fairing section (OD17-TOOLS-01).

The NACA 00xx section, the wing trailing-edge line and the section outline were copied into
`nacelle64_optD_aft_fairing.py`, `nacelle64_optD_glove.py` and `od17_junction_cfd/geom.py`, and the
copies differed: the trailing-edge half-thickness floor was 0.039 in (1.0 mm) in the first two and
0.024 in (0.6 mm) in the CFD bodies.  All three now import this module.

  * `naca_half(xc, t)`: NACA 4-digit symmetric half-thickness, closed-TE-free form (open TE),
    per unit chord.
  * `TE_HALF_FLOOR` = 1.0 mm: the printed part's floor (the CFD end plates carried 0.6 mm, 0.4 mm
    thinner than the print; picked 2026-12-14 so the CFD body is the printed body).
  * `te_line_baseline(x)`: the measured wing TE line used by the printed tools,
    176.0 + 0.42 (x - 84.3) mm (measured 176.0 @ 84.3, 180.2 @ 94.3, 186.5 @ 109.3).
  * `te_line_from_wing(te_at, x1, x2)`: the same line measured from a given wing (CFD tool).
  * `fair_outline(x, z_te, pz, s, r)`: the section from the round nose (radius r about the
    tilt axis) to the TE, max thickness at x/c 0.30 on the axis.

Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP
AI note: Refactor by Claude (Anthropic, Claude Opus 5.5) under the author's direction, 2026-12-14.
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""
from __future__ import annotations

import numpy as np

TE_HALF_FLOOR = 1.0     # [mm] trailing-edge half-thickness floor (printed part)
X_MAX_T = 0.30          # max-thickness station, on the tilt axis


def naca_half(xc, t):
    """NACA 00xx half-thickness at chord fraction xc for thickness ratio t (unit chord)."""
    return 5 * t * (0.2969 * np.sqrt(xc) - 0.1260 * xc - 0.3516 * xc ** 2
                    + 0.2843 * xc ** 3 - 0.1036 * xc ** 4)


def te_line_baseline(x):
    """Wing trailing-edge Z at span station x [mm], the measured line of the printed tools."""
    return 176.0 + 0.42 * (x - 84.3)


def te_line_from_wing(te_at, x1: float = 90.0, x2: float = 150.0):
    """A straight TE line through the wing's own TE at x1 and x2 (te_at(x) -> Z)."""
    z1, z2 = te_at(x1), te_at(x2)
    k = (z2 - z1) / (x2 - x1)
    return (lambda x: z1 + k * (x - x1)), k, z1


def chord_and_t(x, z_te, pz, half_t):
    """Section chord and thickness ratio: max half-thickness half_t at x/c 0.30 on the axis."""
    c = (z_te(x) - pz) / (1.0 - X_MAX_T)
    t = 2 * half_t / c / (2 * naca_half(X_MAX_T, 1.0))
    return c, t


def fair_outline(x, z_te, pz, s, r=28.0, floor=TE_HALF_FLOOR):
    """(Z, upper Y, lower Y) of the fairing section at span x: round nose of radius r about the
    axis, then NACA aft of the axis; s is the LE->TE spacing in [0, 1].  Y < 0 is up."""
    c, t = chord_and_t(x, z_te, pz, r)
    zle = pz - r
    zte = z_te(x)
    z = zle + s * (zte - zle)
    yh = np.where(z < pz, np.sqrt(np.clip(r ** 2 - (z - pz) ** 2, 0, None)),
                  naca_half(np.clip((z - pz) / c + X_MAX_T, 0, 1), t) * c)
    yh = np.maximum(yh, floor)
    return z, -yh, yh
