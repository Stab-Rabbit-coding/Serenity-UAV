// =============================================================================
// trunnion_retainer_thread_64mm.scad — the 1-3/8-16 UN thread shared by the
// 64 mm trunnion's barrel extension (internal) and its retaining ring (external)
// =============================================================================
// Owner decision 2026-12-14 (docs/TRUNNION_POD_INTERFACE_BRIEF.md, I-A + R-E):
// a printed ring screws into a printed internal thread at the open end of the
// trunnion's bearing seat and holds the 6804ZZ outer races.  One definition here
// keeps the two printed halves of the thread in step.
//
// Size: 1-3/8-16 UN (16-thread constant-pitch series).  The basic internal minor
// diameter, 1.307 in (33.21 mm), passes the 32 mm bearings.  UN basic form:
// H = 0.866025 P, internal minor D1 = D - 1.082532 P.  ASME B1.1 table values:
// requires verification (not re-read for this file).
//
// Printing allowance (ASSUMED, coupon first — brief §10): SLS PA-CF, so the
// internal thread is opened and the external thread shrunk by PRINT_CLR radially
// on every surface, about a class 1A/1B loose fit.  Both halves are the same
// helix sense (right hand) from the same module.
//
// The thread is a single-start helix made by twisting a polar profile: at height
// z the radius at angle a is the 60 deg truncated-V profile evaluated at axial
// position (a / 360) P, so linear_extrude(twist) sweeps it into the helix.
//
// Author: Claude (Claude Opus 5.5, Anthropic) under the direction of
// Stab-Rabbit-coding, 2026-12-14, per AGENTS.md AI attribution.
// License: CERN-OHL-W-2.0 — see LICENSES/CERN-OHL-W 2.0
// (SPDX-License-Identifier: CERN-OHL-W-2.0)
// =============================================================================

UN_D        = 1.375 * 25.4;          // [mm] basic major, 34.925
UN_P        = 25.4 / 16;             // [mm] pitch, 1.5875
UN_H        = 0.866025 * UN_P;       // [mm] fundamental triangle height
UN_D1       = UN_D - 1.082532 * UN_P;   // [mm] basic internal minor, 33.207
PRINT_CLR   = 0.20;                  // [mm] radial print clearance per surface (ASSUMED)
UN_FN       = 120;                   // profile points per turn

// Truncated-V profile, 0..1 of the working depth, over one pitch (t in 0..1):
// root flat P/4, flanks, crest flat P/8 (UN basic flats: crest P/8, root P/4
// on the external; the same shape is used for both, the clearance does the rest).
function un_tri(t) =
    let(f0 = 0.125, f1 = 0.5 - 0.0625, f2 = 0.5 + 0.0625, f3 = 1 - 0.125)
    t < f0 ? 0 : t < f1 ? (t - f0) / (f1 - f0) : t < f2 ? 1
    : t < f3 ? 1 - (t - f2) / (f3 - f2) : 0;

// Helical solid: radius r_lo at the profile root, r_hi at its crest.
module un_helix(r_lo, r_hi, h) {
    pts = [for (i = [0 : UN_FN - 1])
           let(a = 360 * i / UN_FN, r = r_lo + (r_hi - r_lo) * un_tri(i / UN_FN))
           [r * cos(a), r * sin(a)]];
    linear_extrude(height = h, twist = -360 * h / UN_P, slices = ceil(h / UN_P * 48),
                   convexity = 4)
        polygon(pts);
}

// Void cut into the trunnion: minor bore + thread groove, length h.
module un_internal_cutter(h) {
    un_helix(UN_D1 / 2 + PRINT_CLR, UN_D / 2 + PRINT_CLR, h);
}

// Solid external thread of the retaining ring, length h.
module un_external_solid(h) {
    un_helix(UN_D1 / 2 - PRINT_CLR, UN_D / 2 - PRINT_CLR, h);
}
