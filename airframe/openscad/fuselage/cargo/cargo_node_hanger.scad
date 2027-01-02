// ===========================================================================
// HULL FRAME (AGENTS.md): X = +port, Y = +aft, Z = +dorsal, mm.  Modelled in place.
// cargo_node_hanger.scad -- roof hanger and slide-in carrier for aft avionics nodes N2 and N4.
//
// WBS NODE-SADDLE.  Replaces the pouch saddle that hung on the retired battery cradle.  Each node
// is a bare PocketBeagle 2 Industrial and cape: 55 x 35 mm boards, four cape corner holes 3 mm in
// from each edge (Pilot.kicad_pcb, TACCO.kicad_pcb).  The cape's outer face goes toward the carrier
// and its #0-80 socket heads sit under the PB2-I, which plugs on last (see
// tools/gen_bay_a_fwd_mounts.py; cape holes 1.8 mm, WBS NODE-CAPE-HOLES).  CN3's cape stands with its
// board X = 55 end up, FC3's with its X = 0 end up, so the tall parts meet their windows.  The
// carrier then slides up between two hangers and one #2-56 screw, driven from below through the
// belly panel opening, locks it.  Station: tools/cargo_duct_layout_fit.py (node N2 / node N4).
//
// The hangers bolt to two ribs under the canonical roof skin (underside Z 226, drawn by
// tools/generate_roof_rebuild.py; until 2027-01-02 they hung from the antenna cup floors).  Their
// #2-56 x 1/4 in socket head screws go up from below, heads in the hex pockets of the feet, into
// nuts slid into the ribs.  No insert and no thread in plastic, so no insert pull-out allowable is
// needed, and no screw shows on the roof.
//
// PART: "carrier", "hanger_fwd", "hanger_aft" = print parts; "assembly" = N2 (starboard).
// SIDE: -1 starboard (N2), +1 port (N4, the mirror image).
//
// Print: PA12-CF20.  Hangers lie on their outer Y face, so the layers follow the L.  The carrier
// lies on its outboard face; its bottom shelf stands up from the bed.
//
// Author: Steve Griffing, PE(CSE), CISSP-ISSEP, CPP
// AI note: Written by Claude Opus 5.6 (Anthropic) under the author's direction, 2026-12-27.
// License: CERN-OHL-W-2.0 (SPDX-License-Identifier: CERN-OHL-W-2.0)
// ===========================================================================
include <../../fasteners_sae.scad>
$fn = 36;
PART = "assembly";
SIDE = -1;

BL = 55.0; BW = 35.0; HI = 3.0;       // board along Z, along Y, hole inset
BY0 = 384.0; BZ0 = 164.5;             // board forward edge, bottom edge
STACK = 1.6 + 3.81 + 9.0;             // cape PCB, TSM-DV strip body, PB2-I (calipers 2026-12-27)
XP0 = 30.4; TP = 2.0;                 // carrier inboard face |X|, thickness
SO = 4.8;                             // post height: over the side-entry connectors (4.25), and
                                      // 2 mm left to the Flight Engineer logic module
ZC = 225.9;                           // top of the foot (roof rib underside 226.0)
ZT = 222.0;                           // top of carrier, bottom of the feet
SLIP = 0.25;                          // carrier in groove, per side
RY = [381.0, 422.0];                  // carrier edges
RW = 2.0;                             // hanger wall outside the carrier edge
LIP = 2.0;                            // groove lips, X
ENG = 2.2;                            // groove depth, Y
ZB = 163.4;                           // hanger bottom, shelf top
SHELF = 2.0;
SX = [24.5, 41.5];                    // foot screws |X|
SY = [388.0, 407.5];                  // foot screws Y, forward and aft hanger
SC = fs_clear(FS_2_56); NUT = fs_nut_af(FS_2_56) / cos(30) + 0.3;
SB = fs_clear(FS_0_80); NUTB = fs_nut_af(FS_0_80) / cos(30) + 0.3;   // board screws
LX = 38.0;                            // lock screw |X|, aft hanger only
// The tilt brake, its guide and the worm wheel sit just outboard of the forward hanger (|X| from
// 35.1, Z 128 to 193, up to Y 404), so nothing on it passes XF below ZF.
XF = 34.7; ZF = 195.0;

module zhole(x, y, z, h, d) translate([x, y, z]) cylinder(h = h, d = d);
module xhole(y, z, x, h, d) translate([x, y, z]) rotate([0, 90, 0]) cylinder(h = h, d = d);

// all parts are drawn on the port side (X positive outboard) and mirrored by side()
module side() if (SIDE < 0) mirror([1, 0, 0]) children(); else children();

