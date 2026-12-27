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
//   "assy"  -- tray, with packs and straps shown as ghosts.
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
        }
        mesh_windows();
        // the roof comes down aft of Y 282: slope the top 0.06 in (1.5 mm) to follow it
        translate([-HW - RAIL_T - 1, 0, 0]) rotate([90, 0, 90])
            linear_extrude(TRAY_W + 2 * RAIL_T + 2)
                polygon([[281, Z1 + RAIL_T + 0.05], [TRAY_Y1 + STOP_T + 1, Z1 + 0.8],
                         [TRAY_Y1 + STOP_T + 1, Z1 + 6], [281, Z1 + 6]]);
    }
}

if (PART == "tray") tray();
else {
    tray();
    for (s = [-1, 1])
        %translate([s * LANE_X - CELL_H / 2, TRAY_Y0 + SLED_LIP, Z0 + SLED_FLOOR_T])
            cube([CELL_H, CELL_L, CELL_W]);
    for (y = STRAP_Y)
        %translate([-0.5, y - 9.5, Z0 + SLED_FLOOR_T + CELL_W]) cube([HW + 1, 19, 1]);
}
