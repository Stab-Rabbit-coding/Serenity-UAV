# Serenity UAV — Airframe (Hull-Frame Standard + Placeholders) Work Breakdown Structure (Detail)

**Author:** Steve Griffing, PE(CSE), CISSP-ISSEP, CPP
**License:** CC BY-SA 4.0 — creativecommons.org/licenses/by-sa/4.0 (SPDX-License-Identifier: CC-BY-SA-4.0)
**Current design revision:** Rev U (2026-11-03, see `docs/WBS.md` §6.5 for changelog)

> **Detail-holder for the root WBS.** The repository-root [`TODO.md`](../TODO.md)
> is a compact index — headings, subheadings, and short (<=70-char) checkbox items
> only, per root `AGENTS.md`. This file carries the full task detail for the WBS
> branches the root indexes below. Close an item here first, then check it off in
> the root index as a commit prerequisite (root `AGENTS.md` "Revisions and Version
> Control").

*"I don't care what you believe in, just believe in it. — Shepherd Book"*

---

**Cross-cutting system: Observer (cargo handling)** — doors/winch/latch/gondola geometry is
in [fuselage-mid/TODO.md](fuselage-mid/TODO.md) §1.1.1; the Observer subsystem map
(vision/ToF/laser board, firmware, assembly, deferred range-extender battery) is tracked
directly in [avionics/TODO.md](../avionics/TODO.md) and `avionics/WBS.md` — search those
files for "Observer" — **not** in a separate `avionics/observer/` directory. (2026-09-28:
this link previously pointed at `avionics/observer/TODO.md`, which does not exist and was
never created; `docs/WBS_FEDERATION.md` still describes that split as planned. Corrected
here to the file where the content actually lives; the federation doc has not been
re-verified as part of this pass.)

---

## §1.1.0 — Hull-Frame Coordinate Standardisation (R1)
*(root `WBS.md` §1.1.0)*


All design artifacts standardised on the validated hull frame (X = +port, Y = +aft,
Z = +dorsal; origin = SerenityAssembly.FCStd world origin). See CLAUDE.md
"Hull-Frame Coordinate Standard".

- [x] **`tools/bake_hull_frame.py` created** — idempotent STL bake tool; applies the
    validated 2026-06-10 placements to STL vertex data; stamps binary header marker
    `SerenityUAV HULL-FRAME R1`; refuses to double-transform. *(done 2026-06-11)*
- [x] **9 STLs baked to hull frame** — Head, Cargo (both repair copies), Middle, Rear,
    Wing×2, Nacelle×2. Watertight validation PASS before and after; facet counts
    unchanged; re-read verification ≤ 1.5e-5 mm. *(done 2026-06-11)*
- [x] **`serenity_assembly.py` Rev R1** — all 8 primary placements now identity;
    `doc.saveAs()` fix; `freecadcmd` entry-point fix; `airframe/Serenity-Assembled.FCStd`
    regenerated and world extents verified identical to the validated assembly.
    *(done 2026-06-11)*
- [x] **48 generator/analysis scripts stamped** with the hull-frame standard header
    (SCAD, Blender, FreeCAD, cargo generators, build-guide tools; GCS and deferred
    files annotated as documented exceptions). *(done 2026-06-11)*
- [x] **Docs updated** — CLAUDE.md (baked-extents table + pipeline rule), README.md,
    REPO_ENFORCEMENT.md, serenity-rev-r.jsx (R1 entry; axis typo fixed),
    PROJECT_INDEX.md. *(done 2026-06-11)*
- [x] **Resolve nacelle port/stbd label swap.** Confirmed by user FreeCAD layout
    inspection (2026-06-11): harness conduit exits inboard face; original SCAD naming
    was inverted. Fixed: STL files renamed (port↔stbd swap), binary 80-byte headers
    patched, `bake_hull_frame.py` COMPONENTS corrected, `serenity_assembly.py` audit
    comment updated, SCAD build commands corrected (port: SWIRL_DIR=−1/PYLON_SIDE=−1,
    stbd: SWIRL_DIR=+1/PYLON_SIDE=+1), CLAUDE.md extents table corrected.
    *(done 2026-06-11)*
- [x] **Re-verify head↔cargo joint bosses in hull Y.** **CLOSED 2026-08-23** — the
    verification below completed 2026-06-29 and the underlying design was superseded
    2026-07-06 (boss-pins removed entirely in favour of the splice collar), so the
    checkbox was stale; the sub-notes already said so.  Re-confirmed before closing:
    `verify_shells.py --published` returns ALL PASS on head and cargo (both watertight,
    0 boundary, 0 non-manifold, 1 body), and no boss-pin bore is cut by either
    `add_structural_features.py` or `merge_cargo_interior.py`.  The **head/cargo
    printing blocker is lifted** — head/cargo alignment is carried by
    `head_cargo_splice_collar.stl`, not by pins.  Original text: the 2026-06-10 joint
    analysis used hull X as the longitudinal mating axis; in the validated frame the
    longitudinal axis is Y (sections mate at hull Y ≈ −71 mm; X is lateral). Re-check
    BOSS_FORE/BOSS_AFT positions in `head_shell24.scad` / `cargo_sect_shell24.scad`
    against the baked meshes.
    - **Verification DONE 2026-06-29 (trimesh Y-cross-sections of the baked shells).**
        The SCAD `BOSS_FORE`/`BOSS_AFT` parameters are **obsolete** — the canonical joint
        bosses now come from `add_structural_features.py` `BOSS_PIN_BORES["joint1"]`
        (hull frame), the SCAD shells being secondary references (§1.1.1.0a).  Findings:
        - Joint faces mate correctly: HEAD aft Y-max = −70.73, CARGO fwd Y-min = −71.54
            → mate at hull Y ≈ −71. ✓
        - **The §1.1.1.0b "8 mm depth each side" claim is NOT met as-baked.** Measured
            Y-engagement of the three Ø3.2 boss pins (cut Y-range −79..−62):
            Pin A dorsal (−168.3,+143.9) HEAD 2.0 / CARGO 12.5 mm; Pin B (−138.0,+91.4)
            HEAD 2.0 / CARGO 3.5 mm; Pin C (−198.6,+91.4) HEAD 2.0 / CARGO 4.5 mm.
        - Root cause: straight Y-axis pins at a single (X,Z) engage a tapering 2 mm wall
            only over a short span — the head aft wall walks off within ~2 mm, and because
            the cargo is broader than the head the two **flank** pins (B,C at Z=+91.4)
            coincide with both shells' walls only right at the joint face.  Only the
            **dorsal** pin A (tops align) engages deeply.
        - **RESOLVED 2026-06-29 — internal splice collar designed (`PRINT-HEAD-CARGO-COLLAR`).**
            First-principles load check: the joint is **not strength-limited** (worst-case
            9 g crash → M ≈ 6.7 N·m on a ~350 mm-perimeter ring → < 1 MPa peak).  The real
            need is peel resistance + alignment + anti-ovalisation + the CLAUDE.md
            "2-wall annulus + positive stop."  Designed an internal bonded **splice collar**
            (`airframe/stls/fuselage/generate_head_cargo_splice_collar.py` →
            `head_cargo_splice_collar.stl`, hull frame, ~13.4 g, watertight, verified
            clearing the head inner wall): 2 mm wall, L = 16 mm (8 mm/side), profile = head
            inner contour @Y=−79 inset 2 mm, bonded across the joint with West System
            105/206 + 406 filler → shear-loaded double-lap, FOS > 100 on the bond.  The 3
            boss pins are **re-roled to alignment dowels only.**  Added to
            `serenity_assembly.py`, BOM (`bom_revR.csv`), `docs/structural_analysis.md` §7.3,
            `PROJECT_INDEX.md`.  ~~**Remaining:** boss-pin bores get re-cut by
            `add_structural_features.py`...~~ **SUPERSEDED 2026-07-06 (user directive):
            the joint boss-pins are now REMOVED entirely, not re-cut as dowels — the
            splice collar provides both securing and alignment.**  `add_structural_features.py`
            (head/middle/rear) and `merge_cargo_interior.py` (cargo) no longer cut ANY
            joint boss-pin bore; `BOSS_PIN_BORES` retired to a historical record.  Head,
            cargo, and middle regenerated 2026-07-06 from the clean Blender source and
            re-verified watertight (in-memory PASS, 0 boundary edges, single/expected body
            count) with the pins absent — confirmed geometrically (pin-axis bore-ring vertex
            count dropped ~80→~24 = plain wall).  The collar bonds to the printed shells at
            assembly.  (Rear pin removal is coded but rear cannot be regenerated until its
            Blender-source mesh is repaired — see MESH-01 below.)
- [x] **Regenerate cargo doors from the baked shell.** `cargo_door_port/stbd.stl`
    (2026-06-01) predate both the repaired-shell re-orientation and the bake; regenerate
    via `generate_cargo_doors.py` against the baked
    `s_cargo_sect_shell24_2mm_repaired.stl` and verify the belly faces hull −Z.
    **DONE 2026-06-16**: `generate_cargo_doors.py` rewritten for hull frame (Rev R1a).
    Belly faces detected by normal Z < −0.5.  Both doors watertight.
- [x] **Correct hinge location: outboard flank, not centerline.** Rev R1a (above)
    placed both doors' piano-hinge knuckles at the ship centerline X_CL (≈ −169.85 mm)
    with the free edges at the hull sides — backwards from the door behavior already
    documented everywhere else in the repository (TODO.md §1.4.2, README.md, `rcrs49_wire_post.scad`),
    all of which describe the doors hinging at the **outboard flank/belly edge** and
    swinging **down and out from the aircraft, full 180° range of motion**, to open the
    bottom of the cargo bay. **DONE 2026-06-22 (Rev R1b, with user)**:
    `generate_cargo_doors.py` corrected so each door hinges independently at its own
    outboard belly edge with its free edge at X_CL — see corner-curvature note below
    for why the hinge X is NOT the cargo-section bounding box (X_SHELL_MIN/MAX). Removed
    the port/stbd knuckle Y-interleaving (no longer meaningful — each door is now its
    own independent piano hinge pinned to the fuselage, not a shared centerline hinge
    joining the two panels). Knuckle Z is now sampled from the belly interpolator at
    each hinge X rather than a bare literal.
    - [x] **Fix door-surface discontinuity found during verification.** First Rev R1b
        pass still produced doors with a visible crease: the door grid extended to the
        cargo-section bounding-box X (±72.7/−267 mm), but the real ventral belly mesh
        only exists out to X ≈ −114..−225 mm — beyond that the interpolator silently
        fell back to a flat plane, producing a sharp step roughly halfway across each
        door. **DONE 2026-06-22**: hinge lines are now derived at runtime from the
        actual detected belly-mesh edge (per-Y-row worst-case extent, so every sampled
        point has real data), AND a row/column despike pass (`despike_grid()`,
        max 1.0 mm/step) suppresses a second, smaller artifact at the aft-outboard
        corner where the belly curves toward vertical (into the side wall/aft
        bulkhead) faster than a single-valued height-field can represent — that corner
        also overlaps the documented landing-gear HULL_ATTACH_POS Y ≈ 100 mm boss
        region. The despike is a print-safety net, not a substitute for verifying
        the aft-outboard corner shape in FreeCAD — see sub-tasks below.
    - [x] **Fix disconnected knuckles / non-straight hinge axis found during
        verification.** The despiked-panel fix (above) sampled each knuckle's Z
        independently from the belly contour, so the 4 knuckles per door landed at
        4 different Z heights — physically wrong (a single CF rod is rigid and
        straight) and some knuckles ended up too far from the panel surface to union
        into the same solid (disconnected, floating geometry). **DONE 2026-06-22**:
        all 4 knuckles on a door now share one constant (X, Z) hinge axis (Z = mean
        of the panel's actual contour at the 4 knuckle positions + KNUCKLE_R); each
        knuckle is bonded to the contoured panel via a small per-knuckle gusset block
        (`make_knuckle_gusset()`) bridging whatever local Z gap exists between the
        straight axis and the panel surface at that knuckle's Y. Final doors: port
        55.2×106.0×9.1 mm (hinge X ≈ −117.6 mm, hinge Z ≈ 5.11 mm), stbd
        55.7×106.0×9.2 mm (hinge X ≈ −222.5 mm, hinge Z ≈ 5.22 mm); both verified as a
        single connected watertight body (`trimesh` `split()` → 1 body each).
    - [x] (superseded 2026-11-16 by TEDF-10: the cargo doors are fused into the skin and the belly service hatch replaces them, plan 002 KD5 and R12; the door STLs are history) **Verify cargo door fit in slicer** — open `cargo_door_port.stl` and
        `cargo_door_stbd.stl` in slicer; confirm hinge knuckles align at X ≈ −117.53 mm
        (port) and X ≈ −222.68 mm (stbd), free edges meet at X ≈ −169.85 mm, and panels
        cover Y = 2..108 mm at Z ≈ 0..5 mm (coordinates corrected 2026-09-21 — the doors
        were regenerated against the current shell after many re-merges moved the
        sampled belly surface; see the note after the 2026-06-29 cross-check below).
        Pay particular attention to the aft-outboard
        corner of each door (Y → 108, near the hinge edge) — this is where the despike
        safety net (above) is masking real but algorithmically-unresolved hull
        curvature; confirm by eye it isn't flattened in a way that leaves a gap against
        the real hull. Verify no overlap with hull boss sockets (HULL_ATTACH_POS
        Y = 25, 100 mm). **BLOCKS cargo door printing.**
        - **Programmatic cross-check DONE 2026-06-29 (7/7 PASS, trimesh):** port door
            X −169.85..−114.60 (hinge X=−117.6), stbd X −225.51..−169.85 (hinge X=−222.5),
            free edges meet at CL X=−169.85, panels span Y 2..108 at Z≈0..8.7 (hinge
            Z≈5.1), doors do not interpenetrate at CL (Δ < 0.3 mm), both watertight single
            bodies, and the 4 Rev R1c retention blocks present/watertight with coaxial
            bores.  **Still open:** the visual aft-outboard-corner despike eyeball and the
            HULL_ATTACH_POS Y=25/100 boss-overlap check — the latter references the
            *retired* `landing_leg_assy.scad`; redo against the Rev R5 wire-brace hull
            bosses once those are finalized in the cargo shell (§1.1.4).
        - **SUPERSEDED 2026-09-21 — the numbers above are the 2026-06-22 figures.**
            The cargo shell has been re-merged many times since (Rev T5–T5f); a fresh
            `generate_cargo_doors.py` run against the *current* shell found the belly
            surface had shifted (hinge Z: port 5.11→3.00, stbd 5.22→3.49; hinge X:
            port −117.6→−117.53, stbd −222.5→−222.68). Both doors and
            `cargo_hinge_retention.stl` were regenerated and re-merged against the
            current shell so the CF rod hinge pin actually aligns between the door
            knuckles and the fixed retention bores — it did not, against what was
            committed, before this fix. See `docs/CARGO_DOOR_LATCH_SPEC.md` §7a.
    - [x] (superseded 2026-11-16 by TEDF-10: the cargo doors are fused into the skin and the belly service hatch replaces them, plan 002 KD5 and R12; the door STLs are history) **Piano-hinge CF rod (×2, independent)** — verify 3 mm CF rod passes through
        each door's own 4 knuckle bores (3.15 mm bore) — port and stbd are now two
        separate pins/rods, not one shared centerline pin; test in printed prototype
        before final assembly.
        - **Geometry cross-check DONE 2026-06-29 (RE-VERIFIED 2026-09-21 after the
            hinge-coordinate correction below):** each door's 4 knuckle bores (Ø3.15)
            and the two Rev R1c shell-side retention-block bores (Ø3.3,
            `cargo_hinge_retention.stl`) are coaxial on the door's rod axis (port
            X=−117.53/Z=3.00, stbd X=−222.68/Z=3.49 — was X=−117.6/Z=5.11,
            X=−222.5/Z=5.22 before the 2026-09-21 re-merge, `docs/CARGO_DOOR_LATCH_SPEC.md`
            §7a), rod span Y +2..+108. Printed-prototype insertion test still required
            (physical).
    - [x] **Sync `cargo_sect_shell24.scad` hinge-pin blocks to the Rev R1b hinge lines.**
        **DONE 2026-06-29 (Rev R1c).**  The legacy `hinge_pin_block()` /
        `HINGE_Y`/`HINGE_Z` parameters describe a single shared hinge along the legacy
        part-local LATERAL axis in the pre-bake frame (Y = vertical, Z = lateral) —
        backwards from the Rev R1b design (two independent piano hinges pinned at the
        outboard belly edges, axes along hull Y).  Reframing that one module inside the
        legacy SCAD (whose `door_bay_cut`/servo/latch modules are still legacy-frame and
        interdependent) would leave the SCAD internally inconsistent, and the published
        cargo shell is now Blender-canonical (§1.1.1.0a), so the correct realization is a
        new self-contained hull-frame generator:
        **`airframe/stls/fuselage/cargo/generate_cargo_hinge_retention.py` (Rev R1c) →
        `cargo_hinge_retention.stl`** (4 blocks, 2 per door; to be boolean-unioned into
        the Blender cargo shell during the §1.1.1.0a interior-feature merge).  Verified
        against the baked door STLs: bore axes coincide with the door rod axes (port
        X=−117.6/Z=5.11, stbd X=−222.5/Z=5.22; bore Ø3.3 on rod span Y +2..+108), all 4
        blocks watertight, each bonds to intact belly skin outside the bay aperture
        (600–800 shell verts inside each block envelope), and all clear the Y 2..108
        aperture.  Legacy `hinge_pin_block()` marked **SUPERSEDED** in
        `cargo_sect_shell24.scad` (module header + A5 call site) but retained so the
        legacy SCAD still renders until the door-bay subsystem is reframed.  Added to
        `serenity_assembly.py` (identity placement, hull frame) and `PROJECT_INDEX.md`.
        flake8-clean.
- [x] **Consolidate duplicate cargo shell copies.** **DONE 2026-06-29.**  The
    `fuselage/`-level copy no longer exists on disk; a single canonical copy remains at
    `fuselage/cargo/cargo_sect_shell24_2mm_repaired.stl` (the `s_` prefix was dropped
    project-wide — see CLAUDE.md "File-naming").  It is baked (header marker
    `SerenityUAV HULL-FRAME R1 Cargo_Shell` present; extents X −267.0..−72.7,
    Y −71.5..132.0, Z 0..163.2 mm, matching the CLAUDE.md table).  All active references
    (`serenity_assembly.py`, `tools/bake_hull_frame.py`, `serenity_render_views.py`,
    `bom_revR.csv`) use the `fuselage/cargo/` path; the stale `s_cargo…` reference in
    `serenity_assembly.py` was corrected.  **MESH-01 RESOLVED 2026-07-27:** the canonical
    cargo copy is now a watertight single body (0 boundary / 0 non-manifold edges, volume
    298 576 mm³ unchanged), fixed by the weld+clean finalization added to
    `merge_cargo_interior.py` (`--repair-only` reloads the float32-exported STL, welds the
    boolean-seam duplicate vertices, drops the zero-area slivers, keeps the largest body,
    re-stamps the marker).  All 59 STLs pass `tools/validate_stls.py`.
- [ ] **Hull-frame placements for VERIFY parts** (assembly-load blocker resolved; visual
    fit-validation remains). Cargo mounts (8), pylons, EDF sleeves,
    nozzles/gears, battery tray, belly panel, tip caps, dorsal antenna fin, landing
    legs/feet remain part-local; validate each in FreeCAD against the baked hull and
    either bake or record explicit placements in `serenity_assembly.py`.
    - **2026-06-29 — assembly now regenerates cleanly (was broken/stale since Jun 11).**
        Fixed a latent FreeCAD-1.0 bug in `transform_mesh()`: `obj.Mesh` returns an
        immutable reference, so the in-place `.transform()` raised "This object is
        immutable" and aborted every save (the first `transform_mesh` call hit it).
        Changed to copy → transform → reassign.  This unblocked the VERIFY-tier
        placements: battery tray, belly panel, and all nacelle-internal components
        (gears/sleeves/nozzle, §1.1.3.3) now apply their `transform_mesh()` placements,
        and `airframe/Serenity-Assembled.FCStd` rebuilds with 0 WARN/MISSING/error.
    - Also resolved all missing-STL refs that were WARN-skipping: stale `s_`-prefixed
        primary-shell/wing/cargo paths corrected; generated the two missing VERIFY STLs
        (battery_tray, belly_panel) and `nacelles/nacelle_servo_bracket.stl`; corrected
        the landing-gear feet/legs paths to the `landing-gear/` subdir (flagged RETIRED —
        Rev R5 wire-brace supersedes; hull placement is §1.1.4).
    - **2026-08-23 — the cargo-bay envelope is now MEASURED, and placing the eight
        cargo accessories is BLOCKED by a design conflict, not by missing data.**
        New tool `tools/cargo_bay_envelope.py` measures the usable interior directly
        from the published shell (per-station free X and Z spans, floor taken as the
        crown of the *closed* clamshell doors, hull Z **+8.72**).  Two results:

        1. **Usable envelope, hull frame.** Through the bay (Y +14…+116) the interior
            is roughly **X −240…−100 (140 mm wide)** narrowing to ~123 mm at the aft
            rim, **Z +10 up to +150…+161**.  The 140 mm lateral limit is set by the
            interior wing-spar bosses and nacelle-servo pads at `PORT_INB` = −100 and
            `STBD_INB` = −240, not by the skin — the skin is 170 mm apart there.  Any
            accessory wider than 140 mm cannot sit at the spar station at all.
        2. **The bay is crossed by the wing spar**, so the cradle and winch cannot be
            placed until that is resolved — logged as **CARGO-01** in
            `airframe/fuselage-mid/WBS.md` §1.1.1.2 with the measured clearances.
            `cargo_cradle_autolatch` (110 × 80 × 72 mm), `cargo_winch_motor_mount`
            and `cargo_winch_spool` all depend on the outcome, because CARGO-01's
            candidate resolutions change the bay's clear volume.  The five remaining
            accessories (FPV bezel, GPS ring, DRV8833 tray, two servo brackets) are
            roof/wall-mounted, do not depend on CARGO-01, and are the ones to place
            once it is settled.

        Method note for whoever picks this up: a closed cavity solid does **not**
        work here.  The bay is open at the belly aperture and at both mating rims, so
        `outer − shell` returns a single region spanning the inside and the outside of
        the ship; plugging the apertures one at a time does not converge, because the
        spar bore, both wing mortises, the ring pockets and the four landing-gear bay
        apertures are all through-holes as well.  Section-and-probe, as the tool does
        it, is the approach that works.  Second trap: `trimesh` `Path3D.to_2D()`
        returns the **2-D → 3-D** matrix; applying its inverse yields zero-area
        polygons that read as "this shell has no cavity" rather than as an error.

    - **REMAINING (FreeCAD-manual, user step per CLAUDE.md):** visual fit-validation of
        the part-local items still placed by estimate (cargo mounts ×8, pylons, tip caps,
        dorsal antenna fin, battery tray/belly panel transforms) against the baked hull,
        then bake or commit final placements.  The assembly loading cleanly is the
        prerequisite that was blocking this; **CARGO-01 is now the second prerequisite
        for the cargo-bay subset.**
- [x] **Generate `battery_tray.stl` and `belly_panel.stl`** from their SCAD sources —
    **DONE 2026-06-29.**  Rendered from `airframe/openscad/fuselage/battery_tray.scad`
    and `belly_panel.scad` to `airframe/stls/fuselage/`.  Both watertight, single body
    (battery_tray 252 facets, local 154×47×62 mm; belly_panel 548 facets, 160×3.5×65 mm).
    Part-local / VERIFY-tier (NOT in `bake_hull_frame.py` COMPONENTS); placed via
    `transform_mesh()` in `serenity_assembly.py` — the two WARNs are now gone and the
    assembly regenerates cleanly (see VERIFY-parts item below).
- [x] **Archive deprecated FreeCAD prototypes** — **DONE 2026-06-29.**  `assembly1.py`,
    `Serenity-Assemble.py`, `Serenity-Subsystem-Assembly.py`,
    `serenity_subsystem_assembler.py`, and `serenity_fuselage_asm4.py` (the last from
    `airframe/freecad/assembly/`) `git mv`-ed to `airframe/archive/FreeCAD-scripts/`
    (history preserved).  No active references remained.  `PROJECT_INDEX.md` entries
    removed; `ARCHIVE_INDEX.md` section "airframe/archive/FreeCAD-scripts/" added.
    The canonical `SerenityAssembly.FCStd` was left in place in `airframe/freecad/assembly/`.

- [x] **OD-25 — Owner: adopt the SLS minimum-wall rule?** (2026-11-11) **DECIDED 2026-11-11: option A**,
    adopted into `AGENTS.md` §7 (2.0 mm where category or orientation is not stated). Text below is the
    original brief; the current table is `docs/SLS_MIN_WALL_THICKNESS.md`.
    The 0.079 in (2.0 mm) `AGENTS.md` §7 wall came from FDM CF-PETG. `docs/SLS_MIN_WALL_THICKNESS.md`
    (tool `tools/sls_min_wall.py`) re-derives it for DuraForm PA CF in six cases (load-bearing /
    non-load-bearing x foam-backed / free-standing / lattice-supported), any orientation vs XY fixed.
    Headlines: non-load-bearing foam-backed 0.051 in (1.3 mm), lattice-supported 0.039 in (1.0 mm,
    the SLS process floor, REF-MFG-001 p. 15), free-standing 1.0-2.6 mm by span; load-bearing
    free-standing 0.098 in (2.5 mm) any orientation or 0.077 in (2.0 mm) XY fixed (stiffness parity
    with the old CF-PETG basis). Foam crush and face wrinkling make 2 lb/ft³ foam a poor stabilizer
    for load-bearing skins. Recommendation A (adopt, with orientation on the drawing). The §7 text is
    the owner's to change. Unverified: PA CF Z data, foam datasheet, handling load, textbook cites.
- [x] **MS-SLS-PACF — Owner: approve the PA CF material specification** (2026-11-11) **APPROVED by the
    owner 2026-11-11 (issue B).** Open follow-ups stay in the spec's §9 (coupon plan, bureau minimum
    wall SLS-WALL-FLOOR, foam data, elevated-temperature and fatigue data, catalogue the ASTM methods).
    `docs/MATSPEC_SLS_PA_CF.md`: brittle design basis (did not yield, 3.8 % elongation), orientation
    on every drawing, 2.25 factor for load-bearing parts, process record per build, witness coupons,
    mass check ±3 %, and an ASTM D638/D790/D953 coupon plan in X/Y/Z that replaces the 0.5 assumed
    Z knockdown. 3D Systems publishes no Z data (3DS-30108A re-read 2026-11-11).
    **2026-11-11 update:** proxy build-axis factors adopted in `tools/sls_materials.py` from
    `reports/SLS Z axis strength.md` (ALM PA 603-CF ASTM D638, Protolabs UK ISO 527): Z strength
    0.44, Z modulus 0.35, Z elongation 0.58; in-plane uncontrolled 0.65 / 0.41. ESTIMATE until
    production-machine coupons. Knock-on: `lg_bellcrank_fbd.py` PA CF bearing capacity down 12 %
    (already-failing items still fail; spreader discs +1 mm, +1.5 g per aircraft);
    `gen_head_cell_rail.py` design values change on its next run.
