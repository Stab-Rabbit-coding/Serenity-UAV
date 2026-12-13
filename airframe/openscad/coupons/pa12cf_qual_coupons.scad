// pa12cf_qual_coupons.scad -- SLS PA12-CF material-qualification coupons for the print-bureau test
// requests in docs/coupon-requests/ (MATSPEC_SLS_PA_CF.md sec. 8; Brief L open items).
//
// COUPON selects one part.  Every part is modelled flat on Z = 0; the build orientation (X, Y, Z /
// flat, edge, upright) is stated in the request and set by the bureau, not baked into the STL.
//   "d638"     ASTM D638 Type I tensile bar.  Nominal Type I dimensions: overall 6.50 in (165 mm),
//              grip width 0.75 in (19 mm), narrow width 0.50 in (13 mm), narrow length 2.25 in
//              (57 mm), fillet R 3.00 in (76 mm), thickness 0.125 in (3.2 mm).  REQUIRES VERIFICATION
//              against the bureau's current D638 edition before cutting; the bureau may substitute
//              its own D638 Type I file.
//   "d790"     ASTM D790 flexural bar, 5.0 x 0.50 x 0.125 in (127 x 12.7 x 3.2 mm).  REQUIRES
//              VERIFICATION against the current D790 edition (span-to-depth 16:1 sets the span).
//   "insert"   #2-56 brass heat-set insert boss (owner 2026-12-11: SAE, nearest size to M2) on a
//              grip plate, for axial pull-out and torque-out.  Bore and depth are ASSUMED (see
//              INSERT_BORE_D / INSERT_DEPTH) -- set them from the chosen insert maker's data first.
//   "lug_slot" as-printed fit detail of the aft CM07 lug pedestal: the rectangular nut-plate slot
//              with 0.012 in (0.3 mm) per-face clearance and 0.059 in (1.5 mm) walls
//              (nacelle_nozzle_servo_64mm.scad NSV_NUT, NSV_NUT_SLOT_CLR, NSV_NUT_CEIL).
//   "cover_boss" as-printed fit detail of a servo-cover insert boss rising from a 0.079 in (2.0 mm)
//              floor (NSV_F1_BOSS_D wall rule), with the #2-56 bore of "insert".
//   "d7774"    flexural-fatigue bar for the nozzle flaps (owner 2026-12-13): ASTM D7774-22 bar at the
//              flap's own depth, 5.0 x 0.50 x 0.115 in (127 x 12.7 x 2.921 mm), printed FLAT like the
//              flap (nacelle_nozzle_iris_64mm.scad FLAP_THICKNESS; NOZZLE_64MM_LOAD_STUDY.md sec. 8).
//              Bar size follows the D790 bar; REQUIRES VERIFICATION against the D7774-22 specimen clause.
// ASTM D953 pin-bearing specimens are NOT modelled: the bureau builds them to the standard
// (owner 2026-12-11).
//
// RENDER: openscad -D 'COUPON="d638"' -o pa12cf_coupon_d638.stl pa12cf_qual_coupons.scad
//         (repeat for d790, insert, lug_slot, cover_boss), or `make coupons` is not wired; see
//         airframe/stls/coupons/README.md.
//
// Author: Steve Griffing, PE(CSE), CISSP-ISSEP, CPP (GitHub Stab-Rabbit-coding) -- owner direction.
// AI note: Written by Claude (Claude Opus 5.5, Anthropic), 2026-12-11, per AGENTS.md sec. 3.
// License: CERN-OHL-W-2.0 (SPDX-License-Identifier: CERN-OHL-W-2.0)

COUPON = "d638";
IN = 25.4;
$fn = 96;

// ---- ASTM D638 Type I (nominal; REQUIRES VERIFICATION) ----
D638_LO = 6.50 * IN;   // overall length
D638_WO = 0.75 * IN;   // grip width
D638_W  = 0.50 * IN;   // narrow-section width
D638_L  = 2.25 * IN;   // narrow-section length
D638_R  = 3.00 * IN;   // fillet radius
D638_T  = 0.125 * IN;  // thickness

// ---- ASTM D790 (REQUIRES VERIFICATION) ----
D790_L = 5.0 * IN;
D790_W = 0.50 * IN;
D790_T = 0.125 * IN;

