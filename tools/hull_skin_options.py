#!/usr/bin/env python3
"""hull_skin_options.py -- fuselage skin options for HULL-FDM-SKIN: mass and stiffness.

Compares, over the hull area that is plain 0.079 in (2.0 mm) wall today:
  today      2.0 mm skin, no foam
  foam       0.060 in skin + pour foam at a stated depth (owner rule 2026-12-19)
  ribs       0.060 in skin + printed triangle (isogrid) or diamond (+/-45 deg) ribs, no foam

Why this tool exists: tools/sls_min_wall.py passes a 0.060 in skin "foam-backed" by treating the
foam as an elastic foundation, which needs something rigid BEHIND the foam.  The fuselage interior
is the tail EDF's open air duct, so the foam's inner face is free.  There the foam only adds
bending stiffness to the skin.  This tool computes that (transformed section) and compares it with
printed ribs.  CORRECTED 2026-12-27: the first version used the MASS smear 3 b d / h as if it were
stiffness and overstated the ribs' stiffness (2.47 x instead of 1.17 x at 60 mm, 3 mm tall).

Inputs: PLAIN_CM2 is the area tools/hull_skin_thin.py could thin on 2026-12-27, backed out from its
measured volume change (37.5 and 28.6 cm3) over 0.476 mm.  The plain 2.0 mm wall totals about
2,468 cm2; the rest is held at full wall by that tool's keep zones (joints, mounts, landing path).
Material: tools/fdm_materials.py (REF-MAT-019), modulus 5,800 MPa flexural with the ASSUMED 0.5 Z
knockdown.  Foam 2 lb/ft3 at Ec 1.0 MPa ASSUMED (tools/sls_min_wall.py):
SUPERSEDED for foam by tools/hull_foam_skin.py, which uses a maker's data sheet (REF-MAT-020, about
5 x stiffer) and counts only skin where foam fits.  The foam rows here are too pessimistic.
Failure mode checked: skin bending rupture and deflection under the 10 lbf handling load.
Limit of the rib rows: they count ribs over the thinned area only.  The trial build of 2026-12-27
found that area split into 140 patches; unbroken ribs also cross skin that keeps full wall, and the
net saving then falls to about zero (WBS HULL-FDM-SKIN).
Not checked: rib buckling, fatigue, crash loads.  Engineering review required before use.

Run:  python3 tools/hull_skin_options.py

Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP
AI note: Written by Claude (Anthropic, Claude Opus 5.6) under the author's direction, 2026-12-27.
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sls_min_wall as mw  # noqa: E402

PLAIN_CM2 = {"forward (head + cargo)": 788.0, "aft (middle + rear)": 601.0}
RHO = 1.08e-3            # g/mm3 PA12-CF, REF-MAT-019
RHO_FOAM = 32.04e-6      # g/mm3, 2 lb/ft3
E_SKIN = 5800.0 * 0.5    # MPa, flexural x ASSUMED Z knockdown
S_SKIN = 160.0 * 0.5     # MPa, flexural strength x ASSUMED Z knockdown
T_NOW, T_NEW = 2.0, 1.524
G_OZ = 28.3495
RIBS = (("triangle", 60.0, 3.0), ("triangle", 60.0, 4.0), ("diamond", 35.0, 3.0),
        ("diamond", 40.0, 4.0), ("diamond", 45.0, 5.0), ("diamond", 45.0, 4.0))


def stiffness(t: float, layers: list[tuple[float, float, float]]) -> float:
    """EI per unit width (N mm) of a skin t plus (E, depth, area fraction) layers behind it."""
    parts = [(E_SKIN, t, 1.0, t / 2)] + [(e, d, f, t + d / 2) for e, d, f in layers]
    ea = sum(e * d * f for e, d, f, _ in parts)
    na = sum(e * d * f * z for e, d, f, z in parts) / ea
    return sum(e * f * (d ** 3 / 12 + d * (z - na) ** 2) for e, d, f, z in parts)


def handling(t: float, radius: float, ei: float | None = None) -> tuple[float, float]:
    """(factor of safety, deflection mm) for the 10 lbf press on a simply supported panel."""
    d = (ei if ei else E_SKIN * t ** 3 / 12) / (1 - mw.NU ** 2)
    w = mw.P_HAND * radius ** 2 * (3 + mw.NU) / (16 * math.pi * d * (1 + mw.NU))
    return S_SKIN / mw.stress_ss(mw.P_HAND, radius, t), w


def main() -> int:
    area = sum(PLAIN_CM2.values()) * 100.0
    now = stiffness(T_NOW, [])
    thin = area * (T_NOW - T_NEW) * RHO
    print(f"thinnable skin {area / 645.16:.0f} in2 ({area / 100:.0f} cm2); thinning it to 0.060 in "
          f"saves {thin / G_OZ:.1f} oz ({thin:.0f} g) before anything is put back")
    for name, a in PLAIN_CM2.items():
        print(f"  {name}: {a / 6.4516:.0f} in2 ({a:.0f} cm2)")
    fos, w = handling(T_NOW, 50.0)
    print(f"today, 2.0 mm on a 4 in panel: handling FS {fos:.1f}, deflection {w:.1f} mm")
    for depth in (12.7, 6.35):
        foam = area * depth * RHO_FOAM
        ei = stiffness(T_NEW, [(mw.EC, depth, 1.0)])
        print(f"foam {depth / 25.4:.2f} in: adds {foam:.0f} g; net {(foam - thin) / G_OZ:+.1f} oz "
              f"({foam - thin:+.0f} g); stiffness {ei / now:.2f} x today")
    b = T_NEW
    for kind, pitch, d in RIBS:
        # Mass smears every rib; stiffness along any one direction only counts the ribs'
        # component along it.  Triangles (isogrid, height h): mass 3 b / h, stiffness b / h
        # [REF-NASA-003].  Diamonds (+/-45 deg, spacing p): mass 2 b / p, stiffness
        # 2 (b / p) cos^4 45 = b / (2 p).
        if kind == "triangle":
            h = pitch * math.sqrt(3) / 2
            mass_f, stiff_f, inradius = 3 * b / h, b / h, h / 3
        else:
            mass_f, stiff_f, inradius = 2 * b / pitch, b / (2 * pitch), pitch / 2
        rib = area * d * mass_f * RHO
        ei = stiffness(T_NEW, [(E_SKIN, d, stiff_f)])
        fos, w = handling(T_NEW, inradius)
        print(f"{kind} ribs {b / 25.4:.3f} x {d / 25.4:.2f} in at {pitch / 25.4:.2f} in "
              f"({b:.2f} x {d:.1f} at {pitch:.0f} mm): add {rib:.0f} g; net "
              f"{(rib - thin) / G_OZ:+.1f} oz ({rib - thin:+.0f} g); stiffness {ei / now:.2f} x "
              f"today; pocket handling FS {fos:.1f}, deflection {w:.2f} mm")
    return 0


if __name__ == "__main__":
    sys.exit(main())
