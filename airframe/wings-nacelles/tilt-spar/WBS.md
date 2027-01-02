# Serenity UAV — Tilt-Spar Migration and Trunnion Pivot Work Breakdown Structure (Detail)

**Author:** Steve Griffing, PE(CSE), CISSP-ISSEP, CPP
**License:** CC BY-SA 4.0 — creativecommons.org/licenses/by-sa/4.0 (SPDX-License-Identifier: CC-BY-SA-4.0)
**Current design revision:** Rev U (2026-11-03, see `docs/WBS.md` §6.5 for changelog)

> **Split detail file of [`airframe/wings-nacelles/WBS.md`](../WBS.md)** (split 2026-12-15,
> owner-approved, Theme N lessons learned action A5). It holds §1.1.4 (except NAC-64-SERVO-01, now in `../nacelle-64/WBS.md`), §1.1.5 and the 2026-11-11 OD-17 tool findings.
> Item IDs and text moved unchanged; the parent file's split index lists which IDs live here.
> Governed by `airframe/AGENTS.md`; federation rules in `docs/WBS_FEDERATION.md`.

---

## §1.1.4 — Tilt-Spar Migration (20 mm fixed CF spar, trunnion pivot, belt drive)

**Owning plan:** `docs/plans/2026-08-29-003-feat-unified-20mm-spar-trunnion-belt-drive-plan.md`
(owner-directed architecture, `docs/plans/2026-08-27-nacelle-wiring-plan.md`;
external source conversation `docs/Tilt-Rotor 10AWG Wire Clearance Analysis.md`).

**Why this section exists.** The four 10 AWG ESC feeds have no viable path under
the Rev R2 architecture: they do not fit the two Ø7 mm wing conduits (two
Ø5.5 mm wires side by side need ≥ 11.0 mm in one round bore), and those conduits
sit 17.65 mm forward of the tilt axis, sweeping a 44.7 mm arc every transition.
The fix is not local — it forces a larger **fixed** hollow spar, a thicker
airfoil to carry it, a pivot that no longer crosses the thrust duct, and a tilt
drive that does not rely on the spar rotating. This **supersedes** the Ø8 mm
rotating-spar architecture in `docs/TILT_SPAR_ANALYSIS.md` §1–§9 and the
Rev S1b spar-station decision in §1.1.2.1 above.

**FROZEN 2026-08-29.** `SPAR_BORE_STATION` **28.0**, `THICKNESS_SCALE`
**1.456** (root t/c 17.7 %), `THICKNESS_SCALE_TIP` **2.190** (tip t/c 26.6 %),
`SPAR_Z` **66.85**, `PIVOT_Z` **116.1** (= CG after ESC1 relocates aft),
canonical offset **−31.1 mm**, hover clearance **+9.8 mm on the 1.5 in gear —
owner-accepted** [1.5 in gear RETIRED 2026-09-06 (LG-31; LANDING_GEAR_ANALYSIS.md sec. 4.8) -- the 3.0 in flight gear is the only configuration]. Trunnion ring envelope **measured**: 53.4 mm OD at X 28.

The station is a **three-way** trade (airfoil / canonical offset / hover
clearance), not the two-way one first recorded — the bore rides the camber
midline, which is lower forward, so moving the station aft improves offset AND
clearance and costs only thickness. 22.0 minimised thickness; 28.0 buys 7.2 mm
of clearance for 1.8 points of tip t/c. Holding the spar at today's *height*
instead of riding the midline is worse than either (tip t_scale → 2.711).

**`PIVOT_Z` = 116.1, AT THE CG.** An earlier draft moved it to 79.0 to keep the
nacelle canonical; **withdrawn** on two independent grounds — (1) owner-directed:
the pivot must sit at the CG so the centre of thrust does not move with tilt (an
off-CG pivot of 32.5 mm swings the *aircraft* CG ~9.2 mm through transition,
with the two nacelles at 28.4 % of AUW), and (2) hover ground clearance. The CG
itself then moves +6.0 mm when ESC1 relocates aft alongside ESC2 at zero added
mass, so 111.5 → **116.1**. (An earlier revision of this paragraph still read
"STAYS 111.5" and quoted the withdrawn station-22 pick; both are superseded by
the FROZEN block above.)

**OQ5 is RESOLVED, not reopened** (2026-08-29, on implementation): the trunnion
is concentric with the spar and the nacelle keeps its canonical station because
the pivot moved *inside* it. No tip-rib offset bracket is needed, and the tilt
axis is not decoupled from the spar axis.

Measured 2026-08-29 (`tools/wing_spar_station_fit.py`, exact 4-circle packing
R/r = 1+√2): the bundle circumscribes **13.28 mm**, so the 16 mm tube named in
the source conversation fits it only as 16 × 14 (1 mm wall, 0.72 mm total
clearance) and its stated `SPAR_BORE_D = 11.0` does not fit at all. Free twist
needs ~16.3 mm bore → **20 mm OD**. At 20 mm the spar must move forward; the
selected station is **28.0** (root `t_scale` 1.456, tip 2.190 — see the FROZEN
block), superseding an earlier 22.0 pick made before the station's effect on
hover clearance was measured. Holding 45.15 mm would cost a 40 % t/c tip.

- [x] **SPAR-20-1 (U1)** — DONE 2026-08-29. `tools/spar_bundle_fit.py` added
    (exact packing ratios, REF-MATH-001, refuses to interpolate);
    `wing_spar_station_fit.py` now solves the **root** `t_scale` too, reports
    solved scales as actual t/c, and reports the UNSCALED camber midline the
    fuselage must derive `SPAR_Z` from. `TILT_SPAR_ANALYSIS.md` §3.6 added.
    Verified: `--bore 20.4 --station 28` → root 1.456 / tip 2.190;
    regression `--bore 8.3 --station 45.15` still reproduces the as-built 1.550.
- [x] **SPAR-20-2 (U2)** — DONE 2026-08-29 (Rev S1e). Station 45.15 → **28.0**,
    bore 8.3 → **20.4**, `THICKNESS_SCALE` 1.00 → **1.46**,
    `THICKNESS_SCALE_TIP` 1.56 → **2.20** (both the solved 1.456/2.190 rounded
    UP per this file's own "not sitting on its own limit" convention — built
    walls 1.19 / 1.21 mm). `SPAR_Z` = **66.85**, derived from the UNSCALED
    camber midline. The Ø7 double-D is **retired entirely**, not re-purposed:
    it could not carry two 10 AWG conductors at any realistic wire OD, and its
    27.5 mm station now falls inside the spar bore. A Ø3.2 nav conduit at
    station 8.0 replaces it. Both wing STLs re-rendered, re-baked, watertight.
- [x] **SPAR-20-3 (U3)** — DONE 2026-08-29, **with two documented relocations.**
    Wing tip built: register pad (three-lobe hull — spar / AK7455 / drive-shaft
    bushing boss), spar through-bore corrected (the Rev R2 module carried
    `rotate([0,90,0])` and was cutting a CHORDWISE hole), bearing seat retired.
    - **The pinch clamp moves to the ROOT.** A Ø30 collar cannot exist in a
      22.83 mm section, and it would have nothing to do against a 5,492 mm²
      bond (~27 kN axial). Wing + bonded spar are one serviceable assembly that
      separates at the fuselage socket. Requirement published as WA-R3.
    - **The garage moves to the NACELLE.** A 10 AWG disconnect needs ~6 mm of
      height; aft of the spar the tip section falls 17.50 → 3.43 mm and that
      depth is already claimed. Requirement published as WA-R10. No hatch is
      needed — the nacelle is the cover.
    Both relocations are recorded in
    `docs/WING_ATTACH_INTERFACE.md` §3.4 / §4.4 with their measured causes.
