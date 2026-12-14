# Decision brief: trunnion-to-pod interface and nacelle axial retention (64 mm nacelle)

**Date:** 2026-12-14. **Status:** owner decided I-C + R-E (2026-12-14; I-A first, then I-C); see §11. **WBS:** NAC-64-TRUN-AXIAL,
NAC-64-TRUN-INSTALL, NAC-64-TRUN-BOLTS (`airframe/wings-nacelles/WBS.md`).
**Measured by:** `tools/trunnion_interface_brief.py` on the published, baked meshes (starboard;
the port parts are its mirror). Numbers: `docs/figures/trunnion_interface_brief.json`.
**Author note:** drafted by Claude (Anthropic) under the owner's direction, per `AGENTS.md`.

## 1. The decisions

The owner asked for a printed retainer ring with 3 × #2-56 brass screws, plus retaining compound on
the inner races, to hold the nacelle on the spar stub. That ring does not fit. The trunnion's bearing
barrel wall is 0.100 in (2.54 mm), and nothing on the trunnion may go wider than the gear tip, r
0.819 in (20.8 mm). That leaves no room for a #2-56 insert with 0.079 in (2.0 mm) walls.

Measuring the joint to find a ring that does fit turned up two worse defects. **As published, the
trunnion cannot be fitted into the pod, and its flange screws cannot be fitted.** So this brief asks
two questions:

- **Part 1 (I):** how the trunnion enters the pod and is fastened to it. A fix is required here; the
  choice is only which fix.
- **Part 2 (R):** how the nacelle is held axially on the stub. This is the original question.

One more fact changes Part 2. Bonding the inner races to the stub with retaining compound defeats the
nacelle's documented service model: "sliding the nacelle off the spar exposes the entire wing tip
face. **The nacelle is the cover.**" (`docs/WING_ATTACH_INTERFACE.md` §4.4; the 10 AWG disconnect bay
in `nacelle_pod_64mm_tandem.scad` is reached no other way).

## 2. What was found (measured 2026-12-14)

![Trunnion joint today, real section](figures/trunnion_interface_current.png)

| # | Finding | Measured |
| --- | --- | --- |
| A | **The trunnion cannot be installed.** The ring gear sits inside the pod cavity, behind a register opening smaller than the gear. The flange sits outside that opening, and is larger again. The trunnion fits in neither direction, and the cavity is blind on its far side. Step 2A-1.5 of the build guide ("enter the trunnion from inside the nacelle") cannot be carried out. | Pod register r 0.749 in (19.03 mm) from u 0.48 in (12.2 mm) to the face. Gear tip r 0.819 in (20.8 mm). Interference 0.070 in (1.77 mm). Flange r 1.063 in (27.0 mm). |
| B | **The three #4-40 flange screws cannot be fitted.** On the Ø1.791 in (45.5 mm) circle, the magnet carrier wall (r 0.911 in (23.14 mm), u 16.5 to 17.0 mm) roofs each clearance hole. Each SCREW-440-BRASS-TRUN head would also overlap the carrier wall by 0.107 in (2.71 mm). | 66 % of each shank's area is roofed. |
| B2 | Even with the holes open, the existing heads would hit the wing-tip pad's encoder lobe during the tilt sweep. | −0.033 in (−0.84 mm), first contact at −6° |
| C | **Nothing holds the outer races at the open end of the seat (u 0).** Under a load toward the wing, the trunnion slides 0.012 in (0.3 mm) until the pilot rubs the pad. That also changes the encoder air gap. | — |
| D | **The inner races slip on the stub.** Under a load away from the wing, nothing holds the nacelle at all (J-NAC-TRUNNION-BRG "retention: unknown"). | — |

**Load path for both directions (red = missing today):**

![Free-body / load-path chain](figures/trunnion_interface_fbd.png)

## 3. Statics and dynamics (common to every option)

The load case is spanwise acceleration of one nacelle's rotating assembly, m = 2.207 lbm (1.001 kg)
(`tools/nacelle_hw_mass_harness.py`). The load factors are the ones `docs/structural_analysis.md`
already uses: 4 g limit (3 g gust + 1 g manoeuvre) × 1.5, and 9 g crash × 1.5.

| Case | Load factor | Axial force |
| --- | --- | --- |
| Limit | 4 g | 8.8 lbf (39.3 N) |
| Ultimate | 6 g | 13.2 lbf (58.9 N) |
| **Crash ultimate (design)** | 13.5 g | **29.8 lbf (132.5 N)** |

At the design load, each element of the load path sees:

