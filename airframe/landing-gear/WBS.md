# Serenity UAV — Airframe Landing Gear (Rev R6 Canonical Articulated Leg) Work Breakdown Structure (Detail)

**Author:** Steve Griffing, PE(CSE), CISSP-ISSEP, CPP
**AI note:** Rev R6 redesign authored by Claude (model: Claude Fable 5,
Anthropic) under the author's direction, 2026-07-21; extended for the
1.5in/3.0in leg-length variant split 2026-07-23, per `AGENTS.md`.
**License:** CC BY-SA 4.0 — creativecommons.org/licenses/by-sa/4.0 (SPDX-License-Identifier: CC-BY-SA-4.0)
**Current design revision:** Rev U (2026-11-03, see `docs/WBS.md` §6.5 for changelog).
Component design generation: **R6** (2026-07-21; variant split 2026-07-23) — "R6" is this
leg design's own permanent name (like a PCB's "Rev S1"), not a pointer to the project-wide
letter; landing gear carries forward into Rev T unchanged, per root `AGENTS.md` §8.

> **Detail-holder for the root WBS.** The repository-root [`TODO.md`](../../TODO.md)
> is a compact index — headings, subheadings, and short (<=70-char) checkbox items
> only, per root `AGENTS.md`. This file carries the full task detail for the WBS
> branches the root indexes below. Close an item here first, then check it off in
> the root index as a commit prerequisite (root `AGENTS.md` "Revisions and Version
> Control").

*"We're still flying. That's not nothing. — Skipper"*

---

## §1.1.4 — Landing Gear

*(root `WBS.md` §1.1.4)*

**Canonical leg model (Rev R6, 2026-07-21): articulated hip-pivot leg, spring +
ductile bowed wires retained.** Every prior revision (R1–R5) descended from the
misubisu Thingiverse single-blade leg, which does not resemble the canonical
Serenity gear. Rev R6 rebuilds the leg to the canonical articulated form —
cylinder-cluster thigh (~53°), disc knee and ankle joints, slotted shin, tri-pad
arrowhead foot — and mounts it in the **four canonical bay stations** measured
from the QMx blueprints ventral view (fore feet 39.2% / aft feet 63.9% of hull
length, ~1.45× hull half-width off centerline; REF-CAD-003 Sheet 5, cross-checked
against the Nick Henning renders, REF-CAD-002).

**The Rev R5 energy mechanism is kept intact:** 2 **spring** bowed wires
(elastic, recoverable) + 2 **ductile** bowed wires (plastic, sacrificial fuse)
per corner, each a straight wire with one shallow mid-span bow that deepens
under chord compression. What changed is the load path: the one-piece printed
leg frame pivots about an M3 stainless **hip pin** in a hull-flank bay, and the
wires span the hip at a 6 mm bellcrank radius — a lever (**80:6 in BOTH
variants** since the 2026-08-09 hip recess + canonical-foot-spread correction)
that converts millimetre wire strokes into tens of millimetres of hull settle.
Peak deceleration falls from the R5 rigid-post ~1,000 g to **39.7 g**
(tail-down, 4 ft adopted schedule; 79.4 g level) — **the same in both variants**,
which reuse the same wire hardware, the same bay and the same foot. Longer legs
do **not** raise the bay-bolt bending moment: `M = 2·P·r` has no `R_h` term.
*(The 52/104 vs 81/162 g split this paragraph used to quote was correct before
2026-08-09 and wrong after it — corrected 2026-09-06.)*

**Ground-clearance requirement corrected (2026-07-23):** ground clearance is
an **aircraft-safety spec** (avoid a belly/tail strike, keep the hull clear of
ground debris through the absorption stroke) — it is **not** sized to pass a
cargo box underneath the parked aircraft (the aircraft lands *over* a
ground-staged box with the cargo doors open and winches it in). This replaces
the ≥76 mm (3.0 in) payload-mission requirement carried since Rev R1.
*(Status 2026-11-16: the cargo doors are fused shut and cargo is carried on an external sling
through a belly fairlead under the tilt pivot, `airframe/fuselage-mid/WBS.md` §1.1.1.4.0. The
clearance basis above, aircraft safety rather than payload pass-through, is unchanged.)*

**Minimum safe length derived, and the variant decided (2026-09-06).** Retiring
the cargo driver was right; the driver that replaced it is harder and was not
anticipated. The nacelles tilt to **vertical for every takeoff and landing**, and
in that attitude the nozzle stack hangs 47.0 mm below the belly datum. Clearing
it *through a real landing* — touchdown roll, the absorption stroke, a reserve
against further `PIVOT_Z` movement, and build tolerance — puts the minimum at
**65.5–78.4 mm** depending on flap length and the attitude case. The decisive
geometry is that each nozzle sits **~73 mm outboard of its own foot line**, so
roll costs 1.30 mm per degree (pitch and a four-feet-planted slope cost nothing).

- **3.0 in (80 mm) is the FLIGHT ARTICLE.**
- **1.5 in (38.1 mm) is a NON-FLIGHT variant** — below the minimum by 27–40 mm
  in every case, and unrescuable by flap trim, stator compression or ballast.

Derivation and gate: `docs/LANDING_GEAR_ANALYSIS.md` §4.8 and
`tools/landing_gear_ground_clearance.py`. Trade of the alternatives:
`docs/plans/2026-09-06-001-fix-minimum-safe-landing-gear-leg-length-plan.md`.
Both variants share one bay/foot/wire BOM. An extension-stop cross-pin (both
variants) carries the hanging/in-flight rotation; landing loads never touch it.

**Load-share correction:** the build CG (hull-frame Y +111.5 mm) sits at 86% of
the canonical wheelbase — the **aft leg pair carries ~86% of static load** and
drives wire sizing (R5's even ¼-split was optimistic). Canon agrees: the ship
also deploys a "Cargo Bay Landing Pad" (Sheet 5); our middle-section rear skids
are that backstop (~12° tip-back margin).

**Drop-test decision (LG-17, open):** requirement stays 6 ft baseline with a
4 ft reduction under consideration. Both schedules share every printed part and
wire length — **only the ductile wire stock diameter differs**: Ø4.36 mm
(6 ft schedule) vs Ø3.81 mm (4 ft schedule); the 6 ft schedule tested at 4 ft
shows a 1.5× margin. This decision is orthogonal to the leg-length variant
choice — both apply to either leg. Full matrix: `docs/LANDING_GEAR_ANALYSIS.md`
§4.4/§4.7.

**Sources:** analysis `docs/LANDING_GEAR_ANALYSIS.md` (Rev R6); all numbers
generated by `tools/landing_gear_r6_sizing.py`; geometry
`airframe/openscad/fuselage/canonical_leg_r6_3_0in.scad` (THE FLIGHT ARTICLE,
adopted 2026-09-06 — `docs/LANDING_GEAR_ANALYSIS.md` §4.8) and
`canonical_leg_r6_1_5in.scad` (RETIRED to bench/ground-handling use); STLs (all watertight)
`airframe/stls/fuselage/landing-gear/lg_r6_1_5in_*.stl`, `lg_r6_3_0in_*.stl`,
and `lg_r6_common_*.stl` for the bay/foot/wire parts that are bit-identical
between variants, incl. `lg_r6_3_0in_hull_legs.stl` (4 corners in hull frame,
**consumed by `serenity_assembly.py` as the flight article since 2026-09-06** —
supersedes the 2026-07-23 default noted below; `lg_r6_1_5in_hull_legs.stl` is
RETIRED to bench/handling use) and the `_hull_stance.stl` review views
(ground plane + cargo-belly ghost).

**Mass accounting (open, LG-18):** system ≈436 g = 14% AUW (1.5in, RETIRED variant:
leg frames 144 g + bays 128 g + feet 38.5 g + wires 91 g + hardware ~34 g) or
≈503 g = 16% AUW (3.0in: leg frames 211 g, rest identical) vs ≈230 g for R5 —
+163 g / +273 g growth respectively. Mass-reduction pass targeted to ≤350 g
(3.0in) / ≤300 g (1.5in); wire Ø re-checked at LG-15 against as-weighed AUW.

**Superseded prior assessments (retained for history only):** Rev R1
(2026-06-14, single-blade slab leg; 31 mm clearance failure — the clearance
*requirement itself* was later corrected 2026-07-23, see above). Rev R1.4
(corner V-brace, retired §1.1.4.5). Rev R2 (Strong-Leg, invalidated). Rev R3
(spring-steel leaf). Rev R4 (closed-ring wire fuse). Rev R5 (2026-06-20,
vertical post + 4-wire brace — geometry retired 2026-07-21; its wire mechanism,
2-hinge bow model, and material stresses carry forward into R6; its LG-06 bench
protocol was defective — full-AUW 1.5 ft on one leg = 14 J would fire the
ductile fuses — corrected in R6 LG-06 below). R5 SCAD `wire_brace_leg.scad` and
tool `tools/build_landing_gear_views.py` retired in place with notes; R5 demo
STLs and ALL Thingiverse-derived leg/feet STLs (`leg_1..4_`, `legs_`,
`strong-leg`, `foot_1..4_`, `feet_x_4_scaled24`) moved to
`archives/airframe-archives/archive/stls/fuselage/landing-gear/`
(`ARCHIVE_INDEX.md`). The original undifferentiated Rev R6
`canonical_leg_r6.scad` (2026-07-21, byte-identical to the 3.0in variant) was
itself retired 2026-07-23 when the variant split was made explicit; archived
to `archives/airframe-archives/archive/openscad/fuselage/`.

**Corner stations (hull frame; feet within 5 mm of exact canonical stations;
one common leg part per variant, hip Z +38 identical both variants; ground Z
−80 [3.0in] or −38 [1.5in], relative to belly Z=0):**

| Corner | Hip X, Y, Z | Swing az | Foot X, Y |
| --- | --- | --- | --- |
| fore-port | −90.0, −7.0, +38 | −22.4° | −30.4, −31.8 |
| fore-stbd | −249.8, −7.0, +38 | −157.6° | −309.4, −31.8 |
| aft-port | −79.0, +107.0, +38 | +28.0° | −21.6, +137.5 |
| aft-stbd | −260.8, +107.0, +38 | +152.0° | −318.2, +137.5 |

Stance: track 288 mm (11.3 in) × wheelbase ≈170 mm (6.7 in), both variants; CG
centroid X ✓ symmetric; Z-leveling rule at bake (LG-10): align all 4 feet to
the lowest.

##### 1.1.4.1 *Leg Modeling and Bake*

- [x] **LG-12 (closed 2026-07-21, superseded + delivered as Rev R6)** — the
    R5 "§4.6 post" was replaced wholesale: one-piece canonical leg frame
    (thigh cluster 2×Ø14 @ 18 ctrs + web, knee/ankle styling discs, slotted
    shin, foot spigot), rendered watertight, print lying on side, 100% infill.

- [x] **Ground clearance (closed 2026-07-21, requirement corrected
    2026-07-23)** — carried as a failure since Rev R1 (31 mm vs ≥76 mm
    required). The ≥76 mm requirement itself was later found to be
    over-specified (it assumed the gear had to clear a cargo box's height
    while parked; the actual ops concept is land-over-and-winch-in, so
    clearance is an aircraft-safety spec only). Rev R6 now offers **1.5 in
    (38.1 mm)** and **3.0 in (80 mm)**. Re-verified at the LG-10 bake.

    **SUPERSEDED IN PART, 2026-09-06 — "both exceed the corrected safety-only
    minimum" was never true against the nozzle.** The safety-only minimum was
    computed against a belly/tail strike; nobody computed it against the
    *nacelle nozzle stack*, which hangs 47.0 mm below the belly datum whenever
    the nacelles are vertical — i.e. on every takeoff and landing. Derived
    minimum is **65.5–78.4 mm**; the 1.5 in leg misses by 27–40 mm. The 3.0 in
    leg is now the flight article. See `docs/LANDING_GEAR_ANALYSIS.md` §4.8 and
    the new item **LG-27** below. This closed item is left closed — the work it
    describes was done — and the corrected requirement is carried forward as its
    own open items rather than by re-opening a two-month-old checkbox.

- [x] **Leg-length variant split (closed 2026-07-23)** — the single
    undifferentiated `canonical_leg_r6.scad` was split into
    `canonical_leg_r6_1_5in.scad` (the default AT THE TIME — RETIRED
    2026-09-06, §4.8 below) and `canonical_leg_r6_3_0in.scad`
    (= the original Rev R6 design point byte-for-byte; **now the flight
    article**, adopted 2026-09-06). Bay,
    foot, and both wire types are geometrically identical between variants
    (confirmed by direct STL volume/bounds comparison) — only the
    `KNEE`/`ANKLE`/`GROUND_Z`/`R_H` leg-frame skeleton constants differ.
    `serenity_assembly.py` consumes `lg_r6_1_5in_hull_legs.stl`. Full
    structural comparison: `docs/LANDING_GEAR_ANALYSIS.md` §4.7.
    **Note (2026-09-06):** `R_H` no longer differs between the variants — the
    2026-08-09 hip recess and canonical-foot-spread correction landed both on
    80 mm, so only `KNEE`/`ANKLE`/`GROUND_Z` differ and the crash dynamics are
    identical. The assembly's variant selection is superseded by **LG-31**,
    itself now CLOSED (2026-09-21, found already resolved) — `serenity_assembly.py`
    wires in `lg_r6_3_0in_hull_legs.stl`, not `lg_r6_1_5in_hull_legs.stl` as the
    line above still says; that line is this item's original, now-historical
    text, left as the closed record.

- [x] **LG-10 Finalize the 4 bay placements — CLOSED 2026-08-17**, all eight
    sub-items done. Substantially re-scoped 2026-08-09 — the original wording
    below is superseded. Measurement showed
    the bay plate never touched the hull (back face floating 14–17 mm outboard,
    `BAY_CANT` sign inverted, 15–42 mm of curvature across the footprint), and
    the mounting face was then identified as the **angled trapezoidal flat of
    the landing-gear opening in the sponson**, not the flank at all
    (`docs/LANDING_GEAR_ANALYSIS.md` §2.4a). Ordered remaining steps:

    - [x] **LG-10.1 — DONE** (branch `legs`). Both flats measured;
        `tools/landing_gear_opening_fit.py` /
        `tools/landing_gear_bay_station_fit.py`. The aft outline that would not
        segment cleanly was resolved — both stations now carry a measured skin
        standoff (fore 12.6, aft 5.4 mm).
    - [x] **LG-10.2 — DONE** (branch `legs`). Hip stations re-derived onto the
        flats and recessed 15 mm along each corner's own swing axis; the live
        `LG_CORNERS` table in `merge_cargo_interior.py` carries them.
    - [x] **LG-10.3 — DONE** (branch `legs`), but NOT as written. Aiming the
        bolts normal to the trapezoidal flat proved unachievable: the bay's
        orientation is fixed by the leg (hip pin axis + canonical foot
        stations) and the panel normal by the sponson, and the two disagree by
        a 21–24° YAW at every corner that no `BAY_CANT` can remove — a cant
        rotates about Y, the residual is about Z. Closing it by yawing the leg
        would move the feet 32 mm off their §2.2 stations. The hull therefore
        carries a printed **seat collar** whose face is normal to the bolt axis
        by construction, and `LG_PANEL_N` is now used only to LOCATE the
        opening, never to orient the mount. `LG_BAY_ENABLED = True`.
    - [x] **LG-10.4 — DONE 2026-08-16.** Hollow/reinforce the sponson for the
        attachment, clearing the wing. The "must clear the wing" clause was
        **not** satisfied when this item was previously treated as done —
        measurement found three real conflicts:
        aft collars intruded **347/349 mm³** into the wing-root mortises across
        their full 20.8 mm height (the root tenon would not have entered); a
        fore collar blocked the spar bore by 0.84 mm; and the fore flange
        rebate thinned the Ø22 spar bearing wall from **4.85 mm to 2.59 mm**
        over ~7 mm of its length.

        Fixed two ways. First, on the hull the wing now always wins:
        `wing_keepout_positives/negatives()` in `merge_cargo_interior.py` trim
        the bay's cuts back from wing material and the bay's collars back from
        wing voids, and `build_negatives`/`build_positives` construct the real
        features from those same helpers so check and part cannot drift.
        Second, and decisively, the **wing spar moved aft to 35 % root chord**
        (Rev S1b — `airframe/wings-nacelles/WBS.md` §1.1.2), which lifts the
        spar boss clear of the bay flange altogether.

        Result: `tools/landing_gear_wing_clearance.py --proud` reports all four
        checks clear and **no proud material at all** — "the rebate shaves the
        whole footprint". Note the spar station is what actually removed the
        conflict; at the old 30 % station the boss fouled the fore flange at
        every setting. Re-verify with that tool after any spar move.

        **STALE as of 2026-08-24 (U5/KTD1), RE-CLOSED 2026-08-25 (LG-25).**
        The "no proud material at all" result above was against the pre-U5
        wing, which had no fwd/aft tie-rod bosses. Adding
        `ROD_FWD_BOSS_OD`/`ROD_AFT_BOSS_OD` (U5, the two-rod wing-root
        couple) reopened proud material at the fore bay corners — tracked,
        not silently re-closed, at **LG-25** below, and closed there by a
        local boss relief (`ROD_FWD_BOSS_OD_RELIEF`). "No proud material at
        all" is accurate again as of that fix.
    - [x] **LG-10.5 — DONE 2026-08-17.** Cargo merge re-run against the
        LG-10.4 wing keep-outs and the Rev S1b spar, and published to
        `cargo_sect_shell24_2mm_repaired.stl`: 908,106 faces, 1 body,
        watertight, 0 boundary / 0 non-manifold edges, 295,931 mm³
        (310.7 g as-printed … 378.8 g solid CF-PETG), `CI_valid=True`.
        `tools/validate_stls.py` passes all 62 STLs and
        `tools/landing_gear_wing_clearance.py --proud` reports all four checks
        clear with no proud material. The earlier note that the shell "is
        currently held in scratch, canonical file untouched" was already stale
        when `HANDOFF.md` repeated it — it had been published on branch `legs`
        (`677d5e0`).

        One pipeline defect surfaced and was fixed here: the re-datum below
        left a **zero-area collinear slit** (a 3-edge boundary loop 0.25 mm
        long) on a nearly-coplanar boolean seam, which failed the CI watertight
        gate. `trimesh.repair.fill_holes` cannot close one — the triangle it
        would add has zero area and is rejected — so
        `merge_cargo_interior.close_zero_area_slits()` now collapses such loops
        instead. It touches only loops flatter than 1 µm off their best-fit
        line, so a real hole still fails loudly rather than being papered over.
    - [x] **LG-10.6 — DONE 2026-08-17, but NOT as written.** The per-station
        hull patch and `BAY_CONFORM` are **retired**, not generated. That
        instrument was specified when the bay was a flat plate surface-mounted
        on the raw, doubly-curved flank; since LG-10.3/LG-10.4 the hull no
        longer offers one. `lg_bay_features()` cuts a flange **rebate** — a
        flat trapezoidal pocket, `BAY_PLATE_T` deep and 12 mm into the skin —
        with a seat collar under it, and it is deep enough to shave the whole
        footprint (`landing_gear_wing_clearance.py --proud`: "none"). The hull
        already presents a flat seat normal to the bolt axis, so cutting the
        printed part to a curve it no longer meets would put the mismatch back
        and split the bay into four unshared geometries for nothing.

        What actually needed fixing was the **datum**, and it was wrong by a
        lot. The hull pocket is placed by `seat_offset()`, measured in the
        plate's own frame; the printed bay was placed by `BAY_STANDOFF` =
        12.6 / 5.4 mm in `canonical_leg_r6_*.scad`, the older figure measured
        along the SS2.4a panel **normal**. The plate's `e_x` is 21–24° off that
        normal (the LG-10.3 yaw), so the two disagreed by **3.5–7.7 mm** —
        every M3 would have clamped across an air gap, and two corners had the
        plate 30–91 mm³ inside the hull. Re-measured in the frame that places
        the part: station datums x0 **−7.69 fore / −3.55 aft**, so
        `BAY_STANDOFF` is now **4.91 fore / 1.85 aft**.

        The datum is taken **once per station**, at the deeper of that
        station's two corners, because the printed bay is one part per station
        and can only seat on one floor. Cost: 1.14 mm of over-relief at
        fore-port (a feeler shim at assembly; aft is 0.02 mm, i.e. identical),
        against a rebate that already cuts ~15 mm at the proud corner. That is
        what keeps the SS11.4 shared-BOM claim true — fore part + aft part,
        each a mirrored pair — which a conforming back face would have broken.

        Single-sourced as `merge_cargo_interior.station_seat_data()` and gated
        by **`tools/landing_gear_bay_seat_fit.py`**: zero drift, 0.000 mm³
        interference at all four corners. Re-run it after ANY hull re-merge.
        `tools/landing_gear_cowl_clearance.py` re-confirmed unchanged.
    - [x] **LG-10.7 — DONE 2026-08-17.** Two halves.

        *Objects.* `airframe/freecad/assembly/SerenityAssembly.FCStd.bak2` is
        the only FreeCAD document in the repo (`.gitignore` excludes `*.FCStd`;
        the live assembly is regenerated by `serenity_assembly.py`, and
        `tools/bake_hull_frame.py` COMPONENTS is the real placement source of
        truth). Purging only the two objects this item named would have left
        three legs beside four feet and one Rev Q nacelle, so the whole
        superseded set went (owner decision): `leg_1..4_scaled24` and
        `foot_1..4_scaled24` (misubisu Thingiverse single-blade legs and pads,
        CC BY 4.0, retired by Rev R6) plus `nacelle_{port,stbd}_revq` (retired
        by Rev S). 16 → 6 objects, 10 → 8.0 MB; what remains is exactly the set
        `bake_hull_frame.py` recognizes — four shells and two wings. Scripted
        and idempotent as `tools/purge_stale_fcstd_objects.py`. The
        `Union`…`Union003` Strong-Leg booleans were already gone.

        *Bake and re-export.* All 22 landing-gear STLs re-exported from the two
        canonical SCADs by the new `tools/export_landing_gear_stls.py`, which
        replaces the "… same pattern for every PART above" comment recipe that
        let a forgotten PART keep shipping stale geometry. `hull_legs` /
        `hull_stance` are emitted directly at their hull-frame stations and are
        correctly NOT in `bake_hull_frame.py` COMPONENTS, so they take no bake.

        Its shared-part equality check (geometric, not byte-exact — SS11.4's
        claim is itself a volume/bounds equality) earned its keep immediately:
        **`bowed_wire` in the 1.5in file built its side wall as a list of face
        PAIRS wrapped in a no-op `concat()`**, so every wire on the DEFAULT leg
        had been exporting as 20 cap faces of **zero volume** ("PolySet has
        degenerate polygons") — and nobody caught it because the shared
        `lg_r6_common_*_wire_*.stl` were coming from the 3.0in file, which
        always had the correct `each` form. Fixed; the 1.5in wire now matches
        the 3.0in one exactly (596 faces, 337.65 mm³).

        The re-export also caught up three shared STLs that had been stale in
        git since before the 2026-08-09 sizing/styling work, i.e. every one of
        them was shipping geometry the SCAD no longer described:
        `lg_r6_common_foot.stl` 8,027.66 → **7,245.40 mm³** (the LG-19
        `FOOT_PAD_T` 8 → 5 mm reduction), `lg_r6_common_bay.stl` 2,578 →
        **5,924 faces** (the cowl/liner rework), and
        `lg_r6_common_spring_wire_nominal.stl` 318.66 → **337.65 mm³**
        (`SPRING_D` 3.35 → 3.59). This is precisely the failure mode the
        scripted export exists to prevent.
    - [x] **LG-10.8 — DONE 2026-08-17, but NOT as written.** The four feet were
        never out of level: all four corners share hip Z +38 and one leg
        geometry, so they sit at an identical Z to the last digit (measured
        spread 0.0000 mm). What was wrong is that the most negative Z of the
        assembly **was not the sole**.

        One hardcoded cube — `translate([ANKLE[0], ANKLE[1], ANKLE[2] - 9.75])
        cube([FOOT_SPIG, FOOT_SPIG, 9.5])`, predating the shared canonical foot
        — drove the ankle spigot **2.9 mm through the sole** on the 1.5in leg,
        so the aircraft would have parked on four CF-PETG spigot tips instead
        of the TPU treads. Worse, the corner could not be assembled at all:
        **743.9 mm³** of leg frame sat inside the foot, because the ankle disc
        gouged the hub as well. The 3.0in leg bottomed the same spigot out
        0.6 mm (38.4 mm³) on the socket floor.

        Root cause: the ankle-to-ground stack is FIXED by the shared foot —
        `FOOT_HUB_H`'s own comment states the contract, "top face meets the
        ankle disc rim" — so `ANKLE[2]` must be `GROUND_Z + ANKLE_DISC_D/2 +
        FOOT_HUB_H` = `GROUND_Z + 18`. The 3.0in leg satisfied it exactly; the
        1.5in leg was at 11.6 mm, **6.4 mm short**, a rescaling error from the
        variant split. `GROUND_Z` is pinned by the 1.5 in belly-clearance spec,
        so the ANKLE moved (−64.5 → −58.1) and the ground did not. `R_H` (X) is
        untouched, which is what keeps the LG-17 load schedule valid —
        `landing_gear_r6_sizing.py` depends only on `R_H_BUILT` and the belly
        clearance, both unchanged. Shin 30.3 → 26.1 mm, lean 43.8 → 53.6°;
        knee/ankle discs still clear by 5.1 mm.

        The spigot is now derived from the socket (`SPIG_Z0` = socket floor +
        `SPIG_FLOOR_CLR`), the joint closes on the hub top face as intended,
        and an in-SCAD `assert()` fails the render if the disc-rim rule is ever
        broken again. Both variants now measure **0.0 mm³** leg-inside-foot.
        Gated by **`tools/landing_gear_foot_stance.py`**.

- [x] **LG-17 Drop-height decision — CLOSED 2026-08-09, 4 ft adopted**
    (owner). Ductile stock Ø4.36 → **Ø3.81** mm, same lengths; wire mass
    70.2 → 53.6 g/aircraft. P_wire 4,333 → 2,889 N; F_leg (1.5in) 1,241 →
    827 N; hip moment 52.0 → 34.7 N·m. Unblocks LG-15 procurement.

##### 1.1.4.2 *Spring and Ductile Wires*

- [ ] **LG-15 Procure both wire grades/tempers** to the Rev R6 schedule —
    spring Ø3.35 × 37 mm (900 MPa working); ductile Ø per LG-17 × 75 mm
    (≈550 MPa flow) — re-check Ø against as-weighed AUW (d ∝ AUW^⅓); coupon
    test. **BLOCKS leg fabrication.**

- [ ] **LG-16 Confirm the ductile temper survives jig-forming** (straight seat
    ends + 55 mm span bow, h₀ 3.5 mm) without cracking. **BLOCKS leg fab.**

- [ ] **LG-13 Wire-end retention detail** (pin / set screw / adhesive) at the
    bay bosses; verify vs the ±15° lateral case — **163 N/leg, the same in both
    variants** since the shared 80 mm lever (`docs/LANDING_GEAR_ANALYSIS.md`
    §4.7; the old 214/333 N split is corrected as of 2026-09-06). The
    single-ductile-wire-only fallback still does not close on the 1.5in leg
    (§4.7 safety note), which is moot now that 1.5in is a non-flight variant
    (§4.8). Candidate detail: nylon-tipped M2 drag screw, bay side only (§4.5a).
    **BLOCKS first flight.**

##### 1.1.4.3 *Bay Integration (replaces the R5 "16 hull boss sockets")*

- [ ] **LG-BAYGEN-01 (open 2026-12-12, Theme H; owner: get it right with rigor and hold mass)
      — `tools/generate_lg_bays.py` fails** (also at the session-start commit `70354e9`).
    - **Fore:** a 5.9 mm³ chip counts as a second body; a 10 mm³ speck threshold would clear it.
    - **Aft upper bolt:** blocked by the port wing root (979 mm³). Sliding it 34 mm gives bearing
      FoS 3.48 against the 4.0 gate. Treating the wing as removable clears the driver path, but the
      hardware then overlaps the wing root by 697 mm³.
    - The plan's Theme H open item has the full measurements. Published bays unchanged; their
      3.4 mm holes pass the SAE #4-40 bolt.
- [ ] **LG-THEME-G — gear on hold until Theme G (owner, 2026-12-28).** Theme G waits until Themes H, A and C
      are complete, "so there's a reasonable weight to design to". Change no gear part before then. Theme A's share now
      includes finishing the tilt controller and wing gateway boards (owner, 2026-12-28; plan S18). Theme G
      starts from these findings (4 ft drop; calculated, not reviewed):
    - [ ] **One gear test fails on main (found 2026-12-28).** `test_gear_tool_regression_at_13_lbm` in
          `tools/tests/test_tail_strike_requirement.py` expects a 4.00 mm spring wire at 13.0 lbm; the gear tool now
          gives 4.22 mm. Find out which one is right before sizing the gear.
    - [ ] **Too weak at today's 15.55 lbm.** The LG-H7 checks used loads that were too light: 610 N per leg for
          the bolts (`M_HIP`, `F_LEG` in `tools/bhd02_option_study.py`) and 675 N per bolt in the two stress
          models. The gear tool gives 1,148 N and 91.9 N·m per leg at 13.0 lbm; multiply by 1.196 for 15.55 lbm.

          | Factor of safety, target 4.0 | At 13.0 lbm | At 15.55 lbm |
          |---|---|---|
          | Bay bolt bearing, aft / fore (PA12-CF bearing strength ASSUMED) | 3.8 / 3.3 | 3.2 / 2.8 |
          | Aft tab, seat (splice collar fitted) | 3.7 | 3.1 |
          | Fore collar and backing plate | 3.5 | 3.0 |
          | Fore hull at the sharp corner of the old opening | 2.6 | 2.2 |

    - [ ] **The published leg has the original bored thigh**, not the 17/22 thigh chosen in LG-REMASS-b
          (`THIGH_VARIANT` is still "baseline"). At 15.55 lbm it is at 0.74 of allowable on half the
          tensile strength, and about 1.1 on half the lowest flexural strength [REF-MAT-019]. A bend
          test of one printed leg would settle which applies.
    - [ ] **Choose one (owner, in Theme G):** (1) about 20 % more fuse travel (hip swing 26.3° instead of 22°, strut
          61.6 mm instead of 55) with the same 4.60 mm fuse, and the thigh bores filled: about 0.7 oz (20 g)
          ESTIMATE, keeps 4 ft and the loads of the 13.0 lbm column. It fits aft; the fore hull needs about
          0.016 in³ (260 mm³) more relief a side. (2) Accept a drop of about 3.3 ft with the fuse as drawn:
          no weight. (3) The 17/22 thigh: about 1.9 oz (55 g), no help to the mounts.
    - [ ] **Do not print `fore_gear_backing_plate_{port,stbd}.stl`.** They lie in the path of the gear struts and
          the CF backbone (0.050 in³, 815 mm³ a side). Cut a relief, then re-run `tools/fore_gear_mount_fe.py`.
    - [ ] Correct the loads in `tools/bhd02_option_study.py`, `tools/aft_gear_joint.py` and
          `tools/fore_gear_mount_fe.py`, and the 440.7 mm aft foot station in `tools/landing_gear_r6_sizing.py`
          (the foot is now about 16.5 mm further aft).
- [ ] **LG-H7 — aft gear 0.65 in (16.5 mm) aft (owner 2026-12-28; Brief H7).** Hip Y 422.16. New bays,
      hull tab and middle-hull notch: `tools/aft_gear_joint.py`, `tools/aft_gear_joint_fe.py`. **The factors of safety in this
      item used loads that were too light; LG-THEME-G has the corrected ones.**
    - [ ] Cut the tab, notch and moved gear opening into both hulls (S12, Theme G; was S48); then run
          `tools/lg_collar_integrity.py` on the merged hull.
    - [x] Balance: the gear move alone fails `tools/hover_trim_rcs.py` at the end of hover. With the
          stronger fore mounts and no trim weight it passes; the 4 g tail weight is deleted (2026-12-28).
    - [ ] Print direction: the model does not cover pull between print layers. Test one tab.
    - [ ] **Fore mounts are short of FOS 4** (`tools/fore_gear_mount_fe.py`, 2026-12-28; published hull
          with gear box and 4 mm backing plate): collar 3.1, plate 3.0, hull 3.2. Without box and
          plate 2.0. DRAWN 2026-12-28 (told to the owner, not yet accepted): collar and plate 5 mm wider
          all round (`LG_SEAT_EDGE`), plate 5 mm (`fore_gear_backing_plate_*.stl`): 5.0, 4.4 and 3.8,
          about 1 oz (28 g) more than the old design; the ledger rises 1.3 oz (38 g) because the old
          plate was never booked. The hull's 3.8 is a sharp corner of the stale
          gear opening: radius it at the Theme G recut (was S48) and re-run. The wider pad trims slightly round the
          wing root flange, chin shelf and foam formers.
    - [ ] `tools/generate_lg_bays.py` and `tools/landing_gear_bay_function.py` stop with KeyError
          'payload' in `cargo_bulkhead_context.build()` (on main before this change).
- [ ] **LG-02 Bay mounting integration** — 4 bay plates (2 fore + 2 aft,
    mirrored cant) onto the cargo-shell flanks: 4× M3 through-bolts + printed
    internal backing plates on the 2 mm wall, flank-conforming spacer or
    recess into the shell (canonical bays are recessed; plate is surface-mount
    today). DRC mesh check after any shell edit. **BLOCKS hull print.
    Depends on LG-10.**

    **The backing plate is REQUIRED, not optional (re-derived 2026-09-06).**
    `lg02_bay_attachment()` in `tools/landing_gear_r6_sizing.py` reports
    bolt-hole bearing in CF-PETG at the 390 N per-bolt resultant: bare 2 mm wall
    FOS **1.08**, wall + 5 mm internal boss FOS **3.77** — short of the repo's
    **4.0 impact criterion** — and wall + boss + 3 mm backing plate FOS **5.39**,
    which passes. Every other path is comfortable (bolt tension 9.8×, shear
    13.9×, net-section 6.9×, head pull-through 10.1×). Demand is **identical in
    both leg variants** (`M = 2·P·r` is `R_h`-independent), so leg length does
    not change this. *(`TODO.md` previously recorded "optional at 4 ft; FOS 4.56
    unaided" — that figure does not reproduce and is corrected.)*

##### 1.1.4.4 *Canonical Foot*

- [x] **Canonical tri-pad foot modeled (2026-07-21)** — `lg_r6_common_foot.stl`
    (shared, identical both leg-length variants), TPU 95A: Ø24 hub, 34 mm toe
    and 2×26 mm heels @ ±130°, ribbed treads (QMx Sheet 5 bottom view), square
    spigot socket + M2.5 cross-bolt, 90°-indexable ("Feet Pivot 90°").
    Replaces the Thingiverse square pads (archived); the old "add top-face
    socket" item is superseded — the socket is integral.

- [ ] **Assess foot grip on concrete/asphalt** — TPU treads now modeled; note
    the foot intentionally skids ~45 mm outboard during a full-stroke arrest.
    For field ops (grass/gravel) evaluate a Sorbothane 50A disk insert.

##### 1.1.4.5 *Superseded — Rev R1.4 V-Brace, Rev R4 Ring Fuse, Rev R5 Post*

- [x] **Rev R1.4 corner V-brace (`landing_leg_assy.scad`) retired** (2026-06-20).
- [x] **Rev R4 closed-ring fuse (`wire_loop_fuse.scad`) retired** (2026-06-20).
- [x] **Rev R5 post + 4-wire brace retired (2026-07-21)** — `wire_brace_leg.scad`
    and `tools/build_landing_gear_views.py` carry retirement notes in place;
    demo STLs archived. Wire mechanism carried forward into Rev R6.

##### 1.1.4.6 *Rear Skid Reinforcement (related: tip-back backstop)*

- [x] **LG-03 CF rod channel in rear skid arms — CLOSED 2026-08-25, superseded
    by LG-26.** *(was: "3 mm bore, ~140 mm per skid... re-export, re-bake" —
    stale against the current Blender-merge pipeline; `middle_canonical_
    shell24.scad` is not how these shells are built any more.)* The channel
    itself is not missing: `add_structural_features.py`'s `SKID_ROD_BORES`
    (4.2 mm, not 3 mm — matches a 4 mm rod not 3 mm) already cuts it in both
    `process_middle()` and `regen_rear_interior.py`, confirmed present by
    direct measurement in the published STLs (`docs/structural_analysis.md`
    §6.4). What the same measurement found is a **different, more specific**
    problem — the bore is cut at the wrong X station, missing the actual
    skid tube entirely over its bored span — tracked precisely as **LG-26**
    below. This item is closed as superseded, not because the underlying
    concern is resolved.

- [x] **`landing_legs_hull_r1.stl` orphan** *(resolved 2026-07-12; archived)*.
    The Rev R5-era gap ("no hull-frame multi-corner gear render") is now
    closed by `lg_r6_1_5in_hull_legs.stl` / `lg_r6_1_5in_hull_stance.stl`
    (the default variant at the time this item closed; SUPERSEDED 2026-09-06 —
    `lg_r6_3_0in_*` is now the flight article, `lg_r6_1_5in_*` retired to
    bench/handling use, see §4.8 below).

##### 1.1.4.7 *Qualification Testing (BLOCKS first flight)*

*"Time for some thrilling heroics." — Skipper. Drop tests count.*

- [ ] **LG-06 Elastic bench check (protocol revised 2026-07-21)** — mount one
    complete corner (bay + leg + wires) to a **quarter-AUW 1.73 lbm (783 g)**
    fixture; drop 1.5 ft (0.457 m) = 3.51 J; confirm zero permanent set on
    frame and both wire types and full return to the extension stop, on
    whichever leg-length variant is being qualified. (The R5 protocol used
    the full 6.90 lbm fixture = 14 J — that fires the ductile fuses; defect
    noted and corrected.) **BLOCKS first flight.**

- [ ] **LG-07 Confirm avionics enclosure shock rating** — Rev R6 profile
    spans 35–162 g depending on leg-length variant and drop-height schedule
    (was ~1,000 g for R5); re-derive peak-g from LG-14 data on the as-built
    variant. **BLOCKS first flight.**

- [ ] **LG-11 Coupon-test CF-PETG** at 4 perimeters / 100% infill, printed in
    the leg-frame side-lying orientation, to confirm effective
    modulus/strength. **BLOCKS first flight.**

- [ ] **LG-14 Instrumented drop test (load cell + high-speed video) at the
    LG-17 height, full AUW, on the as-built leg-length variant** — confirm
    the plateau force for that variant (800 N/leg 3.0in or 1,241 N/leg 1.5in
    at the 6 ft schedule, `docs/LANDING_GEAR_ANALYSIS.md` §4.7), ~30.9° hip
    rotation, spring-pair full recovery, ductile fired-bow shape (~19 mm
    rise). **This certifies Rev R6.** **BLOCKS first flight.**

##### 1.1.4.8 *Mass and Styling (new, Rev R6)*

- [ ] **LG-18 Mass-reduction pass** — 436 g / 14% AUW (1.5in) or 503 g / 16%
    AUW (3.0in) → reduced targets: bay plate lightening, shin/collar
    slimming, hollow thigh + CF tube insert study. Until closed, AUW ledger
    carries the variant's growth vs R5 (+163 g / +273 g).

- [ ] **LG-19 Styling refinement vs REF-CAD-002** (slimmer telescope collars,
    piston detail, bay recess depth) — cosmetic only, no structural change.

- [x] **LG-25 — fwd wing-root tie-rod boss stands proud of the fore bay's
    flange rebate. CLOSED 2026-08-25 (owner-selected option 1).** *(found
    2026-08-25, U8 closeout of `docs/plans/2026-08-24-001-fix-wing-repair-
    root-joint-plan.md`, while re-running
    `tools/landing_gear_wing_clearance.py --proud` against the final U5–U7
    geometry.)* Re-opened the "no proud material at all" claim closed under
    **LG-10.4** — see the stale-claim note there.

    **Root cause.** U5/KTD1 added the forward wing-root tie-rod's fuselage-
    side boss (`ROD_FWD_BOSS_OD` = 17.9 mm, embedded X −60…−100 port /
    −238…−278 stbd, at Y +7.00, Z +63.78) as a new `wing_keepout_positives()`
    solid *after* LG-10.4 was last measured against "no proud material".
    `lg_bay_features()`'s flange-rebate cutter correctly stops at that keep-
    out (`merge_cargo_interior.py` line ~1152, "Where it does, the skin is
    left proud and the PRINTED frame carries the relief instead") — so the
    hull side is behaving exactly as designed. What was never checked is
    whether the **printed bay frame** (`BAY_PLATE_T` = 5 mm rebate depth) can
    actually absorb the relief that design promises to hand it.

    **Measured (`--proud`, final U7 geometry, 2026-08-25):**

    | Corner | Proud depth | Volume | Patch (plate-frame u, v) |
    | --- | --- | --- | --- |
    | fore-port × rod fwd boss port | 10.818 mm | 1 631.98 mm³ | \|u\| 1.20…23.81, v +3.79…+23.66 |
    | fore-stbd × rod fwd boss stbd | 12.000 mm | 1 909.15 mm³ | \|u\| 0.31…22.91, v +3.36…+23.56 |

    Worst case is **12.0 mm proud against a 5 mm frame** — 2.4× the frame's
    own thickness, so a local pocket in the printed part cannot absorb it
    without either (a) a pocket deeper than the frame is thick, which breaks
    through the frame's outer face, or (b) cutting back the flange footprint
    itself. Option (b) is foreclosed by the tool's own check: the affected
    patch starts at \|u\| 0.31 mm, inboard of the upper M3 bolt hole edge at
    \|u\| 23.70 mm (`BAY_BOLT_YB[1]` + `LG_M3_D`/2), so a cut-back there costs
    the upper bolt's bearing area — the same fore-port bay that LG-10.6
    already datumed on its tightest floor.

    **Not blocking this closeout.** `--proud` is a diagnostic report, not a
    gate: `landing_gear_wing_clearance.py`'s exit status (and its four named
    CLEAR checks — aperture/rebate, bay-vs-voids, bolt bores, bolt-vs-servo-
    pilot) is unaffected, because none of those four checks tests frame
    pocket depth against boss protrusion. The plan's R9 gate list re-runs
    clean (see U8 verification sweep) with this finding present.

    **Is blocking fabrication of the fore bay as currently drawn.** The fore
    landing-gear bay frame (`canonical_leg_r6_*.scad`) cannot seat flush at
    either fore corner today — a 12 mm gap under a 5 mm-thick part is not a
    shim-able manufacturing tolerance, it is a design conflict between the
    U5 rod boss and the LG-10.6 flange-rebate/seat-collar scheme.

    **Candidate resolutions tabled, retained for the record (owner selected
    option 1):**
    1. **Locally relieve `ROD_FWD_BOSS_OD`** over just the u/v patch the
        rebate needs (a stepped or tapered boss, full 17.9 mm OD outside the
        fore-bay footprint, reduced within it). Feasible on margin: the fwd
        rod's bearing check (`wing_spar_carrythrough.py`, this unit's
        verification sweep) runs at **FOS 5.26 against the 5 MPa target of
        4.0**, so there is headroom to shave the boss locally without
        reopening that gate.
    2. **Move the fore bay's flange rebate outboard of the boss** by
        re-siting `BAY_STANDOFF['fore']` (currently 4.91 mm, LG-10.6) —
        constrained by the same yawed panel-normal geometry LG-10.3/LG-10.6
        already fought, so re-siting it again risks reopening those.
    3. **Accept the proud material as a local relief cut in the printed
        frame** deep enough to clear it, and resize the fore bay's bolt
        pattern to sit outboard of the enlarged relief — a bolt-pattern
        change, not just a pocket change, so it is a fore-bay redesign, not
        a tweak.

    **Implemented (option 1), `airframe/blender-scripts/merge_cargo_interior.py`
    `ROD_FWD_BOSS_OD_RELIEF`/`ROD_FWD_BOSS_RELIEF_LEN`.** A stepped, not
    tapered, boss (a plain boolean union of two coaxial cylinders — a taper
    would need a manifold-safe cone-frustum join this repo has no existing
    helper for): full 17.9 mm OD along most of the fwd rod's 41 mm
    fuselage-side embed, stepped down to a reduced OD for the last 25 mm
    nearest the *_INB end of each side's boss.

    **The overlap sits at the *_INB end, not *_OUTB (the wall-facing end) as
    the bay's canted plate frame might suggest at a glance** — measured
    directly (boolean intersection of the unrelieved boss against the bay's
    own rebate volume, both corners), it is at hull X [−98.7‥−77.1] (port) /
    [−259.5‥−237.9] (stbd), against `ROD_FWD_PORT_INB`/`ROD_FWD_STBD_INB`
    (−100 / −237), not `_OUTB` (−60 / −278).

    **The reduced OD needed was found empirically, not derived in closed
    form** (the interference lives in the bay's own canted plate frame, not
    this file's hull frame, and the relationship between OD and the tool's
    reported "proud depth" was not monotonic in the way a first guess
    suggests):

    | `ROD_FWD_BOSS_OD_RELIEF` | Worst proud depth | Worst volume |
    | --- | --- | --- |
    | 17.9 mm (unrelieved) | 12.000 mm | 1 909.15 mm³ |
    | 12.0 mm | 12.000 mm (same depth, less volume) | 718.28 mm³ |
    | **10.6 mm (selected)** | **cleared — "none: the rebate shaves the whole footprint"** | **0 mm³** |

    A partial reduction (12.0 mm) cut the interference *volume* by over half
    but left the same 12.0 mm *depth* reading — the rod's own bore has to
    run continuously through this station, so a boss that still reaches the
    rebate's full depth anywhere along its centerline keeps reporting that
    depth regardless of radius, until the OD shrinks enough that the whole
    cross-section clears the footprint. 10.6 mm does: radial margin over the
    8.2 mm bore drops from 4.85 mm (spar-boss convention) to 1.2 mm — thinner,
    but at this repo's own cited 1.16 mm minimum-wall figure (Rev R1a) plus a
    hair of margin, and only over the 25 mm relieved length, not the rod's
    full structural embed.

    **Re-verified 2026-08-25, final geometry:** `tools/landing_gear_wing_
    clearance.py --proud` reports zero proud material at both fore corners;
    all 4 named CLEAR checks still pass; `tools/wing_root_deconflict.py` and
    `tools/wing_spar_carrythrough.py` (fwd rod FOS unaffected — the bearing
    check uses the rod's own diameter/embed, not the boss OD) both re-run
    clean; `tools/validate_stls.py` passes on the re-merged shell. The fore
    landing-gear bay frame is no longer blocked from printing on this
    finding.

- [x] **LG-26 — rear CF skid-rod bore does not run through the skid arm it's
    meant to reinforce. CLOSED 2026-08-25 (owner-directed fix).** *(found
    2026-08-25, `docs/structural_analysis.md` §6.4 nose-high re-derivation.)*
    Tracking the skid tube's actual cross-section continuously from the
    middle/rear joint (Y=204) to the tip (Y=384) in the published
    `rear_shell24_2mm_repaired.stl` showed its centerline far from the bored
    station (X=-202): direct probe at Y=210 found the nearest material to
    the bore was the **main horseshoe ring's wall** (2.1–3.5 mm away), not
    the skid tube (13.2 mm away, outside the bore's clearance) — the rod was
    bored through the wrong structure over the whole region where the
    cantilever bending moment is largest.

    **Fix applied:** re-measured the tube's own hollow-cavity centerline
    continuously across its full span, including the middle-shell portion
    this finding's first pass didn't check (`middle_shell24_2mm_repaired.stl`
    Y=188–202 — the tube isn't a separate feature below Y≈188 — plus
    `rear_shell24_2mm_repaired.stl` Y=208–233). Port is stable across its
    whole span; re-sited to (-223.7, 18.5). **Stbd is not stable** — its
    measured center jumps ~10 mm at the print-split joint (≈-117 on the
    middle side, ≈-127 on the rear side), too large for one straight 4 mm CF
    rod to stay centered on both sides at once; re-sited to a deliberate
    compromise center (-122.0, 19.0) that minimizes the worst-case miss
    rather than perfectly centering on either side. Both shells re-verified:
    `tools/validate_stls.py` 61/61 PASS; nearest material to the bore is now
    2.09–7.03 mm at every one of 8 sampled stations per side (was 13+ mm
    everywhere) — the bore is inside the tube's cavity, not the ring wall,
    everywhere checked.

    **What this fix does and does not achieve.** Re-running
    `docs/structural_analysis.md` §6.4 with the rod now geometrically
    coupled (credited via a parallel-EI split, not assumed at 0% or 100%)
    found the rod's own contribution is small — a solid 4 mm CF rod is too
    slender to meaningfully stiffen even this thin PETG shell (5.9% of the
    moment once coupled) — so the nose-high FOS only moves from 3.27 to
    3.47, still short of the 4.0 target. **This finding is closed as a
    geometry defect** (the rod now does what it was designed to do,
    verified), **not as a load-case pass** — closing the FOS gap itself
    required the separate 20% CF-PETG material decision recorded in §6.4
    (FOS 4.75 with the rod fix combined; 20% chosen over the source paper's
    stronger 30% figure because a genuine 30%-CF retail filament could not
    be verified to exist, while 20% is a real, verified commercial product),
    tracked in the BOM/material-spec
    update, not in this item.

    **Residual, not re-opened here:** the stbd compromise center is a real
    improvement, not a perfect fit — a slicer/test-fit check before
    fabrication is still warranted, and building the rod as two
    independently-anchored segments (rather than one straight rod bridging
    the ~10 mm stbd discontinuity) remains an option if the compromise
    proves inadequate in practice.

**Remaining parts needing SCAD source creation then STL export:**

- [ ] **Reconcile the remaining-parts list** — one known outstanding render:
    `nacelle_servo_bracket.stl` (awaiting `WING_ROOT_Z_CEN`, §1.1.3.3).
    Confirm nothing else is un-authored, then close this subsection.
    **BLOCKS Phase 1.**

**Combined airframe model (visual verification):**

- [ ] **Combine all airframe STLs** into a single assembly model including the
    1.25× scaled nacelles, all EDF tubes, cargo bay clamshells, antenna bosses,
    sensor cutouts, access panels, and the Rev R6 landing gear
    (`lg_r6_1_5in_hull_legs.stl`, the default variant at the time, wired into
    `serenity_assembly.py` 2026-07-23; SUPERSEDED 2026-09-06 — `serenity_assembly.py`
    now wires in `lg_r6_3_0in_hull_legs.stl`, the flight article, §4.8 below).
    **Canonical assembly script:** `airframe/FreeCAD-scripts/serenity_assembly.py`
    Run headlessly: `freecad --background --python airframe/FreeCAD-scripts/serenity_assembly.py`
    Output: `airframe/Serenity-Assembled.FCStd`
    - [ ] **Render overview SVGs using FreeCAD TechDraw** — 6 cardinal + 8
        isometric views → `airframe/diagrams/overview/`. **BLOCKS** exploded views.
- [ ] **Exploded view SVG — printed parts only** → `airframe/diagrams/exploded/`.
- [ ] **Exploded view SVG — full build** (PCBs, SBCs, motors, ESCs, wires,
    sensors, antennas, hardware) → `airframe/diagrams/exploded/`.

---

##### 1.1.4.9 *Minimum Safe Leg Length — Nozzle Ground Clearance (new, 2026-09-06)*

**2026-09-06.** Derived the minimum safe belly clearance rather than comparing a
static number against zero, and decided the flight variant on it. Analysis,
tooling and plan by Claude (Claude Opus 5, Anthropic) under the author's
direction, per `AGENTS.md` §3. Plan:
`docs/plans/2026-09-06-001-fix-minimum-safe-landing-gear-leg-length-plan.md`.
Derivation: `docs/LANDING_GEAR_ANALYSIS.md` §4.8. Gate:
`tools/landing_gear_ground_clearance.py`.

- [x] **The minimum is derived, not asserted.** Budget = nozzle depth below the
    belly datum (47.00 mm at the built 40 mm flap, 38.05 mm at plan 005 R1's
    30 mm flap) + touchdown-attitude penalty + a 21.03 mm reserve that must
    still exist at first contact (10.03 mm hull settle at the spring elastic
    limit, 8.00 mm `PIVOT_Z` drift reserve sized from the observed
    111.5/105.8/113.8/107.5 swing, 3.00 mm build + TPU tread compression).
    Result: **74.41 mm @ 40 mm flap / 5°**, **78.35 mm @ 8°**, **65.46 mm @
    30 mm flap / 5°**, **69.41 mm @ 8°**.
- [x] **The decisive geometry, previously unrecorded: the nozzles are OUTBOARD
    of the foot track.** In hover they project to hull (47.0, 43.4) port and
    (−385.1, 37.4) stbd, ~73 mm outboard of their own foot line and *inside* the
    wheelbase. So **roll costs 1.30 mm/deg**, while **pitch costs nothing** (the
    nozzles sit uphill of both the fore and aft foot lines) and **a slope with
    all four feet planted costs nothing** (rigid body, feet define the plane).
    Computed exactly by a full azimuth sweep, not allowed for by a lump.
- [x] **Alternatives evaluated with their own costs.** 3.0 in mandatory
    (+67 g, T/W −0.021) — ADOPTED. Flaps 40→30 mm (plan 005 R1, +8.95 mm) —
    ADOPTED alongside, as margin not as the fix. KD5 stator compression
    (~7 mm) — deferred, not needed. Aft ballast — rejected: closing the 1.5 in
    gap needs ~323 g. An intermediate 1.5–3.0 in leg — rejected: the interval
    is 2.58–3.08 in, so a 2.75 in leg saves ≈16 g and spends the whole attitude
    reserve. Tilt limiting near the ground — rejected: recovering 36.5 mm takes
    the tilt far enough off 90° that vertical thrust cannot support the aircraft,
    and this airframe has TPU skid feet and no wheels.
- [x] **Load path re-derived at the as-built lever, not quoted.** Both variants
    run `R_h` 80 mm: F_leg 609.5 N, settle 30.7 mm, 39.7/79.4 g, hip moment
    48.8 N·m, hip pin 7.0×, bay boss 1.55×, lateral ±15° 163 N/leg — identical.
    Bay-bolt FOS against the 4.0 impact target is in LG-02 above.

- [ ] **LG-27 Touchdown-attitude / uneven-ground design case.** Two parts:
    (a) owner confirmation of the **5°** assumption — it moves the answer
    1.30 mm per degree, and the gear's structural ±15° lateral case is **not**
    affordable for nozzle clearance (the 3.0 in leg is 8.1 mm short at 15°), so
    the two cases must be split explicitly; (b) a **verified** standards
    citation for a limit descent velocity and a landing attitude, added to
    `REFERENCES.md` with an exact section — `REFERENCES.md` has neither today and
    no section number is guessed (`AGENTS.md` §4). Carries a paired flight-control
    requirement: a declared touchdown roll limit and its go-around trigger, into
    `docs/TILT_DRIVE_CONTROL_SPEC.md`. **BLOCKS first flight.**

- [ ] **LG-28 Owner decision: nozzle strike during a full ductile-fuse arrest.**
    §4.8 accepts it — the printed flaps are the cheaper sacrificial element, and
    clearing the 30.7 mm ductile stroke as well would need 86.2 mm (3.39 in),
    beyond the catalogue. If the owner declines, the stack must shorten a further
    ~6 mm and plan 005's KD5 stator compression comes off the deferred list.
    **BLOCKS first flight.**

- [ ] **LG-29 Re-derive tip-over and the rear-skid tip-back backstop at the
    3.0 in stance.** Track (288 mm) and wheelbase (170 mm) are unchanged, but
    the vertical CG *and* the skid backstop both rise 41.9 mm, and the CG already
    sits only 23.5 mm forward of the aft foot line (86% of wheelbase). The
    published "≈12° to skid contact" was computed at the shorter leg.
    **RE-DERIVED 2026-12-28 with the aft gear moved** (`tools/gear_tip_over.py`, CG from the
    ledger, level ground, static, worst loaded case): nose 38.0°, tail 35.0° (was 30.8°), side 36.2°
    (was 36.6°); skid tips touch at 27.4° nose-up (was 25.8°), before the tail tip-over. A nozzle
    touches at 12.3° of roll with the nacelles upright. Open: owner acceptance, slope and touchdown
    speed limits. **BLOCKS first flight.**

- [ ] **LG-30 Ground effect and FOD at the as-flown hover height.** At the
    3.0 in gear with 30 mm flaps the nozzle exit sits ≈42 mm above the deck —
    **less than one duct diameter (50 mm)**. Exhaust impingement, recirculation
    and debris lofting into an intake only ~174 mm higher are all plausible and
    none is quantified. Needs CFD or a bench hover; no number is asserted.
    **BLOCKS first flight.**

- [ ] **LG-32 The 3.0 in gear is below the minimum safe belly clearance (Theme G; found
    2026-12-27).** `tools/landing_gear_ground_clearance.py` on main after PR 354 says FAIL. The
    minimum safe belly clearance is 3.172 in (80.56 mm) and the 3.0 in gear gives 3.150 in
    (80.0 mm). The surplus over the reserve budget at 5 deg is −0.026 in (−0.66 mm), at worst
    azimuth 357 deg, port, with first contact fore-port. The pivot shift onto the nacelle CG
    (PR 354, owner 2026-12-27, PIVOT_Z_64_F1 104.55 mm) added −0.003 in (−0.08 mm) of that.
    Before PR 354 the same tool read −0.023 in (−0.58 mm) and a 3.169 in (80.47 mm) minimum, so
    most of the shortfall came first (when it started is not traced). Size the fix here: a longer
    leg, a lower reserve item with a reason, or less nozzle drop in hover. Then re-run the tool.
    Theme N does not change the gear. Update 2026-12-27: the nacelle pocket fixes moved the pivot to
    104.25 mm (owner rule, pivot on the CG). The same tool now reads a 3.194 in (81.13 mm) minimum and
    a −0.048 in (−1.23 mm) surplus, so the pocket fixes made it 0.022 in (0.57 mm) worse.

- [x] **LG-31 — CLOSED 2026-09-21, found already resolved.** Re-checked against
    the current file: `serenity_assembly.py` already wires in
    `lg_r6_3_0in_hull_legs.stl` (the 1.5 in compound is explicitly commented
    "RETIRED to a non-flight variant — kept for bench/handling use, not wired
    in here"), and `tools/landing_gear_ground_clearance.py`'s `ACTIVE_VARIANT`
    is not a constant to flip at all — `_active_variant()` reads the wired STL
    name directly out of `serenity_assembly.py`'s source at import time, so it
    self-tracks and cannot drift out of sync (`python3
    tools/landing_gear_ground_clearance.py` confirms: "PASS: the ACTIVE gear
    variant (3.0 in) meets the minimum safe length"). The item's line-number
    reference (L505-518) no longer matches the current file, which is why the
    checkbox survived stale — see `feedback_todo_stale_items` memory. Remaining
    drift was in *labels*, not the assembly: SCAD headers, `airframe/AGENTS.md`,
    `VERIFY_PLACEMENT_CHECKLIST.md`, `wire_brace_leg.scad`,
    `build_landing_gear_views.py`, and `landing_gear_cowl_clearance.py`'s
    `--variant` default still called 1.5 in "default" / 3.0 in "extended" —
    all flipped 2026-09-21 to say what §4.8 already established: 3.0 in is the
    flight article, 1.5 in is retired to bench/handling use.
    - [ ] **PROTO-LG-1** — `docs/PROTO_PRINT_DAVINCI_JR.md` §9's part list,
        bed-layout tables and print-time estimates still describe the 1.5 in
        parts (physically smaller — different bed footprint and print time
        than 3.0 in). Regenerate that section for `lg_r6_3_0in_*` rather than
        hand-edit dimension figures that were not re-derived. Flagged in the
        guide, not fixed there, 2026-09-21.

- [x] **LG-32 — CLOSED 2026-10-19: ledger reconciled, and it is far worse than
    6.4 %.** `tools/auw_ledger.py` measures AUW **6,692 g (14.75 lbm)** heaviest
    (4000 mAh + 8 oz payload), CG Y +39.8, k_pitch 103.5 mm; the sizing tool now
    reads it (`current-specification/auw_ledger.json`). The real-mass resize is
    LG-REMASS below. Original text follows.
- [ ] **LG-REMASS — resize the gear for the measured aircraft (4 ft held, owner
    2026-10-19).** At 6.69 kg and CG Y +39.8 the 4 ft schedule needs F_leg
    1,303 N on the 30.7 mm settle the bays allow (≈26° leg swing): thigh
    margin **0.51×**, bay boss bearing **0.73×**, bare-wall bolt bearing 0.50×.
    The hip moment is set by energy / swing angle (M ≈ E/Δθ), independent of
    R_H and bellcrank radius, so the levers are: more swing (bay + hull), a
    stronger thigh/boss/bolt stack, or less energy. The 3.0 in leg's 72.6 mm
    belly budget does not help by itself (swing-limited), and the hover nozzle
    tips sit only 13.7 mm above ground (any settle past that lands the
    nozzles). Nose-down = tail-down within 2 % (rigid-body m_eff), so one
    schedule serves all four corners. **BLOCKS LG-15, BHD-02g fore.**
    - [x] LG-REMASS-a — sizing at the 13.0 lbm owner target (2026-10-19): ductile
        Ø5.27, spring Ø4.06 (LG-06 ordinary case at the worst static share, stops
        inside the 13.7 mm nozzle clearance), crash hip moment 91.9 N·m
        (`tools/landing_gear_r6_sizing.py`, `tools/lg_thigh_variants.py`).
    - [x] LG-REMASS-b — DECIDED 2026-10-19 (owner): GROW THE PRINTED THIGH (17/22). Was: owner choice of thigh: GROWN printed 17/22 (crash margin
        1.09×) vs anchored CF core (anchor fails the crash case: rod net section
        0.60×, lug bearing 0.58×; breaks at 52.9 N·m). Renders + failure/repair
        comparison presented 2026-10-19.
    - [ ] ★ LG-HIERARCHY — owner rule 2026-10-19: wire fuse < leg < bay/hull; any
        option where the bay or hull fails before the leg is an automatic fail.
        Bay WIRE BOSSES fail first today (bearing 6,300 N vs 7,655 N plateau,
        0.82×): grow to ≥ 137 mm² bearing (≈ OD 14 × L 14). Bolts / pin / bearing
        stack pass vs the grown leg's 197 N·m breaking moment (≥ 1.33×). Gate:
        `tools/lg_thigh_variants.py` (exit 2 on a mount-first failure).
    - [ ] LG-REMASS-c — re-solve the two-row layout at Ø5.27/Ø4.06 (ROW_PITCH ≈ 7.1),
        regenerate bays (`generate_lg_bays.py`), re-merge, census both stations.
    - [ ] ★ **LG-LOADPATH — BUILD-BLOCKING, owner decision (found 2026-10-26).** The
        R6 bellcrank's two wires of a row push the crank the SAME way, so the hip
        pin, clevis ears and bay carry ≈2P, not the foot force: 4 ft crash pin
        reaction 3,221 lbf (14.3 kN) vs M3 capacity 953 lbf (0.30×); at the
        hierarchy demand pin 0.11×, printed ears 0.02×, blind socket floors 0.14×.
        Supersedes LG-HIERARCHY's "pin passes" and its 137 mm² boss figure (that
        used an uncited 70 MPa bearing allowable). Options with FBDs, mass and
        dynamics: `docs/LG_BELLCRANK_LOAD_PATH_STUDY.md` — A balanced couple
        (r 10, 6061 pin/liners/spreaders + A228 music-wire seat slugs, +32.2 g;
        boss packaging unproven) or B metal load path (6061 Ø11 pin, 2 × 6.5 mm
        plates, +128.8 g). Materials per the owner's preference order (2026-10-26:
        printable composite > pre-cut/laid-up CF/Kevlar/glass > aluminium > brass
        > spring steel > stainless; absorber wires stay metal), first with a
        cited allowable. Gate: `tools/lg_bellcrank_fbd.py` (exit 2 if A or B
        < 1.0). **BLOCKS LG-REMASS-c, LG-15, BHD-02g fore.**
        - [x] LG-FUSE-MAT — **DECIDED 2026-10-26 (owner): 6061-T6 ductile fuse in AXIAL
            TENSION** (Ø4.60 mm, gauge 33.9 mm, 19.4 g for 8, Su/Sy 1.12, no DBTT;
            `tools/lg_fuse_material.py`, study §6). Open: necking (uniform) strain from the
            LG-15 bench firing. Original finding: ductile fuse material: no cited
            material meets all of flat plateau (Su/Sy), > hinge strain elongation and
            no DBTT on the present bow geometry (~25-37 % hinge strain; 6061-T6 cracks,
            annealed 304 work-hardens 2.5x). Source an annealed low-carbon steel /
            5052 / 3003 wire, or evaluate a crushable composite tube; bench firing
            (LG-15) to measure the plateau and hinge strain. `tools/lg_fuse_material.py`,
            study §6.
        - [ ] LG-PIN-SHEAR — verify the 0.6 × tensile pin-shear ratio used with
            ISO 3506-1 [REF-MAT-005] (requires verification; root WBS §0.8).
  *LG-32 original text:* **Reconcile the AUW ledger before LG-15 procures wire.**
    `docs/LANDING_GEAR_ANALYSIS.md` §2.1 sizes the gear at a **3,130 g** design
    AUW; the ~1.19 hover T/W in `docs/plans/2026-08-30-001` against 4,464 gf of
    thrust implies **≈3,751 g**. Wire Ø scales as AUW^⅓, so the schedule is
    ≈**6.4% light** against the implied mass. LG-15 already says "re-check
    against as-weighed AUW" — this records the magnitude and the contradiction.
    **BLOCKS LG-15.**

- [x] **LG-33 — CLOSED 2026-10-19:** `serenity_assembly.py` now carries
    `PIVOT_Z` 107.5 (50 mm) / 109.7 (64 mm). The 111.5 figure had also leaked
    into `landing_gear_r6_sizing.py` as a HULL CG station (it is a nacelle-local
    pivot) — fixed, the CG now comes from the ledger. Original: **Raise to the
    nacelle session: `serenity_assembly.py` L353 carries `PIVOT_Z = 111.5`** with a 2026-07-19 derivation comment, against the SCAD's
    107.5 and the measured 107.45 (`tools/nacelle_mass_cg.py`). Not edited from
    the landing-gear side — the file's nacelle rows are owned elsewhere.
    Documentation-integrity item, no geometry change expected.
- [ ] **LG-34 — [ADV] Skid crossbar likely breaks in a one-skid (rolled) landing (found
    2026-12-28 while checking the bar for an antenna, Brief H6).**
    - **Estimate:** 629 lbf·in (71 N·m) of torsion (`docs/SKID_FAILURE_MODE_STUDY.md` §10.2) on
      the solid ventral crossbar at Y 621, 0.54 x 0.38 in (13.6 x 9.6 mm) [MESH], gives about
      36,000 psi (250 MPa) of shear, T / (0.227 a b^2). Shear strength taken as 0.577 x the 84 MPa
      tensile strength, about 7,000 psi (48 MPa) ASSUMED: over by about 5 times.
    - **Assumptions:** 45 mm torsion lever; pitch-only strike with no roll relief (I_roll is not in
      the ledger); the bar takes all the torsion and the hull pads at X +-1.6 in (+-40 mm) take
      none; DuraForm PA CF strength, not the FDM PA12-CF20 now planned, which may be weaker.
    - **Already known:** the same strike is predicted to break the skid itself (1.27 x ultimate).
      The two-skid strike loads the bar lightly between the pads.
    - **Proposed:** (1) add I_roll to `tools/auw_ledger.py` (root WBS §0.12) and rerun; (2) model
      the U-frame with the pads carrying their share; (3) if it still fails, the owner chooses a
      roll limit at touchdown, or a bar that breaks but stays captive; (4) twist one printed bar to
      failure on the bench. No carbon tube inside: the bar carries a 915 MHz antenna (Brief H6).
- [ ] **LG-RETIRE-1P5-REFS — retire the 1.5 in gear from live tools (2026-11-22, owner direction:
    cite the current 3.0 in configuration only).** Done: `tools/nacelle_mass_cg.py`
    GROUND_PLANES carries only the 3.0 in flight gear (`GEAR_3IN`); `nacelle_mass_cg_64.py`,
    `nozzle64_hinge_root_brief.py`, `brief_g_esc_pivot_fig.py` (+ figures), the Theme N briefs,
    `docs/NACELLE_64MM_VERIFICATION.md` and the wings-nacelles WBS cite 3.0 in only;
    `tools/middle_layout_fit.py` now checks against `lg_r6_3_0in_hull_legs.stl`; the da Vinci Jr
    proto batch J slices the 3.0 in leg (assembled corner at 0.80 for the 150 mm bed);
    `docs/LANDING_GEAR_ANALYSIS.md` STL table marks the 1.5 in meshes RETIRED.  Dated plans,
    `CLAUDE-MEMORY.md` and the retirement analysis itself keep their history (labelled).
    - [ ] **NEW CLASH, exposed by the switch:** against the 3.0 in flight legs,
          `tools/middle_layout_fit.py` reports harness envelopes fouling the legs (extra-obstacle
          volume): ESC E1 flange-face drop 2,757 mm3, ESC E3 under-wheel trough 662 mm3, ESC E34
          rise 1,565 mm3, tilt feed T1 971 mm3 -- each port and starboard.  Against the retired
          1.5 in legs these read 0 (E1/E3 already failed the 2.0 mm shell gap; E34 and T1 are
          new).  Re-route these runs around the 3.0 in legs, or confirm the legs mesh station.
