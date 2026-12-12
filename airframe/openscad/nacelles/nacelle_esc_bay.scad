include <../fasteners_sae.scad>   // SAE fastener table (AGENTS.md, 2026-12-12)
// ===========================================================================
// HULL-FRAME COORDINATE STANDARD - Rev R1 (2026-06-11).  See CLAUDE.md.
//   Nacelle-local print frame: duct axis = local +Z, intake at Z = 0, azimuth
//   measured from local +X.  Consumed by nacelle_pod_50mm_tandem.scad and by
//   nacelle_esc_cover.scad, which must agree on every number in this file or
//   the cover will not fit the hole it covers.
// ===========================================================================
// =============================================================================
// nacelle_esc_bay.scad — the hinged-ESC bay interface, defined once
// =============================================================================
//
// Author  : Steve Griffing, PE(CSE), CISSP-ISSEP, CPP
// Analysis and code by Claude (Claude Opus 5, Anthropic) under the author's
//           direction, per AGENTS.md §3 "Attribution and Licensing"
// License : CERN-OHL-W-2.0 — see LICENSES/CERN-OHL-W 2.0 (SPDX-License-Identifier: CERN-OHL-W-2.0)
// Date    : 2026-09-01  (Rev U; carried forward from Rev T4c)
//
// THE BOARD — owner direction, 2026-09-01
// ---------------------------------------
// Each of the two ESCs in a nacelle is TWO PCBs joined by a hinge:
//     power panel   23.0 mm
//     signal panel  10.0 mm
//     total         33.0 mm across the fold
//
// The hinge exists because the board cannot narrow.  32 mm is the floor set by
// Open-Secure-ESC's own `isolation_envelope.py` — 12.90 mm widest non-isolated
// part + 2 × (7.5 mm creepage + 1.43 mm inset) + 2 × 0.55 mm = 31.86 mm, off the
// ADM2582E/ADM2587E Table 6 clearance — and this pod's annulus is about 7 mm
// deep.  Folding does not make the board smaller; it makes its DEVIATION FROM
// THE ARC smaller, and that is the dimension the pod is short of.  Sagitta of a
// chord of width w on a circle of radius R is R − sqrt(R² − (w/2)²); at R 33:
//
//     one flat 33.0 mm board   4.42 mm   — 63 % of the annulus, gone
//     23.0 mm power panel      2.07 mm
//     10.0 mm signal panel     0.38 mm
//
// MEASURED FIT — tools/nacelle_esc_bay_fit.py.  That tool tests the OUTER
// CORNERS of each panel against the ray-cast skin, at radius
// sqrt(d_out² + (w/2)²) and azimuth φ ± atan((w/2)/d_out).  The corners are
// always the binding points, never the panel centre, which is why an earlier
// model that sized the bay as an annular SECTOR concluded the board should be
// wide and short — the exact opposite of the truth.
//
//     stack   length   Z span     area    vs as-built 32.0 × 66.1 = 2115 mm²
//     3.0 mm   74 mm   74–146   2442 mm²   115 %
//     3.5 mm   68 mm   74–140   2244 mm²   106 %
//     4.0 mm   62 mm   74–134   2046 mm²    97 %   <- BUILT
//     4.5 mm   58 mm   74–130   1914 mm²    91 %
//     5.0 mm   50 mm   74–122   1650 mm²    78 %
//     6.0 mm   16 mm   74– 88    528 mm²    25 %
//
// 4.0 mm is the stack: 1.6 mm of PCB leaves 2.4 mm for components across both
// faces plus mounting.
//
// THE RADIAL BUDGET — corrected 2026-09-06, and the correction costs 18 mm
// ------------------------------------------------------------------------
// The 62 mm figure was wrong, and it was wrong because the fit search tested the
// board against a 2.5 mm skin wall while the COVER is a separate part occupying
// its own thickness in the same space.  Everything between the seat and the
// canonical skin comes out of one budget, and the board's outer CORNERS bind:
//
//     seat R 30.2
//       + component stack        4.0
//       + cooling flow lane      1.0     <- did not exist in the first sizing
//       + cover                  2.5
//       + running clearance      0.4
//     = 7.9 mm to the skin
//
// Every millimetre of that comes straight off the board's LENGTH, because the
// bay runs out of depth before it runs out of length:
//
//     stack  lane  cover      length    area   vs COTS 2115 mm²
//      3.0   0.0    2.5        70 mm   2310     109 %
//      3.5   0.0    2.5        62 mm   2046      97 %   <- what was claimed
//      4.0   0.0    2.5        56 mm   1848      87 %
//      3.5   1.0    2.5        52 mm   1716      81 %
//      4.0   1.0    2.5        44 mm   1452      69 %   <- BUILT
//      4.0   1.0    3.0        16 mm    528      25 %
//
// **The 3.0 mm cover was costing 28 mm of board on its own** — hence the drop to
// the 2.5 mm minimum and a proud screw head.
//
// TWO WAYS TO GET THE LENGTH BACK, and both belong to the board rather than the
// airframe:
//   * `ESC_FLOW_LANE = 0` if the ESC layout guarantees a 1 mm clear lane along
//     its own length between components — the airframe then need not reserve it,
//     and the board returns to 56 mm.
//   * a 3.5 mm stack instead of 4.0 returns it to 52 mm.
// Neither is the airframe's to decide; both are recorded so the choice is
// visible.
// =============================================================================