| Element | Area | Stress at 29.8 lbf (132.5 N) | Allowable |
| --- | --- | --- | --- |
| 2 × 6804 inner races, retaining compound on the stub | 1.363 in² (879.6 mm²) | 22 psi (0.151 MPa) | Compound shear strength on CF with activator: **requires verification** (datasheet values are for steel) |
| R-A thread stripping, external (printed ring), Le 0.16 in | 0.493 in² (318 mm²) | 60 psi (0.417 MPa) | SLS PA-CF shear: **requires verification**. The only cited strength is tensile 84 MPa, XY (`allowables.json`). |
| R-A thread stripping, internal (trunnion) | 0.605 in² (390 mm²) | 49 psi (0.340 MPa) | as above |
| R-B groove shoulder shear (1.4 mm shoulder, Ø33.8) | 0.230 in² (148.7 mm²) | 129 psi (0.891 MPa) | as above |
| R-C bond (barrel end face + skirt) | 0.788 in² (508.6 mm²) | 38 psi (0.261 MPa) | Epoxy-to-SLS-PA12 adhesion: **requires verification** (PA12 is hard to bond) |
| Flange screws, Part 1 options with screws | per screw | 9.9 lbf (44.2 N) each, plus the bond | #4-40 or #2-56 insert pull-out in SLS PA-CF: **requires verification** (`allowables.json` `insert_pullout`) |
| 6804 bearing, axial | — | 5.4 % of C0r 2.45 kN [REF-BRG-002] | Deep-groove axial static limit: check the JTEKT catalogue (not cited here) |

The thread stripping areas use the standard UN shear-area expressions at basic dimensions,
1-3/8-16 UN. Internal: A = π·Le·D·[½ + 0.57735·n·(D − E)]. External: A = π·Le·D1·[½ +
0.57735·n·(E − D1)]. Here E = D − 0.6495/n and D1 = D − 1.0825/n. The source tables are ASME B1.1
and FED-STD-H28/2B; the citation **requires verification** (not re-read for this brief). Every
stress is below 1 % of the only cited PA-CF strength, so strength is not what decides this. Fit,
service and mass decide it.

## 4. Part 1 — getting the trunnion in, and fastening it

![Part 1 options](figures/trunnion_interface_part1.png)

All three options open the pod's register bore to Ø1.669 in (42.4 mm) out through the face, which
clears the gear (Ø41.6). The trunnion gets a matching register band, Ø1.665 in (42.3 mm), at u 12.5
to 14 mm. That keeps the existing 0.1 mm diametral fit. The trunnion then enters from the **wing
side, gear first**, before the nacelle goes on the wing. The options differ only in how the flange is
held:

- **I-A (recommended) — #4-40 brass SHCS moved outside the magnet carrier.**
  - Bolt circle Ø2.024 in (51.42 mm), at 176.2°, 252.5° and 328.8°.
  - All three sit inside the collar's solid arc (167.3° to 337.8°), with 0.079 in (2.0 mm) of wall
    beside each insert. The rest of the circle is the pinion relief.
  - Collar rim (last 0.24 in (6 mm)) and flange grow from Ø2.126 in (54.0 mm) to Ø2.343 in
    (59.5 mm).
- **I-B — bond only.** Epoxy the flange to the collar with no screws. Nothing else changes, but the
  trunnion and its bearings can never come out again.
- **I-C — #2-56 brass SHCS outside the carrier.**
  - Bolt circle Ø1.982 in (50.34 mm), at 175.4°, 252.5° and 329.6°.
  - Collar rim and flange grow to Ø2.268 in (57.6 mm).
  - Smaller growth than I-A, but smaller screws carry the whole nacelle load path.

![Flange plane: what the bolt heads must clear](figures/trunnion_interface_angular.png)

