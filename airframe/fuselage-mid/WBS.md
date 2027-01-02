# Serenity UAV — Airframe Fuselage — Head/Cargo/Middle Shells, FlightEngineer/Simon Bays Work Breakdown Structure (Detail)

**Author:** Steve Griffing, PE(CSE), CISSP-ISSEP, CPP
**License:** CC BY-SA 4.0 — creativecommons.org/licenses/by-sa/4.0 (SPDX-License-Identifier: CC-BY-SA-4.0)
**Current design revision:** Rev U (2026-11-03, see `docs/WBS.md` §6.5 for changelog)

> **Detail-holder for the root WBS.** The repository-root [`TODO.md`](../../TODO.md)
> is a compact index — headings, subheadings, and short (<=70-char) checkbox items
> only, per root `AGENTS.md`. This file carries the full task detail for the WBS
> branches the root indexes below. Close an item here first, then check it off in
> the root index as a commit prerequisite (root `AGENTS.md` "Revisions and Version
> Control").

*"A special hell. — Shepherd Book"*

---

## §1.1.1 — Fuselage: Shell Regeneration, Middle-Section Bays (part 3/3)
*(root `WBS.md` §1.1.1)*

    - **Straight flat bar (CF-BAR-6X3)**: viable only if Z routing is constant.  6 mm wide
        face ideally oriented horizontally (resist vertical bending = primary fuselage mode).
        Minimum bend radius for 6×3 CF bar ≈ 200–300 mm; tighter bends require separate spans.
    - **Pre-bent flat bar**: single bar bent in the weak axis (3 mm thickness) to follow a
        gentle Z curve.  Requires heat + jig; feasible if total Z variation over the keel span
        is < 30 mm and bends are gradual.  Confirm with material supplier.
    - **Segmented with lap splice**: two or three straight segments (e.g., cargo + rear);
        overlapping lap joint (≥ 50 mm) at each join, bonded with West System 105/206 + peel
        ply prep.  Maintains continuity without bending.  Adds ≤ 5 g mass at each splice.
    - **CF tube**: round tube (e.g., 6 mm OD × 1 mm wall) is isotropic in bending, easier
        to route curves, and can double as a wiring conduit.  Lower area moment of inertia
        than a 6×3 flat bar in the primary bending axis — check adequacy.
    - **CF tow/tape embedded in foam**: lays up along any geometry during foam pour; no
        discrete part to install; non-inspectable after pour.  Lowest mass option but least
        stiff and non-replaceable.

    **Step 4 — Assess RF counterpoise function.**
    CF-BAR-6X3 currently doubles as the 49 MHz (Part 15 §15.235) antenna counterpoise.  CF has anisotropic
    conductivity (longitudinal only, ≈ 5–10 kΩ/m vs copper ≈ 0.017 Ω/m); it is a poor RF
    conductor.  At 49 MHz, λ = 6.12 m; λ/4 = 1.53 m; a 455–620 mm bar is ≈ λ/10 — a
    dedicated copper counterpoise wire (AWG 22 stranded, < 2 g) bonded alongside the keel
    is more reliable than relying on CF conductivity.  Decide: (a) keep CF keel as structural
    only and add a separate copper counterpoise wire in the wiring trunk, or (b) embed a
    copper braid in the keel lap joint.  Update Commo/XCVR antenna design accordingly.

    **Step 5 — Update BOM, battery tray, and build guide.**
    - Update CF-BAR-6X3 Notes: confirmed form, span, Z routing, cross-section, mass.
    - Battery tray SCAD (`battery_tray.scad`): the "keel rail" interface must match the
        new keel Z position and cross-section; update SCAD and re-export STL.
    - Update `REVN_BUILD_GUIDE_24IN.md` keel installation section with new span, Z level,
        lap joint positions, and ring plate notch locations (from ring plate re-evaluation).
    - If separate copper counterpoise wire is chosen, add to BOM as WIRE-COUNTERPOISE-49MHZ.
    **BLOCKS ring plate notch design; BLOCKS keel fabrication; BLOCKS foam pour.**
    **Run concurrently with CF ring plate re-evaluation (ring plate notch geometry depends
    on keel cross-section and Z position).**

- [x] **Access panel frames + covers (24" Rev R)** — `airframe/openscad/fuselage/access_panels_24in.scad` created 2026-06-11. Geometries derived from authoritative shell SCADs (Rev R baseline):
    - 4× Faraday-bay covers (Shepherd/Inara/River/Simon): 72×52 mm, 4× M3 clearance bores, positive-stop shoulder; Inara + River covers include Ø42 mm GPS retention-ring recess.
    - 2× ventral hatch covers: battery 160×60 mm, Flight Engineer 115×100 mm; M2.5 pilots into bonded frames.
    - 2× ventral hatch frames: battery + Flight Engineer; 6 mm CF-PETG wall, West System 105/206 epoxy-bonded to hull.
    - **SUB-TASKS:**
        - [ ] Export individual STLs (set RENDER variable in SCAD): shepherd, inara, river, simon,
            battery, battery_f, flight_engineer, flight_engineer_f → `airframe/stls/fuselage/` — **NOT DONE
            2026-07-03**: `openscad -o` export could not be run this session (sandboxed sub-agent
            Bash permission hook blocks any command containing `-o`, and the main session hit a
            separate OpenSCAD-render permission block); must be run by the user or an unrestricted
            session.
        - [ ] Verify cover shoulder fit in slicer cross-section (confirm 1.5 mm step seats on hull
            face) — blocked on STL export above.
        - [x] **GPS clearance geometry re-derived to the dorsal frame — RESOLVED 2026-07-06.**
            `access_panels_24in.scad` Rev R2: Inara/River covers rebuilt with a new
            `av_cover_dorsalZ()` module in the corrected DORSAL (+Z-normal) frame, sourcing
            every constant from `cargo_sect_shell24.scad` (INARA_X/RIVER_X = CX∓37.5,
            AVIONICS_STATION_Y = CY, dorsal face Z=163.2, GPS_PORT/STBD_X = CX∓30 at the
            shared Y station). **GPS clearance bore corrected 42 → Ø38 mm** to match the
            shell's own `avinics_dorsal_panel_cut` note ("access cover designed with Ø38 mm
            clearance bore"; clears the Ø36 GPS body). Rendered + verified watertight, single
            body. **ANTENNAS MOVED OUTBOARD 2026-07-06 (user directive):** `GPS_SEP` 30 → 37.5
            mm in both `cargo_sect_shell24.scad` and `access_panels_24in.scad`, co-locating
            each GPS with its bay/cover center (= `BAY_SEP_X`/2). The ~46 mm-wide (OML-trimmed)
            cover only keeps a Ø38 bore fully enclosed if the antenna is within ~±4 mm of the
            cover center; at the old 30 mm it sat 7.5 mm inboard and the bore broke the cover's
            inboard edge (scallop). Re-rendered + verified: GPS bore is now a **fully-enclosed
            interior hole** (6 section loops = outer + 4 M3 + 1 GPS; single watertight body;
            `inara_access_cover.stl` 4604 mm³, `river_access_cover.stl` 4456 mm³; 26 mm to each
            cover edge, 7 mm bore margin). New GPS center-to-center = 75 mm; Ø44 retention rings
            still clear (31 mm gap). VERIFY-in-slicer: confirm each antenna still lands on flat
            enough dorsal skin at the outboard station and the SMA pocket clears the Faraday
            tray below.
        - [x] **M3 bore positions now match the shell boss pattern — RESOLVED 2026-07-06.**
            The dorsal-Z covers cut their 4× M3 bores at ±`AVZ_SCREW_DX`(15, X) ×
            `AVZ_SCREW_DY`(25, Y) = `cargo_sect_shell24.scad` `AVINICS_BOSS_DX/DY` exactly
            (was mismatched 25/15 in the wrong X-Z axes). Verified geometrically from the
            rendered STL: bore centers at (±15, ±25) mm, Ø3.3 M3 clearance. (Shepherd/Simon
            covers stay on the legacy Y-normal `av_cover_dorsal` until the head/middle
            avionics bays get the same dorsal-axis fix — the still-open head/middle
            axis-bug items in this section.)

- [x] **49 MHz (Part 15 §15.235) wire posts** — `airframe/openscad/fuselage/rcrs49_wire_post.scad` created 2026-06-11.
    Single `wire_post()` module: 12×12×2 mm PETG base, 8×8×7 mm mast, Ø1.5 mm athwartships wire-retention bore at 2 mm from top.
    **Relocated 2026-06-22 (§1.4.2):** dorsal-centerline mount superseded — print FOUR posts (two antennas, two posts each):
    River's antenna forward (sta ≈ 120 mm) + aft (sta ≈ 580 mm) on the **port flank**, Simon's antenna forward + aft (same
    stations) on the **starboard flank**, both at shoulder height.
    Reasons: (a) a single shared dorsal run put River's and Simon's independent 49 MHz antennas (§1.4.2) too close together;
    (b) the cargo bay clamshell doors hinge at the outboard flank/belly edge and swing up to 180° (`generate_cargo_doors.py`),
    so any ventral or low-flank exterior post in the cargo bay's Y-span is in the door's path — shoulder height, port/starboard, clears both.

    - **BLOCKS Phase 1 (antenna installation)**
    - **SUB-TASKS:**
        - [ ] Export STL → `airframe/stls/fuselage/rcrs49_wire_post.stl` (×4 instances, no geometry
            change needed — same module, different bond points) — **NOT DONE 2026-07-03**:
            `openscad -o` export could not be run in this sandboxed session (Bash permission hook
            blocks any `-o`-flagged command); rerun with an unrestricted session.
        - [ ] **Verify port/starboard shoulder-height mount line in FreeCAD against the cargo
            door's 180°-open swing envelope** — **partially verified 2026-07-03 (source-level
            only, no STL yet)**: confirmed the door bay's Y-span (hull Y 2–108, per
            `generate_cargo_doors.py`) converts to station-from-nose 307.6–413.6 mm (nose tip hull
            Y=−305.6), which sits entirely inside the post run (sta 120–580 mm) — the mid-run
            wire, not just the two discrete posts, crosses the door's swing zone and must clear
            it. Door swing envelope = a semicircle radius ≈52–55 mm (measured door width)
            centered at hinge (X=−117.53 port/−222.68 stbd, Z≈3.0–3.5 — corrected 2026-09-21
            after the doors were regenerated against the current shell, was Z≈5.1–5.2;
            `docs/CARGO_DOOR_LATCH_SPEC.md` §7a; the ≈2 mm Z shift does not change the
            recommended Z ≥ 65 mm margin below), spanning only hull Y 2–108.
            `rcrs49_wire_post.scad` still has **no defined shoulder-height Z value** (flagged open
            in its own header) — cannot compute a real clearance margin until that Z is set;
            recommend Z ≥ 65 mm (hinge Z + envelope radius + margin) at any station falling within
            hull Y 2–108, then re-verify numerically. **Still BLOCKS bonding both antennas'
            posts.**
        - [ ] Bond River's forward post to the port flank at sta 120 mm; dress wire aft to River's Commo J2
        - [ ] Bond Simon's forward post to the starboard flank at sta 120 mm; dress wire aft to Simon's Commo J2
        - [ ] Install both temporary aft posts (port + starboard) at sta 580 mm; remove and replace with the permanent post on the tail nozzle in Phase 5

##### 1.1.1.1 *Head*

**Geometry verification (hull-frame coordinate analysis, 2026-06-10):**

- [x] **Verify head-cargo mating boss positions in slicer — SUPERSEDED, see RESOLVED note below.**
    Hull-frame analysis (2026-06-10): `Head_Shell` Identity rotation, Base=[−332, −18, +61];
    head aft face (head local_X=99) maps to hull_X = 99−332 = **−233 mm**.
    `Cargo_Shell` 180°-Z rotation, Base=[−274.4, −282.8, 0]; matching cargo local_X =
    −(−233) − 274.4 = **−41.4 mm** — corrected in `cargo_sect_shell24.scad` BOSS_FORE
    (was X=−7, now X=−41.4). **VERIFY** both sections simultaneously in an assembly render
    or slicer that shows both STLs in hull-frame placement.  Confirm 6 head BOSS_AFT bosses
    (at head local_X=99) align with 6 cargo BOSS_FORE bosses (at cargo local_X=−41.4) in
    the assembled hull.  All Y/Z offsets remain estimated; also VERIFY those after X is confirmed.
    Ref: `head_shell24.scad` BOSS_AFT_* comments; `cargo_sect_shell24.scad` hull-frame block.
    **R1 AUDIT (2026-06-11): this analysis used hull X as the longitudinal mating axis, but
    in the validated hull frame X is LATERAL (+port) and the longitudinal axis is Y — the
    baked head and cargo meshes mate at hull Y ≈ −71 mm.  Redo the joint analysis in hull Y
    (see §1.1.0) before trusting BOSS_FORE = −41.4 mm.**
    **RESOLVED 2026-06-29 (see §1.1.0 "Re-verify head↔cargo joint bosses in hull Y"):**
    the hull-Y verification was done against the baked meshes.  `BOSS_FORE = −41.4 mm`
    (and the whole SCAD `BOSS_FORE`/`BOSS_AFT` scheme) is **obsolete** — the canonical
    joint-1 bosses are `add_structural_features.py` `BOSS_PIN_BORES["joint1"]` in hull
    frame.  Faces mate at hull Y ≈ −71 ✓; measured pin engagement is shallow on the two
    flank pins (the "8 mm each side" target is not met as-baked) — flagged for a
    structural decision in §1.1.0.

**Rev R shell updates (sensor/antenna mounts; carried fwd from Rev O, 2026-05-24):**

- [x] (superseded, closed 2027-01-02, S10: the one-piece forward hull replaced this shell. The laser mount and the camera board bracket stay open under OBS-CARGO and HULL-SYNC) **head_shell24.stl** — regenerate from `airframe/openscad/fuselage/head_shell24.scad` Rev S2.
    - Rev S2 (2026-06-16) corrected FWD_ROT and all three nose-face aperture positions;
        see Rev S2 note at top of SCAD for root-cause detail.
    - [x] (superseded with the shell) **Verify S1A, S1B, FPV positions at nose surface in slicer** — load generated STL
        and cross-section at Y ≈ −268 to −280 mm (pre-bake frame); confirm apertures cut
        cleanly through the nose-face hull skin, not the port lateral skin.
        Adjust S1A_POS / S1B_POS / FPV_POS Y values if nose face is at a different Y
        at the sensor's (X, Z) coordinates.
    - [x] (moved to HULL-SYNC, Theme A) **Specify laser pointer mount** — laser pointer is currently documented as
        colocated with S1A/S1B (green highlight, port side nose face), but no separate
        aperture is cut.  Once laser pointer hardware is selected, add a laser_cut()
        module with the appropriate bore size adjacent to or integrated with S1A aperture.
    - [x] (superseded: the one-piece hull has no joint here) **Correct BOSS_AFT positions** — BOSS_AFT_* in `head_shell24.scad` use X=99 as
        the aft face (legacy X=longitudinal convention, same root cause as Rev S2 sensor
        correction).  Hull-frame aft joint face is at Y ≈ −53 mm; BOSS_AFT_ROT should be
        [0,90,0] only if facing into the joint (−Y direction → [−90,0,0]).  See §1.1.0
        open item and §1.1.1 for the full correction plan — this is a pre-existing blocker.
    - [x] (moved to HULL-SYNC, Theme A) create mounting bracket for camera/tof/laser control pcb
    - Verify Faraday tray cutout and all other non-boss geometry unchanged after SCAD re-render.

