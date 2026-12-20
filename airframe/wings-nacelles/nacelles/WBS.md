# Serenity UAV — Nacelles Work Breakdown Structure (Detail)

**Author:** Steve Griffing, PE(CSE), CISSP-ISSEP, CPP
**License:** CC BY-SA 4.0 — creativecommons.org/licenses/by-sa/4.0 (SPDX-License-Identifier: CC-BY-SA-4.0)
**Current design revision:** Rev U (2026-11-03, see `docs/WBS.md` §6.5 for changelog)

> **Split detail file of [`airframe/wings-nacelles/WBS.md`](../WBS.md)** (split 2026-12-15,
> owner-approved, Theme N lessons learned action A5). It holds §1.1.3 (nacelle nozzle, gear train, placement, Rev S4/S4c, intake, lighting, tilt sensor).
> Item IDs and text moved unchanged; the parent file's split index lists which IDs live here.
> Governed by `airframe/AGENTS.md`; federation rules in `docs/WBS_FEDERATION.md`.

---

## §1.1.3 — Nacelles
*(root `WBS.md` §1.1.3)*


**Nacelle shells (Blender, Rev S geometry; carried fwd from Rev O — must run on host machine):**

- [x] **Rev R1 nacelle stator shells** — **investigated 2026-06-22: this item is
    STALE / superseded, not run.** `blender_nacelle_revo.py` (now at
    `airframe/blender-scripts/`, not `thingverse-serenity/` — that path is
    archived) targets Rev O 18 in-scale inputs
    (`files-hollowed-18in/s_eng_{left,right}_shell24_50mm.stl`) that no
    longer exist at that path (only archived copies remain, at
    `archives/stl/`). The current Rev R1 design integrates the 11-fin stator
    as its own separate printed sleeve, `edf_stator_sleeve.scad` →
    `edf_stator_sleeve.stl` (already in the Makefile's `NACELLE_STLS` list
    and already published in `airframe/stls/nacelles/`) — confirmed
    up to date by re-rendering and vertex-diffing against the published
    file (2592/2592 verts, identical). **Pre-existing finding, not caused by
    today's changes:** `edf_stator_sleeve.stl` is not 2-manifold (OpenSCAD
    itself warns "may not be a valid 2-manifold" on render) — logged here
    per CLAUDE.md's mesh-verification-finding requirement.

    **CLOSED 2026-08-25** — surfaced again as "The mesh data structure has
    some defects" (5 objects, ×2 dialogs each in the FreeCAD GUI = 10) when
    reopening `airframe/freecad/assembly/SerenityAssembly.FCStd` (the file
    still opened underneath the warnings — confirmed headless via
    `freecadcmd` and with `Gui` active under `xvfb-run`, all 34 view
    providers created — but the dialogs are a bad user experience and the
    defect is real, not cosmetic). Root cause, per-body: `edf_stator_sleeve.
    stl` and `edf_aft_spider_sleeve.stl` each carry the main sleeve body plus
    3-4 small keying-tab bodies that touch it at coincident vertices (min
    distance 0.0, confirmed) but were never welded into the same shell by
    OpenSCAD's STL export, leaving locally non-manifold/overlapping facets
    at the seams. Fixed by a `manifold3d` boolean union of the mesh's own
    split bodies (`Manifold.__add__`, the same primitive
    `merge_cargo_interior.py` already uses throughout) — this is a real
    topology fix, not a masking one: it measurably dropped 12/12 duplicate
    seam facets (stator 6490→6478, aft sleeve 2748→2736) and both files are
    now `trimesh`-watertight overall (each was already watertight per body;
    the whole file was not). The tabs remain separate solids after the fix
    (still 5/4 bodies under `mesh.split()`) — by design, not a residual
    defect: manifold3d's own validity check is on the whole set, not on
    single-body connectivity. `airframe/stls/fuselage/dorsal_antenna_fin.stl`
    (unrelated part, same symptom) is fixed alongside — see
    `dorsal_antenna_fin.stl — MESH FIX 2026-08-25` below.

##### 1.1.3.1 *Nozzle*

- **Servo drive (2026-09-28) — per-nacelle servo scheduled on measured tilt** (owner decision;
  `docs/NOZZLE_DRIVE_TRADE.md` "DECISION AMENDMENT — servo drive (2026-09-28)"; plan
  `docs/plans/2026-09-28-001-feat-nacelle-nozzle-servo-drive-plan.md`; ideation
  `docs/ideation/2026-09-28-nozzle-servo-actuation-ideation.html`). Supersedes the Rev S2 passive
  drive below. Analysis by Claude (Claude Opus 5.5, Anthropic) under the author's direction.
    - [x] **Decision recorded and passive drive retired (plan U1)** — trade-doc amendment,
        `airframe/AGENTS.md` requirement reworded ("scheduled on measured nacelle tilt",
        105 % from 90° to 135°, fail to 105 %), sync-gear/pushrod SCADs + gear-compare WIP
        archived, Makefile targets and overlay §6 retired.
    - [x] **[OPEN — IMPLEMENT] Servo linkage + schedule tool (plan U2)** —
        **CLOSED 2026-12-14 (Theme N sweep, group B):** superseded by the 64 mm nozzle drive (KST CM07, F1-B bellcrank; `tools/nozzle64_f1_drive.py`, `tools/nozzle_servo_linkage_64.py`).
        `tools/nozzle_servo_linkage.py`: ring angle vs servo angle, spring/servo margins, and a
        tilt→ring→PWM table held flat from 90° to 135°.
    - [x] **[OPEN — IMPLEMENT] Ring stops, spring seat, full-stroke slotted pull ear (plan U3)**
        **CLOSED 2026-12-14 (Theme N sweep, group B):** superseded: the 50 mm iris is retired; the 64 mm ring (`nacelle_nozzle_iris_64mm.scad`) carries its own stops, spring groove and drive.
        in `nacelle_nozzle_iris.scad`.
    - [x] **[OPEN — IMPLEMENT] Servo mount, pod pocket, flush cover + fit check (plan U4)** —
        **CLOSED 2026-12-14 (Theme N sweep, group B):** superseded: BMS-101DMG replaced by the KST CM07 (D-SV-1); pocket and cover built under F1 (NAC-64-SERVO-COVER).
        BMS-101DMG (8 mm case) forward of the ring inside the canonical shell; faired blister
        only with owner sign-off.
    - [x] **[OPEN — DECISION D-NZ-1] Gateway variant (plan U6)** — V1: the AK7455 encoder lane's
        **CLOSED 2026-12-14 (Theme N sweep, group B):** decided V2 by the owner 2026-10-03; tracked as NAC-64-GW-V2.
        spare `FLEX_PWM_IO`. V2: a dedicated N_STACKS=1 gateway. Mounting, wiring, weight and
        CG are compared in `docs/NACELLE_NOZZLE_SERVO_SPEC.md` (to be written).
    - [x] **[OPEN — IMPLEMENT] BOM + REFERENCES (plan U7)** — `SERVO-NOZZLE`, spring, pull link,
        **CLOSED 2026-12-14 (Theme N sweep, group B):** superseded: BOM carries SERVO-KST-CM07 and its #1-72 screws, nut plates and tab; PUSHROD-BALL-M3 and PRINT-PUSHROD-CRANK are quantity 0. BALLSTUD-M3 stays (iris ball stud, held at M3 by the owner, NAC-64-SAE). F_NOZ fusing is NAC-64-SERVO-RAIL.
        mount, `FUSE-F_NOZ`, `SW-F_NOZ`, contingent level shifter. Retire `PUSHROD-BALL-M3`,
        `BALLSTUD-M3`, `PRINT-PUSHROD-CRANK`.
    - [ ] **[OPEN — BENCH] Servo-drive verification (plan U8)**:
        - flap hinge moment at the lever ear (fan off and at hover);
        - servo sweep and µs map;
        - BMS-101DMG at 6 V, and 3.3 V PWM input;
        - stall current, to size `F_NOZ`;
        - spring rate;
        - **fail-open with the servo unpowered and with it seized at 75/90/105 %** (stop
          condition);
        - signal-loss behaviour;
        - cruise penalty at 105 %, and debounce/re-arm tuning.
    - [x] **[OPEN — FOLLOW-UP] `airframe/FreeCAD-scripts/Makefile` still has a rule for the
        **CLOSED 2026-12-14 (Theme N sweep, group A):** the rule is already gone; `make -n stls` runs clean.
        deleted `wing_nacelle_pylon_revo.scad`** (found 2026-09-28; pre-existing, unrelated).
        `make -n` stops on it.

- **Rev S3 (2026-08-09) — flap SHINGLE implemented (master/seal)** (user decision
  2026-08-09; found by CI "STL Validation", not by inspection).
    - [x] **Root cause** — `N_FLAPS` 8 × `FLAP_SPAN_DEG` 50° = 400° of arc on a
        360° circle, i.e. the deliberate 5° inter-flap overlap documented since
        Rev R2. But every flap was carved from the SAME radial band
        (`R_HINGE−FLAP_THICKNESS`..`R_HINGE`) at the same radius, so that overlap
        was a solid INTERPENETRATION, not a lap joint — physically unbuildable.
        Adjacent flaps therefore shared exactly coincident cylindrical surfaces,
        which exported as edges belonging to four facets (17 on the closed asm,
        12 on the open). `trimesh` reported the mesh non-watertight AND
        `mesh.split()` returned **zero** bodies, so the multi-body fallback in
        `tools/validate_stls.py` could not rescue it either. Confirmed in source,
        not inferred: re-rendering the committed SCAD reproduced the published
        mesh face-for-face (25 716).
    - [x] **Fix** — alternate flaps are now SEAL flaps lapped
        `FLAP_SHINGLE_GAP` = 0.2 mm (0.008 in) radially OUTBOARD of the MASTER
        flaps, closing the gap between adjacent masters from outside. Principle
        per REFERENCES.md **[REF-CAD-005]** (US 4,128,208, GE, expired). Both
        types keep an identical clevis on the hinge line, so all 8 still pivot on
        the same `R_HINGE` circle and straddle the same UNMODIFIED hinge bosses —
        housing, throat, ring and cam untouched.
    - [x] **Kinematics preserved** — the master band is unchanged, so
        `exit_r(φ) = R_HINGE − FLAP_LENGTH·sin φ` and the 75 %/105 % bore targets
        are numerically unaffected. Verified against the mesh: flow-boundary min
        radius 16.311 mm (0.642 in) and overall max radius 35.600 mm (1.402 in)
        identical before and after; the print-ready master STL renders
        byte-identical geometry (1 702 facets, 2 636.5722 mm³).
    - [x] **`FLAP_PHI` exposed** so each published assembly STL is reproducible
        from source instead of by hand-editing the tilt.
    - [x] **5° variant DISCARDED** (user 2026-08-09) —
        `nacelle_nozzle_iris-closed-5deg.stl` was an earlier, abandoned attempt at
        shingling the petals, exported from a source revision no longer in the
        tree (rendering the current file at φ = 5° reproduced neither its facet
        count nor its volume). Superseded by this revision; file deleted.
    - [x] **BOM/print split** — `PRINT-NACELLE-FLAP` (16) →
        `PRINT-NACELLE-FLAP-MASTER` (8) + `PRINT-NACELLE-FLAP-SEAL` (8), i.e.
        4 + 4 per nozzle. New print part `nacelle_nozzle_flap_seal.stl`. Masses
        re-measured from the rendered solids (master 2.637 cm³ → 3.4 g, seal
        2.874 cm³ → 3.7 g at 1.27 g/cm³ PETG); at 2.5 mm wall with 3 × 0.4 mm
        perimeters the section is effectively solid, so the previous 2 g/flap
        figure was an under-estimate.
    - [x] **[OPEN — VERIFY] Mass/CG impact of the shingle.** Flap-set mass rises
        **CLOSED 2026-12-14 (Theme N sweep, group B):** superseded by the 64 mm roll-up (`tools/nacelle_mass_cg_64.py`): flaps 0.115 in, pivot re-converged 2026-12-13 (residual +0.03 mm).
        32.0 g → 56.8 g (1.13 oz → 2.00 oz), i.e. **+24.8 g (+0.87 oz) total,
        +12.4 g (+0.44 oz) per nacelle**, all of it aft of and outboard of the
        tilt pivot. Re-check the Rev S2 CG band (≈109–112 mm) and the tilt-servo
        torque margin against this before flight — see §1.1.3 "VERIFY Rev S2 CG".
    - [x] **[OPEN — VERIFY] Seal-flap aerodynamic step.** The seal sits 0.2 mm
        **CLOSED 2026-12-14 (Theme N sweep, ESTIMATE; ENGINEERING REVIEW REQUIRED):** flat-plate turbulent BL at the hover bore velocity 76.8 m/s, x 0.20 m: delta about 4.7 mm, u_tau 3.3 m/s, so the 0.2 mm step is h/delta 0.04, h+ about 44 (not hydraulically smooth, but small), and its edges run streamwise. Upper bound treating all 16 seal edges (8 seals x 2 x 46.6 mm) as transverse steps with a step drag coefficient 0.2 (ASSUMED, Hoerner-type value, not cited): 0.11 N (0.024 lbf) per nacelle, <= 0.26 % of the nacelle's 41.8 N. Accepted as negligible; no scarfed seal needed. A bench check stays optional.
        proud of the masters' outer surface, so the flow boundary is no longer a
        single continuous cone: masters bound it over 4 × 50° of arc, seals over
        the intervening gaps at +2.7 mm radius. Confirm the residual step is
        acceptable for the "smooth, low-turbulence exit" goal by bench/CFD before
        flight; if not, the alternative is a scarfed (tapering-thickness) seal.
    - [x] **CLOSED 2026-08-25 — the FreeCAD assembly and its Makefile were
        importing the pre-Rev-S3 `nacelle_nozzle_iris.stl`** (2026-07-19, single
        combined render, `FLAP_PHI` not yet exposed — predates this shingle fix
        by three weeks), found while wiring per-side nozzle petal state to
        `airframe/FreeCAD-scripts/serenity_assembly.py`'s new nacelle-tilt
        config. `airframe/FreeCAD-scripts/Makefile` built only that stale
        target and never built `nacelle_nozzle_flap_seal.stl` at all.
        Fixed: the assembly now imports `nacelle_nozzle_iris-closed.stl`
        (petals shut, `FLAP_PHI = PHI_CLOSED`) for a 0°-tilt nacelle and
        `nacelle_nozzle_iris-open.stl` (petals full open, `FLAP_PHI =
        PHI_OPEN`) for 90°, picked by threshold — not a continuous
        interpolation; an intermediate tilt would need a fresh `openscad`
        render at a computed `FLAP_PHI`, which this script does not invoke.
        Both committed STLs re-verified byte-identical (face count + volume)
        against a fresh render from the current SCAD. Makefile gained rules
        for `-closed.stl`/`-open.stl`/`nacelle_nozzle_flap_seal.stl` and
        dropped the stale bare-name target.
        **Not fixed, flagged for follow-up:**
        `airframe/blender-scripts/serenity_render_views.py` still references
        the stale bare `nacelle_nozzle_iris.stl` for its overview-image
        pipeline (a different, non-FreeCAD tool) — untouched here since it
        was out of scope for the tilt-config task that surfaced this.