| Check | I-A #4-40 outside the carrier | I-B bond only | I-C #2-56 outside the carrier |
| --- | --- | --- | --- |
| **Statics** | 3 screws + bond; 9.9 lbf (44.2 N) per screw at crash | bond only; area as today, strength unverified | 3 smaller screws + bond, same load |
| **Function** | Installs from the wing side; trunnion removable with the nacelle off the wing | Installs; permanent, so no bearing service | As I-A |
| **Structural** | Insert to bore 0.098 in (2.49 mm); insert to collar OD 0.080 in (2.02 mm); flange hole to OD 0.095 in (2.41 mm); head 0.010 in (0.25 mm) clear of the carrier | No new walls | Insert to bore 0.093 in (2.37 mm) |
| **Mechanism** | Heads clear the wing by 0.046 in (1.16 mm) over −6° to +141°. Tip-fairing bore must grow from r 1.102 in (27.99 mm) to r ≥ 1.211 in (30.75 mm). Inserts stay clear of the pinion relief. | No change at the fairing | Heads clear by 0.072 in (1.82 mm); fairing bore r ≥ 1.173 in (29.8 mm) |
| **Weight** | +0.0100 lbm (4.5 g) per side, upper bound (the pinion relief removes about half of the collar growth) | +0.0004 lbm (0.2 g) | +0.0063 lbm (2.9 g) |
| **Canonical shape** | Internal to the wing-nacelle junction: the collar and flange sit between the pod face and the wing tip, aft-covered by the wing-fixed fairing. Not on a canonical shell. | none | as I-A, smaller |

## 5. Part 2 — holding the nacelle axially on the stub

![Part 2 options](figures/trunnion_interface_part2.png)

- **R-A (recommended) — threaded retaining ring + retaining compound.**
  - The trunnion barrel extends 0.20 in (5 mm) past the spar tip, to Ø1.575 in (40.0 mm) OD, with a
    printed **1-3/8-16 UN** internal thread. Its minor diameter, 1.307 in (33.21 mm), lets the
    32 mm bearings pass.
  - A printed ring (ID Ø25.0, the same inner-race clearance as the seat lip LIP_D) screws in
    against the outer race. It has spanner slots.
  - It is installed on the bench before the trunnion goes into the pod, and comes out with the
    trunnion.
  - Retaining compound locks the inner races to the stub.
- **R-B — internal spiral retaining ring (302 stainless) + retaining compound.**
  - The ring sits in a groove printed in a 0.10 in (2.5 mm) barrel extension.
  - The extension OD must also be Ø40, to keep 2.0 mm of wall under the groove.
  - The ring is about 0.77 in (19.5 mm) from the AK7455. That is outside `HALL_KEEPOUT_R` = 10 mm
    (`docs/TILT_ENCODER_WIRING_EMI_SPEC.md`), but it adds ferrous material, so redo the in-situ
    calibration.
- **R-C — bonded printed retainer cup + retaining compound.** Simplest to make. Replacing a bearing
  means cutting the cup off.
- **R-E — threaded ring (as R-A) + a wing-fixed keeper on a flange overhang, and no compound.**
  - The flange overhangs the collar. Two brass keepers, screwed to the wing, hook behind it.
  - The keepers come off from outside, so **the nacelle still slides off the spar** and the service
    model survives.
  - It needs a keeper layout of its own: wing tip-face inserts behind the fairing, and the hook
    rubs the flange through the sweep.
- **R-D — screwed ring on insert bosses (the original ask): rejected.** The bosses reach r 0.913 in
  (23.2 mm). They would not pass even the opened Ø42.4 register.

| Check | R-A threaded ring + compound | R-B spiral ring + compound | R-C bonded cup + compound | R-E threaded ring + keeper |
| --- | --- | --- | --- | --- |
| **Statics** | thread 60 psi (0.42 MPa); compound 22 psi (0.15 MPa) | groove 129 psi (0.89 MPa) | bond 38 psi (0.26 MPa), unverified | keeper hooks share 29.8 lbf (132.5 N); layout not drawn |
| **Function** | Outer races held both ways. Inner races bonded: **nacelle removal means breaking the compound bond** (medium-strength grade; force unknown) | as R-A | as R-A; the cup is not removable | Nacelle slides off after the keepers come off; no bond |
| **Structural** | Extension wall 0.100 in (2.54 mm) outside the thread; printed 16 TPI thread in SLS, tolerance unverified (use a class 1A/1B fit) | 2.0 mm under the groove (needs the Ø40 extension) | cup 0.079 in (2.0 mm) | flange overhang and hooks need sizing |
| **Mechanism** | Extension r 0.787 in (20.0 mm) in the r 0.838 in (21.28 mm) cavity; nothing turns inside it. Ring ID clears the stub. Cable exits the spar through the ring: re-run the cable-route check. | as R-A, plus encoder recalibration | as R-A | Keeper vs tip fairing and the tilt sweep: not yet checked |
| **Weight** | +0.0094 lbm (4.3 g) per side | +0.0023 lbm (1.1 g) plus about 0.6 g for the Ø40 extension | +0.0052 lbm (2.4 g) | +0.0171 lbm (7.8 g), ESTIMATE |
| **Canonical shape** | inside the pod cavity: none | none | none | flange overhang in the junction: internal |

