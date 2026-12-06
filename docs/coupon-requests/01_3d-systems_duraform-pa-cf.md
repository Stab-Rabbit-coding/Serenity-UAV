# DuraForm PA CF test request (draft email)

Status: DRAFT, not sent (2026-12-06). Moved to `docs/coupon-requests/` (see `README.md`). Basis: `docs/MATSPEC_SLS_PA_CF.md` §4 (process control) and §8
(coupon plan); Brief L open items (`docs/THEME_N_DECISION_BRIEFS.md`): insert pull-out, wall and fit
checks. Fill the bracketed fields before sending. The 185 °F (85 °C) test point is the top of the
servo-bay thermal estimate (WBS NAC-64-SERVO-THERMAL); replace it with a measured ESC-bay temperature
when one exists. The two detail-coupon STLs promised in item 3 are not yet generated.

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
| Pin bearing strength | ASTM D953 | Hole axis in Z and in XY |
| Elevated-temperature tensile | ASTM D638 at 140 °F (60 °C) and 185 °F (85 °C) | Z |

Please report individual results, means and standard deviations, and the failure mode for each
specimen.

## 2. Threaded-insert coupons (M2 brass heat-set)

- Bosses Ø0.283 in (7.2 mm) OD with a Ø0.126 in (3.2 mm) × 0.169 in (4.3 mm) bore, with the boss
  axis in Z and in XY. At least 5 of each.
- Inserts installed by your standard heat-set process. Please record the tip temperature and
  installation method.
- Tests: **axial pull-out** and **torque-out**, reporting peak load or torque and failure mode.
  Please also note any boss-wall distortion or bulging after installation.
- Insert part number: [to be confirmed; we can supply inserts, or please quote your standard M2
  heat-set insert].

## 3. Small detail coupons (as-printed fit checks)

We will supply STL files for:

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
5. Any fatigue (S-N) data for this material. If none exists, a quote for a tension-tension fatigue
   series on Z coupons, R = 0.1, 10⁶ cycles, at three stress levels.

## 5. Quote and schedule

Please provide a quote and lead time for items 1–3, and separately for the item 4.5 fatigue series.
Electronic results (CSV or similar) plus a summary report are preferred.

Thank you,
[Name]
[Company / project]
[Phone / email]