- **Rev S2 (2026-07-18) — Option B pushrod drive adopted** (user decision;
  `docs/NOZZLE_DRIVE_TRADE.md`). Supersedes the Rev S1 internal-ring gear drive.
    - [x] **Rev S2 bug fix** — corrected the `TAB_X`/`TAB_Z` follower-offset SIGN
        error that parked all 8 flap follower pins in the exhaust jet (pin_r
        20–24, aft of the throat) where they also could not reach the ring cam;
        restored to pin_r 31→35, bore smooth *(committed 9513086)*.
    - [x] **Cam-only unison ring** — deleted the internal ring gear; ring is now
        a plain cam disc with one pushrod lever ear. Ring Ø74→Ø66, housing
        Ø82→Ø71; follower band pulled to pin_r 29→31; drive-pinion throat relief
        removed *(nacelle_nozzle_iris.scad Rev S2)*.
    - [x] **Rev S2b — flaps doubled** 20→40 mm (user direction): swing arc halved
        (PHI 1.79→12.64° vs 3.58→25.94°); bore stays clean, exit continuous.
    - [x] **Housing aft taper** (Stage 2) toward the cowl mold line; binding
        envelope is now the hinge bosses (≈Ø69.4), not the ring.
    - [x] **Pushrod drive part** (Stage 3) — `nacelle_nozzle_pushrod.scad`
        (spar crank + COTS ball-link pushrod); Makefile target added.
    - [x] **Gear train archived** (Stage 4) — sector gear, Pinion A, bevel pair,
        bevel housing, drive pinion (+STLs) → `airframe/archive/`; Makefile,
        PROJECT_INDEX/ARCHIVE_INDEX, serenity_assembly.py updated.
    - [x] **Pod pocket** grown `NOZZLE_RING_OD` 65→72 to seat the Ø71 housing.
    - [x] **[CLOSED 2026-09-28 — NO-GO confirmed; superseded by the servo drive, owner decision 2026-09-28 — `docs/NOZZLE_DRIVE_TRADE.md` "DECISION AMENDMENT — servo drive (2026-09-28)"] Spatial RSSR linkage synthesis.**
        `tools/nozzle_linkage_check.py --search-dimensions` (2026-09-09)
        exhaustively swept CRANK_R 8.5–28 mm × PUSHROD_LEN 58–90 mm × 24 crank
        mounting phases × 8 spar mounting stations (336 combinations) and
        found **zero** that are both reachable and monotonic across the full
        0→90° tilt sweep. As-drawn (CRANK_R=8.5, PUSHROD_LEN=45) fails
        outright. **This independently re-confirms a defect the trade study
        already caught**: `docs/NOZZLE_DRIVE_TRADE.md` "DECISION AMENDMENT —
        hybrid A+B adopted (2026-07-19)" records that the pure spar-crank is
        kinematically INVALID because **the tilt spar is keyed to the nacelle**
        — a crank clamped to it shares the nacelle's rotating frame with the
        unison ring, so the two swing together with *zero relative motion* and
        the pushrod never strokes the ring. No choice of CRANK_R/PUSHROD_LEN
        can fix that, which is exactly why the sweep came back empty.
        `nacelle_nozzle_pushrod.scad` is therefore a **stale implementation of
        a superseded decision**. The adopted replacement (below) is not a new
        trade — it is already decided; do NOT reopen the trade study.
    - [x] **[CLOSED 2026-09-28 — NOT IMPLEMENTED, superseded by the servo drive, owner decision 2026-09-28 — `docs/NOZZLE_DRIVE_TRADE.md` "DECISION AMENDMENT — servo drive (2026-09-28)"] Adopted nozzle drive: wing-fixed sun + nacelle
        pinion + geared bellcrank** (`docs/NOZZLE_DRIVE_TRADE.md` amendment,
        2026-07-19). A gear fixed coaxial with the spar at the **wing tip**
        (non-tilting datum) meshes a nacelle-mounted **pinion**; as the nacelle
        tilts θ the fixed-sun/planet pair spins the pinion by θ·(N_sun/N_pinion)
        *relative to the nacelle*, restoring the relative motion the spar-crank
        lacked. At **1:1** the crank(8.5)→pushrod→cam-ring-lever(32) geometry is
        reused unchanged.
    - [x] **Linkage geometry SOLVED and verified — 2026-09-09.** The
        amendment's open kinematic parameters are now closed, and
        `tools/nozzle_linkage_check.py` (reworked to model the adopted
        nacelle-frame architecture; the superseded spar-crank model is retained
        behind `--model spar-crank-superseded` as the negative-result record)
        **passes on its default run**:
        | parameter | value | note |
        |---|---|---|
        | `CRANK_R` | 8.5 mm | **unchanged**, as the amendment predicted |
        | `CRANK_PHASE` | **206.0°** | new — crank clocking on the pinion at zero tilt |
        | `PUSHROD_LEN` | 45 → **48.0 mm** | COTS turnbuckle-adjustable rod: a spec change, not new hardware |
        | `RING_LEVER_AZ` | 22.5 → **157.5°** | inboard flap gap (gaps at 22.5 + k·45) |
        Verified over a 0→90° sweep at 1° steps: ring stroke **23.816°** vs the
        23.75° target (0.3 % error); **ψ(0) = −0.36°**, so the ring cam needs
        **no re-clocking**; **monotonic** throughout (no toggle/dead point);
        transmission angle 88.1–103.8°, worst-case min(TA, 180−TA) = **76.2°**,
        far above the ≥40–45° rule of thumb. Iris re-renders `Simple: yes`.
        Also corrected `port_tilt_spar_assembly.scad` `PIVOT_ZLOC` 111.5 →
        **107.5** (was stale against `nacelle_pod_50mm_tandem.scad:437`).
    - [x] **[CLOSED 2026-09-28 — superseded by the servo drive, owner decision 2026-09-28 — `docs/NOZZLE_DRIVE_TRADE.md` "DECISION AMENDMENT — servo drive (2026-09-28)"; `nacelle_nozzle_pushrod.scad` archived] Re-hub `spar_crank()` onto the pinion.** The linkage
        *numbers* are closed but the *part* is not printable as-is: it is still
        drawn as the Ø8 tilt-spar clamp. Needs (a) the Ø8.2 bore + Ø16 clamp hub
        replaced with a hub suited to the pinion shaft — shaft Ø, retention
        method, and whether it co-prints with the pinion are all unchosen, and
        the hub OD must clear the sun's pitch Ø26 at CD 26 — and (b) the arm
        clocked to `CRANK_PHASE` = 206°, since as drawn it is an unclocked
        local +Z arm. Carries a matching TODO/VERIFY in the SCAD module.
    - [x] **Sun/pinion gear teeth SIZED 2026-09-10 — datum-independent, carries
        over to any datum choice.** 1:1 pair, **module 0.8** (deliberately matches
        the existing tilt-drivetrain module: wing 14T pinion, trunnion 50T ring
        WA-R8, fuselage 38T/38T — no second module introduced), **33T**, PD 26.4,
        tip Ø28.0, root Ø24.4, 20° full depth, no profile shift (33T ≫ the 17T
        undercut floor), face 4.0 mm. Root Ø24.4 clears a Ø20.6 spar bore with
        1.9 mm rim (2.4 × m). Lewis bending at a generous 20 N rod force =
        10.94 MPa → FOS **7.04** vs 77 MPa (REF-MAT-002 Tbl 4, ASTM D790
        flexural, the correct test type) and **4.43** vs the conservative
        48.41 MPa proxy (REF-MAT-001); teeth are not governing on any candidate
        allowable. Backlash 0.15 mm cut into tooth thickness (not opened at the
        centre distance, which the linkage pins); 0.4 mm first-layer chamfer
        against elephant-foot. Print flat, gear axis vertical, so tooth bending
        runs in-plane. **Note:** this repo has no orientation-specific or
        interlayer CF-PETG allowable and the bearing allowable is "requires
        verification" — do not re-label either figure.
    - [x] **[CLOSED 2026-09-28 — owner decision: datum reopened; no wing-fixed home exists inside the tip
        airfoil, so the passive drive was retired for the servo drive] The
        KTD3 sync-gear datum does not package in the Rev T4 joint.** Full
        numbers and the lever-by-lever analysis are written up in
        `docs/NOZZLE_DRIVE_TRADE.md` § "PACKAGING BLOCKER — the KTD3 datum does
        not fit (2026-09-10)". Summary: the joint has **+0.0 mm axial margin in
        hand** (the OI-8 comment's "1.0 mm" was stale and was corrected
        2026-09-10); the 13.5 mm spar stub is fully consumed and terminates
        hard against the stator sleeve, so there is **zero** fixed-frame space
        for a coaxial fixed sun. Lever (a), recovering stub to the "duct bound"
        26.0, is worth **0.0 mm** — that bound was taken against the Ø50 EDF
        bore ignoring the sleeve, and reaching it would leave 1.0 mm of a 2.5 mm
        sleeve wall on the Ø50 flow boundary (R6 invariant, ID cannot move).
        Single-bearing is barred by OI-8's span argument. So honouring KTD3
        costs **either a flux re-validation (AK7455 10–70 mT window) or a
        wing-geometry change**. Choose: spend flux, spend wing geometry, or
        reopen the datum — the linkage solve, gear sizing and print work above
        are all datum-independent and carry over, so reopening is cheap.
    - [x] **[CLOSED 2026-09-28 — ARCHIVED to `archives/airframe-archives/archive/openscad/nacelles/`; superseded by the servo drive, owner decision 2026-09-28 — `docs/NOZZLE_DRIVE_TRADE.md` "DECISION AMENDMENT — servo drive (2026-09-28)"] `nacelle_nozzle_sync_gears.scad`.**
        The gear pair and the integral pinion+crank are authored and render
        manifold (sun 3741 facets, pinion 7279, both `Simple: yes`), but the
        **sun's bore and mounting are built to the superseded 2026-07-19
        wing-tip datum** (Ø8.4 bore for a rotating Ø8 spar) and are wrong under
        Rev T1's fixed Ø20 spar. Committed for the reusable half only. Fix
        depends entirely on the blocked decision above.
    - [x] **[CLOSED 2026-09-28 — superseded by the servo drive, owner decision 2026-09-28 — `docs/NOZZLE_DRIVE_TRADE.md` "DECISION AMENDMENT — servo drive (2026-09-28)"; the servo drive's own link clearance is plan U4] Pushrod clearance/interference check.** The linkage checker
        is kinematics-only by design; it does not verify the rod clears the cowl
        skin, the ESC bays, or the flap sweep across the full tilt range.
    - [x] **Re-bake the pod shells** — DONE 2026-08-31 (Rev S4). Both
        `nacelle_port_revs.stl` and `nacelle_stbd_revs.stl` re-rendered from
        current source and re-baked with `tools/bake_hull_frame.py`; the Ø72
        nozzle pocket, the Rev S1c harness changes and the whole Rev S4 trunnion
        rework are now in the published meshes. The published files had been
        stale since 2026-07-21. Both are watertight single bodies.
    - [x] **Housing outer-wall ovalization — CLOSED 2026-09-09 (plan 005 R4).**
        `tools/nacelle_housing_profile.py` station-samples the canonical shell
        (reusing `serenity_assembly.py`'s `R_BAKE`/`T_BAKE["port"]` part-local
        → hull transform) and the outer wall now tracks it: **0 proud
        violations** across 768 outer-wall samples (16 axial × 48 azimuthal),
        worst-case margin 0.5 mm at z=0.
    - [x] **[CLOSED 2026-09-28 — ACCEPTED RESIDUAL per plan 005 R7, not fixable by boss sizing] Hinge
        bosses remain proud of the canonical shell.** Wall trimmed Rev T5b
        2.5 mm/side → 1.5 mm/side (the minimum this repo's FDM practice treats
        as reliable, ≥3 perimeters at 0.4 mm nozzle), cutting the worst-case
        overshoot from 6.1 mm to **4.1 mm** — but it cannot reach zero: the
        boss's inner-fusion geometry holds its inner edge fixed at
        `R_HINGE - 1.0` regardless of wall thickness, so even a notional
        **zero-wall** bore (`HINGE_BOSS_OD = HINGE_BORE_D` = 3.2 mm) still
        reaches outer edge 29.7 mm, which already exceeds the canonical
        shell's ~28.55 mm worst-case radius at this station by 1.15 mm.
        `R_HINGE` = 27.5 mm is fixed by the flap kinematics (R2 invariant,
        changing it ripples through the whole nozzle) and itself leaves only
        ~1.05 mm clearance to the canonical mould line at this axial station.
        **Accepted per plan 005 R7**: this is a genuine hinge-circle-vs-
        mould-line geometric conflict, not an under-sized boss. Do not shrink
        the wall further chasing an unreachable zero.
    - [x] **[CLOSED 2026-09-28 — superseded by the servo drive, owner decision 2026-09-28 — `docs/NOZZLE_DRIVE_TRADE.md` "DECISION AMENDMENT — servo drive (2026-09-28)"; the assembly has placed no spar crank since 2026-07-20] Spar-crank placement** in serenity_assembly.py was first-pass
        (Y=0, Z=PIVOT_Z, X-axis clamp); confirm clock angle + pushrod routing.
    - [x] **[CLOSED 2026-09-28 — ARCHIVED] User WIP** `gear_option_compare.scad` / `gear_shell_compare.scad`
        `use<>` the now-archived gear SCADs. `gear_option_compare.scad` moved to
        `archives/airframe-archives/archive/openscad/nacelles/`; `gear_shell_compare.scad` no longer
        exists in the tree.

- [x] **nacelle_nozzle_iris.stl** — `openscad -o ... serenity/stl/nacelle_nozzle_iris.scad`
    *(rendered 2026-06-22)* — Rev R1 50 mm iris: full-circle M=1.0 ring gear
    (72T, R=36mm pitch, replaces the old partial rack), outer housing,
    8-petal geometry sized to hit 75%→105% of the 50 mm bore (18.75→26.25 mm
    tip radius) across the -5°/140° nacelle tilt range. The file's default
    render was switched from the ring-only single part to the assembly
    preview (housing + ring + 8 petals at closed position), matching what
    `serenity_assembly.py` already expected to import. Mesh-verified: 8 of
    9 split bodies fully watertight; 1 non-manifold edge (of 26,381 total)
    where adjacent petals' designed 5° angular overlap touches at the
    closed position — cosmetic/assembly-preview only (this file is not the
    print source for the ring/housing/petals, which print as separate parts
    pulled from the same SCAD modules or, for the petal, from
    `blender_nozzle_gen.py`'s `nacelle_nozzle_petal.stl`); not pursued
    further here. `IDLER_SLOT_ANG` updated 0° → 50.9° to match the resolved
    idler shaft position (see §1.1.3.3).
- [x] **nacelle_nozzle_idler.stl** + **nacelle_nozzle_idler_bracket.stl**
    *(NEW component, rendered 2026-06-22)* — compound idler gear (Idler-In
    44T/R=22mm meshes Crown Pinion; Idler-Out 15T/R=7.5mm meshes the nozzle
    ring gear) plus its two-boss mounting bracket, each now a separate STL.
    Resolves the Crown-Pinion-to-ring radius mismatch (§1.1.3.3). Both
    mesh-verified fully watertight. `nacelle_nozzle_idler.scad`'s render
    selector changed from comment-toggle to a `RENDER_PART` `-D` string
    param ("gear" | "bracket"), matching the wings' `RENDER_SIDE` convention,
    and wired into the Makefile.
- [x] **Rebuild petals using the BamJr variable nozzle [REF-CAD-001] as a guide,
    using the gear train already developed** *(done 2026-07-04)* — the Rev R2
    redesign in `nacelle_nozzle_iris.scad` already implements the smooth conical
    exit (8 overlapping tangential-hinge flaps driven by the 72T unison ring gear
    via a spiral face-cam, reusing the Crown-Pinion→idler→ring train unchanged).
    This pass: (1) cited the BamJr "Variable-area EDF nozzle" reference
    (Thingiverse Thing 2991269, CC BY 4.0) — added to `REFERENCES.md` as
    **REF-CAD-001** and cited in the iris SCAD header, replacing the placeholder
    `[REF xxx]`; (2) numerically verified the 75 %/105 % kinematics
    (exit_r = R_HINGE − FLAP_LENGTH·sin φ → φ_closed = 25.94° at 18.75 mm = 75 %
    bore, φ_open = 3.58° at 26.25 mm = 105 % bore); (3) added a `RENDER_PART`
    (`throat` | `ring` | `flap` | `asm`) selector and Makefile rules, and rendered
    the print-ready **`nacelle_nozzle_throat.stl`**, **`nacelle_nozzle_ring.stl`**,
    **`nacelle_nozzle_flap.stl`** — all mesh-verified fully watertight (1 body
    each); (4) archived the superseded flat blender petal
    `nacelle_nozzle_petal.stl`.  *(Piano-wire loose end RECONCILED to Rev S
    2026-07-04: removed the retired 0.8 mm iris link-ring everywhere active —
    `bom_revS.csv` `PIANO-WIRE-0.8` dropped and replaced by `PIN-3X18` (3×18 mm
    tangential hinge, ×16) + new `PIN-2X4` (2×4 mm spiral-cam follower, ×16);
    `PRINT-NACELLE-PETAL`→`PRINT-NACELLE-FLAP`, `PRINT-NACELLE-RING` updated to the
    72T unison ring gear, and `PRINT-NACELLE-THROAT` / `-IDLER` / `-IDLER-BKT` added;
    Crown-Pinion note updated; `gen_piano_wire_ring` + its placeholder STL +
    `serenity_placeholders_assembly.py` entry + `PROJECT_INDEX` line + the
    `components_overview.svg` / `build_guide_08_nozzle_gear.svg` / `serenity-rev-r.jsx`
    strings all updated to the Rev S spiral-cam drive.)*

##### 1.1.3.2 *Tilt Gear Train*

    **Rev S gear train (OpenSCAD — all 5 parts, M=1.0; carried fwd from Rev O):**

- [x] **nacelle_sector_gear.stl** — `openscad -o ... serenity/stl/nacelle_sector_gear.scad`
    *(rendered 2026-06-22)* — Rev R1.1: R=22mm, **58T, ≈151.3° arc** (was
    38T/≈99.1°, grown to cover the widened -5°/140° mechanical tilt range);
    fixed to tilt bracket. Mesh-verified fully watertight.
- [x] **nacelle_pinion.stl** — spec: N=12T, D-bore shaft (×4 total: drive
    pinion + crown pinion per nacelle, identical part). 2026-06-22 change
    was comment-only (Stage 3 ratio/mating-interface text); re-rendered to a
    scratch file and diffed vertex-for-vertex against the published STL —
    confirmed byte-identical geometry, so the published STL was left as-is.
- [x] **nacelle_bevel_pair.stl** — `openscad -o airframe/stls/nacelles/nozzles/nacelle_bevel_pair.stl airframe/openscad/nacelles/nacelle_bevel_pair.scad`
    *(re-rendered 2026-07-04)* — Spec: N=14T, 45° pitch cone, 1:1, 90° axis
    redirect. No spec change; the published STL (2026-06-09) predated the
    2026-06-11 SCAD edit, so it was re-rendered from current source. Mesh-verified
    fully watertight (1 body, winding-consistent).
- [x] **nacelle_bevel_housing.stl** — `openscad -o airframe/stls/nacelles/nozzles/nacelle_bevel_housing.stl airframe/openscad/nacelles/nacelle_bevel_housing.scad`
    *(re-rendered 2026-07-04)* — Spec: CF-PETG, 24×14×20 mm housing block. No spec
    change; re-rendered from current source (same stale-STL reason as the pair).
    Mesh-verified watertight (4 separate solids — housing block + bearing bosses —
    all winding-consistent).

##### 1.1.3.3 *FreeCAD Hull-Frame Placement (gear train, nozzle, sleeves)*

- [x] **Map all nacelle-internal mechanism components to hull frame for both port
    and stbd, in `airframe/FreeCAD-scripts/serenity_assembly.py`** *(done, 2026-06-21)*
    — added `R_BAKE` / `T_BAKE` / `PYLON_SIDE` constants and a `nacelle_rows()`
    composition helper (`T_hull = T_nacelle_bake ∘ T_subcomponent_local`, derived
    by hand-expanding the shared nacelle bake quaternion); placed via
    `transform_mesh()` (VERIFY tier, not `place_mesh()`) for both sides:
    Stator Sleeve, Aft Spider Sleeve, Drive Pinion A, Crown Pinion, Bevel
    Housing, Bevel Pair, Sector Gear, Nozzle Iris, and Tip Cap.
- [x] **Fix `crown_pinion_boss()` in `nacelle_pod_50mm_tandem.scad`** *(fixed
    2026-06-22)* — it copied `pinion_a_boss()`'s `rotate([0,90,0])` X-axis-bore
    pattern verbatim, but both `nacelle_pinion.scad` and
    `nacelle_bevel_housing.scad` independently document the Crown Pinion as
    Z-axis/longitudinal (no rotation). Removed the rotation; `cylinder()`'s
    default Z-axis extrusion is now the boss's bore axis, matching the
    FreeCAD placement (which already used the documented-correct identity
    rotation) and both other files' documentation.
- [x] **Resolve the unresolved Crown-Pinion-to-rack mesh radius in
    `nacelle_nozzle_iris.scad`** *(resolved 2026-06-22)* — an author
    scratch-pad had computed four candidate radii (28/37/31/38 mm) and ended
    mid-thought ("Wait —") with none ever chosen. Root cause: the Crown
    Pinion's hull-frame Y-offset is fixed at 28 mm (shaft-conduit continuity
    through the bevel pair, shared with Pinion A), but the nozzle ring's
    required pitch radius (36 mm, sized for the petal/hinge geometry) is
    incompatible with a direct mesh at that offset. **Fix: added a compound
    idler gear stage** (`nacelle_nozzle_idler.scad`, new file) between the
    Crown Pinion and the nozzle ring — Idler-In (44T, R=22mm) meshes the
    Crown Pinion at the fixed 28.1 mm center distance; Idler-Out (15T,
    R=7.5mm) meshes the new full-circle ring gear (72T, R=36mm) at a
    43.6 mm center distance. A valid idler-shaft position exists per the
    triangle inequality (|28.1-43.6|=15.5mm ≤ 28mm ≤ 28.1+43.6=71.7mm).
    Also replaced the old partial rack with a full-circle ring gear,
    eliminating the arc-coverage sizing problem entirely. Also fixed a
    latent bug found during the rework: `LINK_HOLE_R` (28 mm) exceeded
    `PETAL_LENGTH` (18 mm) — the piano-wire link hole was off the physical
    end of the petal; corrected to `LINK_HOLE_R=16mm`, `PETAL_LENGTH=20mm`.
    Updated `nacelle_pinion.scad`'s Stage 3 ratio derivation and mating
    tables to match.
- [x] **Render updated/new gear-train STLs** *(done 2026-06-22, openscad +
    trimesh now available)* — `nacelle_nozzle_iris.scad`, `nacelle_sector_gear.scad`,
    and the new `nacelle_nozzle_idler.scad` (both parts) all rendered; see
    §1.1.3.1/§1.1.3.2 above.
- [x] **Mesh-verify the regenerated nacelle gear-train STLs** *(done
    2026-06-22)* — `nacelle_nozzle_idler.stl`, `nacelle_nozzle_idler_bracket.stl`,
    and `nacelle_sector_gear.stl` are all fully watertight (single connected
    solid each). `nacelle_nozzle_iris.stl` (assembly-preview render) has one
    non-manifold edge out of 26,381 from the petals' designed overlap —
    see §1.1.3.1 finding above; not a print-file defect.
- [x] **Idler angular position about the nozzle axis** *(resolved
    2026-06-22)* — solved the two simultaneous center-distance constraints
    (28.1 mm from Crown Pinion at local (X=0, Y=PINION_A_Y=28); 43.6 mm
    from the nozzle/ring axis (0,0)): shaft position (X=+27.485, Y=33.846),
    i.e. 50.92° from the local +X axis (rounded to 50.9°). The other valid
    mirror solution is 129.08° at X=-27.485 — +X chosen arbitrarily (nothing
    else occupies that sector at this Z station). `IDLER_SLOT_ANG` in
    `nacelle_nozzle_iris.scad` updated to match; idler + bracket placed in
    `serenity_assembly.py` at this (X, Y).
- [x] **idler axial mesh-band mismatch — RESOLVED 2026-07-04** (user decision:
    offset the Crown Pinion, accounting for CG).  The idler's two gear sections
    are 10 mm apart axially (Idler-In band center at local Z=6, Idler-Out at
    Z=16), but Crown Pinion and the Nozzle Ring both sat at the same station
    (`CROWN_Z = NOZZLE_RING_Z = 166.25`), 0 mm apart — unmeshable by one idler
    shaft.  **Fix:** decoupled the two and moved the Crown Pinion 10 mm toward the
    intake — `CROWN_Z = NOZZLE_RING_Z − 10 = 156.25` (`nacelle_pod_50mm_tandem.scad`)
    — so the targets are now 10 mm apart, matching the idler band spacing.  The
    idler + bracket are placed in `serenity_assembly.py` at `Z = CROWN_Z − 6` (real
    Z, no longer a placeholder), so Idler-In meshes the Crown plane and Idler-Out
    the Ring plane; the nozzle placement now uses `NOZZLE_RING_Z` (unchanged).
    **CG re-derived** for the FULL rotating assembly (gear train + nozzle
    ring/petals/idler included, WS2812B LED rings removed, aft cowl not
    double-counted): CG_Z = 104.5 mm, so `PIVOT_Z` moved 103.75 → 104.5 mm (a
    negligible +0.75 mm) — the nacelle still pivots about its CG, per the user
    requirement.  See the pod header mass breakdown and `nacelle_nozzle_idler.scad`
    header.
- [x] **CG RE-DERIVED for Rev S2 (pushrod/cam drive + rotating 8 mm spar),
    2026-07-19 — SUPERSEDES the 104.5 mm figure above.** Deleting the gear train
    alone left the pivot ~unchanged, but the Rev S2b 40 mm flaps (CG ~198 mm), the
    discrete Ø71 throat+housing (~175 mm), the cam-only ring, and the ~19 g steel
    spar (on the pivot) net-move the rotating CG to **CG_Z = 111.5 mm** (mass
    393.4 g / 0.867 lbm).  `PIVOT_Z` propagated 104.5 → 111.5 across the pod SCAD
    (header mass table + value), `edf_stator_sleeve.scad` (`SPAR_TUNNEL_Z_L`
    14.5 → 21.5), `serenity_assembly.py`, `_export_pivot_slab.scad`,
    `port_tilt_spar_assembly.scad`, `tools/bake_hull_frame.py`, and
    `docs/TILT_SPAR_ANALYSIS.md`.  Nacelle shells + stator sleeve re-rendered and
    re-baked (66 STLs pass `validate_stls.py`); spar hub/bore verified at Z=111.5.
    FIRST-PASS (band ≈109–112 mm) — see root `TODO.md` §1.1.3 for the open VERIFY
    items (sliced-mass density check, single-straight-spar re-solve for the +7 mm
    move, stator teardrop-strut aero, and the Ø72-pocket aft-cowl-tail decision).
- [x] **Stator spar-crossing rework (Rev S2b, 2026-07-19).** Pivot at 111.5 lands
    mid-stator; kept **11 vanes** (coprime with the 12-blade EDF rotor — Tyler–
    Sofrin resonance cut-off; 12 would resonate, 13 changes thrust) and carried
    the spar across in a **streamlined teardrop strut** (round nose over the bore,
    boat-tail swept aft, TE ≈ vane-TE plane so the vanes keep the last straightening
    word into EDF2) replacing the blunt Ø13 tube.  Drilled the spar bore through
    the 0° anti-rotation key that was plugging the hole.  Aero is first-pass —
    VERIFY strut chord/tail + residual EDF2 swirl by CFD/bench.
- [x] **Confirm Sector Gear standoff distance from the nacelle face**
    *(resolved 2026-06-22)* — a tilt-bracket SCAD source DOES exist
    (`airframe/openscad/wings/wing_nacelle_pylon_revo.scad`, not found in
    the previous search), which bolts the sector gear to the pylon face at
    `PYLON_X0 = NACELLE_OD_X/2 = 30.25 mm` using that file's own simplified
    synthetic-ellipse `NACELLE_OD_X = 60.5 mm`. `serenity_assembly.py`'s
    `NACELLE_FACE_X_PYLON = 34.0 mm` instead matches
    `nacelle_pod_50mm_tandem.scad`'s own constant of the same name, which
    that file documents as "taken from the actual nacelle STL measurements
    rather than the synthetic-ellipse `NACELLE_OD_X`/2" — i.e. 34.0 mm is
    the validated, measured standoff already in use; it was not a guess.
    **Follow-up (new, not done here):** reconcile the pylon file's 30.25 mm
    ellipse approximation to the nacelle's measured 34.0 mm in a future
    pylon-model pass — out of scope for this nozzle/gear-train fix.
- [x] **`nacelle_tip_cap_port/stbd.stl` — ARCHIVED 2026-06-22**, per user
    instruction ("legacy part, no longer needed"). STLs moved to
    `airframe/archive/stls/nacelles/` (see `ARCHIVE_INDEX.md`); placement
    code and the now-unused `NACELLE_FACE_X_FAR` constant removed from
    `serenity_assembly.py`; references removed from
    `airframe/blender-scripts/serenity_render_views.py`,
    `docs/PHASED_BUILD_GUIDE.md`, and `PROJECT_INDEX.md`. Note for the
    record: `PHASED_BUILD_GUIDE.md`'s now-removed rows described this part
    as housing the RED/GREEN nav-light recess (port/stbd) — if nav-light
    mounting is still needed, it isn't currently assigned to any other
    component; flagging in case that function still needs a home.
    `current-specification/LICENSE_AND_ATTRIBUTION.md` also references this
    part in an already-stale (pre-Rev-R1 naming) file-tree snapshot — not
    touched here, pre-existing staleness unrelated to this archival.
- [x] **`cargo_sect_shell24.scad`'s port/stbd mirroring used the wrong axis
    — FIXED 2026-06-22** (adjudicated against CLAUDE.md's hull-frame
    standard, per explicit user direction). Rendered and mesh-verified after
    the fix: `openscad --hardwarnings cargo_sect_shell24.scad` compiles
    clean (no warnings), output fully watertight (14 connected solids, 0
    bad) — bounds X −204.0..−7.4, Y −415.6..−211.3, Z 0.0..163.2 mm, matching
    the file's own documented STL bounding box. Root cause confirmed: the wing
    subsystem (`wing_root_mortise()`, `wing_spar_bore()`,
    `spar_bearing_block()`, `nacelle_servo_mount_block()`) had been modeled
    using the WING's own internal pre-permutation convention
    (`wings_s1223_revo.scad`: "X: chordwise, Y: thickness, Z: spanwise")
    without ever applying that file's own `X<-Z, Y<-X, Z<-Y` permutation to
    hull-aligned axes before use here — i.e. an un-translated foreign
    coordinate system, exactly what CLAUDE.md's hull-frame standard exists
    to prevent. Added `CARGO_X_WALL_PORT`/`CARGO_X_WALL_STBD` (measured
    lateral wall positions, mapped through this file's own validated bake
    transform: `local_X=-201.5 -> hull_X=-72.9` PORT, `local_X=-7.4 ->
    hull_X=-267.0` STBD) and `WING_ROOT_Z_CEN=62.5` (fixed root height for
    both sides, from CLAUDE.md's validated baked Wing_Port/Wing_Stbd Z
    extent +48..+77 mm); re-derived all four modules to mirror across X
    with this fixed Z. Bonus fix: `wing_spar_bore()` now runs the full
    lateral span through BOTH walls (a real continuous tip-to-tip spar
    passage) — previously it was a short Z-axis bore that never reached the
    far wall at all, so the two wings were never actually structurally
    connected by a shared spar.
    **Two items deliberately left open by this fix, not resolved:**
    - The spar/mortise chordwise (Y) offset still uses the pre-existing
    `WING_ROOT_Y_CEN` value as an interim stand-in; the true offset needs
    re-deriving against the current 129 mm Rev R1 root chord (already
    tracked: TODO.md §1.1.2 "Verify cargo-section wing-root mortise
    dimensions against new root chord 129 mm").
    - **NEW, more serious — `WING_ROOT_Z_CEN`=62.5 mm overlaps River's
    avionics bay (Z 24..64 mm)**: the spar bearing boss alone (Z
    51.5..73.5) already overlaps River's upper 51.5..64 mm band. This is
    a real structural/packaging conflict, independent of the axis bug —
    it was masked before only because the old (wrong) code happened to
    place the wing hardware at the gondola's Z extremes, nowhere near
    Z=24..64. `nacelle_servo_mount_block()`'s own Z-placement
    (`NSVMT_Z_OFFSET`, +30.5 mm from `WING_ROOT_Z_CEN`) was chosen only to
    clear the wing mortise/spar boss with the same 4 mm margin the
    original code used, and was NOT checked against River's bay — it may
    also land inside or near it. **Needs a structural/packaging decision
    (move River's bay? reduce its footprint? confirm the wing spar's
    actual swept volume doesn't reach the Faraday tray?) before any of
    this geometry is considered final — not resolved here.**
    `nacelle_servo_bracket.stl` still does not exist in `airframe/stls/`
    (only the SCAD source has been authored); render it once the Z-conflict
    above is resolved.

- [x] **[CLOSED 2026-09-28 — STALE since 2026-07-18: Option B deleted the idler/ring-gear train
    that protruded; now superseded again by the in-pod servo drive] Nozzle drive protrudes ~10 mm past the nacelle OD**
    *(flagged 2026-07-07, design review)* — the compound idler shaft sits at R43.6 mm
    and its Idler-Out teeth reach R≈51 mm, ~10 mm proud of the Ø82 nozzle housing /
    nacelle OD (the "steampunk accessory"). Root cause: the external 72T ring gear
    forces the idler *outside* it, and the 17.6:1 reduction is inflated because the
    front sector/pinion stage first multiplies tilt ×4.67 then divides ×17.6.
    **Trade study authored** (`docs/NOZZLE_DRIVE_TRADE.md`,
    `docs/img/nozzle_drive_trade.png`) comparing two zero-protrusion redesigns:
    - **A — internal ring gear, re-architected reduction**: teeth on the ring bore,
        single ~13T drive pinion inside Ø82, idler deleted, front stage re-ratioed
        ~1.5×. Keeps positive gears + linear tilt→dia map. ~6 parts.
    - **B — pushrod/bellcrank linkage**: deletes the entire aft train (sector, bevel,
        shaft, crown, idler, ring gear); fixed pivot crank → pushrod → ring lever.
        ~4 parts, nonlinear map, FDM-friendly; departs from the canonical "gear
        train" wording (would need a `CLAUDE.md` spec edit).
    **User chose (2026-07-07): prototype BOTH and compare** — kinematic prototypes +
    trade table done. **AWAITING production-CAD decision** (A or B) before rebuilding
    `nacelle_nozzle_iris.scad`, `nacelle_sector_gear.scad`, removing
    `nacelle_nozzle_idler*`, and updating `serenity_assembly.py` + the ratio/BOM.

##### 1.1.3.7 *Rev S4 — fixed-spar trunnion, skewer removal, print readiness*

**2026-08-31.** Closes the nacelle side of the Rev S1e wing/nacelle joint and
takes the rotating spar out of the airflow path. Geometry and analysis by Claude
(Claude Opus 5, Anthropic) under the author's direction, per `AGENTS.md` §3.

- [x] **The "skewer" is deleted, both ends of it.** Through Rev S2b a rotating
    Ø8 mm steel spar crossed the duct spanwise at the pivot. In the pod that
    meant a full-width through-bore, a keyed hub and a plain hub on the two
    X-faces, and reinforcing collars at **both duct-wall breaches**; in
    `edf_stator_sleeve.scad` it meant a teardrop strut carrying the spar across
    the annulus, with its clearance bore drilled out through the 0° anti-rotation
    key — leaving that key in two pieces. All of it is gone. The duct pressure
    boundary is continuous again and the 11 vanes get the last word before EDF2,
    which is what the Rev S2b strut comment said the aero wanted and could not have.
- [x] **`nacelle_trunnion.scad` — NEW PART** (`PRINT-NACELLE-TRUNNION`, 7.0 g).
    Carries the 2 × 6704ZZ bearing pair, the 50T module-0.8 involute ring gear
    (PD 40.0, i = 3.571, C = 25.6 → wing chord station 53.6), the bonded ring-magnet
    seat, and the pilot spigot that sets `HALL_AIR_GAP` off the wing tip pad.
    Separate from the pod because its axis is nacelle-local **X**: printed
    integrally the teeth would be stacked overhangs and the bearing seat a bridged
    horizontal bore. Closes **WA-R7, WA-R8, WA-R9, WA-R11, WA-R12**.
- [x] **OI-8 closed, and not the way the interface document expected.**
    `WING_ATTACH_INTERFACE.md` §4.3a budgeted all 15.0 mm of the duct-bounded spar
    stub to bearings and concluded 2 × 6804 = 14.0 mm fits. **It does not** — the
    stub also pays 0.3 mm pilot clearance, 1.5 mm `HALL_AIR_GAP` and 2.5 mm of ring
    magnet first, leaving 9.0 mm. Built with 2 × **6704ZZ** (8.0 mm). Both remain
    deep-groove, so both take axial *and* radial load, which is what the
    attitude-dependent duty needs. Residual: the bearing centres are only 4.0 mm
    apart, so each race sees 254 N at ultimate — it passes, but the **span** is now
    the governing number and it is set by the duct bound.
- [x] **Vestigial gear-train hardware removed** — `pinion_a_boss()`,
    `crown_pinion_boss()` and `shaft_conduit()` had survived six weeks past the
    Rev S2 archiving of the train they served. Not merely dead mass: the conduit's
    Ø3.5 bore, blind at both ends once the gears went, exported as a **second,
    inverted body** (−25.2 mm³) — a sealed internal void inside the print. The pod
    now exports as one solid body.
- [x] **Sleeve mesh defect fixed at the source.** Both sleeves' anti-rotation keys
    met the tube on a coincident cylindrical face, which is what left the exported
    STLs locally non-manifold (the 2026-08-25 "MESH FIX" patched it downstream with
    a `manifold3d` re-union of the split bodies). The key root is now sunk 0.5 mm
    below the OD so the solids interpenetrate. Both sleeves now come out of
    OpenSCAD as **watertight single bodies with no warnings**, and the downstream
    repair pass is no longer needed for them.
- [x] **Both pods re-rendered, re-baked and validated** — watertight, single body,
    no OpenSCAD warnings, hull-frame marker verified.
- [x] **New gate** `tools/nacelle_trunnion_fit.py` (T1–T7, S1–S3, M1, P1) and new
    mass tool `tools/nacelle_mass_cg.py`.

- [x] **Rev S4b (2026-08-31) — the pods are HOLLOW, with a forward-biased wall.**
    Owner direction: take more from the forward end to move the CG aft and buy
    hover clearance. Built at 2.5 mm forward ramping to 8.0 mm over Z 100–140.
    **284.8 → 195.9 g per pod, −178.8 g for the pair** — the largest single
    weight reduction on the aircraft — and `PIVOT_Z` 105.8 → **113.8**, worth
    7.9 mm of hover clearance. The cavity is measured off the canonical shell by
    ray-casting (`tools/nacelle_hollow_profile.py` → generated
    `nacelle_hollow_profile.scad`), not offset by the fuselage voxel pipeline,
    whose 40–66 MB output OpenSCAD cannot boolean in reasonable time. Three
    **vented** webs at Z 40/62/84 carry the shear path; the first render sealed a
    −17,227 mm³ compartment before they were drilled.

- [x] **Rev S4b — the stub bound was wrong, and it was wrong about the bore.**
    `SPAR_TIP_PROTRUSION` 15.0 → **13.5 mm**, `TRUNNION_X0` 26.7 → **28.2**.
    §4.3a bounded the joint against the Ø50 EDF duct (r 25), but the pivot sits
    inside the Ø55.4 **sleeve zone**, where the stator sleeve's OD is r 27.5.
    Measured mesh against mesh: **23.3 mm³** of trunnion-into-sleeve overlap, plus
    **37.7 mm³** where the sleeve's 0° anti-rotation key ran into the starboard
    trunnion. Sleeve key clocking moved **0/120/240 → 30/150/270**, the only
    120°-spaced set that misses both +X and −X; the aft sleeve's retention screws
    pass through the keys, so its bores and the pod's retention bosses moved with
    them. The ring magnet thinned **2.5 → 2.0 mm** to pay for the 1.5 mm the stub
    lost — **flux re-validation is now load-bearing**, not a formality. New gate
    **T8** tests the two meshes against each other rather than re-deriving a
    constant, because this stub has now been mis-bounded three times (32 → 15.0
    → 13.5).

- [x] **[CLOSED 2026-11-11 — WA-R10] The 4 × 10 AWG route is drawn in the pod SCAD
    and clearance-proven on fresh renders.** *(Sprint 2. The published pod STL is the pre-shift bake
    until S3 NAC-64-REBAKE; owner confirmation OD-24 pending; see below.)* **2026-11-07 (measured, NAC-64-ASM-03, Claude Opus 5.5): on the live
    x1.06 hollowed pod the route does NOT exist.** The spar-bore mouth (X 1.489 in (37.81 mm))
    is ~0.04 in (1 mm) from the cartridge/duct wall; the largest free sphere on the mouth
    is 0.06 in (1.5 mm) radius vs 0.26 in (6.64 mm) for the bundle (0.32 in (8.14 mm)
    with the 0.06 in (1.5 mm) twist clearance); no connected free path of any width reaches the bay
    (`tools/nacelle64_assembly_check.py --stage cable`). "Unblocked" below is
    superseded.
    **2026-11-08 (Sprint 2):** there is no path for the wires in the current joint at any size. The
    bearings ride on the spar X 1.49–2.04 in (37.8–51.8 mm), so the tube wall cannot be slotted,
    and the mouth is 0.05 in (1.3 mm) from the duct. Crossing the joint is an architecture choice:
    **OD-17**, `docs/NACELLE_64MM_POWER_CROSSING_BRIEF.md` (A clock-spring fails on copper strain and
    the pinion; B enclosed loop needs a flex test; C slip ring does not fit; D joint 0.91 in (23 mm)
    outboard is recommended if the spacing change is acceptable; first written as 0.71 in (18 mm), which
    puts the aft wire pair into the duct wall, corrected the same day with the D concept model and renders). W0 has landed, so the 5–17 mm annulus plan 003 assumed now exists
    and the bundle has somewhere to run. What remains is the routing itself: a
    path out of the trunnion keep-out into the cavity, and the harness lengths to
    go with it. The bay, the studs and the EMI partition are already built.
    **2026-11-11 (owner, OD-17 DECIDED):** **option D** (joint 0.91 in (23 mm) outboard) with a
    wing-fixed aft fairing behind the rotating collar, ending in a **rounded end plate with fillets**
    (0.24 in (6 mm) convex rounding and concave fillet) at the wing junction; trailing edge keeps the
    **22.8° taper** (the longer-tail trial, 11.9°, gave 19 % less strip drag and was rejected as too small a
    flight-performance gain). CFD: `tools/od17_junction_cfd/`; brief sections "Junction CFD" and "Longer-tail
    CFD". Sprint 2 implements this; the route entry stays open until `--stage cable` passes on the moved joint
    *(superseded 2026-11-11 by the reinterpreted exit below: the `wires` stage, owner OD-24 item 1; `cable`
    still reports no single-bundle route by design -- re-checked 2026-11-23 on the G1 pod source, `wires`
    and `bay` PASS).*
    **2026-11-11 (Sprint 2, built):** `P64_JOINT_SHIFT` 0.91 in (23 mm) in `nacelle_64_scale.scad`, read by
    the pod, trunnion, assembly check, bake and tilt dynamics. Pod: collar boss to the moved rim, Ø1.68 in
    (42.6 mm) bend chamber, four wire channels (`od17_wire_channels`). New published part
    `PRINT-WING-TIP-FAIRING` ×2 (fairing + rounded end plate, `tools/nacelle64_wing_fairing.py`), BOM row,
    ledger rows, mesh-sync PASS. Results, both pods (port mirrored), `tools/nacelle64_assembly_check.py
    --stage all`: static only the known 0.0007 in³ (12 mm³) rib contact; sweep −5…+135° only ring-gear/pinion
    tooth phase, pod material in the pinion sweep 0; wires: tightest point ≥ 0.650 in (16.50 mm) (3 × the
    assumed 0.217 in (5.5 mm) OD) on all four, wire-to-wire overlap 0, wire to duct wall ≥ 0.088 in
    (2.24 mm), 0.32 in (8.14 mm) bundle corridor clear through the spar mouth and chamber, wires and fairing
    vs wing-fixed parts 0 over the sweep. Pod-side run 2.43 in (61.7 mm) forward pair, 2.78 in (70.7 mm) aft
    pair (wing-side run not drawn). **Defect found and fixed:** the first drawn paths had 0.08–0.14 in
    (2.1–3.6 mm) kinks, and the smoothed version made forward and aft wires overlap 0.051 in³ (839 mm³) per
    pair; the aft pair's bend plane is now tilted 12°. **Exit reinterpreted** (plan: one route at 0.32 in
    (8.14 mm) radius): the decided geometry fans four wires out in a 0.35 in (9 mm) annulus, so the exit is
    the `wires` stage; the old `cable` stage still reports no single-bundle route. Owner confirmation:
    OD-24 in the brief. Weight: fairing 0.080 lbm (36.4 g) per side; joint +0.046 lbm (+20.8 g) pod
    (measured) + 0.009 lbm (+3.9 g) spar (ESTIMATE) per nacelle; hover AUW 6,403 → 6,525 g, T/W 1.48 → 1.45.
    Not done here: wing-side harness run, WIREOD datasheet, pod re-bake (S3 NAC-64-REBAKE: the published
    pod STL is still the pre-shift bake). **At the re-bake, delete the `OD-17 joint extension` rows in
    `tools/auw_ledger.py nacelle_items()`**, or the pod boss is counted twice (+0.046 lbm (+20.8 g) per nacelle).
    *(Superseded reason, kept because it is why the requirement stalled:)* The bay itself is built (Z 82, 30 × 14 × 6.0 mm, 4 × M3 brass studs
    for ring terminals) and sits over the EDF1 ESC wire exit. What does not exist
    is the annulus the wing side assigned the bundle to: **the pod is solid.** The
    SCAD imports the solid canonical shell and subtracts only the duct, so a groove
    from the trunnion to the bay could be at most ~3.6 mm deep before breaching the
    Ø55.4 sleeve bore, against a 13.28 mm bundle. Unblocks when the pod is hollowed.

- [ ] **[OPEN — FLIGHT SAFETY, LG-HOVER-01] Hover ground clearance is still
    **2026-12-14 (LG-CLR-TOOL-64 ported):** the reserve budget now computes on the 64 mm built
    nozzle: the 3.0 in gear passes by +0.08 in (+2.02 mm) at 5 deg, -0.16 in (-4.05 mm) at 8 deg. Thin;
    the owner's re-confirmation of the margin and attitude case still stands.
    negative on the active gear, but by 2.55 mm rather than 10.5.**
    **2026-11-21 recompute (S3, x1.06 pod re-baked, PIVOT_Z 118.9):** static hover nozzle
    tip at hull Z +0.46 in (+11.6 mm) on the 3.0 in gear, -1.19 in (-30.3 mm) on the 1.5 in
    gear (`nacelle_mass_cg_64.py`, arm 5.32 in (135.2 mm)).  The reserve budget (attitude,
    settle, drift, build tolerance) is NOT recomputed: `tools/landing_gear_ground_clearance.py`
    still reads the 50 mm roll-up and the removed `Nacelle_Port` bake entry and crashes
    (LG-CLR-TOOL-64).  Owner re-confirmation of the margin still stands.
    - [x] **LG-CLR-TOOL-64 — port `tools/landing_gear_ground_clearance.py` to the 64 mm
        **CLOSED 2026-12-14 (Theme N sweep, group A):** the tool now reads the 64 mm roll-up from the published pods un-baked to nacelle-local (`nacelle_hw_mass_harness.unbake`) and the `Nacelle64_*` bake keys. Result on the built F1 nozzle (PIVOT_Z 107.24 mm measured, arm 113.8 mm): static tip at hull Z +33.0 mm; the active 3.0 in gear MEETS the minimum, surplus +0.08 in (+2.02 mm) over the 21.0 mm reserve at a 5 deg touchdown attitude; minimum safe belly clearance 3.07 in (77.9 mm). It goes negative above about 6 deg of attitude.
        roll-up** (`nacelle_mass_cg_64.py` pivot and nozzle reach; `Nacelle64_*` bake keys).
        Broken since the 50 mm bake entries were removed (Rev U). Rev S4b's
    forward-biased hollowing moved `PIVOT_Z` to 113.8 and recovered 7.9 mm of the
    deficit; the in-nacelle harness (22.9 g, all aft of the pivot, never counted
    in any previous roll-up) accounts for part of that. **Remaining: −2.55 mm on
    the 1.5 in gear, +39.35 mm on the 3.0 in.** [1.5 in gear RETIRED 2026-09-06 (LG-31; LANDING_GEAR_ANALYSIS.md sec. 4.8) -- the 3.0 in flight gear is the only configuration] Plan 005's already-settled
    40 → 30 mm flap trim is worth 10 mm and takes it to **+6.41 mm** — short of
    the +9.8 mm previously accepted, so the owner should re-confirm the margin
    rather than inherit it. Levers remaining: the flap trim, KD5's deferred
    stator compression (~7 mm), aft ballast (17.7 g per nacelle per 4 mm), or
    making the 3.0 in gear mandatory. `tools/nacelle_mass_cg.py` exits non-zero
    while any variant strikes. *(Original entry:)* `PIVOT_Z` is 111.5 → **105.8** once the pod is
    measured rather than estimated (the header table carried 130 g for
    shell+sleeves; they measure 339.7 g). The pivot follows the CG, so the pivot
    moved 5.7 mm **forward**, which lengthens the pivot-to-nozzle-tip arm one for
    one. With the built `SPAR_Z` 66.851 the nozzle tip sits at hull Z −48.64:
    **−10.5 mm against the 1.5 in gear's −38.1 ground plane, +31.4 mm against the
    3.0 in gear.** Plan 005 R3's owner-accepted "+9.8 mm on the 1.5 in gear" rested
    on `PIVOT_Z` 116.1 and on the pod weighing 132 g; neither holds. This is exactly
    what plan 005 **OQ5** said to re-verify rather than carry forward. Options are
    unchanged — make the 3.0 in gear mandatory, shorten the nozzle stack (plan 005
    R1, 40 → 30 mm flaps, worth ~10 mm and still ~0.5 mm short on its own), or add
    aft ballast — but the decision is now forced, not optional. Reported by
    `tools/nacelle_mass_cg.py`, which exits non-zero on it.

    **WORSE AT REV S4c, and the reason is worth stating.** Siting the ESCs where
    they actually FIT — the measured bay centroid, Z 104 — instead of where plan
    003 KTD8 assumed they could go (Z 150.6) moves `PIVOT_Z` **113.8 → 107.5**.
    KTD8 banked +3.91 mm of pivot station on a relocation to a station **no board
    can occupy**: searching for a bay lying wholly aft of Z 130 returns 23 × 30 mm
    at a 4.0 mm stack, which is not an ESC. Current figures:

    | configuration | `PIVOT_Z` | 1.5 in gear | 3.0 in gear |
    |---|---:|---:|---:|
    | as built, 40 mm flaps | 107.5 | **−8.90 mm** | +33.00 mm |
    | with plan 005's 30 mm flaps | 106.4 | **+0.07 mm** | +41.97 mm |

    +0.07 mm is not a margin. **The 1.5 in gear is not viable on any combination
    now on the table; the 3.0 in gear clears by 33 mm as built.** Moving the bay
    aft is not the answer either — it buys ~1.3 mm of CG for 14 mm of board
    length, which the earlier analysis already rejected as a bad trade.

- [x] **[OPEN — VERIFY] `serenity_assembly.py` still places the deleted parts.**
    **CLOSED 2026-12-14 (Theme N sweep, group A):** the trunnion is registered (`Nacelle_*_Trunnion`); the dead `nozzle_iris_stl()` helper that named the deleted 50 mm iris STLs is removed; the DS3225 bracket import stays gated off as history; the tilt sweep ran at 29 angles on 2026-12-13 (`nacelle64_assembly_check.py`).
    The nacelle sub-component rows and the spar-crank placement predate Rev S4;
    the trunnion is not yet registered in the assembly. Re-run the tilt sweep at
    −5/0/45/90/140° once it is.

##### 1.1.3.8 *Rev S4c — hinged ESC bays, access covers, 90° motor pattern*

**2026-09-06.** Owner direction settled two things Rev S4b had left open, and
both turned out to unlock work rather than merely constrain it. Geometry and
analysis by Claude (Claude Opus 5, Anthropic) under the author's direction, per
`AGENTS.md` §3.

- [x] **The ESC is a HINGED PAIR — 23 mm power + 10 mm signal, 33 mm folded.**
    The board could not narrow: 32 mm is the floor `isolation_envelope.py` sets
    from the ADM2582E creepage, and the annulus is ~7 mm deep. The hinge does not
    make the board smaller, it makes its **deviation from the arc** smaller,
    which is the dimension the pod was short of. Sagitta at R 33 goes 4.42 mm for
    one flat board to 2.07 (power) + 0.38 (signal).
- [x] **Both bays built and measured** — `tools/nacelle_esc_bay_fit.py`, which
    tests the OUTER CORNERS of each panel against the ray-cast skin rather than
    the panel centre. At a 4.0 mm stack: **62 × 33 mm, Z 74–134, 2046 mm² = 97 %
    of the as-built 32 × 66 board.** Hinge azimuths **69° / 249°**, seat radius
    30.2 (the sleeve-zone duct wall), fold 30.25° so the panels sit at 149.75°.
    The fold also softens the stack cliff a flat board had — 4.0 → 5.0 mm now
    costs 12 mm of length, not all of it.
- [x] **Bay azimuth is not free, and it pays for itself.** 105° and 285° are the
    pod's two deep lobes (annulus alive aft to Z 163 at 6.2–6.4 mm, against
    Z 135–147 elsewhere). Siting the bays over them puts each ESC directly above
    its own phase-lead crossing with **no circumferential run at all**, and keeps
    both clear of the nav cableway (az 0) and the trunnion and disconnect bay
    (az 180).
- [x] **`nacelle_esc_cover.scad` — NEW PART, four distinct instances.** Hollowing
    the pod is what created the annulus; it also sealed it, and a 33 mm folded
    board cannot be threaded into a sealed annulus. So each bay opens radially
    through the skin and a printed cover closes it flush. The shell is not
    axisymmetric, so port/stbd and bay A/bay B are four different shapes — they
    are not interchangeable and must not be mirrored in the slicer.
- [x] **The cover is built from the pod's own measurement.** Its outer face is
    the same ray-cast skin grid the pod's rebate is cut from
    (`nacelle_shell_grid.scad`, `nacelle_hollow_profile.scad`), so the two cannot
    disagree. Verified mesh-against-mesh: interference **0.008 mm³** on all four.
- [x] **Motor mount corrected 3 arms @ 120° → 4 arms @ 90°** in BOTH spiders, on
    owner direction. The Galaxy X5 takes four screws (REF-EDF-002); three holes
    at 120° cannot be made to coincide with four at 90°, and this was
    print-blocking. The 90° pattern is also strictly better for routing:
    285 − 105 = 180 = 2 × 90, so one set holds **both** deep lobes, which the
    120° set could not. Clocked **15/105/195/285**.

- [x] **`MOTOR_BOLT_R` MEASURED 2026-09-28 — 7.5 mm, true square (was 10.0 mm
    placeholder).** Photos of the physical Xfly Galaxy X5 EDF were reviewed
    (`docs/img/20260923_065833.jpg` center-boss/motor-mount, `_065933.jpg`
    rotor OD, `_065848.jpg` stator/duct with wiring); the analog Vernier scale
    in the photo itself was not trustworthy to read (oblique angle, not
    square to the camera), so all numeric readings below are the owner's own
    caliper reads, not photo estimates. Owner took two passes:
    - **First pass:** 14.65 mm diameter → `MOTOR_BOLT_R = 7.325 mm` (superseded).
    - **Re-measurement (final):** **15.0 mm** spanning screw-centre to
      diagonally-opposite screw-centre through the shaft boss (bolt-circle
      **diameter**), with the **4-hole pattern confirmed a true square** —
      not just visually, by caliper. `MOTOR_BOLT_R = 15.0 / 2 = 7.5 mm`, set
      in `edf_aft_spider_sleeve.scad`.
    - **Screw thread confirmed M2** (not the M3 previously assumed) off the
      same physical motor. Renamed `M3_INSERT_D`/`M3_INSERT_L` →
      `M2_INSERT_D`/`M2_INSERT_L`; `M2_INSERT_D` set to 3.0 mm using this
      repo's existing M2 heat-set precedent (`FP_INS_D` in
      `airframe/openscad/fuselage/bow_sensor_pod.scad:367`); `M2_INSERT_L`
      carried over unchanged at 6.0 mm from the old M3 value — plausible for
      a short M2 knurled insert but **not independently re-verified**.

    All motor-mount comment blocks (bench pre-assembly steps, pocket geometry,
    hardware BOM, post-print checks) updated from 3×M3/4×M3 to 4×M2 throughout
    `edf_aft_spider_sleeve.scad`, including a stale duplicate
    "PRINT-BLOCKING…THE MOTOR MOUNT INTERFACE IS WRONG" block that still
    described the already-fixed 3-arm/120° issue as open. Re-rendered after
    each value change (`openscad -o ... edf_aft_spider_sleeve.scad`): single
    manifold solid (Simple: yes), no CGAL errors throughout — the final 7.5 mm
    radius (inside the 8.0 mm `R_HUB` hub OD) still sits on continuous
    material because the hub ring (0–8 mm) and spider arm (7–26 mm) overlap
    at that azimuth, so the M2 insert pocket does not break out of the part.

    **2026-09-28 update — motor screw spec confirmed AND mounting method
    corrected: M2×12.5 mm flat-head (countersunk), no heat-set insert.**
    Owner read the screw spec directly off the physical motor's packed
    hardware, then measured the motor's own mounting flange: a 20 mm dia,
    3.5 mm thick flange carrying the four TAPPED M2 holes (the bolt circle
    already measured above), a second non-tapped 1.75 mm flange 6.5 mm
    further back, and 15 mm from the back of the tapped flange to the motor
    body. **This means the motor supplies its own female thread** — no
    heat-set insert is needed in this sleeve at all, which reverses the
    previous (wrong) assumption that the countersink belonged in the motor's
    tab. The countersink actually belongs in THIS sleeve.

    Reworked `edf_aft_spider_sleeve.scad` accordingly: the motor-mount holes
    are now a through clearance hole (`M2_CLEAR_D = 2.4 mm`, generic M2
    close-fit convention) spanning the full 8 mm spider-arm thickness, with a
    countersink (`M2_CSK_D = 4.0 mm` × `M2_CSK_DEPTH = 1.2 mm`, generic M2
    flat-head estimate — both flagged to verify against the actual screw SKU)
    cut into the arm's FORWARD face so the flat head seats flush there; the
    screw then threads directly into the motor's tapped flange beyond the
    sleeve's aft face. `M2_INSERT_D`/`M2_INSERT_L` and the blind-pocket
    geometry from the prior pass are removed — they described a fastening
    method that doesn't exist on this hardware. Stack check: 8 mm clearance
    plus up to 3.5 mm thread engagement in the motor's flange plus ~1 mm
    head recess totals 12.5 mm, matching the confirmed screw length —
    self-consistent.
    All affected comment blocks (bench pre-assembly steps, motor-mount
    header, hardware BOM, post-print checks) updated to match. Re-rendered:
    still a single manifold solid, no CGAL errors, at every stage of this
    rework.

    **2026-09-28 — access-direction flag RESOLVED, and the file's older
    "nozzle-end access" wording was simply wrong, not just stale.** Owner
    confirmed: forward/intake-face screwdriver access (as the corrected
    countersink geometry above requires) has always been the standing
    requirement — it's the only way to remove the rotor, which otherwise
    covers these screws, on any assembly stage. What that does NOT mean is
    that a technician reaches down the nacelle's OWN front air intake with
    everything installed: this EDF2 spider/motor/rotor sits buried behind
    EDF1 and the stator sleeve, so there is no in-situ path to it once the
    nacelle is assembled. Field service means pulling the 3× M3×20 SHCS
    retention screws and extracting the WHOLE aft spider sleeve out the
    nacelle's AFT (nozzle) end first — already the documented installation
    path in this file, just now explicitly tied to the reason it has to work
    that way. Once extracted, the sleeve is serviced at the bench, where its
    own forward/intake face is freely accessible. All affected comment
    blocks (bench pre-assembly, motor-mount header, nacelle installation
    sequence/retention summary, pocket-geometry comment) updated in
    `edf_aft_spider_sleeve.scad`. Re-rendered: still a single manifold solid.

    **Also captured this pass (informational, no geometry change):** the
    rotor's spinner/retainer screw — previously just "one longer spinner
    screw" in the REF-EDF-002 evidence note — is now specified as M1.5×11
    round-head, 1.5 mm Allen (hex) drive, owner-measured off the physical
    rotor. Also noted: the rotor is factory-balanced by drilling small holes
    in its face (visible in `docs/img/20260923_065933.jpg`), so it is not an
    azimuthally uniform disc — flagged in-file for any future rotor mass/CG
    or vibration work, no action needed now.
    The manufacturer datasheet (`docs/references/EDF Ducted Fan XFly Galaxy
    X5 XFLY-Model 50mm 12 blades + 6S Motor 3200KV - Xfly-Model.html`) was
    checked directly and confirms internal (bore) diameter = 50 mm (matches
    `EDF_BORE_R = 25.0 mm`, already correct in both sleeve files — no change
    needed) and motor shaft = 3 mm (matches `R_HUB_BORE = 2.0 mm`, 1 mm
    diametric clearance — also already correct); it publishes external
    diameter and bolt circle as "nc" (not confirmed by the manufacturer),
    which is why this was a physical-caliper blocker rather than a datasheet
    lookup in the first place.