- [x] **SPAR-20-4 (U4) — BUILT 2026-08-31 (Rev S4, §1.1.3.7) and re-derived at
    Rev S4c (§1.1.3.8).** Trunnion in `nacelle_trunnion.scad` (2 × 6704ZZ, integral
    50T ring gear), through-duct spar/hub/D-flat/collars deleted from pod and stator
    sleeve, 11-fin stator restored. `PIVOT_Z` moved 116.1 → 113.8 → **107.5** once
    the ESC bays were measured (no aft ESC station exists). Original text:
    `PIVOT_Z` **116.1** (pivot = CG stands; the CG itself
    moves +6.0 mm when ESC1 relocates aft alongside ESC2, at zero added mass);
    nacelle trunnion ring at ring-plane X ≈ 28 mm, measured envelope 53.4 mm OD,
    at the existing inter-EDF stator station; delete
    the through-duct spar bore, outboard hub, D-flat, and duct-wall collars;
    **restore the canonical 11-fin stator** (the spar tunnel and 2-fin re-index
    existed only to pass the shaft).
- [x] **SPAR-20-5 (U5)** — WING HALF DONE 2026-08-29; nacelle half is WA-R10/R11.
    Wing bore set, all constant-mm so taper cannot erode the webs:
    8.0 Ø3.2 nav 3-core · 28.0 Ø20.4 spar (carries the 4 × 10 AWG on the tilt
    axis) · 44.5 Ø6.5 AK7455 · 54.0 Ø4.4 tilt drive shaft.
    **Closes the open AK7455 item in §1.1.3.6**: the pocket was still 7 × 7 mm,
    dimensioned around the MT6701 3 × 3 QFN rejected on 2026-07-19, with a Ø3.5
    conduit labelled 4-wire I²C. Now AK7455 QFN24 4×4 on a 10 × 8 board;
    conduit Ø6.5 for the shielded SPI quad + shielded power pair per
    `TILT_ENCODER_WIRING_EMI_SPEC.md` §2.1; ring magnet ID 26 / OD 41.2 (ID 10
    could not pass over a Ø20 spar); `HALL_SENS_R` 11 → **16.8** so the IC still
    reads mid-annulus. §2.3's ≥ 15 mm intra-conduit separation is recorded as a
    **documented deviation** — unachievable in one printed bore, and both groups
    are 100 % braid-shielded, which is the actual mitigation.
- [~] **SPAR-20-6 (U6)** — SUPERSEDED as a *belt* drive by §1.1.5 (plan 004
    KTD1: a spanwise belt cannot reach an X-axis pivot without an added
    right-angle stage, so a shaft + spur pair does the same job with fewer
    parts). WING HALF DONE: Ø4.4 drive-shaft bore at station **53.6**.
    **THE STAGE IS A REDUCTION, NOT A STEP-UP** (owner direction 2026-08-29):
    the shaft turns **more than one revolution** to sweep the nacelle 140°.
    That inverts the ratio and dissolves the impossibility found under the
    step-up reading — plan 004 KTD4's C = 15 mm returned a ring PD of 10.5 mm,
    smaller than the Ø20 spar it must encircle. As a reduction the ring is the
    LARGER member and the geometry closes easily.
    **BUILT: module 0.8, 14T pinion (PD 11.2) / 50T ring (PD 40.0), i = 3.571,
    shaft 1.389 rev per 140°, C = 25.6 → station 53.6.** 36T is exactly one
    revolution (not "more than"); 54T pushes the bore to 55.2 and leaves 1.1 mm
    to the root tenon, under the 1.16 mm floor.
    **OQ1 (servo 180 vs 270) is CLOSED — the question is void.** A multi-turn
    output means the actuator is no longer a limited-rotation servo but a
    continuous-rotation gearmotor or stepper, closed on the AK7455's absolute
    angle. That also retires "travel is the binding constraint" (plan 004 KTD5)
    and makes the encoder load-bearing for CONTROL, not telemetry.
    **NEW OPEN ITEM: actuator re-select** — the DS3225 is ~17× oversized on
    torque and now also the wrong kind of device.
- [x] **SPAR-20-7 (U7) — BUILT 2026-08-30 (Rev S1g; `airframe/fuselage-mid/WBS.md`
    §1.1.1.5 WA-R1/R1b/R2/R4/R6).** Socket Y +21.00 / Z +66.85 / Ø20.4 × 18.5 and the
    80 × 60 bonded root flange are cut; `tools/wing_root_deconflict.py` reports
    CLEAR (re-run 2026-09-15). Original text — Fuselage/cargo-shell re-cut. **Was
    the gating item**: `tools/wing_root_deconflict.py` FAILS at Rev S1e with three
    findings, all one cause — the fuselage still carries `WING_SPAR_Y = +38.15`
    and `WING_SPAR_BORE_D = 8.3`.
    **THE JOINT SPLITS BY LOAD TYPE (revised 2026-08-29, owner: the centre of
    the cargo bay must stay clear).** An earlier revision asked for a 55 mm
    bonded socket; the bay's clear span starts at hull X −100 and the wall skin
    is at −81.33, so only **18.67 mm** of socket depth exists. At that depth the
    socket gives FOS 0.51 on the moment, and since capacity goes as 1/L² no
    socket the bay permits can recover it. So:
    - **socket Ø20.4 × 18.5 mm at hull Y +21.00 / Z +66.85 — SHEAR only**,
      σ 0.31 MPa, **FOS 16**;
    - **bonded root flange 80 (Z) × 60 (Y) mm on the inner sidewall — MOMENT**,
      σ 0.17 MPa, **FOS 29.2**, protruding only its own ~5 mm to X ≈ −86.
    This is **better** than the socket it replaces (FOS 29.2 vs 4.02), because a
    flange reacts over wall AREA instead of socket DEPTH. The bay requirement
    forced a better joint rather than a compromise, and **the bay is no longer
    intruded at all** — the owner-decision item that stood here is closed.
    F688ZZ deleted — a bearing there would let the spar spin under the pinion's
    gear reaction. The LG-11 coupon is **demoted here** from a gate to a
    packaging convenience (flange FOS 29.2 / 87.6 / 274.6 at 5 / 15 / 47 MPa).
    Full spec: `docs/WING_ATTACH_INTERFACE.md` §3, WA-R1/R1b/R2..R6.
- [x] **SPAR-20-8 (U8)** — CLOSED 2026-12-06 as SUPERSEDED: the F1-B servo nozzle drive (pod-mounted KST CM07 + bellcrank, NAC-64-SERVO-F1B) has no spar crank and no trunnion-datum drive; the S6 2026-11-28 triage marked this stale. Original: Re-datum the nozzle drive onto the fixed trunnion
    (a fixed datum is better than the retired rotating one); delete the spar
    crank; re-verify full iris travel.
