# Material specification MS-SLS-PACF — SLS DuraForm PA CF flight parts

**Revision:** Rev U, 2026-11-11, issue B (build-axis factors from proxy data; coupons pending). **Status:** **approved by the owner
2026-11-11** (issue B). The §2 build-axis factors remain ESTIMATES until the §8 coupons replace them. **Applies to:** every Serenity UAV part printed in DuraForm PA CF (`AGENTS.md` §7:
hull sections, nacelle pods, collars, brackets, trays, gears, wing skins, fairings).
**Author:** Steve Griffing, PE(CSE), CISSP-ISSEP, CPP (owner) — drafted by Claude (Anthropic, Claude
Opus 5.5) under the author's direction, with the `3d-print-design` and `mechanical-engineering` skills.
**License:** CC BY-SA 4.0 — see LICENSES/CC-BY-SA-4.0 (SPDX-License-Identifier: CC-BY-SA-4.0)

> ⚠️ **ENGINEERING REVIEW REQUIRED — this output is not a substitute for a qualified engineer.**
> Every result, calculation, and recommendation produced with this skill **must be independently
> reviewed and accepted by a properly qualified individual** — a licensed Professional Engineer or an
> equivalently qualified authority for the jurisdiction and discipline — **before it is applied to
> any system carrying risk to life or safety.** This skill informs engineering judgment; it does not
> replace it. It is reference material provided AS-IS (see LICENSE §5), is not an engineering
> service, and does not constitute a sealed, certified, or reviewed work product for any specific
> project.

Requirement wording follows `AGENTS.md` §6: **shall** is mandatory, **should** is recommended, **may**
is optional.

## 1. Material

DuraForm PA CF, 3D Systems: **33 % carbon-fibre-filled nylon 12**, selective laser sintering.
Datasheet 3DS-30108A (10-23), REF-MAT-015, re-read from the 3D Systems product page 2026-11-11; that
page still links only this revision.

| Property (ASTM method) | Value | Status |
|---|---|---|
| Solid density (D792) | 0.040 lbm/in³ (1.11 g/cm³) | typical |
| 24 h water absorption (D570) | 0.47 % | typical |
| Tensile ultimate (D638 Type I) | 12,200 psi (84 MPa); **did not yield** | typical, XY implied |
| Tensile modulus (D638) | 1,230 ksi (8,500 MPa) | typical, XY implied |
| Elongation at break (D638) | **3.8 %** | typical |
| Flexural strength / modulus (D790) | 19,700 psi (140 MPa) / 1,010 ksi (7,000 MPa) | typical |
| Izod notched / unnotched (D256 / D4812) | 1 ft-lbf/in (52 J/m) / 9 ft-lbf/in (490 J/m) | typical |
| HDT at 66 / 264 psi (D648) | 357 °F (181 °C) / 351 °F (177 °C) | typical |
| **Build-axis (Z) properties** | **not published** | the sheet gives one value per property and no orientation |
| Electrical properties | not published ("complete data set ... Q1 2024", not issued) | — |

**What the data mean for design.** The values are *typical* (means), not design allowables. The
material does not yield and breaks at 3.8 %: it is **brittle** for design purposes. A comparable
material from another maker, ALM PA 602-CF (23 % carbon-filled PA12, sheet in
`airframe/datasheets/PA-602-CF-Data-Sheet-2021.pdf`), also publishes XY values only (85 MPa,
7,900 MPa, 4 %). Neither supplier states Z properties.

## 2. Design values (interim, until §8 coupons are tested)

1. **Failure theory.** Treat PA CF as brittle: maximum normal stress (or modified Mohr for combined
   compression), stress concentration factors applied in full, no plastic redistribution, and no
   credit for yield.