ESC_BAY_AZ      = [68, 248];  // [deg] hinge azimuth of each bay.  NOT free: 105
                              //   and 285 are the pod's two DEEP LOBES (annulus
                              //   alive aft to Z 163 at 6.2–6.4 mm, against
                              //   Z 135–147 elsewhere) and are where the EDF
                              //   spider arms are clocked, so each bay sits
                              //   directly over its own phase-lead crossing with
                              //   no circumferential run.  Also clear of the nav
                              //   cableway (az 0) and of the trunnion and
                              //   disconnect bay (az 180).
ESC_W_POWER     =  23.0;  // [mm] power panel width   (owner direction)
ESC_W_SIGNAL    =  10.0;  // [mm] signal panel width  (owner direction)
ESC_PCB_T       =   1.6;  // [mm] PCB thickness
ESC_STACK       =   4.0;  // [mm] radial envelope: PCB + parts both faces + mount
ESC_MOUNT_R     =  30.2;  // [mm] board inner face — equals the pod's
                          //   SLEEVE_BORE_R + CAVITY_DUCT_WALL, asserted there
ESC_BAY_Z0      =  74.0;  // [mm] bay forward end
ESC_BAY_Z1      = 116.0;  // [mm] bay aft end — 44 mm of board.  This was 134
                          //   (62 mm) until 2026-09-06, and the 18 mm came off
                          //   for two reasons that had both been missed; see
                          //   THE RADIAL BUDGET below.
ESC_FLOW_LANE   =   1.0;  // [mm] clear lane above the component stack, for the
                          //   cooling air.  Set this to 0 and the board grows
                          //   back to 56 mm — see the trade below.
ESC_FIT         =   0.6;  // [mm] clearance per side around the board

// ── Access ───────────────────────────────────────────────────────────────────
// A board 33 mm across the fold cannot be threaded into a sealed annulus, so
// each bay is cut RADIALLY THROUGH THE SKIN and closed by a printed cover that
// drops into a rebate and finishes flush with the mould line.  The window is the
// union of the two panel footprints, so it is chevron-shaped and follows the
// fold — a rectangular window would either foul the fold or waste skin.
ESC_COVER_T     =   2.5;  // [mm] cover thickness — the repo minimum wall, and
                          //   every 0.5 mm above it costs ~10 mm of board
                          //   LENGTH (see the radial budget).  The M3 button
                          //   head therefore sits 0.65 mm proud rather than
                          //   flush; see ESC_CBORE_DEPTH.