- [x] **SPAR-20-9 (U9)** — Mass/CG/T-W re-derive (spar 96.2 → 67.5 g/pair, but
    **CLOSED 2026-12-14 (Theme N sweep, group A):** BOM swap finished: SPAR-TILT-4130, BRG-F688ZZ, SPAR-TILT-CF4, BRG-MF104ZZ and PRINT-HALL-HUB set to quantity 0 (the first four were already out of the ledger; the hub was still counted, 2 x 3.17 g, and is now excluded: the ring magnet bonds into the trunnion). In: SPAR-CF-20X16, BRG-6804ZZ (2 per trunnion), PRINT-NAC64-TRUNNION. The GT2 belt/pulley set was never adopted (spur drive, SPAR-25-1). Ledger re-written: AUW 14.842 lbm (6,732.0 g), T/W 1.408 (hover_twin_2200); datum drift, BOM mesh sync and ledger check PASS. The CF allowable REFERENCES entry stays with SPAR-20-ALLOW (procurement).
    thicker skins add), BOM swap (CF tube, trunnion bearings, GT2 belt/pulleys
    in; 4130 tube, F688ZZ, MF128ZZ, keyed-hub hardware out), `REFERENCES.md`
    entries for the CF allowable and belt spec, regenerate and re-bake.

**Standing flags (do not lose):**

- [ ] **NAC-MOULD-01 — nacelle mould-line conformance + nozzle shortening.**
    **2026-12-14 sweep:** (a) superseded by F1 (hinge at the canonical root, flaps 46.6 mm); (c) done by
    NAC-64-CANON-01.a (cowl faired into the canon). Still open: (b) the housing ovalising at the aft end.
    **2026-12-19 re-measure (PR 339, F1 throat vs the canonical shell in the pod frame, sections every 15 deg):**
    the housing stands at most 0.096 in (2.43 mm) proud at az 105 (ventral), Z 6.32-6.65 in (160.5-169 mm), and
    0.065 in (1.65 mm) at az 195, Z 6.89 in (175 mm); was 3.2 / 3.9 mm. At az 105 the canonical radius (~40.2 mm)
    is inside the 40.6 mm ring bore, so the 2.0 mm wall cannot follow it without a smaller ring. OWNER DECISION:
    accept the residual as documented (recommended, as OQ1 did for the overhang) or re-size the ring.
    Owning plan: `docs/plans/2026-08-29-005-nacelle-mould-line-conformance-plan.md`
    (requirements-only). Three deviations from the canonical shell, one of them
    a flight-safety item: (a) flaps 40 → **30 mm** to cut the aft overhang
    36.1 → 26.1 mm and buy 10 mm of hover clearance; (b) close the **deferred**
    Stage 2 ovalising — the housing stands **3.2 mm** proud at Z 166.25 and
    **3.9 mm** at the shell's aft end, and the SCAD says so explicitly ("Fully
    ovalising the housing to the cowl mould line … deferred VERIFY"); the WBS
    `[x]` above covers only the cylindrical taper 35.6 → 33.5, **not** the
    ovalising. (c) intake fairing conformance — the additive blend stands
    **+5.3 mm** proud at Z 0 and crosses the canonical dome near Z 7, which is
    the wavy flange logged in the 08-26 plan's U5.
    **Structural finding:** the overhang cannot be deleted. The tandem stack
    fills the shell to 178.8 of 185.2, leaving **6.4 mm** for a nozzle that
    measures **58.1 mm** — a variable-area iris cannot fit inside a
    canonical-length nacelle. It is reduced and the residual documented.
    **OQ1 RESOLVED 2026-08-29 (owner-accepted):** **+9.8 mm on the 1.5 in gear**
    [1.5 in gear RETIRED 2026-09-06 (LG-31; LANDING_GEAR_ANALYSIS.md sec. 4.8) -- the 3.0 in flight gear is the only configuration],
    reached by combining the 30 mm flaps with station 28.0 and the ESC1
    relocation. ~1 cm is the accepted margin — downstream geometry changes must
    not silently trade it away. The compact gear stays viable.
- [x] **EDF-DATA-01 — back every EDF and ESC figure with a manufacturer datasheet or a
    **CLOSED 2026-12-14 (Theme N sweep, group A):** the current figures (2,370 gf, 24 V, 57.0 A, 1,368 W) trace to `current-specification/flight_limits.json` and the maker's manual [REF-EDF-003]; README thrust lines now cite it. The 50 mm figures (1240 g, 2232 g, 4464 g, 90 % factor) are marked historical in `deferred/aft-edf/README.md`: 1240 g is a seller listing [REF-EDF-001] and the 90 % tandem factor is ASSUMED. The 55 mm aft-EDF figures were already marked superseded. Finding raised from this audit: NAC-64-TANDEM-FACTOR (below).
    user-verified measurement (opened 2026-10-07, owner rule).** Root `AGENTS.md` §5 now forbids
    unsupported component measurements, and the propulsion figures that used to sit in `AGENTS.md`
    moved to the descriptive documents. Audit these and cite the source beside each, or replace
    the value: the 50 mm nacelle EDF thrust (1240 g each), unit mass (70 g), and 90% stator
    efficiency behind the 2232 g per nacelle and 4464 g total used in `README.md`,
    `airframe/README.md`, and `bom_revT`; the 64 mm QX-Motor figures in NAC-64; the 55 mm
    rear-EDF thrust and the ~15% bleed split in `deferred/aft-edf/README.md`. Flag any figure with
    only a seller listing as its source, and request a user measurement (thrust stand) where no
    datasheet exists.
- NAC-64-SERVO-01 (64 mm nacelle) moved to [`../nacelle-64/WBS.md`](../nacelle-64/WBS.md) on 2026-12-15 (split, action A5).

- [x] **LG-HOVER-01 — hover ground clearance — RESOLVED 2026-08-29.** Closed by
    NAC-MOULD-01 + the station/pivot move: **+9.8 mm on the existing 1.5 in
    gear**, owner-accepted. No landing-gear change is forced; the 3.0 in variant
    stays a rough-field option rather than becoming mandatory. Original finding
    retained below for the record.
    **(original)** — hover ground clearance was violated in the DEFAULT
    assembly (pre-existing, found 2026-08-29). The rotating assembly reaches
    nacelle-local Z **221.3** (the iris seats at 166.25 and runs 55.1 beyond —
    36.1 mm proud of the 185.2 mm shell). In hover the tip swings to hull Z
    **−41.39** against a **−38.1 mm** ground plane on the 1.5 in gear [1.5 in gear RETIRED 2026-09-06 (LG-31; LANDING_GEAR_ANALYSIS.md sec. 4.8) -- the 3.0 in flight gear is the only configuration] that
    `serenity_assembly.py` L505-518 calls "the ACTIVE (compact, default)
    variant" — a **3.3 mm strike on every vertical takeoff and landing**. The
    3.0 in gear clears by +38.6 mm. Either make the 3.0 in gear mandatory rather
    than "kept for rough-field missions", or shorten the nozzle stack. Sets the
    floor `PIVOT_Z ≥ 92.9` (3.0 in gear, 20 mm margin). Belongs to the landing-
    gear/fuselage WBS as much as this one — cross-file item.