- [x] **ESC bay thermal path — SIZED 2026-09-06, and the sealed bay is dead.**
    `tools/nacelle_esc_thermal.py`, built for this. Load case from
    Open-Secure-ESC's own copper sizing (6 × 1.75 W FETs + 6.67 W phase pours at
    2 oz + 4.55 W gap fill = **21.72 W at 50 A**, scaling as I²; **6.81 W at the
    28 A sustained hover** of `POWER_DISTRIBUTION.md`). FET data from the Toshiba
    datasheet itself, REF-SEMI-001.

    **The owner's proposal was right about the sink and it is not the problem.**
    The 11-vane stator sleeve has **188 cm² of wetted area** at a 71 m/s duct jet
    — `h` ≈ 197 W/m²·K, **0.27 K/W**. That is an excellent heat sink. What fails
    is the path to it:

    | path | R (K/W) | Tch at 28 A | at 50 A |
    |---|---:|---:|---:|
    | sealed bay, conduct through CF-PETG (k = 0.25) | 19.63 | 215 °C | 632 °C |
    | same path, 6061 aluminium + thermal pad | 1.86 | 94 °C | 246 °C |
    | **bleed air, 30 m/s through the bay** | **2.74** | **64 °C** | 148 °C |

    *(against a 125 °C design limit — declared judgement — on a 175 °C part)*

    **The 0.2 mm running fit between the sleeve OD and the pod bore is 5.33 K/W
    of still air on its own** — more than the pod wall, the sleeve wall and the
    stator sink combined even at a generous k = 1.2 W/m·K. It cannot be filled:
    the sleeve slides in and out on its keys, and a thermal pad across a sliding
    joint shears on every service. **Conduction to the stator is unavailable for
    a geometric reason, not a material one.**