ESC_LEDGE_W     =   8.0;  // [mm] cover landing band around the window
ESC_LEDGE_T     =   2.5;  // [mm] material under the cover, radially
ESC_COVER_FIT   =   0.25; // [mm] clearance per side, cover into its rebate
ESC_BOSS_OD     =   7.0;  // [mm] insert boss OD  // HELD at M3 pending owner decision (2026-12-12): #4-40 insert grows the boss to 7.54 and the servo-pocket ESC web to 2.55 < 2.6 mm
ESC_BOSS_INSET  =   4.0;  // [mm] boss centre inset from the window edge
ESC_SCREW_D     =   3.4;  // [mm] M3 clearance through the cover  // HELD at M3 pending owner decision (2026-12-12): #4-40 insert grows the boss to 7.54 and the servo-pocket ESC web to 2.55 < 2.6 mm
ESC_CBORE_D     =   6.2;  // [mm] counterbore for an M3 BUTTON head (Ø5.7×1.65)  // HELD at M3 pending owner decision (2026-12-12): #4-40 insert grows the boss to 7.54 and the servo-pocket ESC web to 2.55 < 2.6 mm
ESC_CBORE_DEPTH =   1.0;  // [mm] counterbore depth.  An M3 button head is
                          //   1.65 mm tall, so it stands 0.65 mm PROUD — a
                          //   deliberate, quantified deviation.  Sinking it
                          //   flush would need a 3.0 mm cover, and that costs
                          //   ~10 mm of board length; 0.65 mm of screw head is
                          //   the cheaper of the two, on a nacelle that already
                          //   carries a 15 mm trunnion fairing proud of the
                          //   mould line.
ESC_INSERT_D    =   3.5;  // [mm] M3 × 6 heat-set insert bore  // HELD at M3 pending owner decision (2026-12-12): #4-40 insert grows the boss to 7.54 and the servo-pocket ESC web to 2.55 < 2.6 mm
ESC_INSERT_L    =   6.0;  // [mm] insert bore depth
ESC_BOSS_DEPTH  = ESC_INSERT_L + 1.0;  // [mm] 6.0 of insert plus 1.0 of material
                          //   behind it, so a slightly over-driven insert does
                          //   not burst through into the cavity

// ── Cooling ──────────────────────────────────────────────────────────────────
// A 50 A ESC in a sealed CF-PETG annulus has no heat path at all, and CF-PETG
// conducts at ~0.25 W/mK — 2.5 mm of it over a 460 mm² footprint is 21.7 K/W,
// so conduction through the duct wall into the fan stream is not a path either.
// The cover therefore carries louvres at both ends, venting the bay to ambient.
//
// ** SIZED 2026-09-06, THEN CORRECTED 2026-09-06 — THE FLOW RUNS THE OTHER WAY. **
//
// The first sizing had this circuit taking air FROM the duct and venting it to
// the skin, driven by what it called a "~3.1 kPa inter-stage static rise".
// **There is no static rise.  The inter-stage is 2.78 kPa BELOW ambient**, and
// that circuit would have flowed backwards.
//
// The error was using thrust/area as a static pressure.  In a constant-area duct
// discharging as a free jet, the exit is AT ambient and the inlet is a full
// dynamic head BELOW it, so the fans' pressure rise exactly restores the inlet
// depression and **every station inside the duct is at or below ambient**:
//
//     station 1  duct inlet, pre-forward-fan        -5562 Pa gauge
//     station 2  INTER-STAGE = aft-fan inlet        -2781 Pa gauge
//     station 3  nozzle exit (free jet)                 +0 Pa gauge
//
// Thrust/area also conflates the fan's share with the inlet-lip suction, which
// on this duct is a 50/50 split (10.9 N each of 21.8 N) — so it overstates the
// fan's pressure rise by about 2x on top of getting the sign wrong.
//
// **The hardware is unchanged; only the direction and the labels were wrong.**
// Owner's proposal, and it is strictly better than what it replaces.
// This block used to say a duct bleed "would cost thrust, and stealing it
// without analysis is not a trade this file is entitled to make."  The analysis
// has now been done (`tools/nacelle_esc_thermal.py`) and the cost is small while
// every alternative fails:
//
//   path                                          R (K/W)   Tch at 28 A / 50 A
//   sealed bay, conduct through CF-PETG to stator   19.63     215 C / 632 C
//   same path in 6061 aluminium with a thermal pad   1.86      94 C / 246 C
//   ASPIRATED: skin inlet -> bay -> duct suction     2.84      64 C / 150 C
//
// The stator sleeve is an EXCELLENT sink — 188 cm² of wetted area at 71 m/s
// gives 0.27 K/W — but it cannot be reached.  The 0.2 mm running fit between
// the sleeve OD and the pod bore is 5.33 K/W of still air ON ITS OWN, more than
// the pod wall, the sleeve wall and the stator sink combined even at a generous
// k = 1.2 W/m·K.  Filling it is not available: the sleeve slides in and out on
// its keys, and a thermal pad across a sliding joint shears on every service.
//
// So the heat leaves in the air, not through the walls — and the fan aspirates
// it rather than the duct feeding it.  Ambient air enters through the cover
// louvres, washes both faces of the board, and is drawn out through the
// discharge ports into the aft fan's inlet:
//
//     ambient (0 Pa) -> louvres -> BAY -> discharge ports -> station 2 (-2781 Pa)
//
// At the built port area that is 4.53 g/s and 28.0 m/s over the board — 1.98 %
// of the duct's mass flow.
//
// **THRUST COST 0.99 %, against 3.95 % for the discard circuit.**  The cooling
// air is INGESTED and then pumped by the aft fan, so it leaves with the jet and
// carries its own momentum out; all it misses is the forward fan's work.  The
// discarded air, by contrast, had already been worked on and was then thrown
// away — twice the cost, for a circuit that could not flow.
//
// It also scales the right way.  The driving depression goes as Ve^2, i.e. with
// thrust, so cooling arrives with the power that needs it: 2781 Pa and 28.0 m/s
// at full throttle, 1390 Pa and 19.8 m/s at half.
//
// ** NEW REQUIREMENT THIS CREATES: ** the bay is now an unfiltered path from
// outside air INTO the aft fan.  The louvres are the screen, and that is why
// ESC_LOUVRE_W is 1.2 mm — it is a FOD criterion now, not only a printability
// one.  Anything that passes a 1.2 mm slot reaches the EDF2 rotor.
//
// STILL OPEN, and it is the flow and not the geometry: the circuit loss
// coefficient is ASSUMED K = 3 (one velocity head each for inlet, bay and
// discharge).  Whether the bay delivers 28 m/s needs CFD or a bench flow test.
// See airframe/wings-nacelles/WBS.md §1.1.3.8.
// The louvres are the circuit's INLET and they are AFT-ONLY.  Slots at both ends
// short-circuit: the forward field sat directly over the discharge ports at
// Z 76-88, so air would have entered and left again without ever crossing the
// board.  One field at the aft end forces the full-length traverse.
ESC_LOUVRE_N    =   8;    // [count] slots, aft field only
ESC_LOUVRE_W    =   1.2;  // [mm] slot width (Z).  TWO CRITERIA MEET HERE: two
                          //   extrusions at a 0.6 mm nozzle, AND the coarse FOD
                          //   limit — see the screen note below.