- [ ] **SLS-WALL-FLOOR — The 1.0 mm "SLS process floor" was a mis-citation**
    REF-MFG-001 p. 15's ">1mm" is the wall of a pressure-tight SLS tank, not a minimum wall.
    `tools/sls_min_wall.py` now uses an interim 1.5 mm floor for the 33 % carbon-filled powder;
    `tools/sls_dfm_audit.py` (MIN_WALL_MM 1.0) still cites p. 15. Get the bureau's minimum wall for
    DuraForm PA CF, then fix the audit constant and its citation.
- [ ] **SLS-WALL-STIFF — 2.0 mm SLS load-bearing skins, unfixed orientation**
    Finding from OD-25: a 2.0 mm PA CF skin whose print orientation is not fixed has about 37 % of
    the bending stiffness (E t³, Z modulus factor 0.35 from 33 % CF-PA12 proxy data; 52 % under the
    old 0.5 assumption) of the 2.0 mm CF-PETG skin the existing hull, collar and pod analyses
    assumed. Review each load-bearing SLS shell: fix its orientation on the drawing, thicken it
    toward 2.8 mm, add ribs/lattice, or obtain Z-axis coupon data.


## §1.1.5 — Non-Printable Component Placeholders
*(root `WBS.md` §1.1.5)*


