# Brief M: Where the spar clamp goes (WA-R3 / WA-R17)

Status: **DECISION REQUIRED (owner)**, 2026-12-07. Analytical and unreviewed. ENGINEERING REVIEW
REQUIRED before any option is built.

Author: Steve Griffing, PE(CSE), CISSP-ISSEP, CPP (GitHub Stab-Rabbit-coding), owner direction:
"Give me a detailed decision brief for the spar-collar".
AI note: Brief and measurements by Claude (Claude Opus 5.5, Anthropic), 2026-12-07, per AGENTS.md
sec. 3.
License: CC BY-SA 4.0 (SPDX-License-Identifier: CC-BY-SA-4.0)

---

## 1. The decision

The CF spar is **bonded in the wing** and **clamped in the fuselage**, so the wing and spar come
off as one assembly (`docs/WING_ATTACH_INTERFACE.md` §3.4). The clamp is required by WA-R3:
- ≥ 0.20 in (5 mm) wall over the Ø0.79 in (20 mm) spar;
- M3 heat-set inserts and 2 screws;
- a positive split gap when clamped;
- no set screws.

On 2026-11-28 it was built as a separate part, `spar_split_collar.scad`: Ø1.19 × 0.79 in
(30.2 × 20 mm), 0.024 lbm (11.1 g) each. **It has no clear station.** The question is where the
clamp goes and what form it takes.

## 2. What constrains it (measured 2026-12-07, port side, hull frame)

Measured on the published meshes. The spar line is hull Y 339.4, Z 146.85; X is spanwise.
Starboard is the X-mirror.

| X (in / mm) | What is there | Source |
|---|---|---|
| > 3.46 in (> 88 mm) | Wing root (spar bonded inside) | `wing_port_s1223_revo.stl` |
| 3.11-3.50 in (79-89 mm) | Bonded root flange (moment path, 5 mm plate on the wall inner face) | `wing_root_flange_port.stl` |
| 2.75-3.39 in (69.85-86.2 mm) | **Ø30.1 socket boss** in the hull, 18.5 mm reach (shear path) | hull `head_cargo_shell24_2mm_merged_hatch.stl` |
| < 2.75 in (< 69.85 mm) | **Cargo bay clear span** starts here; the socket reach is bounded by it (`merge_cargo_interior.py`: "the cargo bay's clear span begins at hull X -100 [R1]") | hull source |
| 2.13-2.75 in (54-70 mm) | A **hull web 0.39-0.98 in (10-25 mm) aft of the spar axis** (Y 349-364, Z 136-154) fills the aft arc of any ring round the spar: 50 mm³ per 2 mm of length in the collar annulus | ray and section scan |
| 1.97-2.13 in (50-54 mm) | **Tilt-actuator bracket web**, which wraps the spar | `tilt_actuator_bracket_port.stl` |
| 1.18-1.97 in (30-50 mm) | **3.0 in landing-gear legs** cross the spar annulus | `lg_r6_3_0in_hull_legs.stl` |

The source code states the design intent: "the printed boss and the clamp share one envelope"
(`merge_cargo_interior.py`, `WING_SPAR_BOSS_OD = 30.1`).

### Clash results for the separate collar (built part, 2 ears)

| Placement | Clash |
|---|---|
| Against the flange face, X 59.1-79.1 mm | **0.21-0.24 in³ (3,500-3,900 mm³)** in the hull and boss at every clock angle |
| Against the boss face, X 49.85-69.85 mm (20 mm long) | Hull web 382 mm³ at all clocks; **tilt bracket 314-536 mm³ at all clocks**; 3.0 in gear legs 4-167 mm³ |
| Shortened to 15 mm, X 54.6-69.6 | Tilt bracket clear; **hull web 375-674 mm³ at all clocks** |
| Shortened to 12 mm, X 57.6-69.6 | Hull web 282-458 mm³ at all clocks |

**There is no clock angle and no length at which the built collar fits without editing the hull or
the bracket.** Every placement inboard of the boss face is also inside the cargo bay's clear span.

## 3. Loads and grip (ESTIMATE)