- [ ] **NAC-64-TANDEM-FACTOR — the ledger counts the second fan of each tandem at full rated thrust
    (found 2026-12-14, EDF-DATA-01 audit).** `auw_ledger` and README take 4 x 2,370 gf = 9,480 gf; the
    50 mm basis applied an ASSUMED 0.9 tandem factor, and the vane analysis still uses one. A rear
    rotor in the front rotor's straightened wake does not in general add its rated static thrust.
    At an illustrative 0.9 the hover T/W 1.408 becomes about 1.27 (still above the 1.2 floor, WA-R18).
    Establish by thrust stand on the built tandem stack (physical test); until then T/W carries this
    as an unverified assumption.
    **2026-12-14 owner direction: use 0.9 until CFD or a bench gives better.** Applied in
    `tools/auw_ledger.py` (TANDEM_FACTOR): 8,532 gf total; hover_twin_2200 T/W 1.27, heaviest_4000_payload
    1.23 (floor 1.2). The intake CFD cannot supply the factor (no rotor modelled); a rotor (actuator-disc)
    model or the thrust stand is needed to replace it.
    **2026-12-14 flight envelope regenerated on the factor and the ledger.**
    - `tools/flight_envelope_endurance.py` now reads the AUW from `auw_ledger.json` (`hover_twin_2200`;
      the other three configurations are tabulated) instead of the hard-coded 6,091 / 6,318 / 6,336 g.
    - `docs/flight_envelope.md` (Rev U.1) regenerated:
      - T/W 1.223 with the payload (1.264 without);
      - theta_hover 54.8 deg;
      - V_min at 0 deg 105.3 kt (103.6 without payload);
      - hover 57 s PLANNING / 68 s NOMINAL at 194 / 186 A.
    - Density altitude at the 1.2 floor is now about 650 ft with the payload: almost no margin.
    - `docs/POWER_DISTRIBUTION.md` §8.3 T/W corrected (1.61 was the 50 mm baseline). Flagged there:
      its "fixed-wing glide" at the 70 % throttle cap is not available (V_min above V_NE), and the
      ~22 A shed saving is 50 mm basis.
    - Manual synced.
    **2026-12-27 CFD (owner asked for a better thrust figure): the 0.9 is not supported.** OpenFOAM
    actuator discs matched to the maker's fan table give 0.66 at the open hover nozzle and at most
    0.73 (exit radius 1.06 in (27 mm)): T/W 0.91 to 1.01 with payload. Record, checks and limits:
    `docs/NACELLE_TANDEM_THRUST_CFD.md`; tool `tools/nacelle_tandem_thrust_cfd.py`.
    - **Owner 2026-12-27:** the ledger states what is generated, so it carries 0.66 (T/W 0.91 with
      payload). **PARKED in Theme N (owner 2026-12-27):** thrust fixes, Brief H3
      (`docs/THEME_N_DECISION_BRIEFS.md`). Limits: purchased 64 mm rotors, none printed; our own stators; CW and CCW
      both allowed; 8S last. First step on resuming: one stock fan on a thrust stand against the maker's figure.
    - **NAC-64-BUS-248A:** check the 150 A main fuse, connector and feed wires against 228 A (present
      motors, rated) to 248 A (Brief H3 X4) at full throttle.
    - The thrust stand test on the built tandem stack shall come before any hover.
    - **2027-01-02 finding:** the 0.66 leaves out vane loss. Screening with the vanes as drawn gives about 0.51.
      The ledger is unchanged until the stand test or an owner decision.
- [ ] **NAC-64-THRUST-OPT** (owner request 2027-01-02) — optimize vanes, inlet swirl and thrust tube with stock
    64 mm rotors, QF2822-2300KV on 6S. Plan and draft spec:
    `docs/plans/2027-01-02-001-feat-nacelle-thrust-optimization-plan.md`; tool `tools/nacelle_thrust_rank.py`.
    **Run 2027-01-02** (`docs/NACELLE_THRUST_OPT_RESULTS.md`): best design is 5 long airfoil vanes in both stators, nozzle
    trimmed: f 0.72 at 57 A and 0.60 at 44 A, from 0.60 and 0.46. Part: `edf_stator5_64mm.scad`, stand test only.
    Open: stator stress and vibration check, stand test, then the flight pods and ledger.
- [x] **SPAR-20-AERO** — **CLOSED 2026-12-19 (owner): "Aero sign-off approved."** The owner accepts
    the 2-D XFOIL polars (2026-12-14) and the 2-D RANS lean sweep (2026-12-15) below as meeting Brief O
    O-3. The figures themselves keep their labels: the RANS sweep is a single mesh with no grid study
    (UNVERIFIED), the tip is separated at every angle, and no lift figure for this wing may be quoted as
    an S1223 match. Sign-off closes the gate, not those caveats. Original item: the re-lofted section is
    **no longer S1223** (root
    12.1 → 17.6 % t/c, tip 18.9 → 25.5 %). Every aero figure citing this wing —
    including the 7.6 N lift figure at `wings_s1223_revo.scad` L35 — becomes
    **requires-verification** until CFD or bench data exists. Do not present the
    re-lofted wing as an S1223 performance match.
    **2026-12-14 (Brief O, O-3): 2-D XFOIL polars** (`docs/WING_SECTION_XFOIL_2026-12-14.md`): root
    section CLmax 2.13, (L/D)max 54 at Re 182,000 (S1223 reference 2.29 / 71); tip section (t_scale 2.20)
    separated over most of its range at Re 131,000, (L/D)max about 11: a warning, not a number. Still
    open: 3-D build-up, and tip data from tunnel or flight; tip-thickness option for the owner.
    **2026-12-14 (O-3, 2-D RANS tooling):** `tools/wing_section_rans/` (mkcase.py, run.sh, post.py)
    now runs: cases had diverged near iteration 200 from a gmsh boundary-layer thickness default, and
    every OpenFOAM function object aborts in the v1912 build
    (`docs/solutions/runtime-errors/gmsh-boundary-layer-thickness-ignores-nblayers.md`). No RANS polar
    yet; still open: the root/tip polar sweep, a 3-level grid study (GCI), and the LM inflow-turbulence
    sensitivity.
    **2026-12-15 (S7, 2-D RANS lean sweep, UNVERIFIED single mesh)** (`docs/WING_SECTION_RANS_2026-12-15.md`):
    root Cl 1.64 at 8 deg, stalled by 12 deg (XFOIL said CLmax 2.13); tip separated at every alpha
    (agrees with XFOIL). Still open: root 10 deg, GCI, S1223 check against verified published data, URANS tip.
- [x] **SPAR-20-TSCALE** — CLOSED 2026-11-28 (S6): `tools/wing_airfoil_integrity.py` PASS at the built scales
    (root t_scale 1.460, max t/c 17.72 %; tip 2.200, 26.70 %; both closed, valid sections).  Original:
    `s1223_section()` carries a note that `t_scale` was
    intended for 0.85–1.0 and had "left that range long ago" at 1.25. This work
    takes it past 2.0; run `tools/wing_airfoil_integrity.py` before any
    downstream gate.