Dimensionally-accurate bounding-geometry STL placeholder files for all non-printable
Rev S BOM components, for use in FreeCAD exploded-view and build-guide assembly.

**Generator:** `airframe/placeholders/generate_placeholders.py`
(pure Python, no external dependencies; run with `python3 generate_placeholders.py`)

**FreeCAD catalog script:** `airframe/FreeCAD-scripts/serenity_placeholders_assembly.py`
(loads all 76 placeholder STLs into a grid-layout catalog document;
run with `freecadcmd airframe/FreeCAD-scripts/serenity_placeholders_assembly.py`)

**Output:** `airframe/Serenity-Placeholders.FCStd` (76 components, 8-column grid)

**Placeholder coverage (76 STLs, 6056 triangles total):**

| Category | Count | Files |
|---|---|---|
| Propulsion (EDFs, ESCs) | 4 | `airframe/placeholders/propulsion/` |
| Servos (DS3218MG, SG90) | 2 | `airframe/placeholders/servos/` |
| Bearings (MF104ZZ, MR63ZZ, 6804) | 3 | `airframe/placeholders/bearings/` |
| Structural CF (rods, tube, bar, plate, PTFE) | 6 | `airframe/placeholders/structural/` |
| Avionics PCBs (PB2-I, Pilot/B-2, Commo, Flight Engineer, microSD) | 6 | `airframe/placeholders/avionics/` |
| Power (LiPos, fuses, shunt) | 7 | `airframe/placeholders/power/` |
| Cargo (STS3215, LC-ADC, DRV8833, Dyneema) | 4 | `airframe/placeholders/cargo/` — N20 placeholder retired, STS3215 placeholder pending envelope |
| Gears M=1.0 (sector, pinion, bevel, housing) | 4 | `airframe/placeholders/gears/` |
| Hardware (pins, inserts, screws, straps, wire ring) | 6 | `airframe/placeholders/hardware/` |
| Lighting (WS2812C SMD nav LED) | 1 | `airframe/placeholders/lighting/` |
| Wiring (conduit, harnesses, antenna wire, posts) | 6 | `airframe/placeholders/wiring/` |
| GCS / Skipper (enclosure, BECs, antennas, tripod, encoders) | 15 | `airframe/placeholders/gcs/` |
| Foam fill + interior voids (head/cargo/middle/rear fill; avbay, cargo bay, wiring trunk, power bus, ventilation, pylon pockets; Faraday cage pockets + vent duct spurs) | 13 | `airframe/placeholders/foam/` |
| EMC / Faraday shielding (cage, gasket, fan, EMI vent, bond strap, feed-through panel, ferrite; Skipper fan + gasket) | 9 (×2 STL files share gen_far_fan_40) | `airframe/placeholders/faraday/` |