2. **Orientation.** Where the drawing fixes the build orientation so that the principal stress lies in
   the build plane, design to the XY typical value. **Where it does not, or where the load path
   crosses layers, design to 0.44 x the typical strength and 0.35 x the typical modulus**
   (`sls_materials.Z_STRENGTH_PA_CF`, `Z_MODULUS_PA_CF`). Where the load is in-plane but its
   direction within the layer is not controlled, use 0.65 x strength and 0.41 x modulus (`Y_*`).
   Source: the closest published 33 % carbon-fibre PA12 data, ALM PA 603-CF (EOS datasheet,
   ASTM D638: Z/X 0.44 strength, 0.35 modulus) and Protolabs UK PA12 Carbon Filled Black
   (ISO 527: 0.53, 0.35); `reports/SLS Z axis strength.md`. ESTIMATE: neither is DuraForm PA CF, the
   values are means, and no filled-SLS flexural Z data exist (apply the tensile ratios to flexure).
   Unfilled SLS PA12 loses only about 10 % in Z; carbon fibre aligned in the recoat direction is why
   this powder loses more than half. Coupons (§8) settle it.
3. **Factors of safety.** Load-bearing parts: 1.5 basic x 1.5 special = **2.25** on limit load
   (declared judgment after the 14 CFR §23.2265 special-factor model, REF-FAA-002). The special factor
   covers both process variability and the gap between typical and statistically based values.
   Non-load-bearing parts: 1.5. Bonded and bearing joints: no allowable exists, so the joint shall
   be qualified by test.
4. **Compression.** No compressive value is published. Use the tensile ultimate (ASSUMED,
   `sls_materials.py`).
5. **Fatigue.** No endurance limit and no S-N data. A part under cyclic load (gear teeth, tilt-joint
   parts, motor mounts, nozzle drive) shall be qualified by cycle test to its service life; static
   margins do not cover it.
6. **Temperature and moisture.** The HDT is high, but no elevated-temperature strength is published.
   Parts that run above 140 °F (60 °C) (nacelle pods near the motors, ESC bays) shall be checked by
   coupon at the service temperature. Moisture: test coupons conditioned per ASTM D618.
7. **Stiffness.** Use flexural modulus for skins and bending, tensile modulus for struts and members,
   each x 0.35 when orientation is not fixed.

## 3. Build orientation (mandatory)

- Every PA CF drawing and STL release shall state the build orientation: which part axis is the
  machine Z (build) axis, and the recoat (X) direction if the part is loaded in-plane. Without it the
  part shall be designed to the Z-knocked values in §2.
- Orient so the principal tensile and bending stresses lie in the build plane, and so that no
  load-bearing joint (bolt boss, insert, lug, snap) is loaded across layers.
- Large shells (hull sections, pods) cannot be in-plane everywhere. Their analysis shall either use
  Z-knocked values or show the stress direction against layers region by region.
- Avoid stair-stepping on tensile surfaces (REF-MFG-001 p. 13).

## 4. Process control

- The service bureau shall print under a written process specification recorded with each build:
  machine model and serial, powder lot, virgin-to-refresh ratio, layer thickness, laser parameters,
  build-chamber temperature, part position in the build, and cool-down. This is the 14 CFR §23.2260(b)
  model: a process that needs close control is part of the design record (REF-FAA-002).
- Flight-article builds shall carry witness coupons (§8) from the same build.
- A change of machine, powder supplier or parameter set re-opens qualification of the parts it makes.
- Hollow parts shall have at least two escape holes of more than 0.08 in (2 mm) diameter
  (REF-MFG-001 p. 6). Foam-filled parts shall have a fill hole and a vent.

## 5. Geometry rules

| Feature | Rule | Source |
|---|---|---|
| Minimum wall | per `docs/SLS_MIN_WALL_THICKNESS.md`; **interim floor 0.059 in (1.5 mm)** for this filled powder | corrected 2026-11-11, see §6 |
| Load-bearing free-standing wall | 0.110 in (2.8 mm) any orientation; 0.077 in (2.0 mm) XY fixed | stiffness parity with the old CF-PETG basis |
| Running clearance | at least 0.012 in (0.3 mm); 0.008 in (0.2 mm) minimum | REF-MFG-001 pp. 7, 12 |
| Hole diameter | at least 0.059 in (1.5 mm) recommended | `3d-print-design` reference (uncited) |
| Long sections, mounting | elongate one hole at least 0.2 in per 4 in (5 mm per 100 mm) | REF-MFG-001 p. 13 |
| Fillets | at every re-entrant corner of a loaded part, radius at least the wall thickness (declared) | brittle: Kt applies in full |
| Tolerance | design to ±0.012 in (±0.3 mm) or ±0.3 %, whichever is larger, until the bureau states its own | `3d-print-design` reference (uncited) |
| Lattice struts | the guide shows struts to about 0.020 in (0.5 mm) for unfilled powder (REF-MFG-001); for PA CF use at least the 1.5 mm wall floor until shown otherwise | interim |
| Joints | `AGENTS.md` §7: two-wall contact annulus and a positive-stop shoulder; insert wall at least 0.079 in (2.0 mm) to a bore | project rule |

