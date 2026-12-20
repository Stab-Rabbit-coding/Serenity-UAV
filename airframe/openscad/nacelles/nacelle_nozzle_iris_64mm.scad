// =============================================================================
// nacelle_nozzle_iris_64mm.scad — spring-open servo iris nozzle, 64 mm (U11)
// =============================================================================
// FLATTENED at Rev U (2026-11-07) by tools/scad_flatten.py.  This file used to `include` the
// 50 mm iris (nacelle_nozzle_iris.scad) and override its parameters; the overrides are now applied and the 50 mm base
// is archived (archives/rev-T-frozen.tar.gz).  Geometry is unchanged: the render was compared
// with the pre-flatten render and the symmetric difference is 0.0000 mm3.  The 64 mm values
// below are the values in effect; "[flattened]" comments mark where an override replaced a
// base value.  Edit THIS file; there is no longer a base to keep in sync.
// =============================================================================
// Plan 2026-09-28-001 U11 / owner request 2026-10-03 ("build the 64mm nozzle
// with its servo activation").  Includes the 50 mm iris (nacelle_nozzle_iris
// .scad, Rev T3 shingled flaps, KTD3 open ball cup + spring cord + stops) and
// re-derives its RADIAL literals around the Ø64 bore.  OpenSCAD evaluates an
// override at the variable's FIRST assignment, so only LITERALS are set here;
// every derived quantity in the included file (THROAT_*, R_HINGE, PHI_*, TAB_*,
// spiral slot, ear / window azimuths) follows automatically.
//
// Re-derivation rules (each 50 mm offset preserved RELATIVE TO THE HINGE
// CIRCLE R_HINGE = BORE_R + THROAT_WALL, 27.5 -> 34.5 mm, so every proven
// clearance in the ring/flap/housing stack carries over unchanged):
//   exit radii      75 % / 105 % of BORE_R = 24.0 / 33.6 mm (plan U2/U11)
//   FLAP_LENGTH     30.0 -> 36.0: keeps the validated CLOSED flap angle,
//                   asin((34.5 - 24.0)/36.0) = 16.96 deg (50 mm: 16.96 deg);
//                   open angle asin(0.9/36) = 1.43 deg
//   pin radii       hinge + 1.5 / + 3.5 (29/31 -> 36/38): same 2.0 mm cam
//                   travel, so THETA_RING_REF_OPEN 23.75 deg stays valid
//   ring / lever /  hinge + 5.6 / + 4.5 / + 5.8 / + 4.6 / + 6.1 / + 8.1 / + 6.0
//   lug / groove /  (rim 40.1, ball cup 39.0, stop lug 40.3, groove 39.1,
//   housing         housing bore 40.6, OD 42.6, aft 40.5)
// Housing OD 85.2 sits in the 64 mm pod's NOZZLE_RING_OD 87.12 pocket with
// 0.96 mm radial clearance.  Ear tip 42.0 mm stays inside the pocket.
//
// RETENTION / SERVICE (WBS NAC-64-SVC-01, joint census 2026-10-03): the nozzle
// is the AFT LOCK of the motor-mount cartridge stack — the throat's forward
// face bears on edf_motor_mount_64mm.scad STAGE 2's aft face — and the housing
// is held in the pocket by 3 radial #2-56 screws through the pod skin into heat-
// set inserts in the housing lip (pod-side holes: nacelle_pod_64mm_tandem.scad
// nozzle_retention_holes()).  It is NOT bonded (the 50 mm lip was), so the
// nozzle comes off for cartridge service.  The 50 mm pod's sleeve-retention
// bosses are deleted at 64 mm: they reached r 30.4, inside the Ø64 bore and
// the throat liner.
//
// Forces, spring rate and servo margin are NOT scaled from 50 mm here — they
// come from tools/nozzle_servo_linkage.py with the bench load (plan U2/U8).
//
// Author: Steve Griffing, PE(CSE), CISSP-ISSEP, CEH (Stab-Rabbit-coding) —
// direction.  Re-derivation by Claude (Claude Opus 5.5, Anthropic), per
// AGENTS.md AI attribution.  Derivative of nacelle_nozzle_iris.scad (same
// author chain).  License: CERN-OHL-W-2.0 — see LICENSES/CERN-OHL-W 2.0 (SPDX-License-Identifier: CERN-OHL-W-2.0)
// =============================================================================

// S5 (2026-12-06): nozzle layout switch, same name and values as nacelle_64_scale.scad (this
// flattened file does not include it; the Makefile and tools pass -D P64_NOZ_LAYOUT).  Under F1
// the hinge sits at the canonical petal root and the flaps run to the canonical tip (Brief F).
include <../fasteners_sae.scad>   // SAE fastener table (AGENTS.md, 2026-12-12)
P64_NOZ_LAYOUT = "F1";   // S5 flip 2026-12-06 (was "F0")
assert(P64_NOZ_LAYOUT == "F0" || P64_NOZ_LAYOUT == "F1", "P64_NOZ_LAYOUT must be F0 or F1");