**Completed (2026-06-12):**
- [x] **Generate all 65 component placeholder STLs** — `generate_placeholders.py` created;
    all files verified `OK`. STL header marker: `SerenityUAV PLACEHOLDER R1`. *(done 2026-06-12)*
- [x] **FreeCAD catalog assembly script** — `serenity_placeholders_assembly.py` created;
    component grid layout; run with `freecadcmd`. *(done 2026-06-12)*
- [x] **Faraday shielding hardware** — 9 new generators; 11 new STL files in `airframe/placeholders/faraday/`:
    FAR-CAGE-AV (cage), FAR-GASKET-AV, FAR-FAN-40, FAR-EMI-VENT-40, FAR-BOND-STRAP,
    FAR-FT-PANEL, FAR-FERRITE-4MM; SKIPPER-FAR-FAN, SKIPPER-FAR-GASKET (GCS).
    BOM entries added to `current-specification/bom_revR.csv`.
    **⚠ MASS NOTICE: Faraday aircraft system now 364 g (0.80 lbm) after
    ferrite reduction to 4/cage and 1 bond strap/cage. Full Rev R1 weight
    reduction pass (former Phase 11 deferrals, wiring gauge, PCB consolidation,
    head infill, CF plates) brings cumulative T/W to ~1.19 without battery
    swap; T/W ~1.25 with BATT-6S-2800. See §1.1.5 mass budget.**
    *(done 2026-06-13)*
