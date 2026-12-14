# Wing section polars by XFOIL (2026-12-14)

> [!WARNING]
> **ENGINEERING REVIEW REQUIRED — this output is not a substitute for a qualified engineer.** Every
> result here must be independently reviewed and accepted by a properly qualified individual before it
> is applied to any system carrying risk to life or safety.

<!-- -->

> [!CAUTION]
> The tip section's polar is in largely separated flow, where XFOIL is not reliable. Do not size the
> wing, stall speed or roll control on these numbers without wind-tunnel, 3-D or flight data.

**Purpose.** Brief O, O-3 (owner accepted 2026-12-14): section data for the re-lofted wing, which is no
longer an S1223 (WBS SPAR-20-AERO).

**Method.** XFOIL 6.99 (Debian package), viscous, free transition, Ncrit 9, incompressible. Sections
from `tools/wing_airfoil_integrity.py` `scaled_pts()` (the SCAD's thickness-about-camber scaling),
resampled by spline to 241 cosine-spaced points, then `PANE`. Reynolds number at 40 kt (20.6 m/s) (ISA sea
level), from the repo's chord and speed basis (`wings_s1223_revo.scad` header): root chord 5.08 in (129 mm),
Re 182,000; tip chord 3.66 in (93 mm), Re 131,000. One XFOIL process per angle (this build's batch mode stops
after one point under a virtual display): `tools/wing_xfoil/one.sh NAME RE ALPHA`. Non-converged
angles are dropped. Raw polars: `docs/figures/wing_xfoil/*.txt` (alpha, CL, CD, Cm).

**Check against the true S1223.** CLmax 2.29 at 13.0 deg, Re 182,000: in line with the published
low-Re wind-tunnel data for this section (about 2.2-2.3 at Re 200,000: UNVERIFIED, no REF entry yet).

## Results

| Section | Re | CLmax | (L/D)max | CL at 0 deg | CD at 0 deg | Cm at 0 deg | Converged |
| --- | --- | --- | --- | --- | --- | --- | --- |
| S1223 (reference) | 182,000 | 2.29 at 13.0 deg | 70.8 at CL 1.64 | 1.18 | 0.0186 | -0.271 | 49 / 49 |
| Root, t_scale 1.46 (17.7 % t/c) | 182,000 | 2.13 at 11.5 deg | 54.4 at CL 1.55 | 1.13 | 0.0243 | -0.249 | 42 / 49 |
| Tip, t_scale 2.20 (26.7 % t/c) | 131,000 | 1.15 (unreliable) | 10.6 at CL 0.79 | 0.58 | 0.0729 | -0.095 | 34 / 49 |

**Root.** About 7 % less CLmax and 23 % less peak L/D than the S1223; attached-flow behaviour, so
these are usable first estimates.

**Tip.** The polar has a negative lift slope over -2 to 2 deg and 15 of 49 angles did not converge:
the section is separated over much of its range. Read this as a warning, not as numbers: the
thickened tip carries little lift at high drag. It matters for the wing's total lift (the 7.6 N figure
in the SCAD is still unverified), for tip stall and roll damping, and for cruise drag.

## What closes SPAR-20-AERO

A 3-D answer: a lifting-line or vortex-lattice wing build-up from these section polars (root valid, tip
not), then wind-tunnel or flight data for the tip region. Options that would cut the tip penalty
(owner decision): reduce `THICKNESS_SCALE_TIP` where the spar and wire bores allow, or accept the
tip as a near-zero-lift fairing and size the wing area on the inboard span.