// ---- begin include <nacelle_nozzle_iris.scad> (inlined by scad_flatten.py) ----
// ===========================================================================
// HULL-FRAME COORDINATE STANDARD - Rev R1 (2026-06-11).  See CLAUDE.md.
//   Hull frame (canonical for ALL design artifacts): X = +port (left),
//   Y = +aft (back), Z = +dorsal (up); origin = SerenityAssembly.FCStd
//   world origin.  Primary-component STLs published to airframe/stls/
//   are stored directly in hull frame, baked by tools/bake_hull_frame.py
//   (marker 'SerenityUAV HULL-FRAME R1' in the binary STL header).
//   NEVER re-bake a mesh derived from an already-baked file.
//   This file:
//     Part-local print frame, coaxial with the nacelle duct (duct axis =
//     local +Z, intake at Z = 0).  Hull placement derives from the nacelle
//     pose (cruise = 270 deg about +X + translation; hover rotates about the
//     tilt pivot at duct Z = 83 mm).  Assembly placement VERIFY pending
//     (serenity_assembly.py).
// ===========================================================================
// nacelle_nozzle_iris.scad
// Serenity UAV Rev R2 — Nacelle Variable Nozzle, Overlapping Flap Design
// (50 mm EDF bore)
//
// REV R2 REDESIGN (2026-06-22): replaces the Rev R1 camera-iris mechanism
// (8 flat trapezoidal petals hinged on pins PARALLEL to the duct axis,
// rotating in a plane perpendicular to the flow — i.e. a true photographic
// iris diaphragm) per explicit user direction: "the nacelle nozzles need
// provide a smooth variable diameter conical exit for the thrust tube, that
// minimizes airstream turbulence, not an abrupt iris like a camera."
//
// Mechanism chosen (of three options presented to the user; this one
// selected): OVERLAPPING CURVED FLAPS, the same general topology real
// variable-area jet-engine nozzles use (e.g. convergent flap rings on
// afterburning turbofans) — each flap is hinged on a TANGENTIAL
// (circumferential) pin at the fixed throat, and extends AXIALLY downstream
// rather than sitting in a flat radial plane.  Pivoting the flap about its
// tangential hinge sweeps its trailing edge through a small range of cone
// half-angles, so the assembled ring of 8 flaps presents a continuous,
// gently-tapering CONICAL surface at every position — never a flat faceted
// diaphragm.  Rev S1 (2026-07-07) replaces the Rev R1 gear train's idler
// stage with a direct INTERNAL-ring mesh (Nozzle Drive Pinion 14T M0.5 ->
// internal 136T ring gear — see docs/NOZZLE_DRIVE_TRADE.md); the ring's
// spiral-cam coupling to the flaps is unchanged.
//
// ── Why a tangential hinge, not the old axial hinge ──────────────────────
//   Old (Rev R1): hinge pins parallel to the duct axis (local Z) -> each
//   petal swings IN a plane perpendicular to flow -> the assembled ring is a
//   flat disc with a polygonal opening (classic camera iris).  Flow sees a
//   sharp 90 deg facet at the duct exit at every position except fully open.
//   New (Rev R2): hinge pins tangential (circumferential) at the throat rim
//   -> each flap pivots so its TRAILING edge moves both inward/outward
//   (radially) AND fore/aft (axially) together -> the flap surface stays
//   close to parallel with the local flow at every position.  This is
//   exactly the kinematic difference between a camera iris and a real
//   variable-area nozzle flap ring.
//
// ── Flap pivot kinematics ──────────────────────────────────────────────────
//   Flap hinge circle radius R_HINGE = THROAT_OUTER_R = 27.5 mm (right at
//   the throat tube's OD — see THROAT geometry below).  Flap axial length
//   FLAP_LENGTH = 30 mm (Rev T5, plan 005 R1 — was 40 mm; the shorter flap
//   cuts the aft overhang and buys ~10 mm of hover ground clearance on the
//   3.0 in gear, per docs/plans/2026-08-29-005-...), hinge to trailing edge.
//   Trailing-edge exit radius as a function of flap swing angle phi (phi = 0
//   -> flap parallel to duct axis, flush extension of the throat tube;
//   phi > 0 -> flap swings inward/downstream, converging):
//     exit_r(phi) = R_HINGE - FLAP_LENGTH * sin(phi)
//   Solving for the two bore-percentage targets (CLAUDE.md: 75 % of the
//   25 mm bore radius at 0 deg/cruise tilt, 105 % at 90 deg/hover tilt) —
//   these targets (NOZZLE_CLOSED_R/NOZZLE_OPEN_R) are unchanged by the flap
//   trim per plan 005 R2/R6; only phi moves to reach them:
//     phi_closed = asin((R_HINGE - NOZZLE_CLOSED_R) / FLAP_LENGTH)
//                = asin((27.5 - 18.75) / 30) = asin(0.29167) = 16.96 deg
//     phi_open   = asin((R_HINGE - NOZZLE_OPEN_R)   / FLAP_LENGTH)
//                = asin((27.5 - 26.25) / 30) = asin(0.04167) =  2.39 deg
//   Both angles are POSITIVE (always at least slightly converging from the
//   throat) — there is no sign change to handle, unlike an earlier draft of
//   this derivation that put the hinge at the bore radius itself.  Both
//   angles are gentle (< 13 deg with the Rev T2 40 mm flap) — the flap is
//   never more than ~13 deg off the local flow direction, the actual
//   "smooth, low-turbulence" goal (halved from the old 20 mm flap's ~26 deg).
//
// ── Actuation: spiral-cam unison disc (replaces piano-wire drive posts) ───
//   A tangential-hinge flap needs an AXIAL force at a RADIALLY-offset point
//   to produce torque about its hinge (d x F about the tangential axis t-hat
//   requires d along r-hat and F along z-hat, or vice versa) — a simple
//   in-plane wire pull (as Rev R1 used) cannot do this.  Two real options:
//   (a) an axially-translating unison ring (real turbofans use this, via a
//   screwjack/cam), or (b) keep the ring ROTATING ONLY (reuse the Rev R1
//   gear train exactly as-is) and convert rotation to flap motion via a
//   SPIRAL CAM SLOT cut into the ring's face, engaged by a follower pin on
//   each flap.  (b) is simpler — no new linear actuator, no helical thread
//   on the housing bore — and is what this file implements.
//
//   Each flap carries a compound lever tab from its hinge: tab tip offset
//   (TAB_X radially outward, TAB_Z axially upstream) from the hinge line.
//   Rotating the flap by phi about its tangential hinge moves the tab tip
//   (and the small follower pin at its end) to:
//     pin_r(phi) = R_HINGE + TAB_X * cos(phi) - TAB_Z * sin(phi)
//     pin_z(phi) = HINGE_Z - TAB_X * sin(phi) - TAB_Z * cos(phi)
//   TAB_X and TAB_Z are solved (see TAB_X/TAB_Z derivation below) so that
//   pin_r stays comfortably OUTSIDE the throat tube's OD across the full
//   phi range — this is what makes the unison ring's bore able to clear the
//   throat tube while its face-cam slot still reaches the follower pins.
//
//   The ring's spiral cam slot maps ring rotation angle theta_ring (the
//   theta_ring derived from the Rev S1 chain: Stage 1 sector/Pinion-A
//   epicyclic x3.5882, Stage 2 bevel x10/14, Stage 3 drive-pinion-to-
//   internal-ring x3.5/34 — see the Ring Rotation mapping block) linearly
//   to pin_r:
//     pin_r(theta_ring) = PIN_R_REF_CLOSED
//                        + (PIN_R_REF_OPEN - PIN_R_REF_CLOSED)
//                          * theta_ring / THETA_RING_REF_OPEN
//   calibrated at the two REFERENCE points (theta_ring = 0 at 0 deg/cruise
//   tilt -> closed; theta_ring = 23.75 deg at 90 deg/hover tilt -> open —
//   Rev S1 chain, within 0.5 % of the Rev R1 figure).  The slot is cut
//   slightly beyond the full -5 deg/140 deg hard-stop range
//   (SPIRAL_ANG_LO/HI below) so the follower pin never rides off either end.
//
// ── Overlap (the "not an abrupt iris" requirement) ────────────────────────
//   FLAP_SPAN_DEG = 50 deg per flap x 8 flaps = 400 deg > 360 deg, i.e. each
//   flap overlaps its neighbour by 5 deg of arc at every swing position
//   (carried forward from the Rev R1 petal spacing — tangential-hinge
//   rotation barely changes a flap's angular width for these gentle angles,
//   so the same overlap margin still holds).  Flaps are shingled (alternate
//   flap printed/assembled on top at each seam) so the OUTER, flow-facing
//   surface stays continuous at every position — there is no facet gap to
//   open up, unlike the old iris where opening the petals opened gaps.
//   Rev T3 (2026-08-09) actually IMPLEMENTS that shingle: until then every
//   flap was carved from the same radial band, so the 5 deg overlap was an
//   interpenetration rather than a lap joint (see the FLAP_SHINGLE_GAP block
//   for the failure it caused and the master/seal fix).
//
// Three separately-printable parts, each in its own module:
//   1. nozzle_throat_and_housing() — fixed: throat tube (flow liner, with
//      the Rev S1 drive-pinion relief patch) + outer shell + 8 tangential
//      hinge bosses + connecting ribs.
//   2. unison_ring()               — rotating: Rev S1 INTERNAL 136T M=0.5
//      ring gear (meshed from inside by the Nozzle Drive Pinion), plus
//      8 spiral cam slots on its downstream face.
//   3. nozzle_flap(seal)            — one flap: tangential hinge knuckle
//      (clevis) + compound lever tab + follower pin.  Rev T3: two variants —
//      MASTER (seal = false, print x 4) and SEAL (seal = true, print x 4,
//      panel lapped FLAP_SHINGLE_GAP outboard).  Was one part x 8 before the
//      shingle was implemented.
//
// Mating interfaces (pushrod drive, Rev T — Option B):
//   Pushrod: a ball-ended rod from a fixed crank on the nacelle pivot spar
//   strokes the unison ring's single lever ear (RING_LEVER_*), rotating it
//   0..23.75 deg over 0..90 deg tilt (linkage authored in the Stage-3 pushrod
//   SCAD).  The Rev S1 internal ring gear + Nozzle Drive Pinion + entire aft
//   gear train (sector, Pinion A, bevel pair) are DELETED — see header Rev T
//   and docs/NOZZLE_DRIVE_TRADE.md Option B.
//   Nacelle exit face (hull): housing lip bonds to EDF exit duct face.
//   Hinge pins: 1/8 x 5/8 in stainless steel dowel pins (x8; was 3 x 18 mm), TANGENTIAL
//     orientation (Rev R2 change from axial).
//   Follower pins: 2 mm x 4 mm stainless steel dowel pins (x8), riding in
//     the ring's spiral cam slots — NEW (replaces the Rev R1 piano-wire
//     link ring entirely; no wire/drive-post hardware in this revision).
//
// Print specification — Throat-and-Housing:
//   Material:    CF-PETG (structural, bonded to nacelle)
//   Layers:      0.15 mm, 4 perimeters, 40 % gyroid infill
//   Orient:      Print with bonding lip face down
//
// Print specification — Unison Ring:
//   Material:    CF-PETG (ring gear teeth + cam slot walls carry load)
//   Layers:      0.15 mm, 4 perimeters, 40 % gyroid infill
//   Orient:      Print flat (gear face down) for tooth quality
//   Nozzle:      Hardened steel
//
// Print specification — Flaps (Rev T3: master x 4 AND seal x 4):
//   Material:    DuraForm PA CF (SLS), 0.115 in (2.921 mm) shell (owner 2026-12-13)
//   Orient:      REQUIRED: print FLAT -- panel normal = build Z, so the flap's span and
//                width lie in the build plane (concave/flow face down).  The thickness is
//                sized on XY modulus; any other orientation needs 0.163 in (4.13 mm)
//                (docs/NOZZLE_64MM_LOAD_STUDY.md section 8, tools/sls_print_orientation.py).
//   Quantity:    RENDER_PART "flap" x 4 (master) + "flap_seal" x 4 (seal).
//                The two differ ONLY in the panel's radial band; clevis, lever
//                tab and follower pin are identical, so they share hardware.
//   Color note:  Flow-facing (concave) face marked "TRANSLUCENT-BLUE" — use
//                translucent blue PETG filament for visual airflow
//                reference.  Convex (outer) face matches nacelle hull
//                finish (titanium grey).
//
// VERIFY (first-pass mechanical concept, not yet prototyped):
//   - TAB_X/TAB_Z and the spiral-slot radii are derived analytically from
//     the stated kinematics; confirm follower-pin travel and ring-bore
//     clearance against printed parts before relying on this geometry.
//   - The 3 connecting ribs between throat tube and outer shell (in
//     nozzle_throat_and_housing()) are a first-pass structural bridge —
//     verify they clear the drive-pinion sweep and all 8 flap hinge/cam
//     paths in the slicer.
//
// Upstream attribution (REFERENCES.md REF-CAD-001):
//   The variable-area duct-exit nozzle concept is informed by BamJr's
//   "Variable-area EDF nozzle" (Thingiverse Thing 2991269, CC BY 4.0,
//   <https://www.thingiverse.com/thing:2991269>).  Used as a mechanism /
//   kinematics reference ONLY — all geometry in this file (throat liner,
//   tangential-hinge overlapping conical flaps, unison ring gear, spiral
//   cam actuation) is original work authored for this project; no BamJr
//   geometry, mesh, or source is copied.  See REFERENCES.md [REF-CAD-001].
//
// Prior-art attribution (REFERENCES.md REF-CAD-005):
//   The Rev T3 master-flap / seal-flap arrangement — alternate flaps lapped
//   radially outboard so a circumferential flap overlap is realisable instead
//   of interpenetrating — follows the principle disclosed in E. W. Ryan and
//   G. H. Israel, Jr., "Exhaust nozzle flap seal arrangement," U.S. Patent
//   4,128,208, Dec. 5, 1978 (assigned to General Electric Co.; EXPIRED, public
//   domain — verified 2026-08-09).  Cited for the principle ONLY: that patent
//   centres its seals with a bellcrank linkage, whereas each seal flap here
//   rides its own hinge identically to a master flap.  No patent text, figure,
//   or geometry is copied.  See REFERENCES.md [REF-CAD-005].
//
// Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP
// License: CC BY 4.0  <https://creativecommons.org/licenses/by/4.0/>
// Date:    2026-05-24
// Rev:     R (2026-06-11): Rev R baseline — no geometry changes (carried forward from Rev O initial release).
// Rev:     R1 (2026-06-22): Resolved TODO.md §1.1.3.3 Crown-Pinion-to-rack
//          radius inconsistency by adding an idler gear
//          (nacelle_nozzle_idler.scad) between the Crown Pinion and this
//          ring.  Replaced the partial inner-face rack (RACK_TEETH = 22,
//          RACK_PITCH_R = 26 mm) with a full-circle external spur gear on
//          the ring's outer rim (72 T, R = 36 mm) meshed by the idler.
// Rev:     R2 (2026-06-22): Full mechanism redesign — replaced the camera-
//          iris flat-petal diaphragm with overlapping tangential-hinge
//          flaps forming a smooth conical exit, per explicit user direction
//          (see header above).  Gear train (72T ring gear, idler mesh)
//          carried forward UNCHANGED from Rev R1.
// Rev:     S1 (2026-07-07): INTERNAL ring gear conversion — flipped the
//          ring's teeth from the outer rim (72T M1.0 external) to the bore
//          (136T M0.5 internal, L-shaped section w/ separate gear band and
//          cam flange), deleting the compound idler + its housing slot
//          (the idler's teeth protruded ~10 mm past the nacelle OD — trade
//          study: docs/NOZZLE_DRIVE_TRADE.md; user decision 2026-07-07).
//          Added the drive-pinion throat relief patch (wall 2.5 -> 1.1 mm
//          over a 30 deg sector, gear-band heights only).  theta_ring
//          sweep 23.86 -> 23.75 deg (Rev S1 chain).  Flap/cam kinematics
//          unchanged.  AI contribution: Claude (Fable 5, Anthropic),
//          directed by Steve Griffing.
// Rev:     S2 (2026-07-18): follower-pin offset SIGN-BUG fix — TAB_X/TAB_Z had
//          the wrong sign, parking all 8 flap follower pins in the exhaust jet
//          (pin_r 20-24, aft of the throat) where they also could not reach the
//          ring cam, so the nozzle could not actuate.  Corrected to pin_r
//          31->35; bore restored smooth.  See the TAB_X/TAB_Z derivation block.
// Rev:     T  (2026-07-18): DRIVE ARCHITECTURE change — adopted Option B
//          (docs/NOZZLE_DRIVE_TRADE.md, user decision 2026-07-18): the internal
//          ring gear and the ENTIRE aft gear train (sector, Pinion A, bevel
//          pair, Nozzle Drive Pinion) are DELETED; the unison ring is now a
//          plain CAM-ONLY disc stroked by a PUSHROD/BELLCRANK from the pivot
//          (single lever ear, RING_LEVER_*).  Freed from the pinion mesh, the
//          ring shrinks Ø74 -> Ø66 and the housing Ø82 -> Ø71, seating inside
//          the canonical nozzle pocket instead of standing proud of the aft
//          cowl.  Follower band pulled inboard to pin_r 29->31; drive-pinion
//          throat relief removed (full 2.5 mm liner wall restored).  Staged
//          work — Stage 2 (housing outer profile to the cowl mould line),
//          Stage 3 (pushrod/bellcrank SCAD + stroke derivation), Stage 4
//          (archive the gear-train parts), Stage 5 (pod pocket, assembly,
//          docs) — tracked in the WBS.  AI contribution: Claude (Opus 4.8,
//          Anthropic), directed by Steve Griffing.
// Rev:     T3 (2026-08-09): FLAP SHINGLE implemented.  All 8 flaps had been carved
//          from one radial band, so the deliberate 5 deg inter-flap overlap was a
//          solid interpenetration — physically unbuildable, and it exported STLs
//          with coincident cylindrical surfaces (17 non-manifold edges closed /
//          12 open) that failed CI "STL Validation".  Alternate flaps are now
//          SEAL flaps lapped FLAP_SHINGLE_GAP = 0.2 mm outboard of the MASTER
//          flaps (master/seal arrangement per real variable-area nozzles); the
//          master flaps' band, the hinge circle, the hinge bosses and the housing
//          are all unchanged, so exit_r(phi) and the CLAUDE.md 75 %/105 % bore
//          targets are numerically unaffected.  Flap print count becomes 4 + 4.
//          Also exposed FLAP_PHI so each published asm STL is reproducible.
//          Found by CI, not by inspection — the header had claimed shingling since
//          Rev R2 while the geometry never implemented it.  AI contribution:
//          Claude (Opus 5, Anthropic), directed by Steve Griffing.
// Rev:     T4 (2026-09-09): RING_LEVER_AZ relocated 22.5 -> 157.5 deg, per
//          docs/NOZZLE_DRIVE_TRADE.md "DECISION AMENDMENT — hybrid A+B adopted
//          (2026-07-19)".  The drive crank now rides a nacelle sync PINION on
//          the INBOARD side of the pod, so the lever ear moves to the inboard
//          flap gap and the pushrod hugs the inboard cheek instead of crossing
//          the duct.  157.5 is a legal gap (8 flaps -> gaps at 22.5 + k*45), so
//          cam slots, flap sweep and all exit-radius kinematics are numerically
//          UNCHANGED; the solved linkage gives psi(0) = -0.36 deg so no cam
//          re-clocking is needed either (tools/nozzle_linkage_check.py).
//          AI contribution: Claude (Opus 5, Anthropic), directed by
//          Steve Griffing.

// ── Resolution ────────────────────────────────────────────────────────────────

$fn = 72;   // standard circle resolution (all rotational bodies)

// ── Polygon Helpers ───────────────────────────────────────────────────────────
//
// arc_pts(r, a1, a2, n) — n+1 points along an arc at radius r from a1 to a2.
//   Returns a list of [x, y] vectors usable in polygon().
//
function arc_pts(r, a1, a2, n) =
    [for (i = [0 : n]) let(a = a1 + i * (a2 - a1) / n) [r * cos(a), r * sin(a)]];

