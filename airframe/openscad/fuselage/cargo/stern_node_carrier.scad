// ===========================================================================
// HULL FRAME (AGENTS.md): X = +port, Y = +aft, Z = +dorsal, mm.  Modelled in place.
// stern_node_carrier.scad -- slide-in carrier and floor rails for Simon's node in the aft neck.
//
// WBS "Simon bay".  Replaces simon_node_saddle.scad, whose boards stood ACROSS the tail fan's air.
// The one NoNFO-Pilot-PB2 board (3.400 x 2.150 in) stands on edge, in line with the air, field
// connectors forward (airframe/AGENTS.md "Interior Air Path").
//
// PART = "carrier": print part.  Four #4-40 screws go through the board into nuts behind the
//                   uprights; the rib beside each nut stops it turning.
// PART = "rails":   part of the hull, not a print.  tools/stern_node_fit.py trims the blocks to the
//                   neck floor; they are cut into the aft hull at S47.
//
// REMOVAL: belly panel off (the winch and Observer leave with it), unplug, one #4-40 x 3/8 in screw
// out with an L-key at the forward end, slide the carrier forward 3.8 in and lower it out through
// the belly.  tools/stern_node_fit.py checks fit, air path, strength and that path.
//
// Print: PA12-CF20 (REF-MAT-019), lying on its starboard side, so the layers run along the uprights.
//
// Author: Steve Griffing, PE(CSE), CISSP-ISSEP, CPP
// AI note: Written by Claude Opus 5.6 (Anthropic) under the author's direction, 2027-01-02, per
//   AGENTS.md section 3.  ENGINEERING REVIEW REQUIRED.
// License: CERN-OHL-W-2.0 (SPDX-License-Identifier: CERN-OHL-W-2.0)
// ===========================================================================
include <../../fasteners_sae.scad>
$fn = 48;
EPS = 0.01;

PART = "carrier";

// --- board: outline corner and hole stations, NoNFO-Pilot-PB2 zone_contract.json ---
BY0 = 429.0; BZ0 = 108.4;                 // board x runs aft, board y runs up
HOLES = [[14.605, 3.175], [14.605, 51.435], [80.645, 6.35], [80.645, 48.26]];
POST = 3.0;                               // gap under the board: bottom parts are 1.0 mm
POST_R = 3.5;                             // hole keep-out radius

// --- carrier ---
XP = [-8.5, -6.1];                        // upright plate
FX = [-17.0, 17.2];                       // foot edges; lips stay 2 mm off the board
FY0 = 439.5;                              // foot forward edge
FZ = 105.0; FT = 2.4;                     // foot underside, thickness
RIB = 3.0; RIB_X = -14.4;                 // rib width; root edge, inboard of the rail lip
NUT = fs_nut_af(FS_4_40);
RO = NUT / 2 + 0.2;                       // rib face from the screw axis
WO = 4.0;                                 // upright outboard of the axis
SC = fs_clear(FS_4_40);

// --- rails ---
RY = [[448.0, 462.0], [500.0, 514.0]];    // forward pair just aft of the splice collar
SLIP = 0.25; LIP = 2.2; LIP_T = 2.4; WALL = 3.0; STOP = 2.0;
FLOOR = 86.0;                             // blocks start below the skin; the tool trims them
LK = [0.0, 101.8];                        // lock screw X, Z: under the foot, where the floor is low
EAR_Y = [444.0, 447.6]; EAR_W = 12.0;

module yhole(x, z, y, h, d, n = $fn)
    translate([x, y, z]) rotate([-90, 0, 0]) cylinder(h = h, d = d, $fn = n);

module upright(y, holes, s) {             // s: side of the rib, +1 aft
    top = BZ0 + max([for (h = holes) h[1]]) + POST_R;
    y0 = s > 0 ? y - WO : y - RO - RIB;
    translate([XP[0], y0, FZ]) cube([XP[1] - XP[0], WO + RO + RIB, top - FZ]);
    for (h = holes) translate([XP[0], y, BZ0 + h[1]]) rotate([0, 90, 0])
        cylinder(r = POST_R, h = XP[1] - XP[0] + POST);
    yr = s > 0 ? y + RO : y - RO - RIB;
    translate([0, yr + RIB, 0]) rotate([90, 0, 0]) linear_extrude(RIB)
        polygon([[RIB_X, FZ], [RIB_X, FZ + FT + 6], [XP[0] - 1.6, top - 0.5], [XP[0] + 1, top - 0.5],
                 [XP[0] + 1, FZ]]);
}

module carrier() difference() {
    union() {
        translate([FX[0], FY0, FZ]) cube([FX[1] - FX[0], RY[1][1] - FY0 - 0.25, FT]);
                translate([LK[0] - EAR_W / 2, EAR_Y[0], LK[1] - 2.9])
            cube([EAR_W, EAR_Y[1] - EAR_Y[0], FZ + FT - LK[1] + 2.9]);
        upright(BY0 + HOLES[0][0], [HOLES[0], HOLES[1]], 1);
        upright(BY0 + HOLES[2][0], [HOLES[2], HOLES[3]], -1);
    }
    for (h = HOLES) translate([-40, BY0 + h[0], BZ0 + h[1]]) rotate([0, 90, 0]) cylinder(d = SC, h = 60);
    // foot windows between the rails
    translate([-11.5, 465, FZ - 1]) cube([23.5, 32, FT + 2]);
    yhole(LK[0], LK[1], EAR_Y[0] - 1, 10, SC);
}

module side(x, s, y) {                    // x: foot edge, s: outboard direction
    o = x + s * (SLIP + WALL); i = x - s * LIP;
    difference() {
        translate([min(o, i), y[0], FLOOR]) cube([abs(o - i), y[1] - y[0], FZ + FT + 0.2 + LIP_T - FLOOR]);
        translate([min(i - s, x + s * SLIP), y[0] - 1, FZ])
            cube([LIP + SLIP + 1, y[1] - y[0] + 2, FT + 0.2]);
    }
}

module rails() {
    difference() {
        union() {
            for (y = RY) { side(FX[0], -1, y); side(FX[1], 1, y); }
            // lock block under the foot, forward; the foot keeps the nut in
            translate([LK[0] - 5.5, RY[0][0], FLOOR]) cube([11, 8, FZ - 0.2 - FLOOR]);
        }
        yhole(LK[0], LK[1], RY[0][0] - 1, 12, SC);
        translate([LK[0] - NUT / 2 - 0.15, RY[0][0] + 3, LK[1] - NUT / 2 - 0.5])
            cube([NUT + 0.3, 2.8, 20]);                            // nut slides in from above
    }
    // aft stops behind the foot
    for (x = [FX[0] - SLIP - WALL, FX[1] - LIP])
        translate([x, RY[1][1], FLOOR]) cube([LIP + SLIP + WALL, STOP, FZ + FT - FLOOR]);
}

if (PART == "carrier") carrier();
if (PART == "rails") rails();
