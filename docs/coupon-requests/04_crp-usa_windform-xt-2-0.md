# CRP USA -- Windform XT 2.0 (SLS carbon-fibre polyamide) test request (draft email)

Status: Reviewed by CRP-USA., sent (2026-12-14) flap fatigue series added 2026-12-13, owner). Part of the coupon-request set in `docs/coupon-requests/`
Cost prohibitive.  Call with CRP USA on 2026-12-17 confirmed that the estimated cost to run the qualification tests is $100,000+, cost to print Serenity is estimated at $7000-$15000.  They recommended that I first build in FDM (Fused Deposition Modeling) or similar lower-cost prototyping methods to validate the design geometry before committing to the high-cost SLS process with advanced materials.  CRP-USA provided links to their technical data sheets showing XY, XZ, and YZ measurements on their XT, RS, and other materials. https://www.windform.com/technical-data-quality/

(see `README.md`). Test scope is the same as `01_3d-systems_duraform-pa-cf.md`, which holds the basis
(MATSPEC §4 / §8, Brief L). Source facts: `docs/procurement/pa12cf_us_sources_research.md`, round 3.
Fill the bracketed fields before sending.

Author: Steve Griffing, PE(CSE), CISSP-ISSEP, CPP (GitHub Stab-Rabbit-coding) -- owner direction.
AI note: Drafted by Claude (Claude Opus 5.5, Anthropic), 2026-12-06, per AGENTS.md sec. 3.
License: CC BY-SA 4.0 (SPDX-License-Identifier: CC-BY-SA-4.0)

---

**Send to:** info@crp-usa.net (published on the Windform XT 2.0 datasheet), or the form at
https://www.crp-usa.net/contact-us/ ("Advices, manufacturability, quotations"). CRP USA, 127 Goodwin
Circle, Mooresville, NC 28115, +1 704-660-0258.

**Engineering note (not for the email).**
- Windform XT 2.0's published XY data is at or above the DuraForm PA CF basis: tensile 12,200 psi
  (83.84 MPa), modulus 1,290 ksi (8,928 MPa), HDT 344 °F (173.4 °C).
- No Z data is published.
- The base polymer is "polyamide-based"; that it is PA12 is UNVERIFIED, so ask.
- Ask whether the parts are printed in Mooresville. The parent company is in Italy.

**Subject:** Test coupon request: Windform XT 2.0 material qualification (US build)

Hello CRP USA team,

We are qualifying **Windform XT 2.0** for flight structure on a small, open-source UAS (not ITAR,
not electronics). The datasheet gives in-plane properties only. Please could you also tell us:
- the base polyamide (PA11 or PA12);
- whether our parts and coupons would be built at your Mooresville facility. Overseas production
  does not suit us because of shipping and tariffs.

## 1. Mechanical coupons

At least 5 specimens per orientation per build, from **3 separate builds**, conditioned per
**ASTM D618** before test.

| Test | Standard | Orientations |
|---|---|---|
| Tensile strength, modulus, elongation | ASTM D638 Type I | X (recoat direction), Y, Z (built upright) |
| Flexural strength and modulus | ASTM D790 | Flat, on edge, upright |
| Pin bearing strength | ASTM D953 (bureau-built specimens to the current edition; no STL supplied) | Hole axis in Z and in XY |
| Elevated-temperature tensile | ASTM D638 at 140 °F (60 °C) and 185 °F (85 °C) | Z |

Please report individual results, means and standard deviations, and the failure mode for each
specimen. If you cannot run a test in-house, please say so and quote the rest; we can place the
testing with a lab and only need the as-built coupons from you.

The D638 Type I and D790 bars are attached (`pa12cf_coupon_d638.stl`, `pa12cf_coupon_d790.stl`), modelled
flat to nominal dimensions. Please build them in the orientations above, or substitute your own
standard files to the current editions.

## 2. Threaded-insert coupons (#2-56 brass heat-set)

- Bosses Ø0.283 in (7.2 mm) OD with a Ø0.126 in (3.2 mm) × 0.169 in (4.3 mm) bore, on a
  0.75 × 0.75 × 0.125 in grip plate (attached: `pa12cf_coupon_insert.stl`), built with the boss
  axis in Z and in XY. At least 5 of each. The bore is our estimate for a #2-56 insert; if your
  insert maker's data calls for a different bore, please tell us before building.
- Tests: **axial pull-out** and **torque-out**, reporting peak load or torque and failure mode, and
  any boss-wall distortion after installation. Please record the installation method.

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

Attached are STL files (`pa12cf_coupon_lug_slot.stl`, `pa12cf_coupon_cover_boss.stl`) for a lug-pedestal detail (0.059 in (1.5 mm) wall, 0.012 in (0.3 mm)
per-side slot clearance) and a cover-boss detail. Printed in the flight orientation, 3 of each;
please measure the critical dimensions and return the parts.

## 4. Process information

1. Your dimensional tolerance and minimum buildable wall for this material.
2. Any build-axis (Z) or elevated-temperature data you already hold.
3. A process record with each build: machine model, powder lot, virgin-to-refresh ratio, layer
   thickness and part position.
4. Whether witness coupons can be built alongside future flight parts.
5. Any fatigue (S-N) data you already hold for this powder (the flap series in section 3a is commissioned regardless).

## 5. Quote, schedule and shipping

Please quote items 1–3, and the section 3a fatigue series and the optional flap component test separately, with lead time and **domestic (US) ground
shipping**. Electronic results (CSV or similar) plus a summary report are preferred.

Thank you,
[Name]
[Company / project]
[Phone / email]