## 6. Correction to the minimum-wall basis

`docs/SLS_MIN_WALL_THICKNESS.md` first used 0.039 in (1.0 mm) as an SLS process floor citing
REF-MFG-001 p. 15. That page gives ">1mm" as the wall of a pressure-tight SLS **tank**, not a minimum
wall, and the guide (2019) predates PA CF. `tools/sls_dfm_audit.py` (`MIN_WALL_MM = 1.0`) carries the
same citation. **The interim floor is 0.059 in (1.5 mm)** until the service bureau states its
minimum for this powder. Logged as WBS SLS-WALL-FLOOR.

## 7. Inspection and acceptance

1. **Visual**: no delamination, open porosity, curl or unfused regions; escape holes clear.
2. **Mass**: each flight part shall weigh within ±3 % (declared) of its mesh mass at 1.11 g/cm³, the
   BOM value enforced by `tools/check_bom_mesh_sync.py`. A light part suggests porosity; a heavy one
   suggests trapped powder.
3. **Dimensions**: interfaces (bores, register faces, insert holes, mating seams) shall be measured
   against the drawing.
4. **Witness coupons**: each flight build's Z tensile coupons shall meet or exceed the Z design value
   the part analyses used.
5. **Flight-critical joints** (tilt joint, wing root, gear) should get CT or sectioned first articles.
6. **First article**: the first build of each flight part shall be proof-loaded to limit load where
   a test fixture exists.

## 8. Coupon test plan (qualifies the §2 proxy factors)

| Test | Standard | Orientations | Count |
|---|---|---|---|
| Tensile strength, modulus, elongation | ASTM D638 Type I | X (recoat), Y, Z (built upright) | at least 5 per orientation per build |
| Flexural strength and modulus | ASTM D790 | flat, on edge, upright | at least 5 per orientation per build |
| Pin bearing (insert and bolt holes) | ASTM D953 | hole axis in Z and in XY | at least 5 each |
| Conditioning | ASTM D618 | all | before test |
| Elevated temperature | D638 at 140 °F (60 °C) and the worst nacelle temperature | Z | at least 5 |

Coupons shall come from at least three builds, ideally on the production machine, before a
statistically based design value is set. The orientation knockdown becomes the ratio of the Z mean to
the XY mean; set the interim design value to the Z mean minus three standard deviations until enough
builds exist for a basis value. The ASTM standards above are not yet catalogued in `REFERENCES.md`;
catalogue them, with editions, before the plan is issued.

## 8a. Print-shop data for other SLS PA12-CF powders (owner-supplied, 2026-12-06)

The owner supplied these three documents on 2026-12-06. The values below were read from each
document directly. **None of them is DuraForm PA CF**, so they inform the §2 proxies and the
geometry rules but do not replace REF-MAT-015 or the §8 coupons.