- [x] **CORRECTION — the 0.25 W/m·K written here on 2026-09-06 was unsourced.**
    REF-MAT-002 is a mechanical-properties paper and publishes no thermal
    conductivity; nothing else in this repository does either. The figure was an
    estimate stated as though established. Retracted and recorded as
    **REF-MAT-004**, which is an entry documenting an *absence*. The analysis
    above does not depend on it: `nacelle_esc_thermal.py` **sweeps** k from 0.15
    to 1.20 W/m·K and the conduction path fails at every point (28.98 → 8.52 K/W
    against a ~4.6 K/W budget), so the decision is insensitive to the missing
    datum.

- [x] **Cooling ports built (Rev S4d).** 4 × Ø5.5 mm teardrop holes per bay at
    Z 76/80/84/88 — the only stations where the POD's own bore is the flow
    boundary, since aft of Z 90 the sleeves line the duct and a hole there would
    open into the sleeve clearance rather than the airflow. Teardrop rather than
    round because the axis is radial, i.e. a horizontal hole in the print.
    Mass-neutral (−0.08 g).

- [x] **DIRECTION CORRECTED the same day — the circuit is ASPIRATED, and the
    first version of it flowed backwards.** Owner's proposal: take the air from
    an external skin inlet and discharge it into the aft fan's low-pressure zone,
    rather than bleeding the duct and venting to the skin. Worked under
    `/aeronautical-engineering`; the station analysis is in
    `tools/nacelle_esc_thermal.py`.

    **The duct has no pressure source in it.** For a constant-area duct
    discharging as a free jet in hover, the exit is AT ambient and the inlet is a
    full dynamic head below it, so the fans' rise exactly restores the inlet
    depression and every station is at or below ambient:

    | station | | gauge |
    |---|---|---:|
    | 1 | duct inlet, pre-forward-fan | −5562 Pa |
    | 2 | **inter-stage = aft-fan inlet** | **−2781 Pa** |
    | 3 | nozzle exit (free jet) | +0 Pa |

    The original sizing used **thrust ÷ duct area as a static pressure**, which
    is wrong twice over: it has the sign inverted, and it conflates the fan's
    pressure share with inlet-lip suction — a 50/50 split here, 10.9 N each of
    21.8 N (`references/propulsion.md` §3) — so it also overstates the fan rise
    by ~2×. **The hardware is unchanged; only the arrows were wrong.**

    | | flow | thrust cost |
    |---|---:|---:|
    | discard: duct → bay → skin | **cannot flow** (duct is below ambient) | 3.95 % if forced |
    | **aspirate: skin → bay → duct** | **4.53 g/s, 28.0 m/s over the board** | **0.99 %** |

    The aspirated air is INGESTED and then pumped by the aft fan, so it leaves
    with the jet and carries its own momentum out; all it misses is the forward
    fan's work. Discarded air had already been worked on and was then thrown
    away — twice the cost, for a circuit that could not flow. It also scales the
    right way: the driving depression goes as Ve², so cooling arrives with the
    power that needs it (2781 Pa / 28.0 m/s at full throttle, 1390 Pa / 19.8 m/s
    at half).

