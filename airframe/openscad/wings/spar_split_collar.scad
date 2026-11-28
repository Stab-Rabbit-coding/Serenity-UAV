// =============================================================================
// spar_split_collar.scad -- WA-R3 / WA-R17 split-collar pinch clamp for the Ø20 CF spar
// =============================================================================
// Requirement (docs/WING_ATTACH_INTERFACE.md §3.4, register WA-R3; airframe/fuselage-mid/WBS.md
// WA-R3, WA-R17): >= 5 mm wall over Ø20 (~Ø30 outside), M3 heat-set inserts, 2 screws, a POSITIVE
// split gap when clamped (if the halves close on each other first, the collar grips itself and the
// spar is free), and NO set screws (CF tube splinters under a point load; plan 003 RISK-3).  The
// spar is bonded in the wing and clamped in the fuselage, so wing + spar come off as one assembly.
//
// Part only: its station on the spar at the fuselage wall (against the root flange / the Ø30.1
// socket boss) is placed by the fuselage-mid assembly, not here.  Print: SLS PA CF, axis vertical.
//
// Clamping check (asserted below):
//   closure needed to grip = pi x (BORE - tube) ; tube OD 20.0 -0.1/+0 (ASSUMED CF tube tolerance)
//   remaining gap = SLOT - pi x (BORE - TUBE_MIN) must stay > SLOT_MIN_OPEN.
//
// Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP (GitHub Stab-Rabbit-coding) -- owner direction.
// AI note: Part by Claude (Claude Opus 5.5, Anthropic), 2026-11-28, per AGENTS.md sec. 3.
//          ENGINEERING REVIEW REQUIRED before any result is applied.
// License: CERN-OHL-W-2.0 -- see LICENSES/CERN-OHL-W 2.0 (SPDX-License-Identifier: CERN-OHL-W-2.0)

$fn = 96;

SPAR_OD       = 20.0;   // [mm] fixed CF spar OD (Rev T1)
TUBE_MIN      = 19.9;   // [mm] smallest tube OD allowed for (ASSUMED -0.1 mm tolerance)
BORE          = 20.2;   // [mm] slide-on clearance
WALL          = 5.0;    // [mm] WA-R3 minimum wall
OD            = BORE + 2 * WALL;   // = 30.2
L             = 20.0;   // [mm] collar length (1 x spar OD)
SLOT          = 2.0;    // [mm] split gap as printed
SLOT_MIN_OPEN = 0.5;    // [mm] gap that must remain when the bore has closed on the smallest tube

M3_INSERT_D   = 3.5;    // [mm] M3 x 6 mm OLF brass heat-set insert (repo convention)
M3_INSERT_L   = 6.0;    // [mm]
M3_CLEAR_D    = 3.3;    // [mm]
M3_HEAD_D     = 6.0;    // [mm] socket-head counterbore
EAR_T         = 8.0;    // [mm] tangential thickness of each ear (insert side >= 2 mm wall to insert)
EAR_R         = OD / 2 + 3.5 + M3_INSERT_D / 2 + 2.0;  // [mm] ears: 2.0 mm outboard of the insert
SCREW_R       = OD / 2 + 3.5;  // [mm] screw axis distance from the spar axis
SCREW_Z       = [L / 4, 3 * L / 4];

closure_max = PI * (BORE - TUBE_MIN);
gap_left    = SLOT - closure_max;
echo(COLLAR = [OD, L, SLOT], CLOSURE_MAX = closure_max, GAP_LEFT = gap_left);
assert(WALL >= 5.0, "WA-R3: wall must be >= 5 mm over the spar");
assert(gap_left > SLOT_MIN_OPEN,
       "WA-R3: the split would close on itself before the bore grips the smallest tube");
assert(EAR_R - SCREW_R - M3_INSERT_D / 2 >= 2.0 - 1e-6 && EAR_T - M3_INSERT_L >= 2.0 - 1e-6,
       "insert wall < 2.0 mm (AGENTS.md sec. 7 insert rule)");

module collar() {
    difference() {
        union() {
            cylinder(d = OD, h = L);
            // the two ears either side of the split (split on +X)
            for (s = [-1, 1])
                translate([0, s * (SLOT / 2) + (s < 0 ? -EAR_T : 0), 0])
                    cube([EAR_R, EAR_T, L]);
        }
        translate([0, 0, -0.1]) cylinder(d = BORE, h = L + 0.2);
        // the split
        translate([0, -SLOT / 2, -0.1]) cube([EAR_R + 1, SLOT, L + 0.2]);
        for (z = SCREW_Z) {
            // clearance + head counterbore through the -Y ear
            translate([SCREW_R, -SLOT / 2 + 0.01, z]) rotate([90, 0, 0]) {
                cylinder(d = M3_CLEAR_D, h = EAR_T + 1);
                translate([0, 0, EAR_T - 3.0]) cylinder(d = M3_HEAD_D, h = 4.0);
            }
            // heat-set insert bore into the +Y ear
            translate([SCREW_R, SLOT / 2 - 0.01, z]) rotate([-90, 0, 0])
                cylinder(d = M3_INSERT_D, h = M3_INSERT_L);
        }
    }
}

collar();