- [ ] **SPAR-20-ALLOW** — No verified CF tube flexural allowable exists in
    **2026-12-14 (owner, Brief O, O-2):** buy a named tube whose maker publishes flexural data and add a
    REF-MAT entry; then an ASTM D7264 bend coupon on the procured lot before flight.
    **TUBE CHOSEN 2026-12-28 (owner):** Easy Composites CFT-WF-20-18-1, 0.787 x 0.709 in (20 x 18 mm), woven
    finish [REF-MAT-022]. The maker gives tension (650 MPa typical) but NO bending strength, so Brief O's
    published-data wish is not met and the coupon is the only bending figure. Ultimate root moment
    17.84 N.m gives 66 MPa, FOS 4.5 on the stand-in (was 7.4 with the 16.3 mm bore; the 9.0 in
    WING_ATTACH_INTERFACE uses the older 14.60 N.m, now 5.5). STILL OPEN, on the received tube:
    (1) bend coupon; (2) clamp squeeze on a 2 in (51 mm) offcut, ESTIMATE 114 MPa hoop, no allowable;
    (3) feed heating, tube below 248 F (120 C), feeds are rated 302 F (150 C).
    **S6 close-out check 2026-12-28:** the selection is closed; no test result is in the repo, so this item stays
    open. It closes when all three tests are recorded and pass, or when the owner moves them to a later theme.
    `REFERENCES.md`. The FOS 9.1 quoted in the plan was for the 16.3 mm bore and uses a 300 MPa cross-ply
    stand-in; obtain a real coupon/mill figure before release (TODO §0.8).
- [x] **SPAR-20-WIREOD** — **CLOSED 2026-11-12 (owner): the feed wire is Daburn 2617/10**, 0.207 in
    (5.30 mm) nominal OD per its spec sheet [REF-PWR-016], UL 3212, 150 °C, 600 V, 105/30 tinned. It sits
    inside the 0.217 in (5.5 mm) envelope the OD-17 route, channels (`OD17_WIRE_D`) and checks are built
    to, so nothing is re-cut; the 3 × OD bend check at 5.5 mm is conservative for 5.30 mm. Daburn states
    no OD tolerance: measure incoming wire (receiving inspection) against the 5.5 mm envelope. BOM
    WIRE-10AWG updated. Original item: `bom_revS.csv` records no OD for `WIRE-10AWG`. The
    whole bore chain scales off the assumed 5.5 mm; measure the procured wire.
    **2026-11-11 (S2):** still open. The BOM row is a generic marketplace wire with no manufacturer, so
    no datasheet can be cited for what will be procured. The as-built paths (bend R, channel size, bundle
    corridor) all scale off 0.217 in (5.5 mm); the checks re-run in seconds if `WIRE_D` changes. Needs the
    owner's caliper reading of the procured wire, or a named product with a manufacturer datasheet.

- [x] **WIRE-10AWG-MASS — feed-wire mass and terminations (finding 2026-11-12).** The BOM/ledger
    carry WIRE-10AWG at 80 g, the old short-pair figure: about 3.8 ft (1.15 m) of Daburn 2617/10 at
    69.5 g/m. The feed is four conductors per nacelle, eight in all, from the Flight Engineer through
    the CF spar to the disconnect bay; the pod-side runs are 2.43 / 2.78 in (61.7 / 70.7 mm) and the
    wing-side run is not drawn yet. Re-derive the length and mass when it is (likely several times
    80 g). Also: the BOM previously named XT30 connectors on this wire; XT30 class is about 30 A,
    below the 44 A design current, and the drawn route ends at M3 stud ring terminals in the bay.
    Settle the Flight Engineer-end termination with the fuse study (NAC-64-FUSE-COORD).
    2026-12-19 (Theme N part, baked parts): the nacelle + spar share is now set. Per nacelle,
    pod runs 2 x 61.7 + 2 x 70.7 mm plus 4 x 126.2 mm in the spar (pod anchor to the spar
    inboard mouth, NAC-64-WIRE-TWIST) = 769.6 mm; both nacelles 1.54 m (5.05 ft) = **107 g
    LOWER BOUND** at 69.5 g/m, already above the 80 g row, before the fuselage run. The run from the
    spar mouths to the Flight Engineer is fuselage work: filed as fuselage-mid FEED-10AWG-FUSE
    (Theme H, S9). DONE 2026-12-27: run drawn, row now 130 g; lugs stay with NAC-64-FUSE-COORD.
- [ ] **NAC-64-WIRE-QUAL** — Owner OD-24 item 3 (2026-11-11): the four feed wires run **unbound**.
    Qualify the chosen 10 AWG wire by a cycle test on the real spar length: 140 deg twist per tilt
    cycle **plus the installed 0.65 in (16.5 mm) centreline channel bend**, to the service life. Ask
    Daburn for 2617/10's minimum bend radius first. If the test fails, redraw the channel to about
    0.73 in (18.5 mm) centreline so the inside radius meets 3 x OD (check the bend chamber has room).
    **2026-11-16 (brief review finding 5, owner: "run the test"):** the brief now says the route "fits
    geometrically; qualification pending" this test. It is an owner bench test (plan §7 physical
    build block); the fallback needs about +2 mm more joint shift (OD17-FALLBACK-CLR).
- [ ] **NAC-64-FEED-THERM** — Owner decision 2026-11-11 (ESC wire report review,
    `reports/UAV ESC wire market survey.md` Decision 1): **test the current spar first.** Load-bank the
    four 10 AWG feed conductors in the spar at 44 A and 38 A sustained with a thermocouple on the spar
    wall. Pass: wall at or below the procured resin's wet Tg minus 50 deg F (28 deg C). Only on a fail,
    move to a high-temperature spar (wet Tg at least 352 deg F (178 deg C)) with an in-spar sleeve rated
    at least 302 deg F (150 deg C). Needs: the procured spar's resin datasheet (wet Tg); a catalogued
    CMH-17 edition and section for the Tg-margin rule.
- [ ] **NAC-64-DESIGN-AMPS** — Owner decision 2026-11-11: the sustained per-fan design current is the
    most heavily loaded fan at 21.0 V including control headroom, about **44 A** (ESTIMATE, 57 A x
    (21/24)^2), not the 38 A mean hover. Re-derive it from the flight-control allocation and the CG
    offset when those exist. Short-time case: 57-63 A (63 A on a fresh 25.2 V pack) unless the
    throttle is capped at 60 A.
- [ ] **NAC-64-PHASE-TEST** — Owner decision 2026-11-11 (report Decision 3): before enlarging the pod's
    lead conduit, load-bank three 200 deg C phase leads at about 38 A RMS at 176 deg F (80 deg C) on the
    real lead length. Test 12 AWG AT121925 and 14 AWG AT141927 (the latter in the existing 0.197 in
    conduit). If 14 AWG passes, no pod change; otherwise open the conduit and stage-2 slot to about
    0.28 in (7.0 mm) for AT121925.
