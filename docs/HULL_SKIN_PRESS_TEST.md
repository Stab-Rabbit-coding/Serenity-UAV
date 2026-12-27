# Hull skin press test: bare 0.060 in against 0.079 in

License: CC BY-SA 4.0 — see LICENSES/CC-BY-SA-4.0 (SPDX-License-Identifier: CC-BY-SA-4.0)

**Author:** Steve Griffing, PE(CSE), CISSP-ISSEP, CPP (owner). Drafted by Claude (Anthropic, Claude
Opus 5.6) under the owner's direction, 2026-12-27. **Status:** ready to print, not yet run.

> [!WARNING]
> **ENGINEERING REVIEW REQUIRED — this output is not a substitute for a qualified engineer.** Every
> result, calculation, and recommendation produced with this skill **must be independently reviewed
> and accepted by a properly qualified individual** — a licensed Professional Engineer or an
> equivalently qualified authority for the jurisdiction and discipline — **before it is applied to
> any system carrying risk to life or safety.**

> [!CAUTION]
> **This skill informs engineering judgment; it does not replace it.** Applying unreviewed results
> to real equipment or hardware — even where no life-safety risk exists — carries a risk of
> equipment damage or property loss.

**Purpose.** Find out where the fuselage skin can go from 0.079 in (2.0 mm) to a bare 0.060 in
(1.52 mm) without foam. Basis: Brief H2 (`docs/THEME_H_DECISION_BRIEFS.md`), owner choice X1 of
2026-12-27. Work item: HULL-SKIN-PRESS (`airframe/fuselage-mid/WBS.md`).

## Parts to print

All files are in `airframe/stls/coupons/`; source `airframe/openscad/coupons/hull_skin_press_test.scad`.

| Set | Frame (print 1) | Panels (print 3 of each) | Why |
| --- | --- | --- | --- |
| **First** | `hull_skin_press_frame_r2_5.stl` | `hull_skin_press_panel_r2_5_060.stl`, `hull_skin_press_panel_r2_5_079.stl` | radius of most of the thinned hull skin |
| **First** | `hull_skin_press_frame_flat.stl` | `hull_skin_press_panel_flat_060.stl`, `hull_skin_press_panel_flat_079.stl` | checks the calculation at its worst case |
| **Second**, if the first curved set passes | `hull_skin_press_frame_r6_0.stl` | `hull_skin_press_panel_r6_0_060.stl`, `hull_skin_press_panel_r6_0_079.stl` | finds how flat the skin can be and still go bare |

Panels are 4.37 in (111 mm) square along the inner face, resting on a frame with a 4.00 in (102 mm)
square opening. Each panel weighs about 0.72 oz (20 g) at 0.060 in and 0.95 oz (27 g) at 0.079 in.
A solid frame weighs 7.0 to 7.7 oz (198 to 218 g).

- **Panels:** the flight filament (PA12-CF, 20 % carbon fiber), dried, 100 % solid, at the settings
  planned for the hull. Stand each panel on one curved end (flat panels on edge) with a brim, so that
  the layers cross the press as they would in a hull printed standing on end. That hull orientation is
  ASSUMED; if the hull is to be printed another way, print the panels that way instead.
- **Frames:** any stiff filament, at least 40 % infill, as modeled, with supports under the end arches.
  Do not sand the ledge out of shape; the panel shall sit on it all round without rocking.

## Equipment

Bench scale reading to at least 25 lbf, drill press or arbor press, 0.50 in (12.7 mm) diameter flat-ended
rod, a 1/16 in (1.6 mm) rubber disc of the same diameter, lever-type dial test indicator reading 0.001 in,
calipers, safety glasses.

## Steps

> [!WARNING]
> Wear safety glasses. A panel that breaks under load can throw sharp carbon-fiber fragments.

1. Label and weigh each panel. Measure its thickness at the center and four corners. Reject any panel
   more than 0.004 in (0.1 mm) from nominal (ASSUMED limit).
2. Set the frame on the scale.
3. Lay the panel in the frame, printed curve up. Check that it touches the ledge all round.
4. Set the indicator on the scale plate, through the opening in the frame wall, with its tip against the
   center of the panel's inner face. Do not set it on the bench, because the scale sinks under load.
   Zero the scale.
5. Put the rubber disc and rod on the center of the outer face. Press to 1 lbf and zero the indicator.
6. Press slowly to 10 lbf (44.5 N). Read the indicator.
7. Press to 20 lbf (89 N). Read the indicator, hold 10 seconds, and look and listen for cracking.
   Stop early if a flat panel moves more than 0.25 in (6.4 mm).
8. Return to 1 lbf. Read what is left; that is the permanent set.
9. Repeat for all panels. Then press one 0.060 in panel of each shape to failure and record the load.

## Expected readings

Calculated with `panel()` in `tools/hull_foam_skin.py`: linear, simply supported, stiffness across the
layers taken as half the data sheet value (ASSUMED) [REF-MAT-019]. The flat 0.060 in figures are beyond what
a linear model can predict; expect the real panel to move less.

| Panel | 0.060 in at 10 / 20 lbf | 0.079 in at 10 / 20 lbf |
| --- | --- | --- |
| 2.5 in (64 mm) radius | 0.015 / 0.029 in (0.4 / 0.7 mm) | 0.008 / 0.016 in (0.2 / 0.4 mm) |
| 6.0 in (152 mm) radius | 0.030 / 0.059 in (0.8 / 1.5 mm) | 0.017 / 0.035 in (0.4 / 0.9 mm) |
| Flat | 0.210 / 0.420 in (5.3 / 10.7 mm) | 0.093 / 0.186 in (2.4 / 4.7 mm) |

## Pass limits for the 0.060 in panels

All three panels of a shape shall pass every line. The limits are ASSUMED; no standard sets them.

- No more than **0.040 in (1.0 mm)** at 10 lbf (`docs/SLS_MIN_WALL_THICKNESS.md` handling limit).
- No crack, whitening or cracking sound at 20 lbf (`docs/AFT_SKIN_THINNING_STUDY.md` handling load).
- No more than 0.005 in (0.13 mm) of permanent set.

## What the result decides

| Result | Hull skin |
| --- | --- |
| 2.5 in radius passes | Bare 0.060 in becomes a candidate where the skin's radius is 2.5 in or tighter |
| 6.0 in radius also passes | The candidate area extends to skin of 6.0 in radius or tighter |
| Flat fails, as expected | Flat skin keeps 0.079 in |
| 2.5 in radius fails | The hull keeps 0.079 in everywhere, and this test is its basis |

The test covers a hand press on a 4 in panel only. Before any flight hull is thinned, crash and buckling
loads on the head and cargo bay shall also be checked in PA12-CF (Brief H2, "Still unverified").

## Results

| Panel | Mass | Thickness | 10 lbf | 20 lbf | Set | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| | | | | | | |