module carrier() difference() {
    union() {
        difference() {
            translate([XP0, RY[0] + SLIP, ZB - SHELF])
                cube([TP, RY[1] - RY[0] - 2 * SLIP, ZT - ZB + SHELF - 0.5]);
            // weight and cooling windows; the top one also clears the antenna connector
            translate([XP0 - 1, BY0 + 7, BZ0 + 5]) cube([TP + 2, BW - 14, 14.5]);
            translate([XP0 - 1, BY0 + 7, BZ0 + 24.5]) cube([TP + 2, BW - 14, 44.5]);
        // window for Pilot's J-PWM (FC3, port)
        translate([XP0 - 1, BY0 + BW - 8.5, BZ0 + BL - 28.8]) cube([TP + 2, 6.7, 22]);
        }
        for (y = [HI, BW - HI], z = [HI, BL - HI])
            translate([XP0 - SO, BY0 + y, BZ0 + z]) rotate([0, 90, 0])
                cylinder(h = SO + 0.1, d1 = 4.4, d2 = 6.0);   // tapered off the cape's nearest pads
        // shelf under the hangers, takes the lock screws
        translate([XP0, RY[0] - RW, ZB - SHELF])
            cube([XF - XP0, RY[1] - RY[0] + 2 * RW, SHELF]);
        translate([XP0, RY[1] + RW - 7, ZB - SHELF]) cube([LX + 3.2 - XP0, 7, SHELF]);
        // web that stiffens the shelf
        translate([XP0, BY0 + 6, ZB - SHELF]) cube([TP + 1.4, BW - 12, 5]);
    }
    for (y = [HI, BW - HI], z = [HI, BL - HI]) {
        xhole(BY0 + y, BZ0 + z, XP0 - SO - 1, 20, SB);
        translate([XP0 + TP - 1.6, BY0 + y, BZ0 + z]) rotate([0, 90, 0]) cylinder(h = 2, d = NUTB, $fn = 6);
    }
    zhole(LX, LY, ZB - SHELF - 1, SHELF + 2, SC);
    // slots and grooved lugs for the two PB2-I ties (gen_bay_a_fwd_mounts.py with_tie_lugs)
    for (z = [5.3, BL - 5.3], e = [0, 1]) translate([0, e ? BY0 + BW : BY0 - 1.2, BZ0 + z]) {
        for (k = [-1, 1]) translate([XP0 - 1, 0, k * TW - TW / 2]) cube([TP + 2, 1.2, TW]);
        translate([XP0 + TP - 0.6, -0.4, -TW / 2 - 0.01]) cube([2, 2.0, TW + 0.02]);
    }
}
TW = 1.8;                             // tie width, slot width, lug width
LY = RY[1] - 1.6;

// hanger for one carrier edge; s = +1 forward (carrier edge at RY[0]), -1 aft
module hanger(s) {
    edge = s > 0 ? RY[0] : RY[1];
    outer = edge - s * RW;                       // face on the print bed
    depth = RW + ENG;                            // Y width of the upright at the groove
    yy = s > 0 ? SY[0] : SY[1];
    difference() {
        union() {
            // upright: lips and back
            span(outer, s, depth) translate([XP0 - LIP - SLIP, ZB]) square([2 * LIP + TP + 2 * SLIP, ZC - ZB - 2]);
            // spine behind the back lip, wider toward the roof where the bending is highest
            if (s < 0) {
                span(outer, s, 7.0) translate([XP0 + TP + SLIP, ZB]) square([LX + 3.2 - XP0 - TP - SLIP, 9]);
                span(outer, s, 5.0) polygon([[XP0 + TP + 0.7, ZB + 1], [36.0, ZB + 1], [36.0, 192], [42.5, 209],
                                             [SX[1] + 3.5, ZT + 0.5], [SX[1] + 3.5, ZC - 1], [XP0 + TP + 0.7, ZC - 1]]);
            } else
                span(outer, s, 5.0) polygon([[XP0 + TP + 0.7, ZB + 1], [XF, ZB + 1], [XF, ZF], [42.5, 209],
                                             [SX[1] + 3.5, ZT + 0.5], [SX[1] + 3.5, ZC - 1], [XP0 + TP + 0.7, ZC - 1]]);
            // foot under the roof rib, reaches the screws
            span(outer, s, abs(yy - outer) + 4) translate([SX[0] - 4, ZT]) square([SX[1] - SX[0] + 8, ZC - ZT]);
        }
        // foot lightening between the screws, clear of the upright
        translate([SX[0] + 4.5, s > 0 ? outer + 7.5 : yy + 0.5, ZT - 1]) cube([SX[1] - SX[0] - 9, s > 0 ? 1.5 : 9.5, 6]);
        // the roof falls away aft and outboard
        if (s < 0) translate([0, 0, ZT]) linear_extrude(20)
            polygon([[47.6, 402], [42.6, 413.5], [38.4, 420], [38.4, 430], [60, 430], [60, 402]]);
        // groove
        translate([XP0 - SLIP, s > 0 ? edge : edge - 30, ZB - 1]) cube([TP + 2 * SLIP, 30, ZT - ZB + 1]);
        for (x = SX) { zhole(x, yy, ZT - 30, 40, SC); translate([x, yy, ZT - 30]) cylinder(h = 31.7, d = NUT, $fn = 6); }
        // lock screw, nut slid in from the open Y face
        if (s < 0) zhole(LX, LY, ZB - 1, 12, SC);
        if (s < 0) hull() for (d = [0, 10]) translate([LX, LY + s * d, ZB + 4]) rotate(30) cylinder(h = 1.9, d = NUT, $fn = 6);
    }
}
module span(y, s, w) translate([0, s > 0 ? y : y - w, 0]) translate([0, w, 0]) rotate([90, 0, 0]) linear_extrude(w) children();

module boards() color("green") translate([XP0 - SO - STACK, BY0, BZ0]) cube([STACK, BW, BL]);

side() {
    if (PART == "carrier" || PART == "assembly") carrier();
    if (PART == "hanger_fwd" || PART == "assembly") hanger(1);
    if (PART == "hanger_aft" || PART == "assembly") hanger(-1);
    if (PART == "boards") boards();
}
