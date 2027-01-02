// ===========================================================================
// HULL FRAME (AGENTS.md): X = +port, Y = +aft, Z = +dorsal, mm.  Modelled in place.
// cargo_belly_panel_mark.scad -- removal steps engraved on the outside of the belly panel.
//
// Owner 2026-12-27: "Add an engraved instruction mark on the exterior of the belly panel to
// indicate this required removal process."  The winch servo overhangs the port edge of the
// opening, so the panel cannot drop straight out: it must tip starboard edge down.  Sequence and
// tilt come from tools/belly_panel_way_out.py (2027-01-02, panel flush with the canonical belly:
// lower and tip together to 30 deg; a straight drop runs the servo into the hull port wall).
//
// Reads from below with the nose up (starboard is then on the reader's left).  The text sits
// forward of the fairlead mouth (Y 325), but for the last step and aft of the panel's forward land.  The arrow is on the
// starboard side, on the edge that goes down first.
//
// PART = "coupon"  1:1 flat print sample, outside face down (print this to check legibility)
// PART = "cutter"  prisms through the panel.  tools/recut_forward_hull.py engraves them DEPTH deep
//                  into the flat outside face (Z 80) of cargo_belly_panel.stl.
//
// Print: DEPTH is two 0.008 in (0.2 mm) layers; strokes are at least 0.4 mm wide.  Fill with
// contrasting paint and wipe.  No wall falls below 0.063 in (1.6 mm) on a 0.079 in (2.0 mm) panel.
//
// Author: Steve Griffing, PE(CSE), CISSP-ISSEP, CPP
// AI note: Written by Claude Opus 5.6 (Anthropic) under the author's direction, 2026-12-27.
// License: CERN-OHL-W-2.0 (SPDX-License-Identifier: CERN-OHL-W-2.0)
// ===========================================================================
PART = "coupon";                 // [coupon, cutter]
$fn = 32;
DEPTH = 0.4;                     // 0.016 in
SIZE = 3.2;                      // capital height, about 0.13 in
PITCH = 4.6;
X_LEFT = -37.0;                  // starboard end of every line
Y_TOP = 307.6;                   // tops of the first line, aft of the forward screw heads
FONT = "Liberation Sans:style=Bold";
// Line 1: power is cut at the arming plug in the roof (owner, 2026-12-27).  Screws, not quarter
// turns, since the packs load through the roof hatch (Brief H5 X1; WBS HATCH-FAST-1).
LINES = ["PULL ROOF ARMING PLUG",
         "1 REMOVE 9 SCREWS",
         "2 LOWER + TIP STBD DOWN",
         "3 AT 30 DEG LOWER OUT"];
LAST = ["4 DRAW OUT,", "UNPLUG LEADS"];   // beside the hook pocket: the fairlead mouth is in the way
LAST_AT = [0.0, 362.0];
ARROW = [-34.0, 333.0];          // tail end, starboard side, forward of the hook pocket (Y 343) and
                                 // clear of its forward screw at (-23, 337)

// text drawn for a reader below: +x stays +X (port), text "up" is -Y (forward)
module mark_2d() {
    for (i = [0 : len(LINES) - 1])
        translate([X_LEFT, Y_TOP + SIZE + i * PITCH]) mirror([0, 1])
            text(LINES[i], size = SIZE, font = FONT, spacing = 1.04);
    for (i = [0 : 1])
        translate([LAST_AT[0], LAST_AT[1] + SIZE + i * PITCH]) mirror([0, 1])
            text(LAST[i], size = SIZE, font = FONT, spacing = 1.04);
    translate(ARROW) {
        polygon([[-8, 0], [-3, -5], [-3, -2], [8, -2], [8, 2], [-3, 2], [-3, 5]]);
        translate([-7.5, 11.5]) mirror([0, 1]) text("DOWN", size = SIZE, font = FONT);
    }
}

if (PART == "cutter")
    translate([0, 0, 70]) linear_extrude(30) mark_2d();
else
    difference() {
        translate([-43, 296, 0]) cube([86, 78, 2.0]);
        translate([0, 0, -1]) linear_extrude(1 + DEPTH) mark_2d();
        translate([0, 339.4, -1]) cylinder(h = 4, d = 10);   // fairlead, for orientation only
    }
