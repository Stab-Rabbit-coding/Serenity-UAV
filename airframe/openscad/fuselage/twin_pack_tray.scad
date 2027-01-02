// twin_pack_tray.scad -- twin flat battery tray for two Tattu R-Line 6S 2200 packs forward of the
// thrust line in the one-piece head+cargo hull (plan 003 R10; tools/twin_head_pack_fit.py proves the
// fit).
//
// Owner 2026-12-27 (Brief H5, option X1): the packs go in through a roof hatch one pack wide on the
// port side.  The port pack lifts straight out; the starboard pack then slides across and follows.
//
// Aircraft datum R2 (X port+, Y aft+, Z up), mm.  Parameters are GENERATED:
//     /usr/bin/python3 tools/twin_head_pack_fit.py
//
// Parts (select with PART):
//   "tray"  -- floor, side walls (bonded to the skin), ceiling over the STARBOARD lane only, and a
//              fixed plate at each end.  The end plates hold the packs fore and aft and stop the
//              floor swaying, which the full ceiling used to do.  Two webbing straps, fixed in
//              the floor slots on the centerline, run over the port pack and through the slots at the
//              top of the port wall.  With the port pack in, the starboard pack cannot move.
//              Pads 0.04 in (1 mm) thick go under both packs where the sleds' pans were.
//              A foam spacer 0.16 in (4 mm) thick ahead of each pack holds it against the aft plate:
//              the hover balance needs both packs there.  Pull the spacer to lift the pack out.
//   "assy"  -- tray, with packs, spacers and straps shown as ghosts.
//
// The sleds and the hinged aft gate went with the old way in through the belly (retired 2026-12-27).
//
// Material: PA12-CF, FDM (REF-MAT-019).  Print the tray standing on its forward stop plate (hull +Y
// up): every hoop then lies in the layers, and each window bridges 0.47 in (12 mm) or less.
//
// Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP
// AI note: Written by Claude (model: Claude Opus 5.5, Anthropic) under the
// author's direction, 2026-10-31, per AGENTS.md §3 AI attribution.
// License: CERN-OHL-W-2.0 — see LICENSES/CERN-OHL-W 2.0
// (SPDX-License-Identifier: CERN-OHL-W-2.0)

include <twin_pack_tray_params.scad>

PART = "assy";
$fn = 32;

Z0 = TRAY_ZC - TRAY_H / 2;     // band floor
Z1 = TRAY_ZC + TRAY_H / 2;     // band ceiling
HW = TRAY_W / 2;
// Open mesh (owner 2026-12-27: "make the battery tray a mesh instead of solid").  Hoops run round
// the box in planes of constant Y and carry the pack loads; stringers tie them fore and aft.
// Sized by tools/twin_pack_tray_strength.py (79.4 g each way, FOS 3.0): keep MESH_WIN / MESH_PITCH
// and MESH_EDGE in step with that tool, which reads them from here.
MESH_PITCH = 12.0;             // [mm] 0.472 in hoop spacing along Y
MESH_WIN   =  5.4;             // [mm] 0.213 in window length along Y, so a hoop is 6.6 mm wide
MESH_EDGE  = 10.0;             // [mm] 0.394 in solid band at every box corner (peak bending)
MESH_BAR   =  3.0;             // [mm] 0.118 in stringer; windows stay <= 12 mm wide to bridge
STOP_BAR   =  4.0;             // [mm] 0.157 in bars of the forward stop plate
TOP_BAR    =  8.0;             // [mm] 0.315 in top bar of each end plate
MESH_WIN_S =  3.6;             // [mm] shorter windows in the starboard wall and ceiling
N_STRAP    =  2;               // straps over the port pack, 3/4 in webbing
PAD_L      = 44.0;             // [mm] solid pad at each strap, along Y
SLOT_L     = 20.0;             // [mm] strap slot
SLOT_W     =  2.4;
STRAP_Y    = [204.0, 260.0];
// The head narrows forward: the four outer front corners are beveled so that the tray clears the skin
// when seated and on its way in, nose up (tools/pack_bay_way_in.py).
// [sideways, up, full to this far aft of the front, faded out by] mm.  A fillet inside puts back the
// thickness the bevel takes at each closed corner, clear of the packs.
BEVEL_LOW  = [1.4, 4.3, 19.0, 27.0]; // [mm] 0.055 x 0.169 in, full to 0.75 in, gone at 1.06 in
BEVEL_TOP  = [1.0, 3.0, 19.0, 27.0]; // [mm] 0.039 x 0.118 in, within the ceiling thickness
FILLET     =  1.6;             // [mm] 0.063 in leg, inside, over the front FILLET_L
FILLET_L   = 30.0;             // [mm] 1.18 in
WALL_PAD   = [0.3, 3.0];       // [mm] 0.012 in thicker inside to 0.12 in up; the pack has 0.75 mm
// The hatch ledge crosses the tray's top at the aft end.  This step gives the ledge 0.04 in (1 mm).
LEDGE_STEP = [1.0, 5.5, 272.0]; // [mm] depth, inboard edge of the ceiling, from this Y aft
N_MESH     = floor((TRAY_Y1 - 6 - TRAY_Y0 - 2 * MESH_BAR) / MESH_PITCH);