- [ ] **[CAUTION] NAC-64-FUSE-COORD** — Owner decision 2026-11-11 (report Decision 4, option B;
    CAUTION per `AGENTS.md`: aircraft loss, WARNING only if people are under the hover): the
    BOM FUSE-ESC-40A is below the 44 A design current and the 57 A peak. Run a coordination study with
    three curves on one plot: fuse time-current, wire short-time rating, and the ESC limit. **The ESC
    current limit shall be I-squared-t / fold-back:** up to 60 A for at most 10 s, then fold back to no
    more than the qualified wire continuous rating. The fuse carries 44 A continuous and 57-63 A for
    10 s. The 297 MINI family likely tops out at 40 A (unverified), so expect a MIDI-class fuse and
    holder; check bay space. OD-3 (ESC rating) was decided 2026-11-12: 70 A, conditional on NAC-64-ESC70-QUAL (44 A
    sustained at bay temperature).

---

## §1.1.5 — Nacelle Trunnion Pivot and Tilt Drive

**Owning plan:** `docs/plans/2026-08-29-004-feat-nacelle-trunnion-pivot-tilt-drive-plan.md`
(child of §1.1.4's plan). Builds the mechanism that hangs off the fixed spar:
how the nacelle pivots on it, how tilt is driven, and how the nozzle drive
survives losing its rotating-spar datum.

**Drive trade study — decided 2026-08-29.** Four architectures evaluated; the
deciding finding is kinematic, not preference:

> The tilt axis is the spar axis, running **spanwise along hull X**. A belt
> spanning fuselage → wingtip must have its pulleys separated along X, so its
> pulley axes are **perpendicular to X** — but the driven element must rotate
> **about X**. **A spanwise toothed belt therefore cannot reach this pivot
> without an added bevel/worm stage at the tip.** It does not remove gears; it
> adds a belt in front of them. A shaft parallel to X has no such mismatch and
> meshes the ring with a plain spur pair.

| Option | Right-angle stage? | Airfoil penalty | Verdict |
|---|---|---|---|
| **A — spanwise Ø4 shaft + spur pair** | **no** | none beyond the spar | **SELECTED** |
| B — spanwise belt + bevel at tip | yes | none | rejected (dominated by A) |
| C — concentric torque sleeve over the spar | no | **severe**: tip t/c 24.8 → 31.3 % | rejected on airfoil |
| D — shaft to tip + belt final stage | no | none | fallback if spur backlash bites |

Also decided: the drive is bound by **travel, not torque**. 140° (was 145°, corrected 2026-11-02) from a 180°
servo needs a 1.24× step-**up**, so the shaft carries only 0.143 N·m against the
DS3225's 2.402 N·m — the servo is ~17× oversized (see SPAR-25-6).

- [x] **SPAR-25-1 (U1) — kinematics FROZEN 2026-08-29 (owner direction: the stage
    is a REDUCTION, not a step-up).** Module 0.8, 14T pinion / 50T ring, i = 3.571,
    shaft 1.389 rev per 140°, C = 25.6 → wing shaft station 53.6; recorded in
    `docs/WING_ATTACH_INTERFACE.md` §4 and `nacelle_trunnion.scad`. The A/B/C/D
    trade is recorded in this section and in plan 004. `tools/tilt_drive_sizing.py`
    was never written and is not needed — the built numbers supersede the sizing
    sweep it would have run. The step-up premise below is retained as history.
- [x] **SPAR-25-2 (U2) — BUILT 2026-08-31 (`nacelle_trunnion.scad`, 2 × 6704ZZ
    not 6804; stub 13.5 mm; see `WING_ATTACH_INTERFACE.md` OI-8).** Original text —
    Trunnion + bearing stack at ring-plane X ≈ 28 mm,
    OD ≤ the measured 53.4 mm envelope. **Bearing duty is attitude-dependent** —
    nacelle thrust is axial to the spar in cruise and transverse in hover, so a
    stack chosen for one attitude is wrong for the other.
- [x] **SPAR-25-3 (U3) — BUILT at station 53.6, not 43 (the reduction moved C to
    25.6; plan 004 "CORRECTION 2026-08-29").** Original text — Ø4.4 drive-shaft
    bore at station **43**, spanwise,
    between the Ø20.4 spar (station 28, occupying 17.8–38.2) and the AK7455 SPI
    conduit (station 54). Station 40 was the first pick and **overlaps the spar
    by 0.4 mm** once the spar moved to 28; minimum clear station is 41.6.
    The wing now carries **three** spanwise bores; they must not intersect.
- [x] **SPAR-25-4 (U4) — BUILT 2026-08-31: integral 50T ring on the trunnion +
    14T pinion (module 0.8).** Original text — Tilt ring gear (sector is sufficient
    — the sweep is only 145°) + pinion; mesh stays outside r = 25 mm.
- [x] **SPAR-25-5 (U5) — SUPERSEDED 2026-11-21 (owner, OD-9 closed):** the fixed sun gear it
    needed belongs to the mechanical nozzle sync drive, which the servo nozzle drive (owner
    2026-09-28, airframe `AGENTS.md` "Nacelle Nozzle Drive") replaced; the nozzle servo is the
    KST CM07 (D-SV-1, owner 2026-11-21).  Nothing in the 64 mm joint needs the sun's axial home.
    *Original entry:* **BLOCKED 2026-09-10 on an owner decision** (§1.1.3.1
    "[BLOCKED] KTD3"; `docs/NOZZLE_DRIVE_TRADE.md` "What is blocked"): the fixed
    sun has no axial home in the as-built joint (bearing-stack margin 0.0 mm).
    Choose (i) spend flux margin, (ii) spend wing geometry, or (iii) reopen the
    datum. Original text — Nozzle drive re-datum: sync gear mounts to the
    **fixed** trunnion, coaxial with and inboard of the tilt ring. A fixed spar
    is a *better* datum than the rotating one it replaces. Delete the spar crank.
- [x] **SPAR-25-6 (U6)** — **CLOSED 2026-12-14 by reference (owner, Brief O, O-1):** superseded by decision D5 (`docs/TILT_ACTUATOR_SELECTION.md`: Pololu 20D + six-start worm + pin brake; BOM `SERVO-TILT` quantity 0, `GM-TILT-20D` quantity 2). Original text: Integration, load check, mass/CG, BOM, and the
    **actuator re-select** (multi-turn reduction ⇒ continuous-rotation gearmotor or
    stepper closed on the AK7455, not a limited-rotation servo; root `TODO.md`
    §0.8). The servo down-select (0.143 N·m vs 2.402 N·m) is folded into it.
    Trunnion still not registered in `serenity_assembly.py` (§1.1.3.7 VERIFY).
    **2026-12-13:** the re-select was made by D5 (Pololu 20D + worm + brake, owner 2026-09-15/16), and
    the trunnion is now in `serenity_assembly.py`. Closed 2026-12-14 (owner).

**Blocking cross-item:** §1.1.4's reopened OQ5 (nacelle canonical offset vs
decoupling the tilt axis from the spar axis) **changes SPAR-25-2's trunnion
geometry** — if decoupled, the trunnion is no longer concentric with the spar
and the shaft/gear centre distance moves with it. Settle OQ5 before U2.

---

## Findings 2026-11-11 (code review of the OD-17 tools, Claude Opus 5.5)