| Source | What it gives |
|---|---|
| Stratasys Direct, *Nylon 12 CF Laser Sintering Material Specifications* (2017), stored as `airframe/datasheets/StratasysDirect-LS-Nylon-12-CF-Datasheet-0317.pdf` | XY / ZX ("upright"), ASTM:<br>• tensile 8,750 / 7,500 psi (60 / 51 MPa), **ZX/XY 0.85**<br>• flexural 16,400 / 10,200 psi (113 / 70 MPa), **0.62**<br>• tensile modulus 530 / 357 ksi (3,654 / 2,461 MPa), **0.67**<br>• flexural modulus 880 / 360 ksi (6,067 / 2,482 MPa), 0.41<br>• elongation 5.7 / 5.3 %<br>• HDT at 264 psi 341 / 260 °F (172 / 127 °C)<br>• density 0.0387 lbm/in³ (1.07 g/cm³)<br>The sheet calls these "typical values ... should not be used for design specifications". |
| Stratasys Direct, *Selective Laser Sintering Design Guidelines*, DG_SLS_Stratasys_Direct_04192023 (owner's saved Showpad page; not stored: 24 MB, vendor guide) | • Tolerance ±0.015 in (0.4 mm) or ±0.003 in/in, whichever is greater<br>• Minimum wall 0.040 in (1.0 mm); walls 1.0–3.0 mm<br>• Minimum feature 0.030 in (0.8 mm); natural edge radius 0.4 mm<br>• Boss diameter 2–3 × the insert diameter<br>• Holes in thick material print small ("hoop shrink")<br>• Inserts are a secondary operation: stainless Keensert KNCA miniature non-locking inserts bonded with 3M Scotch-Weld 2216 gray epoxy<br>• Tolerance and wall figures are for the bureau's process, not this powder |
| Additive Plus, *PA12-CF Carbon-Filled Nylon Technical Data Sheet* (owner's saved page) | Tensile ~72 MPa, tensile modulus ~5,000 MPa, elongation ~4 %, flexural modulus ~4,000 MPa, HDT (0.45 MPa) ~170 °C, density ~1.05 g/cm³. "Indicative"; **no build orientation given**. |
| 3D Systems, *SLS Design Guide* (June 2019), already in the repo at `airframe/datasheets/3D-Systems_SLS_Design_Guide_en_final.pdf` | • ≥ 0.3 mm clearance between printed parts to prevent fusing (0.2 mm minimum for a sphere hinge)<br>• Blind bosses need a ≥ 2 mm hole at the base for powder removal<br>• Self-tapping plastic screws: apply conventional boss practice |

**What this changes.**

1. **§2 Z factors stay.** This is the first published build-axis data for an SLS PA12-CF, and it
   gives ZX/XY = 0.85 for tensile strength and 0.62 for flexural strength. That is less severe than
   the §2 proxies (0.44 strength, 0.35 modulus) taken from ALM PA 603-CF and Protolabs. The §2
   factors stay, because they are the conservative bound until the §8 coupons. The 0.62 flexural
   ratio supports keeping a Z knockdown at all.
2. **Tolerance.** The ±0.3 mm in §5 is uncited. Stratasys Direct states ±0.4 mm (±0.003 in/in) for
   its process. Fits that rely on less than 0.4 mm per side may need fitting by hand. Ask the flight
   bureau for its own figure.
3. **Minimum wall.** Both bureaus build 1.0 mm walls (Stratasys Direct 1.0 mm; 3D Systems tanks
   > 1 mm). The 1.5 mm interim floor in §5 is the project's choice for this filled powder and stays.
   A wall between 1.0 and 1.5 mm is buildable but needs an owner waiver.
4. **Inserts.** Stratasys Direct recommends bonded stainless key-locking inserts (Keensert KNCA +
   3M 2216), not heat-set inserts, for SLS production parts. Cover bosses Ø7.2 for an insert of
   about Ø3.2 sit at 2.25 ×, inside the 2–3 × rule.

## 9. Open items

- PA CF build-axis data: none published by 3D Systems (checked 2026-11-11). Proxy factors in §2 from
  `reports/SLS Z axis strength.md`; production-machine coupons (§8) replace them.
- Minimum wall for this powder: ask the bureau (SLS-WALL-FLOOR). Two other bureaus state 1.0 mm (§8a).
- Bureau tolerance for the flight build: §5 assumes ±0.3 mm; Stratasys Direct states ±0.4 mm (§8a).
- Foam-core properties for foam-filled parts: no datasheet for FOAM-PU-2LB.
- Elevated-temperature and fatigue data: none.
- Textbook methods used by the minimum-wall study (Roark, Timoshenko, Allen) and the ASTM methods
  above: catalogue in `REFERENCES.md`.