ESC_LOUVRE_L    =  24.0;  // [mm] slot length (circumferential)
ESC_LOUVRE_P    =   3.0;  // [mm] slot pitch (1.8 mm rib)

// ── FOD screen (owner direction, 2026-09-06) ─────────────────────────────────
// Aspirating rather than bleeding made the bay an unfiltered path from outside
// air INTO the aft fan.  A woven screen closes it, bonded into a rebate in the
// cover's inner face over the louvre field.
//
// WHAT THE SCREEN BUYS IS NOT WHAT IT LOOKS LIKE.  The louvres are already
// 1.2 mm wide and standard insect mesh has a ~1.2 mm aperture — no better in
// that dimension.  The gain is the OTHER dimension: a 1.2 x 24 mm slot passes a
// 1.2 x 24 mm sliver; a square aperture passes only 1.2 x 1.2.  The screen bounds
// the second dimension, which a slot cannot.
//
// AND THE LOUVRES HAD TO GROW TO CARRY IT.  A screen's free area is beta =
// (aperture/(aperture+strand))^2, so it throws away a third to a half of the
// geometric opening.  At the old 144 mm2 an insect mesh left 95 mm2 free —
// exactly the discharge-port throat, so the inlet would have BECOME the
// restriction.  At 230 mm2:
//
//     screen                         beta    free area   vs throat   flow
//     none                          1.000     230 mm2      2.42x     100 %
//     insect mesh, 1.2 mm aperture  0.657     151 mm2      1.59x      98 %
//     no-see-um,   0.6 mm aperture  0.498     115 mm2      1.21x      96 %
//     fine,        0.4 mm aperture  0.379      87 mm2      0.92x      91 %  <- inlet becomes the throat
//
// **No-see-um (0.6 mm) is the selection**: it bounds FOD at 0.6 mm in BOTH
// dimensions for 4 % of the flow, where the coarse mesh only matches the slot.
// The fine 0.4 mm mesh is where the trade breaks down.
ESC_MESH_REBATE   = 0.6;  // [mm] rebate depth in the cover's inner face
ESC_MESH_MARGIN   = 3.0;  // [mm] rebate oversize around the louvre field