// annular_wedge(r_in, r_out, a1, a2, n) — closed annular-sector polygon.
//   Using polygon() for ring-gear tooth spaces avoids nested 2D CSG
//   (circle−circle−square²) which causes CGAL exponential blowup above
//   ~20 iterations (see nacelle_sector_gear.scad); the ring gear has 72.
//   n = arc-segment count per edge; inner/outer arcs wound for correct face normal.
//
function annular_wedge(r_in, r_out, a1, a2, n) =
    concat(arc_pts(r_in,  a1, a2, n),
            arc_pts(r_out, a2, a1, n));

// spiral_pts(r1, r2, a1, a2, half_w, n) — closed polygon tracing a thin
//   slot along a linear r-vs-angle spiral from (r1,a1) to (r2,a2), offset
//   by +-half_w in the RADIAL direction (a simplifying approximation —
//   exact for a constant-radius arc, slightly inexact for a spiral, but
//   negligible distortion for the gentle ~0.17 mm/deg lead used here).
//
function spiral_pts(r1, r2, a1, a2, half_w, n) =
    concat(
        [for (i = [0 : n]) let(t = i / n, r = r1 + (r2 - r1) * t - half_w, a = a1 + (a2 - a1) * t)
            [r * cos(a), r * sin(a)]],
        [for (i = [n : -1 : 0]) let(t = i / n, r = r1 + (r2 - r1) * t + half_w, a = a1 + (a2 - a1) * t)
            [r * cos(a), r * sin(a)]]
    );

// ── Core Bore / Bore-Percentage Targets ───────────────────────────────────────

// [flattened] BORE_R: value from its last assignment (override), kept at the first position
BORE_R             = 32.0;   // [mm] 50 mm EDF bore radius (airflow passage centre) —
                            //   fixed by the 50 mm EDF spec (CLAUDE.md); unchanged.
// [flattened] NOZZLE_CLOSED_R: value from its last assignment (override), kept at the first position
NOZZLE_CLOSED_R    = 24.0;   // [mm] FLOW exit radius (flap inner face) at 0 deg tilt  = 75 % of BORE_R
// [flattened] NOZZLE_OPEN_R: value from its last assignment (override), kept at the first position
NOZZLE_OPEN_R      = 33.6;   // [mm] FLOW exit radius (flap inner face) at 90 deg tilt = 105 % of BORE_R

// ── Throat Tube (fixed flow liner — carries the hinge ring) ──────────────────

THROAT_WALL      =  2.5;   // [mm] liner wall thickness (matches CF-PETG min wall)
THROAT_INNER_R   = BORE_R;             // [mm] = 25.0, flush continuation of the EDF bore
THROAT_OUTER_R   = BORE_R + THROAT_WALL; // [mm] = 27.5
THROAT_LEN       = 15.0;   // [mm] axial length, inboard face (Z=0) to hinge line

// ── Flap Pivot Geometry ────────────────────────────────────────────────────────

R_HINGE      = THROAT_OUTER_R;   // [mm] = 27.5, tangential hinge circle radius
// [flattened] FLAP_LENGTH: value from its last assignment (override), kept at the first position
FLAP_LENGTH        = P64_NOZ_LAYOUT == "F1" ? 46.6 : 36.0;  // [mm] hinge to trailing edge
                                 //   F1 (Brief F, owner 2026-11-22): 46.6 mm, flaps to the
                                 //   canonical petal tip; PHI 9.93 / -1.97 deg.  F0: 36.0.
                                 //   Rev T2 (2026-07-18): doubled 20 -> 40 per
                                 //   user direction — a longer flap sweeps the
                                 //   same exit-radius range over a smaller swing
                                 //   arc, a gentler cone / lower turbulence and
                                 //   less follower travel demand.
                                 //   Rev T5 (2026-09-08, plan 005 R1): trimmed
                                 //   40 -> 30 to cut the aft nozzle overhang and
                                 //   recover hover ground clearance (see
                                 //   docs/plans/2026-08-29-005-...). Widens the
                                 //   swing arc to PHI 2.39..16.96 deg (was
                                 //   1.79..12.64); re-verified non-locking by
                                 //   tools/nozzle_linkage_check.py.
HINGE_Z      = THROAT_LEN;       // [mm] = 15.0, hinge line Z station

// phi(exit_r) = asin((R_HINGE - exit_r) / FLAP_LENGTH) — see header derivation.
// ── Exit targets on the FLOW surface (2026-11-21, owner; WBS NAC-64-NOZ-EXIT) ──────────────
// NOZZLE_CLOSED_R / NOZZLE_OPEN_R are the radii the FLOW sees: the trailing edge of the master
// flap's INNER face.  The flap band runs from R_HINGE - t (inner) to R_HINGE (outer = hinge line),
// so after a swing phi about the hinge the inner trailing edge sits at
//     r_exit(phi) = R_HINGE - FLAP_LENGTH * sin(phi) - t * cos(phi)
// (checked against the rendered flaps: 21.61 / 31.10 mm predicted vs 21.67 / 31.09 measured at the
// old angles).  Until this date the targets were applied to the hinge line (r = R_HINGE - L sin phi)
// and the flow exit came out 67.7 % closed / 97.1 % open against the 75 % / 105 % requirement
// (docs/NOZZLE_64MM_LOAD_STUDY.md, finding 2).  Solving  L sin phi + t cos phi = R_HINGE - r_exit:
//     phi = asin((R_HINGE - r_exit) / sqrt(L^2 + t^2)) - atan(t / L)
// Closed 75 % -> 12.95 deg; open 105 % -> -2.54 deg: the open flap diverges slightly, as an exit
// larger than the 64 mm bore must.  The cam (PIN_R_REF_*, THETA_RING_REF_OPEN) is unchanged; the
// flap lever tab (TAB_X / TAB_Z below) re-derives from these angles.
PHI_FLOW_T = 0.115 * 25.4;   // [mm] = FLAP_THICKNESS (master flap band, 0.115 in), asserted equal at the end of file
PHI_CLOSED = asin((R_HINGE - NOZZLE_CLOSED_R) / sqrt(FLAP_LENGTH * FLAP_LENGTH + PHI_FLOW_T * PHI_FLOW_T))
             - atan(PHI_FLOW_T / FLAP_LENGTH);                    // = 12.95 deg (64 mm)
PHI_OPEN   = asin((R_HINGE - NOZZLE_OPEN_R)   / sqrt(FLAP_LENGTH * FLAP_LENGTH + PHI_FLOW_T * PHI_FLOW_T))
             - atan(PHI_FLOW_T / FLAP_LENGTH);                    // = -2.54 deg (64 mm)

// ── Lever Tab / Follower Pin (drives the flap from the ring's spiral cam) ────
//
// TAB_X (radial outward offset) and TAB_Z (axial upstream offset) of the
// follower-pin tip from the hinge, solved so the follower pin's radius
// pin_r(phi) stays >= PIN_R_REF_CLOSED across the full operating range
// (clearing THROAT_OUTER_R with margin, so the ring's bore can clear the
// throat tube while the spiral slot still reaches the pin) while spanning
// a PIN_R_REF_OPEN - PIN_R_REF_CLOSED range usable by the cam:
//   pin_r(phi) = R_HINGE + TAB_X*cos(phi) - TAB_Z*sin(phi)
// Solved for pin_r(PHI_OPEN) = PIN_R_REF_OPEN, pin_r(PHI_CLOSED) = PIN_R_REF_CLOSED.
// Rearranging pin_r(phi) = R_HINGE + TAB_X*cos(phi) - TAB_Z*sin(phi) gives, at
// each reference angle,  TAB_X*cos - TAB_Z*sin = (PIN_R_REF - R_HINGE)  — the
// RHS is (target radius MINUS hinge radius), a POSITIVE number here (the pin
// sits OUTBOARD of the hinge, at the ring).  The two-equation solution below
// carries that (PIN_R_REF - R_HINGE) sign.
//
// SIGN-BUG FIX (Rev S2, 2026-07-18): the prior form wrote the RHS as
// (R_HINGE - PIN_R_REF), i.e. negated — which flipped TAB_X/TAB_Z to ≈ −8,
// driving the follower pin INWARD to R≈20–24 mm and AFT to Z≈20–26 mm: into
// the core exhaust jet (bore R25) and 12–18 mm downstream of the ring, so it
// both disrupted the airflow AND never reached the ring's spiral cam slots
// (which are cut at pin_r 30–38 mm — see pin_r_at_theta / SPIRAL_R_LO/HI).
// The nozzle therefore could not actuate as drawn.  Correcting the RHS sign
// restores the header/trade-doc intent: follower at pin_r 31→35 mm, upstream
// in the housing wall, fully clear of the smooth inner bore.  (Found while
// investigating a user report of "a hook in the middle of the airflow" on
// each flap's interior face, 2026-07-18.)  AI contribution: Claude (Opus 4.8,
// Anthropic), directed by Steve Griffing.
// Rev T (2026-07-18, Option B pushrod drive): PIN_R_REF pulled INBOARD from
// 31/35 to 29/31.  With the internal ring gear deleted (see header Rev T), the
// ring no longer needs to reach the drive pinion at R30.5 — the cam is free to
// hug the throat OD (27.5).  A follower band of 29→31 mm keeps the pin just
// clear of the throat (29 − pin_r 1.0 − 0.2 clr = 27.8 > 27.5) while dropping
// the cam ring OD to ≈Ø66 (was Ø74), so it seats inside the canonical Ø65-class
// nozzle pocket (nacelle_pod_50mm_tandem.scad NOZZLE_RING_OD) instead of
// standing Ø82 proud of the aft cowl.  The lever tab lengthens slightly to map
// this shorter 2 mm follower travel onto the same PHI_OPEN..PHI_CLOSED swing.
// [flattened] PIN_R_REF_CLOSED: value from its last assignment (override), kept at the first position
PIN_R_REF_CLOSED   = 36.0;   // [mm] follower-pin radius at theta_ring = 0 (closed)
// [flattened] PIN_R_REF_OPEN: value from its last assignment (override), kept at the first position
PIN_R_REF_OPEN     = P64_NOZ_LAYOUT == "F1" ? 37.5 : 38.0;   // [mm] follower-pin radius, full stroke (open)
// F1 cam (S5, 2026-12-06): the 46.6 mm flaps swing 11.9 deg (9.93 -> -1.97) instead of 15.5, so a
// 2.0 mm follower band needed TAB_Z 9.45 mm and the tab dug 115 mm3 into the ring face.  A 1.5 mm
// band (36.0 -> 37.5) gives TAB_Z 7.06 mm (F0: 7.16) over the same 23.75 deg ring stroke; the
// spiral slot re-derives from pin_r_at_theta().  F0 unchanged.

TAB_Z = ((PIN_R_REF_OPEN - R_HINGE) - (PIN_R_REF_CLOSED - R_HINGE) * cos(PHI_OPEN) / cos(PHI_CLOSED))
        / (sin(PHI_CLOSED) * cos(PHI_OPEN) / cos(PHI_CLOSED) - sin(PHI_OPEN));
                            // [mm] =~ +8.5, axial (upstream) component of the lever tab
TAB_X = ((PIN_R_REF_CLOSED - R_HINGE) + TAB_Z * sin(PHI_CLOSED)) / cos(PHI_CLOSED);
                            // [mm] =~ +8.1, radial (outward) component of the lever tab

FOLLOWER_PIN_D   = 0.09375 * 25.4;  // [mm] 3/32 in SS dowel, ASME B18.8.2 (NAC-64-SAE-PINS 2026-12-19; was 2.0 mm)
FOLLOWER_PIN_L   = 4.0;    // [mm] follower pin length (engages the ring's slot pocket)
TAB_TIP_LIFT     = 0.5;    // [mm] tab tip set aft of the pin root (ring-face clearance, 2026-11-21)

// pin position as a function of swing angle phi (used for BOTH the flap's
// own pin placement and, via the theta_ring mapping below, the ring's
// spiral slot — single source of truth, see header).
function flap_pin_r(phi) = R_HINGE + TAB_X * cos(phi) - TAB_Z * sin(phi);
function flap_pin_z(phi) = HINGE_Z - TAB_X * sin(phi) - TAB_Z * cos(phi);

// ── Ring Rotation <-> Pin Radius Mapping ──────────────────────────────────────
//
// Rev T (2026-07-18): the ring is now stroked by a PUSHROD / BELLCRANK from the
// nacelle pivot (docs/NOZZLE_DRIVE_TRADE.md Option B), NOT a gear train — the
// entire aft gear chain (sector, Pinion A, bevel pair, Nozzle Drive Pinion,
// internal ring gear) is deleted.  The pushrod linkage is sized (Stage 3, in
// the pushrod SCAD) so that nacelle tilt 0 → 90° rotates this ring through the
// SAME theta_ring = 0 → 23.75° stroke the cam spiral was cut for — so the cam
// geometry below is unchanged in principle, only the drive upstream of the ring
// differs.  Because the linkage carries its own mechanical stops, the cam no
// longer needs the wide over-travel the gear chain's −5°/140° tilt stops
// implied; the spiral is trimmed to the operating stroke plus a small margin.
//   0 deg nacelle tilt (cruise)  -> theta_ring =  0.00 deg -> closed
//   90 deg nacelle tilt (hover)  -> theta_ring = 23.75 deg -> open
THETA_RING_REF_OPEN = 23.75;   // [deg] ring stroke over 0→90° tilt (linkage-set)
SPIRAL_MARGIN_DEG   =  2.0;    // [deg] extra arc past each operating end
SPIRAL_ANG_LO =  0.00 - SPIRAL_MARGIN_DEG;              // [deg] = -2.00
SPIRAL_ANG_HI = THETA_RING_REF_OPEN + SPIRAL_MARGIN_DEG; // [deg] = 25.75
                            //   (27.75° total slot arc; adjacent 45°-spaced
                            //   slots clear each other easily at this reduced
                            //   radial band)

