// =============================================================================
// edf_stator5_64mm.scad — five-vane airfoil stator for the 64 mm nacelle (STAND-TEST PART)
// =============================================================================
// WBS NAC-64-THRUST-OPT.  Same motor plate, tube, keys, lead exit and datums as
// edf_motor_mount_64mm.scad; only the vanes change, so the cartridge swaps one for one:
//   11 square-edged vanes, 0.079 x 0.71 in (2.0 x 18 mm)  ->  5 airfoil vanes, 0.079 x 1.42 in
//   (2.0 x 36 mm).  One of the five is the hollow lead vane, 0.24 x 1.57 in (6 x 40 mm).
// Vane shape = the "U_o4" row of docs/figures/nacelle_thrust_opt.json, same equations as
// tools/nacelle_vane_cfd.py: free-vortex metal inlet angle 16 deg at r 22.95 mm, exit turned 4 deg past
// axial to offset deviation, elliptic nose, 0.031 in (0.8 mm) tail = two printed lines.
// 5 vanes against 12 blades: 12h - 5k is never 0 or +/-1 at blade-passing frequency (h = 1), which
// 11 and 13 vanes cannot offer.
// NOT A FLIGHT PART.  The flight pods still carry the 11-vane stator.  Nothing here has been on a
// thrust stand, and no vibration survey has been run.
//
// STAGE = 2 renders the cartridge; STAGE = 1 renders the plate and vanes the pod would take.
// Author: Claude (Claude Opus 5.6, Anthropic) under the direction of Stab-Rabbit-coding, 2027-01-02.
// License: CERN-OHL-W-2.0 — see LICENSES/CERN-OHL-W 2.0 (SPDX-License-Identifier: CERN-OHL-W-2.0).
// =============================================================================
MM64_NO_RENDER = 1;
include <edf_motor_mount_64mm.scad>

N5        = 5;
A_IN      = 16.0;      // [deg] vane inlet angle at R_M
OVER      = 4.0;       // [deg] exit turn past axial
CAM_P     = 0.7;       // camber exponent
C_VANE    = 36.0;      // [mm] chord, plain vane
C_LEAD    = 40.0;      // [mm] chord, lead vane
T_TAIL    = 0.8;       // [mm]
PLATE_R   = 15.5;      // [mm] plate and root collar, 0.047 in (1.2 mm) outside the vane root radius
COLLAR_L  = 12.0;      // [mm] from the plate front.  Five joints carry what eleven did, so the root
                       // section is made taller: 12 mm of vane against 3 mm of plate edge.
NZ5 = 28;  NR5 = 8;

// z stations as a fraction of chord, close together at the nose
function s5(i) = pow(i / NZ5, 1.6);
function th5(r, s, c) = let(m1 = tan(A_IN) * R_M / r, m2 = -tan(OVER))
    mm_swirl() * (m1 * s + (m2 - m1) * pow(s, CAM_P + 1) / (CAM_P + 1)) * c / r;
function slope5(r, s) = let(m1 = tan(A_IN) * R_M / r, m2 = -tan(OVER)) m1 + (m2 - m1) * pow(s, CAM_P);
// half thickness: elliptic nose to xt, flat to xe, cubic to the tail; 0.15 floor keeps the nose solid
function ht5(s, t, xt, xe) = let(q = max(0, (s - xe) / (1 - xe)))
    max(0.15, s < xt ? t / 2 * sqrt(1 - pow(1 - s / xt, 2))
                     : T_TAIL / 2 + (t - T_TAIL) / 2 * (1 - 1.5 * q * q + 0.5 * q * q * q));

