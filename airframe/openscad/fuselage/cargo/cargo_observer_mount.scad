// ===========================================================================
// HULL FRAME (AGENTS.md): X = +port, Y = +aft, Z = +dorsal, mm.  Modelled in place.
// cargo_observer_mount.scad -- open frame that stands the Cargo Observer on the belly panel.
//
// Replaces cargo_vera_faraday.scad (retired 2026-12-27: owner dropped EMI hardening off the PCBs;
// that part was a shield can for the old 2.75 x 2.28 in board).
//
// Board: 1.97 x 2.28 in (50 x 58 mm) since Rev U4 (2026-12-27: 4 mm aft extension for routing;
// was 1.81 x 2.28 in / 46 x 58 mm, OBS-CARGO-RESIZE Option 1); corner holes 2.2 mm in from each
// edge, 2.7 mm drill (read from the 6-layer trial board, 2026-12-27).
// The Rev U4 top tab (2026-12-28) was withdrawn the same day: the board outline stays
// rectangular, nothing rises above its top edge.  It stands on edge in line
// with the flow.  The sensor connectors are on the bottom edge, the harness edge faces forward,
// the connector face is port and the SoM face is starboard.  Station and the 20 x 54 x 62 mm
// envelope: tools/cargo_duct_layout_fit.py ("observer tray").
//
// Frame: foot on the panel, one upright starboard of the aft edge, no forward post (harness) and no walls (cooling).
// Three board screws: two at the foot, one at the aft top corner; #2-56 with nuts on the
// starboard side.  Three #2-56 screws hold the foot to inserts in the panel.
//
// Print: PA12-CF20, starboard side down, so the layers run up the post and along the foot.
// The bottom port screw ears then print as short cantilevers: use supports there.
//
// REQUIRES: the panel pads and inserts (hull model, S48).  The frame rests on the panel's inner
// face, Z 82 (tools/hull_datums.py PANEL_IN_Z; was 94, over the retired cargo doors' ribs).
//
// Author: Steve Griffing, PE(CSE), CISSP-ISSEP, CPP
// AI note: Written by Claude Opus 5.6 (Anthropic) under the author's direction, 2026-12-27.
// License: CERN-OHL-W-2.0 (SPDX-License-Identifier: CERN-OHL-W-2.0)
// ===========================================================================
include <../../fasteners_sae.scad>
$fn = 40;
SHOW_BOARD = false;              // preview only, never export

BL = 50.0; BH = 58.0; BT = 1.6;  // board: along Y, along Z, thickness
HI = 2.2;                        // hole inset
Y0 = 372.0;                      // board forward edge
Z0 = 82.0;                       // panel inner face
FOOT = 2.0;                      // foot thickness (0.08 in)
BZ = Z0 + 3.0;                   // board bottom edge
XB = 3.0;                        // board starboard face
LUG = 3.0;                       // board lug thickness, X
GAP = 0.5;                       // upright to the board face, clear of the lugs
POST = 3.5;                      // upright thickness, Y (0.14 in); module ends 1.5 mm forward of it
XS = -5.0; XP = 15.0;            // envelope
YA = Y0 + BL;                    // aft face, Y 422: flush with the board, 2 mm inside the panel
                                 // opening (Y 424) so the panel comes out with the frame on it
SC = fs_clear(FS_2_56);
EAR = 7.0;
WINCH_X = -0.6; WINCH_Y = 402.0; // the foot starts port of this, forward of this
// Aft face and screws shall stay forward of the opening edge (tools/belly_panel_fastener_fit.py).
PANEL_SCREWS = [[17.5, 390.0], [17.5, 417.0], [-7.5, 413.0]];

module lug(y, z, y0, y1, z0, z1)
    difference() {
        translate([XB - LUG, y0, z0]) cube([LUG, y1 - y0, z1 - z0]);
        translate([XB - LUG - 1, y, z]) rotate([0, 90, 0]) cylinder(h = LUG + 2, d = SC);
    }

module foot_2d() {
    difference() {
        translate([XS, Y0]) square([XP - XS, YA - Y0]);
        // lightening, open to the stream each side of the lug line
        translate([5.5, Y0 + 7]) square([XP - 5.5 - 3, 9]);
        translate([5.5, Y0 + 22]) square([XP - 5.5 - 3, 19]);
        // clear of the winch's hook-pocket flange, which lies on the panel to X -1.1, Y 401
        // (tools/s9_placement_check.py)
        translate([XS - 1, Y0 - 1]) square([WINCH_X - XS + 1, WINCH_Y - Y0 + 1]);
    }
    for (s = PANEL_SCREWS)
        hull() {
            translate(s) circle(d = EAR);
            translate([s[0] > 0 ? XP - 1.5 : XS + 1.5, s[1]]) square([3, EAR], center = true);
        }
}

module mount() {
    difference() {
        translate([0, 0, Z0]) linear_extrude(FOOT) foot_2d();
        for (s = PANEL_SCREWS) translate([s[0], s[1], Z0 - 1]) cylinder(h = FOOT + 2, d = SC);
    }
    lug(Y0 + HI, BZ + HI, Y0, Y0 + 7, Z0, BZ + 5.0);
    lug(Y0 + BL - HI, BZ + HI, Y0 + BL - 5.0, YA, Z0, BZ + 5.0);
    lug(Y0 + BL - HI, BZ + BH - HI, Y0 + BL - 5.0, YA, BZ + BH - 5.0, BZ + BH);
    // aft upright on the starboard side of the board, in the bare strip aft of the SoM
    translate([XS, YA - POST, Z0]) cube([XB - XS - GAP, POST, BZ + BH - Z0]);
}

mount();
if (SHOW_BOARD) color("green", 0.5) translate([XB, Y0, BZ]) cube([BT, BL, BH]);
