// ===========================================================================
// HULL FRAME (AGENTS.md): X = +port, Y = +aft, Z = +dorsal, mm.  Modelled in place.
// cargo_belly_panel_mark.scad -- removal steps engraved on the outside of the belly panel.
//
// Owner 2026-12-27: "Add an engraved instruction mark on the exterior of the belly panel to
// indicate this required removal process."  The winch servo overhangs the port edge of the
// opening, so the panel cannot drop straight out: it must tip starboard edge down.  Sequence and
// tilt come from tools/belly_panel_fastener_fit.py.
//
// Reads from below with the nose up (starboard is then on the reader's left).  The text sits
// forward of the fairlead flange (Y 325) and aft of the panel's forward land.  The arrow is on the
// starboard side, on the edge that goes down first.
//
// PART = "coupon"  1:1 flat print sample, outside face down (print this to check legibility)
// PART = "cutter"  prisms through the panel.  Engrave to a constant depth on the curved belly:
//                  panel - (cutter - panel_outer_solid moved up by DEPTH).  The panel's skin is
//                  cut from the fused hull in S48/S49, so the cutter waits for that mesh.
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
SIZE = 3.6;                      // capital height, about 0.14 in
PITCH = 5.4;
X_LEFT = -37.0;                  // starboard end of every line
Y_TOP = 300.0;                   // tops of the first line
FONT = "Liberation Sans:style=Bold";
// Line 1 is PROVISIONAL.  The packs are only reachable through this panel, so "unplug the battery"
// cannot come first (owner, 2026-12-27).  It names the outside power cutoff that the owner is
// choosing (WBS HATCH-FAST-1); do not engrave it until that part exists.
LINES = ["POWER OFF: PULL PLUG",
         "1 TURN 10 STUDS 1/4 TURN",
         "2 LOWER LEVEL 0.9 IN",
         "3 TIP STBD EDGE DOWN",
         "4 DRAW OUT, UNPLUG LEADS"];
ARROW = [-32.0, 344.0];          // tail end, starboard side, clear of the fairlead flange

// text drawn for a reader below: +x stays +X (port), text "up" is -Y (forward)
module mark_2d() {
    for (i = [0 : len(LINES) - 1])
        translate([X_LEFT, Y_TOP + SIZE + i * PITCH]) mirror([0, 1])
            text(LINES[i], size = SIZE, font = FONT, spacing = 1.04);
    translate(ARROW) {
        polygon([[-8, 0], [-3, -5], [-3, -2], [8, -2], [8, 2], [-3, 2], [-3, 5]]);
        translate([-7.5, 11.5]) mirror([0, 1]) text("DOWN", size = SIZE, font = FONT);
    }
}

if (PART == "cutter")
    translate([0, 0, 70]) linear_extrude(30) mark_2d();
else
    difference() {
        translate([-43, 296, 0]) cube([86, 62, 2.0]);
        translate([0, 0, -1]) linear_extrude(1 + DEPTH) mark_2d();
        translate([0, 339.4, -1]) cylinder(h = 4, d = 10);   // fairlead, for orientation only
    }