- [x] **OD17-FAIR-WALL — CLOSED 2026-11-23 by reference:** its conditions are met -- the as-built
    drag re-run is done (OD17-FAIR-CFD, 2026-11-12), the outer-shape hold was released with the as-built
    fairing accepted (OD17-FAIR-BORE, owner 2026-11-21), and the skin is 1.5 mm under OD-25 option A
    (OD17-FAIR-SKIN, owner 2026-11-11).  The one-module refactor it suggested stays open as OD17-TOOLS-01.
    Original: **Fairing thickened 0.08 in (2 mm) per side** for
    the minimum wall (CFD body had zero wall at the collar bore); drag not re-run (OD-24 item 2).
    **Owner 2026-11-11: CFD re-run first** — see OD17-FAIR-CFD.
- [x] **OD17-FAIR-CFD — DONE 2026-11-12** (results in `docs/NACELLE_64MM_POWER_CROSSING_BRIEF.md`, "As-built fairing CFD": the as-built assembly is 0.181 lbf (0.806 N) against 0.147 lbf (0.652 N) for the idealised end plate, +23 %, mainly from the open 2.20 in (56 mm) bore beyond the collar; see OD17-FAIR-BORE). Original item: Owner OD-24 item 2 (2026-11-11): re-run the junction drag CFD on the as-built
    fairing** (outer half-thickness bore + 2.0 mm at the tilt axis, trailing edge cut at 2.0 mm) and
    compare with the zero-wall body that gave 14 % less drag than the 1.50 in glove
    (`od17_junction_cfd/`). Hold release of the fairing outer shape until done. If the drag penalty
    matters, reduce the thickening at the axis (it is a printability allowance, not structure) and
    re-run. Fold OD17-TOOLS-01 in first so the CFD body and the printed part come from one module.
- [x] **OD17-FAIR-HOLLOW — Fairing hollow, foam filled (owner 2026-11-11).**
    Owner direction: not a structural part, so a hollow shell with the minimum skin that holds its shape
    with a foam core. Built in `tools/nacelle64_wing_fairing.py` (`--skin`, default 2.0 mm): cavity =
    fairing section shrunk by the skin, kept a skin clear of the collar bore, pinion pocket, outboard face
    and wing pad face; 2 lb/ft³ closed-cell PU foam (FOAM-PU-2LB, `AGENTS.md` §7); two Ø0.16 in (4 mm)
    fill/vent holes in the outboard cap, which are also the SLS powder-escape holes (> 2 mm,
    REF-MFG-001 p. 6). Per side: shell 0.051 lbm (23.3 g) + foam 0.0008 lbm (0.4 g), was 0.080 lbm
    (36.4 g) solid; hover AUW 6,525 → 6,500 g, T/W 1.45 → 1.46. Ray-cast wall check: the shell body
    (X 2.08–3.04 in (52.8–77.3 mm)) is 2.0 mm; the thin readings (4 % of samples below 0.95 mm) are all
    in the end-plate fillet toe, which tapers onto the wing and is bonded. **Skin is open to the owner
    (OD17-FAIR-SKIN below).**
- [x] **OD17-FAIR-SKIN — Owner: fairing skin 2.0 mm (§7) or 1.0 mm (SLS min)?** **DECIDED 2026-11-11
    (OD-24 item 4): 1.5 mm under OD-25 option A.** Rebuilt: 20.7 g shell + 0.5 g foam per side, 5.0 g
    saved per aircraft; BOM and ledger synced. The 1.0 mm figure below was a mis-citation
    (SLS-WALL-FLOOR). Original brief:
    `AGENTS.md` §7 sets exterior shells at 2.0 mm; the SLS process minimum is 1.0 mm [REF-MFG-001 p. 15].
    1.0 mm: shell 0.039 lbm (17.5 g) + foam 0.5 g per side, saves 0.026 lbm (11.6 g) per aircraft, needs
    a §7 waiver; the outer half-thickness at the axis could then drop 1 mm toward the CFD shape
    (OD17-FAIR-WALL).
- [x] **OD17-FAIR-BORE — CLOSED 2026-11-21 (owner, brief C option C1): accept the as-built
    fairing; the outer-shape HOLD is released.** Original: the open bore beyond the collar
    (finding 2026-11-12, OD17-FAIR-CFD).
    The fairing's 2.20 in (56 mm) bore runs its whole length, but the pod collar ends at X 2.94 in
    (74.8 mm) and the trunnion at 3.11 in (79.0 mm), so out to the fairing's end at X 3.71 in (94.3 mm)
    the bore is an open forward-facing pocket. The CFD puts the as-built assembly +23 % over the idealised
    shape: 0.035 lbf (0.153 N) per fairing, 0.069 lbf (0.31 N) for two, at 40 kt (see the brief). Options for the owner: leave as is; add a nose cap that closes
    the bore past the collar (the idealised end plate approximates the result); or move the end plate
    inboard. Not decided and not changed. Needs an Owner Decision Brief with the six checks before any
    change, and a CFD run of the chosen variant.
    **2026-11-16:** the "mainly the open bore" cause is a hypothesis (brief review finding 1). An
    isolating run (`geom_asbuilt.py S --cap`: the pocket filled with a solid r 28 mm cylinder from the
    collar end to the fairing end, nothing else changed) is running with a same-machine repeat of the
    plain as-built case; their difference is the bore's share of the +23 %. The Owner Decision Brief
    waits on that result. The fairing outer shape stays HELD (finding 2).
    **2026-11-19 result:** capped 0.208 lbf (0.925 N) vs open 0.181 lbf (0.806 N): capping **raised**
    drag about 15 %. The bore is not the cause and a nose cap is ruled out (it supersedes the "nose cap"
    option above). The +23 % lies in the printing allowances or the real collar/trunnion/spar steps, not
    yet separated. Owner options now: leave as is, or fund isolating runs on those features. Outer shape
    stays HELD.  **Brief 2026-11-21:** `docs/THEME_N_DECISION_BRIEFS.md` brief C (recommends C1:
    leave as built and release the HOLD; 0.069 lbf (0.31 N), 6.3 W at 40 kt for both fairings).
- [ ] **OD17-FALLBACK-CLR — Fallback channel needs +2 mm shift (2026-11-16).**
    Finding 6 of the 2026-11-16 brief review; owner chose "study first". If NAC-64-WIRE-QUAL fails and
    the channel is redrawn to the 0.73 in (18.5 mm) centreline fallback, the aft pair's wire-to-duct gap
    falls from 0.088 in (2.24 mm) to 0.014 in (0.36 mm) at the present joint (duct outer r 34.5 mm,
    wire envelope 5.5 mm; `nacelle64_optD_concept.pod_side_path`, sweep of R and extra shift run
    2026-11-16 by Claude Opus 5.5). Restoring the as-built margin needs about +0.08 in (2 mm) more joint
    shift (25 mm total: gap 0.091 in (2.32 mm)); +1 mm gives 0.053 in (1.34 mm). At 3 x OD to the
    inside of the bend on the Daburn 5.30 mm nominal (centreline 18.65 mm) the +2 mm gap is 0.086 in.
    No minimum wire-to-duct gap is set in the repo. Not done: the bend-chamber and channel overlap
    check on a re-rendered pod at 25 mm, spar-root moment at 25 mm, the canonical-shape effect. Owner
    decides (Owner Decision Brief) only if NAC-64-WIRE-QUAL fails; until then OD-17 stands at 23 mm.