// n windows across a span centered on 0, for one row
module win_row(span, n, len_y, thick) {
    w = (span - (n - 1) * MESH_BAR) / n;
    for (i = [0 : n - 1])
        translate([-span / 2 + i * (w + MESH_BAR), 0, 0]) cube([w, len_y, thick]);
}

function pad_row(y) = min([for (c = STRAP_Y) abs(y + MESH_WIN / 2 - c)]) < PAD_L / 2 - 1;

module end_plate_windows(y) {
    w = (TRAY_W - 5 * STOP_BAR) / 4;
    h = (TRAY_H - 3 * STOP_BAR - TOP_BAR) / 3;
    for (i = [0 : 3], j = [0 : 2])
        translate([-HW + STOP_BAR + i * (w + STOP_BAR), y - 1, Z0 + STOP_BAR + j * (h + STOP_BAR)])
            cube([w, STOP_T + 2, h]);
}

module mesh_windows() {
    for (k = [0 : N_MESH - 1]) {
        y = TRAY_Y0 + MESH_BAR + k * MESH_PITCH;
        w = (TRAY_W - 2 * MESH_EDGE - 3 * MESH_BAR) / 4;
        for (i = [0 : 3])                                    // floor; solid pads at the straps
            if (!(pad_row(y) && (i == 1 || i == 2)))
                translate([-HW + MESH_EDGE + i * (w + MESH_BAR), y, Z0 - RAIL_T - 1])
                    cube([w, MESH_WIN, RAIL_T + 2]);
        for (i = [0 : 1])                                    // starboard ceiling
            translate([-HW + MESH_EDGE + i * (w + MESH_BAR), y, Z1 - 1])
                cube([w, MESH_WIN_S, RAIL_T + 2]);
        for (s = [-1, 1])
            translate([s * (HW + RAIL_T / 2) - RAIL_T / 2 - 1, y, TRAY_ZC]) rotate([0, 90, 0])
                win_row(TRAY_H - 2 * MESH_EDGE, 2, s < 0 ? MESH_WIN_S : MESH_WIN, RAIL_T + 2);
    }
    end_plate_windows(TRAY_Y0 - STOP_T);
    end_plate_windows(TRAY_Y1);
    for (y = STRAP_Y) {
        translate([-SLOT_W / 2, y - SLOT_L / 2, Z0 - RAIL_T - 1]) cube([SLOT_W, SLOT_L, RAIL_T + 2]);
        translate([HW - 1, y - SLOT_L / 2, Z1 - 4 - SLOT_W]) cube([RAIL_T + 2, SLOT_L, SLOT_W]);
    }
}

// bevel for one long outer corner at the front: s = side (-1, 1), v = 1 up from z, -1 down
module corner_bevel(b, s, z, v) {
    x = HW + RAIL_T;
    y = TRAY_Y0 - STOP_T;
    e = 0.05;
    module section(at)
        translate([s * x, at, z]) rotate([90, 0, 0]) linear_extrude(e)
            polygon([[s, -v], [-s * b[0], -v], [-s * b[0], 0], [0, v * b[1]], [s, v * b[1]]]);
    hull() { section(y); section(y + b[2]); }
    hull() { section(y + b[2]); translate([s * (x + 1), y + b[3], z]) cube(e, center = true); }
}