## 6. Weight and balance

![Mass change per side](figures/trunnion_interface_mass.png)

The recommended pair, I-A + R-A, adds 0.0194 lbm (8.8 g) per side and 0.0387 lbm (17.6 g) per
aircraft. Taking the current ledger and the ledger's thrust requirement (9,480 gf):

| | Now (`auw_ledger.json`, hover_twin_2200) | With I-A + R-A |
| --- | --- | --- |
| AUW | 14.86 lbm (6,738.3 g) | about 14.89 lbm (6,755.9 g) |
| T/W | 1.4069 | about 1.4032 |

Pivot residual:

- The ring and extension are axisymmetric about the tilt axis, so they only dilute the residual.
- The collar growth lies on the 167° to 338° arc. That moves the nacelle CG by under 0.001 in
  (0.01 mm) along the duct axis.
- The residual stays about +0.058 mm. It is re-measured at re-bake (gate 0.25 mm).
- The ledgers pick the change up at re-render: `tools/auw_ledger.py --write` and
  `check_bom_mesh_sync.py --write`.

## 7. Canonical shape

Every option is internal or sits in the wing-nacelle junction. The collar and flange sit between the
pod face and the wing tip face, and the wing-fixed tip fairing covers them aft. None of it is part of
a canonical hull shell (QMx REF-CAD-003, REF-CAD-002, REF-CAD-004). I-A grows the visible collar ring
by 0.108 in (2.75 mm) radially, and the fairing bore grows to suit. The fairing's outer surface does
not change.

## 8. Options side by side, recommendation

| | Fixes A + B | Holds both ways | Nacelle slides off for service | Mass per side | New parts |
| --- | --- | --- | --- | --- | --- |
| **I-A + R-A** | yes | yes | only by breaking the compound bond | 0.0194 lbm (8.8 g) | retaining ring |
| I-A + R-E | yes | yes | **yes** | 0.0271 lbm (12.3 g) | ring + 2 keepers + wing inserts |
| I-A + R-B | yes | yes | only by breaking the compound bond | 0.0123 lbm (5.6 g) | spiral ring (bought) |
| I-B + R-C | yes (bonded) | yes | no; trunnion and bearings permanent | 0.0057 lbm (2.6 g) | cup |

**Recommendation: I-A + R-A**, provided routine nacelle removal is not needed:

- I-A is the only Part 1 option that keeps the trunnion and bearings serviceable and the #4-40
  fasteners the design already carries.
- R-A is the owner's concept (ring + compound) made to fit. It adds no ferrous metal, needs no
  bought special part, and its ring comes out with the trunnion.

**If the owner wants the nacelle to keep sliding off the spar** (the documented service model for
the 10 AWG disconnect bay), choose **R-E** instead of R-A. Its keeper layout is then the next
design task.

## 9. Work list if I-A + R-A is chosen

1. `nacelle_pod_64mm_tandem.scad`:
   - open the register to Ø42.4 through the face;
   - collar rim to Ø59.5 over the last 6 mm, outside the pinion relief;
   - COLLAR_BOLT_D 51.42; inserts at 176.2°, 252.5° and 328.8°.
   - Re-render and re-bake both pods.
2. `nacelle_trunnion_64mm.scad`:
   - register band Ø42.3; FLANGE_D 59.5; BOLT_CIRCLE_D 51.42 and the new BOLT_ANGLES;
   - the 1-3/8-16 UN extension; asserts for each wall above.
   - Re-bake. Correct the stale "6704" comments while there; the bearing is 6804ZZ.
3. New `nacelle_trunnion_retainer_64mm.scad` and its STL (PA-CF, spanner slots). Add a BOM row and
   joint J-NAC64-TRUN-RETAINER.
4. Retaining compound and CF activator as BOM consumables (product and grade UNVERIFIED). Add to
   joint J-NAC-TRUNNION-BRG.
5. `tools/nacelle64_wing_fairing.py`: bore r ≥ 30.75 mm; regenerate both fairings.
6. Then:
   - gates (check_nacelle_deps, bom_mesh_sync, auw_ledger, joint register);
   - pivot residual;
   - `nacelle64_assembly_check.py`: static, sweep and cable route.
7. Build guide:
   - 2A-1: trunnion in from the wing side, gear first;
   - 2A-1: ring on the bench before the trunnion goes in;
   - Phase 3 step 6: compound on the inner races.
   - Cards 03 and 11.

## 10. Still unverified