- [ ] **NAC-64-WIRE-TWIST — Verify the in-spar twist (2026-11-16).** Finding 11 of
    the brief review (owner: qualify the wording and log this item). The brief's "the bundle takes the
    tilt as twist in the spar bore" is a design intent. Not verified: the twist length available in the
    real spar bore (the model uses 2.76 in (70 mm)), the torque the four 10 AWG wires exert at the 140 deg
    stroke (it adds to the tilt-drive load), their torsional fatigue life, and the wing-side exit from
    the spar, which is not drawn. Done when each is computed or measured and cited; the fatigue part
    shares the bench rig of NAC-64-WIRE-QUAL.
    - [x] Computed 2026-11-28 (`tools/nacelle64_wire_twist.py`; C11000 G 6,400 ksi / E 17,000 ksi from
          the Copper Development Association C11000 page; 105/30 stranding from REF-PWR-016; 30 AWG
          strand dia from the standard table, REQUIRES VERIFICATION):
          - **Torque on the tilt drive:** about 2.4 lbf*in (0.27 N*m) for the four wires, with
            strands free to slide plus the jacket. The upper bound is 246 lbf*in if the strands lock.
          - **Axial slack:** the helix lengthens each off-axis wire by 0.025 in (0.64 mm), so the run
            must provide that much.
          - **Strand strain:** 0.44 % shear per 140 deg stroke over the model's 2.76 in (70 mm). That
            is plastic in soft copper, so each transition is a low-cycle fatigue cycle. Keeping it to
            0.10 % needs about 12.2 in (310 mm) of free twist length.
    - [ ] Fatigue life: needs a strain-life curve for the strand temper; none was reachable
          (copper.org's property table is on a host outside the network allowlist). Measure it on the
          NAC-64-WIRE-QUAL bench at 0.44 % strand shear.
    - [x] Real twist length available in the spar bore, and the wing-side exit: S6 wing
          work.  DONE 2026-12-19 (baked parts; `nacelle64_wire_twist.py --length 126.2`): the wires
          leave the bore at the spar's INBOARD MOUTH (wing-side exit; the fuselage run onward is
          Theme H, with NAV-LEAD-FUSE). Pod anchor local X 66.8 (spar tip 60.81 + 6) to the inboard
          end 193.0 (tip + NAC-64-SPAR-LEN 132.2) gives up to **4.97 in (126 mm)** of free twist,
          not 2.76 in (70 mm). At 126 mm: strand shear 0.25 % (was 0.44 %), bundle torque about
          1.3 lbf*in (0.15 N*m), helix slack 0.014 in (0.36 mm) per wire. Still above the 0.10 %
          target (needs 12.2 in (310 mm), more than the spar holds), so the WIRE-QUAL bench stays the
          gate. Bind the wires to the wing only at the inboard mouth, never along the bore.
          CHANGED 2026-12-28 (owner, Brief H6 noise foil): the foil wrap runs to the wing root, about
          1.8 in (46 mm) past the mouth. Free twist length 3.14 in (80 mm), strand shear 0.39 %, bundle
          torque 2.1 lbf*in (0.24 N*m). Under the 0.44 % bench level; run WIRE-QUAL with the foil on.
          PROVISIONAL on the SPAR-LEN socket datum (Theme H).
- [x] **OD17-JUNC-RETEST — End plate vs glove on as-built (2026-11-16).** DONE 2026-11-29: as-built glove
    1.145 N (0.257 lbf) vs as-built end plate 0.806 N (0.181 lbf), +42 %; the glove does not win, OD-17
    end plate stands (brief, "Blockage sensitivity and the as-built glove retest"). Was RUNNING 2026-11-28: as-built
    glove body `geom_asbuilt.py S --glove` (glove widened 28 -> 30 mm half-width, APPROXIMATION of the
    end plate's 2 mm wall; same open bore and real parts), case `glove_asbuilt`, to compare with
    `asbuilt` (0.806 N). Finding 3
    of the brief review (owner: keep the end-plate decision, add a dated caveat, retest). The 14 % drag
    advantage of the rounded end plate over the 1.50 in glove compared two idealised zero-wall bodies.
    Re-run both on as-built geometry (printed wall, bore treatment as decided under OD17-FAIR-BORE) with
    `tools/od17_junction_cfd/`. Done when the brief's OD-17 junction basis cites the as-built
    comparison; if the glove then wins, it returns to the owner.
- [x] **OD17-CFD-BLOCKAGE — Check the strip CFD for blockage (2026-11-16).** DONE 2026-11-29: far field
    doubled, strip drag -4 % idealised / -8 % as-built; as-built/idealised ratio 1.24 -> 1.19 (brief
    limits updated). Was RUNNING 2026-11-28: the
    as-built and end-plate cases at Y +-0.24 m (`mkcase.py S <body> 0.24`, cases `*_y240`). Finding
    14 (owner: correct the far field and check blockage). The domain's slip far-field walls are 4.7 in
    (120 mm) above and below the tilt axis (`mkcase.py`), not 1.8 in as the brief said. Measured
    blockage (frontal area of the body over the domain cross-section, 2026-11-16): 15.4 % as-built,
    16.1 % capped-bore. That is high for a solid-wall-like boundary, so absolute drag is inflated.
    Re-run one case with the far field doubled (Y +-0.24 m) and report the change in strip drag and in
    the as-built/idealised ratio. Done when the brief's limits state the measured sensitivity.
- [x] **OD17-TOOLS-01 — One fairing module.** The NACA section, TE line,
    **CLOSED 2026-12-14 (Theme N sweep, group A):** `tools/od17_fairing_section.py` holds the NACA section, the TE lines (baseline and measured-from-wing) and the outline; the three tools import it. Floor picked: 0.039 in (1.0 mm), the printed part (the CFD bodies were 0.6 mm; re-run the junction CFD only if its drag comparison is re-cited). Baseline volumes reproduce exactly on the un-baked stbd pod: aft fairing 1.9634 in3 (32,174 mm3), glove 4.8543 in3 (79,548 mm3).
    loft and cap code is copied in `nacelle64_optD_aft_fairing.py`, `nacelle64_optD_glove.py`
    and `od17_junction_cfd/geom.py`, and the copies differ: the TE half-thickness floor is 0.039 in (1.0 mm)
    in the first two and 0.024 in (0.6 mm) in `geom.py`; the TE line is hard-coded in two and measured from the
    wing in the third. Move it into `nacelle64_optD_concept.py` (or a new module) taking the wing as input
    and pick one floor. The CFD end-plate bodies carried the 0.024 in (0.6 mm) edge, 0.016 in (0.4 mm)
    thinner than the printed part; the effect on the drag comparison is not expected to matter but is not
    measured. Done when the three tools import one module and the baseline volumes reproduce.
- [x] **WBS-BURNDOWN-01 — Count closures by identity, not by count.**
    **CLOSED 2026-12-14 (Theme N sweep, group A):** the TOTAL row's closed+ now counts items, by bold ID or else text, that were open in the baseline and are checked now (`tools/wbs_burndown.py`, RULE bumped so old baselines are refused); tests cover an archived section, a new file and a moved item.
    `wbs_burndown.py` reports `closed+` as the difference in checked-box counts, so archiving finished
    sections lowers it and a file added since the baseline counts all its checked boxes as closures.
    Record each box's item ID (or text) in the snapshot and count IDs newly checked. Done when a test
    covers an archived section and a newly added file.
