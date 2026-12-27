# Serenity UAV — 64 mm Nacelle (NAC-64-SERVO-01) Work Breakdown Structure (Detail)

**Author:** Steve Griffing, PE(CSE), CISSP-ISSEP, CPP
**License:** CC BY-SA 4.0 — creativecommons.org/licenses/by-sa/4.0 (SPDX-License-Identifier: CC-BY-SA-4.0)
**Current design revision:** Rev U (2026-11-03, see `docs/WBS.md` §6.5 for changelog)

> **Split detail file of [`airframe/wings-nacelles/WBS.md`](../WBS.md)** (split 2026-12-15,
> owner-approved, Theme N lessons learned action A5). It holds the NAC-64-SERVO-01 item of §1.1.4, the Theme N 64 mm nacelle record.
> Item IDs and text moved unchanged; the parent file's split index lists which IDs live here.
> Governed by `airframe/AGENTS.md`; federation rules in `docs/WBS_FEDERATION.md`.

---

## §1.1.4 — Tilt-Spar Migration: 64 mm nacelle (NAC-64-SERVO-01)

The section preamble (owning plan, frozen values) stays in [`../tilt-spar/WBS.md`](../tilt-spar/WBS.md).

- [x] **NAC-64-FDM-SKIN — pods re-shelled to the 0.060 in FDM skin.** DONE 2026-12-19 (owner: "Apply the
    0.060\" skin + foam rule to the nacelles and wings"; "Foam it, keep service paths open"). Foam 123.2 cm³,
    3.95 g per pod, service paths foam-free behind 0.071 in dams. **ASSUMED: the four feed galleries** (no
    drawing fixes them). Skin 99.4 % at or above 0.057 in, thinnest 0.034 in; BOM `PRINT-NAC64-POD` 332.6 → 322.7 g. Open: NAC-64-ASM-POD-MANIFOLD. Record: plan 2026-12-19-001 FDM-U2.
    - [ ] **NAC-64-FDM-SKIN-THIN** — measure true normal skin at the 473 samples under 0.057 in and thicken any real shortfall; then draw the four feed galleries (per NAC-64-ESC-A-FEED).
    - [ ] **NAC-64-ESC-A-FEED** — ESC A's 10 AWG jumpers have no legal path (logic-bay fit, 2026-12-20); C1 does not fit. **Owner chose Q6 2026-12-21** ([Brief Q](../../../docs/THEME_N_DECISION_BRIEFS.md); Q4e dropped: vane at az 268 hits the servo pocket): thin-wall ETFE GS22759-34-10 jumpers from the disconnect bay. 2026-12-26: a real #6 ring lug does not fit the bay as built (tools/nacelle64_jumper_takeoff.py: Panduit P10-6R-L rings overlap 0.015 in on the 7.5 mm pitch; barrels end 0.62 in out of the pocket). **Owner chose 2026-12-26: lengthen the pocket forward.** Done: pocket front Z 28 (ESC_DISC_FWD_Z, studs unchanged, floor 0.120 in to the duct), Molex 19069-0023 lugs straight forward (drawing UNVERIFIED), jumpers out the pocket front wall (--build); exact mesh all pass (skin min +0.006 in, bends 0.42-0.51 in from the barrel vs 0.41 rule), etfe_jumper_channels() cut, pods re-baked, BOM WIRE-10AWG-ETFE-JMP + TERM-RING-6-10AWG-JMP. Cost +51 g per nacelle (wire 31, lugs 8, channel dams 12): heaviest-payload T/W 1.204 -> 1.187, below the 1.20 floor. 2026-12-26/27 (owner): printed density fixed to PA12-CF 1.08 g/cc (heaviest T/W 1.203); jumpers moved the nacelle CG 0.10 in forward, so the pivot was shifted onto it (PIVOT_Z_64_F1 104.55 mm, residual +0.06 mm; nav lead re-fitted, lune leads re-planned, all 64 mm parts re-baked) and the ledger places each nacelle at its measured hover CG (hover window test passes). 2026-12-27 checks found three gaps; owner chose 'apply all three' the same day. Done: (1) BOM TERM-RING-6-10AWG-FEED, 8 Molex 19069-0023 feed lugs (0.282 in wide clears the 7.5 mm pitch by 0.013 in; Panduit overlaps). (2) Nothing covered the pocket at any tilt, so the WING_ATTACH_INTERFACE sec. 4.4 'wing tip face is the cover' rule does not hold at 64 mm. New 0.060 in cover PRINT-NAC64-DISC-COVER (tools/nacelle64_disc_cover.py, 0.107 oz): it follows the skin with faired humps over the studs, which stand proud of it at the outboard aft studs. 0.020 in ASSUMED air gap to the stack; held by two #2-56 screws in disc_cover_bosses(). Swept clear in the assembly check. (3) od17_passage_keepout(): OD-17 min skin 0.064 in on all four wires (was 0.030 in). The CG moved 0.32 mm forward, so the pivot followed it to PIVOT_Z_64_F1 104.25 (residual -0.20 mm). Nav route, lune leads and the full assembly check pass. Heaviest T/W 1.199, two cells + payload 1.196 (owner accepted under 1.20 until the hull skin saving). Open: Molex drawing and lug thickness UNVERIFIED; cover-to-stud gap and CF conductivity ASSUMED; signal-lead throat through the passage not re-measured; gear LG-32.