function pin_r_at_theta(theta_ring) =
    PIN_R_REF_CLOSED + (PIN_R_REF_OPEN - PIN_R_REF_CLOSED) * theta_ring / THETA_RING_REF_OPEN;

SPIRAL_R_LO = pin_r_at_theta(SPIRAL_ANG_LO);   // [mm] follower-pin radius at the slot's closed end
SPIRAL_R_HI = pin_r_at_theta(SPIRAL_ANG_HI);   // [mm] follower-pin radius at the slot's open end
SPIRAL_SLOT_W = FOLLOWER_PIN_D + 0.4;          // [mm] slot width, 0.2 mm/side clearance
SPIRAL_SLOT_DEPTH = 3.0;                       // [mm] pocket depth cut into ring face

// ── Brief N option N1: screwed bronze cam-slot wear plate (owner 2026-12-13) ───
// The follower pins bear on a C510 phosphor-bronze plate, not on the printed PA CF.
// The ring's cam face is lowered by the plate thickness; the plate (same annulus, the
// same eight spirals from pin_r_at_theta) restores it.  Below the plate the printed slot
// is widened WP_RELIEF per side so a pin never touches the nylon.  Attachment, owner
// "N1 screwed": 2 x 1/16 in stainless dowels (press in the ring, slip in the plate) and
// 3 x #0-80 SHCS inserted from the ring's INBOARD face, through clearance holes, into
// threads tapped in the bronze.  Heat-set inserts were rejected: the 0.181 in (4.6 mm) radial band
// leaves no room for the 0.079 in (2.0 mm) boss-wall rule; no threaded boss sits in the nylon.
// Life: 100,000 strokes per nozzle, OWNER SPECIFICATION (Brief N, WBS NAC-64-NOZ-LIFE).
WEAR_PLATE    = true;
WP_T          = 0.0625 * 25.4;    // [mm] 1/16 in C510 sheet (stock gauge, 1.5875 mm)
WP_FIT        = 0.1;              // [mm] radial clearance, plate to bore / rim. Basis: assembly fit, 0.004 in per side
                                  // between a laser-cut bronze edge and an SLS face (ESTIMATE; trim at fit-up if tight)
WP_RELIEF     = 0.4;              // [mm] per-side slot widening in the ring below the plate. Basis: larger than the
                                  // 0.3 mm per-side slop at the 0.102 in replacement limit, so a worn pin never bears on nylon
function wp_hole_r() = (CAM_FLANGE_INNER_R + RING_OUTER_R) / 2;   // [mm] hole circle, mid-band
WP_SCREW_AZ   = [34.4, 169.4, 259.4];   // [deg] mid-gap between slots (i*45 + 34.4)
WP_DOWEL_AZ   = [79.4, 304.4];          // [deg] two more gaps, unequal spacing keys the plate
WP_DOWEL_D    = 0.0625 * 25.4;    // [mm] 1/16 in stainless dowel
WP_DOWEL_PRESS = WP_DOWEL_D + 0.05;     // [mm] SLIP bore in the printed ring (Brief P, P3, owner 2026-12-14): no press-fit
                                        // hoop stress on the 0.54 mm wall beside the cord groove; the plate captures the dowel.
                                        // Name kept for the tools that read it. Basis: 0.002 in diametral running clearance.
WP_DOWEL_SLOT = 0.25;                   // [mm] radial slot length in the bronze (Brief P, P2): 0.010 in. Basis: thermal
                                        // mismatch 0.0055 in (0.14 mm) between dowels, ESTIMATE (PA CF CTE UNVERIFIED).
WP_DOWEL_SLIP = WP_DOWEL_D + 0.05;      // [mm] slip hole in the bronze (cut to size)
WP_CB_FLOOR   = 1.60;             // [mm] SHCS counterbore floor above the inboard face (see unison_ring)
WP_DOWEL_DEPTH = 3.3;             // [mm] dowel depth below the plate: a 3/16 in (4.76 mm) dowel bottomed in the bore
                                  // ends 0.005 in (0.13 mm) below the cam face (4.76 - 1.59 = 3.18 + 0.13)

// ── Flap Geometry ──────────────────────────────────────────────────────────────

N_FLAPS         =  8;       // [count] number of nozzle flaps
FLAP_SPAN_DEG   = 50.0;     // [deg] angular span per flap (45 deg + 5 deg overlap)
FLAP_THICKNESS  =  0.115 * 25.4;  // [mm] 0.115 in (2.921 mm) flap shell, owner 2026-12-13: stiffness-sized to
                            // a 0.0067 in (0.17 mm) tip deflection under the refined-CFD load,
                            // PA CF printed FLAT (docs/NOZZLE_64MM_LOAD_STUDY.md section 8); was 2.5
HINGE_PIN_D     =  0.125 * 25.4;  // [mm] 1/8 in SS dowel, ASME B18.8.2 (NAC-64-SAE-PINS 2026-12-19; was 3.0 mm)
HINGE_BORE_D    =  HINGE_PIN_D + 0.2;  // [mm] clearance bore, 0.2 mm diametral clr (3.375)
HINGE_KNUCKLE_W =  6.0;     // [mm] width (tangential) of each hinge knuckle half

// ── Shingle (master / seal flap alternation) — Rev T3 ─────────────────────────
//
// Rev T3 (2026-08-09): the 5 deg overlap above is only realisable if alternate
// flaps sit at DIFFERENT radii.  8 flaps x FLAP_SPAN_DEG 50 = 400 deg of arc on
// a 360 deg circle, so with every flap carved from the same radial band
// (R_HINGE-FLAP_THICKNESS .. R_HINGE) each neighbouring pair overlapped by 5 deg
// IN THE SAME MATERIAL — the parts interpenetrated.  That is physically
// impossible in hardware, and in the exported mesh the two coincident
// cylindrical surfaces produced edges shared by four facets (17 on the closed
// asm, 12 on the open), so trimesh reported the STL non-watertight AND
// mesh.split() returned zero bodies, defeating validate_stls.py's multi-body
// fallback.  (Found 2026-08-09 by CI "STL Validation"; the header's Overlap
// section had specified shingling since Rev R2 but the geometry never
// implemented it.)
//
// Fix — the master/seal flap arrangement real variable-area jet nozzles use:
//   * EVEN-index flaps ("master") keep the ORIGINAL band, unchanged.  All the
//     published exit-radius kinematics (exit_r = R_HINGE - FLAP_LENGTH*sin(phi),
//     and hence the CLAUDE.md 75 %/105 % bore-percentage targets) are defined by
//     these flaps and are therefore NUMERICALLY UNCHANGED by this revision.
//   * ODD-index flaps ("seal") are carved from a band FLAP_SHINGLE_GAP outboard
//     of the master band, so they lap OVER the master flaps' outer surface and
//     close the 40 deg gap between adjacent masters from outside — the standard
//     arrangement, which keeps the master flaps' inner surface as the
//     flow-facing boundary rather than putting a seal in the airstream.
//   * Both types keep an IDENTICAL hinge clevis on the local origin, so all 8
//     still pivot on the same R_HINGE circle and straddle the same unmodified
//     hinge bosses in nozzle_throat_and_housing().  No housing change.
//
// Consequence for printing: the flap is no longer one part x8.  It is now
// master x4 + seal x4 (see RENDER_PART "flap" / "flap_seal").
FLAP_SHINGLE_GAP = 0.2;     // [mm] radial running clearance between the master
                            //   flap's outer surface and the seal flap's inner
                            //   surface (matches the 0.2 mm/side running fit used
                            //   at the hinge clevis and the cam follower)

// ── Ring (Unison Disc) Dimensions — Rev T CAM-ONLY ring (pushrod drive) ───────
//
// Rev T (2026-07-18): Option B (docs/NOZZLE_DRIVE_TRADE.md, user decision
// 2026-07-18).  The internal ring GEAR (Rev S1 136T M0.5) and the entire aft
// gear train are DELETED — the ring is now a plain cam disc rotated by a
// PUSHROD/BELLCRANK from the nacelle pivot (linkage authored in the Stage-3
// pushrod SCAD).  Freed from meshing the drive pinion at R30.5, the ring drops
// from Ø74 to ≈Ø66, seating inside the canonical Ø65-class nozzle pocket rather
// than standing Ø82 proud of the aft cowl (the whole point of the switch).
//
// The ring is now a simple FLAT annular disc (no L-section gear band):
//   • Cam flange (full height Z 0..RING_H): annulus from CAM_FLANGE_INNER_R out
//     to RING_OUTER_R, carrying the 8 spiral cam slots on its outboard face
//     (pin_r spans 29..31 — see PIN_R_REF_* above).
//   • Rim pilots in the housing bore (0.5 mm running clearance), as before.
//   • Pushrod lever: one radial ear on the rim (RING_LEVER_*) with a ball-end
//     socket for the pushrod — the single drive input (replaces 136 teeth).

RING_H        =  8.0;        // [mm] total axial height (unchanged)

// Cam-slot radial envelope (drives the ring OD).  slot_out ≈ SPIRAL_R_HI +
// half-width; rim adds a thin pilot land.  slot_in stays > THROAT_OUTER_R.
// [flattened] RING_OUTER_R: value from its last assignment (override), kept at the first position
RING_OUTER_R       = 40.1;        // [mm] rim OD ≈ Ø66.2 (was 37.0/Ø74); seats in the
                             //   Ø≈68 nozzle pocket (pod NOZZLE_RING_OD, Stage 5)
// [flattened] CAM_FLANGE_INNER_R: value from its last assignment (override), kept at the first position
CAM_FLANGE_INNER_R = 35.5;   // [mm] cam-flange inner radius (clears throat OD
                             //   27.5 by 1.0; slot_in = 29 − 1.2 = 27.8 > 27.5)

// ── Pushrod lever (single drive input; replaces the internal ring gear) ──────
// [flattened] RING_LEVER_AZ: value from its last assignment (override), kept at the first position
RING_LEVER_AZ    = 292.5;  // [deg] azimuth of the lever ear.  Flap gaps sit at
                          //   22.5 + k*45 (8 flaps), so 157.5 is a legal gap and
                          //   the ear still clears all 8 cam slots and the flap
                          //   sweep exactly as 22.5 did.
                          //   RELOCATED 22.5 -> 157.5 (2026-07-19 amendment,
                          //   docs/NOZZLE_DRIVE_TRADE.md "DECISION AMENDMENT —
                          //   hybrid A+B adopted"): the drive crank now lives on
                          //   the nacelle-mounted sync PINION on the INBOARD
                          //   side of the pod, so putting the ear in the inboard
                          //   flap gap lets the pushrod hug the inboard cheek
                          //   instead of crossing the duct.
                          //   The cam slots need NO re-clocking for this move:
                          //   the solved linkage gives psi(0 deg tilt) = -0.36
                          //   deg, i.e. essentially zero ring rotation at the
                          //   closed/cruise reference pose (tools/
                          //   nozzle_linkage_check.py, default run).
RING_LEVER_W    =  5.0;   // [mm] lever ear tangential width
                          // (RING_LEVER_R is defined below, in the "Servo
                          //   push-only drive" block — it is a live dimension
                          //   again as of 2026-09-29, not a historical one.)