- [x] **[OPEN — NEW, and it is a safety item] The bay is now an unfiltered path
    from outside air INTO the EDF2 rotor.** That is the price of aspirating
    rather than bleeding, and it did not exist in the discard circuit. The cover
    louvres are the only screen: `ESC_LOUVRE_W` = 1.2 mm is now a **FOD
    criterion**, not merely a printability one, and anything passing a 1.2 mm
    slot reaches the fan. Needs a decision on whether 1.2 mm is acceptable
    unscreened, plus a drain provision — the same path admits water.
    **CLOSED 2026-12-19 (owner decision):** keep the 1.2 mm louvre slots and add a fine mesh screen behind them
    for debris; no drain, because the nacelle rotates through -5 to 140 deg and has no fixed low point. Mesh part,
    thickness and its flow penalty are to be set when the ESC covers are next regenerated (NAC-64-ESC-BAYS).

- [x] **Material substitution evaluated and REJECTED for the stator sleeve.**
    6061 in place of CF-PETG takes it 31.0 g → 79.6 g, **+97.3 g the pair**, and
    still does not carry 50 A (246 °C). It also cannot be printed on this
    project's equipment — 11 twisted vanes in aluminium is 5-axis machining or
    DMLS. The sleeve stays CF-PETG.

- [ ] **[OPEN — the flow, not the geometry] Bay velocity is not verified.** The
    28.0 m/s follows from an **ASSUMED** circuit loss coefficient K = 3 (one
    velocity head each for inlet, bay and discharge). That, and the 0.35 factor
    by which `nacelle_esc_thermal.py` scales the board's natural-convection
    resistance for forced flow, are the two weakest numbers in the analysis.
    Needs CFD or a bench flow test.