module vane5(t, c, xt, xe, r0, r1) {
    W = NR5 + 1;  S = (NZ5 + 1) * W;
    pts = [ for (sd = [-1, 1]) for (i = [0 : NZ5]) for (j = [0 : NR5])
              let(r = r0 + (r1 - r0) * j / NR5, s = s5(i),
                  a = (th5(r, s, c) + sd * ht5(s, t, xt, xe) * sqrt(1 + pow(slope5(r, s), 2)) / r)
                      * 180 / PI)
              [r * cos(a), r * sin(a), s * c] ];
    function id(sd, i, j) = sd * S + i * W + j;
    faces = concat(
        [ for (i = [0 : NZ5 - 1]) for (j = [0 : NR5 - 1])
            [id(0, i, j), id(0, i, j + 1), id(0, i + 1, j + 1), id(0, i + 1, j)] ],
        [ for (i = [0 : NZ5 - 1]) for (j = [0 : NR5 - 1])
            [id(1, i, j), id(1, i + 1, j), id(1, i + 1, j + 1), id(1, i, j + 1)] ],
        [ for (i = [0 : NZ5 - 1]) [id(0, i, 0), id(0, i + 1, 0), id(1, i + 1, 0), id(1, i, 0)] ],
        [ for (i = [0 : NZ5 - 1]) [id(0, i, NR5), id(1, i, NR5), id(1, i + 1, NR5), id(0, i + 1, NR5)] ],
        [ for (j = [0 : NR5 - 1]) [id(0, 0, j), id(1, 0, j), id(1, 0, j + 1), id(0, 0, j + 1)] ],
        [ for (j = [0 : NR5 - 1]) [id(0, NZ5, j), id(0, NZ5, j + 1), id(1, NZ5, j + 1), id(1, NZ5, j)] ]);
    polyhedron(points = pts, faces = [ for (f = faces) [ for (i = [3 : -1 : 0]) f[i] ] ], convexity = 4);
}

// Same channel window in z as the 11-vane part, so it still meets the pod's lead slot.
Z_CH0 = PLATE_T + 1.0;
Z_CH1 = VANE_C - 1.5;
XT_L  = Z_CH0 / C_LEAD;          // full thickness over the whole channel
XE_L  = Z_CH1 / C_LEAD;

// These two replace the modules of the same name in the included file.
module vanes(stage) {
    translate([0, 0, plate_z_abs(stage)]) difference() {
        union() {
            for (k = [1 : N5 - 1]) rotate([0, 0, lead_az(stage) + k * 360 / N5])
                vane5(VANE_T, C_VANE, 0.35, 0.35, HUB_R - 0.3, BORE_R + 0.6);
            rotate([0, 0, lead_az(stage)])
                vane5(LEAD_T, C_LEAD, XT_L, XE_L, HUB_R - 0.3, BORE_R + 0.6);
            cylinder(r = PLATE_R, h = COLLAR_L);
        }
        // motor can: keeps the full 0.4 mm gap across the flat vane roots
        translate([0, 0, PLATE_T]) cylinder(r = HUB_R, h = C_LEAD + 1);
        translate([0, 0, -1]) cylinder(r = PLATE_R - 1, h = PLATE_T + 2);   // the plate fills this
    }
}

module lead_core(r0, r1) {       // constant 4.4 mm slot on the lead vane's camber surface
    n = 12;
    for (i = [0 : n - 1]) hull() for (m = [i, i + 1]) {
        z = Z_CH0 + (Z_CH1 - Z_CH0) * m / n;
        for (r = [r0, (r0 + r1) / 2, r1])
            rotate([0, 0, th5(min(r, BORE_R), z / C_LEAD, C_LEAD) * 180 / PI])
                translate([r - 0.05, -LEAD_SLOT_T / 2, z - 0.005]) cube([0.1, LEAD_SLOT_T, 0.01]);
    }
}

module lead_channel_stage(stage, r_out = OD_R + 1) {
    translate([0, 0, plate_z_abs(stage)]) rotate([0, 0, lead_az(stage)]) {
        lead_core(HUB_R - 1, r_out);
        translate([BORE_R - 0.5, -LEAD_EXIT_W / 2, Z_CH0])
            cube([r_out - BORE_R + 0.5, LEAD_EXIT_W, Z_CH1 - Z_CH0]);
    }
}

assert(plate_z_abs(1) + C_LEAD < 103.2, "stage-1 vanes must end ahead of rotor 2");
assert(plate_z_abs(2) + C_LEAD < Z_AFT, "stage-2 vanes must stay inside the cartridge");
assert(LEAD_T - LEAD_SLOT_T >= 1.6 - 0.001, "lead vane side walls 0.8 mm each, as the 11-vane part");

if (STAGE == 1) stator_stage(1); else edf_motor_mount_64mm();