- [x] **Faraday cage foam voids** — VOID-FAR-CAGE (76×56×88 mm cage pocket) and
    VOID-FAR-FAN-SPUR (44×44×50 mm vent duct spur) added to `airframe/placeholders/foam/`.
    Use ×4 and ×8 copies respectively in FreeCAD to plan all 4 bays. *(done 2026-06-13)*
- [x] **Foam-fill and void visualization STLs** — 11 new STLs in `airframe/placeholders/foam/`:
    4× FOAM-FILL-\* (head/cargo/middle/rear hull sections) and 7× VOID-\* (avionics bays,
    cargo bay, wiring trunk, power bus, ventilation intake/exhaust, nacelle pylon pockets).
    Total 76 components, 6056 triangles. Use tan/ochre for FOAM-FILL, translucent cyan for
    VOID objects in FreeCAD. *(done 2026-06-12)*

**Open sub-tasks:**
- [x] (superseded, closed 2027-01-02, S10: owner decision 2026-10-31, PA12-CF skid frame, `docs/SKID_FAILURE_MODE_STUDY.md` §8) **Rear skid reinforcement — SCAD update (TWO files)**
    The skids are the aft extensions of the middle-section horseshoe ring; the
    middle/rear section cut was made purely for printability and carries no load.
    The CF rod must therefore span BOTH sections continuously to reinforce the
    full skid bending span and to tie the print joint together.
    Changes required:
    - `s_middle_canonical_shell24.scad`: add 4.2 mm bore channel along each
        horseshoe-bent-aft skid arm from the horseshoe origin to the aft face
        (middle/rear joint face at hull Y ≈ +203 mm).
    - `s_rear_neck_intake_shell24.scad`: add matching coaxial 4.2 mm bore
        channel through the skid extension from the joint face to the skid tip.
    - Channels must be coaxially aligned across the joint face to accept a
        single continuous rod. Nominal channel axis = hull Z-face centroid of
        each skid cross-section.
    - Rod: 4 mm OD solid CF from CF-ROD-4MM stock, ~250 mm per skid × 2
        skids = ~500 mm total; insert from aft, epoxy (West System 105/206).
    - Rod serves triple purpose: skid bending stiffness, middle/rear joint
        tie-together, assembly alignment pin.
    - Re-slice both parts after SCAD update; update masses in BOM.
    **BLOCKS first taxi/landing test.**