- [x] **[OPEN] 50 A sustained is not survivable on any path evaluated.** All
    **CLOSED 2026-12-14 (Theme N sweep, group B):** superseded: the 50 A board is replaced by the 70 A Open-Secure-ESC (OD-3, 2026-11-12); its thermal qualification is NAC-64-ESC70-QUAL.
    three options exceed 125 °C at 50 A. Bleed air reaches **≈ 45 A continuous**
    at the limit, against a 28 A hover and a 50 A board rating. Two omissions
    make even that optimistic: switching loss is not in the 21.72 W (those are
    conduction figures), and `RDS(on)` roughly doubles by 125 °C — a feedback the
    steady-state model does not carry. **Establish the real sustained current
    before treating 45 A as headroom.**
- [x] **[CLOSED 2026-11-07 — duplicate, superseded by measurement] The 4 × 10 AWG route now EXISTS but is not drawn.** No route exists from the
    spar-bore mouth; the open requirement is the WA-R10 entry in §1.1.3.7 (with NAC-64-ASM-03), which
    carries the work. Kept closed here so WA-R10 is counted once.
    Hollowing gave the bundle its annulus and the bays merge into it by design,
    so the blocker recorded at Rev S4 is lifted. What remains is to route and
    strain-relieve it from the disconnect bay to each ESC, which needs the
    conductor OD that `WING_ATTACH_INTERFACE.md` OI-1 still does not record.