// ── Servo drive, ball-cup pushrod (2026-09-28/29, docs/NOZZLE_DRIVE_TRADE.md "DECISION
//    AMENDMENT — servo drive (2026-09-28)"; plan
//    docs/plans/2026-09-28-001-feat-nacelle-nozzle-servo-drive-plan.md U3) ─────
// OPENING ROTATES THE RING CLOCKWISE (negative world azimuth): the cam slots are
// cut with radius rising with ring-local angle (spiral_pts), so the flap pin
// only reaches the open-end radius when the ring turns by -THETA_RING_REF_OPEN.
// The ear therefore sweeps az 157.5 (75 %, closed) -> 133.75 (105 %, open).
//
// FAIL-OPEN BY CONSTRUCTION: this restores the ORIGINAL (pre-2026-09-28)
// ball-and-pushrod geometry (RING_LEVER_R, RING_BALL_D, the COTS M3 ball
// stud already in the BOM) — a rigid rod from the servo's own crank drives
// the ring through a proven chord/angle relationship, the SAME math family
// `tools/nozzle_linkage_check.py` already solved for this ring.  The single
// change from the pre-Option-A design: the ring-side ball SOCKET is now an
// OPEN CUP (a hemisphere plus a clear exit channel — see the "Pushrod ball
// cup" comment below), not a captured sphere.  A rigid PUSH-only rod can
// press the ball into the cup, but nothing holds the ball IN the cup when
// the rod is not pushing — the exact mechanism an OHV valve-train pushrod
// cup uses.  A dead, unpowered, or SEIZED servo therefore cannot hold the
// ring closed: the spring cord (below) simply lifts the ball out of the
// open cup and drives the ring to 105 %.  (A CAPTURED socket, or a pull-only
// slot, both fail this: either can hold the ring at whatever position the
// rod stopped at — owner-approved correction 2026-09-28.)
//
// HISTORY OF THIS SECTION (for the record — do not repeat these dead ends):
// 2026-09-28 first cut: a "pull-only slotted ear" — rejected same day, a
//   seized pull link still blocks the ring paying out toward open.
// 2026-09-28 second cut: a push-only WIRE tangent to the ear's flat flank —
//   kinematically broken (a fixed point contacting a ROTATING FLAT FACE is
//   only coincident with it at one angle, not a continuous range; verified
//   2026-09-29 when the wire's required contact radius ran past the ear's
//   own tip near both ends of the stroke) AND still required a window clear
//   through the housing's outer (mould-line) wall to reach the ear at all.
// 2026-09-29 (this revision): an open-cup pushrod restores continuous,
//   already-solved proportional kinematics AND keeps the fail-open property,
//   at the cost of the SAME housing window the pre-Option-A pushrod always
//   needed (see HOUSING_OUTER_R note: "ear never stands proud of the housing
//   OD" already assumed one) — accepted as a small fairing-covered actuator
//   slot at the inboard flap gap, consistent with how real variable-nozzle
//   linkages (e.g. REF-CAD-001) cross their cowl.  Flagged in plan U4/U8 for
//   the pushrod-clearance bench check the pre-Option-A design also deferred.
//
// Ear sweeps az 157.5 (75 %, closed) -> 133.75 (105 %, open); opening rotates
// the ring CLOCKWISE (the cam slots are cut with radius rising with
// ring-local angle, spiral_pts).
//
// HARD STOPS are additive lugs on the housing's inner wall, just outside the
// ear's normal sweep, so the ear only reaches them on overtravel.
// [flattened] RING_LEVER_R: value from its last assignment (override), kept at the first position
RING_LEVER_R       = 39.0;   // [mm] radial reach of the ball-cup centre on the
                           //   ear (moment arm for the push-rod) — restores the
                           //   ORIGINAL (pre-2026-09-28) pushrod geometry.
RING_BALL_D      =  3.0;   // [mm] COTS ball-stud ball: Du-Bro #2-56 threaded ball link (DUB181), ball dia VERIFY (BOM BALLSTUD-M3),
                           //   same physical part the pre-Option-A pushrod used.
EAR_HALF_ANG     = RING_LEVER_W / 2 / (RING_OUTER_R + 0.5) * 180 / PI;
                           // [deg] = 4.26, ear flank half-angle at the housing bore
// [flattened] STOP_LUG_R: value from its last assignment (override), kept at the first position
STOP_LUG_R         = 40.3;   // [mm] stop-lug projection radius: housing bore
                           //   (33.6) inward to here.  Clears the plain ring
                           //   rim (33.1) by 0.2 mm; engages the ear (tip 35.0)
                           //   comfortably.
STOP_LUG_HALF_ANG =  1.5;  // [deg] each stop lug's own angular half-width
AZ_CLOSED        = RING_LEVER_AZ;                         // [deg] 157.5
AZ_OPEN          = RING_LEVER_AZ - THETA_RING_REF_OPEN;    // [deg] 133.75
WIN_AZ_CLOSED_EDGE = AZ_CLOSED + EAR_HALF_ANG;              // [deg] 161.76, 75 % stop
WIN_AZ_OPEN_EDGE   = AZ_OPEN   - EAR_HALF_ANG;              // [deg] 129.49, 105 % stop
// Opening-spring cord (Dyneema, Ø0.5) on a rim groove below the cam slots.
// Anchored ring-side to the knot below; housing-side to a fixed rib on the
// housing's OWN inner wall (SPRING_ANCHOR_*), well clear of the ball-rod
// window on the OPPOSITE side of the ring.
// [flattened] SPRING_GROOVE_R: value from its last assignment (override), kept at the first position
SPRING_GROOVE_R    = 39.1;   // [mm] groove root radius (rim 33.1, depth 1.0)
SPRING_GROOVE_W  =  1.2;   // [mm] groove axial width
SPRING_GROOVE_Z  =  3.0;   // [mm] groove centre, 0.118 in. Was 1.5: moved 2026-12-13 (Brief N1 close-out review) so the
                           // wear-plate SHCS counterbores (Z 0..1.6) no longer break into the cord groove; the
                           // housing anchor rib follows this value.  Cam slots occupy Z 5..8; dowel bores stay
                           // inside r 38.6, clear of the groove root r 39.1.
SPRING_CORD_D    =  0.5;   // [mm] cord diameter
SPRING_CORD_R    = SPRING_GROOVE_R + SPRING_CORD_D / 2;   // [mm] cord centre
// [flattened] SPRING_ANCHOR_AZ: value from its last assignment (override), kept at the first position
SPRING_ANCHOR_AZ = 112.5;  // [deg] fixed housing-side anchor azimuth — the flap
                           //   gap diametrically OPPOSITE the lever ear
                           //   (157.5 + 180), clear of the ball-rod window
// [flattened] SPRING_ANCHOR_R0: value from its last assignment (override), kept at the first position
SPRING_ANCHOR_R0   = 40.3;   // [mm] anchor rib inner (free) radius — the cord
                           //   loops and knots around this rib's inner edge
SPRING_ANCHOR_HALF_ANG = 1.2;   // [deg] anchor rib angular half-width
CORD_ANCHOR_D    =  1.0;   // [mm] radial anchor hole through the rim at the ear
CORD_KNOT_D      =  2.2;   // [mm] knot counterbore on the ring's inner face

// ── Outer Housing Dimensions ──────────────────────────────────────────────────
// Rev T: bore shrinks to clear the Ø66 cam ring; outer wall 2.0 mm (piloting
// shell, non-primary) → Ø≈70, recessed into the Ø72 pocket.  Stage 2 will
// taper/ovalise the outer wall to follow the canonical cowl mould line.
// [flattened] HOUSING_INNER_R: value from its last assignment (override), kept at the first position
HOUSING_INNER_R    = 40.6;   // [mm] bore radius (ring Ø66.2 + 0.5 mm/side clr)
// [flattened] HOUSING_OUTER_R: value from its last assignment (override), kept at the first position
HOUSING_OUTER_R    = 42.6;   // [mm] outer radius (OD ≈ 71.2 mm; was 41.0/Ø82) —
                            //   set by the hinge-boss envelope (≈R34.7), the
                            //   binding hard point (see module note)
// [flattened] HOUSING_AFT_R: value from its last assignment (override), kept at the first position
HOUSING_AFT_R      = 40.5;   // [mm] outer radius at the aft face (Z=THROAT_LEN):
                            //   the shell tapers HOUSING_OUTER_R→HOUSING_AFT_R
                            //   aft of the ring to follow the cowl's aft
                            //   narrowing; hinge bosses may stand slightly proud
                            //   of this at the exit lip (they carry the flaps)
// [flattened] HOUSING_LIP_H: value from its last assignment (override), kept at the first position
HOUSING_LIP_H    = 0.0;   // [mm] forward bonding lip depth (bonds to nacelle
                            //   exit face; lip OD matches EDF duct exit OD)

// (Rev T: the Rev S1 drive-pinion relief pocket is DELETED with the gear train —
// no pinion sweeps the throat wall any more, so the liner is full 2.5 mm wall.)

// Connecting ribs (throat tube <-> outer shell, structural bridge — VERIFY,
// first-pass concept, see header):
// [flattened] RIB_W: value from its last assignment (override), kept at the first position
RIB_W            = 0.0;    // [mm] tangential width of each rib
RIB_N    =  3;       // [count] number of ribs
RIB_ANG_OFFSET = 22.5;   // [deg] angular offset from flap centrelines (avoids
                          //   blocking any flap's hinge/cam path)

// ── Module: nozzle_throat_and_housing() ───────────────────────────────────────
//
// Fixed assembly, printed as one part:
//   - Throat tube: ID = 2*BORE_R = 50 mm (flush continuation of the EDF
//     bore), OD = 2*THROAT_OUTER_R = 55 mm, Z = 0..THROAT_LEN.
//   - 8 tangential hinge bosses at Z = HINGE_Z, radius R_HINGE, spaced
//     360/N_FLAPS apart — each a central lug with a tangential through-bore
//     for the 3 mm hinge pin (flap clevis straddles it, see nozzle_flap()).
//   - Outer shell (Rev T): OD = 2*HOUSING_OUTER_R ≈ 71 mm, bore =
//     2*HOUSING_INNER_R ≈ 67 mm (cam-only unison ring rides inside),
//     Z = 0..THROAT_LEN, bonding lip at the inboard face.  Aft of the ring
//     (Z > RING_H) the outer wall tapers to HOUSING_AFT_R to follow the
//     canonical cowl's aft narrowing (Stage 2, Rev T).
//   - RIB_N ribs bridging throat-tube OD to outer-shell bore at a single
//     axial station, offset from the flap centrelines.
//
//   BINDING ENVELOPE (Rev T): the tangential hinge bosses reach ≈R34.7
//     (Ø69.4) at the hinge station Z=HINGE_Z — wider than the cam ring
//     (Ø66) or the shell bore, so they, not the ring, now set the minimum
//     nozzle OD.  Fully ovalising the housing to the cowl mould line (and
//     resolving the hinge-boss vs aft-cowl clearance) needs the assembly
//     part-local→hull transform — deferred VERIFY (serenity_assembly.py).
//
//   Origin: centre of inboard (nacelle-side) face, Z = 0.
// Annular sector [az0, az1] x [r0, r1] x [z0, z1] (az in degrees, az1 > az0).
module nz_wedge(az0, az1, r0, r1, z0, z1) {
    n = max(2, ceil((az1 - az0) / 2));
    translate([0, 0, z0])
        linear_extrude(height = z1 - z0)
            polygon(concat(
                [for (i = [0 : n]) let(a = az0 + (az1 - az0) * i / n) [r1 * cos(a), r1 * sin(a)]],
                [for (i = [n : -1 : 0]) let(a = az0 + (az1 - az0) * i / n) [r0 * cos(a), r0 * sin(a)]]));
}

