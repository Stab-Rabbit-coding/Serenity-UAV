# DuraForm PA CF test request (draft email)

Status: DRAFT, not sent (2026-12-06; flap fatigue series added 2026-12-13, owner). Moved to `docs/coupon-requests/` (see `README.md`). Basis: `docs/MATSPEC_SLS_PA_CF.md` §4 (process control) and §8
(coupon plan); Brief L open items (`docs/THEME_N_DECISION_BRIEFS.md`): insert pull-out, wall and fit
checks. Fill the bracketed fields before sending. The 185 °F (85 °C) test point is the top of the
servo-bay thermal estimate (WBS NAC-64-SERVO-THERMAL); replace it with a measured ESC-bay temperature
when one exists. Coupon STLs: `airframe/stls/coupons/` (2026-12-11).

Author: Steve Griffing, PE(CSE), CISSP-ISSEP, CPP (GitHub Stab-Rabbit-coding) -- owner direction.
AI note: Drafted by Claude (Claude Opus 5.5, Anthropic), 2026-12-06, per AGENTS.md sec. 3.
License: CC BY-SA 4.0 (SPDX-License-Identifier: CC-BY-SA-4.0)

---

**Subject:** Test coupon request: DuraForm PA CF (SLS) material qualification

Hello [Bureau / 3D Systems applications contact],

We are qualifying 3D Systems DuraForm PA CF (datasheet 3DS-30108A) for flight structure on a small
UAS. The published data gives typical values in one orientation only, with no build-axis (Z)
properties. We would like to commission the coupons and tests below, built on the production machine
and parameter set you would use for our flight parts.

## 1. Mechanical coupons

Unless noted, at least 5 specimens per orientation per build, from **3 separate builds**,
conditioned per **ASTM D618** before test.

| Test | Standard | Orientations |
|---|---|---|
| Tensile strength, modulus, elongation | ASTM D638 Type I | X (recoat direction), Y, Z (built upright) |
| Flexural strength and modulus | ASTM D790 | Flat, on edge, upright |
| Pin bearing strength | ASTM D953 (bureau-built specimens to the current edition; no STL supplied) | Hole axis in Z and in XY |
| Elevated-temperature tensile | ASTM D638 at 140 °F (60 °C) and 185 °F (85 °C) | Z |

Please report individual results, means and standard deviations, and the failure mode for each
specimen.

The D638 Type I and D790 bars are attached (`pa12cf_coupon_d638.stl`, `pa12cf_coupon_d790.stl`), modelled
flat to nominal dimensions. Please build them in the orientations above, or substitute your own
standard files to the current editions.

## 2. Threaded-insert coupons (#2-56 brass heat-set)

- Bosses Ø0.283 in (7.2 mm) OD with a Ø0.126 in (3.2 mm) × 0.169 in (4.3 mm) bore, on a
  0.75 × 0.75 × 0.125 in grip plate (attached: `pa12cf_coupon_insert.stl`), built with the boss
  axis in Z and in XY. At least 5 of each. The bore is our estimate for a #2-56 insert; if your
  insert maker's data calls for a different bore, please tell us before building.
- Inserts installed by your standard heat-set process. Please record the tip temperature and
  installation method.
- Tests: **axial pull-out** and **torque-out**, reporting peak load or torque and failure mode.
  Please also note any boss-wall distortion or bulging after installation.
- Please quote your standard #2-56 heat-set insert, or we can supply one.

## 3a. Flexural fatigue coupons (nozzle flaps)

The nozzle flaps are thin 0.115 in (2.92 mm) plates in cyclic bending, printed flat. No fatigue data exist for this material, so we are commissioning this series (not only a quote):

- **Specimen:** `pa12cf_coupon_d7774_flap_fatigue.stl`, a 5.0 × 0.50 × 0.115 in (127 × 12.7 × 2.92 mm) bar at the flap's own thickness. **Build it flat** (thickness along the build axis, Z), exactly as the flight flaps will be built. If your ASTM D7774-22 specimen clause calls for different dimensions, please tell us before building.
- **Method:** ASTM D7774-22, Procedure A (three-point bending), load-controlled, R = 0.1, at **5 Hz or less**. Please log the specimen surface temperature and stop the test if it rises more than 18 °F (10 °C).
- **Static reference first:** five bars to ASTM D790 at the same depth, to set the flexural strength S_f.
- **Fatigue series:** at least three stress levels, about 60 %, 45 % and 30 % of S_f, with three specimens per level, run to failure or to a run-out of **10⁷ cycles**.
- **Proof level:** three specimens at a maximum outer-fibre stress of **2,400 psi (16.5 MPa)**, three times our design stress, to 10⁷ cycles.
- **Report:** cycles to failure, failure location and mode, stiffness drop over the test, temperature log and the build record.
- **Optional, please quote separately:** a component test on the attached flight flap (`pa12cf_coupon_flap_component_fatigue.stl`, built flat). It would be clamped at the hinge knuckle, with the load applied 0.60 in (15.3 mm) along the panel. We would supply the fixture drawing.

## 3. Small detail coupons (as-printed fit checks)

Attached are STL files (`pa12cf_coupon_lug_slot.stl`, `pa12cf_coupon_cover_boss.stl`) for:

- a lug-pedestal detail with a 0.059 in (1.5 mm) wall and a 0.012 in (0.3 mm) per-side slot
  clearance;
- a cover-boss detail.

Printed in the flight orientation, 3 of each. Please measure the critical dimensions and return the
parts to us.

## 4. Process and capability information

1. Your stated dimensional tolerance for DuraForm PA CF, and your minimum buildable wall thickness
   and feature size.
2. Any build-axis or elevated-temperature data you already hold for this powder.
3. A written process record with each build: machine model and serial, powder lot,
   virgin-to-refresh ratio, layer thickness, laser parameters, chamber temperature, part position,
   and cool-down.
4. Whether witness coupons can be built alongside future flight parts from the same build.
5. Any fatigue (S-N) data you already hold for this powder (the flap series in section 3a is commissioned regardless).

## 5. Quote and schedule

Please provide a quote and lead time for items 1–3, and separately for the section 3a fatigue series and the optional flap component test.
Electronic results (CSV or similar) plus a summary report are preferred.

Thank you,
[Name]
[Company / project]
[Phone / email]