- [x] **[OPEN] Window structural allowance.** Two 62 × 35 mm windows 180° apart
    **CLOSED 2026-12-14 (Theme N sweep, group A; ENGINEERING REVIEW REQUIRED):** computed on the published 64 mm stbd pod (G1 bays; the 62 x 35 mm two-window layout is superseded), sections rasterised at 0.1 mm, covers off (open) and on (doubler). I_min open / covered: 0.98e6 / 1.32e6 mm4 at Z 70, 1.35e6 / 1.64e6 at Z 115, 1.03e6 / 1.53e6 at Z 130 (windows cost 18-33 %). Bending from the roll-up masses about the pivot at an ASSUMED ultimate n = 5.7 (14 CFR 23 normal-category limit 3.8 x FoS 1.5, self-adopted; Part 107 sets no structural basis): M <= 0.65 N.m (5.7 lbf.in), plus the 0.39 N.m ultimate gyroscopic moment of NAC-64-TILT-01, gives <= 0.05 MPa (7 psi). Torsion, the open-window case: both stages' reaction 0.47 N.m x 1.5 as an open section (b 250 mm, t 3 mm ASSUMED) gives ~0.95 MPa (138 psi). Allowable: PA CF 84 MPa XY tensile (datasheet; Z and shear requires_verification). Margins are two orders of magnitude; the windows do not govern. Script in the sweep commit message; re-run if the bays move.
    in the pod's principal bending section, closed by bolted covers acting as
    doublers. Section modulus with and without the windows is not yet computed.