module corner_fillet(s, z, v)
    translate([s * HW, TRAY_Y0 + FILLET_L, z]) rotate([90, 0, 0]) linear_extrude(FILLET_L)
        polygon([[s, -v], [-s * FILLET, -v], [-s * FILLET, 0],
                 [-s * WALL_PAD[0], v * (FILLET - WALL_PAD[0])], [-s * WALL_PAD[0], v * WALL_PAD[1]],
                 [0, v * (WALL_PAD[1] + 4 * WALL_PAD[0])], [s, v * (WALL_PAD[1] + 4 * WALL_PAD[0])]]);

// everything above the ceiling's top, and above its slope aft of Y 281, less a step d, from Y y0 aft
module roof_slope(x0, x1, d, y0) {
    y1 = TRAY_Y1 + STOP_T + 1;
    translate([x0, 0, 0]) rotate([90, 0, 90]) linear_extrude(x1 - x0)
        polygon([[y0, Z1 + RAIL_T + 0.05 - d], [281, Z1 + RAIL_T + 0.05 - d],
                 [y1, Z1 + 0.8 - d], [y1, Z1 + 6], [y0, Z1 + 6]]);
}

module tray() {
    len = TRAY_Y1 - TRAY_Y0;
    difference() {
        union() {
            // starboard ceiling, carried over both end plates so it props their top bars mid-span
            translate([-HW - RAIL_T, TRAY_Y0 - STOP_T, Z1])
                cube([HW + RAIL_T - LAT, len + 2 * STOP_T, RAIL_T]);
            for (s = [-1, 1])
                translate([s > 0 ? HW : -HW - RAIL_T, TRAY_Y0, Z0 - RAIL_T])
                    cube([RAIL_T, len, TRAY_H + RAIL_T]);
            translate([-HW, TRAY_Y0, Z0 - RAIL_T]) cube([TRAY_W, len, RAIL_T]);
            for (y = [TRAY_Y0 - STOP_T, TRAY_Y1])
                translate([-HW - RAIL_T, y, Z0 - RAIL_T])
                    cube([TRAY_W + 2 * RAIL_T, STOP_T, TRAY_H + RAIL_T]);
            for (s = [-1, 1]) corner_fillet(s, Z0, 1);
            corner_fillet(-1, Z1, -1);
        }
        mesh_windows();
        for (s = [-1, 1]) {
            corner_bevel(BEVEL_LOW, s, Z0 - RAIL_T, 1);
            corner_bevel(BEVEL_TOP, s, s < 0 ? Z1 + RAIL_T : Z1, -1);
        }
        // the roof comes down aft of Y 282: slope the top 0.06 in (1.5 mm) to follow it
        roof_slope(-HW - RAIL_T - 1, HW + RAIL_T + 1, 0, 281);
        roof_slope(-LEDGE_STEP[1], 0, LEDGE_STEP[0], LEDGE_STEP[2]);
        translate([HW - 1, LEDGE_STEP[2], Z1 - LEDGE_STEP[0]]) cube([RAIL_T + 2, 40, 5]);
    }
}

if (PART == "tray") tray();
else {
    tray();
    for (s = [-1, 1])
        %translate([s * LANE_X - CELL_H / 2, TRAY_Y0 + PACK_SPACER_T, Z0 + SLED_FLOOR_T])
            cube([CELL_H, CELL_L, CELL_W]);
    for (s = [-1, 1])
        %translate([s * LANE_X - 13.5 / 2, TRAY_Y0, Z0 + SLED_FLOOR_T])  // 0.53 in strip, PACK-SPACER
            cube([13.5, PACK_SPACER_T, CELL_W]);
    for (y = STRAP_Y)
        %translate([-0.5, y - 9.5, Z0 + SLED_FLOOR_T + CELL_W]) cube([HW + 1, 19, 1]);
}