// ---- #2-56 heat-set insert (ASSUMED until checked against the chosen insert's data) ----
INSERT_BORE_D = 3.2;     // [mm] 0.126 in, ASSUMED; carried from the draft request
INSERT_DEPTH  = 4.3;     // [mm] 0.169 in, ASSUMED
BOSS_WALL     = 2.0;     // [mm] 0.079 in, AGENTS.md sec. 7 boss wall rule (as NSV_F1_BOSS_D)
BOSS_D        = INSERT_BORE_D + 2 * BOSS_WALL;   // 7.2 mm (0.283 in)
BOSS_H        = 6.0;     // [mm] 0.236 in: insert depth + 1.7 mm floor under the bore
GRIP          = [0.75 * IN, 0.75 * IN, 0.125 * IN];  // grip plate for the pull-out fixture

// ---- aft lug nut slot (from nacelle_nozzle_servo_64mm.scad) ----
NUT      = [3.8, 1.2];   // [mm] nut plate width, thickness (NSV_NUT[0], NSV_NUT[3])
NUT_LEN  = 3.8;          // [mm] plate length along the slot (NSV_NUT[1] + NSV_NUT[2])
SLOT_CLR = 0.3;          // [mm] per face (NSV_NUT_SLOT_CLR)
WALL     = 1.5;          // [mm] 0.059 in (NSV_NUT_CEIL, MATSPEC 1.5 floor)
SCREW_D  = 2.2;          // [mm] screw clearance as built (NSV_NUT_HOLE); SAE conversion pending

FLOOR_T = 2.0;           // [mm] 0.079 in pocket-floor wall for the cover-boss detail

module d638() {
    step = (D638_WO - D638_W) / 2;
    dx = sqrt(D638_R * D638_R - (D638_R - step) * (D638_R - step));   // fillet run along X
    linear_extrude(D638_T) difference() {
        translate([-D638_LO / 2, -D638_WO / 2]) square([D638_LO, D638_WO]);
        for (sx = [-1, 1], sy = [-1, 1])
            // the cut between the grip shoulders: the narrow section plus both fillets
            hull() {
                translate([sx * D638_L / 2, sy * (D638_W / 2 + D638_R)]) circle(r = D638_R, $fn = 720);
                translate([0, sy * (D638_W / 2 + D638_R)]) circle(r = D638_R, $fn = 720);
            }
    }
}

module d790() { cube([D790_L, D790_W, D790_T]); }

// ---- ASTM D7774-22 flexural fatigue, nozzle-flap depth (REQUIRES VERIFICATION) ----
D7774_T = 0.115 * IN;    // = flap FLAP_THICKNESS (owner 2026-12-13)
module d7774() { cube([D790_L, D790_W, D7774_T]); }

module insert_bore() { translate([0, 0, -0.01]) cylinder(d = INSERT_BORE_D, h = INSERT_DEPTH + 0.01); }

module insert_coupon() {
    difference() {
        union() {
            translate([-GRIP[0] / 2, -GRIP[1] / 2, 0]) cube(GRIP);
            cylinder(d = BOSS_D, h = GRIP[2] + BOSS_H);
        }
        translate([0, 0, GRIP[2] + BOSS_H - INSERT_DEPTH]) insert_bore();
    }
}

module lug_slot() {
    sw = NUT[1] + 2 * SLOT_CLR;      // slot width across the plate thickness
    sl = NUT_LEN + 2 * SLOT_CLR;     // slot length
    sd = NUT[0] + SLOT_CLR;          // slot depth (open at the top), plate width + clearance
    blk = [sl + 2 * WALL, sw + 2 * WALL, sd + WALL];
    difference() {
        cube(blk);
        translate([WALL, WALL, WALL]) cube([sl, sw, sd + 1]);
        translate([blk[0] / 2, -1, WALL + sd / 2]) rotate([-90, 0, 0]) cylinder(d = SCREW_D, h = blk[1] + 2);
    }
}

module cover_boss() {
    p = 15;
    difference() {
        union() {
            translate([-p / 2, -p / 2, 0]) cube([p, p, FLOOR_T]);
            cylinder(d = BOSS_D, h = FLOOR_T + BOSS_H);
        }
        translate([0, 0, FLOOR_T + BOSS_H - INSERT_DEPTH]) insert_bore();
    }
}

if (COUPON == "d638") d638();
else if (COUPON == "d790") d790();
else if (COUPON == "d7774") d7774();
else if (COUPON == "insert") insert_coupon();
else if (COUPON == "lug_slot") lug_slot();
else if (COUPON == "cover_boss") cover_boss();
else assert(false, str("unknown COUPON ", COUPON));
