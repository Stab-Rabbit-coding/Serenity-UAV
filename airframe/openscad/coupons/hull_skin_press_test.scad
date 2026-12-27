// hull_skin_press_test.scad -- panels and frames for the bare 0.060 in fuselage skin press test
// (WBS HULL-SKIN-PRESS, Brief H2 option X1, owner 2026-12-27; steps: docs/HULL_SKIN_PRESS_TEST.md).
//
// PART "panel" is the skin sample; "frame" is the open box it rests on.  R is the panel's INNER
// radius in inches, 0 for flat; T is the panel thickness in inches.  One frame fits both
// thicknesses because the frame carries the inner face.
//
// The panel lies loose on a 0.20 in ledge all round (simply supported, as modeled in
// tools/hull_foam_skin.py panel()); the shoulder outside the ledge stops the arch from spreading.
// The free opening is 4.00 x 4.00 in, measured along the inner face.
// Panels are modeled as they lie in the frame; build orientation is in the test steps.
//
// RENDER: openscad -D 'PART="panel"' -D R=2.5 -D T=0.060 -o x.stl hull_skin_press_test.scad
//
// Author: Steve Griffing, PE(CSE), CISSP-ISSEP, CPP -- owner direction.
// AI note: Written by Claude (Anthropic, Claude Opus 5.6), 2026-12-27, per AGENTS.md sec. 3.
// License: CERN-OHL-W-2.0 (SPDX-License-Identifier: CERN-OHL-W-2.0)

PART = "panel";      // "panel" or "frame"
R = 2.5;             // [in] inner radius, 0 = flat
T = 0.060;           // [in] panel thickness
IN = 25.4;
$fn = 360;

OPEN  = 4.00 * IN;   // free opening, along the inner face and along the axis
LEDGE = 0.20 * IN;
CLR   = 0.015 * IN;  // panel to shoulder, per side
SHLD  = 0.20 * IN;   // shoulder thickness
LIP   = 0.12 * IN;   // shoulder height above the ledge
BELOW = 2.00 * IN;   // clear height under the lowest edge of the panel
DOOR  = [2.4 * IN, 1.75 * IN];    // indicator access, both end walls

RI = R * IN;
// half width, along the inner face, to: opening / panel edge / shoulder face / outside
HO = OPEN / 2;
HP = HO + LEDGE - CLR;
HS = HO + LEDGE;
HX = HS + SHLD;

function deg(s) = s / RI * 180 / PI;

// Wedge of the cross-section between -s and +s along the inner face, between radii r0 and r1.
module sector(s, r0, r1) {
    a = deg(s);
    n = 90;
    polygon(concat([for (i = [0:n]) let (q = -a + 2 * a * i / n) [r1 * sin(q), r1 * cos(q)]],
                   [for (i = [n:-1:0]) let (q = -a + 2 * a * i / n) [r0 * sin(q), r0 * cos(q)]]));
}

module prism(l) rotate([90, 0, 0]) translate([0, 0, -l / 2]) linear_extrude(l) children();

module panel() {
    t = T * IN;
    if (R == 0) translate([-HP, -HP, 0]) cube([2 * HP, 2 * HP, t]);
    else translate([0, 0, -RI * cos(deg(HP))]) prism(2 * HP) sector(HP, RI, RI + t);
}

module frame() {
    // z = 0 at the bench; zl = height of the ledge's outer edge
    zc = R == 0 ? 0 : BELOW - RI * cos(deg(HS));          // arc center height
    wx = R == 0 ? HX : (RI + LIP) * sin(deg(HX));         // half width outside
    wi = R == 0 ? HO : RI * sin(deg(HO));                 // half width of the opening
    difference() {
        // walls up to the ledge surface plus the shoulder
        intersection() {
            translate([-wx, -HX, 0]) cube([2 * wx, 2 * HX, BELOW + 3 * IN]);
            if (R == 0) translate([-wx, -HX, 0]) cube([2 * wx, 2 * HX, BELOW + LIP]);
            else union() {
                translate([0, 0, zc]) prism(2 * HX) sector(HX, 0.1, RI + LIP);
                translate([-wx, -HX, 0])
                    cube([2 * wx, 2 * HX, zc + (RI + LIP) * cos(deg(HX)) + 0.3]);  // 0.3: no shared edge
            }
        }
        // seat for the panel
        if (R == 0) translate([-HS, -HS, BELOW]) cube([2 * HS, 2 * HS, IN]);
        else translate([0, 0, zc]) prism(2 * HS) sector(HS, RI, RI + 2 * IN);
        // opening, straight down through the frame
        translate([-wi, -HO, -1]) cube([2 * wi, 2 * HO, BELOW + 4 * IN]);
        // indicator access through both end walls
        translate([-DOOR[0] / 2, -HX - 1, -1]) cube([DOOR[0], 2 * HX + 2, DOOR[1] + 1]);
    }
}

if (PART == "panel") panel();
else if (PART == "frame") frame();
else assert(false, str("unknown PART ", PART));
