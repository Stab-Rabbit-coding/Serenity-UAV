# Coupon request drafts (PA12-CF materials)

Draft emails asking US print services for the material-qualification coupons in
`docs/MATSPEC_SLS_PA_CF.md` §8 and the Brief L open items. All are **DRAFTS, not sent**. The owner
fills in the bracketed fields and sends them.

The vendor list is from `docs/procurement/pa12cf_us_sources_research.md`. Constraints (owner,
2026-12-06):
- US production and domestic shipping, because of shipping cost and tariffs on overseas sources;
- ITAR and ownership are not constraints (open source, not electronics).

| # | File | Vendor | Material (process) | Published Z data |
|---|---|---|---|---|
| 01 | `01_3d-systems_duraform-pa-cf.md` | 3D Systems / bureau | DuraForm PA CF (SLS), **selected flight material** | No |
| 02 | `02_xometry_nylon-12-cf.md` | Xometry, North Bethesda, MD | Nylon 12 CF = ALM PA 602-CF (SLS) | No |
| 03 | `03_shapeways_pa12-carbon-reinforced.md` | Shapeways (US production to be confirmed) | PA12 Carbon-Reinforced = ALM PA 640-GSL (SLS) | **Yes** (33 MPa Z) |
| 04 | `04_crp-usa_windform-xt-2-0.md` | CRP USA, Mooresville, NC | Windform XT 2.0 (SLS) | No |

All four use the same test scope as 01:
- tensile, flexural, pin bearing and hot tensile coupons;
- #2-56 heat-set insert pull-out and torque-out (owner 2026-12-11: SAE);
- as-printed fit coupons;
- a process record.

Results go to MATSPEC §8. The coupon STLs are in `airframe/stls/coupons/` (2026-12-11; source
`airframe/openscad/coupons/pa12cf_qual_coupons.scad`). Attach the seven STLs to each request (the flap-fatigue bar and flight flap added 2026-12-13 for the commissioned section 3a series). D953
pin-bearing specimens are bureau-built. Not covered:
Stratasys Direct (Nylon 12CF is FDM), Fathom, Fictiv and Jawstec. These were not verified, because
their sites refused automated fetches.

Author: Steve Griffing, PE(CSE), CISSP-ISSEP, CPP (GitHub Stab-Rabbit-coding) -- owner direction.
AI note: Drafted by Claude (Claude Opus 5.5, Anthropic), 2026-12-06, per AGENTS.md sec. 3.
License: CC BY-SA 4.0 (SPDX-License-Identifier: CC-BY-SA-4.0)