- [ ] **Run FreeCAD catalog** — execute `serenity_placeholders_assembly.py` once
    FreeCAD is available to verify grid layout and produce
    `airframe/Serenity-Placeholders.FCStd`. Commit the FCStd to the repository.
- [ ] **Hull-frame placement pass** — for the full-build exploded view (§1.1.4 task),
    derive the hull-frame position and orientation of each placeholder (e.g., EDF
    inside nacelle bore, battery tray in cargo section, avionics PCBs in bays)
    and add `place_mesh()` calls to `serenity_placeholders_assembly.py`.
- [ ] **Add Phase-11 (deferred) items to catalog** — regenerate placeholders for the
    Rev R1 rear-EDF redesign: `EDF_55mm_6S_deferred.stl`, `ESC_50A_6S_BLHeli32_deferred.stl`,
    `rear_nozzle_canonical_deferred.stl`, and `rcs_thruster_x4_deferred.stl`; confirm they
    appear in the `deferred/aft-edf/` sub-assembly once that phase resumes. (Old 120mm/80A
    placeholders are superseded.)
- [ ] **Mesh watertightness audit** — run `python tools/validate_stls.py` across
    `airframe/placeholders/**/*.stl` after first CI run; resolve any non-manifold
    findings (complex compound meshes: piano-wire torus ring, RF splitter ports, etc.).
    **Known finding:** `Foam_fill_middle_horseshoe_173x69x161mm.stl` has coplanar
    T-junction faces at Z=121 mm between left/right pillar tops and the arch bottom
    (all three pieces share a common plane but are separate box meshes joined via `_cat()`).
    Acceptable for visualisation; fix by replacing with a proper extruded U-shape when
    trimesh/CSG support is available.