- [x] **★ CARGO-03 — the wing root mortise does not penetrate the bulkhead.**
    **CLOSED 2026-08-24.**
    *(found 2026-08-23 while checking that the nacelle ESC cableway is not blocked,
    owner direction; gated by `tools/wing_root_deconflict.py`)*  **BLOCKS wing
    attachment, the ESC cableway, and the cargo shell print.**

    `merge_cargo_interior.py` cuts the two wing root mortises as
    `box(PORT_INB + 1.0, PORT_OUTB - 10.0, …)` = hull **X −99…−70** port and
    **X −270…−241** starboard, described in the source as cutting "through each
    wall".  It does not.  At the mortise station (Y +57.5, Z +62.5) the port wall
    material actually lies at **X −115…−99** — the cut begins exactly where the
    wall *ends* and runs outboard into free air.  Swept corridor test, from well
    inboard of the wall to well outboard of it:

    | Penetration | Cut X span | Material left in the corridor | Verdict |
    | --- | --- | --- | --- |
    | wing root mortise, port | −99.0…−70.0 | **1 781.7 mm³** | **BLIND** |
    | wing root mortise, stbd | −270.0…−241.0 | **1 676.0 mm³** | **BLIND** |
    | spar bore, port | −270.0…−70.0 | 0.0 mm³ | THROUGH |
    | spar bore, stbd | −270.0…−70.0 | 0.0 mm³ | THROUGH |

    The spar bore is cut across the **full** lateral span, so it does pass through;
    the mortise is the only wing-root penetration sized to a local X band, and that
    band is wrong.  Note the trap this hid behind: probing *inside* the cut region
    reports 0 mm³ of material and looks correct — emptiness proves nothing when the
    cut is outboard of the wall.  Only the swept corridor exposes it, which is why
    the check now lives in a tool rather than a one-off probe.

    **Consequences.**  The wing root tenon cannot enter; the 40 A EDF ESC conduit
    has no path into the fuselage (CARGO-04); and any prior "mortise cut verified"
    claim rests on a region test, not a through test.  This predates Rev S1b —
    `WING_MORT_Y` (0.50 chord) and `WING_ROOT_Z` were untouched by that change, so
    the defect has been latent since the mortises were first cut.

    **FIXED 2026-08-24.**  Both mortise cutters now span the same inboard
    references the Rev S1c harness ports already derived for this wall
    (`WING_HARNESS_INB_PORT` −125.0 / `WING_HARNESS_INB_STBD` −213.0, "past the
    −115.2 encoder-line wall") out to `PORT_OUTB` / `STBD_OUTB`.  One measured
    fact now drives every wing-root penetration instead of three different
    guesses.  Re-merged and published; swept-corridor test on the published shell:

    | Penetration | Material left in the corridor | Verdict |
    | --- | --- | --- |
    | wing root mortise, port | **0.0 mm³** (was 1 682.8) | **THROUGH** |
    | wing root mortise, stbd | **0.0 mm³** (was 1 643.8) | **THROUGH** |

    `PORT_INB`/`PORT_OUTB` are deep-embed spans for **bosses** and were never the
    wall; treating them as the wall is what caused this, and the fix removes that
    conflation rather than patching the numbers.

    **CARGO-03b — and the tenon that enters it is on a different datum. CLOSED 2026-08-24.**
    *(owner direction 2026-08-23: the wing root tenon has to be accounted for
    alongside the bearing seat.)*  The mortise is only half the joint;
    `wings_s1223_revo.scad` `fuselage_root_tab()` is the other half.  It fits in Y
    and fouls in Z:

    | Axis | Tenon span | Mortise span | Clearance each side |
    | --- | --- | --- | --- |
    | Y (chordwise) | +42.50…+72.50 | +42.10…+72.90 | +0.40 / +0.40 — correct |
    | Z (thickness) | +48.01…+68.01 | +52.10…+72.90 | **−4.09** / +4.89 — **FOULS** |

    Root cause is a **datum disagreement, not a size error**: `fuselage_root_tab()`
    centres the tenon on the wing **chord line** (hull Z **+58.01**), while
    `merge_cargo_interior.py` centres the mortise on **`WING_ROOT_Z`** (hull Z
    **+62.50**).  The two are 4.49 mm apart, against a 0.4 mm design clearance, so
    the tenon's lower 4.09 mm lands on solid wall.  The sizes themselves are right
    — 30.0 × 20.0 tenon in a 30.8 × 20.8 mortise is a sensible 0.4 mm/side fit.
    All three `WING_ROOT_TAB_*` constants still carry their original `VERIFY`
    comments in the SCAD; they were flagged as unchecked when written and never
    were.  Pick **one** datum for the joint and drive both files from it.

    **FIXED 2026-08-24 — the chord line is now the single datum.**
    `WING_ROOT_Z` 62.5 → `WING_CHORD_LINE_Z` (58.01), so the mortise is centred
    where `fuselage_root_tab()` already centres the tenon.  The chord line won
    because the tenon is a *wing* feature and the chord line is the wing's own
    datum; `WING_ROOT_Z` was a fuselage-side number with no geometric claim on the
    joint.  Nothing else reads it — the spar bore and the servo pad are both
    spar-relative — so the move disturbs nothing.  Measured after the re-cut:

    | Axis | Tenon span | Mortise span | Clearance each side |
    | --- | --- | --- | --- |
    | Y | +42.50…+72.50 | +42.10…+72.90 | +0.40 / +0.40 |
    | Z | +48.01…+68.01 | +47.61…+68.41 | **+0.40 / +0.40** |

    The joint now has the symmetric 0.4 mm/side fit its sizes were always chosen
    for.

    **Tenon depth is fine.**  Measured wall face at the mortise station is hull
    X −99.0 (port); a 12 mm `WING_ROOT_TAB_L` reaches X −111.0, still inside the
    wall band (−115…−99), so the tenon does **not** protrude into the cargo bay and
    clears the servo body by 10.66 mm and its horn swing by 12.66 mm.

    **Tenon vs the spar bearing seat — 0.23 mm, and that is the real number.**
    The tenon's forward face sits at 49.5 mm chordwise; the Rev S1b spar bore's aft
    edge sits at 45.15 + 4.15 = 49.3 mm.  Measured gap **0.226 mm** to the bore and
    **0.376 mm** to the spar tube itself.  Before Rev S1b the spar was at 0.171 c
    and the gap was ~23 mm; moving it to 0.35 c closed it to nothing.  At that
    spacing there is no material between the rotating bearing seat and the tenon's
    load-bearing face — treat it as zero and resolve it with the datum fix, because
    any correction that moves the tenon aft or the seat forward consumes it.

    **The tenon is not a plain block** — `wing_one_side()` drills the EDF ESC
    conduits straight through it axially ("tenon pass-through"), grooving its crown
    while the lower ~30 × 15 mm stays solid.  With those modelled, both ESC conduits
    pass the tenon cleanly (0.0 mm³); the blockage in CARGO-04 is the wall, not the
    wing.

    **CARGO-03c — the tenon is a STRUCTURAL joint element, and it has never been
    sized as one.** *(owner, 2026-08-23: "that mortise/tenon joint provides part of
    the structural joint at the wing root, since the wings don't rotate with the
    nacelles.")*  This contradicts `fuselage_root_tab()`'s own comment — "The tab
    provides radial restraint; the CF spar carries spanwise load" — which was
    written when the spar carried through.  Under SPAR-01 it does not: spanwise
    load terminates at the wall, and the tenon is part of how it gets there.
    **Correct that comment when the tenon is re-datumed.**

    Quantified by `tools/wing_spar_carrythrough.py` (tip bearing to root face
    88.0 mm; the wing is supported at the tenon and at the wingtip bearing, so
    whatever the spar hands the wing at the tip, the tenon reacts at the root):

    | Case | R_tip | Tenon shear | Tenon moment | Bearing stress |
    | --- | --- | --- | --- | --- |
    | limit (4 g) | 110.6 N | 110.6 N (24.9 lbf) | 9.74 N·m | 6.76 MPa |
    | ultimate | 165.9 N | 165.9 N (37.3 lbf) | 14.60 N·m | **10.14 MPa** |

    Bearing stress assumes the moment is reacted as a couple on the tenon's top and
    bottom faces over the 12 mm insertion, effective arm ⅔ of depth, bearing area
    = width × half depth.

    **The problem is that no CF-PETG bearing allowable exists in this repository.**
    The only CF-PETG number it carries is ≈5 MPa, and that is **bond**-limited
    (`docs/structural_analysis.md` §7.3), not bearing — against it the tenon is
    under-strength at FOS 0.49.  Bearing on a printed tenon in a printed slot is a
    different mode and almost certainly a higher allowable, but inventing one is
    exactly what root `AGENTS.md` §4 forbids.  So the sizing is inverted instead:
    for the §3 joint FOS target of **4.0** at the present 12 mm insertion the
    bearing allowable must be **≥ 40.6 MPa**; otherwise the depth has to grow:

    Bearing stress falls as **1/(W · L²)** — insertion depth is a *quadratic*
    lever, width only a *linear* one.  Both are capped by what the airframe will
    physically accept, measured by bisection against real parts in
    `tools/wing_root_deconflict.py` `max_tenon_envelope()`:

    - **Max width 39.2 mm.**  The forward face cannot move at all — the spar bore's
      aft edge leaves **0.20 mm** — so every millimetre of width has to be taken
      aft, and aft runs out at hull Y +81.7 against the **aft landing-gear bay**.
    - **Max insertion 20.1 mm.**  Past the ~16 mm wall band the tenon protrudes
      into the bay; it stays clear of the servo, both gear bays and the avionics
      bay, and what finally stops it is the **CARGO-01 payload envelope** at
      X −119.1.  Staying buried in the wall instead caps it at 16.0 mm.

    | If the coupon test returns | Depth @ W = 30 (present) | Depth @ W = 39.2 (max) | Verdict |
    | --- | --- | --- | --- |
    | 5 MPa | 34.2 mm | 29.9 mm | **impossible** — over max depth even at max width |
    | 10 MPa | 24.2 mm | 21.1 mm | **impossible** — over max depth even at max width |
    | 15 MPa | 19.7 mm | 17.3 mm | fits, deeper tenon |
    | 20 MPa | 17.1 mm | 14.9 mm | fits, deeper tenon |
    | 30 MPa | 14.0 mm | 12.2 mm | fits, deeper tenon |
    | 40.6 MPa | 12.0 mm | 10.5 mm | fits as-built |
    | 60 MPa | 9.9 mm | 8.6 mm | fits as-built |

    **The maximum tenon this airframe accepts is 39.2 × 20.1 mm (width ×
    insertion).**  At that size the joint reaches FOS 4.0 only if the measured
    bearing allowable is **≥ 11.1 MPa** — that number is the hard floor the coupon
    test has to clear.  Below it the tenon cannot be grown into compliance at all
    and the joint needs a different answer: a bonded doubler, a second tenon
    forward of the spar, or a metal insert.

    Note how little the width buys: going from 30 → 39.2 mm, the entire aft room
    available, takes only **13 %** off the required depth, because width enters
    linearly while depth enters squared.  Width is the lever to reach for only when
    depth is already against the payload envelope — i.e. between roughly 11 and
    15 MPa, where it is the difference between feasible and not.

    **DECISION RULE (owner, 2026-08-23): if CF-PETG cannot be sourced at ≥ 15 MPa
    fusion strength, the joint gets a second spar instead of a bigger tenon.**
    "Fusion strength" is the right property to name — the tenon reacts its couple
    on faces loaded across the print layers, so interlayer fusion governs, not bulk
    compressive.  15 MPa is a sound threshold: it is the first row in the table
    above that fits (19.7 mm at the present width, 17.3 mm at maximum width, both
    inside the 20.1 mm cap), and it sits above the 11.1 mm-floor with enough room
    that the joint is not built on the last millimetre of envelope.

    **The fallback is feasible, and it must go FORWARD of the main spar.**  First
    pass, Ø6 assumed, ultimate root moment 14.60 N·m, couple force = M / separation:

    | Station (mm from LE) | Separation from main spar | Couple force | Min bore wall | Nearest feature |
    | --- | --- | --- | --- | --- |
    | **14.0** | 31.15 mm | **469 N** | **3.23 mm** | Hall conduit, +11.25 mm |
    | 18.0 | 27.15 mm | 538 N | 4.14 mm | Hall conduit, +7.25 mm |
    | 20.0 | 25.15 mm | 581 N | 4.51 mm | Hall conduit, +5.25 mm |
    | 24.0 | 21.15 mm | 690 N | 5.10 mm | Hall conduit, +1.25 mm |
    | 85.0 | 39.85 mm | 366 N | **−1.69 mm** | tenon, +2.50 mm |
    | 90.0 | 44.85 mm | 326 N | **−2.37 mm** | tenon, +7.50 mm |

    Aft stations are **not available at any separation** — the section is too thin
    behind the tenon and the bore breaks out of the skin (negative wall).  Forward
    works, and further forward is better because separation grows and the force
    falls; **14.0 mm** is the pick, giving the largest separation still on a healthy
    3.23 mm bore wall and 11 mm of room to the Hall conduit at its new 30 mm
    station.

    **Why this actually fixes the problem, where a bigger tenon does not.**  The
    tenon reacts a couple on shallow faces; a rod reacts shear along an embedded
    length, and the wall can give it the same deep boss the main spar already has
    (`PORT_INB` −100 to `PORT_OUTB` −60 = 40 mm of embed):

    | Rod | Embed | Bearing | vs the tenon's 10.14 MPa |
    | --- | --- | --- | --- |
    | Ø6 | 16 mm | 4.88 MPa | 2.1× better |
    | Ø6 | 40 mm | 1.95 MPa | 5.2× better |
    | Ø8 | 25 mm | 2.34 MPa | 4.3× better |
    | **Ø8** | **40 mm** | **1.46 MPa** | **6.9× better** |

    At Ø8 × 40 mm embed the FOS 4.0 target needs an allowable of only **≈5.9 MPa**,
    against 40.6 MPa for the present tenon — so the second spar takes the joint out
    of the fusion-strength question almost entirely, and would clear even the
    repository's pessimistic 5 MPa bond-limited figure at FOS 3.4.

    It also **restores the tenon to the job its own comment already claims** —
    radial restraint and location, not moment reaction — which means
    `fuselage_root_tab()`'s wording becomes correct again rather than needing the
    CARGO-03c correction.

    **Costs to carry if this branch is taken:** 2 × 4130 rod (~24 g each at 100 mm
    of Ø8 × 1.5, so ≈**48 g / 0.106 lbm** added), 2 more wall bosses, 2 more wing
    bores, and a second bore through the tenon region — and the rod length and
    embed both still need sizing, since the table above assumes 40 mm by analogy
    with the main spar rather than deriving it.

    **Open:** add CF-PETG **fusion/bearing** coupons to the LG-11 coupon-test
    schedule (root `TODO.md` §1.1.4 already carries "Coupon-test CF-PETG"),
    printed in the tenon's own layer orientation.  **≥ 15 MPa → grow the tenon per
    the table; < 15 MPa → second spar at 14 mm.**  Re-run
    `tools/wing_spar_carrythrough.py` either way.

    **BUILT 2026-08-24, U5/KTD1: two-rod system, not a single rod vs. the
    tenon.** A feasibility pass against the corrected S1223 geometry (WING-01
    fix) found a matching Ø8.2 mm AFT rod does not fit anywhere aft of the
    main spar (spar bore aft edge 49.30 mm and the Hall conduit's fixed
    52.25..55.75 mm span leave no room); a smaller **Ø6.2 mm aft rod** fits
    **root-only** at **62.0 mm from LE** (picked within the 60..62 mm feasible
    band for maximum clearance margin to the Hall conduit's trailing edge —
    `tools/wing_spar_station_fit.py`), with the forward Ø8.2 mm rod unchanged
    at 14.0 mm. Both rods are root-only embeds (not full-span like the main
    spar — a root-reacting tie rod has no structural reason to reach the
    tip).

    The couple-force split is **not** the single-rod `F = M / separation from
    spar` method above: with two dedicated rods and no third reaction (the
    main spar rides in a rotating CLEARANCE bore at the wing root and reacts
    no moment about this axis), pure statics for two pin reactions gives
    **equal-magnitude forces**, `F = M / (rod-to-rod separation)`, independent
    of the spar's position — `tools/wing_spar_carrythrough.py
    report_two_rod_couple()`:

    | Rod | Station | D (nominal) | Embed | F (ultimate) | Bearing | FOS vs 5 MPa |
    | --- | --- | --- | --- | --- | --- | --- |
    | fwd | 14.0 mm | 8 mm | 40 mm | 304.3 N | 0.951 MPa | **5.26** |
    | aft | 62.0 mm | 6 mm | 42 mm | 304.3 N | 1.207 MPa | **4.14** |

    (48.00 mm rod-to-rod separation; ultimate root moment 14.60 N·m unchanged
    from the table above.) Both clear the §3 FOS 4.0 target against the
    existing 5 MPa bond-limited CF-PETG allowable — the aft rod needed its
    embed bumped from the WBS-convention 40 mm to 42 mm to clear (at 40 mm,
    FOS is 3.945, just under target).  No new coupon data required.

    **REF-MAT-001 added 2026-08-25** (`REFERENCES.md`) — the first peer-
    reviewed data point for CF-PETG in this repository (Batista et al. 2023,
    *Appl. Sci.* 13(23), 12701, ASTM D695 bulk compressive strength on 20%
    short-CF-reinforced PETG, ≈47–60 MPa).  It does not change anything
    above — bulk unnotched compression is not the bearing-in-a-hole mode
    either the tenon or the tie rods actually see, so it is not substituted
    into the FOS figures here — but it is real evidence the `enlarged_tenon`
    alternative's ≥11.1–40.6 MPa bar is plausibly clearable, which the
    coupon-test decision is still the correct way to confirm.

    **The tenon is traded out of the load path entirely** (not merely
    "restored" pending a coupon result, as the single-rod branch above
    described) — `fuselage_root_tab()` is now a pure locating/index feature,
    gated behind `TENON_LOAD_PATH = "two_rod"` in
    `wings_s1223_revo.scad` (default); the enlarged-tenon sizing above stays
    documented and buildable under `TENON_LOAD_PATH = "enlarged_tenon"` if a
    future coupon clears ≥ 15 MPa. Geometry: `wings_s1223_revo.scad`
    (`ROD_FWD_*`/`ROD_AFT_*`, `wing_root_tie_rod_fwd_bore()`/
    `_aft_bore()`), `merge_cargo_interior.py` (`ROD_FWD_*`/`ROD_AFT_*`
    wall bosses, mirroring the `PORT_INB`/`PORT_OUTB` main-spar-boss embed
    pattern — the forward boss's fuselage-side embed is 41 mm, not 40, to
    avoid an exact end-cap coincidence with the main spar boss that produced
    a non-manifold seam in the merged shell). CARGO-03c is CLOSED under this
    branch; the coupon test remains open only to *enable* the
    `enlarged_tenon` alternative, not to close this one.

- [x] **CARGO-04 — the aft EDF ESC conduit is blocked, and the Hall conduit runs
    inside the rotating spar. CLOSED 2026-08-24.** *(found 2026-08-23 with CARGO-03; same tool)*
    **BLOCKS the nacelle ESC harness and the tilt-encoder harness.**

    Owner requirement: the nacelle ESC and nav-light cableways must stay open.  The
    nav light is satisfied — it routes through the spar's ~5 mm ID and the spar bore
    is verified THROUGH (above).  The other two are not:

    | Route | Station (hull) | Obstruction | Blocked |
    | --- | --- | --- | --- |
    | EDF ESC conduit #1 (fwd) | Y +50.92, Z +66.92, Ø7 | — | clear |
    | EDF ESC conduit #2 (aft) | Y +58.92, Z +66.92, Ø7 | published shell | **172.3 / 172.9 mm³** |
    | Hall/encoder conduit | Y +35.57, Z +68.47, Ø3.5 | **rotating spar tube** | **468.1 / 450.1 mm³** |
    | spar bore / nav-light | Y +38.15, Z +68.42, Ø8.3 | — | clear |

    **EDF #2** is blocked by the same uncut wall as CARGO-03 (the blockage sits at
    X −112…−99 port, inboard of where the mortise cut starts), so fixing CARGO-03
    should clear it — **re-verify, do not assume**.  Both conduits lie inside the
    mortise footprint in Y and Z, so a correctly-cut mortise is their intended path
    and no separate penetration is needed.

    **The Hall conduit is a genuine Rev S1b regression.**  `HALL_CABLE_XFR` = 0.33 c
    and the spar moved to `SPAR_BORE_STATION` = 45.15 mm = 0.35 c — 2.58 mm apart,
    against a 4.15 mm spar radius plus 1.75 mm conduit radius, so the conduit lies
    **entirely inside the spar bore** and the rotating spar occupies it.  Before
    Rev S1b the spar sat at 0.171 c and the two were well separated; the S1b note in
    `wings_s1223_revo.scad` lists its consequential fixes but the Hall conduit is not
    among them.  Its own comment still reads "HALL_CABLE_XFR = 0.30c", which also
    disagrees with the 0.33 in force — fix the comment with the station.

    **RESOLVED 2026-08-23 by merging `feat/wing-spar-s1c-cableway-reroute`.**
    The owner's instruction — route the Hall 4-core **aft of the spar**, because
    the steel spar then shields it from the power feeds — was correct, and my
    analysis of it was wrong.  I evaluated "aft of the spar" against the EDF pair
    where it *then* sat (0.48 c, aft of the spar) and concluded the shielding could
    only work forward.  That branch had already moved the EDF pair **forward**, and
    with both moves applied the ordering is:

    | Feature | Station (mm from LE) | Hull Y |
    | --- | --- | --- |
    | EDF #1 — 40 A POWER | 22.75 | +15.75 |
    | EDF #2 — signal | 32.25 | +25.25 |
    | **spar bore** | **41.00…49.30** | **+38.15** |
    | Hall/encoder | 54.00 | +47.00 |

    The ferromagnetic spar now sits **between** the power pair and the sensor line,
    exactly as intended, and the Hall conduit is aft of it exactly as instructed.
    My Rev S1c edit (`HALL_CABLE_XFR` → 0.23256, 30 mm **forward**) is superseded
    and was dropped in the merge.

    The branch's reasoning is also better than mine on a point I missed entirely:
    both conduits are now **constant-mm stations**, matching the spar's own law.
    As chord-fraction bores they converged on the constant-mm spar as the chord
    tapered 129 → 93 mm, so the EDF pair entered the spar bore from 29.6 % span
    outboard and merged with it at the tip — a defect invisible at the root, which
    is the only station I checked.  `tools/wing_internal_clearance.py` (from that
    branch) samples the whole span and reports **PASS** on the merged source.

    **Two consequences the merge creates, both open:**

    1. **The Hall conduit now needs a tenon pass-through.**  At 54.0 mm it lands
        inside the tenon's chordwise span (49.5…79.5), and `wing_one_side()` cuts
        pass-throughs only for the EDF pair — `tools/wing_root_deconflict.py`
        reports the tenon blocking it by **65.0 mm³**.  Cut it the same way the
        EDF bores are cut.  (This is the consequence flagged when the aft option
        was first tabled; it has now materialised.)
    2. **The EDF pair no longer rides the mortise.**  At 22.75/32.25 mm they sit
        **forward** of the mortise (hull Y +42.10…+72.90), so they need their own
        wall penetrations.

    **BOTH CLOSED 2026-08-24, and one of them was never a defect.**

    * The **wall penetrations already existed** — the Rev S1c branch added
      `wing_harness_ports()` (2 × Ø8.0 EDF + 1 × Ø4.5 encoder per side) and wires
      them into `build_negatives()` through `wing_keepout_negatives()`, so the
      same solids the gear bay is trimmed against are the ones the hull is cut
      with.  The 10.4 / 0.5 mm³ residuals reported here were **a bug in
      `tools/wing_root_deconflict.py`, not in the shell**: it evaluated one camber
      midline for both EDF bores, when each is camber-centred at its own station
      and the two differ by ~0.8 mm in Z.  Fixed; both now read 0.0 mm³.
    * The **Hall tenon pass-through already existed too** — `wing_one_side()`
      cuts it at the 54.0 mm station.  The same tool was hardcoded to subtract
      *EDF* pass-throughs from its tenon model, which was correct before Rev S1c
      and wrong after it: the reroute moved the EDF pair clear of the tenon and
      moved the sensor conduit into it.  The model is now **station-driven** — it
      cuts a pass-through for whichever conduit actually falls inside the tenon —
      so a future reroute cannot invert it again.

    Verified against the re-cut published shell: all four routes read **0.0 mm³**
    on both sides, and `tools/wing_root_deconflict.py` reports
    **"CLEAR — servo mounts deconflict and every cableway stays open"**.

##### 1.1.1.2 *Cargo*

- [x] **★ CARGO-01 — the mission payload does not fit past the wing spar. CLOSED 2026-08-25 (U3/U4).**
    *(found 2026-08-23 while placing the VERIFY-tier cargo accessories against the
    baked hull, root `WBS.md` §1.1.0; measured by `tools/cargo_bay_envelope.py`)*
    **BLOCKS the cargo mission, the cradle/winch placements, and the §1.1.1.2.1
    winch build.  Needs an owner decision — do not resolve unilaterally.**

    `README.md` mission steps 6 and 9 require a **4 in × 3 in × 3 in
    (101.6 × 76.2 × 76.2 mm)** payload to be winched up through the clamshell
    aperture and carried inside the bay.  The wing spar crosses the bay laterally
    at the Rev S1b station (`merge_cargo_interior.WING_SPAR_Y` = **+38.15 mm**,
    `WING_SPAR_Z` = **+68.42 mm**), and its bore is cut the **full lateral span**
    (hull X −270…−70), so it sits directly across the payload's vertical path.
    The spar is continuous through the fuselage by design — `wings_s1223_revo.scad`
    Rev R2 makes it the unified rotating tilt-spar serving *both* nacelles, with
    "the second bearing … in the cargo bay" — so it cannot simply be routed around.
    Clearances below use the **wing's Ø8.0 mm** spar (the generous case; see
    CARGO-02 — the cargo shell still bores Ø12.3, which is worse), measured against
    the published shell and the baked door STLs (bay floor = closed-door crown,
    hull Z **+8.72**; aperture `merge_cargo_interior.APERTURE` = Y +2…+108):

    | Path into the bay | Clear | Needed | Result |
    | --- | --- | --- | --- |
    | Under the spar (Z +8.72 → +64.42) | 55.7 mm (2.19 in) | 76.2 mm (3.00 in) | short 20.5 mm |
    | Forward of the spar (Y +2 → +34.2) | 32.1 mm (1.27 in) | 76.2 mm (3.00 in) | short 44.1 mm |
    | Aft of the spar (Y +42.2 → +108) | 65.8 mm (2.59 in) | 76.2 mm (3.00 in) | short 10.4 mm |

    Every orientation is blocked; the **best case is 10.4 mm short**.  Rotating the
    payload does not help — its two smaller dimensions are equal, so 76.2 mm is the
    smallest face it can ever present.  This is **not** a Rev S1b regression: the
    pre-S1b spar (Y +31.7, Z ≈ +66.5) also crossed the bay, so the conflict has been
    latent since the spar was first routed through the cargo section.

    **RESOLUTION SELECTED 2026-08-23 (owner) — resolution 1, in the stronger
    form.**  The spars now **terminate at the fuselage wall** on a bearing in the
    side, rotate independently, and are driven by the nacelle servos; the couple
    they used to carry across is closed by a **CF thwart fore and aft of the bay**
    instead.  Verified adequate in `airframe/wings-nacelles/WBS.md` §1.1.2
    **SPAR-01** (`tools/wing_spar_carrythrough.py`).  With the spar stopping at
    X −100 / −240 the bay clear span is **X −240…−100 = 140 mm** at full bay
    height, and the 4 × 3 × 3 in payload fits.

    **CLOSED 2026-08-25.** The shell was re-cut (U3, `7bfccd3`) and the two CF
    thwarts closing the couple were added (U4). `tools/cargo_bay_envelope.py`
    now PASSES against the published, re-merged STL: measured interior
    170.6 mm (X) x 150.7 mm (Z), aperture 106.0 mm (Y) — the
    101.6 x 76.2 x 76.2 mm payload fits with margin on every axis. Closed
    together with **CARGO-02** below, the same shell edit.

    Candidate resolutions as originally tabled, retained for the record (the owner
    took 1; each of the others trades against a requirement that is currently
    fixed):

    1. **Split the spar at the centreline** into two stub spars landing on a
        centre rib, clearing the bay volume.  Cost: the continuous through-member
        that today carries nacelle tilt loads across the fuselage is lost, so the
        rib must take the full spar bending moment; re-opens the
        `CF-PLATE-2MM` cargo Y +30 ring sizing and `docs/structural_analysis.md` §3.
    2. **Move the spar station** clear of the aperture (forward of Y +2 or aft of
        Y +108).  Cost: breaks the 35 %-root-chord station that Rev S1b just fixed
        to match `wings_s1223_revo.scad` `SPAR_BORE_STATION`; both parts move.
    3. **Raise the spar** above the payload.  Requires spar Z ≥ +8.72 + 76.2 + 6.0
        = **+90.9 mm**, i.e. +22.5 mm above today's axis — well off the S1223
        camber midline, so the wing structure changes, not just the fuselage.
    4. **Re-scope the payload** to ≤ 63.9 mm (2.51 in) in its two smaller
        dimensions, carried aft of the spar.  Cost: amends `README.md` mission
        steps 6 and 9 and the `docs/CARGO_WINCH_SPECIFICATION.md` envelope.
    5. **Carry the payload slung below the hull** rather than inside it.  Cost:
        contradicts README step 9 ("pull the payload into the cargo bay and close
        the clamshells") and re-opens the drag/CG case.

    Until this is settled the cargo cradle cannot be placed: `cargo_cradle_autolatch`
    (110 × 80 × 72 mm) is sized for the 4 × 3 × 3 in payload and inherits the same
    obstruction.

- [x] **CARGO-02 — the cargo shell bores for a spar the wing retired. CLOSED 2026-08-25 (U3).**
    *(found 2026-08-23 alongside CARGO-01; gated by `tools/cargo_bay_envelope.py`,
    which fails loudly on the mismatch)*  **BLOCKS cargo shell print.**

    `airframe/openscad/wings/wings_s1223_revo.scad` Rev R2 (2026-07-18) states
    plainly that **"the 12 mm fixed CF tube is retired"**: the wing's single spar
    is now an **8 mm rotating AISI 4130 tilt-spar** (hollow ≈5 mm ID, carrying the
    nav-light 3-core), which is simultaneously the wing structural spar and the
    nacelle tilt axis, and it declares `SPAR_BORE_OD = 8.3` (8.0 mm OD + 0.15
    mm/side rotating clearance).  Three places still carry the retired 12 mm part:

    | File | Constant | Carries | Should be |
    | --- | --- | --- | --- |
    | `airframe/blender-scripts/merge_cargo_interior.py` | `WING_SPAR_BORE_D` | 12.3 | 8.3 |
    | `airframe/blender-scripts/merge_cargo_interior.py` | `WING_SPAR_BOSS_OD` | 22.0 | re-derive for a bearing seat, not a press-fit |
    | `current-specification/bom_revS.csv` | `CF-TUBE-12MM` | 12 mm OD CF tube ×2 | 8 mm OD AISI 4130, hollow 5 mm ID |

    A 4.0 mm diametral over-bore on a **rotating** spar is not a slip fit, it is a
    missing bearing: the Rev R2 note is explicit that the cargo-bay end carries the
    **second bearing** of the tilt axis, so the shell needs a bearing seat sized to
    the chosen bearing, not a clearance hole.  Rev S1b reconciled the spar
    **station** across the wing and the cargo shell (that was the §1.1.2
    spar-interface blocker) but left the **diameter** unreconciled, so this is the
    same defect class re-appearing on the other dimension.

    Sequencing — **settled 2026-08-23.**  CARGO-01 took resolution 1 (spars stop
    at the wall, independently rotating, nacelle-servo driven; see
    `airframe/wings-nacelles/WBS.md` §1.1.2 **SPAR-01**), so the shell edit is now
    fully specified and CARGO-01/CARGO-02 close together in it.  The bore is no
    longer a full-span clearance hole at all: it becomes a **bearing seat in the
    lateral wall** sized to the chosen bearing for an 8 mm rotating spar, and it
    stops at the wall (inboard end X −100 port / −240 starboard) instead of
    crossing the bay.  `WING_SPAR_BOSS_OD` is re-derived from that bearing's OD
    rather than from the retired Ø12 press fit.

    **CLOSED 2026-08-25.** `WING_SPAR_BORE_D` is 8.3 mm (matching the wing's
    `SPAR_BORE_OD`); `WING_SPAR_BOSS_OD` is 27.7 mm, derived from the F688ZZ
    bearing seat, not the retired Ø22 press fit; `bom_revS.csv`'s
    `CF-TUBE-12MM` row is marked SUPERSEDED (qty 0), retained for
    traceability, citing `SPAR-TILT-4130` as the single active spar row.

**Rev R shell updates (sensor/antenna mounts; carried fwd from Rev O, 2026-05-24):**

- [x] (superseded, closed 2027-01-02, S10: the one-piece forward hull replaced this shell) **cargo_sect_shell24.stl** — regenerate from `serenity/stl/cargo_sect_shell24.scad` (cargo nadir FPV mount added)
    - Both outputs go to `thingverse-serenity/files-hollowed-18in/`

###### 1.1.1.2.1 *Cargo Handling*

**Cargo handling equipment:**

- [x] **Mounting hardware — 8 STLs** generated by `serenity/stl/generate_cargo_mounts.py` (Python/trimesh/manifold3d). Output: `thingverse-serenity/files-hollowed-18in/cargo_*.stl` *(done 2026-05-30, PR #21)*
    - [x] cargo_winch_motor_mount (CF-PETG), cargo_winch_spool (PETG), cargo_door_servo_bracket (CF-PETG), cargo_release_servo_bracket (CF-PETG), cargo_drv8833_tray (PETG), cargo_cradle_autolatch (PETG), cargo_gps_retention_ring (PETG), cargo_fpv_bezel (PETG)

- [x] **Cargo gondola shell** — SUPERSEDED 2026-09-15 (plan 2026-08-25-002 U6): the published shell is `cargo_sect_shell24_2mm_repaired.stl` from `merge_cargo_interior.py`; no gondola part exists or is needed. Was: create `serenity/stl/s_cargo_gondola_shell.scad`: 112×85×22 mm belly pod, 4× M3 hard point pattern, 18 mm protrusion below hull line
- [x] (superseded 2026-11-16 by TEDF-10: the cargo doors are fused into the skin and the belly service panel with captive fasteners replaces them, plan 002 KD5 and R12) **Clamshell door halves** — `cargo_door_port.stl` + `cargo_door_stbd.stl` generated by
    `serenity/stl/generate_cargo_doors.py` Doors hinge on port and starboard sides and meet at the centerline.  Doors open out to 180 deg, allowing landing over and loading 4"x3"x3" cargo payload, or raising/lowering it in flight via the internal winch. (trimesh/scipy bilinear interpolation from Rev-O shell belly faces). 8-barrel piano hinge, 3 mm CF rod, 3.15 mm bore.
- [x] **`cargo_sect_shell24.scad` Rev S** — belly opening (100×9×165 mm), 2× hinge-pin blocks
    (3.3 mm bore + M3 grub-screw tap), 2× SG90 servo mounting pads (4× M2.5 pilots each), 4×
    latch-catch lips (Z=42/122 mm at each X frame edge). *(done 2026-06-01)*
- [x] **`cargo_sect_shell24.scad` Rev S1** — wing root mortises (30.8×20.8×15 mm), spar bearing
    blocks (22 mm OD × 10 mm boss, M3 grub-screw), full-Z spar bore (Ø12.3 mm), and nacelle tilt
    servo mount blocks (52×30×8 mm, 4× RX-M3×5.7 inserts) at port + stbd interior Z walls.
    All 4 spatial conflicts resolved (NSVMT_X_CEN moved AFT to −147.6 mm). Load FOS ≥ 11 vs 4.0
    AUVSI target. *(done 2026-06-08, PR #42)*
- [x] **`cargo_sect_shell24.scad` Rev S2** — Inara and River avionics bay dorsal standoffs
    (8× M3 boss posts, ±40×±25 mm pattern) + dorsal access panel cuts (62×42 mm each) for TACCO
    (55×35 mm) at port half (Z_CEN=118 mm, Inara) and stbd half (Z_CEN=45 mm, River). GPS_PORT/STBD
    colocated for minimal SMA routing. *(done 2026-06-08, PR #42)*
- [x] **`cargo_sect_shell24.scad` Rev S3** — Faraday enclosure space allocation.
    Panel cuts enlarged 55×35 → 62×42 mm; boss offsets updated ±40×±25 → [TBD pending PCB layout — hole pattern must be derived from Pilot.kicad_pcb / XO.kicad_pcb once layout is complete] to match
    Faraday tray corner mounts; bay Z centers adjusted ±1 mm (Inara 118→119, River 45→44) for 10 mm
    inter-bay gap; FARADAY_* envelope parameters (95×65×65 mm, 1.5 mm Al wall, 25 mm fan) added.
    *(done 2026-06-08, PR #42)*
- [x] **`nacelle_servo_bracket.scad`** — U-channel saddle clamp for DS3218MG nacelle tilt servo;
    4× M3×10 SHCS flanges at ±17.5×±8 mm; 10×6 mm lead notch; FOS_shear=85.7. *(done 2026-06-08)*
- [x] **`REVN_BUILD_GUIDE_24IN.md` Phase 3 anti-rework** — spar grub-screw torque sequence
    (0.5 N·m each, before foam pour) with consequence documentation. *(done 2026-06-08)*

- [ ] **`cargo_sect_shell24.scad` — shuttle exterior fairing profiles on Z walls.**
    Canonical Serenity shuttles (Shuttle 1 = Inara's, Shuttle 2) sit just above the wing roots on
    the exterior Z faces of the cargo section. Their outline profiles need to be added as raised
    exterior features at Y≈−273..−213 mm on both Z walls, matching the canonical hull geometry.
    Interior avionics zone (Inara + River dorsal band) coexists — shuttles are exterior, avionics
    interior. Reference the Thingiverse low-detail hull for shuttle fairing geometry.
    **BLOCKS canonical hull fidelity (CLAUDE.md requirement: keep skin geometry true to reference).**

- [x] **Avionics dorsal access covers / Faraday tray lids for Inara and River bays (two parts).** SUPERSEDED 2026-09-15 by D-T5-3 (`docs/CARGO_SECTION_LAYOUT.md`): both trays leave the cargo section; the covers move with them (owner to confirm the relocation target).
    Create `inara_access_cover.scad` and `river_access_cover.scad` (or a single parametric SCAD):
    Cover footprint 105×75 mm with 5 mm shoulder lip seating on hull skin around 95×65 mm opening.
    Copper-foil-lined PETG or 0.5 mm Al sheet; Ø38 mm GPS clearance bore at GPS offset from cover
    center (Inara: offset −13.3 mm in Z from bay center; River: offset +0.7 mm in Z from bay center).
    4× M2 flathead captive screws at ±40 mm (X) × ±25 mm (Z) from cover center for EMI-seal clamping.
    Must be removable with common hand tools per CLAUDE.md field disassembly requirement.
    Ref: FARADAY_* parameters in cargo_sect_shell24.scad Rev S3; CLAUDE.md §1.4.1.
    Add to Phase 0 print schedule.

- [ ] **Update REVN_BUILD_GUIDE_24IN.md bay layout table** to reflect revised avionics stack
    positions (Inara + River in cargo section dorsal band; Shepherd Book in head section forward;
    Simon in the rear cone before the aft-EDF phase, in the middle ring after; pre-shift record). Current guide Bays A–E are from an
    older layout that does not match the cargo-section dorsal placement in Rev S (formerly
    Rev R — the axis-bug fix in §1.1.1.0a doesn't change the bay positions this item refers to).

- [x] **Regenerate `cargo_sect_shell24.stl`** — SUPERSEDED 2026-09-15 (U6): the SCAD path is retired; the shell is regenerated by `merge_cargo_interior.py` (Rev T5, 2026-09-15). Was: from the current Rev S SCAD source (includes the
    Rev R2/Rev S GPS/avionics/nadir-camera axis-bug fix, §1.1.1.0a). Run:
    `openscad -o airframe/stls/fuselage/cargo_sect_shell24.stl
        airframe/openscad/fuselage/cargo/cargo_sect_shell24.scad`
    Verify in slicer: wing mortises at both Z walls; spar bore at X=−70 mm; 8 dorsal boss posts;
    two 62×42 mm dorsal panel openings. Z-range must be 0..163 mm; all features inside hull skin.
    **BLOCKS Phase 0 cargo section printing.**

- [x] (superseded 2026-09-21: the DRV8833 and its tray are retired, and the doors it drove followed on 2026-11-16, TEDF-10; closed 2026-12-26, S8) Add DRV8833-tray boss locations to `cargo_sect_shell24.scad` interior drawing notes
    (Phase 1 pre-pour checklist reference). **The N20 motor-mount boss is dropped** — the
    winch now mounts on two pedestals, tracked separately in §1.1.1.2.1a.
- [x] (superseded 2026-11-16 by TEDF-10: the cargo doors are fused into the skin and the belly service panel with captive fasteners replaces them, plan 002 KD5 and R12) Add SG90 bell-crank boss to inner face of each door panel for pushrod attachment.
    - Export gondola shell to `thingverse-serenity/files-hollowed-18in/`
    - **BLOCKS Phase 8**

###### 1.1.1.2.2 *Cargo Section Rev T5 / T5b / T5e Layout (2026-09-15 / 2026-09-16)*

Record: `docs/CARGO_SECTION_LAYOUT.md`, `docs/TILT_ACTUATOR_SELECTION.md`,
`docs/TILT_ACTUATOR_OPTIONS.md`; proof `tools/cargo_layout_fit.py` (PASS 2026-09-16, Rev T5e shell).

- [x] **Canonical forward cargo ramp sealed** (plan 2026-08-25-002 U2, KTD1) — fused fairing on the measured flank profile with recessed panel lines; ray map 100 % closed. *(done 2026-09-15)*
- [x] **Tilt actuator worm-drive bracket + worm + wheel** — `tilt_actuator_bracket.scad`, STLs exported, six foot bosses merged. *(done 2026-09-15; re-cut 2026-09-16 Rev T5e: 20D + six-start Ø26 worm, board rails outboard, worm slot, feet moved)*
- [x] **Battery cradle** — `battery_cradle.scad`, four roof hangers merged; cradle-vs-straps evaluated. *(done 2026-09-15)*
- [x] **GPS ×2 dorsal cups, winch pedestal reservation** — merged in hull frame. *(done 2026-09-15)* Both removed 2027-01-02, GPS-SEAT.
- [x] **Void formers for the optional chin pour** — `tools/gen_cargo_void_formers.py`, 4 STLs. *(done 2026-09-15; 5 STLs from 2026-09-16 — `node_bay` added)*
- [x] **D-T5-3 — avionics nodes in the cargo section** — CLOSED 2026-09-16 (Rev T5e): all four nodes placed and proven — FC2/FC3 aft strip Y 99.5..121.5 / Z 87..124; CN2/CN3 flat on the chin floor Y −58..0 / Z 66..88 on `chin_node_shelf.stl` (4 floor bosses merged). The chin FLANKS were measured short three times (2026-09-15 ×2, 2026-09-16); the shoulder pockets were rejected (55 × 31 window). `docs/CARGO_SECTION_LAYOUT.md` §0/§3a.
- [x] (superseded 2026-12-20 (owner, Brief H1-B): one drum on the belly panel, on the centerline, not a twin-drum bridle; closed 2026-12-28, S7) **WINCH-D — `CARGO_WINCH_SPECIFICATION.md` Rev D**: twin-drum bridle at Y 55.5, lines at X −200.75/−138.95, drums Z 133.4..149.4, pedestal bosses at X −211.75/−127.95. (GH #296)
- [ ] **WINCH-PANEL-FIT** — [STD] S7 2026-12-20: `tools/winch_packaging_fit.py` now tests the H1-B
    panel station (X 0, Y 356.5, axle Z 119.0 (112.0 since the panel went flush with the canonical belly, 2027-01-02), stack mirrored, servo to starboard) and FAILS: the servo's
    outboard end cuts the starboard lower wall (X -59..-66.5, Z 108-123, Y 370-386, up to 0.05 in2 per
    slice); no Y 346-362 or Z 119-131 clears it. A 0.30 in (7.5 mm) port shift clears the hull and all
    other cargo items but puts the drum off the fairlead plane. DECIDED 2026-12-20 (owner): winch AND fairlead
    (and hook recess, line guard) shift 0.30 in to port (WINCH_X 7.5); winch_packaging_fit PASS, duct tool fails only on
    the Observer (Theme A resize). Ledger lateral CG -0.2 -> 0.0 mm. Snatch-block 2:1 rig was chosen, then WITHDRAWN 2026-12-20 (owner rule: the line
    shall fail safe with a controlled shed that avoids entanglement; an anchored end cannot shed a snag without
    power). Single line, winch and fairlead 0.30 in port, slip 8.0 N; payload CG 0.30 in port (about 2.4 oz-in roll
    trim, ESTIMATE). Snatch parts and anchor hardware removed; heaviest payload T/W back to 1.20.
    FINAL 2026-12-20 (owner): servo -> Feetech STS3032 standard (REF-SENSOR-071; owner chose over C036); clears hull
    centred, so winch, fairlead and payload are back on the centreline (WINCH_X 0). Saves 39 g. Open: price, cradle
    retention strap, confirm the TTL bus on J_FLEX (spec 5.1.1), torque at 5.4 V is an interpolation.
    FINDING: with 39 g less aft of the pivot, hover_trim_rcs projected CG is 1.263 mm aft of the pivot against the
    R23 window 1.265-2.701 mm: 0.002 mm forward of it (test_hover_trim_rcs fe_move fails; G2/OD-23 watch item).
    Containment check vs the generated parts (2026-12-20): FM1 axle was 46 mm against 49 mm across the pedestal
    outer faces, so no circlip room -> BOM SHAFT-SS-4MM now 55 mm (FIXED). FM2 steel sleeve bore in the spool (OK).
    FM3 pedestal feet and the fairlead/anchor block through-bolt the panel with backing plates (OK). FM4 keeper bar
    over the spool needs Z >= ring top (axle +15 = Z 134) and would enter the R11 cable corridor (Z 135-159, Y 327-352);
    FM4 2026-12-20: bar Y 353.5-359.5, Z 135-136 clears hull+corridor (1.5 mm); seats DONE 2026-12-26 (posts to axle +16, #2-56 inserts, 1.6 mm wall CLOSED 2026-12-26). FM5: owner chose D 2026-12-21; shim pocket redrawn 2026-12-26 (pawl spring),
    bus: owner chose S7-BUS A 2026-12-21 (wired-AND, 3V3 pullup; B dropped, no free pin).
    **WINCH-PAWL-REDESIGN (geometry DONE 2026-12-26, owner chose Brief S7-PAWL C):** one clutch, sprung by two nested
    pairs, sets the shed load; the pawl only locks; a tube in two bearings replaces the fixed axle, whose port clamp the
    servo bore had cut away. `tools/winch_hardware_sizing.py` PASS (25 parts, no clash, lowest FS 4.3).
    **FIT CLOSED 2026-12-28:** `winch_packaging_fit.py` exits 0. This item stays open for the bench test below, the
    100-cycle pawl test and the line-shed test.
    **WINCH-CLUTCH-TEST (OPEN, blocks slung flight):** owner accepted the solenoid (Adafruit 2776) and dry Rulon J lining
    for the bench test 2026-12-27 (spec §3.5, §3.8.2); flight use waits on that test; confirm spring washers; source ring magnet MAG-RING-WINCH (the old 4 mm magnet could not work); bench-test shed
    load, solenoid hold current, angle calibration (spec §8 item 5); firmware wind-in. Link + AK7455 post DRAWN 2026-12-26.
    Ledger 2026-12-26: servo, solenoid and pedestals now at their drawn centers, not the axle; CG moves 0.006 in (0.14 mm) aft.
    2027-01-02 PORT FOOT REDRAWN (found in the 3D assembly): its servo cradle ran 0.68 in (17 mm) past the panel edge into the hull's port wall. Two ear posts replace it, 0.19 oz (5.5 g) lighter with its four screws; ears also moved 0.08 in (2 mm) forward to match the maker drawing. Check: `tools/tests/test_winch_port_foot.py`. Open: measure the ear holes, test print.
    Cargo Observer (20 x 50 x 62 mm) keeps its place, Y 372-422, only with the button-head pivot screw: 0.08 in (2 mm) gap.
    Connector candidate: JST SM 4-way latched (SMP-04V-BC + SMR-04V-B), 3 A, UNVERIFIED. **CARGO-HOOK (OPEN):** see `docs/WBS.md`.
    DEFERRED (owner 2026-12-21, after first flight): consider LibreServo-v4 board swap into the STS3032 body
    (revision details UNVERIFIED; not in Rev U scope). Briefs S7-FM5 and S7-BUS are decided (docs/THEME_H_DECISION_BRIEFS.md).
    `tools/cargo_layout_fit.py`: door gateway and internal payload/roof winch retired (KD5, H1-B); it
    still FAILS on pre-existing items: tilt controller board vs hull (83 mm3) and vs worm (1,003 mm3
    each side, TC-BOARD), chin nodes N1/N3 vs hull (11 mm3), gap-only on the chin shelf and N4.
    **CARGO-LAYOUT-TOOL (CLOSED 2026-12-28, owner):** re-run, it fails only on N2 and N4 at the old strip seat they left on
    2026-12-27: 0.23 and 0.24 in3 (3,694 and 3,961 mm3) into the tilt controller boards, and 15 mm3 inside the 2 mm
    gap to the hull. Putting the boards at their real place makes them hit the roof battery cradle, which is retired
    too, so the tool checks a layout that no longer exists. `cargo_duct_layout_fit.py` and `cargo_bay_mounts_check.py`
    hold the present layout and pass (the second lists the gear overlap as open). The owner named those two in the S7
    exit. This tool is no longer a gate; other tools still import its envelopes.
- [x] (CLOSED 2026-12-28, S7: the owner chose the belly panel mount, Brief H1-B, and the STS3032 servo; `tools/winch_packaging_fit.py` exits 0 at the panel station) **WINCH-PKG-01 — ★ owner decision: the Rev C1 winch stack does not fit the one-piece forward hull as specified (2026-11-07, `tools/winch_packaging_fit.py`, Claude Opus 5.5).** At the layout reservation (X 0, Y 14.04 in (356.5 mm), axle Z 8.72 in (221.4 mm)) the SPT5425LV clashes with the hull wall by 0.37 in² (241 mm²) of section and both pedestals and the solenoid also clash; 523 hull-clear placements exist (X −2.36…1.57 in (−60…40 mm)) but none of the 30 nearest the payload centre is clear of the tilt-actuator worm/motor/brake (up to 0.354 in³ (5,800 mm³)). Options (a) aft/low spool + bridle/fairlead, (b) right-angle or belt servo, (c) move the tilt hardware, (d) two spools. Detail: `docs/CARGO_WINCH_SPECIFICATION.md` §3.11. Blocks the six Rev C winch STLs and their BOM mesh sync. Exit: one option chosen, stack clear of hull + layout solids in the tool (exit 0).
- [ ] **OBS-CARGO — Cargo Observer mount.** 2026-12-27: `cargo_observer_mount.scad`, open frame for the 1.97 x 2.28 in (50 x 58 mm, Rev U4) board on the belly panel, 0.13 oz (3.8 g); it replaces the archived shield can (owner: no EMI hardening off the PCBs). 2026-12-28: the Rev U4 frame ran 0.06 in (1.5 mm) past the panel opening's aft edge (Y 424), so the panel could not come out with it; the upright moved into the bare strip aft of the SoM (aft face Y 422, screws back at Y 413 and 417), and `tools/belly_panel_fastener_fit.py` now fails on that. Board top tab counted. `tools/cargo_bay_mounts_check.py`: clear of hull, winch, pawl and nodes. Watch: 0.2 in (5 mm) from the Ethernet header mouths to the winch gears for plugs and wire bend. 2027-01-02: its foot overlapped the winch's hook-pocket flange by 0.006 in³ (95 mm³); trimmed to clear, now 0.12 oz (3.5 g), found by `tools/s9_placement_check.py`. Open: camera (mono IMX296) and laser chosen by the owner 2026-12-28 but no maker figure for height, lens or mass, so neither is placed; panel pads and inserts. The old belly bosses are gone from the recut hull.
- [x] **T5e — tilt bracket re-cut** — DONE 2026-09-16. The tilted-motor idea was tried in `cargo_layout_fit.py` and REJECTED (a coaxial motor's gap to the wheel tip is `WORM_PD/2 − MOTOR_D/2 − m` at any worm angle, and a worm swung ≥ 5° aft lands on the port hoist line at Y 55.5). Built instead: Pololu 20D 25:1 CB (#3712) + six-start m1 Ø26 worm (C 33, 144 °/s no-load), motor 2.0 mm above the wheel tip. Closes **T5d-1**; also found and closed **T5d-2** (T5b board rails ran through the worm — board now on the web's OUTBOARD face, Y 55..97.9 / Z 83..119.5) and **T5d-3** (web not cut for the worm; brake guide straddled the web). Shell re-merged (287.2 cm³ / 301.6 g), all gates PASS, STLs exported (bracket 16.3 g, worm 6.0, wheel 6.9, guide 2.1, chin shelf 9.4).
- [ ] **NODE-SADDLE — aft nodes N2 and N4.** 2026-12-27: `cargo_node_hanger.scad`, a carrier for the bare PB2-I and cape that slides up between two roof hangers and locks with one screw from below. 0.42 oz (11.8 g) per node (0.28 oz (8 g) was booked). Clear of the hull and equipment; at 30.5 lbf (135.5 N), which holds FOS 3.0, stress is 9,800 psi (68 MPa) of 11,600 (80) [REF-MAT-019]. Hangs from two ribs a side under the roof since 2027-01-02 (GPS-SEAT), was the antenna cup floors. Redrawn 2026-12-27 for the measured PB2-I (see NODE-CAPE-HOLES). Open: vibration isolation (the pouch foam gave it); pull test of one printed rib with its nuts; ribs are in the recut hull (TEDF-10).
- [ ] **TILT-GEAR — BUILD-BLOCKING, found 2026-12-27:** each wheel overlaps the aft landing gear by 503 mm3 (0.031 in3) and each bracket by 17 mm3; settle it with LG-LOADPATH (`airframe/landing-gear/WBS.md`). **Scoped 2026-12-28 [MESH], port side:** 394 mm3 is the gear bay print and 109 mm3 the leg frame, at X 42–47, Y 375–386, Z 130–158. A cut-away wheel cannot work: the wheel turns 1.39 times over the 140 deg sweep. Three ways out, each with a catch: (1) wheel 0.8 in (20 mm) inboard clears the gear but enters the chin holder keep-clear zone; (2) gear bay about 0.43 in (11 mm) aft clears it but crosses the hull split at Y 435; (3) a 20-tooth wheel (radius 11 mm) only just clears at 10.7–12.8 mm and drops the worm and motor. Torque is not the limit (10x margin at 40 teeth). **DECIDED 2026-12-28 (owner): move the aft gear; the 40-tooth wheel stays.** Drawn 0.65 in (16.5 mm) aft, hip Y 422.16 (Brief H7): wheel plus a 0.12 in (3 mm) running gap clears tab, bay and swept leg by mesh, and the wheel can slide off its shaft. CORRECTED 2026-12-28: closes when S12 (Theme G) makes the gear cuts in the hull, not at S48, because the owner put the gear on hold. Torque: the 64 mm nacelle needs about 6.3 lbf·in (0.71 N·m), not 0.177 N·m; margin at 40 teeth is 2.5, not 10. Same day: `lg_r6_3_0in_hull_legs.stl` had drawn the FORE legs with the AFT build (one `BAY_STATION` for all four corners); corrected at the source. The hull's gear opening was cut with the wrong fore legs in the set: re-cut it in S48. **TILT-STATION is DONE (2026-12-27).** The tilt drive prints now sit on the hull and wing shaft bores at Y 14.37 in (365.0 mm); the hull bosses were already there. The controller board moved aft of the worm (Y 382.5, Z 157.0). Also corrected: bracket feet ran 0.12 in (3 mm) into the hull bosses and their screw holes were filled in; the starboard wheel's hub ran through the bracket web (now the same part turned about Z). `tools/cargo_duct_layout_fit.py` had never counted the starboard drive, which stood in the Flight Engineer power module: the module's ASSUMED envelope is now 2.17 × 2.24 × 1.77 in (55 × 57 × 45 mm) and Theme A shall design the board to it. With the gear mesh corrected the RCS gateway moved to the roof, clear of N4's way out.
- [x] **HARN-CLIP — encoder-harness turn-down clip.** CLOSED 2026-12-28: not needed, **BHD-04** turns the lead down before the wheel.
- [x] **NAV-LEAD-FUSE — nav-light lead inside the fuselage.** DONE 2026-12-27 (`tools/fuselage_feed_route.py`, `docs/figures/fuselage_feed_route.png`): each lead lies on top of the four feeds from the spar mouth through the tilt bracket notch, then runs over them and aft to the aft node on its own side, 3.14 in (80 mm), bend 3 × OD, clear by 0.02 in (0.5 mm) or more. ASSUMED: the aft node drives the WS2812C nav lights; no board is named in `avionics/`, so Theme A shall confirm it. The nacelle side is NAC-64-NAV-CROSS.
- [ ] **FEED-10AWG-FUSE — the eight 10 AWG nacelle feeds inside the fuselage.** 2026-12-27: run drawn and checked (`tools/fuselage_feed_route.py`, `docs/figures/fuselage_feed_route.png`). From each spar mouth the four wires pass forward of the worm wheel, through a new notch in the tilt bracket (one cable tie on a printed tongue binds them there) and end 0.2 in (5 mm) under the Flight Engineer power module: 1.60 in (41 mm) each, bend 3 × OD, clear by 0.06 in (1.6 mm) or more, landing gear included. BOM and ledger now carry all eight at 4.6 oz (130 g), no slack or lugs. Open: the Flight Engineer end termination (NAC-64-FUSE-COORD; there is little room for a lug under the module, so Theme A shall put the terminals where these wires arrive); the socket datum (NAC-64-SPAR-LEN).
- [ ] **BHD — cargo bulkhead in-context fit check (2026-10-07, Claude Opus 5.5).** `tools/cargo_bulkhead_context.py` (58 solids, 1,653 pairs, door 0–180° sweep, 10 AWG corridor search) FAILS: 53 clashes, 12 desyncs. Record + renders: `docs/CARGO_BULKHEAD_FIT_CHECK.md`. Close each sub-item, then make the gate pass.
    - [x] **BHD-01 — bore the bonded root flanges** — DONE 2026-10-07: generator subtracts `mci.wing_keepout_negatives()` (less mortise); flange overlaps 0; −2.6 g solid per flange. (`generate_wing_root_flange.py` cuts no spar Ø20.4 / shaft Ø4.4 / encoder Ø7.5 / nav Ø4.2 penetrations; spar ∩ flange 1,566 mm³ P/S). BUILD-BLOCKING. Reuse `merge_cargo_interior` bore cuts; −2.1 g per flange.
    - [ ] **BHD-02 — gear bays vs wing root** (bay ∩ CF spar 973/968 mm³, ∩ flange 1,579/1,526, ∩ wing 1,181/1,467, ∩ 10 AWG and nav bores). BUILD-BLOCKING; reopens LG-10.4. 2026-10-10 (Claude Opus 5.5): per-feature census `tools/landing_gear_bay_function.py` + option study `docs/BHD02_OPTION_STUDY.md` (A flange cut FOS 21.9→10.5; B1 cluster rotation REJECTED, B2 wing relief FOS ≥ 4.8; C handed vs shared bolt bearing 3.97 / 3.65 → 4 mm backing plate).
        - [x] **BHD-02a — owner decision A** — DECIDED 2026-10-10 (Stab-Rabbit-coding): **move the fore bay station**, not cut the flange. Sweep (`bhd02_option_study.py --sweep fore-port`): fore hip at Y ≤ −36 clears flange, spar, wing, head/cargo collar, chin nodes, cradle, harnesses and tilt drive (−32: 1 mm³ flange; −28: 116). Feet move ~35 mm forward → wheelbase 170 → 205 mm; level 4-pt aft share 43.1 → 44.3 % (24.2 → 24.9 J), governing 6 ft tail-down case (50 %, 28.07 J) unchanged.
        - [ ] **BHD-02f — fore station re-layout — BLOCKED on owner** (2026-10-10, study §10 "No clean fore station"): at Y −38 a third of the bay footprint is off the hull (flank curls into the chin ramp; lower-forward M3 0 mm³ flange, forward ear+gusset loose 1,561 mm³) and the bay hits the TACCO pouch; no Y clears the root flange with the footprint on the hull. Recommended hybrid: hip Y −16 (X −115.0 / −224.8) + smaller flange notch 5,361 mm³, FOS 16.1, off the spar, TACCO 0, coverage 0.92. Canonical corners left at the LG-10.2 station.
        - [x] **BHD-02h — mirrored handedness + conforming-seat machinery** — DONE 2026-10-10: CORNERS hand column, mirrored `hull_legs()` / census / `mci._plate_frame`; `mci.lg_skin_layer` (hull rebate + collar) and `tools/generate_lg_bays.py` (printed flange + liner) from one skin-following definition; aft bays generate as ONE body (fixes BHD-14 at the aft station once published).
        - [x] **BHD-02i — lower-forward M3 bears on nothing** — DONE 2026-10-12: the generator seats every M3 on flange + collar (aft bolt moved up 7 mm); `tools/lg_collar_integrity.py` verifies bearing on the merged hull. (found 2026-10-10, pre-existing): the (−17.5, −43) bolt at both aft bays has 3.4 / 5.4 mm³ of flange around it (others 275 mm³) — the flank curls under there, 15–17 mm inboard of the flat seat; today's flat bay clamps it over air. Generator to relocate any bolt lacking flange AND hull-collar material; hull bores follow via `lg_bay_corner_params.py`.
        - [ ] **BHD-02j — publish the generated bays**: run `generate_lg_bays.py`, re-merge the hull with `LG_CONFORM`, point the census / assembly / exporter at the per-corner STLs (drop the shared `bay` from `export_landing_gear_stls.py` COMMON), re-run seat-fit, wing-clearance, bulkhead and stance gates.
        - [x] **BHD-02b — owner decision B** — DECIDED 2026-10-10: **redesign the wire geometry** (not a wing relief). Applies to the AFT corners only once the fore station moves (fore clusters then clear the wing). Moving the aft station does not help (wing 874 → 43 mm³ at +32 mm).
        - [ ] **BHD-02k — energy-absorber wire layout is physically impossible as drawn** (found 2026-10-10 by the census's new wire / stop-pin solids): (1) 4 sockets in ONE row at `WIRE_STAGGER` 3.5 mm pitch, but wires are Ø4.26 ductile / Ø3.59 spring (sizing re-solve grew them) — adjacent wires overlap 21–54 mm³ at rest and the Ø4.9 socket bores merge; four Ø4.9 bores cannot fit the 14 mm `LUG_W` in one row at any pitch (19.6 mm); (2) `posed_wire()` `rotate([0,0,90])` sends the bow along the PIN axis, not the swing plane its comment claims — at full stroke (5.7 mm) the outer wire reaches y ≈ 13, through the clevis ear (7.5..10.5); (3) DONE: the boss root sat 6 mm into each wire's free span (wires ∩ bay 277 mm³) — free-span counterbore added, 277 → 6 mm³. Fix (1)+(2) as part of BHD-02g (owner B: redesign the wire geometry).
        - [ ] **BHD-02g — wire-geometry redesign (both stations)** — AFT DONE 2026-10-12, FORE OPEN. Two rows of two (6 mm pitch, 6 mm crank, horns, swing-plane bow, carrier per row, counterbore + bow relief). Aft rows 30 / 120 deg, stop pin 210: census function checks all 0.0 mm³, conforming aft bays 1 body, bearing FOS 4.42–4.49, hull re-merged with the seat collar trimmed around the cluster (collar-integrity gate PASS). FORE: no layout clears the payload keep-out / doors — owner to choose F1 (lighter fore absorber, needs a nose-down design case), F2 (narrow the payload keep-out) or F3 (hull + door rework); study §12. **2026-10-19: owner chose F1; F1 then FAILED its own nose-down case.** The ledger (`tools/auw_ledger.py`) puts the CG at Y +39.8 (not the Y +111.5 the sizing used) and AUW at 6.69 kg (not 3.13): each fore leg carries 26.2 % static vs 23.8 % aft, and the rigid-body nose-down case (`landing_gear_r6_sizing.py` `two_point_case`) needs 23.6–39.5 J per fore leg over 0–25° vs 21.7–38.5 J aft. The fore absorber cannot be lighter than the aft; F1 is withdrawn. Re-decide after LG-REMASS (`airframe/landing-gear/WBS.md`) sets the new wire/leg size, since the fore clash depends on it. **2026-10-19 (later): owner asked to SEE F2 vs F3 (function and canonical appearance both) before choosing.** **DECIDED 2026-10-19 (owner): F2** -- the payload keep-out's two fore vertical edges are chamfered 8 x 5.5 mm (README mission payload amended to match), plus the door fore-outboard corner relief (taken into DOOR-REWORK). **2026-10-26: F2 implementation DEFERRED to LG-LOADPATH** (`airframe/landing-gear/WBS.md`): the 8 × 5.5 mm chamfer was sized against the fore wire cluster, which the load-path fix moves; the chamfer orientation (X vs Y leg) is also unrecorded.
        - [x] **DOOR-REWORK — owner 2026-10-19:** the port door opens first and closes OVER the starboard door (lapped, so the two never clash in their swing), and ONE latch holds both. Replaces the two-latch / meet-at-centreline arrangement (`docs/CARGO_DOOR_LATCH_SPEC.md`, `generate_cargo_doors.py`). **DONE 2026-10-26 (Claude Opus 5.5):** half-lap with a flush interior (`generate_cargo_doors.py` LAP_*: port outer lip 1.2 mm reaching 6 mm past X_CL, 0.7 mm proud of the belly; stbd inner lip, 0.3 mm gap); symmetric hinge line (X ±47.46, Z 85.51/85.49) from the port belly data; `door_latch_mechanism.scad` Rev B: ONE latch (port), stbd drive-only, hook root 7 × 3.5 (FOS_shear 2.97 at 2 doors), crank split from the fixed bracket (new `door_latch_crank_{port,stbd}.stl`, PRINT-DOOR-LATCH-CRANK), PIVOT_IN 10 → 2, BASE_LIFT 4.5 → 7; statics in `docs/CARGO_DOOR_LATCH_SPEC.md` §0a. Bulkhead census: doors/latch vs payload and door seam clashes RESOLVED, symmetry DELIBERATE (registered).
            - [x] (superseded 2026-11-16 by TEDF-10: the cargo doors are fused into the skin and the belly service panel with captive fasteners replaces them, plan 002 KD5 and R12) DOOR-REWORK-SEQ — gateway shall sequence port-open before stbd-open and stbd-close before port-close (`docs/CARGO_DOOR_GATEWAY_SPEC.md` §4 DOOR_COMMAND); CAUTION: stbd is unlatched while port is open — doors operated in hover/low speed only.
        - [x] **★ BRAKE-GUIDE-MOUNT — found 2026-10-19 by `tools/placement_audit.py`:** the tilt brake guide (both sides) lands on a cut-out in the bracket web — 2.9 mm from any bracket material, its 2 × M2.5 have nothing to bolt to. The brake is the unpowered nacelle hold (WA-R16). Fix the web slot in `tilt_actuator_bracket.scad` (lines ~218–233) or move the guide tab; re-run the audit. **DONE 2026-10-26:** the web's worm "slot" was a 34 mm disc (hull of r 17 cylinders whose fore centre sat behind the 10 mm worm); now two rectangles sized to the worm and collar. 430 of 442 mm² of the guide footprint is backed and both M2.5 holes sit in full web; brackets re-exported (port/stbd mirrored).
        - [ ] **TILT-BRKT-STBD-SKIN — found 2026-10-19:** the starboard tilt bracket's fore-top corner (Y +2.6, Z 130–133) is 1.1–1.65 mm OUTSIDE the cargo outer skin (port is inside — the known 2.7 mm starboard flank narrowing). Chamfer/relieve the starboard corner at the shared parameter, re-merge. 2026-10-26: cargo rebuilt as the mirror of its port half (`merge_cargo_interior.SYMMETRIC_FROM_PORT`), so the stbd flank now equals the port; re-check with `tools/placement_audit.py` at close-out.
        - [ ] **ASM-PLACE — `tools/placement_audit.py` 2026-10-19 remaining:** `Dorsal_Antenna_Fin` unplaced (at the origin); legacy no-source accessories `Cargo_GPS_Ring` (20 mm outside the skin), `Cargo_Release_Servo_Bracket` (2.5 mm off the hull), ~~`Cargo_Door_Servo_Bracket` (SERVO-PLACE)~~ (door part, retired by TEDF-10; leaves the assembly with the doors in S48) still at estimates; `Wing_Stbd` sits 0.39 mm off its socket vs port 0.05 (symmetry). Retired from the assembly the same day: N20 winch mount/spool, DRV8833 tray, autolatch cradle.
        - [ ] **BHD-02c — owner decision C** — DECIDED 2026-10-10: handed fore bays + 4 mm backing plate. NOTE: at the moved fore station the bay no longer touches the CF spar (sweep: spar 0 mm³ for hip Y ≤ −16), so the upper-bolt relocation that C answered is not needed; confirm with the owner whether to keep the shared 4-bolt part.
        - [ ] **BHD-02d — gear-block reshape** per A–C (spar relief, relocated upper M3 at y 21, wing pockets), then census PASS at both stations.
        - [x] **BHD-02e — `landing_gear_wing_clearance.py` false CLEAR fixed** — DONE 2026-10-10: check 5 runs the real-mesh per-feature census; now reports INTERFERES (57 pairs) until BHD-02d lands; `--nominal-only` exits 3, never CLEAR.
    - [x] **BHD-14 — aft-station gear bay prints as TWO bodies** — DONE 2026-10-12: the conforming aft bays are one body (generator gate); was: (found 2026-10-10): published `lg_r6_common_bay.stl` (default `BAY_STATION="aft"`) = 16,225 + 6,236 mm³; the boss carrier/wire-boss block does not reach the liner at the aft datum. BUILD-BLOCKING (loose energy-absorber seats). Fix in BHD-02d; also make `export_landing_gear_stls.py` assert body count on what it writes. Learning: `docs/solutions/design-patterns/gate-a-part-invariant-at-every-selector-value-it-is-published-at.md`.
    - [x] **BHD-03 — CLOSED 2027-01-02 by FEED-10AWG-FUSE (`tools/fuselage_feed_route.py` PASS: the run passes forward of the wheel, bend 3 × OD). Was: 10 AWG bundle exit in the worm-wheel plane** (∩ wheel 138 mm³ P/S, 6.8/5.0 mm to the payload keep-out). Stop the Ø16.3 continuation in the shoulder pocket and route aft per the corridor path (Ø20 bottleneck, 192 mm). Bend radius from the wire datasheet (not yet set).
    - [ ] **BHD-04 — encoder conduit exit.** Drawn 2026-12-28 in `merge_cargo_interior.py` (`encoder_slot`): the bore stops blind at X 56.5 in the wing root boss, a 0.08 in (2 mm) cap stays between lead and wheel, and the lead turns down through an 0.3 x 0.7 in (7.5 x 18 mm) slot to a tie below the boss. `tools/fuselage_feed_route.py`: bend 0.47 in (12 mm), 0.38 in (9.7 mm) to the wheel, PASS. Cut in the recut hull 2027-01-02 (TEDF-10), loose slivers removed. Open: tie anchor, cable part (each 0.16 in (4 mm) at most, ASSUMED), and a place for the encoder gateway. At the root the lead is 0.55 in (14 mm) from the nearest feed center, under the 0.79 in (20 mm) rule of `docs/TILT_ENCODER_WIRING_EMI_SPEC.md` 2.3: the bore stations set that, so test for noise.
    - [x] **BHD-05 — starboard brake guide must be MIRRORED, not translated** — DONE 2026-10-07: `tilt_brake.scad` mirror_side(), `tilt_brake_guide_stbd.stl`, assembly + gate updated, 0 mm³, SYNC. (∩ stbd controller board 385 mm³, solenoid ∩ web 149). Export `tilt_brake_guide_stbd.stl` (mirror) and place it in `serenity_assembly.py`; mirrored copy verified 0 mm³.
    - [x] **BHD-06 — latch pivot brackets inside the closed doors** — DOOR CLASH FIXED 2026-10-12: `door_latch_mechanism.scad` standoff base lifted `BASE_LIFT` 4.5 mm (1 mm over the door top at the bracket station); door closed ∩ bracket 252/254 → 0.0 / 0.0 mm³, swept 0.3 / 0.3 (contact at the hinge); bracket still bonds to the hull wall (33.8 / 145.6 mm³). OPEN: latch crank/mortise ∩ payload keep-out 81.9 / 27.6 mm³ (latch kinematics vs the corrected payload floor), and the port bracket STL exports as 2 bodies / not watertight (pre-existing at HEAD). **CLOSED 2026-10-26 by DOOR-REWORK:** latch bracket ∩ payload keep-out 584/544 → 0 (pivot 2 mm inboard of the hinge), door swept ∩ bracket 0, port bracket one body (crank split out).
    - [x] (superseded 2026-11-16 by TEDF-10: the cargo doors are fused into the skin and the belly service panel with captive fasteners replaces them, plan 002 KD5 and R12) **BHD-07 — door swing limited to 145°** (owner 2026-10-07; gear stops a 180° swing at 148° S). Spec + gate updated, doors clear the gear at 145°. OPEN: mechanical stop + servo end-point.
    - [x] **BHD-13 — door seam jams on synchronised opening** (41 mm³ at 5°, clear by 15°; zero seam gap, crown corner swings inboard). Seam gap/chamfer or sequenced opening. **CLOSED 2026-10-26 by DOOR-REWORK:** lapped seam + sequenced doors (DOOR-REWORK-SEQ); the doors no longer butt at X_CL.
    - [x] (superseded 2026-11-16 by TEDF-10: the cargo doors are fused into the skin and the belly service panel with captive fasteners replaces them, plan 002 KD5 and R12) **BHD-08 — payload keep-out Z0 8.72 vs measured closed-door floor 10.86.** 2026-10-12: datum CORRECTED to 10.86 in `cargo_layout_fit.py` (with a drift check against `cargo_bay_envelope.door_top()`); the layout gate now shows the real conflict, payload ∩ aft Pilot nodes 15 / 15 mm³. Raising the nodes 2.06 mm restores the 2 mm payload gap but cuts their shoulder gap to 1.50 / 1.58 mm (< 2) and grows the BHD-10 collar overlap 22/24 → 25/28 mm³ — decide together with BHD-10 (O3 thinner stack does not help in Z). Owner decision.
    - [x] (superseded: the Observer moved to the belly panel, Brief H1-B; `tools/cargo_bay_mounts_check.py` shows its frame clear of the hull; closed 2026-12-28, S9) **BHD-09 — cargo Observer envelope ∩ cargo/middle splice collar 1,186 mm³** (lower 10.5 mm of the tray inside the ring). Re-shape/raise the tray (OBS-CARGO).
    - [x] (superseded 2026-12-27: nodes N2 and N4 hang from the roof, NODE-SADDLE, and `tools/cargo_bay_mounts_check.py` shows them clear of the hull; closed 2026-12-28, S9) **BHD-10 — Pilot FC2/FC3 + cable zones 0.5 mm into the collar** (22/24/19/19 mm³, upper-outboard corners only). 2026-10-10 option pictures in `docs/BHD02_OPTION_STUDY.md` §9 (`tools/bhd10_aft_strip_options.py`): O1 forward shift REJECTED (∩ tilt boards 201/216 mm³); O2 collar ring relief 596 mm³ (8.9 % of the cargo-side bond band, gap 1.05 mm); O3 2.5 mm thinner pouched stack clears all. Owner decision; recommended: measure the first-article stack first (O3), O2 only after a collar bond check (NODE-SADDLE).
    - [x] **BHD-11 — TACCO CN2/CN3 tops vs real cradle nose** — CLOSED 2026-10-07: TACCO reverted to 55 × 35 (chin pouch Y −58..0) on main; gate shows 0 mm³. (21 mm³ P/S, cradle mesh to Z 87.6 vs envelope Z ≥ 90): T5g regression; trim the node station or relieve the cradle.
    - [x] **BHD-12 — stbd root flange 0.76 mm inboard of mirror → ∩ stbd tilt bracket 10.5 mm³**; desyncs follow CENSUS-01's two centre planes (−169.85 vs −169.241). Fix at the shared parameter, both sides. **CLOSED 2026-10-26:** cargo rebuilt as the mirror of its port half; flange window bounded at a mirrored |X| ≥ 60 band (the stbd plate had climbed onto an interior wall as a 0.4 mm sheet: the 13.64 mm DESYNC); stbd wall-bracket and harness stations now mirrored in `merge_cargo_interior.py` and `cargo_bulkhead_context.py` (were typed copies). Root flange, wing, spar, harness exits SYNC 0.00; root flange stbd ∩ tilt bracket resolved.
    - [ ] **BHD-GATE — add `cargo_bulkhead_context.py` to pre-commit/CI** once BHD-01..12 close; make `cargo_layout_fit.py` read the real cradle/collar meshes.
- [x] (SUPERSEDED 2026-12-29 by GPS-SEAT; the cups are out of the roof since 2027-01-02) **GPS-ANT — two 1 in square antennas in the dorsal cups.** Owner 2026-12-28 kept both stations (position, navigation and timing is critical) and the origin rule for chips. Not taken: Taoglas CGGBP.25.4.A.02 [REF-SENSOR-075], AP.25M.07.0080A [REF-SENSOR-074], and the GY-NEO6MV2 board (bench use only).
- [ ] **GPS-SEAT — u-blox SAM-M10Q at the roof edges, roof back to canonical (`tools/generate_roof_rebuild.py`, `docs/figures/roof_rebuild.png`).** Part DECIDED 2026-12-29 (owner): SAM-M10Q-00B [REF-SENSOR-077]; place DECIDED 2027-01-02 (owner): port and starboard roof edges, not past them, and the roof rebuilt canonical and light. The round 1.57 in (40 mm) cups had stayed in the published hull and cut into two canonical ring details. (a) **Out of the hull:** both cups, their ring screw holes, and two roof bosses of the retired twin winch. (b) **Seat:** X ±1.48 in (37.5 mm), Y 14.25 in (362 mm), tilted 28.5 deg outboard with the roof, lid edge 0.035 in (0.9 mm) inside the roof edge. (c) **Lid:** 0.040 in (1 mm), outer face is the canonical skin, no carbon fiber, carries the 1 in board (ASSUMED) on four posts, comes off from outside. (d) **Node hangers:** two ribs a side replace the cup floors; the hangers do not change; #2-56 x 1/4 in socket head screws go up from below into nuts in the ribs. (e) **Sky (`tools/gps_seat_fit.py`):** the pair together sees 100 % of the sky at a 30 deg bank against 85 % flat, 94 % against 75 % at 45 deg; the cost is that one antenna alone sees 86 % in level flight. (f) **Strength (`tools/roof_rebuild_strength.py`), limit 6,240 psi (43 MPa):** aft node at FOS 3.0 up to 4,060 psi (28 MPa), one 1 mm brick at a notch 7,100 psi (49 MPa), old roof 2,330 psi (16 MPa); crash on the whole section 2,530 psi (17 MPa), old 2,700 psi (19 MPa). (g) **Mass:** forward hull -0.24 oz (-6.8 g), lids +0.08 oz (+2.1 g). Hover margin 0.0057 in (0.146 mm), was 0.0087 in (0.220 mm): the weight left from aft of the lift line. In the recut hull 2027-01-02 (TEDF-10). Open: lid material and sealant; 1 in board and CAN-FD board (Theme A); reception test with copper foil round the seat (best ground plane 2 x 2 in (50 x 50 mm)).
- [x] **MOTOR_ENC_L — verify the 25D encoder-version length** — VOID 2026-09-16: the 25D is retired (T5d-1); the 20D #3712's 41 mm body + 6 mm rear shaft are confirmed from the product page (REF-ACT-001).
- [x] (MOVED 2026-12-28 (owner): the board is finished in Theme A, item TILT-CTL-BOARD in `avionics/WBS.md`, which also takes the fit on these rails) **TC-BOARD — Open-Secure-ESC tilt controller fit on the T5e rails** (REF-ESC-001, 2026-09-17): the build carries the 42.9 × 36.5 mm outline, ≤ 4 mm parts on the web-facing side, bare back and aft/inboard connectors as hard host constraints; layout not started; the buck inductors are the height risk (re-check `cargo_layout_fit.py` if the build ever asks for more than `RAIL_H`). Checked 2026-12-28 in that repo: schematic done; the PCB file only holds 82 parts laid out in a field, no outline, no tracks, so there is nothing to fit yet. Waits on its WBS 18.3 (part choices) and 18.6 (layout).
- [ ] **ENC-DAUGHTER — AEAT-8800-Q24 sensor daughter** for the brake-guide pocket (QFN-24 carrier, Ø6 diametric magnet on the collar axis, 6-pin 1.25 mm lead ≈ 35 mm to the controller's J7; `symbols/AEAT_8800_Q24` in the Open-Secure-ESC repo) — a Serenity print/PCB item, not in the controller BOM. Checked 2026-12-28: only the symbol exists, no board. The 5 x 5 mm chip fits the 8 x 8 x 3 mm pocket on paper; the maker's typical magnet gap is 0.02 to 0.06 in (0.5 to 1.5 mm) and warns against magnetic parts near the magnet, so test beside the steel brake pin. Board is Theme A work; its WBS 18.4 (origin) and 18.5 (land pattern) come first.
- [ ] **20D VERIFY — CHECKED 2026-12-28 against the Pololu 20D dimension diagram** (https://www.pololu.com/file/0J1242/20d-metal-gearmotor-dimension-diagram.pdf, drawing 6 Oct 2017): 2 x M2.5 holes 7.5 mm each side of the shaft = 15.0 mm apart, Ø7.0 x 3.0 mm gearbox boss, Ø4.0 shaft; both match `MOTOR_HOLE_S` 15.0 and the Ø7.0 + 0.4 boss clearance in `tilt_actuator_bracket.scad`. STILL OPEN: output-shaft axial rating is unpublished (27 N worm thrust at stall — thrust washer fallback).
- [x] **TACCO-60 — VOID 2026-10-07.** TACCO returned to 55 x 35 mm (avionics/kicad/TACCO/TACCO.md §13b); the Rev T5g / T6a envelope changes and the nose-tray widening were reverted to their pre-2026-10-06 text, so no re-export is owed for them. `tools/check_tacco_envelope_sync.py` stays in the pre-commit hook and CI; the PENDING lines it still prints come from earlier non-geometric edits (licence headers, gateway constants) to those sources, not from this change.
- [ ] **CHIN-STRAPS — redraw the chin node shelf for bare boards (2026-12-27)**, slid in from aft and locked from below: its four #4-40 screws sit under the boards and cannot be reached once the battery tray is bonded in. Drops the cam straps. Wait for PACK-LOAD.
- [x] (superseded 2026-11-16 by TEDF-10: the cargo doors are fused into the hull skin, plan 002 KD5) **Cargo door re-fit (U1)** still open — see 1.1.1.2.1 "Clamshell door halves"; the T5 shell moved no aperture geometry.
- [x] **Rev T5f — cargo-door servo gateway mount points (2026-09-21, Claude Opus 5).**
    `GW-CARGO-DOOR` (`docs/CARGO_DOOR_GATEWAY_SPEC.md`) placed standing transverse on the
    solid 6.2 mm belly slab at the forward aperture rim: board X_CL ± 24.5 / Y −14.5..−12.9 /
    Z 15.6..41.1, tray `gateway_door_tray.scad` → `.stl` (5.0 g, watertight) at Y −17.25..−2,
    Z 10.2..44.1; four 7 × 7 mm M3 slab bosses at (X_CL ± 19, Y −13 / −6) merged
    (`merge_cargo_interior.py` `t5_gw_door_bosses` — UNCLIPPED because the slab lies in the
    ramp void of the outer-skin envelope, and carved out of `DUCT_CUT`, which otherwise
    truncates them at Z 8). Ray-probed pocket: 4 mm to the aperture rim, 2.75 mm to the
    ramp-fairing wall at floor level, 19.5 mm to the chin shelf. `cargo_layout_fit.py` PASS
    (0 hit / 0 near / 0 overlap); all Rev T5 gates re-run PASS; `validate_stls.py` 80/80.
    - [x] (superseded 2026-11-16 by TEDF-10: the cargo doors are fused into the skin and the belly service panel with captive fasteners replaces them, plan 002 KD5 and R12) **SERVO-PLACE — hull-frame placement of the three SG90s** (port door, stbd door,
        release) and their brackets. `cargo_door_servo_bracket.stl` /
        `cargo_release_servo_bracket.stl` are legacy-frame and unplaced (§1.1.0 VERIFY parts);
        the bell-crank boss item in §1.1.1.2.1 is still open. Candidate: the pocket flanking
        the gateway tray, X ±(27..45) at Z ≤ 20, Y −20..0 (measured 2026-09-21). Add them as
        envelopes in `cargo_layout_fit.py`; pigtail lengths in the spec §6 follow.
    - [x] **DOOR-LATCH — CLOSED 2026-09-21.** `docs/CARGO_DOOR_LATCH_SPEC.md`: each door's
        bell-crank carries a hook that engages a mortise on a FIXED bracket at the closed
        position — a hard mechanical stop, not friction or an over-centre linkage; the
        hook/lip load path bypasses the servo gear train entirely once latched. Quantified:
        SG90 stall torque (0.177 N·m) < the door-opening moment at V_max=87 kt
        (0.202 N·m, REF-FAA-002) even at FOS=1 — gear-train-only retention genuinely could
        not have held at cruise speed. New parts: `door_latch_mechanism.scad` →
        `door_latch_bracket_{port,stbd}.stl` (3.55 g ea, stbd watertight, port has one
        cosmetic non-manifold edge — DOOR-LATCH verification §7), `door_horn.stl`
        (0.92 g ea). FOS_bearing 10.4, FOS_shear ≈3.0 (order-of-magnitude, FDM
        anisotropic — bench pull-test open, DOOR-LATCH-1). BOM: `PRINT-DOOR-LATCH-BRACKET`,
        `PRINT-DOOR-HORN`, `PIN-3X10` (`tools/bom_edit_door_latch.py`).
        - [x] (superseded 2026-11-16 by TEDF-10: the cargo doors are fused into the hull skin, plan 002 KD5) DOOR-LATCH-1..6 (`docs/CARGO_DOOR_LATCH_SPEC.md` §6): bench pull-test the
            hook, source/cite the pushrod wire spec, pushrod buckling check, print a real
            ≥1.5mm hook-root fillet (OpenSCAD CSG attempt was non-manifold), dry-fit against
            the door + shell once SERVO-PLACE resolves, soft-approach CLOSE sequencing in
            firmware.
        - [x] (superseded 2026-11-16 by TEDF-10: the cargo doors are fused into the hull skin, plan 002 KD5) **DOOR-SEAM-1 — tongue-and-groove interlock at the door-to-door mating edges**
            (`docs/CARGO_DOOR_LATCH_SPEC.md` §4.2b): the structural half of the cross-link
            (the software half — one `DOOR_COMMAND` frame drives both doors — already
            exists). Needs a `generate_cargo_doors.py` edit + both door STLs regenerated;
            3.0mm tongue/groove, 4.0mm wide, 0.3mm/side clearance, full Y 2..108 seam.
            **Deliberately NOT a rigid crank-to-crank rod** — two independent open-loop
            SG90s would fight each other through one (§4.1 of the same doc).
    - [x] **GW-DOOR-4 — resolved by design, 2026-09-21.** Two independent door actuators
        (`SERVO-CARGO` qty 3 stands); the cross-link is software (shared `DOOR_COMMAND`
        frame) + the DOOR-SEAM-1 seam, not a shared actuator — see DOOR-LATCH above.
    - [x] (superseded 2026-11-16 by TEDF-10: no door servos, so no cargo-bay tray; the RCS gateway takes its own mount, `docs/CARGO_DOOR_GATEWAY_SPEC.md` §9; tray off the BOM 2026-12-19, closed 2026-12-26, S8) **PRINT-GW-DOOR-TRAY hardware at order:** 4 × RX-M3x5.7 inserts, 4 × M3×8 SHCS,
        3 cable ties (BOM row note).
    - [x] **CARGO-HINGE-SYNC — CLOSED 2026-09-21, single-sourced.**
        `generate_cargo_doors.py` now writes `cargo_door_hinge_params.py`
        (`airframe/stls/fuselage/cargo/`) and `cargo_door_hinge_params.scad`
        (`airframe/openscad/fuselage/cargo/`) every run — `make_door()` returns
        `z_hinge` alongside the mesh, and `write_hinge_params()` emits both files from
        the same four numbers, matching `cargo_layout_t5_params.scad`'s
        generated-include pattern. `generate_cargo_hinge_retention.py` now `import`s
        `ROD_AXES`/`BAY_Y_FWD`/`BAY_Y_AFT` from the generated module (fails loudly
        with a "run generate_cargo_doors.py first" message if it's missing, rather
        than silently falling back to a stale guess); `door_latch_mechanism.scad` now
        `include`s the generated `.scad` file instead of hardcoding
        `HINGE_X_*`/`HINGE_Z_*`. Regression-verified: re-running both generators and
        re-merging the shell after the switch reproduced byte-identical hinge
        coordinates and geometry (port X −117.53/Z 3.00, stbd X −222.68/Z 3.49, same
        as the hand-fixed values) — the refactor changed *how* the numbers reach their
        consumers, not the numbers themselves.

###### 1.1.1.2.1a *Cargo Winch — STS3215 Conversion (Rev B, 2026-07-27)*

Retires the Rev P/Q/R N20 winch train and replaces it with an STS3215 serial-bus servo
driving a spool that is **supported at both ends**, behind a **normally-engaged one-way
safety ratchet** with a powerless overload line-shed. Canonical source:
[`docs/CARGO_WINCH_SPECIFICATION.md`](../../docs/CARGO_WINCH_SPECIFICATION.md) **Rev B** —
do not restate its dimensions here.

- [x] **`docs/CARGO_WINCH_SPECIFICATION.md` Rev B authored** *(2026-07-27)*. Rev A (same
    date, first pass) is **withdrawn** — it specified PWM control (the STS3215 is a TTL
    serial-bus servo), invented a 50 lbf design load and 0.25 in line against the airframe's
    real 3.92 N / 0.5 mm figures, described the ratchet as a bidirectional lock rather than
    one-way, and anchored the line to the spool, contradicting the shed requirement.
- [x] **Superseded hardware scrubbed from active files** *(2026-07-27)*:
    `N20-WINCH`, `cargo_winch_motor_mount.stl` (cantilever), `cargo_winch_spool.stl`
    (N20 D-bore + anchor slot) removed from `docs/bom_revR.json`; `make_motor_mount()` /
    `make_winch_spool()` in `generate_cargo_mounts.py` converted to documented
    `NotImplementedError` stubs and dropped from the build list; prose updated in
    `README.md`, root `WBS.md`/`TODO.md`, `airframe/WBS.md`,
    `airframe/VERIFY_PLACEMENT_CHECKLIST.md`, `avionics/kicad/Observer/observer/WBS.md`,
    `graphical-build-guide/` (REVN guide + flight-phases + SVG task),
    `docs/PHASED_BUILD_GUIDE.md`, `docs/PROTO_PRINT_DAVINCI_JR.md`,
    `docs/AVIONICS_PB2_REDESIGN.md`, `docs/POWER_DISTRIBUTION.md`, `PROJECT_INDEX.md`.
    **`DRV8833-CARGO` + `cargo_drv8833_tray.stl` deliberately RETAINED** — Rev R assigns both
    channels to the door and payload-release SG90s, not the winch.
- [x] **New hardware specified** *(2026-07-27)*: 6 printed parts (2 pedestals, spool r2,
    pawl, dog coupler, fairlead) + 7 purchased refs (`STS3215-WINCH`, `SOL-CATCH-5V`,
    `BRG-MR84ZZ` ×2, `SHAFT-SS-4MM`, `SPRING-PAWL`, `DOWEL-M2-10`, `SS34-CATCH`) added to
    `docs/bom_revR.json` with masses, notes and cost roll-up.

- [x] **BLOCKER RESOLVED via servo supersession, not datasheet recovery (2026-08-02).**
    The STS3215 datasheet remains unreadable, but the servo itself is superseded — see
    §1.1.1.2.1b below. Case envelope, mass, and torque are now published COTS figures for the
    replacement (SPT5425LV, REF-SENSOR-013); stall current remains unverified under the new
    part too (§1.1.1.2.1b).
- [ ] **★ CONTAINMENT — the spool must never leave the cargo bay (spec §3.10).**
    Designating the spool sacrificial (§3.8) made it a planned-degradation part
    sitting directly above clamshell doors that open 180° to free air. Rev B
    retained the axle with a split collar and one M3 pinch screw — **friction
    retention, which root `AGENTS.md` §7 forbids outright for a flight-critical
    joint.** Self-inflicted, and corrected by five positive fixes, all required
    before any flight with a slung load:
    - **FM1** circlip groove + external circlip immediately outboard of each
      pedestal; the pinch screw is demoted to locating/anti-rotation only.
    - **FM2** continuous steel sleeve through the hub bore, bearings pressed into
      the sleeve rather than into printed plastic — total loss of the printed
      material still leaves sleeve + bearings captive on the axle.
    - **FM3** pedestal through-bolts + aluminum backing plates, replacing
      heat-set inserts in printed shell.
    - **FM4** keeper bar spanning both pedestals — independent secondary capture
      that holds even if FM1–FM3 all fail or a retainer is omitted at assembly.
    - **FM5** slip-adjust collar retained captive by the FM1 circlip.
    Energy at stake, from the §107.51(b) 400 ft ceiling ignoring drag: spool alone
    **19.1 J (14.1 ft·lbf)**, full assembly **31.8 J (23.5 ft·lbf)**.
    **Principle: the sacrificial element must fail by *slipping*, never by
    *releasing*** — wear degrades torque transmission, never retention. Containment
    must hold **with the doors open**, which is both the normal cargo-evolution
    state and the only geometry in which a release reaches free air.
- [ ] **Verify the Part 107 dropped-object section number.** REF-FAA-002's
    applied-sections table does not currently include it, so the winch spec
    asserts **no** section number (root `AGENTS.md` §4). Look it up, add it to
    REF-FAA-002 with a validated URL, then state explicitly how a *commanded*
    shed (R5) differs from an *uncommanded* structural release under that text.
    Tracked in `REFERENCES.md` "Open Standards Verification Items".
- [ ] **Containment checks on the assembly and pre-flight cards** — circlips
    seated, keeper bar fitted and torqued, backing plates present, slip-collar
    witness-mark intact. Doors-open inspection.
- [x] (DECIDED 2026-12-20 (owner, OD-15): keep the 8.0 N (1.80 lbf) shed point, limit slung flight to 2.5 g; closed 2026-12-28, S7) **★ Flight-envelope decision — shed threshold vs maneuver envelope.** At `F_shed` = 8.0 N a **2.0 g** maneuver on the slung payload reaches **0.98×** the threshold and **2.5 g sheds the load**. Choose: declare a ≈1.5 g slung-load maneuver limit (recommended — free, and matches crewed-rotorcraft practice), raise `F_shed` to ~12 N (3.06× static, still only 72 % of the 16.64 N excess lift), or reduce payload. **A flight-envelope call, not a winch call** — refer to `docs/flight_envelope.md`. Blocks the pawl-spring calibration target. Spec §4.4.
- [x] **Coupler trade CLOSED — slip clutch, located in the printed spool hub.**
    Rigid dog (A) was rejected (pollutes the threshold with `T_backdrive`), and
    the overrunning clutch (C) was rejected outright (no controlled lowering).
    Putting the friction interface in the **spool hub** rather than in a separate
    component removes `T_backdrive` from `F_shed` entirely — at overload the spool
    breaks free of the servo whatever the gearbox does — and makes the **printed
    spool the sacrificial element**, which is far cheaper to replace than a digital
    servo. A stiff, non-back-drivable servo is now a *benefit*, not a hazard.
    Spec §3.8.
- [x] (superseded 2026-12-26 (Brief S7-PAWL C): one spring-loaded clutch sets the shed load and the pawl only locks; the bench work is WINCH-CLUTCH-TEST; closed 2026-12-28, S7) **Calibrate `T_slip` = 0.060 N·m (0.61 kgf·cm)** at the spool hub collar — 1.49× static payload torque, 73 % of shed torque; window is 0.0404–0.0824 N·m. Belleville washer on a threaded collar, torque-wrench set, thread-locked and witness-marked. Confirm the one surviving back-drive requirement **`T_slip` < `T_backdrive`** (measure with the pawl held clear — an inequality check now, no longer a go/no-go on R5). Spec §3.8.2.
- [ ] **Set the servo torque ceiling below `T_slip`** — protection layer 1 of 4, so
    routine lifting never reaches the friction interface and the sacrificial hub is
    consumed only by genuine overload events. Spec §3.8.3.
- [x] (superseded 2026-12-20 (owner): the winch servo is a Feetech STS3032 on a 3.3 V serial bus, Brief S7-BUS A; closed 2026-12-28, S7) **Servo mode: continuous rotation by construction** (Rev C — the STS3215's register-selected mode scheme no longer applies; SPT5425LV + LibreServo v2 is continuous-rotation by construction once the limit pin is removed, §1.1.1.2.1b). Gateway closes position on the AK7455. Confirm LibreServo v2 wire-protocol commands (rate, torque-ceiling, readback) against its protocol docs — **no command/register value is invented in the spec**. Spec §3.9.
- [ ] **Mark the spool a consumable** — wear item in the build guide, inspection
    interval, slip witness-mark, spare in the field kit; hand-tool replacement per
    root `AGENTS.md` §7.
- [ ] **AK7455 spool encoder integration (spec §3.7.3).** Diametric-magnet pocket in
    the port flange hub, off-axis (the fixed axle occupies the centerline); mates the
    gateway's existing `J_ENC` pigtail on its dedicated SPI bus — no board change and
    no new part number [REF-SENSOR-008]. Confirm flux at the IC for the chosen
    magnet/gap (same bench item already open for the nacelle encoders). Firmware:
    ≥ 1 kHz sampling, turn-accumulation with a `turns_invalid` guard rather than a
    guessed count — a snag release reaches ~5,030 rpm at the spool and outruns
    wrap-tracking below ~840 Hz. The servo's own encoder is a cross-check only:
    servo-vs-spool divergence indicates a slipped clutch or a stripped dog.
- [x] (DONE 2026-12-26 as the Brief S7-PAWL C set, all nine parts in `airframe/stls/fuselage/cargo/`; closed 2026-12-28, S7) **Implement the six winch STLs** in `generate_cargo_mounts.py` (`WINCH_REV_S_PARTS`). They are dimensionally interdependent — axle span, bearing seats and ratchet clearance all key off the servo envelope — so implement together, then mesh-validate per root `AGENTS.md` §7. Blocked on the gate above.
- [x] (superseded 2026-12-19: the pedestals bolt through the belly panel onto backing plates, Brief H1-B, so the hull needs no bosses; closed 2026-12-28, S7) **Pedestal mounting stations in `cargo_sect_shell24.scad`.** The retired mount used 4× M2 self-taps into the gondola *ceiling*; the two pedestals need real M3 heat-set boss stations on the bay floor, FreeCAD-verified against the cargo-door 180° swing envelope (`generate_cargo_doors.py`) and clear of `CARGO_CAM_POS` / the Observer nadir bosses.
- [x] (superseded 2026-12-20 (owner): the winch servo is a Feetech STS3032 on a 3.3 V serial bus, Brief S7-BUS A; closed 2026-12-28, S7) **RS-485 differential bus wiring (Rev C — supersedes the Rev B half-duplex TTL item).** LibreServo v2 needs a true differential RS-485 pair, not the STS3215's single-wire half-duplex TTL scheme `FLEX_TTL_GPIO` was sized for. Decide: add a local RS-485 transceiver fed from `J_FLEX.FLEX_UART_TX/RX`, or extend the gateway's own isolated RS-485 trunk (ISOW1412) to this drop — not decided in the spec. Cross-ref `avionics/WBS.md`, `avionics/kicad/CAN-PERIPH-GW-1/CAN-PERIPH-GW-1.md`.
- [ ] **Catch solenoid drive circuit.** AO3400 N-FET + 100 Ω gate + **10 kΩ gate pull-down**
    (undriven/resetting MCU must leave the catch ENGAGED) + SS34 flyback across the coil.
- [x] (superseded 2026-12-26 (Brief S7-PAWL C): one spring-loaded clutch sets the shed load and the pawl only locks; the bench work is WINCH-CLUTCH-TEST; closed 2026-12-28, S7) **Bench-calibrate the ratchet slip threshold to 8.0 N ± 1.0 N** measured at the line, via the set-screw spring seat; then verify over ≥ 100 lock/release cycles for wear. The 8.0 N figure is derived (48 % of the 16.64 N available excess lift), not measured.
- [ ] **Line-shed test.** Confirm the line actually runs clear of drum and fairlead under load.
    The ~0.7 N capstan retention on the last two turns is analytic, not measured. Verify the
    inboard end is **not** anchored.
- [ ] **CARGO-LC-01 — LC-ADC line-tension sense board (TI ADS1231IDR) replaces the HX711 module.**
    *(owner decision 2026-10-20: the HX711 maker is PRC-domiciled, which the component-sourcing
    rule in `AGENTS.md` §5 forbids; rejection recorded in `docs/CARGO_WINCH_SPECIFICATION.md` §5.5.)*
    Design, fabricate and bench-test the board: ADS1231IDR + support passives per the datasheet
    Figure 24 application example (REFERENCES.md REF-SENSOR-063), 4-pin JST-GH to `J_FLEX`
    (`+3V3`, `GND`, SCLK, DRDY/DOUT), AVDD = DVDD = gateway `+3V3`, `SPEED` and `PDWN` straps.
    Gates: (a) the load-cell element is selected first — bridge ≥ 350 Ω (spec open item 18);
    (b) KiCad ERC/DRC clean and a parts-sourcing check against `AGENTS.md` §5 for every passive;
    (c) real mass replaces the 3 g allowance in `bom_revT` row `LC-ADC` and the
    22 × 14 × 5 mm placeholder (`generate_placeholders.py`) is replaced by the board outline;
    (d) bench test with a known mass confirms scale, tare and the `loadcell_fail` flag.
- [ ] **Firmware — winch state machine** (Simon payload-primary, gateway-side control).
    `WINCH_STATUS` / `WINCH_COMMAND` frames, TPM-signed per [REF-NIST-001 §2.1]; STS3215 bus
    driver; ADS1231 load-cell driver (replaces the HX711, see CARGO-LC-01); Shepherd watchdog cuts RAIL-2 on
    heartbeat timeout (which *engages* the catch). Bus IDs assigned in firmware, not in the
    spec. Cross-ref `avionics/firmware/WBS.md`.
- [x] (superseded 2026-12-20 (owner): the winch servo is a Feetech STS3032 on a 3.3 V serial bus, Brief S7-BUS A; closed 2026-12-28, S7; the ledger books 0.73 oz (20.6 g)) **Re-run the §6 mass/CG table** once the SPT5425LV+LibreServo v2 unit is bench-weighed; propagate to `docs/flight_envelope.md` if AUW moves materially.
- [x] ~~*(Optional, out of scope for this change)* Move the door/release SG90s onto the
    gateway's spare `FLEX_PWM_IO` and retire `DRV8833-CARGO` + `cargo_drv8833_tray.stl`.~~
    **CLOSED 2026-09-21, differently** — `FLEX_PWM_IO` on the winch gateway is the catch
    solenoid, not spare; the door/release SG90s got their OWN gateway (`GW-CARGO-DOOR`,
    `docs/CARGO_DOOR_GATEWAY_SPEC.md`) and `DRV8833-CARGO` + its tray are retired (qty 0).

**BLOCKS:** Phase 8 cargo winch assembly; `build_guide_23_winch_latch.svg` rebuild;
Flight Engineer RAIL-2 third BEC channel (`docs/POWER_DISTRIBUTION.md` §11.1).

###### 1.1.1.2.1b *Servo Fleet Standardisation — SPT5425LV + LibreServo v2 (Rev C, 2026-08-02)*

Supersedes §1.1.1.2.1a's STS3215 servo selection and extends the same treatment to the
2× nacelle tilt servos (previously DS3218MG, uncited). All three high-torque servos on the
airframe now share one physical part (SPT5425LV, REF-SENSOR-013) running one open-source
control board (LibreServo v2, REF-SENSOR-014), each with the servo's internal
rotation-limiting pin removed. Canonical source:
[`docs/CARGO_WINCH_SPECIFICATION.md`](../../docs/CARGO_WINCH_SPECIFICATION.md) **Rev C**
§3.1/§3.1.1/§3.1.2/§3.9/§5.1 (winch-specific) and `REFERENCES.md` "Servo Fleet
Standardisation, 2026-08-02" (fleet-wide rationale) — do not restate their content here.

- [x] **`docs/CARGO_WINCH_SPECIFICATION.md` Rev C authored** *(2026-08-02)* — servo section
    rewrite; STS3215-era open items (datasheet gate, half-duplex TTL wiring, mode-register
    semantics) closed or superseded by SPT5425LV/LibreServo v2-specific equivalents.
- [x] **`REFERENCES.md` updated** *(2026-08-02)* — REF-SENSOR-012 (STS3215) marked
    SUPERSEDED; REF-SENSOR-013 (SPT5425LV), REF-SENSOR-014 (LibreServo v2), REF-SENSOR-015
    (OpenServoCore, for the SG90 cargo servos — separate board, separate servo class) added
    with sourced specifications; four new rows added to "Open Standards Verification Items."
- [x] **Nacelle tilt bracket updated** *(2026-08-02)* — `nacelle_servo_bracket.scad`
    `SERVO_BODY_X`/`SERVO_BODY_Z` updated 40.0/38.0 → 40.5/40.5 mm (SPT5425LV envelope);
    `SERVO_BODY_Y` unchanged at 20.0 mm; stall-torque/FOS check re-run at 2.55 N·m
    (26 kgf·cm @ 6 V) — FOS 82.4, still far above the 4.0 design-judgment target.
- [x] **`generate_cargo_mounts.py` comments updated** *(2026-08-02)* — case-envelope gate
    that blocked `make_winch_pedestal_port()` under the STS3215 selection is resolved
    (SPT5425LV envelope is a published figure); SG90 bracket docstring notes the
    OpenServoCore control board and its pre-production status.
- [x] (superseded: the part is off both jobs, BOM quantity 0: the winch uses the STS3032 and the nacelle tilt the Pololu 20D gearmotor, D5; closed 2026-12-28, S7) **★ Bench-verify the SPT5425LV/LibreServo v2 conversion.** Neither sourced listing publishes stall current or the exact rotation-pin removal procedure. Blocks final RAIL-2 sizing (`docs/POWER_DISTRIBUTION.md` §3.2.1) and the nacelle-tilt servo rail, and the build-guide step for pin removal. Do not fabricate either figure.
- [x] (superseded 2026-12-20 (owner): the winch servo is a Feetech STS3032 on a 3.3 V serial bus, Brief S7-BUS A; closed 2026-12-28, S7) **RS-485 gateway integration (both winch and nacelle-tilt applications) — interim.** LibreServo v2's differential RS-485 bus has no local transceiver on `CAN-PERIPH-GW-1`'s `J_FLEX` header (which was sized for the STS3215's single-wire half-duplex TTL scheme). Decide: add a transceiver fed from `FLEX_UART_TX/RX`, or extend the gateway's own isolated RS-485 uplink trunk (ISOW1412) to this local servo drop. Cross-ref `avionics/WBS.md`, `avionics/kicad/CAN-PERIPH-GW-1/CAN-PERIPH-GW-1.md`. **Watch before committing:** the LibreServo v2 fork maintainer confirmed (2026-08-02) the fork's in-progress isolated-RS-485/CAN-FD/SLB9672-TPM upgrade is intended to let a converted servo attach directly to the airframe's isolated CAN-FD/RS-485 trunks as its own self-signing node, eliminating the gateway-bridge need for this application entirely — not shipped yet (schematic-only, TPM not started). If it lands before this item is implemented, re-scope to direct-attach instead of building an interim bridge.
- [x] (superseded 2026-12-28 (owner): the Open-Secure-ESC tilt controller closes the angle loop, TILT-CTL-10; closed 2026-12-28, S7) **Nacelle tilt firmware — command scheme change.** Pilot's servo-PWM generation (`avionics/firmware/WBS.md` §4.2) moves to LibreServo v2's RS-485 protocol; the servo's real range limit stays the external CF-PETG hard-stop blocks in the gear train (`docs/NOZZLE_DRIVE_TRADE.md`), not the (now-removed) internal servo pin — firmware still needs its own soft-limit enforcement, not a hardware guarantee from the servo alone.
- [ ] **`current-specification/bom_revS.json`/`.csv` reconciliation.** These files still
    carried the retired N20 winch train (never updated to STS3215 under Rev B); reconciled
    directly to the Rev C SPT5425LV/LibreServo v2 state as part of this change rather than
    passing through an intermediate STS3215 BOM entry that was never accurate to begin with.
- [x] (superseded 2026-12-27 (owner): no SG90 is left on the aircraft, BOM quantity 0; closed 2026-12-28, S7) **OpenServoCore maturity re-check before SG90 procurement.** Upstream project status at time of writing is "in active development, nothing here is shippable yet," hardware validated to rev B only. Re-check `github.com/OpenServoCore/open-servo-core` before ordering in flight-article quantity.

**BLOCKS:** Same as §1.1.1.2.1a above, plus Pilot's nacelle-tilt servo firmware
(`avionics/firmware/WBS.md` §4.2) and the RS-485 gateway decision.

###### 1.1.1.2.2 *Wing Root*

##### 1.1.1.3 *Middle Neck*

**Canonical geometry (Rev R1, 2026-06-13):**
The middle section is defined by `airframe/blender-scripts/files-hollowed-24in/middle_shell24_2mm_repaired.stl`
(canonical Blender source) → baked to `airframe/stls/fuselage/middle_shell24_2mm_repaired.stl`.

It is **ONE printed piece** comprising two distinct structural elements:
1. **Outer horseshoe ring** — the U-shaped exterior frame surrounding the middle section, open at −Z (ventral).
    The two lower arms of the horseshoe continue aft as the landing skids into the rear section.
2. **Inner neck** — a tube-like enclosed passage running through the center of the horseshoe,
    connecting the cargo bay interior to the rear engine room interior within the hull skin.
    Canonically this is a pressurised passage within the ship; in the UAV context it provides
    structural continuity and a wiring/keel routing path through the narrowest hull section.

> **Superseded 2026-11-16 (design shift, §1.1.1.4.0 and `docs/plans/2026-11-15-002-feat-ramp-intake-edf-cooling-plan.md`):** the inner neck is now the open air passage from the sealed cargo bay to the tail EDF, which flies from the first build. The former Phase 11 intake scoops and the 55 mm sizing are retired, and the Flight Engineer box moves forward into the cargo duct (TEDF-06). Do not seal the neck bore. The text below is the pre-shift record.

**Phase 5–10 print state (pre-shift):** inner neck is a closed, uncut tube.
Aft EDF intake scoops (reduced-area radial openings into the inner neck for the 55 mm EDF airflow)
were **DEFERRED to former Phase 11** — do not cut or modify the inner neck before former Phase 11. *(Superseded 2026-11-16: see the note above; the hulls are rebuilt under TEDF-09/10.)*

- [x] **Blender canonical source baked** — `middle_shell24_2mm_repaired.stl` (855 328 tri) baked
    2026-06-13; extents X −258.5..−81.6 / Y +130.4..+203.6 / Z +1.3..+166.1 mm. *(done 2026-06-13)*

- [ ] **Slicer verification** — open baked `middle_shell24_2mm_repaired.stl` in slicer and confirm:
    - Both the outer horseshoe ring and inner neck are present as connected geometry
    - No thin-wall violations at neck-to-horseshoe web transitions (min 1.6 mm wall at all points)
    - Inner neck bore is open as the air passage to the tail EDF (changed 2026-11-16, §1.1.1.4.0; was "closed, no EDF intake openings")
    - Skid arm geometry at the lower horseshoe legs correctly transitions into the rear section
    - Z-range +1.3..+166.1 mm in hull frame; total height ≈ 165 mm — fits build-volume vertical
    **BLOCKS middle section printing.**

- [x] **Flight Engineer's room — PDB mounting in inner neck** *(superseded 2026-11-16, closed 2027-01-02, S10: both Flight Engineer modules sit in the cargo duct under TEDF-06, which owns their mounts; the neck is the tail EDF's air passage.)* — the Flight Engineer Power Distribution Board
    (Flight Engineer Rev A1; 75 g) is housed inside the inner neck of the middle section, accessible
    through the open ventral face of the horseshoe ring.  The inner neck central location
    minimises power run lengths to all four nacelles, all four avionics stacks, and the battery.
    Required additions to the Blender middle mesh (or as bonded inserts):
    - 4× M3 standoff boss posts for Flight Engineer PCB (55×35 mm board; ±20×±12.5 mm pattern from bore center)
    - Power cable exit notches (6 AWG leads, 4× nacelle ESC runs + avionics BEC tap)
    - Ventilation opening or clearance to allow heat dissipation from TPS54620 regulators
    - Access clearance from horseshoe ventral opening (confirm Flight Engineer can be inserted and removed
        with hand tools — field disassembly requirement per CLAUDE.md)
    - Confirm inner neck bore dimensions from baked `middle_shell24_2mm_repaired.stl` cross-section
        at hull Y ≈ +165 mm (midpoint of middle section) before adding boss features.
    **BLOCKS middle section Blender mesh update; BLOCKS Flight Engineer installation.**

- [x] (superseded, closed 2027-01-02, S10: owner decision 2026-10-31 made the skids a PA12-CF frame with inside wall growth and a strut, `docs/SKID_FAILURE_MODE_STUDY.md` §8 and §9. That wall growth goes with the landing gear, Theme G) **CF skid rod channels** — add 4.2 mm bore channel along each horseshoe-to-skid arm (lower
    legs of the horseshoe) in the Blender mesh, coaxial with the matching channels in the rear shell.
    Export updated STL, re-bake, verify watertight.  See §1.1.0a skid task.  **BLOCKS taxi test.**

- [ ] **Simon bay — define avionics bay in the MIDDLE section (moved here from §1.1.1.2, 2026-06-13).**
    - **2027-01-02 (S10): redrawn in line with the air.** `stern_node_carrier.scad`, `tools/stern_node_fit.py` PASS,
      `docs/figures/stern_node_carrier.png`. The older saddle stood the board across the tail EDF's stream, against `airframe/AGENTS.md`
      "Interior Air Path": free area 9.8 in2 (6,310 mm2) against the 12.4 in2 floor. On edge it is 15.1 in2 (9,772 mm2).
      Carrier 0.34 oz (9.5 g), rails 0.14 oz (3.9 g). One screw out, 3.8 in (97 mm) forward, then down through the belly opening.
      Board Y 429 to 515. **Do not move it aft:** at Y 449 to 535 the aircraft could not hold hover trim at the end of hover (19.8 V).
    - Open: cut the rails into the aft hull (with TEDF-09, S47); cable service loop (ASSUMED 3.8 in (97 mm) at least); heat (NFP-THERM); dry fit.
    - The text below is the 2026-06-13 record, superseded.
    Simon's stack (Cape-B-2 + Pilot, 55×35 mm both, 39.2 mm stack height) + Faraday tray (60×40×55 mm)
    mounts in the **middle inner-neck dorsal** interior. Add boss standoffs + dorsal access panel to the
    middle Blender/SCAD source. Verify the inner-neck dorsal band has clearance (middle Z ≈ 1.3..166 mm,
    thin horseshoe section — confirm the inscribed cavity holds the 60×40×55 tray before placing bosses).
    Ref: CLAUDE.md PACE (Simon = alternate watchdog, aft EDF control); shuttle Faraday-fit method in
    `engrave_plaques.py`/cavity-profile check. **BLOCKS Phase 6 full 8-node installation.**

- [x] (superseded, closed 2027-01-02, S10: packs fly in the forward twin tray, the modules in the cargo duct, TEDF-06) **Flight Engineer room — PDB + battery bay, middle VENTRAL (2026-06-13).**
    The Flight Engineer power-distribution board and the main battery mount together in the middle section's
    ventral region (the open −Z side of the horseshoe). Define the mounting bay / strap points there;
    keep mass low and central for CG. Coordinate with §1.4.5 (power distribution).

- [x] (ARCHIVED 2026-12-12, owner: "Discard the engraving, archive the requirement." Not built. The 0.080 in (2.032 mm) hull rebuild under Blender 4.0 produced empty shuttle recesses and non-watertight head and cargo plaques, and the marks are cosmetic only. The hull now publishes with no interior lettering. `make_bay_text.py`, `make_shuttle_text.py`, `engrave_plaques.py` and `engrave_shuttles.py` are kept for reference but are no longer in the hull pipeline.) **Avionics-bay interior name marks (DEFERRED, 2026-06-13).** Engrave/emboss bay identifiers
    (INARA port shuttle, RIVER stbd shuttle, SHEPHERD head fwd, SIMON middle dorsal, FLIGHT ENGINEER middle
    ventral) on each bay interior. First attempt (flat recessed plaque via `engrave_plaques.py`) did
    not read cleanly on the morph-opened organic cavity walls; pending a method decision (raised letters
    on a flat boss pad, or smooth the bay wall first). Mechanism is watertight and stays inside the 2 mm
    skin. Scripts: `make_bay_text.py`, `engrave_plaques.py`.

- [x] (superseded 2026-11-16 by TEDF-01/TEDF-09: the tail EDF draws through the open neck from the sealed cargo duct; no neck scoops, and the 55 mm sizing is retired, §1.1.1.4.0) **Former Phase 11 — aft EDF intake scoop cuts** — at former Phase 11, cut the reduced-area radial scoop
    openings (sized for the 55 mm EDF, ~3,090 mm² total capture at 1.3× duct match) into the inner
    neck to match the resized EDF plenum geometry (`deferred/aft-edf/openscad/neck_intake_frame.scad`).
    These cuts are former Phase 11 ONLY — the Phase 5–10 mesh is the closed-neck version.  **Scoop geometry
    must be re-derived for the 55 mm fan — the old 4× scoops were sized for the 120 mm EDF.**

- [x] (superseded 2026-11-16 by TEDF-01/TEDF-09: no neck scoops or plenum; the tail EDF draws through the open neck, §1.1.1.4.0) **neck_intake_frame.stl (former Phase 11)** — `openscad -o neck_intake_frame.stl deferred/aft-edf/openscad/neck_intake_frame.scad`
    - Verify: registration tongues 5 mm depth; intake lips project 6 mm forward
    - Material: CF-PETG; **DEFERRED — BLOCKS former Phase 11 only.** STL at `deferred/aft-edf/stls/`.
    - **Requires regeneration for 55 mm intake area (Rev R1 rear-EDF redesign).**

    **Rear intake system (OpenSCAD):**

- [x] (superseded 2026-11-16 by TEDF-01/TEDF-09: no neck scoops or plenum; the tail EDF draws through the open neck, §1.1.1.4.0) **aft_edf_plenum.stl** — `openscad -o aft_edf_plenum.stl deferred/aft-edf/openscad/aft_edf_plenum.scad`
    - Verify: intake arms feed a 55 mm circular EDF inlet; **add 4 RCS bleed taps (~15% flow split)**
        on the discharge side to the RCS distribution manifold; no self-intersection
    - **DEFERRED — BLOCKS former Phase 11 only.** **Requires regeneration: outlet 120 mm → 55 mm and RCS
        bleed taps added (Rev R1 rear-EDF redesign).** Old STL at `deferred/aft-edf/stls/aft_edf_plenum.stl` is superseded.

    **Canonical middle shell (OpenSCAD — belly restored, no belly scoop):**

- [x] **middle_canonical_shell24.stl** — `openscad -o ... serenity/stl/middle_canonical_shell24.scad`
    - Note: NOT the same as `middle_shell24.stl` (which has the obsolete belly intake cut). This is the Rev N canonical belly.

###### 1.1.1.3.1 *Anti-Collision Strobe*

- [ ] (held 2027-01-02, S10: no lamp or board is chosen; goes with HULL-SYNC, Theme A) Mount ant-collision strobe on belly of middle section in accordance with [REF-FAA-003]

    - [ ] Create cableways from mount point to avionics bay

    - [ ] Wire strobe to led pwd output on Pilot cape in Simon's medbay

##### 1.1.1.4 *Rear Engine Cone*

### Bay A forward — head nodes, twin tray, access hatch (2026-11-01)

Plan `docs/plans/2026-11-01-001-feat-bay-a-forward-adoption-plan.md`; spec
`docs/BAY_A_FWD_LAYOUT.md`; thermal `docs/BAY_A_FWD_THERMAL.md`.

- [x] **BAYA-FWD-01** — Bay A forward published: CN1 flat under the Observer (Y 62–120),
    FC1 flat above it (Y 88–146, Z 230.5); `head_layout_fit.py` default, side mode read-only.
- [x] **BAYA-FWD-02** — Twin pack tray published at Y 163–283, moved to Y 172–292 on 2026-12-27 (CG-FWD-S9);
    `twin_pack_tray_params.scad` + tray/sled/gate STLs regenerated.
- [x] **BAYA-FWD-03** — Harness routes gated (ROUTES table): CN1 run → riser → crossover
    (Y 148–158, forward of the tray stop) → port link → port channel.
- [x] **BAYA-FWD-04** — Mounts + canonical bridge-roof hatch generated and gated
    (`tools/gen_bay_a_fwd_mounts.py`): CN1 drawer, CN1 gate, FC1 shelf, hatch cover/flange,
    merged hull with the opening cut.
- [x] **BAYA-FWD-05** — Checked 2026-12-27 against Sheet Six [REF-CAD-003], scaled on the roof crown and the chin steps (about 0.5 mm per pixel): window aft edge near Y 67, escape hatch Y 96–107,
    lounge aft wall near Y 143. The panel holds the canonical hatch; its seams sit within 0.3 in (7 mm) of the drawn frames, the limit of this copy, and stay on the modelled frames.
- [x] **BAYA-FWD-06** — DONE 2026-12-27: mounts redrawn for bare boards (carrier, shelf, screws into nuts); `gen_bay_a_fwd_mounts.py --statics` PASS at 30.5 lbf (135.5 N) per node, FOS 3.0. Open: drawer bond coupon, 99 psi (0.68 MPa) shear. Redrawn the same day for the owner's PocketBeagle 2 measurement. **NODE-CAPE-HOLES (DECIDED 2026-12-27, owner):** only a #0-80 socket head fits beside the PB2 strips (0.065 in (1.64 mm) from hole center to strip), so the Pilot and TACCO corner holes go from 0.106 in (2.7 mm) to 0.071 in (1.8 mm); board change in Theme A's PR 366. **NODE-PB2-TIE (OPEN):** only pin friction holds the PB2-I; two lacing ties hold it to the plate, 0.21 in (5.3 mm) from each board end and at most 0.07 in (1.8 mm) wide, clear of the cape faces; together they shall take 6.8 lbf (30 N), 0.85 lbf (3.8 N) in each of 8 legs; select the tape, check for chafe and for parts under it on the PB2-I (seen in photos only), and test it. **NODE-CABLE-EXIT (OPEN):** PWR-IN is deeper than its drawn footprint, and most cape connectors face the long edges, partly against the CN1 drawer walls; route on the first article.
- [x] **BAYA-FWD-07** — DONE 2026-12-27: McMaster 94459A240 (#2-56 x 0.157 in), hole 0.128 in (3.25 mm); hatch flange only.
- [ ] **PACK-LOAD** — build-blocking. **TRAY-N1-GAP (CLOSED 2026-12-27):** the owner measured the PocketBeagle 2 Industrial at 0.354 in (9.0 mm), not the 0.535 in (13.6 mm) assumed, so Inara's board tops out at Z 164.34, 0.148 in (3.76 mm) under the tray floor (0.08 in (2 mm) required; `tools/twin_head_pack_fit.py` and `tools/nonfo_inara_fit.py` PASS). The packs cannot load through the belly (Flight Engineer power box in the way). **Owner decision 2026-12-27: Brief H5 X1, roof hatch one pack wide, port side.** Drawn: `tools/generate_pack_hatch.py` (hatch, bonded frame, all clearance checks PASS), `twin_pack_tray.scad` (open over the port pack, fixed plate at each end, two straps, FOS 3.23), arming plug in one row at Y 6.4 in (163 mm). **WAY IN (2026-12-28, `tools/pack_bay_way_in.py`):** the two-piece frame could not go in with the tray, and the tray's front corners touched the skin. Frame now two rails and an aft bar; tray beveled. Order: Bay A frame and drawer, arming socket, rails through the roof opening, tray and aft bar from the open aft end, before the hull halves are joined (the build guide has no step for that joint yet). Hands, clamps and leads not modeled. The openings are in the recut mesh (TEDF-10, 2027-01-02). Three gates before that hull is printed: fit gauge with real packs and leads (`--section`), tray check (done on paper), bay load test. Open: lead route and connectors, strap and buckle part, receptacle depth, seal, contact sizes.
- [x] **HULL-JOIN-Y260** — CLOSED 2027-01-02, seams bridged by `gap_fill()` in `tools/recut_forward_hull.py`; `tools/roof_rebuild_strength.py joint recut`, with no seam closed by hand: down 2,880 psi (20 MPa), side 3,490 psi (24 MPa) of 6,240 (43); nose-on 9,870 psi (68 MPa), over the limit as in every Brief H5 case (crushing of the bow not counted). Was: build-blocking, found 2026-12-27: the published forward hull has gaps of 0.05 to 0.13 in (1.2 to 3.3 mm) between the roof shell and the floor and gear housings, Y 10.0 to 10.7 in (254 to 272 mm), so the head hangs on the roof shell alone (`tools/brief_h5_fe.py closed closed+`). Close them in the S48 re-cut, before any flight print.
- [ ] **BAYA-FWD-08** — Mass ledger: add drawer, shelf, gate, hatch flange/cover and any fan
    to `tools/auw_ledger.py`; re-run the CG roll-up.
    - 2026-11-15, done: Bay A node station now read from `tools/head_layout_fit.py`
      (was a typed estimate at Y 45.7); nose Observer added as an ASSUMED 60 g; new
      configuration `hover_twin_2200` carries the two cells in the published twin tray.
      Hover CG with the twin tray: 0.03 in (0.8 mm) aft of the pivot. The retired single
      cargo pack (`hover_4000`) read 0.40 in (10.2 mm) aft.
    - Drawer, carrier, shelf, flange and screws booked 2026-12-27 (screws ESTIMATE). Still open: nose pods and
      pitot masses (0.58 oz (16.4 g) ASSUMED, five rows; 2026-12-28: with the moved aft gear the hover balance takes only about 0.17 oz (5 g) more or 0.26 oz (7.5 g) less at the nose, so weigh them). No figure can replace the assumed ones yet: the nose camera and ToF are not selected and the pitot parts are not built. Until then the nose camera, lens and adapter together should not exceed 0.35 oz (10 g). 2026-12-28: the second gateway is now booked in the wings, two at 6 g (ESTIMATE), hover balance still PASS; a BOM row for the 6S 2200 cells; owner decision to make
      `hover_twin_2200` the headline configuration for the tools that read `hover_4000`.
- [x] **NODE-STATION-LEDGER — the aft computers were weighed in the wrong place (closed 2026-12-28).** River's 3.46 oz
    (98 g) of boards now weigh at Y 15.81 in (401.5 mm), where they hang (`BOARDS` in `tools/cargo_bay_mounts_check.py`;
    a test ties the two), not at the old seat, Y 16.39 in (416.2 mm). That alone fails the hover balance by 0.0008 in
    (0.02 mm). Fix: a foam spacer 0.16 in (4 mm) thick ahead of each pack (BOM PACK-SPACER, `PACK_SPACER_T`) holds both
    packs against the aft tray plate, 0.08 in (2 mm) aft of center. Balance margin **+0.0056 in (+0.14 mm)**, with 0.04 oz
    (1 g, ASSUMED) added. Without the spacers a pack can slide forward and the balance fails, so they are flight parts.
- [ ] **PACK-SPACER-FIT** — foam CHOSEN 2026-12-29: PORON 4701-60 [REF-MAT-023], a strip 0.16 x 0.53 x 1.52 in (4 x 13.5 x 38.5 mm),
    0.037 oz (1.06 g) the pair; balance margin 0.0056 in (0.14 mm) with them alone. At 2.5 g it squeezes about 0.002 in (0.06 mm, linear ESTIMATE). Open: weigh it, try it with real packs and leads in the fit gauge. Pack length 4.57 in (116 mm) is the seller's figure. With the GPS modules in the roof (GPS-SEAT) the margin is 0.0087 in (0.220 mm, 2027-01-02 with the lighter winch foot),
    used up by about 0.2 oz (5.6 g, ESTIMATE) more at the nose, so weigh the nose parts (BAYA-FWD-08).
- [ ] **BAYA-FWD-09** — Assembly/build guide: use `head_cargo_shell24_2mm_recut.stl` (was `_merged_hatch`, 2027-01-02)
    and the new parts; retire the single-cell rail/sled/catch from the assembly.
    - 2026-12-01: `serenity_assembly.py` now imports the hatch-integrated hull; the assembly
      Makefile extracts the published middle/rear hull archive. The
      retired single-cell equipment audit remains open. 2026-12-28: guide steps 5a, 5b and 5A written (DRAFT, not bench-verified); the hatch frame was cut back where the roof folds under itself, or it could not rise into place.
- [ ] **BAYA-FWD-10** — Seal for both roof hatches. **Owner 2026-12-27: hidden soft gasket.** Both drawn (`tools/hatch_seal_fe.py`: pack hatch 18 to 31 % squeeze, Bay A 29 to 31 %). **BAYA-FRAME-FOUL closed 2026-12-28:** the Bay A frame is redrawn clear of every shelf and carrier screw, the FC1 shelf is 1.87 in (47.6 mm) wide with its aft screws at Y 125, and `tools/bay_a_way_out.py` shows both nodes coming out past the Observer. Open: water test, adhesive, compression set, arming plug seal, and a dry fit of the way out with leads (about 0.04 in of room). The cover-to-PGND bond is dropped with the off-board EMI hardening (owner, 2026-12-27).
- [ ] **BAYA-FWD-11** — Place the TACCO antennas (none on either hatch) and cut the 3 MMCX coax leads to length
    (plan 003 deferred antenna placement). Owner 2026-12-28, Brief H6 (docs/THEME_H_DECISION_BRIEFS.md, review open): two arrays: Shepherd = port spine + nose probes, River = crossbar + belly pipes, SiK = port skid. **Next:** tail ESC noise test, 2 mm crossbar bore.
- [x] **HULL-LEAK-01** — Spar bore + mortise were stale at Y 326.7 after the 0.5 in aft
    wing-root shift (SPAR_Y 339.4): cargo shell, merged hull and wing-root flanges
    regenerated from source; flanges now centred on SPAR_Y (FOS 20.7). Found by the
    cooling-air CFD leak check (`tools/assembly_integrity_check.py`).
- [x] **HULL-LEAK-02** — Four roof holes (Y 255.7 / 385.7, X ±18): the retired cargo
    cradle's boss subtraction ran above the roof. Cradle hangers retired at source
    (`merge_cargo_interior.CARGO_CRADLE = False`); subtraction removed.
- [x] **HULL-LEAK-03** — Head roof centreline crack (X 0, Y 99–104.5) bridged in the
    one-piece merge.
- [x] **HULL-FUSE-01** — Wing-root flanges fused into the one-piece head+cargo print
    (separate only for mesh-processing reasons; bond line removed).
- [ ] **HULL-LEAK-04** — Belly service hatch gasket (retitled 2026-11-16; was the cargo door
    hinge-edge seam, X ±47–52, Y 317–378, retired with the fused doors under TEDF-10): specify the
    hatch gasket and its leak area (the cooling stream is suction; any opening becomes an inlet).
    Plan 002 U15. (S52)
    - 2026-12-27 sizing (`tools/belly_panel_fastener_fit.py`): 0.12 x 0.125 in (3 x 3.2 mm) closed-cell silicone strip, inboard of the
      studs, 25 % squeeze; panel edge at least 0.072 in (1.8 mm). Open: maker's data for a 9 psi grade (requires verification), leak limit.
- [ ] **LG-AFT-BOLT-01** — Aft-port gear bay upper-fwd bolt (R2 47.2, 417.8, 134.4):
    driver-access keep-out clashes the port wing (979 mm³) after the wing shift; no
    seat within 30 mm. Aft bays NOT regenerated (last valid STLs kept). Re-site the
    bolt or the driver access.
- [ ] **HULL-FUSE-02** — Assess fusing the other bonded mounts into the one-piece print
    (gear bays, A1b housings, chin node shelf, Bay A drawer + hatch flange, twin tray
    rails); keep removable / different-material parts separate.
    - Assessed 2027-01-02 (S10). Fuse with the next forward recut (gate G1 cuts), so the hull is cut once: the Bay A hatch flange and,
      if its support can be cleaned out, the pack tray; both are bonded today. Keep separate: Bay A drawer and the chin cradle, which come out.
      Gear bays and A1b housings wait for Theme G. Weight saved is only adhesive, not measured.
- [x] **COOL-01** — Rear-fan cooling stream. **Superseded 2026-11-15** by the tail EDF
    cooling design shift below (TEDF-01..16). The Delta fan stage is not built.

###### 1.1.1.4.0 *Tail EDF cooling, ramp intake and RCS — design shift (owner, 2026-11-15)*

**Design-shift record (`AGENTS.md` §10).** Adopted by the owner 2026-11-16 as the path
forward. Plan: `docs/plans/2026-11-15-002-feat-ramp-intake-edf-cooling-plan.md`.

- **What changes.** The tail EDF flies from the first build and is the fuselage's only air
  mover. All its air passes through the interior: most through a louvred, screened forward
  cargo ramp, the rest through the bow inlets. The cargo doors are fused shut, with one
  belly service hatch; there is no internal cargo. The winch stays on the cargo floor, with
  its fairlead under the tilt pivot. Four RCS jets were populated in the shift as adopted; the owner reduced them to three on 2026-11-18 (option B: two upper, one ventral, `tools/rcs_jets.py`). The tail EDF is the
  QX-Motor 64 mm nacelle unit in a pusher shroud. The Flight Engineer box, the tail EDF
  speed controller and the RCS servos move forward. The GNSS antenna moves under the
  bridge window, and the bow gains an adjustable ballast pocket.
- **Why.** A small tail fan moves enough bulk air but too little local air, and three
  nodes fail. EDF air through the interior cools every node. In hover the tail EDF is
  also the only pitch trim and control, so it has to fly from the first build.
- **Rejected.** The Delta fan stage with cut-out covers; intakes in the rear bell with a
  baffled insert; the XFly X5 50 mm and a custom 55 mm rotor; actuated or bolted cargo
  doors; a long drive shaft from a motor in the cargo bay. Reasons are in the plan's Key
  Decisions.
- **Affected.** Both hull halves; the cargo bay layout; the winch, door gateway and RCS
  gateway specifications; the stern stack (`avionics/WBS.md` §1.11); a fifth
  Open-Secure-ESC controller; root `AGENTS.md` §1; `deferred/` former Phase 11 items.
- **Model tier.** Each item carries **[STD]** (a standard model can do it from the plan)
  or **[ADV]** (needs an advanced model: physics derivation, CFD diagnosis, cross-domain
  trade, or an owner brief). Any item escalates to ADV when a gate fails twice.

- [x] **TEDF-01** — [STD] Record and reference repair: `deferred/` former Phase 11 items into the
    first build, reference faults, `requirements-dev.txt`, ledger gaps (nose pods, pitot parts,
    Bay A drawer, cell BOM row, one pitch inertia). Plan U1. (S42, closed 2026-11-17.
    Already done by the 2026-11-16 review and confirmed: the COOL-01 rewrite, the Phase 11
    moves, the `AGENTS.md` §1 propulsion paragraph, the superseded note on plan 001, the TODO
    generator and the zero-quantity BOM row removal. Done in S42: `REF-HT-001` added and marked
    requires-verification, the brass citation moved to `REF-MAT-009`, the fan citation removed
    from the thermal tool, `requirements-dev.txt`, the three failing tests recorded (root
    `WBS.md` §0.14), the ledger gaps closed with stated ESTIMATE rows for the sensor and pitot
    parts, BOM rows for the Bay A drawer, gate, shelf, hatch cover and flange and for the
    twin-pack cells, and one pitch inertia published in `auw_ledger.json`. With the gaps closed
    the `hover_twin_2200` CG is 1.5 mm forward of the tilt pivot (it was 0.8 mm aft), outside the
    1.0 to 3.9 mm aft window the plan quotes. The Bay A hatch cover was first counted twice (it is
    inside the merged hull's mass) and was removed on 2026-11-17. On the plan's own deltas the
    final CG projects to about 0.0 mm: S43 and G1 start from that, not from the plan's +2.3 mm.)
- [ ] **TEDF-02** — [STD] Thermal model refresh: closed-cavity fix, ramp and bow branches,
    EDF flow input, tail speed controller and motor as limited nodes, minimum cooling throttle.
    The stern stack step needs NFP-THERM. Plan U2. (S45; swapped with S46 on 2026-11-16)
- [x] **TEDF-03** — [ADV] Tail EDF flow tool: installed thrust, flow split, stall margin.
    Plan U3. (S43, closed 2026-11-17: `tools/tail_edf_flow.py`, 16 tests, one limits list.
    Checked against momentum theory (closed form) and the maker's free-air figures
    [REF-EDF-003]; the plan's planning figures agree within 1 to 6 % as a regression note.
    PROVISIONAL: every loss coefficient, the bow and Bay A areas and the stall pressure are
    ASSUMED. Step 8, recalibration to the owner's pre-G1 bench run, stays open and gates U8:
    root `WBS.md` §0.14.)
- [x] **TEDF-04** — [ADV] Hover trim and RCS tool: trim use, jet sizing, CG window, louvre-loss
    bound, independent trim schedule, degraded-mode time history and yaw. Plan U4. (S43,
    closed 2026-11-17: `tools/hover_trim_rcs.py`, 21 tests, one limits list. Checked against a
    hand moment balance about the pivot and the CG. Plan scenario reproduces the plan table
    within a few percentage points (regression note). **Finding:** on the ledger as it stands
    (plan moves not applied) the CG is 1.5 mm forward of the pivot and the run FAILS R23 and R30
    (trim use 131 % at full throttle). Applying the plan's own CG deltas to the corrected ledger
    (`--case projected`) leaves the CG at about 0.0 mm, 1.4 mm short of this tool's window edge
    (+1.3 mm); limiting the Flight Engineer box move to about 77 % reaches the edge (linear,
    ESTIMATE). The plan's final +2.3 mm rested on a baseline that lacked the Bay A parts, the
    nose sensor bodies and the pitot parts. Owner/G1 decision; items in root `WBS.md` §0.14.
    Open for U13/U17: closed-loop recovery and the minimum credited hover height; OQ11 pitch-excursion limit; unmeasured tilt lag, dead time
    and backlash.)
- [ ] **TEDF-05** — [ADV] Rear-cone layout: QX pusher unit, RCS scoops at Y 628 with structure at the
    shroud joint, ventral exhausts at 245° and 295° canted 25° aft, trapezoidal exhausts on the canon
    plate pattern, 3D jet check, the three RCS valve concepts for G1. Plan U5. (S44)
    - 2026-12-19, owner decision: rotor straight on the motor face. The QF2822 drawing
      [REF-EDF-003, 8-4.jpg] gives 10.7 mm of shaft past the mount face; the plate stack needs
      14.7 mm and failed the 1.25 critical-speed margin at every span the drawing allows (16-55 mm:
      0.54-0.86). On the face: margin 1.28 at the ASSUMED 20 mm span; holds 1.25 up to about 21 mm.
      Tool PASS is PROVISIONAL until NAC-64-FIT-02 measures the bearing span. Open: move the plate
      behind the mount face in CAD; the four nacelle units use the same plate stack (NAC-64).
    - 2026-11-17, tool rewritten: `tools/rear_cone_layout_fit.py` (QX pusher, 21 tests). It exits 1 on
      three findings for G1, not tool faults: (1) the planned ventral pair at 245/295 deg strikes
      the skid pods at every exhaust station from Y 632 to Y 641 (3D jet from the bore, 12 deg
      half-angle ASSUMED, also blocked at 8 and 16 deg); a ventral exhaust clears both pods and
      crossbar only at Y 635 or aft and 255 deg or inboard (the 255/285 pair, about 7 % more
      vertical moment than 245/295), with the scoops kept at 245/295 per KD20; (2) the exhausts
      at Y 632 put the bore's forward edge over the crossbar (aft face Y 627.5); (3) 45 deg
      passage sectors give 245 mm2 ventral and 213-219 mm2 upper against the 255 mm2 exhaust;
      47 deg ventral and 52-53 deg upper meet it. Passing: shroud Y 582-627 with a 6.9 mm gap,
      first critical 77,600 rpm against 57,960 rpm (margin 1.34; bearing span ASSUMED; overhang
      limit 8.5 mm on the 3 mm shaft, 13.9 mm on a separate 4 mm shaft), scoop blockage 7.7 %,
      ventral web 2.9 mm, mounting ring ends forward of Y 625, upper jets clear. Plate joints
      mapped (rib bands near 0-9, 56-65, 115-124, 170-180, 236-245, 295-304 deg); each exhaust
      reports its joint shift. Aft hardware cross-check: about 220 g, CG +7.8 mm, agreeing with
      the plan's +7.6 mm delta.
    - 2026-11-17, pusher correction (owner review): the first rewrite put the rotor at the
      forward lip, a tractor. Corrected per KD10 / KTD6: motor ahead, plate, rotor at the aft
      end of the shroud, 1 mm forward of the shroud joint (Y 627) and the Y 628 scoops
      (shroud Y 548.3-627.0, gap 8.6 mm; motor 553.3-611.3, stator vanes 593.3-611.3 ahead of
      the rotor, rotor 615.3-626.0; 25 tests). New findings for G1: (4) the reused 11-vane
      stator sits UPSTREAM of the rotor in the pusher, so the rotor-exit swirl (Euler,
      about 53 deg at 80-100 % throttle) reaches the scoops 2 mm downstream; an exit stator
      (20 mm) moves the rotor to Y 596-607 (reported as a variant); (5) first critical speed
      with the plate stack (12.35 mm overhang, bearing span and set-in ASSUMED) is 46,900 rpm
      against 57,960 rpm, margin 0.81 (FAIL; the stock 5.35 mm overhang gives 1.28); the
      nacelle units use the same plate stack, so measure the QF2822 bearing positions
      (NAC-64-FIT-02) before either flies; (6) aft hardware about 253 g, CG +9.4 mm
      (envelope estimate) against the plan's +7.6 mm. `tools/hover_trim_rcs.py` now carries
      per-jet station, radius, scoop recovery and swirl (`--jets tedf05|plan`, `--plot`):
      the clear 255/285 pair at Y 638 gives 2.25 lbf.in nose-down against 2.06 for 245/295;
      15 deg of swirl leaves 0.61 lbf.in of ventral-pair yaw; an 80 % port scoop leaves
      0.19 lbf.in of upper-pair yaw and cuts nose-up capacity about 10 %.
    - 2026-11-18, owner direction: the scoops de-swirl the RCS bleed and a stator in the thrust
      tube de-swirls the main jet (the exit-stator option between rotor and joint is dropped).
      `rear_cone_layout_fit.py` (30 tests): wall swirl at the scoops 45 deg (free vortex from
      the rotor mean radius, ASSUMED), so each scoop mouth yaws 45 deg into the swirl with a
      turning vane; the yaw sense follows the rotor hand (CW or CCW, not yet chosen). Tube
      stator on the planning contour (straight taper from Y 627): 12 vanes, 7 mm chord, at the
      1.5 mm printed floor, Y 633-640, with a hub fairing from the rotor hub (r 14.3 mm) to a
      point at Y 642 (43 deg boat-tail); free area 1.05 x the nozzle; solidity 0.57 against the
      nacelle stator's 1.36 on the same rotor (FAIL). Further aft, the vanes become the throat
      in place of the R22 nozzle. G1 trade: hold the 64.8 mm bore to Y 643 and taper in the last
      7 mm, which fits 16 vanes of 13 mm (solidity 1.42) but cuts the RCS passages from
      213-245 to 179-207 mm2 (255 needed). `hover_trim_rcs.py`: de-swirl vane loss K 0.3
      ASSUMED; full-throttle capacity 1.99 lbf.in nose-down, 1.66 nose-up (was 2.25 / 1.87);
      the plan-case CG window narrows to +1.3 to +2.8 mm. The minimum printed wall in the
      layout tool is now the 1.5 mm interim floor (AGENTS.md section 7), not REF-MFG-001's
      1.0 mm.
    - 2026-11-18, owner decision: sparse stator; the planning taper is kept (the held-bore
      contour is declined). The solidity check is now reported, not a limit. Rotor hand still
      open: no aerodynamic preference (the nacelle pairs counter-rotate, so the tail fan is
      unpaired in torque and gyroscopic coupling either way); choose by the rotor retention.
    - 2026-11-18, owner decisions: tail rotor CW viewed from the intake (right-hand retaining
      screw, head aft, self-tightens under start-up torque; threadlocker and a witness mark for
      braking torque); first critical speed: measure first (NAC-64-FIT-02 bearing positions,
      shaft, rotor mass, bench vibration sweep) before any EDF spins on its plate.
    - 2026-11-18, owner decision (brief 3, option B): one ventral RCS jet at 270 deg, canted
      25 deg aft, exhaust sides on the centre belly panel's port and starboard joints (245.5 /
      294.5 deg), Y 635-649, measured 0.66 in2 (428 mm2), 1.40 in wide forward to 0.98 in aft;
      KD16 and R32 amended. One jet table (`tools/rcs_jets.py`) now feeds both tools and the
      layout tool gates it (code review #1): ventral passage 563 / 486 mm2 at Y 631 / Y 635,
      3D path clear, both ventral sides probed. Trim: nose-down 1.83 lbf.in (0.207 N.m) at
      full throttle, R30 use 29 % at 80 % (plan case). Review fixes in the same change: rows
      that could not fail moved to a printed design-rules block (#2); `--json` writes (#3);
      vacuous tests replaced (#4, #5); hub fairing is a straight cone (#7); passage areas use
      the trapezoid rule, about 2.2 % lower than before (#8); docstring, view titles and the
      missing-nozzle guard (#9-#11); the hull mesh must be watertight.
    - 2026-11-18, owner decision (brief 4): upper passages widened to 56 deg (17-73 and 107-163
      deg): 274 / 266 mm2 port and 268 / 259 mm2 starboard at Y 631 / Y 632 against the 255
      mm2 exhaust; webs 19.9 mm (between the upper passages) and 33.5 mm (to the ventral). All
      RCS rows pass; the layout tool's one FAIL is the first critical speed (NAC-64-FIT-02).
- [ ] **TEDF-06** — [STD] Cargo duct layout: Flight Engineer box forward, belly panel, fairlead
    under the pivot, screen, flow guides, line guard, pre-G1 bench fixtures, aft balance allowance.
    Plan U6. (S44)
    - 2026-12-19, Brief H1 (`docs/THEME_H_DECISION_BRIEFS.md`): winch on the belly panel and the
      fairlead station; recommends H1-B (panel winch, fairlead under the pivot). Owner chose H1-B 2026-12-19; S7 builds it.
    - 2026-12-19, duct tool brought to the FE split plan (R1, R2, R10-R12, R16; OQ6): two FE
      modules, panel opening X +-39.5 mm on the measured flat bottom, wall pockets, R11 corridor,
      N2/N4/Observer re-laid, winch on the panel. Both FE modules, N2, N4, speed controller,
      gateway and three RCS servos place in line with the stream at or above 12.4 in2 at every
      station (no station is pinched now). One FAIL: the Cargo Observer (20 x 74 x 62 mm on edge,
      ASSUMED from OQ6) finds no floor station; the OQ6 station Y 368-430 overlaps the winch
      (Y 342-392). A 1.50 in (38 mm) long Observer places at X -15..5, Y 372-410 and the tool
      then passes every row. Owner 2026-12-19: the Observer mounts on the belly panel, sensor
      views aligned with the fairlead; the board re-size is Theme A (avionics WBS OBS-CARGO-RESIZE).
      R11 corridor crosses the port worm wheel
      (960 mm3): cables route round it (CAD).
    - 2026-11-19, owner rules (standing, `airframe/AGENTS.md` "Interior Air Path"): the stream keeps
      12.4 in2 (8,000 mm2) at every bay station and no PCB stands across it as an air dam; the
      tool gates both (`A_STREAM_MIN`, the in-line rows; 22 tests). Under them the kept N2/N4
      nodes and the Observer tray are findings to re-lay (`docs/plans/2026-11-19-001-feat-flight-engineer-split-relayout-plan.md` OQ6).
    - 2026-11-19, layout tool: `tools/cargo_duct_layout_fit.py` (19 tests). It measures the
      duct on the published head+cargo hull closed by the fused doors, splice collar, wing-root
      flanges, wings and gear bays (every bay station closes at <= 4 mm seams; the spar bore at
      the pivot is plugged). Placed: winch on the floor at Y 356.5, mirrored so its servo clears
      the port tilt drive, on a plinth over the hook recess; fairlead under the pivot; line
      guard (the line runs 0.96 in drum to fairlead, inside it); speed controller, RCS gateway
      and three SG90 RCS servos forward at Y 308-368 (roof and floor); belly service panel X
      +-42.5, Y 298-424 (16.6 in2), 10 captive quarter-turn fasteners (part to source, R12);
      screen frame covering the 52 x 36 mm ramp opening; R34 allowance 2.51 mm (movable
      equipment 1.16 + rear-cone ballast 30 g at Y 640, 1.34) against a 2.0 mm PLACEHOLDER
      (U7 sizes the bow pocket). Motor lead 12.9 in per phase, 14 AWG ASSUMED, 0.17 V at hover.
      Exits 1 on G1 findings: (1) the Flight Engineer box (75 x 94 x 36 mm) fits nowhere in the
      bay -- the hull height and the winch stack reject it in every orientation (plan risk
      table: fallback is the winch and Cargo Observer moves of KD7, owner decision); (2) the
      Cargo Observer tray is 19 % reachable through the panel (it sits aft of the panel field).
      Also found: the kept equipment already pinches the stream below the 11,800 mm2 floor at
      Y 288-296 (about 9,200-9,500) and Y 412-428 (about 6,000-6,900, the aft avionics nodes and
      the Observer tray), so `tools/tail_edf_flow.py` a_cargo should take the least figure;
      the wing-spar bore opens the duct to the wing roots unless the spar ends are capped (R25).
      Flow guides and the bench fixtures remain (U2 names the guides; fixtures next).
- [ ] **TEDF-07** — [STD] Head layout: GNSS antenna placement trade for G1, ballast pocket and
    bow inlets. Plan U7. (S45)
- [ ] **TEDF-08** — [ADV] Gate G1 Owner Decision Brief and figures (OD-22), after the owner's
    pre-G1 bench run. Plan U8. (S46; swapped with S45 on 2026-11-16)
- [ ] **TEDF-09** — [STD] Aft hull provisions: ring, fused tube, nozzle, RCS exhausts.
    Needs OD-22. Plan U9. (S47)
- [ ] **TEDF-10** — [STD] Forward hull provisions: ramp louvres, fused doors, hatch,
    fairlead, inlets, window seat, ballast pockets. Needs OD-22. Plan U10. (S48)
    - **2026-12-27 rule still holds: print no flight hull before the PACK-LOAD gates pass.** 2027-01-02 (S9): every settled cut is
      in one mesh, `tools/recut_forward_hull.py` -> `head_cargo_shell24_2mm_recut.stl.tar.gz` (`docs/figures/recut_forward_hull.png`):
      canonical roof with the GPS openings and hanger ribs, pack hatch, arming plug, flush belly with the panel opening and land,
      encoder slots, old bosses gone, seams at Y 260 closed. One closed solid, 0.59 oz (16.8 g) lighter than the Bay A hatch hull.
      The assembly, drawings, ledger and fit tools read it. New part: `cargo_belly_panel.stl`, 1.13 oz (32.1 g).
      **Mass now booked in full:** hover AUW 15.20 lbm (6,894 g), +1.6 oz (+46 g): the panel and its nine screws were in no row before
      (the ledger said the hull was understated until the doors were fused). Hover balance margin 0.012 in (0.32 mm), was 0.0057 in (0.146 mm).
      **Not cut:** ramp louvres, bow inlets, ballast pocket, screen seat, window cover seat, Observer orifices (gate G1, OD-22); gear openings (Theme G).
- [x] **DOOR-BOM-RETIRE** — retired cargo-door rows removed from the BOM and mass ledger ahead of
    the hull rebuild (owner 2026-12-19, plan 002 U14 step 1): door shells, hinge retention, door
    and release servo brackets, door gateway tray, latch brackets, cranks, horns, PIN-3X10, and
    two of three SERVO-CARGO (release servo kept, OQ10); joints J-DOOR-LATCH-PIVOT and
    J-GW-DOOR-TRAY dropped. Hover AUW 7,061 -> 6,986 g (15.57 -> 15.40 lbm). The hull mesh keeps
    the door opening until TEDF-10 fuses the skin, so the ledger understates hull mass until then.
    Still for U14: rename CAN-PERIPH-GW-DOOR to the RCS gateway; FOAM-GASKET-CARGO to the panel gasket.
- [ ] **HULL-FDM-SKIN** — [ADV] Theme H (owner 2026-12-20), mass reduction plan: re-shell the
    entire fuselage to 0.060 in PA12-CF20 skin + 0.50 in 2 lbm/ft3 pour foam (FDM-U2, AGENTS §7) except
    where otherwise justified in writing; move the ledger and BOM printed-part density from DuraForm
    PA CF 1.11 g/cc to PA12-CF 1.08 g/cc (`tools/fdm_materials.py`, REF-MAT-019). Re-report AUW and
    T/W (payload case at the 1.2 floor). Plan Rev U Theme H addition 2026-12-20.
    - Density done (PR 354). 2026-12-27: `tools/hull_skin_thin.py` thins 215 in2 (1,389 cm2) of plain skin, 2.5 oz (71 g); joints,
      mounts and the landing path keep full wall. Printed ribs tried and dropped: about zero net. No mesh published.
    - Brief H2 (`docs/THEME_H_DECISION_BRIEFS.md`): matching foam is 0.45 in for -12 to +2 g. Owner chose X1 2026-12-27:
      keep 0.079 in, no foam (interim); revisit after HULL-SKIN-PRESS.
- [ ] **HULL-SKIN-PRESS** — [STD] Print and press the bare 0.060 in skin panels (`docs/HULL_SKIN_PRESS_TEST.md`,
    `airframe/stls/coupons/hull_skin_press_*`). Pass at 2.5 in radius opens up to 2.5 oz (71 g) on the skin already cleared.
    If it passes: replace the 4 and 10 mm keep margins of `tools/hull_skin_thin.py` with a checked reason per area, and check
    crash and buckling loads of the head and cargo bay. Owner prints and presses.
- [ ] **HATCH-FAST-1** — [STD] Belly service panel fasteners. **2026-12-27 (Brief H5 X1): ten #4-40 screws into trapped steel locknuts, not quarter turns**, since packs no longer load here; frame at each screw 0.52 in (13.3 mm) wide, 0.157 in (4 mm) thick; screw and nut rating requires verification. Earlier direction (2026-11-16): captive
    - 2027-01-02, DRAWN in the recut hull (TEDF-10): nine screws, not ten. Eight #4-40 in trapped locknuts; the aft starboard one is #2-56
      with a plain nut in a tab behind the Observer, because a land there stopped the panel tipping out. The seal beside it narrows to 0.1 in
      (2.4 mm). `tools/belly_land_fe.py`, line break x 1.5 = 32.9 lbf (146 N) a screw: at most 4,770 psi (33 MPa) of 6,240 (43).
      `tools/belly_panel_way_out.py` now moves the drawn parts: out at 30 deg with no contact, stuck at 27. Band 2 mm thick under the
      hook-pocket flange and the Observer. Open: screw part numbers, pads or inserts for the port winch foot and Observer, gasket leak test, AE9.
    quarter-turn panel fasteners in metal receptacles retained in the printed frame (no thread in the
    printed plastic), captive in the panel, panel tethered or hinged, rated cycle life set by the
    owner at G1 (planning figure 1,000 cycles, ASSUMED). Source and verify the exact part against
    its datasheet before naming it (requires verification). 2026-12-20 (owner: the fasteners shall carry the winch and cargo): `tools/belly_panel_fastener_load.py` sets the demand, panel 79 x 126 mm, 10 fasteners, winch 164 g + Observer + payload on it. Governing case slung at the slip shed x snatch 2.0: 1.33 lbf limit, 5.32 lbf (23.7 N) ultimate per fastener (joint FOS 4.0); line-break containment 21.9 lbf (97.5 N) per fastener. MINIMUM SPEC (owner 2026-12-20): each fastener and its receptacle in the printed frame shall carry >= 5.32 lbf (23.7 N) ultimate tension in flight and shall hold >= 21.9 lbf (97.5 N) line-break containment without the panel releasing (ASSUMED n 3.0, snatch 2.0, 4-fastener share, prying 1.3). Fastener selection is a Theme H deliverable. Part of TEDF-10/TEDF-11; bench test AE9
    in the P3 bench phase.
    - 2026-12-27 `tools/belly_panel_fastener_fit.py`: leading candidate Camloc 5F stud with 5R2 receptacle [REF-STD-BOLT-003], 150 lbf
      (667 N) ultimate, 100 lbf (445 N) working; the metal passes line break 4.6 x. Ten receptacles 0.34 oz (9.5 g). Not at Mouser.
      Frame FAILS on width: 0.31 in (8 mm) land laid out, 0.62 in (15.7 mm) needed at each receptacle, 0.16 in (4 mm) thick there.
      Widen only at the receptacles (14 mm all round cuts reach to N2 and N4 to 28 %). CORRECTED: with the Cargo Observer on it, the panel comes out at 24 deg (**outside face = canonical belly, Z 80, owner 2027-01-02**: S48 shall fill the strip from the panel edge, X +-47.5, to the walls at Z 80 to 82 and put the land underside at Z 86.4; 30 deg, tipping while lowering, past the real hull walls, `tools/belly_panel_way_out.py` 2027-01-02, with the two old bosses at X +-30, Y 417 cut away with the skin in S48), starboard edge down, only with side fasteners at Y 330 and 396 port, Y 313 and 356 starboard, three per end; other places need 42 to 60 deg. Panel edge 0.16 in (3.9 mm) for a soft gasket [REF-MAT-021]. Steps are engraved outside (owner 2026-12-27): `cargo_belly_panel_mark.scad`, print sample `belly_panel_mark_coupon.stl`; cut into the panel with the hull opening (S48/S49). WARNING: with the arming plug in, the bus bars behind this panel are live and the tail fan can start. BUILD-BLOCKING: ARM-PLUG, owner 2026-12-27: a pull-out arming plug in the head roof above the packs, its top flush with the canonical roof as a small panel. Measured roof depth over the tray: 1.7 in (44 mm) at Y 163, 1.3 (33) at Y 186, 0.4 (11) at Y 250, so it goes at the forward end. Drawn as a layout (`tools/generate_arming_plug.py`, `docs/figures/pack_hatch.png`) at Y 6.4 in (163 mm), one row: four Amphenol RADSOK 5.7 mm contacts, 120 A each against 75 A per pack in hover [REF-CONN-RADSOK-001], about 2.7 oz (76 g) without leads. Open: contact sleeve and tail sizes from the maker's drawings (ASSUMED now), pre-charge against the arming spark, retention, seal, lead crimps, roof opening (S48).
    - Fallback: Southco Panex 4 mm, 30 lbf (133 N) without distortion on the D3 sheet, replaced by D8 (requires verification).
    - Open: owner accepts the part; price and source; stud mass; hull model; AE9. Winch and fairlead are on the panel (Brief H1-B).
- [ ] **TEDF-11** — [STD] Separate parts: pusher shroud, valves, screen frame, flow
    guides, belly panel and its captive fasteners, window cover. Needs OD-22. Plan U11. (S49)
- [ ] **TEDF-12** — [ADV] CFD case, still air and cruise. Plan U12. (S50)
- [ ] **TEDF-13** — [ADV] Coupled analysis: cooling, thrust, trim, endurance, fault
    cases. Plan U13. (S51)
- [ ] **TEDF-14** — [STD] Mass, CG, bench balance allowance and gate G2 (OD-23).
    Plan U14. (S52)
    - Progress 2026-12-15 (owner direction "fix both those items", not a close): the tail EDF
      hardware is in the BOM and the ledger ahead of the mesh pass. New BOM rows
      `MOTOR-QF2822-2300KV-TAIL`, `ROTOR-QX64-12B-TAIL` and `OSESC-TAIL` (Qty 1 each, kept
      apart from the nacelle rows the roll-up counts); `SERVO-RCS-VALVE` Qty 0 → 3 at the
      cargo-duct stations of `tools/cargo_duct_layout_fit.py`; the printed pusher shroud, ring,
      plate and vanes, tube and nozzle, scoops and valves, stator and hub fairing and the RCS
      gateway are ESTIMATE gap rows from `tools/rear_cone_layout_fit.py`. Ledger +11.75 oz
      (333.1 g): `hover_twin_2200` 15.61 lbm (7,079 g), CG +0.30 in (+7.5 mm) aft of the pivot,
      T/W 1.21; with the 8.0 oz payload T/W 1.17, below the WA-R18 1.2 floor
      (`docs/flight_envelope.md` Rev U.3). With the planned Flight Engineer box move
      `hover_trim_rcs.py --case projected` lands the CG +0.06 in (+1.4 mm) aft, inside the R23
      window by 0.2 mm (PASS, provisional). **CG-FWD-S9 (CLOSED 2026-12-27):** with the Flight Engineer at its drawn stations the CG fell 0.02 in (0.6 mm) short of the window; the pack tray moved 0.35 in (9 mm) aft to Y 172 and the CG is now 0.066 in (1.67 mm) aft of the pivot, 0.015 in (0.39 mm) inside the window. The margin is thin: re-run `hover_trim_rcs.py` after every mass change. Re-check before G2. `rear_cone_layout_fit.py` and
      `cargo_duct_layout_fit.py` now take these rows back out of their baseline so they do not
      count them twice. Open under this item: mesh-derived masses, the FE move, the bench
      balance allowance and the G2 decision.
- [ ] **TEDF-15** — [STD] Seal and aperture gate. Plan U15. (S52)
- [ ] **TEDF-16** — [STD] Specifications, build guide and closeout, including the Phase 5 build
    guide (`graphical-build-guide/AGENTS.md`, `graphical-build-guide/WBS.md`,
    `graphical-build-guide/flight-phases/WBS.md`): tail EDF, speed controller and RCS installation
    and ledger-derived mass; the fault compensation specification and the PACE record. Plan U16. (S54)
- [ ] **TEDF-17** — [ADV] Control figures: RCS mixer matrix and nacelle tilt and trim PID gains
    with gain and phase margins, as figures for the flight controller (no firmware). Needs G2.
    Plan U17. (S53)
- [ ] **OSESC-TAIL-1** — [STD] Fifth Open-Secure-ESC controller (OSESC-NAC) for the tail
    EDF: forward mount in the cargo duct, lead length and its EMI check (Brief H6: slow gate drive, twisted leads, can fitted), and bench
    qualification at about 80 % continuous duty for hover. Cross-repo:
    `Stab-Rabbit-coding/Open-Secure-ESC`. U11 draws the mount, cooling path and lead run (S49); the
    bench qualification is a hardware item in P3.
- [ ] **OSESC-TAIL-2** — [ADV] Controller behaviour for a flight-critical tail EDF:
    throttle floor while the avionics are powered, and fault reporting to the flight
    controller. Specification only here; firmware in the Open-Secure-ESC repo. (S54)

###### 1.1.1.4.1 *Anti-Collision Tail Light*

- [ ] Mount ant-collision steady white tail light on upper pod of rear section in accordance with [REF-FAA-003]

    - [ ] Create cableways from mount point to avionics bay

    - [ ] Wire strobe to led pwd output on Pilot cape in Simon's medbay


---

## §1.1.1.5 — Wing-Root Spar Socket (Rev S1e joint requirements)

**Owning specification:** [`docs/WING_ATTACH_INTERFACE.md`](../../docs/WING_ATTACH_INTERFACE.md)
**Owning plans:** `docs/plans/2026-08-29-003-...` U7; `airframe/wings-nacelles/WBS.md` §1.1.4 SPAR-20-7

**Why this section exists.** The wing side of the Rev S1e tilt-spar migration is
BUILT (2026-08-29); the fuselage side is not. The spar is no longer a rotating
drive shaft that the wing rides on — it is a **fixed 20 × 18 mm CF tube (tube chosen 2026-12-28; was 16.3 mm bore) bonded
into the wing**, and it is now the wing's primary bending member. That makes the
fuselage socket the wing's structural root joint, replacing both the enlarged
tenon (FOS 0.49, CARGO-03c) and the two-rod couple (FOS 4.14, U5/KTD1) that
existed only because a spar on bearings could not react a moment.

**LANDED 2026-08-30 (Rev S1g).** The gate was RED on three findings that were
all one cause — the fuselage still carried `WING_SPAR_Y = +38.15` and
`WING_SPAR_BORE_D = 8.3`. All of `merge_cargo_interior.py`'s wing-root geometry
is rebuilt against the Rev S1e wing and the cargo shell regenerated.

Fixing the fuselage also exposed three genuine defects in the CHECKING tool,
masked while the geometry was wrong — most importantly `tenon_params()`
selecting the enlarged 30 mm tenon for the Rev S1e default load path, which
reported an 8.60 mm/side mortise foul against a correctly-sized mortise. See
`docs/WING_ATTACH_INTERFACE.md` §7.

- [x] **WA-R1 — Spar socket (SHEAR path). DONE 2026-08-30.** Hull **Y +21.00**, **Z +66.85**,
    bore **Ø20.4** (20.0 OD + 0.2 mm/side epoxy gap), **18.5 mm** deep — all the
    cargo bay allows, and all the shear needs (σ = 0.31 MPa, **FOS 16**). Both stations are DERIVED, not chosen: the wing LE root bakes to hull
    Y −7.0 and the spar is at chord station 28.0 → +21.0; the chord line bakes
    to Z +58.01 and the spar rides the **unscaled** camber midline (+8.84 mm at
    this station) → +66.85. **Do not apply `THICKNESS_SCALE` to the midline** —
    `s1223_section()` opens the thickness envelope *about* an unscaled camber
    line, so scaling it would lift the socket 4.07 mm above the spar.
    Update `WING_SPAR_Y` / `WING_SPAR_Z` / `WING_SPAR_BORE_D` in
    `airframe/blender-scripts/merge_cargo_interior.py`.

- [x] **WA-R1b — Bonded root flange (MOMENT path). DONE 2026-08-30 — as a SEPARATE BONDED PART, not printed hull.** **80 mm (hull Z) × 60 mm
    (hull Y)** bonded to the INNER face of the sidewall, concentric with the
    socket. σ = 0.17 MPa, **FOS 29.2**.
    **This replaces the 55 mm socket the first revision of this section asked
    for, and the bay requirement is why.** A socket's capacity goes as 1/L² and
    the bay caps L at 18.67 mm, where the socket gives FOS 0.51 on the moment —
    unrecoverable by any depth the bay permits. A flange reacts over wall AREA
    instead, needs no inboard reach at all (it protrudes only its own ~5 mm, to
    X ≈ −86 against a bay edge at −100), and lands at FOS 29.2. The constraint
    forced a better joint, not a compromise.
    **BUILD NOTE 2026-08-30 — it is a bonded PART, not printed hull material,
    and that was settled by measurement.** Ray-casting the baked envelope on a
    13 × 17 grid over the footprint (221/221 hits) shows the sidewall skin moving
    through **34.3 mm (port) / 37.0 mm (stbd)** of hull X across the 80 × 60
    window. So "internal thickening to a plane" — the idiom every other positive
    in `merge_cargo_interior.py` uses — would make the flange up to 34 mm thick,
    and a plane at the nominal inner face is *tangent* to the skin inside the
    footprint (measured: a 0.46 mm non-manifold edge, 4 incident faces, at
    (−86.33, +8.6, +52.2), plus a sliver body). A conforming plate cut from the
    full 900k-face shell was worse still. Done LOCALLY it is clean:
    `airframe/stls/fuselage/generate_wing_root_flange.py` →
    `wing_root_flange_port/stbd.stl`, **24.3 / 24.4 cm³, 12.7 g each at 40 %
    gyroid**, both watertight single bodies. The shell's only obligation is to
    reserve the volume, which `wing_keepout_positives()` does.

- [x] **WA-R2 — Delete the F688ZZ root bearing. DONE 2026-08-30.** A bearing here is no longer
    merely unnecessary, it is wrong: it would let the fixed spar spin under the
    tilt pinion's gear reaction. Replace with a bonded/clamped socket.

- [ ] **WA-R3 — Split-collar pinch clamp.** ≥ 5 mm wall over Ø20 (≈ Ø30 outside),
    M3 heat-set inserts, 2 screws. **No set screws** — CF tube splinters under a
    point load. The split must retain a **positive gap when clamped**; if the
    halves close on each other first, the collar grips itself and the spar is
    free. This is the joint that makes wing + bonded spar removable as one
    assembly (the spar is bonded in the wing, clamped in the fuselage).

- [x] **WA-R4 — Re-size the mortise. DONE 2026-08-30.** 30.8 → **12.8 mm** wide. The tenon is now
    a locating feature at 12 × 20 × 8 mm (`TENON_LOAD_PATH = "spar_carrythrough"`),
    not a 30 mm structural tenon. The current mortise is oversize for it.

- [x] **WA-R5 — CLOSED by design, 2026-08-29.** The joint no longer enters the
    bay at all, so the envelope is unchanged and needs no re-verification. The
    spar still stops at X −100 and the flange protrudes to X ≈ −86.

- [x] **WA-R6 — Fuselage-side conduits. DONE 2026-08-30.** to match the wing's new bore set:
    nav 3-core at hull Y +1.0 (Ø3.2), AK7455 shielded pair at Y +37.5 (Ø6.5),
    tilt drive shaft at Y +46.6 (Ø4.4). The retired Ø7 EDF double-D ports can go
    — the four 10 AWG feeds now enter the spar bore directly at the socket.

- [x] **WA-R15 — Tilt actuator re-select and fuselage drive stage. DONE
    2026-08-30.** The actuator is a **DS3225 body + LibreServo_v4 with the
    rotation-limit pin removed**, run continuous-rotation (multi-turn) and closed
    on the AK7455 — the architecture the cargo winch already uses. The *body* is
    unchanged, so the Rev S1d pad footprint (61.5 × 27.0), the 49.5 × 10 mm bolt
    pattern and the 60 g mass all carry over; what is new is the mode, the
    position, and a gear stage.
    - Pad re-datumed from the (now non-rotating) spar to the **drive shaft**:
        axis at hull **Y +46.60, Z +99.49**. The old spar-relative datum existed
        to preserve a horn-and-pushrod linkage that no longer exists.
    - **Fuselage spur stage, module 0.8, 38T/38T, C = 30.40 mm, 1:1.** A coaxial
        coupling was tried first and does not fit — the body overlaps the Ø30.1
        socket boss by 13.5 mm in Y at either shaft orientation.
    - C is set by the **landing-gear bays** (seats top out at Z +82.39; the 3.0 mm
        budget puts the pad bottom at ≥ +85.39, so C ≥ 29.80; 36T and 37T fall
        under budget, 38T clears at 3.60 mm).
    - **The stage is 1:1 deliberately.** A step-up would trade the 48× torque
        surplus for slew rate but pulls the actuator back to 260° — under one
        revolution — re-opening the question `WING_ATTACH_INTERFACE.md` §4.3b
        closed.
    - **COST — 18 mm/side of extra reach into the cargo bay.** The gear plane is
        forced 11 mm inboard of X −100/−240 because the wing root **tenon**
        (X −100…−108) leaves only 4.90 mm to the shaft axis, and no gear that can
        transmit at C = 30.40 clears it in Y. The actuator follows the gear and
        reaches X −158.5 / −221.5, in the hull Z band +85.99…+112.99 — above the
        bay's working floor, so the loss is roof volume, not floor footprint.

- [ ] **WA-R18 — Mass/CG/T-W re-derivation after Rev S1g.** **REVISED 2026-08-30
    by the weight audit — the first figure was low.** The rework is
    **+102.8 g (+0.227 lbm) net**, +2.63 % on the 3,911 g (8.62 lbm) AUW, and it
    is *not* concentrated at the CG — it sits at the wing root, outboard and low.

    | | Δ mass |
    |---|---|
    | Cargo shell (Ø30.1 sockets, 18 mm actuator standoffs, less the retired tie-rod bosses) | **+56.0 g** — 301,145 → 354,486 mm³ |
    | New parts: `SPAR-CF-20X16` 58.2, `SHAFT-TILT-4MM` 49.4, `GEAR-TILT-FUS-38T` 16.0, `BUSH-TILT-4MM` 6.0, `PRINT-WING-ROOT-FLANGE` **51.2** | +180.8 g |
    | Retired: `SPAR-TILT-4130` 96, `BRG-F688ZZ` 10, `PRINT-PUSHROD-CRANK` 6, `CF-ROD-8MM` 14, `CF-ROD-6MM` 8 | −134.0 g |
    | **Net** | **+46.8 g** parts, **+102.8 g** with the shell |

    The flange was under-massed by 25.6 g at Rev S1g: it was costed as
    `RHO_SOLID × 40 % infill`, but at 5 mm thick with 4 perimeters at 0.6 mm the
    plate is 4.8 mm of *wall* and 0.2 mm of infill — essentially solid, and infill
    barely touches it. Use `RHO_PRINT` (1.05e-3 g/mm³).

    Hover T/W was ~1.19 (~1.25 with `BATT-6S-2800`) against the 1.2 minimum
    (§1.1.5 mass notice), so **this puts the un-swapped case below the minimum**.
    Re-derive T/W and the CG envelope before flight release.
    **`docs/MASS_AUDIT_CARGO_WING_ROOT.md` §6 identifies −32.9 g of low-risk
    recovery** (hollow the actuator standoffs), which lands Rev S1g at +69.9 g on
    the corrected basis. **BLOCKS flight release.**

- [ ] **MA-1 — Reconcile every `PRINT-*` BOM row to its STL.** The weight audit
    measured 23 matched rows and found the BOM understates printed mass by
    **+521.6 g — 13.3 % of AUW**. `PRINT-CARGO-SECT` (+207), `FOAM-PU-2LB` (kit
    mass, −878) and `PRINT-WING-ROOT-FLANGE` (+12.9) are corrected; the rest are
    measured and reported in `docs/MASS_AUDIT_CARGO_WING_ROOT.md` §5 for their
    owning branches. Add a CI check so a regenerated STL cannot silently diverge
    from its BOM row again. **BLOCKS any weight statement.**

- [x] **MA-5 — Hollow the actuator standoffs (−32.9 g).** CLOSED 2026-09-15: the standoffs are gone — the DS3225 pads (53.5 g) were removed with the Rev T5b worm-drive bracket (six 12 mm foot bosses, 23.4 g). They are 109.5 g of
    solid block reacting a 5.0 N worst-case combined load; deflection at the gear
    mesh is 1.4 × 10⁻⁵ mm, three-plus orders inside the 0.05 mm that would matter.
    2.5 mm wall + 2.5 mm face. Do **not** instead shrink `NSVMT_STANDOFF` (it is
    11 + 6 + 1, all of it accounted) or the 6 mm gear face (already 7.5 × module).
    `docs/MASS_AUDIT_CARGO_WING_ROOT.md` §6.

- [x] **MA-6 — `PRINT-BATT-TRAY` measures 140.2 g against a 22 g BOM row.** CLOSED 2026-09-15: tray retired (qty 0); `PRINT-BATT-CRADLE` 39.4 g, roof-hung in the cargo roof band (`docs/BATTERY_MOUNT.md` Rev T5). It is
    in the cargo section, it is 3.6 % of AUW, and it is 30 % of its own bounding
    box for a part whose job is to locate a LiPo and react 4 g × 1.5 through
    straps. Re-measure, then lighten on its merits.

- [ ] **MA-7 — The BOM mass column mixes installed mass, consumable stock and
    ground equipment.** Summing `Total_Mass_g` returns 12.7 kg, which is the mass
    of nothing. Add an `Installed` flag before any weight statement uses it.

- [x] **WA-R15a — Cargo-bay envelope re-measure after the actuator standoff.** CLOSED 2026-09-15: standoffs removed; `tools/cargo_layout_fit.py` proves the Rev T5 layout (PASS) and `cargo_bay_envelope.py` still PASS.
    `tools/cargo_bay_envelope.py` measured the 140 mm lateral limit against pads
    at X −100/−240. The actuator bodies now reach −158.5/−221.5 in the
    Z +85.99…+112.99 band. Re-measure and record the roof-band clear width before
    the five roof/wall-mounted CARGO-01 accessories are placed.

- [x] **WA-R16 — Tilt drive holding provision (TILT-CTL-01).** CLOSED 2026-09-15 by BRK-1..3: spring-applied pin brake on each worm shaft, own fused feed (`tilt_brake.scad`, `docs/TILT_ACTUATOR_SELECTION.md` §3). Solenoid part (BRK-4) and bench (BRK-5) tracked in the root WBS §0.8.1. The train is two
    spur stages at a total reduction of 3.571 and is **not self-locking**; with
    the motor unpowered the nacelle back-drives under any residual moment. The
    gravity term is nulled by the pivot-at-CG, but the **aero moment is
    unquantified**, and an unquantified moment on a non-self-locking train is an
    unbounded rate. Candidates, in preference order: motor short-brake held by
    LibreServo_v4; a detent at the hover/cruise ends; a self-locking worm stage
    (rejected on the plan-004 KTD1 right-angle argument unless nothing else
    works). **Do not close by assuming the motor holds** — see
    `docs/TILT_DRIVE_CONTROL_SPEC.md` §7.3 for the bench test that decides it.
    **BLOCKS flight release.**

- [ ] **WA-R17 — Split-collar pinch clamp (WA-R3) — PART MADE 2026-11-28 (S6); placement open.**
    - [x] **2026-12-12: superseded by Brief M option M1 (owner): the clamp is now integral to the
          hull socket bosses** (`merge_cargo_interior.py` `SPAR_CLAMP_*`, clock 90).
          - Slit 2.2 mm, blind at |X| 79.0.
          - 2 × #4-40 SHCS into brass heat-set inserts per side.
          - Hull rebuilt (scratch) and probed on both sides: ears, slit and holes as designed.
          - [x] **PUBLISHED 2026-12-12 (owner: rebuild from source).** Was: PUBLISH HELD (owner decision). The published cargo STL (`16f73d0`, 2026-11-01)
            predates the script's 2026-11-01 fore-landing-gear yaw change (−22.4° → −65.0°,
            `32c6138`). A rebuild from source also changes the gear-bay region by +9.6 / −7.0 cm³
            per side, besides the clamp.
          - [x] The Bay A hatch variant failed watertight on that rebuild; fixed 2026-12-12 in `_mesh`
            (manifold decomposition and merge map), and the hatch hull now includes the gear box.
    - [x] **2026-12-12: hull skin 0.080 in (2.032 mm), owner (was 2.0 mm).** All four sections were
          rebuilt from source on Blender 4.2.23 LTS (download.blender.org; Ubuntu's 4.0 breaks the
          scripts), through to publish.
          - Fore gear yaw −65.0° (from the script; never published before).
          - Interior lettering archived.
          - Pipeline fixes: float64 welded manifold conversion, manifold merge maps, and no
            `fix_normals` on capped shells (it flipped the middle cavity: 2.34e6 instead of 2.36e5 mm³).
          - Published: head 10.37 in³ (169,857 mm³); middle 10.80 in³ (177,039 mm³); rear
            13.63 in³ (223,320 mm³); cargo 19.67 in³ (322,294 mm³), with the M1 clamp probed on
            both sides; head+cargo 37.01 in³ (606.5 cm³); middle+rear 24.06 in³ (394.3 cm³),
            loft wall 0.083 in (2.12 mm).
          - `verify_shells --published` ALL PASS; tarballs current.
          - AUW hover_twin_2200 14.68 lbm (6,661 g), T/W 1.42; `auw_ledger --check` PASS.

          - BOM: `PRINT-SPAR-COLLAR` retired (qty 0); `SCREW-440-SHCS-SPAR` and
            `INSERT-440-BRASS-SPAR` added (4 each).
          - The separate collar part below is kept for traceability.
          - Brief M §8.5.
    - [x] `airframe/openscad/wings/spar_split_collar.scad` -> `airframe/stls/wings/spar_split_collar.stl`:
          - Ø1.19 in (30.2 mm) OD x 0.79 in (20 mm); 5 mm wall over a 20.2 mm slide-on bore.
          - 2.0 mm split. 1.06 mm stays open after closing on a 19.9 mm tube (asserted).
          - 2 x M3 screws into M3x6 heat-set inserts, with 2.0 mm wall round each insert. No set screws.
          - Watertight; 0.024 lbm (11.1 g) each.
          - BOM row PRINT-SPAR-COLLAR, qty 2.
    - [ ] Its station on the spar at the fuselage wall (against the root flange / Ø30.1 socket boss)
          in the fuselage-mid assembly, with a clash check. Screw torque and insert pull-out on the
          bench.
          - **Clash check 2026-12-06 (port, hull frame, spar line Y 339.4 / Z 146.85).** No clear
            station.
            - The socket boss runs inboard from the wall (X about 86.2) to X 69.85.
            - Against the flange face (X 79.1): 3,500-3,900 mm3 in the hull and boss.
            - Against the boss face (collar X 49.85-69.85): 382 mm3 in internal hull structure,
              314-536 mm3 in `tilt_actuator_bracket_port` at every clock angle, and 4-167 mm3 in
              the 3.0 in gear legs depending on the lug's clock angle.
            - OWNER DECISION: Brief M, `docs/SPAR_COLLAR_DECISION_BRIEF.md` (2026-12-07). It
              recommends M1, an integral pinch-boss (slit the Ø30.1 socket boss, ears on the aft
              side), gated on a coupon; M2 (short collar + aft web notch) is the fallback.
    Original:
    Ø30.1 socket boss now matches the ~Ø30 clamp envelope WA-R3 specifies, but
    the clamp itself has no SCAD, no STL and no BOM row. ≥ 5 mm wall over Ø20,
    M3 heat-set inserts, 2 screws, **positive split gap when clamped** (if the
    halves close on each other first the collar grips itself and the spar is
    free), **no set screws** (CF tube splinters under a point load). This is the
    joint that makes wing + bonded spar removable as one assembly.
    **BLOCKS wing removal/refit.**

### RESOLVED 2026-08-29 — no bay intrusion, and no decision needed

The first revision of this section asked the owner to choose between intruding
36 mm into the bay, waiting on the LG-11 coupon, or splitting the socket into
two collars. **The owner instead ruled the bay clear, and that ruling produced a
better joint than any of the three options.**

Splitting the load by TYPE rather than stretching one feature — socket for
shear, flange for moment — moves the moment off a 1/L² depth term onto a linear
area term:

| | socket, 55 mm (was) | **socket 18.5 + flange 80 × 60 (now)** |
|---|---|---|
| Bay clear span | 140 → ~104 mm | **140 mm, unchanged** |
| Moment FOS | 4.02 | **29.2** |
| Reaches inboard to | X −136 | **X ≈ −86** |

**The LG-11 coupon is demoted here** from a gate to a packaging convenience:
the flange gives FOS 29.2 / 87.6 / 274.6 at 5 / 15 / 47 MPa, so it clears the
FOS 4.0 target by 7× on the *standing* figure. The coupon would only decide how
small the flange could shrink. It remains a gate elsewhere (root `TODO.md`
§0.8).