- SLS PA-CF shear, bearing and insert pull-out allowables (`allowables.json`: requires verification).
- Printed 1-3/8-16 UN thread fit and strength in SLS. Bench a coupon ring before committing.
- Retaining compound on CF (activator), its shear strength, and the force needed to break it for
  nacelle removal.
- 6804ZZ inner-ring shoulder d1, against the ring ID Ø25 (the same open question as LIP_D).
- The ASME B1.1 / FED-STD-H28 citation for the thread shear-area expressions.
- The tip-fairing skin thickness after the bore grows.
- The R-E keeper layout (only if R-E is chosen).

## 11. Decision and what was built (2026-12-14)

**The owner chose I-A + R-E, then I-C in place of I-A**, so the wing-tip fairing grows less.
Correction to §4 and §7: the collar is the round nose of the wing-fixed tip fairing, so a larger
collar rim does change the fairing's outer surface.

**I-C (installability and flange screws), built:**

- Pod register opened to Ø42.4 (`TRUNNION_REG_D`); trunnion register band Ø42.3 (`REG_D`).
- 3 × #2-56 × 1/4 in brass SHCS on a Ø50.34 circle at 175.4°, 252.5° and 329.6°. Heads sit 0.25 mm
  outside the magnet carrier.
- Collar rim (last 6 mm) and flange Ø57.6.
- Measured on the baked meshes:
  - opening r 0.834 in (21.18 mm) against the widest trunnion part, r 0.819 in (20.80 mm);
  - screw holes 0 % roofed;
  - 0 mm³ overlap among pod, trunnion and fairing, at rest and over −6° to +141°.

**R-E (axial retention), built:**

- **Outer races:** a printed 1-3/8-16 UN retaining ring (`nacelle_trunnion_retainer_64mm.scad`,
  0.0043 lbm (1.93 g)) in a 0.20 in (5 mm) threaded extension. Both halves come from
  `trunnion_retainer_thread_64mm.scad` and mate with zero interference when screwed in.
- **Keeper: a tangential brass wire lock**, changed twice during layout:
  - hooks on a flange overhang (§5) have no wing material to mount on;
  - screwing the fairing to the wing fails because near the tip the wing is a shell, solid only
    0.13 in (3.3 mm) between the spar bore and its internal void.
- **How the wire lock works:**
  - A band on the pod collar at the rim radius, r 1.134 in (28.8 mm), carries a groove at
    u −0.144 to −0.073 in (−3.65 to −1.85 mm), floor r 28.0.
  - The **bonded** tip fairing carries two ribs, r 29.0, on its aft half, straddling that groove.
  - A 1/16 in brass wire (`KEEPER-WIRE-NAC64`), pre-bent to r 1.14 in, is pushed in tangentially
    from the front, and both ends are bent over the fairing's front edges.
- **Verified on the meshes:**
  - the wire clears pod, fairing and trunnion (0 mm³);
  - the nacelle moved 0.024 in (0.6 mm) either way along the spar hits the wire;
  - with the wire pulled, the nacelle slides 1.18 in (30 mm) off the spar clear of the fairing;
  - the 10 AWG wires clear all wing-fixed parts over the sweep (0 mm³).
- **Load at crash ultimate:** 29.8 lbf (132.5 N) over a 3.6 in (91 mm) arc with 0.028 in (0.7 mm)
  engagement each side, about 300 psi (2 MPa) bearing (SLS PA-CF bearing allowable requires
  verification).

**Fairing:**

- Bore r 1.173 in (29.8 mm); outer half-thickness at the axis r 1.252 in (31.8 mm), up from 30.0,
  +6 %.
- 0.046 lbm (21.0 g); 0 mm³ overlap with the wing and pinion.
- The OD-17 junction CFD drag figure is stale until re-run.
- The fairing must be bonded before the nacelle is hung.

**Weight and balance:** nacelle 2.221 lbm (1,007.4 g); pivot residual +0.051 mm; ledger AUW
14.88 lbm (6,748.7 g). T/W is now 1.264, on the owner's 0.9 tandem factor.

**Still open:**

- The printed thread fit and the keeper-wire running wear: bench coupons.
- The flange screw torque and length.
- Re-running the junction CFD for the thicker fairing.
- The nav lead crossing (NAC-64-NAV-CROSS).
- `nacelle64_assembly_check.py` cannot load the pod as one manifold (pre-existing, as before this
  change), so its pod-relative checks need a body-by-body loader.

## Reproduce

```bash
python3 tools/trunnion_interface_brief.py   # writes the six figures and the JSON
```