module nozzle_throat_and_housing() {
    union() {
        difference() {
            union() {
                // ── Outer shell main body (Rev T: ring-region cylinder + aft
                //    taper toward the cowl mould line) ─────────────────────────
                cylinder(h = RING_H, r = HOUSING_OUTER_R);
                translate([0, 0, RING_H])
                    cylinder(h = THROAT_LEN - RING_H,
                             r1 = HOUSING_OUTER_R, r2 = HOUSING_AFT_R);

                // Inboard bonding lip: shoulder against nacelle exit face
                translate([0, 0, -HOUSING_LIP_H])
                    difference() {
                        cylinder(h = HOUSING_LIP_H, r = HOUSING_OUTER_R);
                        cylinder(h = HOUSING_LIP_H + 0.1, r = THROAT_OUTER_R);
                    }

                // ── Throat tube ────────────────────────────────────────────────
                cylinder(h = THROAT_LEN, r = THROAT_OUTER_R);

                // ── Connecting ribs ──────────────────────────────────────────────
                for (i = [0 : RIB_N - 1]) {
                    rotate([0, 0, i * 360 / RIB_N + RIB_ANG_OFFSET])
                        translate([THROAT_OUTER_R - 0.1, -RIB_W / 2, 0])
                            cube([HOUSING_INNER_R - THROAT_OUTER_R + 0.2, RIB_W, THROAT_LEN]);
                }

                // ── Tangential hinge bosses (central lug, ×8) ────────────────────
                // Built OUTWARD ONLY from the throat tube's OD (boss centre
                // offset to BOSS_OD/2 - 1.0 mm beyond R_HINGE, i.e. only
                // 1 mm of overlap into the existing tube wall for fusion) —
                // a boss simply CENTRED on R_HINGE (as in an earlier draft)
                // dips to R_HINGE - BOSS_OD/2 = 23.4 mm, INSIDE the
                // THROAT_INNER_R = 25 mm bore, and the throat-bore cut below
                // then slices off that inward dip, severing the boss from
                // the tube entirely (found 2026-06-22 via mesh verification
                // — the boss came out as a disconnected floating body).
                // The hinge pin axis itself stays exactly at R_HINGE
                // (unchanged — required by the flap kinematics derivation
                // above); only the boss's OWN material is shifted outward —
                // the existing tube wall (solid from THROAT_INNER_R=25 to
                // THROAT_OUTER_R=27.5) already provides the bore's inner
                // bearing surface "for free."
                // Rev T5b (2026-09-09, plan 005 R4): wall trimmed 2.5mm/side
                // (+5.0 OD) -> 1.5mm/side (+3.0 OD), the minimum this repo's
                // FDM practice treats as reliable (>=3 perimeters at 0.4mm
                // nozzle, matches the flap-shingle "effectively solid at
                // 2.5mm + 3x0.4mm perimeters" precedent scaled down for this
                // much smaller, lighter-loaded pin joint). This cuts the
                // mould-line overshoot from 6.1mm to ~4.1mm worst-case (see
                // tools/nacelle_housing_profile.py --check) but CANNOT reach
                // zero: the inner-fusion formula below holds the boss's inner
                // edge fixed at R_HINGE - 1.0 regardless of OD, so even a
                // notional zero-wall bore (OD = HINGE_BORE_D = 3.2mm) still
                // reaches outer edge R_HINGE - 1.0 + 3.2 = 29.7mm, which
                // already exceeds the canonical shell's ~28.55mm worst-case
                // radius at this station by 1.15mm. R_HINGE=27.5 is fixed by
                // the flap kinematics (R2 invariant) and itself leaves only
                // ~1.05mm clearance to the canonical mould line here -- this
                // residual is a genuine hinge-circle-vs-mould-line conflict,
                // not a boss-sizing problem, and is accepted per plan 005 R7
                // (WBS Sec 1.1.3). Do not shrink the wall further chasing an
                // unreachable zero -- the remaining ~4mm buys nothing once
                // the wall drops below print-integrity margin.
                HINGE_BOSS_OD = HINGE_BORE_D + 3.0;
                HINGE_BOSS_X_CEN = R_HINGE + HINGE_BOSS_OD / 2 - 1.0;
                for (i = [0 : N_FLAPS - 1]) {
                    rotate([0, 0, i * 360 / N_FLAPS]) {
                        translate([HINGE_BOSS_X_CEN, 0, HINGE_Z])
                            rotate([90, 0, 0])
                                cylinder(h = HINGE_KNUCKLE_W, d = HINGE_BOSS_OD, center = true);
                    }
                }
            }

            // ── Throat bore — full length, flush with EDF bore ─────────────────
            translate([0, 0, -0.1])
                cylinder(h = THROAT_LEN + 0.2, r = THROAT_INNER_R);

            // ── Unison ring bore — clears RING_OUTER_R inside the outer shell ──
            // Stops at RING_CAVITY_Z_HI, NOT at THROAT_LEN: the ring itself
            // only occupies Z = 0..RING_H = 8 mm, so hollowing the shell out
            // to HOUSING_INNER_R = 37.5 mm any further than necessary would
            // reach into the hinge-boss region (Z ~10.9..19.1, radius up to
            // ~34.7 mm, both INSIDE 37.5 mm) and scoop the bosses out from
            // under the tube — found 2026-06-22 via mesh verification (the
            // bosses came out as disconnected floating bodies, severed at
            // exactly this cut's Z end).  1 mm margin past the ring height.
            RING_CAVITY_Z_HI = RING_H + 1.0;   // [mm] = 9.0
            // Rev S1 BUG FIX: this cut used to be a FULL cylinder of radius
            // HOUSING_INNER_R — which also swallowed the throat tube (r
            // 25..27.5) over the whole cavity height, deleting the flow
            // liner's first 9 mm in every previously published throat STL
            // (verified by cross-section: no material at r < 37.5, Z 0..9).
            // The cavity is now ANNULAR: from just outside the throat tube
            // OD out to the housing bore, so the liner survives and the
            // unison ring (cam-flange inner R 29.0) rides around it.
            translate([0, 0, -HOUSING_LIP_H - 0.1])
                linear_extrude(height = RING_CAVITY_Z_HI + HOUSING_LIP_H + 0.1)
                    difference() {
                        circle(r = HOUSING_INNER_R);
                        circle(r = THROAT_OUTER_R);
                    }

            // (Rev T: the Rev S1 drive-pinion throat relief pocket is DELETED
            // with the gear train — no pinion sweeps the throat wall now, so the
            // liner keeps its full 2.5 mm wall all the way round.)

            // ── Hinge pin through-bores (tangential, ×8) ─────────────────────────
            for (i = [0 : N_FLAPS - 1]) {
                rotate([0, 0, i * 360 / N_FLAPS]) {
                    translate([R_HINGE, 0, HINGE_Z])
                        rotate([90, 0, 0])
                            cylinder(h = HINGE_KNUCKLE_W + 0.2, d = HINGE_BORE_D, center = true);
                }
            }

            // ── 2026-09-29 pushrod-access window ──────────────────────────────
            // The ear (tip RING_LEVER_R+RING_BALL_D = 35.0) sweeps past the
            // housing bore (33.6) by design — "ear never stands proud of the
            // housing OD (35.6)" already assumed this.  A small fairing-
            // covered slot lets the rigid push-rod reach the ball cup from
            // outside, spanning exactly the ear's stop-to-stop sweep (no
            // wider): plan U4/U8 sizes and verifies the fairing.
            nz_wedge(WIN_AZ_OPEN_EDGE, WIN_AZ_CLOSED_EDGE,
                     HOUSING_INNER_R - 0.5, HOUSING_OUTER_R + 1.0,
                     -0.1, RING_CAVITY_Z_HI);
        }

        // ── 2026-09-29 additive stop lugs + spring anchor rib ─────────────────
        // All three project INWARD from the housing's own inner wall into
        // the pre-existing open annular bore, so they are unioned onto the
        // differenced housing (below), not cut into it.  The stop lugs sit
        // just OUTSIDE the window above (in solid housing territory), so the
        // ear only reaches them on overtravel past its normal stop-to-stop
        // sweep.
        nz_wedge(WIN_AZ_CLOSED_EDGE, WIN_AZ_CLOSED_EDGE + 2 * STOP_LUG_HALF_ANG,
                 STOP_LUG_R, HOUSING_INNER_R, 0, RING_H);
        nz_wedge(WIN_AZ_OPEN_EDGE - 2 * STOP_LUG_HALF_ANG, WIN_AZ_OPEN_EDGE,
                 STOP_LUG_R, HOUSING_INNER_R, 0, RING_H);
        // Spring-cord housing-side anchor rib (opposite the lever ear) — a
        // narrow radial rib fused to the housing bore wall, same pattern as
        // the stop lugs above; the cord loops and knots around its free
        // (inner) edge at SPRING_ANCHOR_R0.
        nz_wedge(SPRING_ANCHOR_AZ - SPRING_ANCHOR_HALF_ANG,
                 SPRING_ANCHOR_AZ + SPRING_ANCHOR_HALF_ANG,
                 SPRING_ANCHOR_R0, HOUSING_INNER_R,
                 SPRING_GROOVE_Z - SPRING_GROOVE_W / 2 - 0.5,
                 SPRING_GROOVE_Z + SPRING_GROOVE_W / 2 + 0.5);
    }
}

// ── Module: unison_ring() ─────────────────────────────────────────────────────
//
// Rotating unison disc — Rev T CAM-ONLY ring (no gear teeth).  A flat annular
// disc carrying N_FLAPS spiral cam slots on its outboard face plus ONE radial
// pushrod lever ear on the rim.  The pushrod (Stage-3 SCAD) strokes the ear,
// rotating the ring through theta_ring = 0..23.75° as the nacelle tilts 0..90°;
// each flap's follower pin rides one slot, so ring rotation sweeps the slot's
// local radius under the pin and (via the flap's lever tab) rotates the flap
// about its tangential hinge — see header for the kinematic derivation.
//
//   Flat section (see Ring Dimensions block):
//     annulus CAM_FLANGE_INNER_R..RING_OUTER_R, full height Z 0..RING_H;
//     8 spiral cam slots pocketed into the outboard face (Z RING_H, depth
//     SPIRAL_SLOT_DEPTH); one lever ear standing off the rim at RING_LEVER_AZ.
//
//   Origin: centre of inboard face, Z = 0; outboard (slotted) face at
//   Z = RING_H.
module unison_ring() {
    difference() {
        union() {
            // ── Base ring body (flat annular blank at rim OD) ───────────────
            cylinder(h = RING_H, r = RING_OUTER_R);

            // ── Pushrod lever ear (single drive input) ──────────────────────
            // A radial tab off the rim carrying the pushrod's open ball cup
            // at RING_LEVER_R.  Sits in a flap gap (RING_LEVER_AZ) so it
            // clears all 8 cam slots and the flap sweep.  Starts 1 mm inside
            // the rim for fusion; tip at RING_LEVER_R + RING_BALL_D (the
            // original pre-2026-09-28 formula — the ear's own reach is
            // unchanged, only its socket is open now, see below).
            rotate([0, 0, RING_LEVER_AZ])
                translate([RING_OUTER_R - 1.0, -RING_LEVER_W / 2, 0])
                    cube([(RING_LEVER_R + RING_BALL_D) - (RING_OUTER_R - 1.0),
                          RING_LEVER_W, RING_H]);
        }

        // Cam-flange through-bore — clears the throat tube full height
        translate([0, 0, -0.1])
            cylinder(h = RING_H + 0.2, r = CAM_FLANGE_INNER_R);

        // ── Pushrod ball cup (OPEN, not captured — plan KTD3) ────────────────
        // A hemispherical seat sized for the COTS M3 ball stud (RING_BALL_D,
        // +0.4 mm clearance) at RING_LEVER_R, UNIONED with a clear exit
        // channel extending radially outward (local +X in this rotated
        // frame) through the rest of the ear's own material.  A rigid
        // push-rod presses the ball IN against the cup's remaining (inward)
        // wall; nothing retains it on the outward side, so it lifts straight
        // out — along the same direction the rod approaches from — the
        // moment the rod stops pushing.  This is what makes the linkage
        // push-only / fail-open (see the header comment above).
        rotate([0, 0, RING_LEVER_AZ])
            translate([RING_LEVER_R, 0, RING_H / 2]) {
                sphere(d = RING_BALL_D + 0.4);
                translate([0, -(RING_BALL_D + 0.4) / 2, -(RING_BALL_D + 0.4) / 2])
                    cube([RING_BALL_D + 4.0, RING_BALL_D + 0.4, RING_BALL_D + 0.4]);
            }

        // ── Spiral cam slots (×N_FLAPS); N1: widened by WP_RELIEF under the plate ──
        for (i = [0 : N_FLAPS - 1]) {
            rotate([0, 0, i * 360 / N_FLAPS]) {
                translate([0, 0, RING_H - SPIRAL_SLOT_DEPTH])
                    linear_extrude(height = SPIRAL_SLOT_DEPTH + 0.1)
                        polygon(spiral_pts(SPIRAL_R_LO, SPIRAL_R_HI,
                                            SPIRAL_ANG_LO, SPIRAL_ANG_HI,
                                            SPIRAL_SLOT_W / 2 + (WEAR_PLATE ? WP_RELIEF : 0), 24));
            }
        }
        if (WEAR_PLATE) {
            // cam face lowered by the plate thickness (the plate restores it)
            translate([0, 0, RING_H - WP_T]) cylinder(h = WP_T + 0.1, r = RING_OUTER_R + 0.1);
            for (a = WP_DOWEL_AZ) rotate([0, 0, a]) translate([wp_hole_r(), 0, RING_H - WP_T - WP_DOWEL_DEPTH])
                cylinder(h = WP_DOWEL_DEPTH + 0.2, d = WP_DOWEL_PRESS, $fn = 24);
            // #0-80 SHCS from the inboard face: clearance through, head counterbored flush
            for (a = WP_SCREW_AZ) rotate([0, 0, a]) translate([wp_hole_r(), 0, -0.1]) {
                cylinder(h = RING_H + 0.2, d = fs_clear(FS_0_80), $fn = 24);
                // floor at WP_CB_FLOOR: head recessed 0.003 in, and a 1/4 in screw's tip ends
                // 0.002 in below the cam face (1.60 + 6.35 = 7.95 < 8.0); dress any proud tip
                // +0.5 mm diametral: head running clearance plus SLS hole undersize (ESTIMATE, as ESC_CBORE_D)
                cylinder(h = WP_CB_FLOOR + 0.1, d = fs_shcs_d(FS_0_80) + 0.5, $fn = 24);
            }
        }

        // ── Opening-spring cord groove (full circumference) ──────────────────
        translate([0, 0, SPRING_GROOVE_Z - SPRING_GROOVE_W / 2])
            difference() {
                cylinder(h = SPRING_GROOVE_W, r = RING_OUTER_R + 0.1);
                translate([0, 0, -0.1])
                    cylinder(h = SPRING_GROOVE_W + 0.2, r = SPRING_GROOVE_R);
            }
        // ── Cord anchor: radial hole just under the ear's low (open-side) flank,
        //    knot counterbore on the ring's inner face ────────────────────────
        rotate([0, 0, RING_LEVER_AZ - EAR_HALF_ANG + 1.0])
            translate([CAM_FLANGE_INNER_R - 0.1, 0, SPRING_GROOVE_Z])
                rotate([0, 90, 0]) {
                    cylinder(h = SPRING_GROOVE_R - CAM_FLANGE_INNER_R + 0.3,
                             d = CORD_ANCHOR_D);
                    cylinder(h = 0.9, d = CORD_KNOT_D);
                }
    }
}

