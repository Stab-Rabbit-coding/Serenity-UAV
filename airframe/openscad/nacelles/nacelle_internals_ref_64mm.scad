// nacelle_internals_ref_64mm.scad -- REFERENCE envelopes (not printed parts) of the 64 mm
// nacelle's bought-in internals, so the full assembly has a placed solid for every item:
//   * QF2822 motor cans (Ø27.8 x 58 mm behind each motor plate) and the two 12-blade rotors
//     (discs Ø63.2 x 10.7 mm; the r 31.6 mm tip radius is VERIFY, QX publish none);
//   * the four 70 A ESC boards (G1 bays): each board's two folded panels, PCB plus parts, from
//     the panel's inner face out to bay_env - 1.0 mm (the 1.0 mm cooling lane excluded).
// Stations are the pod's own (nacelle-local, duct axis +Z from the intake face) and the ESC
// panels come from the pod's ESC_BAYS table through esc_panel_slab(), so they obey the B1 mirror
// (PYLON_SIDE) exactly as the pod's bays do.  Hull frame: the pod's bake transform
// (tools/bake_hull_frame.py NacelleInternals64_*).  Closes the serenity_assembly.py
// COVERAGE GAP lines (S5, 2026-12-06).  Not in the BOM or any mass roll-up.
//
// RENDER: openscad -D SWIRL_DIR=1 -D PYLON_SIDE=1 -D NACELLE_SIDE=1 -o <stbd.stl> this file
//         (port: all three -1).
//
// Author: Claude (Claude Opus 5.5, Anthropic) under the direction of Stab-Rabbit-coding, per
// AGENTS.md AI attribution.
// License: CERN-OHL-W-2.0 -- see LICENSES/CERN-OHL-W 2.0 (SPDX-License-Identifier: CERN-OHL-W-2.0)

include <nacelle_pod_64mm_tandem.scad>
P64_NO_RENDER = true;

REF_ROTOR_Z  = 30.5;          // rotor-1 hub face (tools/nacelle_mass_cg_64.py ROTOR_Z)
REF_STAGE    = 72.7;          // stage pitch (tools/nacelle_mass_cg_64.py STAGE)
REF_ROTOR_R  = 31.6;          // VERIFY (no QX rotor drawing)
REF_ROTOR_T  = 10.7;
REF_CAN_R    = 13.9;          // QF2822 can, REF-EDF-003 (VERIFY on a unit)
REF_CAN_L    = 58.0;
REF_PLATE_Z  = [42.2, 115.9]; // motor plate front faces (nacelle64_assembly_check.py)
REF_PLATE_T  = 3.0;

module ref_rotors() {
    for (k = [0, 1]) translate([0, 0, REF_ROTOR_Z + k * (REF_STAGE + 1.0)])
        cylinder(r = REF_ROTOR_R, h = REF_ROTOR_T, $fn = 96);
}
module ref_motors() {
    for (z = REF_PLATE_Z) translate([0, 0, z + REF_PLATE_T])
        cylinder(r = REF_CAN_R, h = REF_CAN_L, $fn = 72);
}
module ref_esc_boards() {
    for (b = ESC_BAYS) {
        r1 = ESC_MOUNT_R + bay_env(b) - 1.0;
        esc_panel_slab(ESC_W_POWER, bay_az(b) + esc_a_pow(), ESC_MOUNT_R, r1, bay_z0(b), bay_z1(b));
        esc_panel_slab(ESC_W_SIGNAL, bay_az(b) - esc_a_sig(), ESC_MOUNT_R, r1, bay_z0(b), bay_z1(b));
    }
}

ref_rotors();
ref_motors();
ref_esc_boards();