- [ ] **FAR-FT-PANEL PCB design** — design the EMI-filtered feed-through panel
    KiCad schematic + layout (55×35 mm, LP π-filter + TVS on CAN FD ×2,
    RS-485, Ethernet RJ45, power JST-GH 2P). Run DRC; generate gerbers; add
    to `avionics/kicad/`. **BLOCKS Faraday cage final assembly.**
- [x] **Faraday mass budget review** — Faraday aircraft system 364 g (0.80 lbm)
    after Rev R1 ferrite (4/cage) + strap (1/cage) reduction. Full weight
    reduction pass (2026-06-13) brings estimated T/W to ~1.19; BATT-6S-2800
    swap yields ~1.25 — above the 1.2 minimum. *(resolved 2026-06-13)*
- [ ] **Link placeholders to BOM entries** — add `Placeholder_STL` field to
    `docs/bom_revR.json` for each non-printable row pointing to its STL path.

---


## Procurement — §2.1, §2.2, §2.3, §2.6 (BOM tables)
*(root `TODO.md` §2.1-§2.3, §2.6)*


| Item | Qty | Notes |
|------|-----|-------|
| PETG filament | ~1,200 g | Access panels, nozzle parts, cargo gondola — **TODO: recompute split, hull sections moved to CF-PETG row below per CLAUDE.md Fabrication Standards** |
| CF-PETG filament | ~500 g | Hull sections (head, middle, cargo, rear neck, wings), nacelle pods, tilt brackets, pylon, intake frame — hardened-steel nozzle required |
| TPU 95A filament | ~200 g | Landing skid feet — direct-drive extruder required |
| CF flat bar 6×3mm | ~700 mm | Keel 620 mm + 80 mm ring frame offcuts |
| CF tube 12mm OD / 1.5mm wall | ~850 mm | Wing spars 2×380 mm + 90 mm scrap |
| CF solid rod 4mm OD | ~300 mm | Pivot rods (2× nacelle) per pivot housing drawing |
| CF plate 2mm | 250×150 mm | Ring frames (5 stations per drawing) |