##### 1.1.3.4 *Nacelle Intake*

- [x] **Trim the intake bell to the canonical leading nacelle dome** *(done
    2026-07-04)* — the additive `inlet_bell` protruded well past the slender
    canonical dome (bell outer r ≈ 30.5 mm at Z=0 vs the ogive nose r ≈ 21 mm at
    the tip). Because the imported nacelle shell is a SOLID body (54 % bbox fill,
    airflow carved by subtraction), it was replaced with a SUBTRACTIVE cosine
    `inlet_bellmouth()` carved into the dome: r_cut(z) flares from 25 mm (aft) to
    28 mm (front) and, since it decreases monotonically in z while the dome radius
    increases, crosses the dome exactly once — so the nose forward of that crossover
    (the thin tip, thinner than the 50 mm EDF anyway) is removed and the LEADING
    EDGE = the canonical dome ∩ cosine intake, exactly as specified. Re-rendered +
    baked both nacelles; the trimmed nose shifted the baked Y extent by ≈5.8 mm
    (Port −64→−58.2, Stbd −70→−64.2 — CLAUDE.md extent tables updated). Both
    watertight. **VERIFY the exact crossover station in FreeCAD** against the
    canonical mold line.

##### 1.1.3.5 *Nacelle Lighting*

- [x] **Move the port (red) / stbd (green) nav lights INWARD→OUTWARD face** *(done
    2026-07-04)* — a red (port) / green (starboard) position light must radiate to
    its own side [REF-FAA-003 §91.209(a)]; on the inboard face the pylon/fuselage
    occludes the required outboard arc. Added `nav_light_pocket()` — a flush
    WS2812C-2020 recess cut INTO the OUTBOARD nacelle face (interior modification,
    does not protrude) + a short through-wall wire bore. Header/usage comments and
    REF-FAA-003's citation index updated. Both nacelles re-rendered + baked,
    watertight. `NAV_LIGHT_Z = 70 mm` is a VERIFY/fine-tune-in-FreeCAD station.
- [x] **Route nav-light wires through an internal cableway (not protruding)** *(done
    2026-07-04)* — removed the old EXTERNAL protruding D-section `nav_wire_conduit`;
    added `nav_wire_channel()`, an INTERNAL rib bonded to the inside of the outboard
    skin with an OPEN snap-in U-groove (no trapped/enclosed void — prints cleanly and
    is field-serviceable), running from the emitter down to the existing
    `harness_exit_port()` where the wire joins the ESC/harness bundle to the pylon
    (reuses the EDF cableway). Never breaks the exterior mold line.
- [x] **Remove the exhaust WS2812B LED rings + harnesses from the design completely**
    *(done 2026-07-04)* — all 3 (2 nacelle + 1 rear) removed across every ACTIVE
    file: `current-specification/bom_revS.csv`, `README.md`, `docs/POWER_DISTRIBUTION.md`
    (5 V subtotal 13 650→13 410 mA nom / 27 310→26 710 peak; load-shed table
    renumbered), `serenity-rev-r.jsx`, the placeholder generator + assembly + the
    `WS2812B_ring_50mm.stl` asset (deleted), both blender generators, `PROJECT_INDEX.md`,
    `components_overview.svg`, `deferred/aft-edf/README.md`, and the TODO BOM/build
    rows above. Historical revision snapshots (`bom_revP/Q/R.json`, `REVN_BUILD_GUIDE`)
    left intact per the revision-snapshot policy. The WS2812C nav lights (distinct
    part) are retained.

##### 1.1.3.6 *Tilt-Angle Feedback — Hall Sensor at the Wing/Nacelle Joint*

Closes the tilt-servo loop on the **true nacelle angle** (output side) so it is
independent of tilt-spar torsional wind-up (docs/TILT_SPAR_ANALYSIS.md §1, §3.5).
Off-axis topology (the spar is a through-shaft — no free end): a Ø22 diametric
ring magnet on the rotating nacelle hub read by an off-axis IC (**Magntek MT6701**,
I²C; **MA732**/SPI fallback) on the fixed wing-tip pad. Avionics/firmware side is
tracked in `avionics/WBS.md` §1.9.1 and `avionics/emi-hardening/WBS.md` §1.4.6.

- [x] **Wingtip bearing downsized F688ZZ → MF128ZZ** *(Rev R2d, 2026-07-19)* — the
    Ø16 F688ZZ seat radius (7.975 mm) exceeded the S1223 tip half-thickness
    (7.80 mm) and cut ~0.21 mm through **both** airfoil skins. `TIP_BRG_*` now
    MF128ZZ (Ø12, flange Ø13.5): seat clears with **+1.79 mm** margin (echo-verified).
    Reaction ≈19 N (dyn) ≪ MF128 capacity. Root bearing stays F688ZZ. BOM split.
- [x] **Wing (fixed sensor) mount modeled + relocated** *(Rev R2d)* — added
    `wing_tip_hall_sensor_pocket()` (MT6701 9×7 PCB recess + 2× M2 non-ferrous
    pilots) with the IC **relocated to HALL_SENS_R = 12 mm** (chordwise-aft, clear
    of the Ø13.5 flange keep-out — the initial R = 6 mm pocket collided with the
    bearing seat/flange). Pad OD 26→**36** to host it. Echo: clears flange 0.75 mm,
    3.79 mm under top skin. Plus `hall_sensor_cableway()` (Ø3.5 I²C conduit at
    0.30c, forward of the EDF double-D; fixed lead — no slip ring). Wired into
    `wing_one_side()`; compiles clean.
- [x] **EDF double-D drilled through the root tenon** *(Rev R2d)* — `cableway_bore()`
    root end extended Z −1 → −13 so the Ø7 EDF feeds pass through the
    `fuselage_root_tab` (was dead-ended 1 mm in). Soundness echo-verified: bores
    groove only the tenon crown; solid **15.4 mm lower spine** retained.
- [x] **Nacelle (rotating magnet) hub modeled** *(Rev R2d)* — `nacelle_hall_ring_hub()`
    (non-ferrous CF-PETG carrier, OD 24 for the Ø22 ring — Rev R2e ring downsize, keyed
    to the spar, ring ID ≥1 mm off the ferrous spar) in `_export_pivot_slab.scad`
    (dev sandbox).
- [x] **Tilt-encoder sensor SELECTED (AKM AK7455) + ENC-NACELLE-1 KiCad rebuilt**
    *(Rev S, 2026-07-19; drafted by Claude Opus 4.8)* — `avionics/kicad/ENC-NACELLE-1.md`
    and `.kicad_sch` were the Rev Q **AS5600 on-axis** design (magnet on a shaft tip,
    15×15 mm, JST-GH), invalid under the through-shaft spar. Datasheet-driven sensor
    down-select (user-supplied datasheets): **MT6701 REJECTED** — its datasheet (Rev 1.9
    §6) confirms **on-axis only** (Ø6 mm cyl magnet, off-axis misalignment ≤ 0.3 mm), so
    it cannot read the off-axis ring at R ≈ 11 mm — the same failure as the AS5600;
    **AS5200L** (on-axis I²C) likewise rejected. **SELECTED = AKM AK7455**
    (REF-SENSOR-008): datasheet 200800064-E-00 explicitly supports the **Off-Axis
    (side-of-shaft)** configuration and adds **anomaly-magnetic-field detection + dynamic
    error reduction + EEPROM INL calibration** — purpose-built for the ferromagnetic
    (4130/17-4) through-shaft. Both KiCad files rebuilt around the AK7455
    (`SKIPPER-TILT-ENC-PCB`, **QFN24 4×4**, **SPI** 4-wire + ERROR on a **7-wire** direct-
    solder pigtail; both nacelles share the SPI bus via separate **CSN** → the I²C
    fixed-address problem is gone). Pinout **verified** vs the datasheet (TEST2→VSS,
    TEST1 open, NC pins + back-tab/EP open); `kicad-cli` (9.0.2) ERC **0 errors**.
    `bom_revS.csv` (`SKIPPER-TILT-ENC-PCB` + `HALL-RING-MAG`) and `REFERENCES.md`
    (REF-SENSOR-008 + pending row) updated. (A KiCad symbol Y-inversion wiring bug —
    library Y-up vs sheet Y-down — was found and fixed during the rebuild.)
- [ ] **[OPEN — cross-subsystem, rescoped 2026-07-26] `Pilot.md` §13 / `Pilot.kicad_sch` still
    have a `J_ENC` connector row (SM04B-GHS-TB, `ENC_SDA`/`ENC_SCL`, "AS5600 nacelle tilt angle
    encoder (I2C)")** — this is now **obsolete, not merely stale**: the architecture moved to
    AK7455 read locally in-nacelle by a `CAN-PERIPH-GW-1` trust-module gateway (own
    MSPM0G3507, SPI 4-wire + ERROR direct to the gateway MCU), published as a signed message on
    isolated CAN-FD + isolated RS-485. River (primary) and Simon (failover) subscribe to the
    bus message rather than Pilot owning a dedicated I²C/SPI bus to each nacelle. **Action:**
    remove the `J_ENC` connector + `ENC_SDA`/`ENC_SCL` net from `Pilot.kicad_sch` and the §13
    table row (not a SPI reconciliation — the connector's function no longer belongs on Pilot at
    all). See `avionics/WBS.md` §1.9.1/§1.9.2 and
    `avionics/kicad/CAN-PERIPH-GW-1/CAN-PERIPH-GW-1.md` deployment mode 1.
- [x] **[CLOSED 2026-09-15 — done by SPAR-20-5, 2026-08-29] Resize the wing sensor pocket for the AK7455 QFN24 4×4**
    — pocket is now AK7455 QFN24 4×4 on a 10 × 8 board with a Ø6.5 SPI conduit at
    station 44.5 (`wings_s1223_revo.scad` L406); the remaining `MT6701` mentions in
    that file are historical rejection notes, not live geometry. Original text:
    (was sized for the MT6701 3×3) and route the **7-wire SPI** pigtail — update the
    `HALL_*` block + comments in `wings_s1223_revo.scad` (they still name MT6701) and
    `_export_pivot_slab.scad`, then re-bake.
- [x] **VERIFY `INBOARD_FACE_X` sign** in `_export_pivot_slab.scad` (which X face
    of the port nacelle is the wing side). *(CLOSED 2026-09-15 as MOOT — the pivot
    slab was a sandbox preview of the skewered Rev R2 joint; the Rev S4 trunnion
    (`nacelle_trunnion.scad`, §1.1.3.7) replaced it and carries its own wing-side
    datum via `WING_ATTACH_INTERFACE.md` §4.)*
- [x] **Migrate `nacelle_hall_ring_hub()` into `nacelle_pod_50mm_tandem.scad`** with
    the keyed spar hub (retire the sandbox preview); re-bake port/stbd shells.
    *(CLOSED 2026-09-15 as SUPERSEDED — the keyed spar hub was deleted with the
    skewer at Rev S4; the diametric ring magnet now lives in `nacelle_trunnion.scad`
    (WA-R9), which is baked and validated. `nacelle_hall_ring_hub()` survives only
    in the retired `_export_pivot_slab.scad` sandbox.)*
- [ ] **AK7455 off-axis bench validation** — confirm the ring presents **10–70 mT** at
    the IC (magnetisation diametric vs radial + gap/offset), run the **EEPROM INL
    calibration** over −5..90° (AKM app support; monotonic angle), set the sense plane
    (`R_FIELDSEL`), and confirm the **ERROR** pin drive (push-pull vs open-drain, add a
    node pull-up if open-drain). REFERENCES.md REF-SENSOR-008 / TODO §0.8; EMI WBS §1.4.6.


---