- [ ] **NAC-64-SERVO-01 — radial nacelle scale-up for QX-Motor 64 mm tandem EDFs.**
    Owner decision, 2026-10-01: scale the nacelle cross-section radially relative
    to the unchanged aircraft, preserving the QMx canonical nacelle silhouette
    as closely as the larger propulsion envelope permits; do not uniformly
    scale the aircraft or nacelle length. Use a 64 mm thrust-tube flow diameter,
    two QX-Motor 64 mm EDFs in tandem with an interstage stator, and QF2822 spider
    mounts with four M3 holes on a 16 mm bolt circle. Retain the current axial
    length only if the measured EDF, motor-projection, stator, mount, and nozzle
    stack fits within it; otherwise stop for an explicit length/silhouette
    adjudication before geometry changes. The 41.53 mm EDF drawing dimension is
    provisional until its datums are confirmed against the physical assembly.
    QMx *Official Serenity Blueprints Reference Pack* (REFERENCES.md REF-CAD-003)
    governs exterior proportions; the existing repaired nacelle STL is a build
    reference, not authority for the enlarged exterior. Implement alongside
    `docs/plans/2026-09-28-001-feat-nacelle-nozzle-servo-drive-plan.md`, which is
    active work, not deferred to Phase 11b. Scope includes the servo-driven
    variable nozzle, 64 mm EDF/stator packaging, ESC and Flight Engineer PDB
    redesign for four 57 A candidate operating points, wiring/connectors/fusing,
    mass/CG and pivot re-derivation, aerodynamic and structural verification,
    BOM/reference updates, and bench acceptance. QX figures remain candidate
    inputs pending primary-source cataloguing and measurement; do not treat the
    60 A ESC recommendation or assumed 80 A ESC as a final selection.
    **Owner clarification — 2026-10-01:** retain the 50 mm nacelle's printed
    thrust-tube architecture, scaled to a nominal 64 mm flow diameter. Discard
    the supplied QX EDF thrust tube/shroud; the nacelle tube is the rotor's flow
    boundary. Keep the interstage stator sleeve and aft EDF spider sleeve as
    separate removable service parts, with the aft sleeve retaining the stator
    and carrying the aft QF2822 motor mount. Change that mount to four M3 holes
    on the motor drawing's 16 mm bolt circle. The external-shroud packaging
    alternative is rejected because it is not part of the selected airflow or
    service architecture. Measure the bare rotor running envelope, rotor-to-
    motor axial datum, and complete installed stack before accepting fit or
    releasing flight geometry; the nominal 64 mm flow diameter is not a rotor
    clearance measurement. Preserve the nacelle axial stations and length
    unless the owner separately adjudicates a failed measured fit.
    - [ ] **NAC-64-FIT-01 — U9 axial-fit gate FAILS on drawing values (2026-10-03,
        Claude Opus 5.5).** `tools/nacelle_axial_fit.py` reads the stations from
        the pod SCAD and lays two QF2822 stages from EDF1_Z_ENTRY 1.08 in (27.5 mm)
        to NOZZLE_RING_Z 6.55 in (166.25 mm). The QF2822 body is 2.28 in (58.0 mm)
        to its mount face (8-4.jpg) against about 1.06 in (27 mm) for the 50 mm
        stack's 2627 motor, and it hangs aft of the mount. Margin is −0.30 in
        (−7.7 mm) in the most favourable reading (stator front plate as the
        mount, rotor hub = 10.7 mm shaft protrusion) and −1.35 in (−34.2 mm)
        with the current separate 8 mm spiders. **STOP per plan Goal Capsule /
        R11:** no 64 mm geometry (U3 resize, U4, U11) is released until the owner
        adjudicates length, motor, or nozzle architecture. Dimensions stay
        VERIFY until a physical unit is measured (U9 step 3).
        **Owner adjudication — 2026-10-03 (Stab-Rabbit-coding):** stator-as-mount
        plus a shorter intake. Each stage's stator front plate is the QF2822 mount
        (no separate spider), and the intake bell is trimmed 0.31 in (8.0 mm), so
        EDF1_Z_ENTRY becomes 0.77 in (19.5 mm). The gate (ADOPTED case) passes by
        +0.01 in (+0.3 mm). That margin is too thin to release on drawing
        values; NAC-64-FIT-02 must confirm it.
    - [ ] **NAC-64-FIT-02 — measure a physical QF2822 and rotor.** Record rear-cap
        to mount-face length, shaft protrusion, rotor hub axial length and the
        bolt-circle datum; re-run `tools/nacelle_axial_fit.py` with the measured
        values before any adjudication is finalised.
    - [x] **NAC-64-GEOM-01 — motor mounts — BUILT 2026-10-04 (Claude Opus 5.5).**
        `edf_motor_mount_64mm.scad`. Owner 2026-10-03: stage 1 is ONE PIECE with
        the thrust tube (pod `edf1_nacelle_spider()` hook): QF2822 plate at
        Z 42.2 (4 x M3 CSK on Ø16, front-access), 11 free-vortex cambered vanes
        (Euler first pass, 12.0 deg at r_m — CFD/bench to confirm), hollow lead
        vane at the ESC-1 bay azimuth + Ø5 cavity conduit to the bay. Rotor 1
        services through the intake, motor 1 out AFT (can + removal path vs pod
        0 mm3). Stage 2 is the rear-removable cartridge (Z 103.7–187.86, 57.7 g)
        with its own lead vane and an axial lead-escape slot at the ESC-2 bay.
        Sleeve-zone start moved 42.2 -> 103.7; 50 mm lead-exit slot and
        retention bosses deleted at 64 mm. Rotating assembly 926 -> 900 g; CG
        111.25 vs PIVOT_Z 109.7 — RE-CONVERGE after nozzle + servo (NAC-64-PIVOT-RC).
        - [x] **NAC-64-PIVOT-RC — CLOSED 2026-11-21 (S3, Claude Opus 5.5).** PIVOT_Z is now
            single-sourced as `PIVOT_Z_64` in `nacelle_64_scale.scad` (it was re-typed 109.7 in six
            files) and iterated to the measured CG of the x1.06 pod with the KST X06 nozzle drive:
            **4.68 in (118.9 mm)**, residual +0.06 mm stbd / -0.02 mm port (gate 0.25 mm; S3 exit
            1.0 mm).  Rotating assembly 2.453 lbm (1,112.5 g) per nacelle.  The first pass (120.2)
            was on a render that had lost the stage-1 stator (inside-out vanes, see
            NAC-64-VANE-WIND); re-converged after the fix.  Re-converge again after D-SV-1 (S5).
        - [ ] **NAC-64-VANE-CFD** — confirm the 12 deg stator inlet angle (measured
            loaded rpm / swirl survey), both stages.
        - [ ] **NAC-64-LEAD-FOAM** — pour-foam plan must keep the stage-1 lead conduit open.
    - [x] **NAC-64-NOZ-01 — 64 mm iris nozzle (plan U11) — GEOMETRY BUILT 2026-10-04.**
        **CLOSED 2026-12-19 (Theme N triage):** the "OPEN:" list is empty. The F1 iris was rebuilt in S5 (closed 2026-12-12); the remaining nozzle points are NAC-64-NOZ-TABBOSS, NAC-64-SERVO-HOLD, NAC-64-NOZ-LIFE, NAC-64-NOZ-WEARTEST, NAC-64-NOZ-FATIGUE and NAC-64-CANON-01.c.
        `nacelle_nozzle_iris_64mm.scad` (radial-literal override; exit 24.0 / 33.6 mm;
        closed flap angle 16.96 deg; all 4 print parts watertight single bodies).
    - [ ] **★ NAC-64-PETAL-FUSE — owner rule 2026-10-19: "if the petals of the
        nacelles hit and break, they don't break the entire nacelle or wing with
        them."** The nozzle flaps are already the sacrificial level 2a in a crash
        (`docs/LANDING_GEAR_ANALYSIS.md` §6; the hover nozzle tips sit only 13.7 mm
        above the ground on the 3.0 in gear). Each flap root shall carry a
        frangible link — a printed or nylon shear pin in place of the PIN-3X18
        stainless hinge dowel, or a notched root section — whose breaking force
        F_b satisfies N_flaps × F_b × (tip-to-trunnion arm, ≈ 143.7 mm in hover)
        ≤ (capacity of the unison ring / nozzle housing / pod shell / trunnion +
        6804 bearings / wing spar stub) ÷ 1.25, with N_flaps = the number that can
        touch at once. Size it with the 64 mm iris (plan 2026-09-28-001 U11) and
        gate it the way `tools/lg_thigh_variants.py` gates the gear hierarchy.
        Replace `PIN-3X18` in the BOM when the fuse is chosen.
    - [ ] **NAC-64-SERVO-01 — nozzle servo drive.**  **D-SV-1 DECIDED 2026-11-21 (owner): KST CM07**
        (0.807 x 0.295 x 0.748 in (20.5 x 7.5 x 19 mm), plastic case, 25.0 ozf.in stall at 6.0 V),
        replacing the KST X06.  BOM, REFERENCES and the servo table move to it in the nozzle-servo
        plan's U1/U2 (S5.0/S5.1); pocket integration: `docs/THEME_N_DECISION_BRIEFS.md` brief E;
        rail voltage D-SV-2: brief D.
        - [ ] **NAC-64-SERVO-HOLD — the servo cannot hold the nozzle closed (2026-11-21, load study
            `docs/NOZZLE_64MM_LOAD_STUDY.md` rev 3).** Full-throttle gas load at the ring ear, closed
            at the flow-surface 75 % exit: 0.88-1.72 lbf (3.9-7.6 N) by fan model (design 7.6 N;
            hold 2.0 + 7.6 = 9.6 N, x 1.5 = 14.5 N).  By virtual work the adopted drive gives
            87-125 N per N.m (not the generator's worst-cosine 50.4): the CM07 closes on 6 V stall
            with x 1.45 over the 1.5 factor but holds closed continuously at only x 0.38.  At today's
            hinge station (brief F moves it to the canonical root).  Recommended: the L1 near-toggle linkage
            (NAC-64-SERVO-L1), continuous x 1.96 closed and x 1.94 open, 6.0 V rail.
            **2026-12-14 F1 re-check (load study section 9):** through the adopted F1-B drive the
            continuous closed hold is x 1.48 over the 1.5 factor on the 1-D design load (9.5 N gas at
            the ear) and **x 0.96 with the section 8 CFD ratio 1.65**; closed exit 75.1 % confirmed.
            The section 8 CFD ran on a mis-angled profile (69.5 % exit). **Three-mesh study on the
            corrected profile (section 10): ratio 1.51 (spread 0.43 %), so the CFD-corrected
            continuous hold is x 1.04 -- passes by 4 %, holds only to ring 0.25 deg, friction not
            included.** Fail-open net at the open stop 0.21 N (spring 2.0 N less 1.79 N suction),
            before friction: carry both into the U8 spring and friction measurement.
            - [x] **NAC-64-SERVO-L1 — SUPERSEDED 2026-11-22 by NAC-64-SERVO-F1B (F1 adopted; L1 was
                computed at the old hinge station).**
                `tools/nozzle64_linkage_ma.py`: horn 4.0 mm kept, re-indexed to -82 deg at closed;
                link 39.1 mm (was 35.5); bellcrank input arm 5.0 mm (was 4.49) at +35 deg on the
                bellcrank; servo sweep 109 deg of 120.  Continuous margin x 1.96 closed / x 1.94
                open, 6 V stall x 2.02 everywhere, 11 deg from dead centre; fail-open kept by the
                KTD3 open cup (L1 is not a latch: never over-centre, push-only).  No closed-position
                latch is permitted (owner 2026-11-21: it would contradict the fail-open
                requirement); fallback if L1 fails its checks: the next search candidate, then a
                larger servo.  Before adoption: parameterise the generator (horn index, input-arm
                phase), re-run its clearance and transmission checks, the shroud crest
                (`dorsal_shroud_resize_64.py --eval-only`), the OpenSCAD pod clearance, and pin
                bearing at the 19.5 N link force; firmware dwell limit at mid-stroke (short-time).
            - [x] **NAC-64-SERVO-VW — replace the generator's worst-cosine force chain.**
                **CLOSED 2026-12-14 (Theme N sweep, group A):** `nozzle_servo_linkage_64.py` now takes the ear force by virtual work along the stroke (MA 87-124 N/N.m, matching `nozzle64_linkage_ma.py` 87-125) and holds on the CM07 continuous 0.45 kgf.cm instead of 50 % of stall: stall 15.3 N, continuous hold 3.8 N at the ear (L1/F0 drive). Generated params unchanged. The built F1-B drive already used this method (`nozzle64_f1_drive.py`).
                `tools/nozzle_servo_linkage_64.py` multiplies each joint's worst cosine taken at
                different stroke points (50.4 N/N.m at the ear; real 87-125) and assumes 50 % of
                stall for holding.  Use the virtual-work measure of `nozzle64_linkage_ma.py` and
                the CM07's continuous rating, so the tools agree.
            KST CM07 sheet (2026-05) performance chart: continuous zone ends ~0.45 kgf.cm
            (6.25 ozf.in); holding the 0.45 lbf (2.0 N) fail-open spring needs ~5.66 ozf.in, so the
            ring ear keeps +0.05 lbf (+0.21 N) with NO flap load, at any rail voltage (continuous
            torque is thermal).  Plan 2026-09-28-001 KTD3 levers: lower the spring within the
            1.5 x friction floor, or change the lever ratio (both reopen fit-closed geometry):
            owner decision.  Bench the holding current and case temperature (plan U6).
        - [x] **NAC-64-NOZ-EXIT — exit targets set on the flow surface (2026-11-21, owner direction
            "set the nozzle exit target on the flow surface").** `nacelle_nozzle_iris_64mm.scad`
            solves phi for the inner-face trailing edge, r = R_HINGE - L sin(phi) - t cos(phi),
            and asserts it: closed 12.94 deg, open -2.54 deg (was 16.96 / 1.43 on the hinge line,
            flow exit 67.7 % / 97.1 %).  Measured from the rendered flaps: 0.945 in (24.01 mm) =
            75.0 % closed, 1.316 in (33.43 mm) = 104.5 % open.  `TAB_TIP_LIFT` 0.5 mm keeps the
            diverging open flap's lever tab off the ring face.  Flap STLs re-exported; hinge
            unchanged.  Root-region step: the clevis lobes stand to r 31.18 mm (0.8 mm inside the
            bore) over 48 deg at z 15.5, none by z 20 (loss not computed; CFD).
            - [ ] **NAC-64-NOZ-TABBOSS — the flap lever tab overlaps the housing hinge boss.**
                Found 2026-11-21 measuring the exit: the rendered flap and the housing's central
                hinge boss intersect by ~1,600-1,800 mm3 (0.10-0.11 in3) at every angle; predates
                the exit change.  Resolve the modelling interference (relieve the boss or route the
                tab) before print; check with a flap x housing boolean at open, mid and closed.
                **2026-12-19 diagnosis (PR 339):** above the ring cavity (Z > 0.35 in) the housing is a SOLID deck, and each flap's lever tab
                runs through it AND through the central hinge boss (both at the flap centre plane). A swept-flap relief pocket cut in a trial
                removed ~200 of the ~215 mm3 per flap; the tab-in-boss rest is a hinge-layout choice. OWNER DECISION: (A) swap to a flap centre knuckle between two housing lugs, or (B) move the tab beside the boss and re-derive the cam. Then cut the relief. Figure: `docs/figures/nozzle64_tabboss_section.png`.
        - [x] **NAC-64-NOZ-FLAP-T — flaps 0.115 in (2.921 mm), DuraForm PA CF, printed FLAT (owner 2026-12-13).**
            Stiffness-sized to a 0.0067 in (0.17 mm) tip deflection under the refined-CFD load
            (`docs/NOZZLE_64MM_LOAD_STUDY.md` section 8). Flaps and previews re-published; pivot
            re-converged 106.3 -> 106.65 mm (residual +0.014 mm) and every 64 mm part re-baked.
        - [ ] **NAC-64-NOZ-LIFE — nozzle actuation life 100,000 full strokes per nozzle.** OWNER SPECIFICATION
            (2026-12-13), not from any standard. Drove the cam-slot wear choice (Brief N, decided N1, see NAC-64-NOZ-WEARPLATE) and a
            flight-software stroke counter. Verify by bench wear test before release.
        - [x] **NAC-64-NOZ-WEARPLATE — Brief N option N1, screwed (owner 2026-12-13): BUILT.** 1/16 in C51000
            bronze plate on the unison ring's cam face carries the 8 spiral slots; the printed slot is
            relieved 0.016 in (0.4 mm) per side below it. 2 x 1/16 in dowels + 3 x #0-80 SHCS from the inboard face
            into tapped bronze. +0.31 oz (8.7 g) per nozzle. Pivot re-converged to 107.25 mm, all 64 mm
            parts re-baked; pivot now 107.25 mm after the close-out review fixes (stop tab, cord groove,
            dowel and screw lengths). Open, UNVERIFIED: bench wear test (pin on C51000, 5.0 lbf (22 N),
            0.26 ft/s (0.08 m/s), 0.95 mi (1.53 km)), screw torque, dowel press bore.
        - [ ] **NAC-64-NOZ-WEARTEST — Brief N1 bench wear test (plan drafted 2026-12-13, not run).**
            `docs/NOZZLE_64MM_WEAR_PLATE_BENCH_TEST.md`: production stainless follower pin (`PIN-2X4`) on
            a straight slot flank in 1/16 in C51000 cut with the flight plates, PA CF printed slot as the
            baseline, n = 3 each; reciprocating 0.60 in (15.3 mm) stroke, 5.0 lbf (22 N), 0.26 ft/s
            (0.08 m/s), 2.6 Hz, checkpoints to 200,000 strokes (1.90 mi, 3.06 km). Accept at
            100,000 strokes: combined loss of clearance <= 0.008 in (0.2 mm), steady mu <= 0.2 (else
            feed back into the drive check), no galling, bronze below the PA CF baseline. Open: owner
            scatter factor on life and who runs it (plan section 8); ASTM G133 / G99 references require
            verification (REF-ASTM-004/005). Closes the wear entry of NAC-64-NOZ-WEARPLATE.
        - [ ] **Theme N build-guide review (2026-12-14, ce-doc-review; owner walk-through).** The guide
            (`graphical-build-guide/REVN_BUILD_GUIDE_24IN.md` Phases 0-3) was rewritten so each printed
            part, fit and fastener is named. These gaps were found in the DESIGN, not the guide; each is an
            OPEN step in the guide:
            - [x] **NAC-64-NOZ-RET-F1 — nozzle-to-pod retention under F1.** The housing's two radial #2-56
                  inserts (az 302/316) were reached by captive screws through the F0 spine extension, which
                  F1 removed. DONE 2026-12-14 (owner: pod ears + #2-56): `f1_nozzle_ears()` in
                  `nacelle_pod_64mm_tandem.scad` adds two 9 mm ears on the pod's aft rim over the bosses
                  (0 mm3 overlap with the housing, 0.48 mm minimum clearance, 0.48 g per pod); 2 x #2-56 x
                  3/16 in button-head (`SCREW-256-BH-NOZ64`) into `INSERT-256-BRASS-NOZ64`; joint
                  J-NOZ64-POD-EARS; guide 2B-2 step 6, card 13. Pods re-baked; pivot residual +0.058 mm
                  (was +0.031). OPEN: screw torque and insert pull-out (UNVERIFIED), first fit check.
                  MASS-01 (2026-12-14): +1.43 g per side; need: nozzle retention under F1; nylon screws (−0.5 g) rejected for creep on a gas-loaded part. AUW 6,735.0 → 6,737.8 g.
            - [x] **NAC-64-TRUN-AXIAL — axial retention of the nacelle on the spar stub.** DONE 2026-12-14
                  (owner R-E; `docs/TRUNNION_POD_INTERFACE_BRIEF.md` §11). Outer races: printed
                  1-3/8-16 UN retaining ring (PRINT-NAC64-TRUN-RETAINER). Nacelle: tangential brass
                  wire lock (KEEPER-WIRE-NAC64, J-NAC64-KEEPER-WIRE) through a groove in the pod
                  collar's keeper band and two ribs on the bonded tip fairing; inner races slip on
                  the stub, so the nacelle slides off once the wire is pulled. Verified on the meshes:
                  locks both ways, 0 mm3 clashes at rest and over -6..141 deg, 30 mm removal slide
                  clear. OPEN (bench): printed thread coupon, wire running wear.
                  MASS-01 (2026-12-14): ring +1.93 g, extension about +1.6 g, collar band about +2.0 g per side; keeper wire cut to nylon (−1.45 g per side, AUW 6,748.7 → 6,745.8 g); ring/extension shortening about −1 g per side pending the thread coupon.
            - [x] **NAC-64-TRUN-INSTALL — the trunnion could not be fitted into the pod.** DONE
                  2026-12-14 (owner I-A, then I-C): pod register opened 38.1 -> Ø42.4, trunnion
                  register band Ø42.3; enters from the wing side, ring end first (opening r 21.18 vs
                  widest trunnion part r 20.80; pod-trunnion overlap 0 mm3). Guide 2A-1 rewritten.
            - [x] **NAC-64-TRUN-BOLTS — the 3 x #4-40 flange screws could not be fitted.** DONE
                  2026-12-14 (owner I-C): 3 x #2-56 x 1/4 in brass SHCS on Ø50.34 at 175.4 / 252.5
                  / 329.6 deg; collar rim and flange Ø57.6; holes 0 % roofed; nav port pinned at
                  r 24.15. Tip fairing rescaled (bore r 29.8, outer half-thickness 31.8, +6 %);
                  pods, trunnions and fairings re-baked; nacelle 1007.4 g; pivot residual +0.051 mm.
                  MASS-01 (2026-12-14): flange and register about +1.3 g, fairing +0.33 g per side; I-C is the lightest removable option (I-B bond-only is lighter but permanent); #2-56 hardware −0.81 g per side. I-A + R-E then I-C: AUW 6,732.0 → 6,748.7 g.
            - [ ] **NAC-64-FAIR-CFD — re-run the OD-17 junction CFD for the +6 % tip fairing.** The
                  I-C rim made the fairing thicker (outer half-thickness 30.0 -> 31.8 mm); the
                  junction drag figure is stale until re-run (tools/od17_junction_cfd).
            - [x] **NAC-64-ASM-POD-MANIFOLD — nacelle64_assembly_check.py cannot load the pod.** CLOSED
                  2026-12-19: the re-shelled pod render (PR 338) is one manifold as rendered, and only
                  the fix_nonmanifold edge split broke it; load_parts now keeps the render when the split
                  is not manifold. `--stage wires` loads all eleven parts (pod 17.74 in3 (290,643 mm3)).
                  Pre-existing note: the cff9fb4 pod failed the same way (2026-12-14).
            - [x] **NAC-64-NAV-CROSS — the nav 3-core has no path across the tilt joint (found 2026-12-14).**
                  **OWNER DECIDED 2026-12-19:** spar-bore cable twist with the 4 x 10 AWG (option A). DRAWN 2026-12-19: `tools/nacelle64_nav_route.py`, `nav_wire_route_64mm.scad`, `--stage wires` NAV OK.
                  Lead in the dorsal wall lune (the touching 2 x 2 feeds trap a centre-void lead: hit ESC A - 0.085 in), bend 0.289 in vs 0.283 in, slack 0.086 in at 141 deg; crosses the ESC A logic bay (ASSUMED lay, owner review).
                  CHANNEL CUT + PODS RE-BAKED 2026-12-19 (owner): `nav_lead_channel()` 0.094 in bore, 0 mm3 pod on the route, pod +1.0 g; BOM WIRE-28AWG-NAC max OD 0.087 in (2.2 mm).
                  CLOSED 2026-12-19 (owner): the BOM max OD 0.087 in (2.2 mm) is the purchase spec, so no lead measurement is owed; fuselage run is fuselage-mid NAV-LEAD-FUSE (Theme H, S9).
            - [x] **NAC-64-TILT-STOPS — mechanical tilt hard stops.** DONE 2026-12-14 (owner: shaft-slot
                  ends). The wing-fixed 4 mm drive shaft is the stop pin; the trunnion flange's shaft slot
                  ends (`nacelle_trunnion_64mm.scad` SLOT_A0/A1) stop a loose brass sleeve
                  (`SLEEVE-TILT-STOP`, 3/16 in OD) at -6 / +141 deg, 1 deg beyond the -5 / +140 soft
                  limits (STOP_MARGIN ASSUMED). Contact angles checked on flange sections of the render.
                  Stall bound (efficiency 1): 3.74 N.m (33.1 lbf.in) at the trunnion, 145 N (32.7 lbf) at
                  the slot end, 12.2 MPa (1,770 psi) projected bearing; the SLS PA12-CF bearing allowable
                  is not in REFERENCES (UNVERIFIED). Joint J-TILT-HARD-STOP; guide Phase 3 steps 4 and 10;
                  card 11. Trunnions re-rendered and re-baked. The pod's pinion relief keeps the old
                  -6..151 deg sweep (larger than needed, harmless). OPEN: impact load at full slew rate.
                  MASS-01 (2026-12-14): +0.2 g per side (brass sleeve); omitting it puts steel on PA-CF at the 145 N stall bound. AUW 6,737.8 → 6,738.3 g.
            - [ ] **NAC-64-TILT-BUSH — seats for the 4 x BUSH-TILT-4MM (4 x 8 x 5 mm) bushings.** The wing and
                  hull carry only the 4.4 mm running bore; the tip-pad boss (r 5 mm) cannot hold an 8 mm
                  flanged bushing with a 2.0 mm wall.  2026-12-19 (wing render + baked parts): the tip section at station 53.6 is 0.317 in (8.06 mm) deep, equal to the bushing OD, so no seat fits inside the airfoil; an inboard boss on the shaft axis fits inside the tip-fairing cavity (12.3 mm above / 16.8 mm below the axis). A flush 8 mm seat leaves 0.011 in (0.28 mm) to the AK7455 PCB pocket and 0.035 in (0.89 mm) to its screw pilot; the trunnion flange is 0.059 in (1.5 mm) off the pad face, so a proud flange does not fit. OWNER CHOSE (B) 2026-12-19: WING SEAT DONE: BUSH-TILT-4X6 plain sleeve, 0.238 in seat 5 mm deep in a lobe-C boss (wall 2.02 mm, floor 2.0, 0.050 in web to the PCB pocket, 0.068 in to the fairing); wings re-baked, ledger/BOM synced. Still open: the INBOARD 4 x 8 seat in the hull/root flange (Theme H).
            - [ ] **NAC-64-ESC-RETAIN — how each OSESC-NAC hinged board pair is held in its bay.** Bays and
                  covers exist; board retention is not specified.  2026-12-19 finding: the boards have no fastener hole (Open-Secure-ESC #23); they are CAPTIVE, not held: free play 0.6 mm (0.024 in) per side (ESC_FIT), radial up to the 1.0 mm (0.039 in) cooling lane + 0.3 mm mount gap. Nothing clamps them against vibration. OWNER DECISION: RTV dots in the mount gap (recommended; keeps the lane open), edge pads under the cover, or board holes (Open-Secure-ESC change).
            - [ ] **NAC-64-SPAR-LEN — overall spar cut length.** Stub protrusion is set (20.5 mm,
                  `SPAR_TIP_PROTRUSION_64N`); the overall length after the OD-17 joint shift is not stated.  2026-12-19 (baked parts, hull frame): spar tip X -195.05 mm, wall skin -81.33, socket 18.5 mm inboard -> 132.2 mm (5.20 in) per side. The BOM's ~173 mm run and the wing SCAD's 'bay at X -100' note disagree with this; confirm the socket datum with the fuselage owner (Theme H) before the cut.
            - [x] **NAC-64-TRUN-C0 — re-run the trunnion bearing load for the 6804ZZ stack.**
                  **CLOSED 2026-12-19 (Theme N triage):** `nacelle_tilt_dynamics.py` re-run on a fresh pod render: 2 x 6804-ZZ,
                  P0 718 N vs C0r 2,450 N [REF-BRG-002], fs 3.41 (target 2.0), PASS; rotor data ASSUMED (FIT-02). Verification doc 5b updated.
                  `docs/NACELLE_64MM_VERIFICATION.md` §5b still carries the retired 6704ZZ pair (653 N per
                  bearing, 89 % of C0).
            - [x] **NAC-64-SAE-PINS — SAE substitution review for the remaining metric pins and screws:**
                  DONE 2026-12-19 (PR 339, BOM ids kept): hinge 1/8 in, follower 3/32 in, bellcrank 1/16 in dowels
                  (ASME B18.8.2); pinion 1/16 in spring pin; Hall screws #2-56 brass (ENC-NACELLE-1 holes 0.089 in, DRC
                  0 errors). Parts re-rendered/baked, clash + drive checks pass. Brake PIN-2X22 moved to Theme C (cargo bay).
            - [x] **Stale servo item:** confirm the 2026-11-29 "AFT CM07 lug hole lands in the bellcrank sweep" item (NAC-64-SERVO-F1B).
                **CLOSED 2026-12-19 (Theme N triage):** NAC-64-SERVO-F1B is closed (2026-12-14) and the owner chose Brief L option 1, the rectangular nut (`docs/THEME_N_DECISION_BRIEFS.md` Brief L, 2026-12-06).
        - [ ] **NAC-64-NOZ-FATIGUE — CF-PA12 flexural fatigue coupons (ASTM D7774-22, flap depth, built flat)
            commissioned 2026-12-13** (`docs/coupon-requests/` section 3a). Closes the "no CF-PA12 S-N data" gap.
        - [x] **NAC-64-NOZ-BALANCE — REJECTED 2026-11-21 (owner): "keep the nozzle hinges aligned to the
            root of the canonical nozzle petals".  Moving the hinge aft goes away from the canonical
            root; the owner wants it moved FORWARD to the root with longer petals (NAC-64-NOZ-ROOT,
            brief F).  (First recorded as "the hinge does not move": a misreading, corrected.)** Original proposal: balance the flaps (2026-11-21). Centre of pressure 0.48-0.49 in
            (12.3-12.6 mm) along the 35 mm wetted face at every angle and fan model; a hinge 10 mm
            aft cuts the closed design load at the ear 10.8 -> 2.2 N and keeps the gas opening
            (fail-open) at every angle with 2.3 mm to the c.p.  Confirm the c.p. by axisymmetric
            CFD (openfoam-cfd) before moving the hinge; >= 13 mm the gas closes the nozzle.
        - [x] **NAC-64-NOZ-ROOT — nozzle hinge at the canonical petal root, petals to the canonical
            **CLOSED 2026-12-14 (Theme N sweep, group B):** built: P64_NOZ_LAYOUT "F1" is the default since the S5 flip (2026-12-06; `nacelle_64_scale.scad`). Open follow-ons stay in their own items (ROOT-ESC, SERVO-HOLD).
            tip (owner direction 2026-11-21; brief first: `docs/THEME_N_DECISION_BRIEFS.md` brief F,
            `tools/nozzle64_hinge_root_brief.py`; DECIDED F1, owner 2026-11-22: bellcrank drive first, then
            the B80 and lead-slot clashes).** Canonical root
            Z 6.90 in (175.3 mm) on the sides and ventral surface, dorsal cowl to Z 7.76 in
            (197 mm), tail Z 8.71 in (221.1 mm); today's hinge is 1.53 in (38.9 mm) aft of the
            root.  F1: flaps 46.6 mm, P64_Z_NOZ 199.13 -> 160.25, gas at the ear x 1.28, -159 g
            AUW, pivot -7.2 mm, hover clearance +21.1 mm (corrected 2026-11-22: off-axis CG basis).  Blocking conflict: A1 bay B80 overlaps
            the new housing zone (4,060 mm3); also A324 0.40 mm, CM07 0.48 mm, motor-2 lead slot,
            brief E's cover-screw site, R11 assert.  Supersedes the drive geometry of
            NAC-64-SERVO-L1 if adopted.
        - [x] **NAC-64-SERVO-F1B — F1 nozzle drive: bellcrank design done 2026-11-22 (owner direction:
            **CLOSED 2026-12-14 (Theme N sweep, group B):** built: F1-B is in the servo SCAD and selected by P64_NOZ_LAYOUT; the hold re-check is load study sections 9-10 (NAC-64-SERVO-HOLD).
            add a bellcrank for mechanical advantage); build it into the tools and SCAD.**
            `tools/nozzle64_f1_drive.py` (PASS): CM07 shaft az 275.9 deg, Z 137.35 (17.9 mm
            forward); 7.5 mm horn, 13.9 mm link, radial-pin bellcrank at az 268.2, Z 146.0,
            r 42.5 (arms 10.8 / 9.8 mm), 16.4 mm push rod into the open cup.  Continuous x 1.83
            closed and x 2.46 open over the 1.5 factor, 6 V stall x 1.70, >= 20 deg from dead
            centre.  Mesh check: no clash with retained parts (brief F, F1-B).  To do: generator
            (`nozzle_servo_linkage_64.py`) and SCAD with the F1 station, pocket / cover / screw 1
            moved forward, ring rod-clearance cut re-made, horn standoff confirmed on hardware.
            Supersedes NAC-64-SERVO-L1.
            - [x] S5 build start (2026-11-28): the iris renders with FLAP_LENGTH 46.6 (solve 9.93 /
                **CLOSED 2026-12-14 (Theme N sweep, group B):** done in S5: cam re-derived, pocket/cover moved, generator run; pivot re-converged (107.25 mm, 2026-12-13).
                  -1.97 deg, no asserts). The pod at P64_Z_NOZ 160.25 fails R11
                  (EDF2_Z_EXIT <= NOZZLE_RING_Z) as Brief F predicted. R11 RESTATED 2026-11-28 as a
                  radial gate: at F1 the can tail is 1.65 mm aft of the hinge and the closed flaps'
                  inner face (31.7 mm) clears the Ø27.80 can by 17.8 mm (>= 2.0 required). Next: trim the pod skin aft of the root and the stage-2 liner to the housing face,
                  move the CM07 pocket / cover / screw, re-derive the cam, and run the F1-B generator.
                  Pivot converges after S5 (owner 2026-11-28).
            - [x] F1-B clash with the CM07 published shaft offset (4.99 mm) FIXED 2026-11-29: servo
                  shaft Z 137.35 -> 136.65 (-0.7 mm) and horn 7.51 -> 7.71 mm (+0.2, to hold the
                  sweep <= 115 deg). `tools/nozzle64_f1_drive.py` PASS: 0 case-clearance
                  violations (was 3, bellcrank arms), sweep 112.2 deg, dead-centre >= 20.1 deg,
                  end margins 1.80 / 2.24, 6 V stall worst 1.68. Mid-stroke continuous margin
                  stays 0.42 (unchanged; holds to ring 1.2 deg). Still open: lug envelope and
                  the two screw bosses in the pocket (SCAD pocket work).
            - [x] **S5 FLIP DONE 2026-12-06: F1 is the default** (`nacelle_64_scale.scad`, the iris and
                  the Makefile `NOZ_LAYOUT ?= F1`; `make NOZ_LAYOUT=F0` rebuilds the old layout). Every
                  64 mm nacelle part was re-rendered and hull-baked (`make -B stls`, manifold backend,
                  --hardwarnings: all NoError; bake re-read error <= 1.53e-05 mm).
                  - **Pivot converged:** PIVOT_Z_64_F1 4.19 in (106.3 mm), residual -0.01 mm
                    (S5 record; superseded 2026-12-13: 4.22 in (107.25 mm) after the 0.115 in flaps and the
                    N1 wear plate, NAC-64-NOZ-WEARPLATE)
                    (`nacelle_mass_cg_64.py` fixed point: 106.7 -> 106.3). F0 keeps 118.2. Rotating
                    assembly 2.16 lbm (980.5 g). Hover arm 114.9 mm; 3.0 in gear clearance +1.26 in
                    (+32.0 mm).
                  - **Gates:** `nacelle64_assembly_check.py --stage all` on both renders passes. Port
                    was checked X-mirrored into the tool's +1 frame and matches stbd. Results: pinion
                    pocket 0; S2 `--stage wires` OK (bend R 16.5 / 22.0 mm, wire to duct
                    3.42 / 2.24 mm, no overlaps); disconnect bay 91 % solid, mouth clear.
                    `check_nacelle_deps --strict-parts` PASS; `check_datum_drift` PASS;
                    `check_bom_mesh_sync` PASS after `--write` (pod 462.7 -> 328.8 g, cartridge
                    65.1 -> 41.8 g, flaps 3.2/3.5 -> 4.1/4.4 g, ESC cover 7.4 -> 6.4 g);
                    `auw_ledger --check` PASS: hover_twin_2200 AUW 14.64 lbm (6,642 g), T/W 1.43
                    (was 15.28 lbm / 1.37). Brief J webs pass on both sides (>= 2.6 mm).
                  - **Carried, identical on F0:** static pod x trunnion 28 mm3 and pod x cartridge
                    7 mm3; trunnion x pinion 3-26 mm3 over the sweep.
                  - **Tool version:** this OpenSCAD snapshot writes 66 zero-area faces on the throat's
                    Z 0 face (F0 too). The throat is a valid manifold after a vertex merge (manifold3d
                    NoError, genus 1, 23,683.92 mm3), so trimesh's "not watertight" is the slivers only.
                  - **Fixed in passing:** the assembly check read a non-existent
                    `nacelle_nozzle_*_64mm_stbd.stl` (now `_stbd_print.stl`); PRINT-SPAR-COLLAR was
                    classified in the AUW ledger (issue #318 gate).
                  - **Pre-existing, not this change:**
                    `test_tail_strike_requirement::test_gear_tool_regression_at_13_lbm` fails at HEAD
                    too.
            - [x] F1 build behind a switch (2026-11-29): `nacelle_64_scale.scad` P64_NOZ_LAYOUT
                  "F0" (default, as built) | "F1" (P64_Z_NOZ 199.13 -> 160.25). F0 renders
                  identical to before (volume, bounds, facets). Done under F1: pod aft trim
                  (`f1_pod_aft_trim()`, everything aft of the housing face except the dorsal
                  cowl tongue az 250-292), -66,310 mm3 (~72 g PA CF) per pod, watertight; the
                  stage-2 liner follows (Z_AFT = P64_Z_NOZ - 3). Open before the flip: the L1
                  servo SCAD is placed off P64_Z_NOZ (NSV_DZ) and slides 38.9 mm forward
                  under F1 -- replace it with F1-B (pocket, lugs, 2 bosses, cover, screws);
                  regenerate the dorsal shroud; cam; iris flaps 46.6; tools reading
                  P64_Z_NOZ as the F0 baseline (nozzle64_hinge_root_brief) -> P64_Z_NOZ_F0.
            - [x] Dorsal shroud regenerated for F1 (S5, 2026-12-06): `dorsal_shroud_resize_64.py --f1`
                  sizes the canonical shroud over the F1-B envelope (3,314 points: arms, link, rod over
                  the stroke, CM07 body + lugs) -> K_H 1.000, K_Z 1.00; least margin 0.091 in
                  (2.32 mm) beyond CLR + SKIN at r 48.45, az 256.8, Z 141.9. So under F1 no resized
                  shroud is added (`nsv_outer()` = canonical shell; `nsv_pod_adds()` F0-only shroud).
                  F1 pod: watertight, 292,406 mm3 (-12,958 mm3, about 0.5 oz (14 g) PA CF); same residual
                  0.76 mm3 void. Drive tool PASS (skin margin 3.75 mm, web margin +0.16 mm). F0
                  unchanged.
            - [x] P64_Z_NOZ_F0 (code review P2-2, 2026-12-06): `nozzle64_hinge_root_brief.py` and the
                  L1 generator `nozzle_servo_linkage_64.py` read `P64_Z_NOZ_F0`, so `P64_NOZ_LAYOUT=F1`
                  no longer shifts their F0 baseline.
            - [x] Iris flaps 46.6 mm and F1 cam (S5, 2026-12-06): `nacelle_nozzle_iris_64mm.scad` reads
                  P64_NOZ_LAYOUT (local default "F0", set by -D); F1 FLAP_LENGTH 46.6 (PHI 9.93 / -1.97,
                  asserts pass). With the F0 2.0 mm follower band the tab grew to TAB_Z 9.45 and
                  dug 115 mm3 into the unison ring face (`tools/nozzle64_iris_clash.py`); the F1 cam
                  band is re-derived to 36.0 -> 37.5 mm (TAB_Z 7.06, F0 7.16) over the same 23.75 deg
                  ring stroke: flap^ring 0 over the stroke, 0.27 mm3 at the open end (F0 1.05,
                  pin at the slot end). The ring's rod-clearance cuts now follow the F1-B rod
                  (`nsv_f1_rod_*_ring_frame`, NF1_*); a `use`d file cannot see -D. F0 ring, flap and
                  throat unchanged (volume and bounds). Frictionless ear load unchanged (9.80 N,
                  virtual work). ESTIMATE, bench item (KTD3 U8): the shallower spiral (lead about
                  5.6 deg, F0 7.4) lowers the slot's friction efficiency from about 0.40 to 0.32 at
                  mu 0.2 (ASSUMED), so friction torque rises about x1.25 -- REQUIRES the bench test.
                  Carried, same as F0: the solid hinge knuckles overlap the throat
                  (about 1,600-1,760 mm3, F0 1,620-1,815); at closed the master and seal shingles
                  overlap 65 mm3 (F0 43). Both are modelling conventions to confirm before printing.
            - [x] L1 -> F1-B swap in the servo SCAD (2026-11-29, in progress): F1-B is emitted by
                **CLOSED 2026-12-14 (Theme N sweep, group B):** done: F1-B is the built drive (S5).
                  `nozzle64_f1_drive.py --scad` (`nozzle_servo_f1b_params.scad`, NF1_*, with the
                  solved non-linear bellcrank/horn tables) and selected by P64_NOZ_LAYOUT (NV_*).
                  Under F1: CM07 lug envelope cut + 2 M2 heat-set inserts; cover span Z 115-158.25;
                  bellcrank disk sized from the longer arm. F0 pod still renders identical.
                  `tools/nacelle_64_scale.py` parses the switch (strings, ==, ternary; env override
                  P64_NOZ_LAYOUT), with tests. FINDING: the CM07 LUGS (not checked by the
                  2026-11-22 search, body box only) run through the bellcrank: 394 arm samples +
                  the pivot boss; the drive tool now checks lugs and reports FAIL. A >= 3 mm
                  forward servo shift clears it (4 mm taken for margin: all gates pass), but puts
                  the forward lug at Z 113.1 and, with the 4 mm cover and the owner's 10 mm
                  buffer, the keep-out at ~Z 99, 6 mm into ESC A logic (ends Z 105.4; hardware gap
                  7.7 mm). Also open: aft cover screw (Z 155) half in a void.
            - [x] F1-B RE-SOLVED 2026-11-29 (owner: "resolve F1-B, be ready to update issue 23"):
                  new `tools/nozzle64_f1b_search.py` (differential evolution over the 11 design
                  variables, every drive gate as a penalty). Gates added to the drive tool: CM07
                  lugs in the case model, lugs >= 2 mm from the housing face, servo + chain in the
                  servo keep-out band (lower edge 244 -> 249 deg: measured, ESC A power bay's cover
                  recess reaches az ~246.4 at r 43).
                  **CORRECTED 2026-12-05:** the 10 mm owner buffer behind this lug limit (119.4 /
                  121.35) was
                  retired on 2026-11-30 (Brief K, standoff audit); the current limit is lug Z >= 116.6
                  and every servo-to-ESC web >= 2.6 mm. This dated text is kept as the record; do not
                  cite it as current.
                  Lug-forward limit 119.4 = ESC A logic bay end
                  105.4 + owner 10 mm buffer + 4 mm cover lead (121.35 is infeasible; 119.4 keeps
                  the full buffer to the real bay). Issue #23 NOT affected. Result (seed 1): pivot
                  az 269.6 / Z 151.0 / r 39.0, arms 7.49 / 7.49, horn 7.03, servo az 280.6 shaft
                  Z 138.9; PASS: sweep 109.1, dead-centre 25.9 all joints, ear transmission 60.0
                  (at the limit), end margins 1.30 / 2.55, stall 1.78, mid-stroke continuous 0.44.
                  SCAD measured: pocket -> ESC A bay wall 2.24 mm; cover screws re-sited
                  (252.5/118, 289.5/118, 251/156) all solid to 2 mm; forward lug insert solid.
            - [x] OPEN (owner): the AFT CM07 lug hole lands in the moving link/bellcrank sweep
                **CLOSED 2026-12-14 (Theme N sweep, group B):** decided by Brief J: J1a (owner 2026-12-06).
                  (35 % of the 2 mm boss ring inside the 0.6 mm-clearance sweep; 64 % solid). The
                  CM07 holes sit 2 mm past each body end, so the boss also meets the case pocket.
                  Options: retain the aft lug by the cover (pad), a short screw with less engagement,
                  or re-run the search with an aft-boss clearance gate.
                  F1 render: main body watertight; zero-volume sliver bodies to clean at the bake.
            - [ ] **NAC-64-SERVO-THERMAL — CM07 heat path (ESTIMATE, 2026-11-30, standoff audit).**
                  `tools/servo_thermal_standoff.py`: in its 0.6 mm air gaps the CM07 case runs 108-126 C
                  in a 40 C hover whatever the wall to ESC A's power bay (2 -> 3 mm changes < 2 K), so no
                  thermal standoff is reserved. Required instead: seat the case on the duct-cooled floor
                  through a 0.5 mm thermal pad (58.6-60.8 C for PA CF k 0.8-1.2; 65.6 C at k 0.45, just
                  over the 65 C rating; 74-85 C at k <= 0.25). Close by measuring PA CF through-plane k or a bench test at the hot-day
                  case; bay air (issue #23), ambient and servo heat are ESTIMATE / ASSUMED.
            - [x] **NAC-64-SERVO-COVER — F1 servo cover retention (owner decision 2026-11-30: forward
                **CLOSED 2026-12-14 (Theme N sweep, group B):** the item's own text records it DONE 2026-12-05.
                  tongue under a skin lip; every cover screw aft or on the sides, on floor-anchored
                  bosses clear of the moving sweep).** Basis: the 2026-12-01 rim scan found no site on
                  the cover rim with a full 2.0 mm wall round an M2 insert (J1a and J2).
                  DONE 2026-12-05 (F1 only; F0 renders identical, surface deviation 0.0 mm):
                  (1) TONGUE AND LIP. The lip is the skin kept over the first 2.5 mm of the opening
                  (NSV_LIP_L), 2.0 mm thick (NSV_LIP_T, AGENTS.md sec. 7), over a 1.6 mm tongue in a
                  slot 0.6 mm taller (2 x SLS 0.3); the tongue is set in 1.5 deg from each side so the
                  lip has ends, and a bridge joins it to the cover panel aft of the lip. The lip lies
                  INSIDE the opening's footprint, so the forward web to ESC A's logic-bay rebate is
                  unchanged (Brief K K1). The lug slot runs through the lip; the cover carries a tab
                  over it. Cover and pod overlap 0.0 mm3 (render). Fit: the cover goes in tilted
                  about 2.5 deg (1.6 mm aft-end lift over its ~37 mm length), which moves the tongue
                  <= 0.11 mm inside its 0.3 mm gaps (geometry, not tested on hardware).
                  (2) BOSS-SITE SEARCH, `tools/servo_cover_bosses.py` (render, exact signed distance
                  `tools/mesh_field.py`): boss = M2 x 3 heat-set insert Ø3.2 x 4 + 2.0 mm wall
                  (Ø7.2), radial, from the pocket floor to the cover's inner face, clear of the drive
                  cut set and the servo's lift-out path; insert to ESC A's cut >= 2.6 mm (K1); screw
                  centre >= 3.6 mm from every opening edge (Brief K).
                  FINDING: on BOTH J1a and J2 no site inside the opening passes (best -1.7 mm on the
                  forward band, -1.9 mm aft-lower, -2.0 to -2.3 mm aft-upper). The drive fills the
                  opening. Bosses clear the drive only (a) above the opening's upper edge, az ~297-306,
                  Z ~117-148, and (b) at the aft-upper corner, az ~286-292, Z ~150-158, where the
                  3.6 mm edge rule fails them. The lower side cannot take a screw: below az ~251 the
                  insert fails the 2.6 mm web to ESC A's power bay. OPEN (owner): widening the opening's
                  upper edge moves a visible panel line (AGENTS.md sec. 5 canon rule), and the lower
                  edge would then be held only by the tongue and the panel. Options for the decision
                  are in Brief J's re-issue (docs/THEME_N_DECISION_BRIEFS.md).
                  The two forward F1 cover screws (Z 118; code review P1-1) are removed: no screw goes
                  forward under the owner's decision. The aft one (253 / 156) stays until the boss
                  sites are decided.
            - [x] Aft screw: #1-72 UNF socket head cap, 3/16 in (owner 2026-12-06: SAE, hex socket); plate
                  drilled #53 and tapped #1-72; 1/16 in short-arm key; head clears moving parts 2.21 mm.
                  Part: Fastenere 842176101361 (1-72 x 3/16; head 0.118 x 0.073, 1/16 hex; drawing in
                  airframe/datasheets). Tap drill No. 53 (0.0595 in) verified (American Fastener chart).
                  Socket depth unknown: accepted by the owner 2026-12-06.
            - [x] Socket-cap access checked (2026-12-06): 9.52 mm above the head to the pod, moving parts
                  clear at 25-75 % stroke; 60 deg key swing out through the opening. Install at mid-
                  stroke with a 1/16 in L-key, short arm cut to <= 9 mm. No external hex needed.
            - [x] Cover inserts: M2 heat-set in the az 300 bosses (owner 2026-12-06); Keensert KNCA + 3M 2216
                  is the fallback. Open: pull-out / torque-out coupon in DuraForm PA CF.
            - [x] Aft lug nut -> shop-made steel plate 3.8 x 3.8 x 1.2, centred hole drilled 1.6 and tapped
                  M2 x 0.4 (owner 2026-12-06); slot clearance 0.3/face; walls 1.5 / 1.55 / 1.88-2.2 mm.
            - [x] Aft lug: M2 rectangular nut 4.2 x 4.0 x 1.2 (thread offset 1.9 from the case side;
                  13.0 mm2 bearing vs 10.1 hex) + compression sleeve Ø2.8/Ø2.1 x 2.1 (owner
                  2026-12-06). Pedestals cut by nsv_sweep_tight() (per-part hull, pad 2 CLR + 1.45);
                  slot end wall 1.82-2.15 mm. Nut and sleeve dims REQUIRE VERIFICATION (source parts).
            - [ ] Two pre-existing touching (non-manifold) edges in the pod at r ~37, az 271-276,
                  Z 144-150 (eight in earlier renders); trace and remove.
            - [x] Drive tool on the as-built lug scheme (2026-12-06): no forward hole; aft plate slot, sleeve
                  and screw hole in the ESC web; aft pedestal +1.6 (trimmed samples reported). PASS,
                  web margin +0.16 mm, pedestal violations 0.
            - [x] Cover bosses re-checked as built (2026-12-06): boss +2.32, web +1.73, edge +1.50/+1.52 mm
                  at az 300 Z 127.5 / 146 (servo_cover_bosses.py keep-out now uses nsv_sweep_tight()).
            - [x] Cover option A (owner 2026-12-06, Brief L): opening upper edge az 292 -> 306; M2
                  bosses Ø7.2 at az 300, Z 127.5 / 146 with Ø3.2 x 4.3 inserts; aft-lower screw
                  (sealed void) removed; zero cover/pod overlap; ESC web 3.02 mm.
            - [x] Spring tab sized (2026-12-06, tools/brief_l_spring_tab.py): 301 Full Hard (ASTM A666)
                  0.381 x 6 mm, 20 mm free, 1.5 mm install deflection; preload 3.0 N (worst 2.2 N
                  >= 1.94 N limit), 414 / 601 MPa at preload / design. 6 mm strip route re-checked:
                  >= 0.66 mm clear of pod and cover, contact at Z 125.
            - [ ] Forward-lug spring tab (0.3 mm stainless, clamped on the Z 127.5 boss, presses the lug
                  edge at Z 124; route >= 0.79 mm clear): strip width/rate, relaxation, cover recess,
                  and the cover aero load.
            - [x] Tongue corner bridges 5 -> 8 deg (owner 2026-12-06), checked at 5 / 8 / 11 deg on
                  J1a: cover one body, zero overlap, no new loose bodies; cover +14.6 mm3.
            - [x] Tiny sealed void 0.76 mm3 in the pod at az 319, r 37, Z 148-153. FIXED 2026-12-06:
                  `hollow_cavity()`'s 48-facet grid dips within 0.18 mm of `cavity_duct_wall()`, cutting
                  a 0.78 mm3 lens off the cavity (a trapped-powder pocket). The sector is now kept solid,
                  X-mirrored for port (az 215-228). Both pods watertight, no void above 0.002 mm3.
            - [x] BRIEF J (owner 2026-11-29: "full /decision-brief, it hits multiple disciplines") --
                **CLOSED 2026-12-14 (Theme N sweep, group B):** Brief J DECIDED J1a (owner 2026-12-06), `docs/THEME_N_DECISION_BRIEFS.md`.
                  aft CM07 lug retention. IN PROGRESS. Facts so far:
                  (1) BUG FIXED: under F1 the dorsal shroud (generated round L1, added after the
                  pod cuts) refilled 2,818 mm3 = 89 % of the F1 servo pocket; it now has the drive
                  cuts removed (F0 unchanged). Every earlier F1 'solid' probe near the servo was
                  contaminated by it.
                  (2) With the pocket open there is NO pod material at the aft lug hole: a column
                  under the lug floats (135.6 mm3 loose body). A real boss is a PEDESTAL from the
                  pocket floor to the lug; `nozzle64_f1_drive.py` now gates it (in_bosses) and the
                  committed design FAILs it.
                  **CORRECTED 2026-12-05:** the 10 mm owner buffer behind this lug limit (119.4 /
                  121.35) was
                  retired on 2026-11-30 (Brief K, standoff audit); the current limit is lug Z >= 116.6
                  and every servo-to-ESC web >= 2.6 mm. This dated text is kept as the record; do not
                  cite it as current.
                  (3) Pedestal search vs forward-lug limit: Z 119.4 (owner 10 mm buffer) not found;
                  118.4 (9 mm) margin 0.233; 117.4 (8 mm) 0.302; 116.4 (7 mm) 0.327.
                  (4) NEW FINDING: the 3 cover-screw M2 inserts render as sealed voids (bore r
                  38.6-44 ends under the ledge surface); check against the ledge radius (also F0).
                  **CLOSED for F1 2026-12-06:** the F1 cover screws sit in the floor bosses (Brief L
                  option A) and the default F1 pods have no void above 0.002 mm3 (both sides, after
                  the cavity-scrap fix). F0 is the legacy layout and is not re-checked.
            - [ ] Re-check the F1 / F1-B walls against the SLS material study (owner 2026-11-22:
                  "use the thicknesses derived from the material studies"), not the 2.0 mm
                  fallback used in brief G panel 3: docs/SLS_MIN_WALL_THICKNESS.md gives
                  LOAD-BEARING free-standing PA CF 0.110 in (2.8 mm) any orientation, 0.077 in
                  (2.0 mm) with XY fixed on the drawing (stiffness parity), before each part's own
                  load check.  The 2.5 mm gas-loaded flaps pass only if the drawing fixes XY (superseded 2026-12-13: flaps
                  0.115 in, printed flat, NAC-64-NOZ-FLAP-T);
                  bellcrank bosses and the CM07 pocket-to-liner wall are joint/boss walls (the
                  study excludes them: insert wall >= 2.0 mm rule).
        - [x] **NAC-64-NOZ-ROOT-ESC — F1 x A1: the 70 A ESC does not fit the OD-3 bays under F1
            **CLOSED 2026-12-19 (Theme N triage):** G1 was decided 2026-11-22 and built; the two open sub-items below are closed, and Open-Secure-ESC #23 closed 2026-12-13 with the final bay specs.
            (2026-11-22; owner decision: shorter 70 A board; space requirements in
            Stab-Rabbit-coding/Open-Secure-ESC issue #23).**
            `tools/esc80_cooptimize.py tools/esc70_design_f1.json` (bays end by Z 158.25, servo
            keep-out moved with F1-B): ESC A -14.3 mm (logic; power -4.7), ESC B -25.7 mm (logic
            bay 12 mm long); today +3.2 / +18.1.  Bays forward to Z 60 recover A to -4.7 but not B.
            Per-face envelope: A power 1,360 / A logic 796 / B power 1,574 / B logic 408 mm2 against
            1,520 (power) and 1,282 (logic incl. creepage and interconnect) needed.
            Forward room with the pivot at the CG (`tools/esc_f1_pivot_iter.py`, 2026-11-22): bays
            forward to the Z 47.9 web (skin-limited to Z 67.4) and the pivot re-converged to
            Z 109.73 (-9.1 mm from today; corrected 2026-11-22 to the off-axis CG basis) ->
            ESC A -0.94 mm, ESC B -15.7 mm (logic, between the trunnion keep-out and the
            housing); per ESC +81 / -29 mm2 per face, so the remaining gap is mostly
            power/logic partitioning.  Pivot move: hover clearance +34.8 mm on the 3.0 in
            flight gear.  **Owner decision 2026-11-22: G1** (brief G,
            docs/THEME_N_DECISION_BRIEFS.md): bays forward to the Z 47.9 web, pivot to
            Z 109.73.  Issue #23 updated to the G1 per-bay envelope (2026-11-22).
            - [x] Lead slot re-sited to the ESC-B bay azimuth, ending at the F1 pocket face
                **CLOSED 2026-12-19 (Theme N triage):** superseded by the G1 lead re-clock (NAC-64-ESC-BAYS: motor 1 to ESC B power via the stage-1 conduit, motor 2 to ESC A power via the stage-2 slot, `lead_az` 78 / 210). Print and fit gates stay with NAC-64-ESC-BAYS.
                  (Z 160.25); B80 re-checked.
            - [x] PIVOT_Z_64 -> 109.73 via PIVOT-RC; hull re-bake; tilt-sweep (-5..+135 deg),
                **CLOSED 2026-12-14 (Theme N sweep, group B):** superseded: the pivot was re-converged on the built F1 design (PIVOT_Z_64_F1 107.25 mm, 2026-12-13; residual +0.03 mm), with tilt sweep and ledger.
                  OD-17 fairing and canonical nacelle-to-wing placement re-checks; AUW ledger.
            - [x] F1-B review fixes, 2026-12-06.
                  - **Bellcrank bosses:** Ø5.8 arm ends round the Ø1.8 M2 taps and a Ø6.1 hub
                    round the Ø2.1 pin, i.e. 2.0 mm walls (were Ø4.2 / Ø5.0, 1.2 / 1.45 mm). Ø6.0
                    ends touched the lug pedestals. Drive tool PASS with arms 2.9 + 0.6 and hub
                    3.05 + 0.6.
                  - **Bellcrank sweep:** the pocket cuts now sweep the printed plate itself
                    (`nsv_f1_bellcrank_at`: 3 mm thick, outboard of the r 39.3 pivot), not an
                    isotropic sphere sweep. The sphere sweep with the bigger ends had thinned the
                    floor to 0.93 mm.
                  - **Pocket-to-cartridge-bore wall: CLOSED 2026-12-07** (owner: "move the bellcrank
                    outboard but don't break the canonical mold line").
                    - Pivot r 39.30 -> 39.80 (+0.5 mm), output phase -0.05 rad to hold the ear
                      transmission at <= 60 deg.
                    - Drive tool PASS: sweep 113.8 deg; dead centre >= 21.5 deg; continuous margin
                      x1.44 closed / x2.64 open, worst 0.46; 6 V stall 1.84.
                    - The drive tool checks the bellcrank as the printed 3 mm plate (`plate_points`).
                      Under F1 the SCAD rod is the Ø4.6 ball link + Ø2.0 rod + Ø3.2 cup end, each
                      swept on its own.
                    - The whole-mechanism hull sweep is kept as service space only outboard of
                      r 36.7 (`NSV_F1_FLOOR_R`).
                    - Floor over the bore: 1.42 -> 1.99 mm as rendered (2.00 analytical; facet
                      resolution).
                    - Mould line: the moving envelope and the servo cover are 0 mm3 outside the
                      canonical OML; moving vs pod and cover are 0 mm3.
                    - ESC webs 3.05 / 3.05 mm. Pivot still converged at 106.3 mm.
                  - **Cam re-derived:** done 2026-12-06 (iris item above).
            - [x] Lateral (cross-axis) CG check, 2026-12-06: `nacelle_mass_cg_64.py` prints it.
                  - Stbd frame: X +1.27 mm (along the tilt axis), Y -0.90 mm (lever arm).
                  - Gravity moment on the tilt drive is at most 0.077 lbf.in (0.0086 N.m).
                  - ESTIMATE: ESC, cover and drive rows are placed at their azimuths; harness rows
                    are left out.
            - [x] Await the shorter-board layout from Open-Secure-ESC issue #23.
                **CLOSED 2026-12-19 (Theme N triage):** Open-Secure-ESC #23 closed 2026-12-13 after the 2026-12-07 envelope update and the 2026-12-13 final bay specs; the 70 A boards were placed and routed on the full rectangles (Open-Secure-ESC PR #35, merged 2026-12-07).
        - [ ] **NAC-64-ESC-BAYS — G1 four-bay layout built into the pod SCAD (S4.1/S4.2, 2026-11-22).**
            - [x] Power-bay part height 0.079 -> 0.104 in (2.0 -> 2.64 mm), owner 2026-12-06: "The ESC
                  needs 0.104 in of height for its isolators in bay B"; ESC A follows (one board
                  design, owner). Envelope 6.00 -> 6.64 mm in `ESC_BAYS` rows 0 and 2,
                  `nacelle64_esc_housing.ENV` and `esc70_design_f1.json` h_outer_power. The H1 housing
                  was regenerated and passes (wall over boards 1.9 mm). Boards clear both pods (0 mm3).
            - [x] Outer-face part cap 0.105 in (2.67 mm) in all four bays, owner 2026-12-07, per
                  Open-Secure-ESC #23 comment 7470992385 (RW-20 isolators ADM3057E/ADM2582E are 2.65 mm
                  max, 0.009 mm over the 2.64 cap). Envelope 6.64/6.65 -> 6.67 mm in every `ESC_BAYS`
                  row, `nacelle64_esc_housing.ENV` and `esc70_design_f1.json` (h_outer, h_outer_power
                  2.667). Both H1 housings (A and B) were regenerated and pass; covers and internals
                  references re-rendered.
            - [x] **ESC A takes the H1 housing (owner 2026-12-06, answering the finding below).**
                  - `nacelle64_esc_housing.py --esc A` builds `h1_esc_housing_a_64mm_solid.stl`:
                    2,285 mm3 proud, Z 54.8-159.3 (squared one wall aft of the power board), wall
                    over the boards 1.9 mm, boards outside 0, louvres clear. The ESC B solid is
                    unchanged (same volume).
                  - `ESC_BAYS` rows 0-1 cover column -> 1. The cover SCAD picks the housed pair and
                    solid by ESC (`h1_bays()`, `H1_SOLID_A`).
                  - All 8 covers: boards 0 mm3, servo cover 0 mm3, manifold NoError. Stbd covers vs
                    pod 0 mm3; port 0-1.46 mm3, the same kind as the port ESC B logic cover at HEAD
                    (1.22 mm3, mirrored stbd housing on the port scan, shells differ up to 3.8 mm).
                  - FIXED 2026-12-06: the loose 1.4 mm3 sliver on the stbd ESC A logic cover came from
                    an isolated 11.7 mm3 proud bump in the housing. The generator now drops proud
                    pieces under 20 mm3 (`SPECK_MM3`); the boards stay enclosed and the wall stays 1.9 mm.
                    The covers now subtract the pod last, so the port covers' 0.4-1.5 mm3 overlaps are
                    gone. All 8 covers: no loose bodies, boards 0, pod 0, manifold NoError.
            - [x] (resolved above) **FINDING 2026-12-06: the ESC A flat covers cut into the board envelope at the panel
                  edges.** Power cover 85.5 mm3 (r 41.1-43.4, Z 133-157; was 43.2 at 2.0 mm parts);
                  logic cover 10.5 mm3 (r 42.5-44.0, Z 80-87), unchanged. The same holds on F0, so
                  this dates from G1, not the shroud change. Measured with the reference envelopes
                  (`nacelle_internals_ref_64mm.scad`; flat panel corners). Owner decision: H1 housing
                  for ESC A, a local blister on the flat cover, or confirm that parts keep clear of the
                  panel edges.
            `nacelle_pod_64mm_tandem.scad` `ESC_BAYS` table (same rows as
            `tools/nacelle64_esc_housing.G1_BAYS`): ESC A power az 210 Z 111.1-157.4, ESC A logic
            az 268 Z 67.4-105.4 (flat covers); ESC B power az 78 Z 73.4-133.7, ESC B logic az 136
            Z 135.4-157.4 (H1 housings).  Panels 20 / 14 mm; envelope 6.0 / 6.65 mm.  Every bay
            gets the same pod geometry (window, 1.5 mm rebate, doubler, insert bosses; two boss
            rows on bays < 30 mm).  Render: watertight, 387,647 mm3; all four boards clear of pod
            material; visual check four sides.
            - [x] Cover 1.5 mm from the SLS material study (was 2.5 FDM-era); counterbore 0 --
                  M3 button heads 0.065 in (1.65 mm) proud (deliberate, quantified deviation).
            - [x] Discharge: per power bay, two stadium slots at the inter-stage station Z 96.54
                  (6.5 x 8.70 mm, same 95 mm2 throat; panel now 20 mm).  ESC A's power bay starts
                  aft of the cartridge front, so a 5.5 x 18.9 mm (104 mm2) channel outside the
                  sleeve-zone duct wall joins it to its ports.  Logic bays: no ports, no louvres
                  (ESTIMATE: logic dissipation low; REQUIRES the thermal model per bay).
            - [x] Dorsal shroud (`nsv_pod_adds`, Zone C) refilled 2,592 mm3 of ESC A's power bay:
                  the bay is now cut through the shroud too, and the flat cover restores the shroud
                  surface (flush where the shroud is up to 1.6 mm proud).
            - [x] Fold sector added to the bay footprint (loose 2.65 mm3 strip along the az 78
                  hinge on the thin ventral skin).  Residual loose bodies: 1.17 mm3 facet sliver
                  at r 37.2, az 211, Z 158-171 (two near-coincident cylinders aft of ESC A's seat
                  keep-out) and the pre-existing 0.76 mm3 body (az 319, Z 148-153) -- to clear
                  before the re-bake gate.
            - [x] Motor leads re-clocked (`edf_motor_mount_64mm.scad` lead_az 78 / 210, pod
                  `motor_lead_routes`): motor 1 -> ESC B power via the stage-1 conduit (open
                  Z 46-77.4), motor 2 -> ESC A power via the stage-2 slot (opens into the bay at
                  Z 119+). Stage-2 cartridge STLs re-exported for port and starboard on 2026-12-01;
                  print and fit gates remain open (S4.5).
            - [x] **Rev U STL export refresh (2026-12-01):** regenerated the 64 mm pods, stage-2
                  cartridges, nozzle print/preview meshes, servo previews/linkages/covers, and
                  separate A/B power/logic ESC covers. Superseded covers and nozzle print meshes
                  are recorded in `archives/README.md` and `archives/MANIFEST.md`. All 143 STL
                  files pass `tools/validate_stls.py`; the 19-file nacelle dependency closure
                  passes. FreeCAD export includes these parts; fit and flight-qualification
                  gates remain open. SLS orientation generation remains blocked by nine
                  pre-existing missing assignments outside the nacelle outputs.
            - [x] Cavity webs: forward bay-tied web 54.4 (asserted); aft web keeps 139.85.
            - [x] ESC A flat covers (`nacelle_esc_cover_64mm.scad`, RENDER_BAY 0 / 1 into
                  ESC_BAYS): watertight, ~5.7 / 5.6 g, no clash with the pod; louvres 11 x 1.2 x
                  18 mm = 237.6 mm2 gross (power only; `nacelle_esc_thermal.py` synced); screen
                  bonded flat (mesh rebate 0: a 0.6 rebate left 0.9 mm ribs, under the study
                  floor) -- mesh thickness vs the 0.4 mm clearance REQUIRES VERIFICATION.
            - [x] ESC A board corners into the cover clearance -- resolved as an OUTLINE, not a
                  corner nick (S4.4, 2026-11-23; item NAC-64-ESC-OUTLINE below).
            - [x] Motor-2 lead slot re-sited into ESC A's power bay (S4.1, lead_az 210).
            - [x] ESC B logic x stage-2 cartridge (19.4 mm3, S4.4): the cartridge's anti-rotation
                  key (KEY_ANGLES 150, 3 x 3 mm) reaches r 37.53 under ESC B logic's power panel,
                  7.8-10.8 mm from the hinge, Z 135.4-157.4, against the 37.2 mm mount radius.  It
                  sits in the 0.3 mm mount gap and the 1.1 mm bottom-side parts zone, not the PCB
                  (r 38.6).  Requirement on the board, not the airframe: **no bottom-side parts
                  7.3-11.3 mm from the hinge** on that panel (rib + 0.5 mm each side).
        - [x] **NAC-64-ESC-OUTLINE — the ESC board outline the G1 bays actually hold (S4.4,
            **CLOSED 2026-12-19 (Theme N triage):** the outline was measured, `ring_width_fit` was fixed (2026-12-14), the envelope was re-issued to Open-Secure-ESC #23 (2026-12-06 and 2026-12-07 comments), and the H1 housings (ESC A and ESC B) now give full panel rectangles.
            2026-11-23).**  `tools/nacelle64_esc_outline.py` (+ tests) measures each bay against
            the printed covers: rigid panels at nominal tilt, rays along the panel normal, allowed
            stack = distance to the cover's inner face - 0.4 mm clearance, usable width = the run
            from the hinge that holds the bay envelope.  Figure `docs/figures/nacelle64_esc_outline.png`.
            Per face: ESC A power (az 210) **1,440 of 1,564 mm2 (92 %)** -- signal panel tapers
            14 -> 7.35 mm over Z 132-157; ESC A logic (az 268) **1,035 of 1,292 mm2 (80 %)** --
            power panel 15.5-18 mm over Z 70-86, no board at Z 67.4-69 and on the power panel at
            Z 100-105; ESC B power and logic (H1 housings) **100 %**.
            Finding: `esc80_cooptimize.ring_width_fit` narrows a panel ring by ring by RE-TILTING
            it (tangent at its new centre); a rigid PCB keeps its tilt and loses the far edge.
            The optimiser therefore read ESC A optimistic: 1,499 / 1,223 mm2 per face vs 1,440 /
            1,035.  In its margin units that moves ESC A from power -0.65 / logic -1.78 mm to about
            **-2.4 / -7.3 mm** (ESTIMATE: area change x 2 faces / 2 (w_power + w_signal)).  ESC B
            unchanged.  The optimiser now also reports each bay's per-ring "profile".
            - [x] Fix `ring_width_fit` to the rigid-panel model (or retire it for this tool's
                **CLOSED 2026-12-14 (Theme N sweep, group A):** `ring_width_fit` now keeps the nominal tilt and cuts back the far edge (hinge corner fixed); test replaced with a rigid-panel case. Re-run on `esc70_design_f1.json`: "no usable bay span" before and after (the ESC-SKIN-RAY result stands); the as-built per-face outlines stay those of `nacelle64_esc_outline.py`, which already used the rigid model.
                  outline) and re-run the margins.
            - [x] Re-issue Open-Secure-ESC issue #23's envelope: ESC A outline (this table), ESC B
                **CLOSED 2026-12-19 (Theme N triage):** re-issued on Open-Secure-ESC #23: comment 7461210877 (2026-12-06) and comment 7470357602 (2026-12-07, which governs). Both ESC A bays are full rectangles under the H1 housings. The key-rib rule is recorded under NAC-64-ESC-BAYS (no bottom-side parts 7.3-11.3 mm from the hinge on ESC B logic).
                  full rectangles under the H1 housings, the key-rib keep-out, and the shortfall.
            - [x] H1 housings as ESC B's covers (2026-11-22, `nacelle_esc_cover_64mm.scad`
                  RENDER_BAY 2 / 3): the generator's housing solid
                  (`airframe/stls/nacelles/esc/h1_esc_housing_64mm_solid.stl`, reference input,
                  NOT_PRINT) + a 1.5 mm flange in each bay's rebate, standing 0.25 mm off the skin
                  outside the rebate; hollow = board + 0.4 mm swept 15 mm along the lift; M3
                  holes spotfaced to the skin.  TWO covers, not one: a single cover over both B
                  boards (58 deg apart) could not be lifted off in any direction (~200 mm3 board
                  interference); split radially midway between the boards.  Neighbouring covers
                  are partitioned (radial split unless panels overlap in azimuth, else Z-plane):
                  no cover overlaps another.  Louvres moved to the FOD-screen spec in the
                  generator: 1.2 x 18 mm slots, 3 mm pitch, forward field 4 + aft field 7 =
                  237.6 mm2 gross, bracketing the Z 96.5 ports (was 4 x 2.5 x 9.5 = 95 mm2,
                  mislabelled as outlets).  Checks: all four covers watertight, one body each,
                  0 mm3 into the pod; B covers 0 mm3 into board + 0.39 and lift off clean over
                  15 mm (<= 0.2 mm3); masses ~5.3 / 5.2 / 9.5 / 5.7 g (A pwr, A logic, B pwr,
                  B logic).  ESC A covers' only interference is the board corners (below).
                  The Rev-T cover pair was replaced by four per side (A/B power and logic) on
                  2026-12-01; cover fit and print-orientation gates remain open (S4.5).
            - [x] Cavity slivers + trunnion collar wall (NAC-64-HOLLOW-SKIN-2, S4.3); re-bake and
                **CLOSED 2026-12-19 (Theme N triage):** the cavity gate passed (0 open, 0 thin cells made by the cavity), the trunnion collar lip was built (1.99 mm), and every 64 mm part was re-baked 2026-12-13. The thin walls made by other cuts stay under NAC-64-HOLLOW-SKIN-2.
                  gates (S4.5).
        - [x] **NAC-64-ESC-KEEPOUT-FRAME — inboard / nav keep-outs were mirrored; G1's ESC A power
            **CLOSED 2026-12-19 (Theme N triage):** keep-outs fixed 2026-11-22, brief A superseded 2026-12-14, and the ESC A shortfall carried into #23 is gone: both ESC A bays are full rectangles under the H1 housings (Open-Secure-ESC #23, 2026-12-07).
            bay sat in the trunnion gear cavity (found 2026-11-22, S4.1).**  The bay optimiser
            (`tools/esc80_cooptimize.py`) works on the LEFT shell in the pod's render frame, where
            the inboard face (trunnion, disconnect bay; PYLON_SIDE +1) is az 0 and the nav light
            az 180.  The "Inboard/nav measured" keep-outs in `tools/esc70_design_f1.json` and
            `tools/esc_f1_pivot_iter.py` were 146-214 / 350-370 deg -- the starboard pod's
            azimuths, mirrored.  The CM07 servo keep-out (244-298) is symmetric and was right.
            Consequence: G1's ESC A power bay (az 336, Z 109.4-157.4) overlaps the trunnion gear
            cavity (Ø42.6 mm, X >= 36.8, at the pivot) by 0.136 in3 (2,229 mm3); the tilt pinion
            runs there.  ESC B is unaffected (H1-housed at 78 / 136, clear of both keep-outs).
            - [x] Fixed 2026-11-22: keep-outs moved to 326-394 / 170-190 in both files.  Re-run
                  (esc80_cooptimize, z_min 49.41): **ESC A re-sited to power az 210 (Z 111.1-
                  157.4), logic az 268 (Z 67.4-105.4)**, margin -1.78 mm (power -0.65, logic
                  -1.78; G1 had -0.94), centroid Z 110.3.  No clash with the gear cavity, CM07,
                  F1-B drive or cartridge; board + 1.5 mm flat cover leaves 102 mm3 of panel
                  corner outside the canonical skin (corner trim, S4.4).  H1 pivot Z 109.27 mm.
                  Inside the canonical skin the ventral sector (az 60-160) holds no bay at all,
                  so ESC B stays H1-housed.  `nacelle64_esc_housing.G1_BAYS` and
                  `esc_f1_pivot_iter.G1_ESC_Z` updated.
            - [x] ESC A's logic shortfall grows from 0.94 to 1.78 mm: carry into the issue #23
                **CLOSED 2026-12-19 (Theme N triage):** the H1 housings on ESC A (owner 2026-12-06) removed the trims; the 2026-12-07 envelope on #23 carries the full rectangle, 1,292 mm2 per face for ESC A logic.
                  envelope re-issue (S4).
            - [x] `tools/esc70_design.json` (OD-3, brief A) carries the same mirrored keep-outs;
                **CLOSED 2026-12-14 (Theme N sweep, group B):** superseded for bay positions by G1, as the item says; brief A is not re-cited.
                  brief A's bay figures were computed with them.  Superseded for bay positions by
                  G1; re-run brief A only if OD-3 numbers are cited again.
        - [x] **NAC-64-ESC-SKIN-RAY — BLOCKER (found 2026-11-22): the ESC bay tools read the
            **CLOSED 2026-12-19 (Theme N triage):** the ray fix is in, the owner chose H1 (2026-11-22), and the blister item below is closed.
            skin on the wrong side of the pod.**  `esc80_cooptimize.skin64()` and
            `nacelle_esc_bay_fit.skin_grid()` cast each ray from r 250 inward, through the axis,
            and kept the LARGEST hit radius, so skin(az) = max(skin(az), skin(az + 180)): the
            thin ventral skin (port az 45-150, r 40-44 mm) was read as the thick dorsal one
            (r 47-55 mm).  Verified ray by ray (cached value = far-side hit at every sample).
            Fixed (near-side hits only).  With the fix the optimiser finds NO usable bay for
            today's design or F1/G1: a 20 mm power panel at the 37.2 mm mount radius needs skin
            r >= 46.9 mm at its corner, which only the dorsal half (port az ~195-345) and a strip
            near az 0 offer.  Invalidated: the OD-3/A1 bay envelopes, brief G's G1/G2/G3 numbers
            and Open-Secure-ESC issue #23's envelope (ESC B's bays are ventral).  The as-built
            ventral bay (local az 68) is skin-tight: boards reach r 42.8 mm against a ventral
            OML of 42.9 mm (0.041 in3 / 40.9 mm3 of board outside the OML).  Owner decisions
            needed before the lead slot (task above) can be placed.
            - [x] Re-planned 2026-11-22: no layout fits inside the canonical skin (best 32 / 57 %
                  of the area per face, 270 F / 132 C).  Options in brief H (H1 G1 bays + ventral
                  blister 2.6-6.2 mm, recommended; H2 shrink; H3 bigger nacelle; H4 off-pod).
                  **Owner decision 2026-11-22: H1**, blister styled canonical from REF-CAD-003 /
                  REF-CAD-002.
            - [x] NAC-64-ESC-BLISTER: canonical-styled ventral blisters over ESC B's G1 bays;
                **CLOSED 2026-12-19 (Theme N triage):** the ventral blisters are the H1 housings, built as the ESC B covers (2026-11-22) and as the ESC A covers (owner 2026-12-06). ESC A corners are inside the housing rectangle. The ESC B logic x stage-2 cartridge clash was closed as a board rule (no bottom-side parts 7.3-11.3 mm from the hinge), recorded under NAC-64-ESC-BAYS.
                  ESC A panel corners trimmed; ESC B logic x stage-2 cartridge clash (19.1 mm3)
                  re-sited.
                  Generator 2026-11-22: `tools/nacelle64_esc_housing.py` (+ tests) -- plate
                  0.059 in (1.5 mm) + 0.4 mm clearance from the SLS material study (owner
                  2026-11-22: "use the thicknesses derived from the material studies";
                  docs/SLS_MIN_WALL_THICKNESS.md via tools/sls_min_wall.py, non-load-bearing
                  free-standing, span 20.8 mm -> process floor 1.5 mm), 1.083 in3, max 0.27 in
                  (6.8 mm) proud, Z 57.3-159.3 mm, no clash (nearest 0.94 mm to the F1 nozzle
                  housing / ring), ESC B covered.  Housings ~11.0 g (1.5 mm shell, ESTIMATE)
                  replace ESC B's two covers.
                  H1 pivot on the fixed pod (`tools/esc_f1_pivot_iter.py --basis --h1`):
                  Z 109.25 mm (109.30 with a 2.0 mm shell; pre-fix basis 109.70 = G1's 109.73).  Pod SCAD integration
                  waits for the G1 bays to be built (S4).
                  Concept done 2026-11-22 (brief H, `docs/figures/h1_esc_housing_canonical.png`):
                  faceted housings parallel to the board panels, 45/30/60 deg edges, panel lines,
                  4 louvres = 95 mm2 cooling outlets; 0.27 in max proud; no clash.  Next: repo
                  generator + pod SCAD integration, thermal check of the louvres, ground
                  clearance, cover seats/screws, ESC A corner trim.  The as-built ventral ESC cover already stands up to
                  11.5 mm proud of the canonical OML.
            - [x] Wall check of the as-built pod done 2026-11-22 -> NAC-64-HOLLOW-SKIN below.
        - [x] **NAC-64-HOLLOW-SKIN — CLOSED 2026-11-22 (S3 re-bake): source fixed, pivot
            re-converged to 118.2 mm, published pods re-baked.  (The "0 open / 0 thin" gate result is
            withdrawn: see NAC-64-HOLLOW-SKIN-2.)**
            Original finding: **the as-built 64 mm pod STLs had
            OPENINGS and thin patches in the outer skin.**  `tools/nacelle_hollow_profile.py`
            casts each ray through the axis and keeps the largest hit (same bug as
            NAC-64-ESC-SKIN-RAY), so its skin grid reads up to 0.39 in (9.8 mm) too large in
            936 of 2,304 cells and the committed cavity (`HOLLOW_R_*`, `HOLLOW_SKIN_*`) was cut
            to the opposite, fatter side's skin.  Checked on `nacelle_stbd_64mm.stl`
            (387,682 mm3, the published part): in 458 of 1,718 live cavity cells the cavity
            surface lies OUTSIDE the true skin, and 652 leave less than the 2.0 mm minimum
            (AGENTS.md sec. 7; design intent 2.5-8.0 mm).  On the real STL those 652 cells are:
            278 skin >= 2.0 mm (other keep-outs held material), 121 skin present but < 2.0 mm,
            54 open but closed by an ESC cover (the designed bay), and **199 open with nothing
            modelled closing them** (166 of them where the grid puts the cavity outside the
            skin).  Regions: ventral and flanks, Z 60-160 mm, local az 0-175 deg; forward
            dorsal, Z 25-55 mm, az 215-315 deg.  Tool `tools/nacelle64_hollow_skin_check.py`;
            map `docs/figures/nacelle64_hollow_skin_check.png`.
            Sections at Z 35 / 78 / 120 mm confirm the cavity floor (r 34.5 mm) exposed to the
            outside.  Port pod not checked separately (mirror; REQUIRES VERIFICATION).
            CAUTION: do not fly the pre-fix 64 mm pod STLs: the open belly exposes the cavity and
            wiring to the airflow and breaks the skin load path (aircraft loss; per AGENTS.md sec. 6
            a WARNING only if people are under the hover).  Note: do not print them either.
            (Issued as a WARNING 2026-11-22; re-graded the same day.)
            - [x] Source fixed 2026-11-22 (owner: "make it so"): near-side filter in
                  `nacelle_hollow_profile.py` (+ tests/test_nacelle_hollow_profile.py, red
                  before / green after); cavity regenerated (`--emit`) and swapped into the
                  flattened pod SCAD.  Render of the fixed source: skin check 0 cells < 2.0 mm,
                  0 open; exterior skin < 2.0 mm 8.25 % -> 2.48 % of samples, of which 44
                  samples (~0.3 % of the exterior, 1.34-2.0 mm, mostly Z 180-190) sit over
                  the cavity at canonical recesses finer than the 3 mm x 7.5 deg grid
                  (residual: denser grid or local margin at the re-bake).
                  Mass (nacelle_mass_cg_64): tilting group 1,112.5 -> 1,144.6 g per nacelle
                  (+0.071 lbm / +32.1 g; AUW +64 g), CG/pivot 118.86 -> 118.23 mm; hover
                  clearance, 3.0 in flight gear, +11.5 -> +10.9 mm (as-built nozzle).
            - [x] Re-baked 2026-11-22: PIVOT_Z_64 re-converged 118.9 -> 118.2 mm (residual +0.01,
                  gate 0.25); pods, trunnions and pinions re-staged (`prep_nacelle_64_bake.py`,
                  port = X-mirror of the stbd render) and re-baked (`bake_hull_frame.py`).
                  Published pods 416,815 mm3 = source render (S3 gate +/-0.1 %);
                  `validate_stls.py` 114/114 watertight; `check_datum_drift.py` PASS;
                  `check_nacelle_deps.py` PASS; `nacelle64_hollow_skin_check.py` 0 open / 0 thin;
                  assembly check unchanged except pod-side wire lengths (-0.7 mm);
                  `auw_ledger.py --write` then `--check` PASS: hover AUW 6,886.6 -> 6,951.1 g
                  (15.18 -> 15.32 lbm), T/W 1.38 -> 1.36.  The CAUTION above was lifted; the
                  print hold is carried as a Note by NAC-64-HOLLOW-SKIN-2.
        - [ ] **NAC-64-HOLLOW-SKIN-2 — S3 skin gate was a false pass (found 2026-11-22, S4
            code-review fix).**  The S3 check ray-cast only the cells the cavity GRID flagged
            (the grid is the model under test) and tested "open" against the canonical OML, so a
            pod surface recessed by another cut read as open and a real breach elsewhere went
            unprobed.  `tools/nacelle64_hollow_skin_check.py` now probes all 1,312 live cells,
            calls a cell open only when the ray leaves through the cavity, gates on cavity-
            outside-skin cells, and (with `--pod-nocavity`, the same pod rendered with
            `hollow_cavity()` commented out) separates cavity-made defects from other cuts.
            On the published (S3 re-baked) starboard pod:
            - Cavity-made, gated: 2 open cells, Z 3.25 in (82.6 mm) inboard, az 7.5 / 345 deg;
              2 slivers 0.012 in (0.31-0.32 mm), Z 82.6 mm az 180 deg (outboard, nav-light
              pocket edge, NAV_LIGHT_Z 79.1 mm, pocket Ø7 x 2.5 mm deep) and Z 86.2 mm az 7.5 deg.
            - Not made by the cavity (open or thin in the no-cavity render too): 21 designed
              openings (trunnion register bore, inboard, Z 107-130 mm; Z 61 mm inboard) and
              **34 walls below the 2.0 mm rule** -- inboard face az 345-22 deg, Z 68-130 mm,
              0.58-1.68 mm (trunnion collar / boss-shave region); ventral-inboard az 52-67 deg,
              Z 82-104 mm, 0.17-1.39 mm (ESC bay rim).
            Map: `docs/figures/nacelle64_hollow_skin_check.png`.
            Note: the S3 statement "skin check 0 open / 0 thin" above is withdrawn; do not print
            the 64 mm pods until this item closes.  (Issued as a WARNING; re-graded 2026-11-22 per
            AGENTS.md sec. 6: a print hold is not a hazard to people.)
            - [x] S4.3 2026-11-22, on the G1 pod source: **cavity gate PASS** (0 open, 0 thin
                  cells made by the cavity; 40 cells closed by the four G1 covers).
                  Attribution fixed in `nacelle64_hollow_skin_check.py`: a no-cavity ray that
                  leaves > 1.0 mm inside the canonical skin is "open" (the old test only asked
                  for solid past the duct wall, and blamed the cavity for the OD-17 breach, item
                  below); thin cells that are open without the cavity are attributed to that
                  cut; a ray meeting the outer surface > 60 deg off its normal is "grazing", not a
                  wall.  Of the original 4 "cavity" cells: the 2 inboard open cells and the Z 86.2
                  thin cell are the OD-17 breach; the outboard Z 82.6 cell was the cavity under a
                  narrow canonical recess (Z 82-87, about +/-4 deg, skin r 40.25) next to the
                  nav-light pocket -- fixed by `nav_pocket_keepout()` (recess Ø + 2 mm, 2.0 mm
                  floor, run aft to Z 90).
            - [x] Trunnion collar lip (owner "carry on" on the recommendation): the Ø42.6 gear
                  cavity ran 1.5 mm short of the flange seat face (1.0 mm along the oblique).  It
                  now ends `TRUNNION_LIP` 2.0 mm short and the register bore starts there:
                  lip 1.99 mm measured.  Trunnion clash re-check at S4.5.
            - [ ] The ray method cannot settle the remaining "< 2.0 mm walls made by another
                  cut" (44 cells): radial rays graze window edges and pocket rims, and the
                  inscribed-sphere and surface-normal measures fail at sharp edges (both read
                  ~0 on every ESC window edge).  Run a real wall-thickness analysis (voxel / SDF,
                  or the service bureau's DFM) on the re-baked pod before release.  Candidates:
                  ESC A logic window edges (az 247-307, Z 64-86), ESC B power signal-side edge
                  (az 45, Z 82-115), outboard skin over the nav channel (az 180, Z 104-122,
                  ~0.4-1.0 mm), inboard skin over the OD-17 channels (az 345-22, Z 68-100).
                **2026-12-14 sweep, voxel screen run** (`tools/nacelle64_voxel_walls.py`, stbd, 0.1 mm): real
                thin clusters, thickness = 2 x inscribed radius: ESC A logic window 0.45 mm at az 274 / r 36.6 /
                Z 68.5 (8.9 mm3) and a < 0.8 mm lip near az 254 / Z 75 (32 mm3); nav channel at Z 113, 0.4-1.0 mm
                across az 170-190 over the full radius; inboard over OD-17 0.75 mm at az 349 / Z 81 (the known
                breach, Brief I); ESC B power edge 0.40-0.60 mm at Z 90-101. Clusters on the crop azimuths and
                small rim clusters can be artifacts (see the tool's LIMITS). Still open: fix with the pod owner,
                then the service bureau's DFM as the release check.
        - [x] **NAC-64-OD17-BREACH — the OD-17 wire channels break through the inboard skin
            (found 2026-11-22, S4.3; pre-existing since the 2026-11-11 channels).**  At Z 3.11-
            3.39 in (79-86 mm), az ~345 and ~7.5 deg, the four 10 AWG channels (Ø6.5 mm,
            `od17_wire_channels()`) run at r 40-43 mm where the canonical skin is ~43 mm: the
            channel void is open to air, with or without the cavity (point tests on no-cavity
            renders before and after G1 agree).  The annulus there is 8.5 mm (duct wall r 34.5 to
            skin r 43) against 9.5 mm needed (channel 6.5 + 1.5 mm walls).  Options: a local
            fairing on the inboard face over the run (OML departure, under the wing-root
            junction?), re-routing the fan-out where the skin is deeper (az 0 +/- 4 deg reaches
            r 45), or a smaller conductor bundle.  Owner decision (OD-17 is an owner decision).
            Owner Decision Brief I (`docs/THEME_N_DECISION_BRIEFS.md`, re-issued 2026-11-23 after
            the adversarial review): at H1 only ESC A + is open (7.4 mm, through a vestigial socket
            in the canonical shell, Y -6.5..+2.5, Z 69-77.5); ESC B - has 0.54 mm at Z 70.  Recommends
            X3, filling the socket and a continuous ESC B - pad, Z 68.1-81 (~0.9 g, <= 0.96 mm proud;
            two review cycles).  OWNER DECIDED
            2026-11-28: X3, an OD-17 amendment; skin non-load-bearing (1.5 mm floor); built at S4.5.
            - [x] X3 socket fill + ESC B - pad in the pod SCAD (eefc73a, 2026-11-28); radial skin
                  >= 1.56 mm, no open length. CLOSED 2026-12-19 (PR 339): both-sides re-measure on
                  the re-baked FDM pods (tools/nacelle64_od17_skin_check.py, across-channel, not radial).
            Re-measure: no opening; ESC B + skin was 0.040 in (1.01 mm) at Z 3.11 in, so the X3 pad
            now covers all four feeds to Z 92 (0.014 in proud max).  Min skin now 0.063 in (1.60 mm)
            ESC B +, 0.064-0.068 in the others, all >= the 0.060 in floor; port = exact mirror.
            CAUTION withdrawn: skin closed over the 10 AWG feeds. Owner 2026-12-20: keep non-load-bearing, 0.060 in floor.
            (Issued as a WARNING 2026-11-22; re-graded the same day; withdrawn 2026-12-19.)
            - [x] FRAME fix 2026-11-22: the check read the STBD cavity grid against the SCAD's
                  default render, which imports the LEFT shell and cuts HOLLOW_*_PORT (the two
                  grids differ by up to 12.7 mm unmirrored).  `--side` added (default PORT);
                  counts above are from the corrected run.  The H1 housing generator moved to
                  the same render frame (left shell, port-frame bay azimuths); geometry
                  unchanged, mirrored.
        - [ ] **NAC-64-SERVO-RAIL — 6 V rail all-stall 6.24 A with two CM07s (2026-11-21; corrected 2026-12-14).**
            `docs/POWER_DISTRIBUTION.md` section 3.3 total 4.2 A + 2 x 0.67 A exceeds the BEC's 5 A
            continuous (inside the 7 A / 100 ms burst).  Size the F_NOZ fuses and confirm the burst
            window; add the nozzle servos to the section 3.3 table.
            **2026-12-14 sweep:** table rows added (2 x CM07; all-stall 6.24 A, not 5.53: the older
            figure missed the third cargo SG90); F_NOZ sized at 1 A slow-blow
            (ESTIMATE). Still open: pick the fuse part (BOM row) and set the servo stall timeout under
            100 ms on the bench.
        - [x] **NAC-64-SERVO-PAIR — the nozzle-servo power pair is not in the spar-bore census.**
            The F_NOZ pair (0.67 A stall) must cross the tilt joint with the 4 x 10 AWG, signal and
            nav conductors; add it to the census and the OD-17 wire checks.
            **2026-12-20, owner option A: one lead per free spar lune (CLOSED).** The centre void traps a
            lead (nav lead hit ESC A- by 2.17 mm), so servo data (ventral), servo power (fore) and the ESC
            command 2-pair, CAN-FD + RS-485 (aft) each take a wall lune, MAX OD 0.087 in (2.2 mm), with their own 0.094 in
            pod channel to the feed galleries (leads laid loose there and in the A logic bay: ASSUMED) and
            a 0.197 in stub to the servo pocket. `tools/nacelle64_lune_leads.py` PASS (bends >= 0.339 in);
            `--stage wires` LUNE OK (bore gap 0.041 in over the sweep). BOM WIRE-26AWG-NSV-PWR (26 AWG
            ASSUMED, OD UNVERIFIED); pods re-baked. Fuselage legs: Theme H with FEED-10AWG-FUSE.
        *Original entry:* DESIGNED + FIT-CLOSED 2026-10-04
        (Claude Opus 5.5; owner decisions: servo in the canonical dorsal spine,
        bellcrank, fixed shroud on the pod, slide-off nozzle module, KST X06,
        "any height increase must be a resizing of the canonical dorsal shroud").**
        - 2026-11-19, owner D-SV-1: the servo is the KST CM07 (REF-ACT-006; BOM SERVO-KST-CM07, replaces SERVO-KST-X06). `tools/nozzle_servo_linkage_64.py` regenerated the params on the CM07 (20.5 x 7.5 x 19 mm, 0.1765 N.m at 6.0 V): PASS; the shroud resize is unchanged. The servo pocket in `nacelle_nozzle_servo_64mm.scad` follows NSL_SERVO; re-render and re-check it before printing. Plan `docs/plans/2026-11-16-001-feat-nozzle-servo-selection-osc-integration-plan.md`.
        Drive: KST X06 [REF-ACT-005] flat in the spine (shaft Z 144, az 280,
        4 mm horn ±45°) -> link -> bellcrank on a radial Ø2 pin (az 266, Z 179,
        r 42.7; arms 4.6/14) -> 18.7 mm rod -> ring ear ball. Single source
        `tools/nozzle_servo_linkage_64.py` -> `nozzle_servo_linkage_64_params.scad`.
        Ear 7.9 N stall / 3.7 N holding vs 2.0 N spring (flap allowance 1.7 N,
        PENDING-U8). Shroud: `tools/dorsal_shroud_resize_64.py` — canonical
        dorsal shroud ×1.45 in height, tail stretched 4.3× aft of Z 174 (crest
        +2.02 mm), chosen by /ce-optimize run nds-1 (14 experiments). Fit
        (manifold3d): drive inside OML 0, shroud vs housing 0, drive vs housing
        0, ring vs linkage 0/0, stops engage, nozzle slide-off 0.
        - [x] **SERVO-01.a** — pod + nozzle + cover + bellcrank re-render, bake,
            **CLOSED 2026-12-14 (Theme N sweep, group B):** done in S5/S6: every 64 mm part re-rendered and re-baked, pivot re-converged, census and gates re-run (2026-12-13).
            mass/CG (PIVOT_Z re-converge), census re-run.
        - [x] **SERVO-01.b** — CLOSED 2026-11-28 by the published KST CM07 sheet (owner direction: use
              the published specifications; sheet 2026-05, `avionics/datasheets/kst/`, extraction
              `avionics/datasheets/extracted/KST_CM07.json`, REF-ACT-006).
              - **Confirmed:** body 20.5 x 7.5 x 19 mm; torque 1.80 kgf*cm at 6.0 V; the
                performance chart's continuous zone ends ~0.45 kgf*cm at 7.4 V.
              - **New from the drawing:** shaft 4.99 mm from the body end, on the centreline (the
                tools had 4.5); lugs 28.5 mm over x 1.2 mm thick, top 13.4 mm above the base, with
                Ø2 holes on 24.5 mm; spline 2.7 mm proud.
              - **Consequence:** `tools/nozzle64_f1_drive.py` now FAILS on 3 bellcrank-arm samples
                inside the 0.6 mm case clearance (clean at 4.5, first hit at 4.7). Fix with the
                F1-B review fixes: shift the servo or the bellcrank about 0.5 mm. The pocket
                (`nsv_servo_body`) also needs the lug envelope and 2 screw bosses.
              Original: verify KST X06 + BMS dims/torque on physical units
            (REF-ACT-004/005 are secondary sources).
        - [ ] **SERVO-01.c** — U8 bench: flap load at the ball <= 1.7 N, spring
            cam-out with servo seized (KTD3 fail-open), refit with servo at open.
        - [x] **SERVO-01.d** — plan 2026-09-28-001 KTD2/KTD5/U4 text: record KST
            **CLOSED 2026-12-14 (Theme N sweep, group A):** superseded notes added to KTD2 (CM07, not X06/BMS-101DMG), KTD5 (dorsal spine pocket, F1-B bellcrank at az 275.9 / Z 137.35) and U4 (F1 pocket, forward-tongue cover, J1a).
            X06, spine station and bellcrank (supersedes "forward of the ring").
    - [x] **NAC-64-NOZ-RET — RESOLVED 2026-10-04:** nozzle is a slide-off module:
        3 mm throat spigot in the sleeve bore, 2 key lugs (30/150), 2 captive M3
        screws through the fixed shroud into housing bosses (az 302/316);
        forward-open notch + axial-entry ball cup, so no linkage part is handled.
    - [x] **NAC-64-NOZ-MOULD — RESOLVED 2026-10-04:** the step at the joint is
        covered by the resized canonical dorsal shroud (owner rule); the lower
        housing step remains a recorded deviation vs the boat-tail skin.
    - [x] **NAC-64-NOZ-LINK — SUPERSEDED 2026-10-04** by
        `tools/nozzle_servo_linkage_64.py` (64 mm drive, single source).
    - [ ] **NAC-64-GW-V2 — dedicated nozzle-servo gateway per nacelle (owner
        2026-10-03: "give the servos their own bus gateways instead of reusing
        the tilt sensor ones" = plan D-NZ-1 -> V2).** Spec + board doc + tray
        (plan U6), placement follows NAC-64-SERVO-01.
    - [ ] **CENSUS-01 — first airframe joint census (2026-10-04,
        plan 2026-10-03-002).** 38 placed parts, 703 pairs, 56 interfaces,
        22 CLASH (to triage one by one in docs/AIRFRAME_JOINT_REGISTER.md).
        Symmetry about the measured centre plane: wings SYNC (0.00); DESYNC:
        tilt brackets 1.22 mm (= 2 x the cargo layout's X_CL -169.85 vs
        measured -169.241), cargo doors 2.25 mm, stbd tilt worm/wheel/brake
        guide ~90 mm (T5_STBD_DX copy misplaced — explains Tilt_Wheel_Stbd vs
        Wing_Stbd 2788 mm3 with no port twin). Census must export a symmetric
        tilt pose (assembly default is stbd 90 / port 0).
        **2026-12-14 sweep:** not runnable in the cloud container: `export_assembly_meshes.py` needs FreeCAD
        (`freecadcmd`), which this container's package sources do not carry. Run it where FreeCAD is
        installed (the owner's workstation), then triage here. The joint register now lives in
        `current-specification/joint_register.json` (`docs/AIRFRAME_JOINT_REGISTER.md` no longer exists).
    - [x] **NAC-64-GEOM-02 — ESC cooling ports — CLOSED 2026-11-21 (S4, Claude Opus 5.5).**
        Moved, not matched: a sleeve port would open the duct at the rotor-2 tips.  The four
        stretched axial ports (Z 94.8-106.8 + 5.5 mm apex) put the aft two on the stage-2
        cartridge wall (Z >= 103.7).  Now two round-ended slots side by side across the power
        panel at Z 96.54 mm, 0.22 x 0.39 in (5.5 x 9.82 mm), 1.5 mm web: total throat 95.0 mm2
        (= the old 4 x 5.5 mm), so the aspirated circuit in `tools/nacelle_esc_thermal.py` is
        unchanged (K = 3 still ASSUMED; bench or CFD per section 1.1.3.8).  No teardrop apex
        (SLS).  Parse-time asserts keep the slot inside the bay floor, 1.0 mm ahead of the
        cartridge and inside the panel; ray check: all four open from the duct to the bay.
    - [x] **NAC-64-GEOM-03 — ESC cover from the scaled skin — CLOSED 2026-11-21 (S4).**
        New `nacelle_esc_cover_64mm.scad` includes the pod wrapper and builds each cover from the
        pod's own `ESC_SKIN` / `hollow_zs()` / footprint, so cover and rebate share one source.
        Four handed covers published at `airframe/stls/nacelles/esc/` (baked with their pod's
        placement): watertight single bodies, 0.0164 lbm (7.43 g) each.  Roll-up row now
        MEASURED (4 per nacelle, conservative, see NAC-64-BAYB-SHROUD).  Fit gate:
        `tools/nacelle64_esc_bay_check.py` -- cover A seats with 0 mm3 overlap on both pods;
        **cover B does NOT** (NAC-64-BAYB-SHROUD below).
    - [x] **NAC-64-BAKE-F32 — baked ESC cover not watertight (CI STL validation, PR #326) — ROOT CAUSE
        FIXED 2026-12-14.** The binary STL write rounds to float32, which merged near-coincident
        vertices in `nacelle_esc_cover_64mm_stbd_b_power` (96 zero-area slivers; the render is
        watertight in float64). `tools/bake_hull_frame.py` `weld_float32()` now drops those slivers
        on every bake and refuses a write that would fail `tools/validate_stls.py`; tests in
        `tools/tests/test_bake_hull_frame_weld.py`. Full `make -B stls` re-bake (scratch worktree,
        F1): make OK, 153/153 STLs pass the validator; slivers removed from six covers, both pods and
        both nozzle previews.
    - [ ] **NAC-64-ESC-COVER-RENDER — two cover renders carry non-manifold edges in the SCAD output
        itself (found 2026-12-14).** `nacelle_esc_cover_64mm_port_a_logic_print.stl` (6 edges used
        4 times, 1 used 6 times) and `..._stbd_b_logic_print.stl` (2 used 4 times), in float64 before
        any bake: solids meeting along an edge in `nacelle_esc_cover_64mm.scad`. Both pass the CI rule
        body by body; fix the touching geometry (overlap or gap the solids) at the next cover change.
    **2026-12-14 sweep (isolated):** removing the bosses, counterbores, bay footprint, cover partition
    or the shroud union leaves the same 7 edges, so they come from `cover64_shell()` itself: the
    offset skin grid (`offset_grid(ESC_SKIN, d)` / `grid_solid`) self-touches near port r 46 mm,
    Z 72-75 and stbd r 39.5 mm, Z 140. Fix in the shared grid code with the pod (a 0.02 mm
    shroud-clip shift was tried and changed nothing).
    - [ ] **★ NAC-64-BAYB-SHROUD — DECIDED 2026-11-21 (owner, brief A option A1): build the pod to
        the 70 A ESC requirements, i.e. the OD-3 four-bay layout (two hinged bays per ESC) from
        `tools/esc80_cooptimize.py` on `tools/esc70_design.json`; implementation open (bays,
        doublers, eight covers, discharge slots, webs, lead routes).** Original finding: ESC bay B
        is filled by the resized dorsal shroud (found
        2026-11-21, S4; the measured form of NAC-64-ESC-80A.l).** Bay B (hinge az 248) lies under
        the nozzle-servo spine extension (`nsv_pod_adds()`, Zone C, added AFTER the bay cut), so
        the pod has no open window there: the bay-B cover overlaps the pod by 0.232 in3
        (3,795 mm3) port and 0.227 in3 (3,713 mm3) stbd over its whole footprint (az 221-290,
        Z 85-142.5).  ESC B has nowhere to go until bay B is re-sited or the shroud is cut for it.
        **Owner decision** (it moves an ESC bay against the canon-shroud rule of 2026-10-04).
        **Brief 2026-11-21:** `docs/THEME_N_DECISION_BRIEFS.md` brief A (recommends A1: build the
        OD-3 four-bay layout; one bay per ESC is 73 % of the outline a 70 A ESC needs).
        Related: the roll-up counts 4 covers per nacelle (70 A, two bays per ESC,
        `esc70_design.json`) while the pod cuts 2 bays (68 / 248) -- decide the bay count with it.
    - [x] **NAC-64-LEAD-AZ — BUILT 2026-12-06 (S5).** `bay_az()` and the signed half-angles
        `esc_a_pow()` / `esc_a_sig()` (pod SCAD, `esc_side()` from PYLON_SIDE) give the -1 pod
        azimuth 180 - a with every tangential offset reversed. Bays, bosses, discharge ports and
        channel, seat keep-out, lead routes (`motor_lead_routes`, no longer -a) and
        `edf_motor_mount_64mm.scad` `lead_az()` follow. In the covers, `cover_split()` works in the
        +1 frame, and the H1 housing import is mirrored on -1. Result:
        - The +1 pod is unchanged: 386,874.1 mm3 before and after.
        - The -1 F0 pod against the X-mirror of +1 differs by 1,240 / 1,098 mm3 (shell scan
          asymmetry). The old port differed by 44,917 / 54,128 mm3.
        - The -1 pod is 387,015 mm3, against 377,664 published.
        - F1 port (P2-4): watertight; differs from the mirrored stbd by 1,083 / 924 mm3, spread
          evenly in azimuth.
        Ports, covers and the port stage-2 cartridge re-publish at the S5 flip.
    - [x] (was) **NAC-64-LEAD-AZ — DECIDED 2026-11-21 (owner, brief B option B1): enforce the X-mirror
        rule (port azimuth = 180 - starboard) for every ESC feature: bays, discharge slots, lead
        conduits and slots, lead vanes and covers; re-render the port stage-2 cartridge.
        Implementation open.** Original finding: port stage-1 lead conduit misses the port bay
        (found 2026-11-21).
        `motor_lead_routes()` places the conduit at `PYLON_SIDE x 68` (port: 292 deg) and the
        lead vane in `edf_motor_mount_64mm.scad` follows it, but `ESC_BAY_AZ` = [68, 248] is NOT
        mirrored, so the port bays are cut at 68 / 248 (baked covers confirm: port cover A low
        outboard, stbd cover A low inboard).  On the port pod the conduit ends in the cavity
        ~44 deg from the nearest bay.  NAC-64-ESC-80A.l reads "248 (port 292)", i.e. mirrored
        bays were intended.  Decide the mirror rule with NAC-64-BAYB-SHROUD, then make the bays,
        lead routes, lead vanes and covers follow one convention.  **Brief 2026-11-21:** brief B
        (recommends B1, X mirror a -> 180 - a; B2 leaves A324 0 of 42 mm on the stbd pod).
    - [x] **NAC-64-VANE-WIND — stator vanes were inside-out — FIXED 2026-11-21 (S3).**
        `vane_solid()` in `edf_motor_mount_64mm.scad` listed faces opposite to OpenSCAD's
        polyhedron convention (-8,578 mm3 for the 11 vanes with the manifold backend, which
        dropped the stage-1 stator from the pod and pinched the vane roots).  CGAL silently
        re-oriented them, so the published stage-2 cartridges were already right (58,668 mm3,
        re-rendered identical).  Faces reversed; plate + vanes 10,390 mm3 in both kernels.
    - [ ] **NAC-64-SPECK — one zero-volume sliver in the stbd pod (2026-11-21).** A 4-face lens
        (0.38 mm2 surface, ~0 mm3) floats 0.1 mm inside the cavity's outer surface at nacelle-
        local (-34.3, 23.3, 86.3); it comes from the cavity grid grazing (removing
        `hollow_cavity()` removes it), wall there 0.11-0.15 in (2.8-3.8 mm).  Passes
        `validate_stls.py` (watertight).  Remove it at the next cavity edit; the ESC doubler lap
        of the same day removed 32 others like it.
    - [x] **NAC-64-GEOM-04 — hull-frame bake — DONE 2026-10-03 (Claude Opus 5.5).**
        `tools/bake_hull_frame.py` 'Nacelle64_*' / 'Trunnion64_*' / 'TiltPinion64_*'
        are DERIVED, one rule both sides: tilt axis = level spar line Y 21.000 /
        Z 66.851; pod pad seat (local ±53.84) on each wing's measured pad face
        (port +6.700 / stbd -345.182) -> Px +60.540 / -399.022, mirrored about the
        measured centre plane -169.241 (bake verified mirror-exact). Staged by
        `tools/prep_nacelle_64_bake.py`; `serenity_assembly.py` NACELLE_GEN = 64
        (PIVOT_Z 109.7, NOZZLE_RING_Z 187.86, trunnion tilts, pinion wing-fixed;
        50 mm sleeves/iris reported as COVERAGE GAPs). Re-sweep after the bake,
        both sides, tilt -5..140: pinion/shaft vs pod/trunnion all 0 mm3.
    - [x] **WING-T6-BORES — spar and shaft bores SLOPED (found by the joint
        census work 2026-10-03, PRE-EXISTING; owner chose 1 deg dihedral).**
        spar_bore() hulled root-midline to tip-midline discs: 1.458 mm slope vs a
        straight Ø20 spar in a LEVEL socket with 0.2 mm/side clearance (could not
        assemble); tilt_shaft_bore() sloped 2.66 mm (and so was not parallel to
        the tilt axis). Fix: WING_DIHEDRAL = 1.45775 (= root - tip midline,
        asserted), shaft bore level on the root datum (WING_SHAFT_Z 69.09),
        spar_tip_y() now includes the dihedral (pad/pocket/jog were 1.46 mm low),
        pad lobe C on the shaft. Re-baked wings: spar Z 66.840 / shaft 69.080
        level both sides, walls >= 0.79 / 1.69 mm. Tip centre distance 25.698
        (+0.098, ~0.07 mm backlash); pod relief/trunnion slot re-derived
        (azimuth 5.0 deg). OPEN: nav and AK7455 conduits still camber-following
        (flexible runs; walls to be confirmed by the census).
    - [x] **NAC-64-GEOM-05 — gates on the 64 mm pod — CLOSED 2026-11-21 (S3/S4).**
        Mass/CG: `nacelle_mass_cg_64.py` reads `PIVOT_Z_64` (single source; the prep, assembly
        check, tilt-joint context and FreeCAD assembly read it too).  Trunnion fit:
        `nacelle_trunnion_fit.py` no longer exists; its job is `nacelle64_assembly_check.py`
        (static: only the accepted 12 mm3 pod x cartridge rib contact; sweep -5..135 deg: pod
        in the pinion sweep 0 mm3, trunnion x pinion <= 26 mm3 = tooth phase; wires: all four
        OK, tightest bend 0.650 in (16.50 mm) = 3 x OD; bay: floor 91 % solid, mouth clear).
        ESC bay: the 50 mm siting search is settled for 64 mm by OD-3; its T9 cover gate and the
        window section modulus now live in `tools/nacelle64_esc_bay_check.py`.
    - [x] **NAC-64-ASM-01 — CLOSED 2026-11-07 (owner OD-1: option A, cartridge 0.12 in (3 mm)
        shorter; implemented by Claude Opus 5.5).** `edf_motor_mount_64mm.scad` Z_AFT =
        P64_Z_NOZ − NZ_SPIGOT_L (0.12 in (3 mm)), aft face Z 7.72 in (196.1 mm), which is what
        `nacelle_nozzle_iris_64mm.scad` already assumed ("the stage-2 cartridge ends 3 mm
        short for it"); the cartridge SCAD had never followed. Both STLs re-rendered:
        3.64 in (92.43 mm) long, watertight, 3.58 in³ (58,668 mm³), 0.144 lbm (65.1 g), was 0.147 lbm (66.9 g);
        the retention inserts move with the aft face, the throat spigot bears on it.
        Re-check: cartridge x nozzle_throat 0 in³ (0 mm³) on both pod renders. Ledger hover AUW
        14.12 lbm (6,403 g, was 6,405 g); nacelle CG 4.69 in (119.15 mm), pivot residual
        +0.372 in (+9.45 mm, was +9.58; NAC-64-PIVOT-RC open). BOM synced. Figure:
        `docs/figures/nacelle64_od1_spigot_cartridge.png`.
        *Finding as recorded:* The throat's 0.12 in (3 mm) spigot (r 1.26–1.48 in (32–37.5 mm),
        z −0.12..0 in (−3..0 mm)) occupies the same annulus as the aft 0.12 in (3 mm) of the cartridge, which ended at Z 7.84 in (199.1 mm) = P64_Z_NOZ.
        Both sides. The exit (static overlap cartridge x nozzle_throat = 0 in³ (0 mm³)) is met.
    - [x] **NAC-64-ASM-02 — RETRACTED 2026-11-07 (my sign error, Claude Opus 5.5).** The
        first assembly check reported 0.137 in³ (2,237 mm³) of pod material in the wing-pinion
        sweep, first contact at ~15° tilt. The tool tilted the exhaust up instead of down, so the
        pinion swept the wrong side of the pod. With hover = exhaust down (`tilt_matrix`), the
        pod material inside the pinion sweep is 0 in³ (0 mm³) on both pods, tilt −5…135°, and the
        pod's `tilt_drive_relief()` channel contains the whole sweep, as NAC-64-GEOM-04 / T6
        recorded ("+theta sign corrected"). Trunnion-ring vs rigid pinion overlap ≤ 0.0016 in³
        (26 mm³) at any angle is tooth phase, not a clash. Lesson:
        `docs/solutions/workflow-issues/a-recorded-route-or-clearance-goes-stale-when-its-part-changes.md`.
    - [x] **NAC-64-ASM-03 — CLOSED 2026-11-08: ESC disconnect bay floor, inserts and mouth
        (found 2026-11-07).** **DECISION 2026-11-08 (owner): bay stud insert 0.138 in (3.5 mm)
        long, bay-specific (`ESC_DISC_INSERT_L`; the shared `M3_INSERT_L` stays 6.0 mm for the
        ESC-cover and collar inserts); restore the floor as a cavity keep-out slab behind the
        pocket; open the pocket mouth through the pylon skin.** Implemented (Claude Opus 5.5):
        `esc_disc_floor_keepout()` in `hollow_cavity()`, pocket cut `ESC_DISC_SKIN_CUT` 0.24 in
        (6 mm) past the nominal face, SCAD assert on the 0.079 in (2.0 mm) minimum wall. Both pods
        re-rendered 2026-11-08 (`tools/nacelle64_assembly_check.py --stage bay`): floor 91 % solid
        (0.063 of 0.069 in³ (1,033 of 1,138 mm³); the rest is the four insert bores), 0 in³ (0 mm³)
        of material in the pocket mouth, insert-to-bore wall 0.091 in (2.31 mm) inner / 0.154 in
        (3.92 mm) outer studs, on both sides; static, sweep and pinion checks unchanged (clear).
        Pod +0.0055 lbm (+2.5 g) stbd, +0.0035 lbm (+1.6 g) port (render vs render). With the studs
        moved from the pivot to the bay in the roll-up (`STUD-M3-BRASS` now in the NACELLE set of
        `tools/auw_ledger.py`), nacelle CG 4.69 → 4.67 in (119.15 → 118.74 mm) stbd, pivot residual
        +0.372 → +0.356 in (+9.45 → +9.04 mm), hover arm +0.016 in (+0.4 mm); the published pod STL
        (and so the AUW ledger) gets the +2.5 g only at NAC-64-REBAKE (OD-4). BOM `STUD-M3-BRASS`
        updated. Insert pull-out still unverified (allowables `insert_pullout`). Figure:
        `docs/figures/nacelle64_bay_stud_after.png`. The 1.18 × 0.55 × 0.24 in (30 × 14 × 6 mm) pocket is cut
        (0.0015 in³ (24 mm³) left in it), but the 0.12 in (3.1 mm) behind its floor plane is empty (0.0009 in³ (15 mm³)), so the four M3 stud
        inserts have nothing to seat in, and ~0.042 in³ (690 mm³) of 0.04 in (1 mm) skin covers the
        pocket mouth on the pylon face. The hollowing removed what the bay module
        assumed. Exit: stud bosses present; mouth open; re-run the tool.
        *Design arithmetic, corrected 2026-11-07 (not yet fixed; figure
        `docs/figures/nacelle64_bay_stud_interaction.png`).* Pocket floor X 1.48 in (37.6 mm); duct wall
        outer r 1.36 in (34.5 mm); flow bore r 1.26 in (32 mm); studs at Y ±0.15 and ±0.44 in (±3.75 and
        ±11.25 mm). A restored floor slab is 0.12 in (3.1 mm) thick at Y = 0, so floor + duct wall is 0.22 in
        (5.6 mm). Wall left between an insert's bottom and the flow bore, inner / outer studs:
        6.0 mm (0.236 in, today's `M3_INSERT_L`): −0.007 / +0.061 in (−0.17 / +1.55 mm), so the two inner
        studs breach the bore; 4.0 mm (0.157 in): 0.072 / 0.135 in (1.82 / 3.44 mm); 3.5 mm (0.138 in):
        0.091 / 0.154 in (2.31 / 3.92 mm). **The 0.157 in (4.0 mm) insert I first proposed leaves 0.072 in
        (1.82 mm) at the inner studs, below the 0.079 in (2.0 mm) minimum wall of `AGENTS.md` §7. A 0.138 in
        (3.5 mm) insert meets it (0.091 in (2.31 mm)).** An earlier line here said "0.4 mm into the bore":
        that was the Y = 0 value, where no stud sits. Heat-set insert pull-out is not established for any
        material (`allowables.json` `insert_pullout` = requires_verification), so the margin is geometric
        only until a coupon is pulled. `M3_INSERT_L` is shared with the ESC-cover and collar inserts and
        is asserted equal to `ESC_INSERT_L`, so the bay needs its own parameter. The pylon skin over the
        pocket is partial (windows at Z 2.28–2.48 in (58–63 mm)); about a third of the pocket footprint
        volume, 0.042 in³ (690 mm³), is still skin. Both belong with the WA-R10 route (S2) because the
        route ends at this pocket.
        *Weight and balance of the floor slab and the studs (per nacelle):* the slab is 0.189 in³
        (3,101 mm³) = 0.0076 lbm (3.44 g) of PA CF at Z 2.41 in (61.1 mm), 1.91 in (48.6 mm) forward of
        the tilt axis. `STUD-M3-BRASS` (0.011 lbm (4.8 g) per nacelle) is already in the AUW ledger but is
        placed AT the pivot, not at the bay; the nacelle roll-up has no row for it. Moving it to the bay and
        adding the slab shifts the nacelle CG forward 0.032 in (0.81 mm) (4.69 → 4.66 in (119.15 → 118.34
        mm)), pivot residual +0.372 → +0.340 in (+9.45 → +8.64 mm), hover arm +0.032 in (+0.81 mm),
        nozzle tip 0.032 in (0.81 mm) lower; AUW +0.015 lbm (6.9 g) for both. The insert length itself
        moves brass by about 0.0002 lbm (0.1 g) per insert.
    - [ ] **NAC-64-ASM-04 — assembly-check coverage gaps.** PROGRESS 2026-12-06 (S5):
        - `nacelle64_assembly_check.py --extra NAME=STL` sweeps nacelle-local moving parts with the
          pod. With the iris at flaps closed and open and the F1-B servo drive preview: 0 mm3
          against the wing, spar, pinion and fairing over -5..+135 deg. The only contact is
          trunnion|pinion, 2-26 mm3 (the gear mesh as modelled, carried).
        - Port runs X-mirrored into the tool's +1 frame and matches stbd.
        - Rotors, motors and ESC boards have placed reference envelopes
          (`nacelle_internals_ref_64mm.scad`): 0 mm3 against both pods and all covers.
        - Hover ground clearance on the 3.0 in gear is +1.26 in (`nacelle_mass_cg_64.py`).
        - 2026-12-19: 6804 pair (brg6804, tilting) seats with 0 mm3 on trunnion and spar, 0.177 in to the wing, 0.130 in to the pinion; `--stage hull`: 3.137 in (79.7 mm) trunnion-to-hull at EVERY tilt (tilt keeps local X); nav lead in `--stage wires` (PR 339).
          Still open: phase leads (motor to ESC bay) are only the pod's service-path voids; no explicit lead check yet.
        Original: Not yet in
        `tools/nacelle64_assembly_check.py`: nozzle flaps and servo linkage
        (published placement needed), rotors, ESC boards and covers (unpublished,
        NAC-64-GEOM-03), 2 x 6804-ZZ bearings, hull and ground clearance, phase
        and nav leads. Port pod differs from the X-mirror of stbd by 2.28 in³ (37,397 mm³)
        (10 %), so every check runs on both renders.
    - [ ] **NAC-64-SAE — metric-to-SAE fastener conversion, nacelle batch (owner 2026-12-11:
          nearest size; bought parts swapped where an SAE equivalent exists, else named exceptions).**
        - [x] Single-source table `airframe/openscad/fasteners_sae.scad`, with a Python reader
              `tools/fasteners_sae.py` and tests. Only the #1-72 tap drill is verified; every other
              hole, insert and head value is ASSUMED.
        - [x] Converted 2026-12-12:
              - pod sleeve-retention and trunnion-collar inserts → #4-40;
              - trunnion bolt clearance → #4-40;
              - iris field-swap inserts and radial screws → #4-40;
              - servo-cover inserts → #2-56;
              - bellcrank taps → #2-56;
              - servo linkage rod and ball links → #2-56;
              - aft-lug screw hole → #1-72 clearance.
        - [x] Gates re-run on the converted parts: drive tool, ESC webs both sides, housings A and
              B; the pods, trunnions, pinions and covers were re-baked.
        - [x] NAMED EXCEPTION: the QF2822 motor's own M3 mount threads.
        - [x] **Owner decision (HELD at M3):** CLOSED 2026-12-19 (triage): decided 2026-12-12 by the fit choices below.
              - ESC bay cover screws, inserts and disconnect studs. A #4-40 insert grows the boss to
                7.54 mm and drops the servo-pocket ESC web to 2.55 mm, below 2.6 mm.
              - Stage-2 motor-mount retention inserts. 0.88 mm would remain to the bore, below the
                asserted 1.0 mm.
              - Iris ball stud: no #4-40 stud with a 3.0 mm ball has been sourced.
        - [x] 2026-12-12: fit choices replace the HELD items (owner: the best-fitting SAE size per
              joint, not the nearest size; bought parts with metric dimensions exempt).
              - ESC covers: #2-56 into a 7.0 mm boss.
              - ESC disconnect studs: #6-32.
              - Stage-2 retention and iris field-swap retention: #2-56.
              - Iris ball stud: Du-Bro #2-56 (DUB181); the ball diameter is unverified.
        - [x] 2026-12-12: inch skins (owner).
              - Pod, duct, lip-ring, ledge and trunnion walls: 0.100 in (2.54 mm).
              - ESC cover and OD-17 pad: 0.060 in (1.52 mm).
              - Servo cover: 1/16 in (1.59 mm).
              - Hollow cavity regenerated at 0.100 in forward, ramping to 0.315 in aft.
              - Housing plate: 0.060 in.
              - Gates: pivot residual −0.08 mm (CONVERGED, 106.2 mm); drive PASS; ESC webs
                3.17 / 3.18 mm; tilt sweep 0 in³ on both sides (trunnion and pinion mesh only).
        - [x] **Fuselage batch, 2026-12-12 (`f8fd0b1`, `b525bb4`).** An inventory of live
              joints found most fuselage SCADs legacy or retired. Live joints converted by fit (every
              hole equal or smaller, so no wall thins):
              - **#4-40:** hull-boss inserts (tilt feet, chin shelf, gateway tray, winch pedestal);
                tilt-bracket feet; chin and gateway trays; worm and wheel set screws; LG bay-plate
                bolts in the hull.
              - **#2-56:** Observer tray and Bay A inserts and clearances; brake guide; GPS ring and
                pilots; LG foot cross-bolt and retention set screw.
              - **Named exception:** the Pololu 20D gearmotor face is tapped M2.5. The M3 hip pin is
                a pin, not a thread.
              - **Republished:** cargo parts (the tilt bracket was stale against its SCAD since
                2026-10-26) and the hull with the new bores (M1 clamp re-probed 14/14). BOM text
                converted (Ref ids kept); BOM mesh sync PASS; AUW 6,661 g.
              - **Not regenerated:** the LG bays. Their generator fails independently of this work;
                see LG-BAYGEN-01 (Theme H). Their 3.4 mm holes pass a #4-40 bolt.
              - **VERIFY, not converted (live status unclear):** bow sensor faceplate (M2 flat
                heads), access panels (M3 / M2.5 pilot), the Observer standoff, the wing pylon bolt
                circle (pylon retired).
    - [ ] **NAC-64-SVC-01 — install/remove path (owner requirement 2026-10-03:
        motors, rotors, ESCs and harnesses must be installable and removable).**
        Adopted path, analysed by Claude Opus 5.5: rotor 1 services through the
        intake with nothing removed. Motors cannot leave forward (stator-as-mount
        plate screws from the front, body hangs aft in the stator hub), so both
        stages come out AFT as cartridges: remove the nozzle, pull the aft sleeve
        (motor 2 + rotor 2), then the stator-1 sleeve (motor 1 + rotor 1). Rotor
        tips (r ~31.6 mm, VERIFY) pass the 32 mm sleeve and nozzle-pocket bores.
        Required features: (a) phase-lead bullet connectors inside the ESC bays,
        unplugged through the hinged covers; (b) an axial lead-escape slot in the
        bore (like the key slots) so the leads slide aft with their sleeve;
        (c) motor-plate screws reachable with a 2.5 mm hex key from the intake
        (stage 1) or the sleeve's forward face (stage 2). ESC covers and the
        trunnion/disconnect-bay feed path are unchanged.
    - [x] **NAC-64-MOTOR-HET — HET Typhoon EDF motors — REJECTED 2026-10-05 (owner;
        analysis Claude Opus 5.5, aeronautical-engineering skill).** Evaluated 2W-25 fwd /
        2W-30 aft, 2W-30 x2, 2W-25 x2, the linked 1W-35 (4000 KV, 5S — not a "2W-35"), and a
        HET-matched rotor: no thrust gain over the QX QF2822 on 6S at equal current margin;
        Ø4 shafts vs the QX 3 mm hub; no published bolt pattern [REF-EDF-004]. Stages stay
        CO-ROTATING within each nacelle (port/stbd mirrored). Revisit only with 8S.
    - [x] **OD-3 DECIDED 2026-11-12 (owner): the 70 A Open-Secure-ESC (`tools/esc70_design.json`) is
        **CLOSED 2026-12-19 (Theme N triage):** a decision record. The 70 A Open-Secure-ESC was accepted 2026-11-12; its conditions are tracked under NAC-64-ESC70-QUAL and NAC-64-FUSE-COORD.
        accepted for the QF2822-2300KV; the 80 A builds below are not pursued.** Basis: independent
        assessment 2026-11-12 (electrical-engineering skill; Owner Decision Brief with the six checks
        and figures: `docs/ESC_RATING_OD3_BRIEF.md`, figures by `tools/od3_esc_figures.py`): demand is 44 A sustained (worst-loaded fan),
        57 A full throttle at 24 V, about 63 A on a fresh 25.2 V pack, and the motor's own limit is
        60 A / 10 s, so a 70 A board covers every current the motor can use. At nacelle scale 1.06 the
        80 A layout misses the bays by 0.96 in (24.5 mm), or 0.43 in (11.0 mm) with the 70 A signal width, and has the same
        loss per A² (8.7 mW/A², two FETs per leg), so it buys no thermal margin at the operating
        current. Conditions: NAC-64-ESC70-QUAL below, and the I-squared-t current limit in
        NAC-64-FUSE-COORD. The 80 A sub-items that are about bay placement (.a, .b, .j, .k) now apply
        to the 70 A board.
        **CAUTION — no other ESC without a full engineering analysis.** The 70 A rating is valid only for the Open-Secure-ESC design analysed here (`tools/esc70_design.json`). Do not substitute any other ESC (commercial, another Open-Secure-ESC build, or a changed layout) until it has been analysed for this motor and bay: current demand (44 A sustained, 57-63 A peak, 60 A / 10 s motor limit), thermal performance in the bay at hot ambient, fit, current-limit behaviour and fuse coordination. A commercial ESC's rating is an unverified label; any commercial ESC shall be rated at least the motor maker's 80 A recommendation and still be analysed. Consequence of an unanalysed ESC: overheating or cut-out in hover loses a fan and likely the aircraft (WARNING if people are under or near the aircraft; a FET that fails shorted across the 6S pack is a fire hazard, WARNING).
    - [ ] **NAC-64-ESC70-QUAL — conditions of the OD-3 70 A acceptance (2026-11-12).** (1) Bench
        thermal test of a built board at 44 A sustained in 176 deg F (80 deg C) air at hover
        airflow, thermocouple on the FETs, against the 257 deg F (125 deg C) design limit. The model
        predicts about 207 deg F (97 deg C) at 44 A and 176 deg F ambient, but uses a 77 deg F
        (25 deg C) design ambient, omits switching loss and rests on an estimated 0.35 convection
        factor. (2) Desync/stall detection and current-limit response time on the bench (cooling is
        the fan's own airflow, which drops when current rises). (3) Read the TPHR8504PL
        safe-operating-area and pulse ratings (REF-SEMI-001) against limit overshoot. (4) Bulk
        capacitor ripple-current rating at 44 A sustained and 63 A peak (with NAC-64-ESC-80A.j item 2).
        (5) Firmware limit per NAC-64-FUSE-COORD: up to 60 A for at most 10 s, folding back to the
        qualified wire rating.
        (6) Owner 2026-11-19 (FE split plan R9, option C): add a common-mode choke rated for the
        branch current at the ESC input wherever it fits the board (44 x 33 mm, OSESC-NAC; and
        OSESC-TAIL-1); the per-branch chokes leave the Flight Engineer, and the bulk ripple
        capacitance of item (4) is the ESC's own (`docs/plans/2026-11-19-001-feat-flight-engineer-split-relayout-plan.md`).
    - [x] **NAC-64-ESC-80A — 80 A Open-Secure-ESC builds (owner 2026-10-03,
        **CLOSED 2026-12-14 (Theme N sweep, group B):** superseded by OD-3 (owner 2026-11-12: 70 A accepted, 80 A builds not pursued). Sub-items closed with it, except 80A.h (Open-Secure-ESC repo follow-ups).
        Stab-Rabbit-coding: two 80 A 6S ESCs that fit against the 64 mm thrust
        tube; supersedes NAC-64-ESC-70A, the earlier 70 A placeholder).** The
        ESCs are Open-Secure-ESC builds, not purchased parts. Their other axes
        are inherited from the 50 A family: 6S, CAN-FD + RS-485, Faraday,
        sensorless FOC. The owner allows both the bay geometry and the ESC
        topology to be restacked, and both are co-optimised (ce-optimize).
        Mass rows in `tools/nacelle_mass_cg_64.py` stay at 42 g (0.093 lbm)
        ASSUMED until a placed board is weighed. Feeds plan U10 (PDB, fusing,
        conductors).
        - [x] **NAC-64-ESC-80A.a — variant A, all wires leave one end** (Open-
            **CLOSED 2026-12-14 (Theme N sweep, group B):** superseded by OD-3.
            Secure-ESC "Same-end, opposite faces" egress row; that row is still
            Open/unresolved and needs a stackup plus an inner-plane shield fix).
        - [x] **NAC-64-ESC-80A.b — variant B, phase leads leave the opposite
            **CLOSED 2026-12-14 (Theme N sweep, group B):** superseded by OD-3.
            end from pack + signal** (the "Opposite-end" row, with the signal
            connector moved to the pack end).
        - [x] **NAC-64-ESC-80A.c — fit conflict to resolve** (RESOLVED by .i, 2026-10-03). The current bay
            (23 + 10 mm = 0.91 + 0.39 in panels x 42 mm (1.65 in), 4.0 mm
            (0.16 in) stack, mount radius 37.2 mm (1.46 in)) cannot take the
            matrix's 80 A row (2 x IRFB4110 TO-220 per leg, 12 FETs; the
            31.86 mm (1.25 in) creepage width from [9] Table 6). Candidate SMD
            FET: Toshiba TPHR8504PL [Open-Secure-ESC REF 49], already owner-
            selected for the 50 A family.
        - [x] **NAC-64-ESC-80A.d — harness and metrics:** radial stack, panel
            widths, bay length, nacelle mass/CG shift (PIVOT_Z re-iterate),
            FET junction margin at 80 A, creepage, part count. Done 2026-10-03
            by Claude Opus 5.5: `tools/esc80_cooptimize.py` (ray-cast 64 mm
            skin, area model from the as-placed 50 A board, lane thermal),
            design point `tools/esc80_design.json`.
        - [x] **NAC-64-ESC-80A.g — co-optimisation result (SUPERSEDED by .i): was SHORT by 0.26 in
            (6.5 mm).** 20 experiments took the margin from −7.84 in (−199 mm)
            to −0.26 in: the ESC needs 2.38 in (60.5 mm) and the bay gives
            2.13 in (54 mm), Z 103–157 at az 72/252. Best point: 23 + 12 mm
            panels, 2 x TPHR8504PL per leg, duct-side face ≤ 1.1 mm parts,
            1.5 mm cover (structural VERIFY), packing 0.60, T_ch 120 °C (limit
            125), hover slack +3.3 mm. The power panel is binding. Owner
            decisions needed to close it: (1) two bays per ESC (declined for
            pre-approval), (2) a smaller sourced Faraday frame than WE-SHC
            3670209 (388 mm² courtyard), (3) a harness revision for an
            in-layout cooling lane. Lessons:
            `docs/solutions/design-patterns/annular-esc-bay-length-is-set-by-radial-stack-not-panel-width.md`.
        - [x] **NAC-64-ESC-80A.i — FIT CLOSED at screening level (2026-10-03,
            Claude Opus 5.5; owner approved two bays/ESC, smaller shield,
            in-layout lane, longer bay; packing 0.75 both faces with pours and
            thermal vias; harness loops).** Harness model 2
            (`tools/esc80_cooptimize.py`, point `tools/esc80_design_m2.json`):
            each ESC spans TWO neighbouring hinged bays (power bay + logic bay),
            23 + 16 mm panels. Margins: variant A (all leads fwd) +0.13 in
            (+3.2 mm) at az 232/302, Z 107–154; variant B (phases aft)
            +0.12 in (+2.96 mm) at az 38/106, Z 96–148. T_ch 72 °C (limit
            125), hover slack +0.11 in (+2.7 mm), CG +1.7 mm aft. Findings:
            both bay ends are SKIN-limited (no other system in the way); the
            forward limit is the fixed Z 70.06 bulkhead aft face (disconnect bay
            beyond, not entered); harness loops at 3 x OD minimum
            [REF-NASA-001 Table 7-1] live in the skin-thin rings beyond the
            board where possible. Rejected: WE-SHC 3670110 (2.8 mm ref breaks
            the 2.0 mm power-bay cap), 4 mm in-layout lane (T_ch 379 °C).
        - [x] **NAC-64-ESC-80A.j — open items behind that result:** (1) re-site
            **CLOSED 2026-12-14 (Theme N sweep, group B):** superseded by OD-3 (the 70 A bay work is NAC-64-ESC-BAYS / ESC-OUTLINE).
            the bay-tied webs (Z 74.35 / 139.85) and the cooling ports to the
            four new bays; (2) 1210 bulk caps sourced ≤ 2.0 mm tall (power-bay
            cap); (3) phase/pack/signal lead ODs and bullet length measured
            (VERIFY); (4) pour widths re-derived with conductor_sizing.py at
            80 A (pour area is an ESTIMATE); (5) inter-bay interconnect part;
            (6) place the boards in KiCad (facet_placement.py) to confirm the
            0.75 packing; (7) PIVOT_Z re-iteration for the CG shift; (8) variant
            A's forward power-panel end tapers to 0.77 in (19.57 mm) against a
            0.76 in (19.4 mm) pack terminal row — 0.2 mm egress margin, confirm
            in placement. Review 2026-10-03 (ce-code-review) moved thermal to
            per-ESC fitted area: T_ch 76.6 °C (hotter ESC, B), still ≤ 125.
        - [x] **NAC-64-ESC-80A.k — RE-OPENED 2026-10-04: the dorsal nozzle servo
            **CLOSED 2026-12-14 (Theme N sweep, group B):** superseded by OD-3 and the G1 bay layout.
            and shroud took variant A's space (Claude Opus 5.5).** The owner's
            spine servo (`nacelle_nozzle_servo_64mm.scad`, pocket az 250–292,
            Z 138–187, starboard frame) and the resized dorsal shroud
            (`tools/dorsal_shroud_resize_64.py`, solid to r 34.9 over az
            226–314 from Z 100) occupy the sector where variant A's two bays sat
            (az 232/302, Z 107–154). Both pods are affected (the sector is
            symmetric about 270). `esc80_cooptimize.py` now carries this as a
            default keep-out; the 2026-10-03 best point no longer passes.
            Measured, not blanket: the trunnion/disconnect/nav exclusions were
            replaced by Z-limited keep-outs, but the inboard skin (146–240) is
            too thin for a bay at any Z. **Usable annulus per pod is now ONE
            sector, az 30–114 (port frame), runs 40–70 mm (Z ≈ 84–155)** — room
            for one hinged bay pair; two 80 A ESCs need four. Owner decision
            required (options in the 2026-10-04 session report).
            **Follow-up, same day (owner: Z buffer for unfinished linkage; weigh
            CG and an ESC forward of the pivot).** Servo/linkage keep-out widened
            to az 244–298 from **Z 128** (pocket 138, minus a 10 mm buffer) to the
            nozzle. Shroud surface merged from `nacelle_dorsal_shroud_64_gen.scad`
            (option `shroud_scad`). The shroud only rises from Z 120, so bays under
            it run Z ~96–128 (24–32 mm). Best case, 23 + 12 mm panels, two bays
            per ESC: one ESC fits at +0.55 mm (az 38/98, Z 106–156, centre 124.6);
            the second, under the shroud, is −24.5 mm. **Forward of Z ~85 no bay fits
            at any width** — skin r 42–45.6 mm against the ~46 mm a hinged board at
            r 37.2 needs — so no in-pod ESC can be centred forward of the 109.7 mm
            pivot. CG (rotating assembly, ESC 52.2 g ESTIMATE): both in pod
            +1.10 mm; one in pod / one off +1.09 mm; both off-pod +0.23 mm; a
            hypothetical ESC at Z 90 would balance the servo (−0.06 mm), but there
            is no room for it.
        - [x] **NAC-64-EDF-2300KV — owner correction 2026-11-02 (supersedes the 2400 KV
            **CLOSED 2026-12-14 (Theme N sweep, group A):** (a) vane swirl re-checked by ratio at 1368 W / 46,920 rpm / tandem 41.8 N: ~11.3 deg at r_m against the 12.0 deg built, inside the first-pass uncertainty, vanes unchanged (note in `edf_motor_mount_64mm.scad`; the old mdot 0.385 kg/s does not follow from its own inputs, 0.347). Confirmation stays NAC-64-VANE-CFD. (b) hand checks recomputed: bore 149 kt (76.8 m/s), M 0.23, tip 157 m/s (M 0.46) (`NACELLE_64MM_VERIFICATION.md` §2); the stored intake-CFD runs were made at 20.9 N and are re-run with the CFD items (sweep list). (c) resolved (OD-3). (d) is NAC-64-FUSE-COORD. (e) historical.
            / 2135 gf basis recorded below and the 70 A decision).** The flight EDF is the
            QX QF2822-**2300KV**: 83.60 ozf (2,370 gf), 24 VDC, 57.0 A, 1,368 W, **80 A ESCs**
            [REF-EDF-003 second sheet]; nacelle tilt is **−5° to +135°** (0° horizontal),
            a 140° span. Machine-readable in `current-specification/flight_limits.json`.
            Sources already corrected: `docs/flight_envelope.md`, `tools/flight_envelope_endurance.py`,
            `tools/nozzle_servo_linkage.py`, `tools/tilt_actuator_options.py`, tilt-span text
            in the drive/spar docs. **Still to recompute (not done by the correction pass):**
            (a) `edf_motor_mount_64mm.scad` vane swirl/torque (was 1265.4 W, 37.6 N tandem);
            (b) `docs/NACELLE_64MM_VERIFICATION.md` §2 inlet hand checks and the stored
            `nacelle_intake_cfd.py` results (thrust input now 23.24 N); (c) ESC bays and the
            Open-Secure-ESC design (`tools/esc70_design.json`, `nacelle_64_scale.scad`) are
            sized for **70 A** — an 80 A ESC may not fit at scale 1.06 (owner decision);
            **RESOLVED 2026-11-12: owner accepted the 70 A ESC (OD-3, NAC-64-ESC70-QUAL);**
            (d) PWR-CONN-01 / fuse sizing against 57.0 A per fan; (e) the 2135 gf record below
            is historical.
        - [x] **NAC-64-ESC-80A.m — SUPERSEDED 2026-11-02 by NAC-64-EDF-2300KV (the 2400 KV basis
            **CLOSED 2026-12-14 (Theme N sweep, group B):** closed as marked.
            below was never specified or authorized). The 70 A conclusion was re-derived for the
            2300 KV and accepted by the owner on 2026-11-12 (OD-3, above). Historical:
            70 A is sufficient (2026-10-05, Claude Opus
            5.5; owner requirement 2135 gf per fan).** REF-EDF-003 2400 KV row: 22.2
            V, 57.0 A, 1265.4 W, 2135 g. Static fan laws (T ∝ n², P ∝ n³; aero
            skill propulsion §2): 2135 gf needs the same n and ≈ the same 1265 W
            at any pack voltage, so I = 1265/V. That is 57.0 A at 22.2 V nominal
            and 50.2 A at 25.2 V full. Below 22.2 V full throttle cannot reach
            2135 gf, so 57 A is the requirement's ceiling. An uncapped full
            throttle on a full pack would draw 57 × (25.2/22.2)² ≈ 73 A (≈2750 gf,
            more than needed): that is the case behind the 80 A figure, which is
            also the 2300 KV sheet's recommendation for a different winding.
            **Decision basis: 70 A continuous rating with a 70 A firmware current
            limit** (INA240 sense chain). 70/57 = 1.23 margin at the requirement.
            The 60 A suggestion leaves 5 % and is overrun on a fresh pack.
            One 0.5 mΩ shunt per phase now suffices (2.45 W < WSLP2512 3 W).
            **Fit at 70 A**, with the servo keep-out and Z buffer: unscaled pod,
            one ESC +9.4 mm, the other −15 to −20 mm. **Uniform enlargement
            (owner-authorised): s = 1.06 (P64_K 1.21→1.283, P64_A 1.13→1.198;
            duct, lip internal geometry and mount radius unchanged) passes:**
            20 + 14 mm panels, two bays per ESC, A +12.96 mm (az 324/258), B
            +18.1 mm (az 80/22), T_ch ≤ 65.6 °C, egress OK. s < 1.06 fails. The
            logic bays at az 258/264 need the dorsal shroud's solid fill pocketed
            forward of the servo buffer. HOLD on applying s to the pod:
            `nozzle_servo_linkage_64.py` (Z_NOZ 187.86 and the servo stations),
            `nacelle_mass_cg_64.py` (K/A) and the shroud generator are absolute
            and in active work. The CG shown by the harness for scaled pods is not
            valid until `nacelle_mass_cg_64.py` is re-run on a re-rendered pod.
        - [x] **NAC-64-ESC-80A.l — existing pod conflict, independent of the 80 A
            **CLOSED 2026-12-14 (Theme N sweep, group B):** resolved: the pod SCAD no longer has ESC_BAY_AZ; bays follow G1.
            boards:** `nacelle_pod_64mm_tandem.scad` still cuts an ESC bay at
            `ESC_BAY_AZ` 248 (port 292) and the stage-2 motor-lead slot at az
            248, Z 119→nozzle ring. Both lie inside the new dorsal shroud, and the
            slot runs along the edge of the servo pocket (250–292). Re-site
            both when the ESC location is decided.
        - [ ] **NAC-64-ESC-80A.h — Open-Secure-ESC follow-ups found:** the 50 A
            faceted PCB carries an LQFP-64 MCU while the schematic is RHB
            VQFN-32; the decision-matrix Amperage sheet still lists IRFB4110
            TO-220 although every build uses TPHR8504PL [OSE 49].
        - [x] **NAC-64-ESC-80A.e — re-run `tools/nacelle_esc_bay_fit.py` and the
            **CLOSED 2026-12-14 (Theme N sweep, group B):** superseded: the bay fit is G1 (NAC-64-ESC-OUTLINE).
            cooling ports (NAC-64-GEOM-02)** against the chosen bay.
        - [x] **NAC-64-ESC-80A.f — record lessons learned** (ce-compound): `docs/solutions/design-patterns/annular-esc-bay-length-is-set-by-radial-stack-not-panel-width.md`.
    - [x] **NAC-64-PROP-01 — proportions optimised (owner 2026-10-03: "minimum
        radial scale, lengthen to canon at that diameter, optimised for
        aerodynamics, thrust, weight and canonical shape").** Done by Claude Opus
        5.5, `tools/nacelle_64_proportion_trade.py`, re-calibrated on the
        rendered pod: radial 1.21 (packaging minimum), canonical axial stretch
        1.13 -> L 8.24 in (209.3 mm). Canon L/D re-measured on QMx Sheets 3/4
        [REF-CAD-003]: 2.24 plan / 2.31 side; the pod is 2.29 / 2.08 (the 50 mm
        pod was 2.46 / 2.22 — skinny in plan, as the owner saw; the 1.28 x 185.2
        mm pod was 1.92 / 1.74). Hover clearance on the 3.0 in gear is held at
        >= 0.5 in (12.7 mm), a floor Claude chose — owner may revise.
        Supersedes the 1.28 radial / fixed-length decision of 2026-10-03.
    - [x] **NAC-64-LIP-01 — rounded intake lip as a proper aerodynamic design
        (owner 2026-10-03).** CFD-selected (`tools/nacelle_intake_cfd.py`, real
        external forebody, hover): 2:1 internal ellipse 16 x 8 mm (contraction
        ratio 1.56), external ellipse with the same 4.0 mm nose radius, ring to
        42.5 mm, straight 64 mm duct to the rotor at Z 30.5 (no tip-gap growth).
        Eight variants run; this is the only one with no reversed flow and
        <= 4.2 % rotor-face loss at r/R 0.95. Lip ring hollowed and vented.
    - [ ] **NAC-64-LIP-02 — confirm the lip on a bench.** Static thrust and inlet
        wall-pressure taps on a printed lip + duct section with a QX rotor,
        against the CFD trend (plan U12). Also run a cruise-condition CFD case
        (spillage drag of the 42.5 mm ring).
    - [ ] **NAC-64-CANON-01 — exterior canon rule applied to the nacelle
        (owner 2026-11-01, `airframe/AGENTS.md` "Geometry Integrity").**
        - [x] **NAC-64-CANON-01.a — intake cowl faired into the canonical skin
            (Claude Opus 5.5, 2026-11-01).** The held-cylinder lip ring (r 1.77 in
            (45.05 mm) to Z 0.92 in (23.3 mm)) is replaced by a per-azimuth loft:
            CFD lipE nose, then a monotone Hermite meeting the measured skin with
            G1 continuity at Z 1.10-1.77 in (28-45 mm) (`tools/nacelle_cowl_fair.py`
            -> `nacelle_cowl_fair_table.scad`). Canon reference: Henning engine
            renders [REF-CAD-002], QMx Sheets 3/4 [REF-CAD-003]. Hover CFD
            (`tools/nacelle_intake_cfd.py` lipE_cowl_*): equal to lipE, no
            reversed flow; the old r 45.05 ring was 2 points better at r/R 0.95
            (2.1 % vs 4.2 %) — traded for canon. Pod shell mass -0.7 g
            (389.4 -> 388.7 g, PA CF), CG +0.09 mm.
        - [x] **NAC-64-CANON-01.b — re-bake the published pod STLs — DONE 2026-11-22** with the
            NAC-64-HOLLOW-SKIN re-bake (pivot 118.2 converged). Tools: `tools/prep_nacelle_64_bake.py`
            -> `tools/bake_hull_frame.py` (`nacelle_{stbd,port}_64mm.stl`).
        - [ ] **NAC-64-CANON-01.c — nozzle canon check.** The 64 mm iris (8
            shingled flaps in a housing ring) matches the canonical shingled
            exhaust can [REF-CAD-002 final-backside]; the canon notched petal
            trailing edge is NOT modelled — evaluate only with the 75-105 %
            area schedule held (`airframe/AGENTS.md` "Nacelle Nozzle Drive"). 2026-12-19: OWNER DECISION: model the canon notches (area schedule held) or keep the plain edge.
        - [ ] **NAC-64-CANON-01.d — SLS powder escape for the lip-ring cavity**
            (4 x 0.12 in (3 mm) vents, ~0.6 in (15 mm) long): meets the >0.08 in
            (2 mm) hole rule of the 3D Systems SLS Design Guide (June 2019,
            p. 6) but the guide warns confined cake packs dense — confirm with
            3D Systems (`docs/SLS_MATERIAL_SELECTION_3DSYSTEMS.md` §6 item 4).
            Material stays DuraForm PA CF (HDT 351 °F (177 °C) at 1.82 MPa; PA11/
            PA12 soften at 136/184 °F (58/84 °C) near the motors and ESCs).
    - [ ] **NAC-64-TILT-01 — tilt-axis inertia and trunnion loads (owner
        2026-10-03: "recalculate the moments of inertia for the larger nacelles
        ... the trunnion, bearings, gears, driveshaft and tilt servos will have
        to take the load").** `tools/nacelle_tilt_dynamics.py` (Claude Opus
        5.5): rigid-body I_tilt 2.73e-3 kg.m^2 (9.34 lbm.in^2), x2.02 the 50 mm
        pod; the old 7.19e-4 point-mass figure (TILT_SPAR_ANALYSIS §2.1.2)
        understated even the 50 mm pod ~1.9x. At the built drive's envelope
        (144 deg/s, 52.6 rad/s^2, x1.5 ultimate): drive margin 8.4x, 50T m0.8 tip
        ring Lewis FOS 12, Ø4 shaft 5.1 MPa — all pass. **Trunnion bearings are
        the critical item:** thrust moment (2.22 N.m ult; thrust x2, arm +7.14 mm)
        plus gyroscopic moment (0.39 N.m ult; two co-rotating rotors, 0.104
        N.m.s) across the 4.0 mm 6704ZZ span = **653 N (147 lbf) per bearing = 89 % of
        C0 730 N (JTEKT 6704-ZZ, REF-BRG-001), static safety factor 1.12** at
        ultimate (50 mm pod: 42 %, s0 2.40). The ~907 N "static rating" implied by
        WING_ATTACH §4.3a is a DYNAMIC rating — corrected there. Actions, worked 2026-10-03 (owner: "build in the properly sized bearings and
        implement all four items"):
        (a) DONE — C0 0.730 kN confirmed on JTEKT's own 6704 ZZ page (REF-BRG-001);
            minimum fs 1.0 for an oscillating bearing with impact, from JTEKT CAT.
            B2001E Table 5-10 (REF-BRG-003); design target fs >= 2 at ultimate.
        (b) BOUNDED, not measurable here — no QX rotor mass is published (owner
            supplied qx-motor.co/product/2365; its sheet gives motor 140 g and the
            97.5 mm outline only). With the 6804 pair the gyroscopic term is ~56 N of
            ~487 N per bearing, so doubling the ASSUMED spin momentum still leaves
            fs ~4.5. Weigh/tach a rotor at first article (NAC-64-FIT-02).
        (c) 3-D crossflow CFD, `tools/nacelle_crossflow_cfd.py` — see NAC-64-TILT-02.
        (d) DONE — owner chose a longer stub + thicker pylon-side joint: spar stub
            +7.0 mm (SPAR_TIP_PROTRUSION_64N 20.5), 2 x 6804-ZZ (C0 2.45 kN,
            REF-BRG-002) in `nacelle_trunnion_64mm.scad`: fs 5.0 at ultimate
            (aero bound included). The 1 mm flange base (outer-race stop + magnet
            floor + barrel-to-flange joint) is why +7, not +6. Nacelle +33 g,
            PIVOT_Z unchanged at 109.7 mm. Wing pinion/shaft unmoved.
        **Found in the 50 mm trunnion (not repaired, superseded part):** its
        barrel-to-flange load path runs through the bonded ring magnet (mesh slice at
        z 8.5 shows only a 0.9 mm ring inside the magnet bore), and its flange plate
        reaches the wing pad face with no running clearance.
    - [x] **NAC-64-TILT-03 — tilt tip stage has no clearance through the pod — RESOLVED
        2026-10-03 (Claude Opus 5.5): owner chose option A (m0.8, 10.5 mm face) +
        relief 1. Pod `tilt_drive_relief()` cuts the swept pinion/shaft envelope
        (part-frame arc -7.2..149.8 deg); trunnion gets a shaft arc slot; collar
        inserts re-patterned about the SPAR axis at 175/255/335 deg; nav port moved
        to 210 deg, outside the sweep. Re-sweep (tilt -5..140, +theta sign
        corrected): pinion/pod 0, shaft/pod 0, shaft/trunnion 0 mm3; pinion/ring
        35-40 mm3 steady = tooth engagement (root cylinder vs trunnion 0). CG
        re-converged 109.67 vs PIVOT_Z 109.7. Wing pinion: now a released part,
        `airframe/openscad/wings/wing_tilt_pinion.scad` (BRASS, 10.5 mm face,
        ISO 8752 Ø1.5x8 spring pin; printed would be FOS 2.86 at Lewis Y 0.277);
        real-tooth roll vs the ring 0.03-0.06 mm3 over the sweep, pod 0.
        BOM PINION-TILT-14T + PIN-SPRING-1.5X8; wing stick-out 17.5 mm
        (TILT_SHAFT_STICKOUT_64N, one value both wings). Images:
        docs/images/nacelle_64mm_tilt_joint_optionA{,_cutaway}.png.
        Original finding:
        (found 2026-10-03, Claude Opus 5.5; PRE-EXISTING in the 50 mm joint).**
        `nacelle_tilt_joint_context.scad` places the real wing (spar bore and
        Ø4.4 shaft bore measured on the mesh: shaft 25.6 mm aft, 1.7 mm up of the
        spar axis) against the 64 mm pod and trunnion; a manifold3d sweep over
        tilt -5..140 deg finds, worst case: wing-fixed 14T pinion vs pod
        474-1127 mm3 (every gear variant; clear only near 85-115 deg), Ø4 drive
        shaft vs the trunnion flange 28 mm3 and vs the pod collar 18 mm3 (all
        m0.8 variants). The 50 mm joint as rendered from source: pinion/pod
        581, shaft/collar 42, shaft/flange 9 mm3. `tools/nacelle_trunnion_fit.py`
        checks module, ratio and centre distance but never the pinion's orbit.
        Tip-gear variant B (m1.0, CD 32) clears flange and collar but its shaft
        at chord station 60.0 runs into the wing root tenon (58.5). Needs an
        owner decision on the relief geometry before any variant is built
        (image: docs/images/nacelle_64mm_tilt_joint_in_position.png).
    **2026-12-13 tear-out review (Brief P):** cord groove leaves 0.40 mm beside the screw clearance
    holes and 0.54 mm beside the press-fit dowel bores. Recommended: torque limit 0.25 in·lbf
    (0.028 N·m) + threadlocker, radially slotted dowel holes in the bronze, slip-fit dowels; move the
    groove at the next re-bake. **Owner 2026-12-14: P1-P3 adopted and built** (slip bores, slotted plate
    holes, torque in build-guide step 2B-1); P4 not adopted. Torque rests on a stand-in allowable: the
    bench coupon in Brief P stays open.
