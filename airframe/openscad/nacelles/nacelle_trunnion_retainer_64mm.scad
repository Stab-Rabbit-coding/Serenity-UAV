// =============================================================================
// nacelle_trunnion_retainer_64mm.scad — printed retaining ring for the 64 mm
// trunnion's 2 x 6804ZZ outer races
// =============================================================================
// Owner decision 2026-12-14, I-A + R-E (docs/TRUNNION_POD_INTERFACE_BRIEF.md;
// WBS NAC-64-TRUN-AXIAL).  The ring screws into the 1-3/8-16 UN internal thread
// of the trunnion's barrel extension (nacelle_trunnion_64mm.scad RET_EXT_*) and
// bears on the outboard bearing's OUTER race only, so the races are held between
// the seat lip and this ring.  It goes in on the bench, before the trunnion goes
// into the pod, and comes out with the trunnion.  The nacelle itself is held on
// the wing by the R-E keeper, not by this ring; the inner races slide on the stub.
//
// Part frame: the trunnion's (z along the tilt axis, 0 at the spar tip, + toward
// the wing).  The ring sits at z -RING_L .. 0.  One part serves both sides (the
// thread is right hand on both trunnions; the port trunnion is a mirror, so its
// ring is the mirror too: render with MIRROR = true for port).
//
// Print: SLS PA-CF, axis vertical.  Two Ø0.10 in spanner holes on the outboard
// face take a pin spanner.  Lock: hand-tight against the race plus a witness mark;
// a thread lock for printed PA is UNVERIFIED (anaerobic compounds do not cure on
// plastic).
//
// Author: Claude (Claude Opus 5.5, Anthropic) under the direction of
// Stab-Rabbit-coding, 2026-12-14, per AGENTS.md AI attribution.
// License: CERN-OHL-W-2.0 — see LICENSES/CERN-OHL-W 2.0
// (SPDX-License-Identifier: CERN-OHL-W-2.0)
// =============================================================================

include <trunnion_retainer_thread_64mm.scad>

RING_L       = 4.5;     // [mm] 0.5 mm short of the 5.0 mm extension (thread run-out)
RING_ID      = 25.0;    // [mm] = trunnion LIP_D: clears the inner race (6804 d1 VERIFY)
RACE_LAND_R  = 15.9;    // [mm] bearing land: inside the Ø32 seat, so the ring meets the
                        //      outer race before it meets the seat step
LAND_H       = 0.1;     // [mm] land proud of the threaded body
SPANNER_D    = 0.100 * 25.4;   // [mm] pin-spanner holes
SPANNER_R    = 14.5;    // [mm]
SPANNER_DEPTH = 2.0;    // [mm]
MIRROR       = false;   // true for the port ring

module trunnion_retainer() {
    difference() {
        union() {
            translate([0, 0, -RING_L]) un_external_solid(RING_L - LAND_H);
            translate([0, 0, -LAND_H - 0.01]) cylinder(r = RACE_LAND_R, h = LAND_H + 0.01, $fn = 120);
        }
        translate([0, 0, -RING_L - 1]) cylinder(d = RING_ID, h = RING_L + 2, $fn = 120);
        for (a = [0, 180]) rotate([0, 0, a])
            translate([SPANNER_R, 0, -RING_L - 0.01])
                cylinder(d = SPANNER_D, h = SPANNER_DEPTH + 0.01, $fn = 24);
    }
}

assert(RACE_LAND_R < 16.0 && RACE_LAND_R > RING_ID / 2 + 2.0,
       "ring land must bear on the outer race only, with a 2 mm wall");
assert(UN_D1 / 2 - PRINT_CLR - RING_ID / 2 >= 2.0, "ring wall under the thread below 2.0 mm");
assert(SPANNER_R - SPANNER_D / 2 > RING_ID / 2 + 0.5, "spanner hole breaks the ring bore");

if (is_undef(RETAINER_NO_RENDER))
    mirror([MIRROR ? 1 : 0, 0, 0]) trunnion_retainer();