// ── Module: wear_plate_2d() / wear_plate() — Brief N option N1 (owner 2026-12-13) ──
// C510 phosphor bronze, 1/16 in, laser- or waterjet-cut from the DXF (NZ_PART "wear_plate_dxf").
// Slots: the ring's own spirals at the true SPIRAL_SLOT_W (size to a go/no-go pin, 0.094 +0.001/-0 in).
module wear_plate_2d() {
    difference() {
        difference() { circle(r = RING_OUTER_R - WP_FIT, $fn = 240); circle(r = CAM_FLANGE_INNER_R + WP_FIT, $fn = 240); }
        for (i = [0 : N_FLAPS - 1]) rotate([0, 0, i * 360 / N_FLAPS])
            polygon(spiral_pts(SPIRAL_R_LO, SPIRAL_R_HI, SPIRAL_ANG_LO, SPIRAL_ANG_HI, SPIRAL_SLOT_W / 2, 24));
        // radial slots (Brief P, P2): the dowels key rotation only; radial growth is free, the pocket centres the plate
        for (a = WP_DOWEL_AZ) rotate([0, 0, a]) hull() for (dr = [-WP_DOWEL_SLOT / 2, WP_DOWEL_SLOT / 2])
            translate([wp_hole_r() + dr, 0]) circle(d = WP_DOWEL_SLIP, $fn = 24);
        for (a = WP_SCREW_AZ) rotate([0, 0, a]) translate([wp_hole_r(), 0]) circle(d = fs_tap(FS_0_80), $fn = 24);  // tap #0-80 UNF
    }
}
module wear_plate() { translate([0, 0, RING_H - WP_T]) linear_extrude(WP_T) wear_plate_2d(); }

// ── Module: nozzle_flap() ──────────────────────────────────────────────────────
//
// One nozzle flap (print x 8):
//   Curved channel-section panel, constant cross-section along its length
//   (an annular-sector slice of the throat tube's own curvature — i.e. at
//   phi = 0 the flap is a seamless extension of the throat tube; tilting it
//   by phi sweeps a gentle cone, never a flat facet).
//   Tangential hinge clevis at the root (straddles the housing's central
//   hinge boss — see nozzle_throat_and_housing()).
//   Compound lever tab + follower pin at the root, engaging the ring's
//   spiral cam slot (see header derivation for TAB_X/TAB_Z).
//
//   Local frame (flap REST pose, phi = 0): origin at the hinge line
//   (local Y = tangential/hinge axis); local +Z = flap length direction
//   (matches global +Z at phi = 0); local +X = radially outward.  The
//   bore-axis reference point (for the curved cross-section) sits at local
//   (X, Y) = (-R_HINGE, 0).  Assembly applies rotate([0,0,i*360/N_FLAPS])
//   then rotate([0, phi, 0]) per flap (about local Y, the tangential hinge)
//   — see assembly preview below.
module nozzle_flap(seal = false) {
    // ── Main flap body — curved channel, constant section, extruded along
    //    local Z by FLAP_LENGTH (see header: same curved-sector technique
    //    Rev R1 used, just extruded along the flap's length instead of its
    //    thickness).  The sector's own centre (the bore-axis reference
    //    point) sits at local (X,Y) = (-R_HINGE, 0), so its OUTER edge
    //    (radius R_HINGE) passes exactly through the local origin — that is
    //    where the hinge line sits.  Built with annular_wedge() (defined
    //    above) rather than a circle/square mask, for an unambiguous wedge.
    //
    //    Rev T3 shingle (see FLAP_SHINGLE_GAP block): seal = false is the
    //    MASTER flap and keeps the original band exactly; seal = true shifts
    //    the band FLAP_SHINGLE_GAP outboard of the master's outer surface so
    //    the two never share a surface.  Only this panel moves — the clevis
    //    and lever tab below are identical for both types, so both pivot on
    //    the same R_HINGE hinge circle.
    flap_r_in  = seal ? R_HINGE + FLAP_SHINGLE_GAP
                      : R_HINGE - FLAP_THICKNESS;
    flap_r_out = seal ? R_HINGE + FLAP_SHINGLE_GAP + FLAP_THICKNESS
                      : R_HINGE;
    linear_extrude(height = FLAP_LENGTH) {
        translate([-R_HINGE, 0]) {
            polygon(annular_wedge(
                flap_r_in, flap_r_out,
                -FLAP_SPAN_DEG / 2, FLAP_SPAN_DEG / 2,
                12
            ));
        }
    }

    // ── Hinge clevis (two knuckle halves flanking the housing's central
    //    boss, 0.2 mm clearance each side — see nozzle_throat_and_housing()'s
    //    boss, which is HINGE_KNUCKLE_W wide and centred on Y = 0).  Bore
    //    axis is tangential (local Y, matching the housing boss's own
    //    rotate([90,0,0]) pattern) — NOT the cylinder default of Z. ────────
    CLEVIS_LOBE_T = HINGE_KNUCKLE_W / 2;
    for (s = [-1, 1]) {
        translate([0, s * (HINGE_KNUCKLE_W / 2 + 0.2 + CLEVIS_LOBE_T / 2), 0])
            rotate([90, 0, 0])
                difference() {
                    cylinder(h = CLEVIS_LOBE_T, d = HINGE_BORE_D + 4.0, center = true);
                    cylinder(h = CLEVIS_LOBE_T + 0.2, d = HINGE_BORE_D, center = true);
                }
    }

    // ── Compound lever tab + follower pin ───────────────────────────────────
    // Tab tip at local (TAB_X, 0, -TAB_Z) relative to the hinge (i.e. radially
    // outward and axially upstream) — matches flap_pin_r(0)/flap_pin_z(0)
    // measured from the hinge.  A short stub pin projects further upstream
    // (local -Z) from the tip to engage the ring's spiral slot pocket.
    // TAB_TIP_LIFT (2026-11-21, WBS NAC-64-NOZ-EXIT): the tab tip disk stops this far aft of the pin
    // root so it clears the ring's aft face across the swing.  With the flow-surface exit angles the
    // open flap diverges (-2.54 deg) and the un-lifted tip dipped 0.27 mm into the ring face (the
    // 16.96/1.43 deg geometry cleared it by only 0.006 mm).  The follower pin is lengthened by the
    // same amount from the lifted tip, so its engagement end - and so the cam - is unchanged.
    hull() {
        translate([0, 0, 0])
            cylinder(h = 0.1, d = HINGE_KNUCKLE_W);
        translate([TAB_X, 0, -TAB_Z + TAB_TIP_LIFT])
            cylinder(h = 0.1, d = HINGE_KNUCKLE_W * 0.6);
    }
    translate([TAB_X, 0, -TAB_Z])
        cylinder(h = FOLLOWER_PIN_L + TAB_TIP_LIFT, d = FOLLOWER_PIN_D, center = false);
}

// ── Fit Confirmation (Rev T cam-only / pushrod drive) ───────────────────────────
//
//   Interface                  Mating part                   Clearance / fit
//   ─────────────────────────  ────────────────────────────  ──────────────────
//   RING_OUTER_R 33.1 mm OD    Housing HOUSING_INNER_R 33.6  0.5 mm radial clr
//   (cam-only unison ring)     (outer shell bore)             (ring rotates freely)
//   CAM_FLANGE_INNER_R 28.5    Throat tube OD 27.5 mm        1.0 mm radial clr
//   Ring lever ear (RING_      Pushrod ball end (RING_BALL_   ball-in-socket,
//     LEVER_R 32, socket)        D 3.0), Stage-3 pushrod SCAD  0.2 mm/side seat
//   HINGE_BORE_D 3.375 mm      1/8 in SS hinge pin           0.2 mm diametral clr
//   (×8 tangential hinges)     (×8, 1/8 x 5/8 in dowels)      (flaps pivot freely)
//   Follower pin 3/32 in       Spiral slot width 2.78 mm     0.2 mm/side clr
//   (×8, on flap lever tab)    (unison_ring(), ×8 slots)      (slides along spiral)
//   Housing bonding lip        Nacelle exit face duct         epoxy bond,
//   OD = HOUSING_OUTER_R 35.6  (nozzle pocket, Ø≈72)          positive shoulder stop
//
//   phi range achieved: PHI_OPEN..PHI_CLOSED =~ 1.79..12.64 deg (Rev T2 40 mm
//   flap reference points; half the old 20 mm flap's 3.58..25.94 range).  The
//   ring lever stroke and its mechanical stops are set by the Stage-3 pushrod
//   linkage — VERIFY follower travel, ring-bore clearance, and the lever-ear
//   housing exit slot against a printed prototype before final tolerancing
//   (first-pass concept, see header).

// ── Render Instructions ───────────────────────────────────────────────────────
//
// Part selection is via the RENDER_PART -D string parameter (matching the
// nacelle_nozzle_idler.scad / wings RENDER_SIDE convention), so the Makefile
// can pull each print-ready part from this one file:
//   RENDER_PART = "throat"  -> nozzle_throat_and_housing()  (fixed liner+shell)
//   RENDER_PART = "ring"    -> unison_ring()                (136T int. gear + cam)
//   RENDER_PART = "flap"    -> nozzle_flap()                (print × 8)
//   RENDER_PART = "asm"     -> full assembly preview        (DEFAULT; the
//        combined body serenity_assembly.py imports as nacelle_nozzle_iris.stl
//        for spatial/clearance checks, not as a print-ready single part).
//
// Assembly-per-flap (applied right-to-left): rotate by PHI_CLOSED about the
// hinge's own tangential (local Y) axis, THEN translate the tilted flap so its
// hinge lands at (R_HINGE, 0, HINGE_Z), THEN sweep around Z by the flap index.
RENDER_PART = "asm";   // "throat" | "ring" | "flap" | "flap_seal" | "asm"

// Flap swing angle used by the "asm" preview.  Exposed as a parameter (Rev T3)
// so each published assembly STL is reproducible from this one source rather
// than by hand-editing the tilt:
//   airframe/stls/nacelles/nozzles/nacelle_nozzle_iris-closed.stl
//       openscad -D 'RENDER_PART="asm"' -o <out> nacelle_nozzle_iris.scad
//   airframe/stls/nacelles/nozzles/nacelle_nozzle_iris-open.stl
//       openscad -D 'RENDER_PART="asm"' -D 'FLAP_PHI=PHI_OPEN' -o <out> …
// (nacelle_nozzle_iris-closed-5deg.stl was DISCARDED 2026-08-09: it was an
// earlier, abandoned attempt at shingling the flaps, exported from a source
// revision no longer in the tree — rendering this file at phi = 5 deg
// reproduced neither its facet count nor its volume.  Superseded by the Rev T3
// master/seal shingle, which is generated from this source.  User decision
// 2026-08-09; see TODO.md §1.1.3.)
FLAP_PHI = PHI_CLOSED;   // [deg] flap swing angle for the asm preview

// IRIS_NO_RENDER: set by derived files (nacelle_nozzle_iris_64mm.scad) that
// render their own modified parts; undefined here, so 50 mm output is unchanged.
if (is_undef(IRIS_NO_RENDER)) {
if (RENDER_PART == "throat") {
    nozzle_throat_and_housing();
} else if (RENDER_PART == "ring") {
    unison_ring();
} else if (RENDER_PART == "flap") {
    nozzle_flap(seal = false);      // master flap — print x 4
} else if (RENDER_PART == "flap_seal") {
    nozzle_flap(seal = true);       // seal flap   — print x 4
} else {
    // asm — full assembly preview at FLAP_PHI
    nozzle_throat_and_housing();
    unison_ring();
    for (i = [0 : N_FLAPS - 1]) {
        rotate([0, 0, i * 360 / N_FLAPS])
            translate([R_HINGE, 0, HINGE_Z])
                // −FLAP_PHI: the flap body extrudes +Z just inside R_HINGE, so a
                // POSITIVE tilt throws the tips radially OUTWARD (diverging).  The
                // closed nozzle must CONVERGE (exit_r = R_HINGE − FLAP_LENGTH·sin φ
                // = 18.75 < 27.5), so the assembly tilt is −FLAP_PHI.  (Sign-bug
                // fix 2026-07-20; preview only — print parts are unaffected.)
                rotate([0, -FLAP_PHI, 0])
                    // Rev T3: alternate flaps are seals, lapped outboard of the
                    // masters so the 5 deg overlap is realisable instead of
                    // interpenetrating (see FLAP_SHINGLE_GAP).
                    nozzle_flap(seal = (i % 2) == 1);
    }
}
}
// ---- end include <nacelle_nozzle_iris.scad> ----

