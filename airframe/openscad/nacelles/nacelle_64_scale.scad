// =============================================================================
// nacelle_64_scale.scad — SINGLE SOURCE for the 64 mm nacelle's shell scale
// =============================================================================
// Every SCAD file and tool that places something on the 64 mm pod reads its
// shell scale and the stations derived from it HERE, so a resize is one edit.
// Python tools read these values with a plain regex (name = number;).
//
// History
//   2026-10-03  P64_K 1.21 (radial packaging minimum), P64_A 1.13 (canonical
//               axial stretch) — tools/nacelle_64_proportion_trade.py.
//   2026-10-05  UNIFORM ENLARGEMENT x1.06 (owner: "if you need to enlarge the
//               nacelle, do so as a uniform enlarging, using the canonical
//               blueprint").  Both 70 A ESCs (two hinged bays each) fit only
//               at s >= 1.06 once the dorsal nozzle servo took the spine —
//               tools/esc80_cooptimize.py, WBS NAC-64-ESC-80A.m.  Uniform
//               scaling keeps the canonical L/D [REF-CAD-003].  The 64 mm duct,
//               the CFD-selected internal lip and the motor/rotor stack are
//               NOT scaled; they belong to the fan, not the shell.
//
// Author: Claude (Claude Opus 5.5, Anthropic) under the direction of
// Stab-Rabbit-coding.  License: CERN-OHL-W-2.0 — see LICENSES/CERN-OHL-W 2.0
// (SPDX-License-Identifier: CERN-OHL-W-2.0)
// =============================================================================

P64_SCALE      = 1.06;                  // [-] uniform enlargement (2026-10-05)
P64_K          = 1.21 * P64_SCALE;      // [-] radial shell scale  = 1.2826
P64_A          = 1.13 * P64_SCALE;      // [-] axial shell scale   = 1.1978
// S5 (Brief F, F1 decided 2026-11-22): the nozzle module moves forward so its hinge sits at the
// canonical petal root (Z 175.25) and the pod ends at the housing face, Z 160.25.  F1 lands in
// pieces (pod aft trim, F1-B pocket and drive, cam, iris flaps), so the layout is a switch; it
// stays "F0" (as built) until every piece is in, then flips once.  Render F1 with
// -D 'P64_NOZ_LAYOUT="F1"'.
P64_NOZ_LAYOUT = "F1";                 // "F1" hinge at the canonical root (default since the S5 flip, 2026-12-06) | "F0" as built before
P64_Z_NOZ_F0   = 166.25 * P64_A;        // [mm] F0 nozzle-ring pocket station = 199.13
P64_Z_NOZ_F1   = 160.25;                // [mm] F1 housing face (hinge 175.25 - 15; Brief F)
P64_Z_NOZ      = P64_NOZ_LAYOUT == "F1" ? P64_Z_NOZ_F1 : P64_Z_NOZ_F0;  // [mm] nozzle station
assert(P64_NOZ_LAYOUT == "F0" || P64_NOZ_LAYOUT == "F1", "P64_NOZ_LAYOUT must be F0 or F1");
P64_AXIS_SHIFT_S = 34.0 * P64_K - 34.0; // [mm] pylon-face axis shift  = 9.61
// OD-17 option D (owner decision 2026-11-11): the tilt joint (spar tip, trunnion, collar seat, wing
// tip pad) sits this far OUTBOARD of the pod's pylon face, which opens the bend chamber the four
// 10 AWG wires need.  Read by the pod, the trunnion, the assembly check and the hull-frame bake.
P64_JOINT_SHIFT = 23.0;                 // [mm] 0.91 in; the 18 mm first proposed fails (wire pair bends at R 16.5/22)
// Tilt pivot station (nacelle-local Z from the intake face).  NOT a chosen number: the pivot sits at
// the CG of everything that tilts (plan 003 KTD7), so this is the OUTPUT of
// tools/nacelle_mass_cg_64.py, re-iterated to a fixed point whenever the pod changes.  Single source
// (2026-11-21, S3 NAC-64-GEOM-05): the pod, the trunnion context, the bake and every gate read it
// here; it was re-typed as 109.7 in six places before.  109.7 (Rev T6, x1.00 pod) -> see the value.
PIVOT_Z_64_F0   = 118.2;                // [mm] 4.65 in; re-converged 2026-11-22 after the hollow-cavity fix (NAC-64-HOLLOW-SKIN); was 118.9 (S3 2026-11-21)
PIVOT_Z_64_F1   = 104.25;               // [mm] F1: tools/nacelle_mass_cg_64.py fixed point; owner 2026-12-27 pocket fixes (feed lugs, cover, passage keep-out) moved the CG 0.32 mm forward, pivot follows it per the same-day rule (was 104.55); owner 2026-12-27 shift the pivot to the CG after the Q6 ETFE jumpers (was 107.25); 2026-12-13 re-converged for the Brief N1 bronze wear plate (106.65 after the 0.115 in flaps; 106.3 at S5 2026-12-06)
PIVOT_Z_64      = P64_NOZ_LAYOUT == "F1" ? PIVOT_Z_64_F1 : PIVOT_Z_64_F0;   // [mm] tilt pivot station