// ── Discharge ports (Rev T4d, 2026-09-06; direction corrected same day) ─────
// Where the cooling air GOES — into the duct, not out of it.  They have to be at
// Z 74–90: that is the only part of the bay where the POD's own bore is the flow
// boundary.  Aft of Z 90 the stator and aft-spider sleeves line the duct, so a
// hole in the pod wall there would open into the sleeve clearance rather than
// the airflow, and drilling both would put the circuit across a sliding joint.
//
// Z 74–90 is downstream of the forward rotor and upstream of the aft fan, so it
// sits at the same −2781 Pa station-2 depression as the inter-stage proper.
//
// These are the circuit's THROAT — 95 mm² against 144 mm² of louvre — so the
// flow is set here and the louvres cannot choke it.
//
// Teardrop profile, not round: the hole axis is radial, so it is a HORIZONTAL
// hole in the print, and the top of a horizontal circle is an unsupported arc.
// A 45° apex removes it (3d-print-design FDM rules, "Horizontal holes").  It
// also adds a little area, which is free.
ESC_BLEED_N     =    4;   // [count] discharge ports per bay
ESC_BLEED_D     =  5.5;   // [mm] port diameter — 4 x Ø5.5 = 95 mm2, giving
                          //   4.53 g/s at K = 3 against the 2781 Pa depression
ESC_BLEED_Z     = [76.0, 80.0, 84.0, 88.0];  // [mm] stations, all inside 74–90


// ── Derived fold geometry ────────────────────────────────────────────────────
// Each panel is tangent to the same inner cylinder, so its half-angle is
// atan((w/2) / ESC_MOUNT_R) and the fold angle is the sum of the two.  At
// R 30.2 that is 20.85° + 9.40° = 30.25°, so the panels sit at 149.75° to each
// other — a shallow fold, well inside what a flex hinge will take.
function esc_a_pow() = atan((ESC_W_POWER  / 2) / ESC_MOUNT_R);
function esc_a_sig() = atan((ESC_W_SIGNAL / 2) / ESC_MOUNT_R);


// ── Module: esc_bay_footprint ────────────────────────────────────────────────
// The two panel envelopes, optionally grown by `pad` on every side.  `r_out`
// lets one footprint serve as the board pocket, the access window, and the
// cover's own outline — which is the point: three features that must match
// cannot be drawn three times.
module esc_bay_footprint(az_hinge, r_out, pad = 0) {
    union() {
        esc_panel_slab(ESC_W_POWER + 2 * (ESC_FIT + pad),
                       az_hinge + esc_a_pow(),
                       ESC_MOUNT_R - pad, r_out,
                       ESC_BAY_Z0 - pad, ESC_BAY_Z1 + pad);
        esc_panel_slab(ESC_W_SIGNAL + 2 * (ESC_FIT + pad),
                       az_hinge - esc_a_sig(),
                       ESC_MOUNT_R - pad, r_out,
                       ESC_BAY_Z0 - pad, ESC_BAY_Z1 + pad);
    }
}


// ── Module: esc_boss_cylinders ───────────────────────────────────────────────
// Six fastener positions per bay as long radial cylinders, to be clipped against
// the skin by the caller.  Three down each long side of the WIDE panel's window
// — the narrow panel's sides sit too close to the fold to carry a Ø7 boss.
module esc_boss_cylinders(az_hinge, dia) {
    off = ESC_W_POWER / 2 + ESC_FIT + ESC_BOSS_INSET;
    for (dy = [-off, off],
         z  = [ESC_BAY_Z0 + 6, (ESC_BAY_Z0 + ESC_BAY_Z1) / 2, ESC_BAY_Z1 - 6])
        rotate([0, 0, az_hinge + esc_a_pow()])
            translate([0, dy, z])
                rotate([0, 90, 0])
                    cylinder(d = dia, h = 60, center = false);
}