NSV_NO_RENDER = true;
use <nacelle_nozzle_servo_64mm.scad>   // rod clearance in the ring frame

// ── Radial re-derivation (literals only — see header) ─────────────────────────


// ── Servo drive interface (owner 2026-10-04, WBS NAC-64-SERVO-01) ─────────────
// Lever ear moved to the 292.5 deg flap gap (starboard; port = mirror, 247.5),
// 22.5 deg off top-centre under the canonical dorsal spine where the pod's
// bellcrank rod arrives (tools/nozzle_servo_linkage_64.py).  Stops, window and
// spring anchor all derive from RING_LEVER_AZ; the anchor stays opposite.

// Forward lip deleted: the housing window then runs out through the front
// face, i.e. a FORWARD-OPEN NOTCH, so the nozzle slides aft off the pod's rod
// with no linkage part handled (field nozzle swap).  The lip also collided
// with the pod forward of the joint (joint census 2026-10-04).

// Throat-to-housing ribs re-sited out of the drive path (fit check
// 2026-10-04: the base rib at 262.5 deg sat in the rod/arm sweep).  Base ribs
// off; nz64_throat adds three at flap gaps clear of the drive (243..300) and the
// spring anchor (112.5), above the ring (z 8.6..15).
     // base ribs off (RIB_N kept: the base divides by it)
NZ64_RIB_W       = 4.0;
NZ64_RIB_AZ      = [337.5, 67.5, 202.5];
// Ring stops RELOCATED off the drive path (fit check 2026-10-04: the pod's rod
// reaches the ear from the open-stop side, so the open stop could not stay at
// the window edge).  A stop TAB on the ring at the 157.5 deg flap gap runs in a
// BLIND pocket inside the housing wall (0.5 mm outer skin, no exterior hole);
// the pocket ends are the 75 % (closed) and 105 % (open) stops with 1.2 mm of
// radial engagement (the old lugs had 0.3 mm).
NZ64_STOP_TAB_AZ = 157.5;
NZ64_STOP_TAB_R1 = 41.8;  NZ64_STOP_TAB_W = 5.0;
NZ64_STOP_POCKET_R1 = 42.1;     // pocket floor (housing OD 42.6 - 0.5 skin)
IRIS_NO_RENDER   = true;     // this file renders its own (modified) parts

// ── Field-swap retention (2026-10-04): 2 captive #2-56 screws at the top ─────────
// Two bosses on the housing OD under the pod's fixed spine extension, at
// az 302 / 316 (stbd), each with a radial #2-56 heat-set insert (SAE fit 2026-12-12; was M3 x 4); the screws are
// captive in the spine.  A 3 mm throat spigot locates radially in the pod's
// sleeve bore (the stage-2 cartridge ends 3 mm short for it) and two key lugs
// in the pod's 30/150 key slots locate in rotation.
NZ64_BOSS_AZ  = [302, 316];   // both beside the notch (265..296), clear of the bellcrank path
NZ64_BOSS_R1  = 45.6;  NZ64_BOSS_W = 7.0;  NZ64_BOSS_Z = [1.0, 9.0];
NZ64_INSERT_D = fs_insert(FS_2_56);   NZ64_INSERT_L = 4.0;   // #2-56 insert bore (ASSUMED): SAE fit 2026-12-12, keeps 1.9 mm walls in the 7.0 boss
NZ64_SPIGOT_L = 3.0;
NZ64_KEY_AZ   = [30, 150];  NZ64_KEY_W = 3.0;  NZ64_KEY_H = 3.0;
NZ_SIDE       = 1;        // +1 starboard, -1 port (mirror)
NZ_PART       = "asm";    // "throat" | "ring" | "flap" | "flap_seal" | "asm"

function nz64_tab_half() = NZ64_STOP_TAB_W / 2 / HOUSING_INNER_R * 180 / PI;

module nz64_throat() {
    difference() {
        union() {
            nozzle_throat_and_housing();
            // throat spigot into the pod sleeve bore
            translate([0, 0, -NZ64_SPIGOT_L]) difference() {
                cylinder(r = THROAT_OUTER_R, h = NZ64_SPIGOT_L + 0.01, $fn = 120);
                translate([0, 0, -0.1]) cylinder(r = BORE_R, h = NZ64_SPIGOT_L + 0.3, $fn = 120);
            }
            for (a = NZ64_RIB_AZ) rotate([0, 0, a])
                translate([THROAT_OUTER_R - 0.1, -NZ64_RIB_W / 2, RING_H + 0.6])
                    cube([HOUSING_INNER_R - THROAT_OUTER_R + 0.2, NZ64_RIB_W, THROAT_LEN - RING_H - 0.6]);
            for (a = NZ64_KEY_AZ) rotate([0, 0, a])
                translate([THROAT_OUTER_R - 0.3, -NZ64_KEY_W / 2, -NZ64_SPIGOT_L])
                    cube([NZ64_KEY_H + 0.3, NZ64_KEY_W, NZ64_SPIGOT_L + 0.01]);
            for (a = NZ64_BOSS_AZ)
                nz_wedge(a - NZ64_BOSS_W / 2 / HOUSING_OUTER_R * 180 / PI,
                         a + NZ64_BOSS_W / 2 / HOUSING_OUTER_R * 180 / PI,
                         HOUSING_OUTER_R - 0.2, NZ64_BOSS_R1, NZ64_BOSS_Z[0], NZ64_BOSS_Z[1]);
        }
        // open-stop lug trimmed to the aft half of the ring height (z 4.5..8):
        // the pod's rod passes its forward half on the way to the ear at the
        // open position (fit check 2026-10-04); 3.5 mm of bearing face remains
        // for the ~2 N spring load at the stop.
        nz_wedge(WIN_AZ_OPEN_EDGE - 2 * STOP_LUG_HALF_ANG - 0.5, WIN_AZ_OPEN_EDGE + 0.1,
                 STOP_LUG_R - 0.1, HOUSING_INNER_R + 0.05, -0.1, 4.5);
        // remove the window-edge stop lugs (both): the ear no longer stops
        nz_wedge(WIN_AZ_OPEN_EDGE - 2 * STOP_LUG_HALF_ANG - 0.5, WIN_AZ_OPEN_EDGE + 0.1,
                 STOP_LUG_R - 0.1, HOUSING_INNER_R + 0.05, -0.1, RING_H + 0.1);
        nz_wedge(WIN_AZ_CLOSED_EDGE - 0.1, WIN_AZ_CLOSED_EDGE + 2 * STOP_LUG_HALF_ANG + 0.5,
                 STOP_LUG_R - 0.1, HOUSING_INNER_R + 0.05, -0.1, RING_H + 0.1);
        // blind stop pocket for the ring's stop tab: the tab sweeps from
        // TAB_AZ (closed) to TAB_AZ - THETA (open); pocket ends are the stops
        nz_wedge(NZ64_STOP_TAB_AZ - THETA_RING_REF_OPEN - nz64_tab_half(),
                 NZ64_STOP_TAB_AZ + nz64_tab_half(),
                 HOUSING_INNER_R - 0.05, NZ64_STOP_POCKET_R1, 0.5, RING_H - 0.5);
        // notch extension for the bellcrank output arm's tip (pod linkage),
        // forward-open like the window; starts at r 40.65 so the open-stop lug
        // (r 40.3..40.6) survives
        nz_wedge(243.0, WIN_AZ_OPEN_EDGE + 0.4, RING_OUTER_R + 0.1, HOUSING_OUTER_R + 1.2, -0.1, 10.0);
        for (a = NZ64_BOSS_AZ) rotate([0, 0, a])
            translate([NZ64_BOSS_R1 - NZ64_INSERT_L, 0, (NZ64_BOSS_Z[0] + NZ64_BOSS_Z[1]) / 2])
                rotate([0, 90, 0]) cylinder(d = NZ64_INSERT_D, h = NZ64_INSERT_L + 0.1, $fn = 20);
    }
}

// Unison ring: the 50 mm ring with the ball cup ALSO open axially forward, so
// the pod's rod ball leaves the cup when the nozzle slides aft and re-enters on
// refit (ring at its spring-open stop, servo at its open position).  The KTD3
// radial exit channel (fail-open) is kept unchanged.
module nz64_ring() {
    difference() {
        union() {
            unison_ring();
            // stop tab (runs in the housing's blind stop pocket)
            rotate([0, 0, NZ64_STOP_TAB_AZ])
                translate([RING_OUTER_R - 1.0, -NZ64_STOP_TAB_W / 2, 1.0])
                    // top held below the wear-plate pocket (Brief N1 close-out review, 2026-12-13)
                    cube([NZ64_STOP_TAB_R1 - (RING_OUTER_R - 1.0), NZ64_STOP_TAB_W,
                          (WEAR_PLATE ? RING_H - WP_T : RING_H - 1.0) - 1.0]);
        }
        rotate([0, 0, RING_LEVER_AZ])
            translate([RING_LEVER_R - (RING_BALL_D + 0.4) / 2, -(RING_BALL_D + 0.4) / 2, -0.1])
                cube([RING_BALL_D + 0.4, RING_BALL_D + 0.4, RING_H / 2 + 0.1]);
        // rod-body clearance over the stroke (pod linkage, single-sourced)
        // (F1: the F1-B rod, NF1_*; see nsv_f1_rod_clearance_ring_frame)
        if (P64_NOZ_LAYOUT == "F1") nsv_f1_rod_clearance_ring_frame();
        else nsv_rod_clearance_ring_frame();
        // slide-off: at the open pose the rod body sweeps forward through the
        // ear as the nozzle moves aft — clear that whole axial path
        if (P64_NOZ_LAYOUT == "F1") nsv_f1_rod_slide_clearance_ring_frame();
        else nsv_rod_slide_clearance_ring_frame();
    }
}

module nz64_asm() {
    nz64_throat();
    nz64_ring();
    if (WEAR_PLATE) wear_plate();
    for (i = [0 : N_FLAPS - 1]) rotate([0, 0, i * 360 / N_FLAPS])
        translate([R_HINGE, 0, HINGE_Z]) rotate([0, -FLAP_PHI, 0])
            nozzle_flap(seal = (i % 2) == 1);
}

mirror([NZ_SIDE < 0 ? 1 : 0, 0, 0]) {
    if (NZ_PART == "throat") nz64_throat();
    else if (NZ_PART == "ring") nz64_ring();
    else if (NZ_PART == "flap") nozzle_flap(seal = false);
    else if (NZ_PART == "flap_seal") nozzle_flap(seal = true);
    else if (NZ_PART == "wear_plate") wear_plate();
    else if (NZ_PART == "wear_plate_dxf") wear_plate_2d();
    else nz64_asm();
}

assert(HOUSING_OUTER_R < 87.12 / 2, "housing must fit the 64 mm pod pocket");
// 2026-11-21: the 16.96 deg closed angle (inherited from the 50 mm hinge-line definition) is
// retired; the exit targets are on the flow surface (see PHI_CLOSED).  Check the flow exit instead.
assert(PHI_FLOW_T == FLAP_THICKNESS, "PHI_FLOW_T must equal the master flap thickness");
assert(abs(R_HINGE - FLAP_LENGTH * sin(PHI_CLOSED) - FLAP_THICKNESS * cos(PHI_CLOSED)
           - NOZZLE_CLOSED_R) < 0.01, "closed flow exit is not 75 % of the bore");
assert(abs(R_HINGE - FLAP_LENGTH * sin(PHI_OPEN) - FLAP_THICKNESS * cos(PHI_OPEN)
           - NOZZLE_OPEN_R) < 0.01, "open flow exit is not 105 % of the bore");
echo(NZ64 = [R_HINGE, PHI_CLOSED, PHI_OPEN, RING_OUTER_R, HOUSING_OUTER_R, RING_LEVER_AZ]);
echo(NZ64_TAB = [TAB_X, TAB_Z, HINGE_Z, PIN_R_REF_CLOSED, PIN_R_REF_OPEN, THETA_RING_REF_OPEN]);