| Item | Qty | Notes |
|------|-----|-------|
| West System 105/206 epoxy | 1 kit | Keel + spar bonding; structural joints |
| 5-minute epoxy syringe 25mL | 3× | Access frames, sensor mounts |
| X-30 PU foam 2-part | ~600 mL | 2 lb/ft³, 4× expansion, 2-min pot life |
| EPS blue foam board 25mm | 500×250 mm | Void formers A–E; Owens Corning Foamular 150 |
| Johnson's Paste Wax | 1 tin | Void former release agent (2 coats) |
| 3M 4016 closed-cell gasket tape | 1 roll | Access panel frame lips |
| Harness lacing tape and adhesive clips | as needed | Replace the PTFE conduits (owner, 2026-12-27; part open, WBS HARN-LACE) |
| M2.5 nylon hex standoff 6mm | 16× | TACCO floor mounts (4 per bay × 4 bays) |
| M2.5 nylon hex standoff 20mm | 16× | Pilot inter-cape spacing |
| M2.5 × 8mm SS button screws | 64× | Standoff attachment + panel B/E fasteners |
| M3 heat-set threaded inserts | 4× | Cargo gondola belly hard points |
| N42 neodymium disc magnet 6×2mm | 8× | Panel D (4 in frame + 4 in lid) |
| SMA panel-mount bulkhead | 3× | SiK 915MHz (belly) + LoRa 915MHz (belly) + Wi-Fi (dorsal fwd) |
| 0.3mm stainless wire or 22AWG enamelled Cu | ~500 mm | 49 MHz (Part 15 §15.235) top wire |
| Ceramic bead insulator 3mm ID | 1× | Aft end of 49MHz wire (insulated/open end) |



| Item | Qty | Approx. Cost | Notes |
|------|-----|-------------|-------|
| 50mm EDF @ 6S (budget tier) | 4× | ~$25–40ea | 2 per nacelle, tandem; verify OD fits 55–56mm ID bore |
| 40A 6S BLHeli32 BDSHOT ESC | 4× | ~$18–25ea | 1 per nacelle EDF |
| QX-Motor 64 mm EDF, QF2822 2300 KV | 1× | — | Tail pusher, first build (plan 002, TEDF-11); same part as the nacelle EDFs; flight-critical in hover |
| Open-Secure-ESC OSESC-NAC | 1× | — | Tail EDF controller, forward in the cargo duct (OSESC-TAIL-1) |
| Digital tilt servo ≥25 kg·cm @ 6V, metal gear | 2× | ~$20–30ea | Nacelle tilt; prefer 30+ kg·cm |
| SG90 micro servo | 2× | ~$3ea | Nacelle nozzle ×2 (redundant) |
| RCS valve actuator | 4× | — | First build (2026-11-16); concept (sliding shutter, hinged plate flap, or servos aft) decided at G1; hosted by the `GW-RCS` gateway (`docs/CARGO_DOOR_GATEWAY_SPEC.md` §9), not FC2 PWM |
| MF104ZZ flanged bearing 4×10×4mm | 4× | ~$8 total | 2 per nacelle pivot |
| 4mm OD CF rod (pivot) | 2× cut lengths | — | From 2.3 CF stock above |
| Steel pushrod 2mm OD × ~60mm | 2× | ~$3 total | Longitudinal nozzle shaft per nacelle |
| Steel pushrod 2mm, Z-bend ends | 2× | ~$4 total | Tilt servo pushrod |
| M2 clevis links | 4× | ~$3 total | Servo-to-pushrod |
| 3mm×18mm SS dowel pins (PIN-3X18) | 16× | ~$10 total | 8 per nacelle; Rev S nozzle flap tangential hinges |
| 2mm×4mm SS dowel pins (PIN-2X4) | 16× | ~$6 total | 8 per nacelle; Rev S flap cam followers (replace the retired piano-wire link ring) |
| WS2812C-2020 addressable LED | 6× | ~$6 total | Nav lights |
| XT90 PDB, 4× XT30 outputs | 1× | ~$12 | Power distribution |
| XT90 battery pigtail | 1× | ~$5 | Battery lead |
| 5V 5A switching BEC | 1× | ~$8 | Avionics power rail |
| 14AWG silicone wire | 1 m | ~$6 | Main bus |
| 16AWG silicone wire | 0.5 m | ~$4 | ESC signal + fuselage taps |
| 6S 4000mAh LiPo battery | 1× | ~$55–70 | Phase 6 first flight |



| Item | Qty | Approx. Cost | Notes |
|------|-----|-------------|-------|
| STS3215 serial-bus servo | 1× | ~$25 | Winch drive (supersedes N20 DC motor) |
| SG90 servo | 0 | — | Retired: door servos 2026-12-19 (fused doors), payload-release servo 2026-12-27 (owner; the winch releases the load by paying its line off the spool) |
| Dyneema SK75 0.5mm braid | 2 m | ~$4 | Winch line |
| Closed-cell foam gasket tape | — | — | Gondola-to-hull perimeter seal |

---