| Item | Value | Basis |
|---|---|---|
| Wing torsion about the spar, ultimate | 0.41 N·m (3.6 lbf·in) | WING_ATTACH_INTERFACE §3.5 |
| Socket shear (the boss's own job) | 0.31 MPa, FOS 16 | merge_cargo_interior.py |
| Spanwise (axial) load to hold, ultimate | about 17 lbf (76 N): one wing + nacelle side, about 2.9 lbm (1.3 kg) × 4 g × 1.5 | **ESTIMATE**. Mass from the AUW ledger (nacelle 980 g + wing share); spanwise g is ASSUMED. REQUIRES VERIFICATION |
| Grip of a 2 × M3 split clamp | axial ≈ μ · 2π · T = **about 280 lbf (1,260 N)**; torsion ≈ 12.6 N·m | **ESTIMATE**: 0.3 N·m per screw, K = 0.2 gives T ≈ 500 N per screw (both ASSUMED); μ 0.2 CF on PA (ASSUMED) |
| Contact pressure (14 mm grip) | about 1,030 psi (7.1 MPa) | Against about 5,400 psi (37 MPa) PA CF Z compression (MATSPEC §2.4, ASSUMED = tensile × 0.44). Creep is unquantified: coupon |

Grip is not the problem: it is more than ten times the estimated need in every option below. The
problems are **where the clamp physically fits** and **how a slotted printed part creeps**.

## 4. Options

| | Option | What changes | Fit (measured) | For | Against |
|---|---|---|---|---|---|
| **M1** | **Integral pinch-boss: make the hull's Ø30.1 socket boss the clamp** | Hull edit in `merge_cargo_interior.py`: a 2 mm axial slit through the boss wall at the aft clock (0°, +Y), two ears on the aft side (X 70.5-84.5, r 15-26 mm) with M3 heat-set inserts, screws vertical, heads up. Retire `PRINT-SPAR-COLLAR` (2 parts, -0.049 lbm / -22 g) | Ear block at clock 0: 2.7 mm³ hull (a local trim); every other clock 87-447 mm³. Driver path from above 0.53-1.59 in (13.5-40.5 mm); from below about 1.2 mm only. Nothing enters the cargo bay | Matches the stated design intent. No new part, nothing in the bay, does not touch the bracket or gear. The clamp sits where the shear is reacted | **The boss is fused to the wall at its outboard end**, so the split closes like two cantilever fingers, not a ring. The 1.6 mm closure (π × (20.4 - 19.9)) may grip only at the inboard end. Needs a printed coupon of the boss segment. The hull is one SLS part: re-merge plus the Blender pipeline. Socket shear area falls about 3 % (FOS about 15.5) |
| **M2** | **Short separate collar inboard of the boss, plus a local trim of the aft hull web** | Collar 12-15 mm long at X 54.6-69.6, ears forward (clock 180). Hull edit: notch the aft web where it crosses the collar ring | After a web notch: bracket clear at L ≤ 15 mm; gear legs clear inboard of X 50 | Keeps the built part (shortened); the clamp is replaceable without touching the hull | **Intrudes 12-15 mm into the cargo bay's clear span** (needs a `cargo_layout_fit.py` re-check, UNVERIFIED). Still a hull edit (the web). A shorter collar raises contact pressure about 1.7x (creep) |
| **M3** | **Clamp in the tilt-actuator bracket** | The bracket web (X 50-54), which already wraps the spar, becomes a split hub with 2 × M3 | The hub must grow to X 54-69 and hits the same aft web; inboard is the gear legs | Uses an existing part; the bracket's six feet carry the spanwise load to the hull | Mixes the tilt-drive mounting with the wing retention load (WA-R16 brake guide on the same web); same web conflict as M2; in the bay |
| **M4** | **Clamp outboard, at the wing root** | none | X > 88 is the wing root, bonded to the spar | — | Clamps the spar to the wing, which it is already bonded to; it does not hold the wing to the fuselage. **Rejected** |
| **M5** | **Cross-pin or through-bolt through boss and spar** | Drill the spar | Fits | Simple, positive | A point load on a CF tube, the failure mode plan 003 RISK-3 bans (no set screws, distributed grip). **Rejected** |
| **M6** | **Bond the spar into the socket** | Adhesive | Fits | Strongest | The wing is no longer removable (owner requirement, §3.4). **Rejected** |

## 5. Recommendation

**M1, the integral pinch-boss, gated on a coupon.**

- It is the only option that puts nothing in the cargo bay and touches neither the tilt bracket
  nor the gear.
- It needs only a 2.7 mm³ local trim beside the boss, and it is what the hull source says was
  intended.
- Its one real risk, closure of a boss fused at one end, is cheap to test: print the boss segment
  with its wall stub, clamp a Ø20 tube, and measure slip load and torque.

If the coupon slips or cracks at the slit root, fall back to **M2**:
- shorten the collar to 15 mm;
- notch the aft hull web;
- re-check the cargo clear span.

## 6. If M1 is chosen: work list

1. `merge_cargo_interior.py`: slit (2.0 mm, clock 0, X 69.85 to the flange face), two ears at
   clock 0 (8 mm tangential, r 15-26, X 70.5-84.5). Two M3 × 6 heat-set inserts in the lower ear,
   clearance and counterbore in the upper. Insert walls ≥ 2.0 mm (AGENTS.md §7). Mirror for
   starboard.
2. Keep the positive-gap check from `spar_split_collar.scad` (gap left > 0.5 mm on a 19.9 mm tube).
3. Re-merge the hull. Run the validators, the clash scan above, and `cargo_layout_fit.py`.
4. BOM: retire `PRINT-SPAR-COLLAR` (qty 2 → 0); add 4 × M3 inserts and 4 × M3 screws to the hull
   rows. AUW ledger.
5. Coupon (owner bench): boss segment + Ø20 tube. Slip load ≥ 76 N × 1.5, torque ≥ 0.41 N·m × 1.5,
   and preload loss over 24 h.
6. WING_ATTACH_INTERFACE §3.4 and WA-R3 / WA-R17 updated to "integral clamp".

## 7. Open facts (UNVERIFIED)

- The aft web's identity and job: a hull frame or rib, Y 349-364. Not traced to a named feature.
  If it is structural, M2's notch needs its own check.
- The spanwise design load (§3 estimate).
- The PA CF creep rate under about 7 MPa clamp pressure (coupon; see the MATSPEC §8 coupon plan).
- The CF tube OD tolerance (−0.1 mm ASSUMED in the collar SCAD).
