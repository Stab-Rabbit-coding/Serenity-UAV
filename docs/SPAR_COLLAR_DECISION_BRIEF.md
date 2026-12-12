# Brief M: Where the spar clamp goes (WA-R3 / WA-R17)

Status: **OWNER LEANS M1 (2026-12-07)**; the duct review in §8 found no reason to change it, and
it removes M2 and M3. Owner sign-off on M1 is still required. First issued 2026-12-07. Analytical and unreviewed. ENGINEERING REVIEW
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
| Grip of a 2 × M3 split clamp | axial ≈ μ · 2π · T = **about 280 lbf (1,260 N)**; torsion ≈ 112 lbf·in (12.6 N·m) | **ESTIMATE**: 0.3 N·m per screw, K = 0.2 gives T ≈ 500 N per screw (both ASSUMED); μ 0.2 CF on PA (ASSUMED) |
| Contact pressure (14 mm grip) | about 1,030 psi (7.1 MPa) | Against about 5,400 psi (37 MPa) PA CF Z compression (MATSPEC §2.4, ASSUMED = tensile × 0.44). Creep is unquantified: coupon |

Grip is not the problem: it is more than ten times the estimated need in every option below. The
problems are **where the clamp physically fits** and **how a slotted printed part creeps**.

## 4. Options

| | Option | What changes | Fit (measured) | For | Against |
|---|---|---|---|---|---|
| **M1** | **Integral pinch-boss: make the hull's Ø30.1 socket boss the clamp** | Hull edit in `merge_cargo_interior.py`: a 2 mm axial slit through the boss wall at the aft clock (0°, +Y), two ears on the aft side (X 70.5-84.5, r 15-26 mm) with M3 heat-set inserts, screws vertical, heads up. Retire `PRINT-SPAR-COLLAR` (2 parts, -0.049 lbm / -22 g) | Ear block at clock 0: 2.7 mm³ hull (a local trim); every other clock 87-447 mm³. Driver path from above 0.53-1.59 in (13.5-40.5 mm); from below about 1.2 mm only. Nothing enters the cargo bay | Matches the stated design intent. No new part, nothing in the bay, does not touch the bracket or gear. The clamp sits where the shear is reacted | **The boss is fused to the wall at its outboard end**, so the split closes like two cantilever fingers, not a ring. The 1.6 mm closure (π × (20.4 - 19.9)) may grip only at the inboard end. Needs a printed coupon of the boss segment. The hull is one SLS part: re-merge plus the Blender pipeline. Socket shear area falls about 3 % (FOS about 15.5) |
| ~~M2~~ | **WITHDRAWN 2026-12-07 (§8): the spar ends at X 69.85, so there is no spar inboard of the boss to clamp.** Was: short separate collar inboard of the boss, plus a local trim of the aft hull web | Collar 12-15 mm long at X 54.6-69.6, ears forward (clock 180). Hull edit: notch the aft web where it crosses the collar ring | After a web notch: bracket clear at L ≤ 15 mm; gear legs clear inboard of X 50 | Keeps the built part (shortened); the clamp is replaceable without touching the hull | **Intrudes 12-15 mm into the cargo bay's clear span** (needs a `cargo_layout_fit.py` re-check, UNVERIFIED). Still a hull edit (the web). A shorter collar raises contact pressure about 1.7x (creep) |
| ~~M3~~ | **WITHDRAWN 2026-12-07 (§8): same reason, no spar at the bracket web.** Was: clamp in the tilt-actuator bracket | The bracket web (X 50-54), which already wraps the spar, becomes a split hub with 2 × M3 | The hub must grow to X 54-69 and hits the same aft web; inboard is the gear legs | Uses an existing part; the bracket's six feet carry the spanwise load to the hull | Mixes the tilt-drive mounting with the wing retention load (WA-R16 brake guide on the same web); same web conflict as M2; in the bay |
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

If the coupon slips or cracks at the slit root, **there is no inboard fallback** (§8). The fallback
is to lengthen the grip **outboard**: a slit that runs through the root-flange zone, which then
becomes a two-part clamp with the flange (re-brief).

## 6. If M1 is chosen: work list

1. `merge_cargo_interior.py`: slit (2.0 mm, clock 0, X 69.85 to the flange face), two ears at
   clock 0 (8 mm tangential, r 15-26, X 70.5-84.5). Two M3 × 6 heat-set inserts in the lower ear,
   clearance and counterbore in the upper. Insert walls ≥ 2.0 mm (AGENTS.md §7). Mirror for
   starboard.
2. Keep the positive-gap check from `spar_split_collar.scad` (gap left > 0.5 mm on a 19.9 mm tube).
3. Re-merge the hull. Run the validators, the clash scan above, and `cargo_layout_fit.py`.
4. BOM: retire `PRINT-SPAR-COLLAR` (qty 2 → 0); add 4 × M3 inserts and 4 × M3 screws to the hull
   rows. AUW ledger.

   **Superseded 2026-12-07:** the M3 sizes in §2, the M1 row and steps 3–4 are replaced by
   §8 D4: 2 × #4-40 brass heat-set inserts and 2 × #4-40 screws per side, SAE per `AGENTS.md`.
   Do not order M3 parts.
5. Coupon (owner bench): boss segment + Ø20 tube. Slip load ≥ 76 N × 1.5, torque ≥ 0.41 N·m × 1.5,
   and preload loss over 24 h.
6. WING_ATTACH_INTERFACE §3.4 and WA-R3 / WA-R17 updated to "integral clamp".

## 7. Open facts (UNVERIFIED)

- The aft web's identity and job: a hull frame or rib, Y 349-364. Not traced to a named feature.
  If it is structural, M2's notch needs its own check.
- The spanwise design load (§3 estimate).
- The PA CF creep rate under about 7 MPa clamp pressure (coupon; see the MATSPEC §8 coupon plan).
- The CF tube OD tolerance (−0.1 mm ASSUMED in the collar SCAD).

## 8. Addendum 2026-12-07: the cargo bay is now the tail-EDF air duct (Theme C)

Owner request: "see if it makes a difference that the cargo bay area is now the air duct for the
aft EDF and houses the compute and sensor PCBs instead of a cargo reserve." This review ran in one
context: ce-brainstorm (lightweight), mechanical-engineering, aeronautical-engineering and
3d-print-design. There is no `/openscad` skill in this session, so the OpenSCAD tools were used
directly. The lenses were not dispatched separately, so their agreement is not independent
corroboration.

### 8.1 Facts measured or read

- **The spar ends at the socket boss face, X 2.75 in (69.85 mm).**
  - Source: `tools/wing_spar_carrythrough.py` ("spar inboard end … X 69.85"; the bay centre stays
    clear) and `merge_cargo_interior.py` `PORT_INB = 69.85`.
  - §2's clash rows for placements inboard of X 69.85 tested an imaginary spar extension. **M2
    and M3 had nothing to clamp.**
- **The duct surrounds the socket boss.** Flood-fill of the sealed bay (`cargo_duct_layout_fit.py`
  `cavity()`), lateral extent:

  | Station | 15 mm above / below the spar | At spar height |
  |---|---|---|
  | Y 332–348 | ±67.5 to ±81.5 mm | ±53.5 mm (the tool plugs the spar bore outboard of ±55) |
  | Y 356 | — | ±87.5 mm |

  So M1's aft ears (Y 354–365, X 70.5–84.5) sit **in the airflow, downstream of the boss**.
- **Free area at the spar stations:**

  | Station | Free area | Against the 8,000 mm² floor |
  |---|---|---|
  | Y 340 | 15,840 mm² | about 2.0x |
  | Y 356 | 16,300 mm² | about 2.0x |
- **Spar-bore opening (existing finding):** the tool already reports that the spar bore opens the
  duct to the wing roots unless the spar ends are capped (R25). The 10 AWG feeds leave the spar ID
  at this face.
- **Nearest equipment (port):**
  - tilt worm wheel, X 42–47, Y 344–386, Z 128–170;
  - **tilt-controller PCB**, X 52–60, Y 361–404, Z 163–200;
  - winch, inboard of X 24.

  None of them overlaps the boss or the ear block. The compute and sensor nodes (FE box, chin
  nodes N1/N3, observer) are inboard (|X| ≤ 37) or forward.

### 8.2 What changes for M1 (requirements it now carries)

| # | Requirement | Why the duct makes it necessary |
|---|---|---|
| D1 | **The slit shall not open a path from the duct to outside air.** Make it blind at its outboard end (stopping inside the boss, short of the hull wall and flange), and seal the spar to the bore at the wall. The seal is the same cap or seal R25 already needs. | A 2 mm positive split gap runs along the spar. Outboard, the bore annulus leads to the wing root, which is an opening R25 does not allow. |
| D2 | **Clamp screws captive** (retained in the upper ear when loosened). No loose washers. The ear inserts are pull-out-checked. | The ears are in the tail EDF's intake stream; a dropped or backed-out screw is ingested foreign object damage (FOD). |
| D3 | **SUPERSEDED 2026-12-12 (§8.5): ears on top, clock 90.** Was: **ears on the downstream (aft, clock 0) side**, in the boss's own wake. Frontal area about 112 mm² behind the boss's about 480 mm², under 1 % of the 16,300 mm² station area. | Keeps the stream free area at its present margin (about 2x the floor) and keeps clamp hardware out of the boss's upstream face. |
| D4 | **SAE fasteners (AGENTS.md, 2026-12-07):** 2 × #4-40 socket-head cap screws into #4-40 brass heat-set inserts, in place of M3. #4-40 major diameter 0.112 in (2.84 mm) is close to M3, so the grip estimate in §3 stands (T ≈ 115 lbf (510 N) per screw at 2.7 lbf·in (0.3 N·m), K 0.2, ASSUMED). Medium threadlocker (ASSUMED compatible with the insert, verify). | House rule; threadlocker because of the duct vibration and FOD (D2). |
| D5 | **Driver direction SUPERSEDED 2026-12-12 (§8.5): screws fore-aft, driven from forward.** **Service access from the belly service panel.** The panel is X ±42.5, Y 298–424, so the screws at X 72–80 need about a 1.2–1.5 in (30–38 mm) lateral reach, then a driver from above: 0.53–1.59 in (13.5–40.5 mm) of clear path measured. Specify a ball-end hex driver; **verify on the printed hull** before release. | The wing-removal task now goes through the sealed duct, not an open cargo bay. |
| D6 | **The clamp must not shift the tilt-controller PCB or the worm wheel.** The ear block is clear of both (§8.1); keep a ≥ 0.12 in (3 mm) gap in the hull edit. | That board and the drive are the nearest duct equipment. |

### 8.3 What the duct does not change

- **Thermal and creep:** the duct carries intake air for the tail EDF, near ambient, so the clamp
  runs cooler than in a closed bay. The PA CF creep question (coupon) is unchanged.
- **Grip and loads (§3):** the spar ends still carry the same spanwise and torsion loads.
- **M4, M5 and M6** stay rejected for their original reasons.

### 8.4 Verdict

**M1 stands. It is now the only option that clamps the spar**, with D1–D6 added to its work list
(§6). The duct adds sealing (D1) and FOD (D2) requirements. It does not argue for any other
location.

Still UNVERIFIED:
- the spar-bore cap / seal design (R25), which D1 depends on;
- driver access on a physical hull (D5);
- threadlocker compatibility with brass inserts in PA CF.

## 8.5 Addendum 2026-12-12: ears re-sited to clock 90 (built)

**Why.** The first M1 build put the ear block at clock 0 (aft). The cargo merge clips every added
solid to the outer-skin envelope. Aft of the spar, the envelope has a pocket at X 71 to 78 mm, aft
offset +16 to +28 mm, Z offset −6 to +2 mm. The clip deleted most of the ears. The rebuild still
passed watertight and one-body, so those gates could not see it (learning:
`docs/solutions/design-patterns/free-space-scan-must-include-the-envelope-that-clips-positives.md`).

**Scan** (`merge_cargo_interior.py` meshes, port side, X 70.0 to 78.8, r 13.0 to 28.6 mm, every 15°).
Clock 0 is aft (+Y) and clock 90 is up (+Z). "Hull in block" is hull material inside the ear block
but outside the boss.

| Clock (deg) | Inside envelope | Hull in block (mm³) | Free driver path, inner / outer screw (mm) |
|---|---|---|---|
| 0 | 0.44 | 540 | (not run) |
| 45 | 0.99 | 109 | 12 / 6 |
| 60 | 1.00 | 0.9 | 14 / 4 |
| **90** | **1.00** | **4.8** | **33 / 24** (from forward) |
| 120 | 1.00 | 2.1 | 11 / 9 |
| 135 | 1.00 | 0.2 | 10 / 3 |
| 180 | 1.00 | 27 | 23 / 14 |
| 225 | 1.00 | 0.2 | 7 / 4 |

The driver path is a 0.24 in (6 mm) cylinder along the screw axis, free of hull material and inside
the envelope.

**Choice: clock 90** (`SPAR_CLAMP_CLOCK_DEG`).
- **Geometry:** the slit is vertical, above the spar. The ears stand on top of the boss. The two
  #4-40 screws run fore-aft at X 74.4, r 18.6 and 24.6 mm. The heads face forward and the inserts
  sit in the aft ear.
- **Why 90:** it is the only angle with more than 0.79 in (20 mm) of driver path at both screws.
  The path is 1.30 in (33 mm) and 0.94 in (24 mm), against about 0.6 in (15 mm) for a hex key's
  short arm.
- **Why not 180:** clock 180 keeps the screws vertical (the old D5) but gives at most 0.71 in
  (18 mm) of path, and its slit would cut 27 mm³ of other hull.

**Effect on D1 to D6.**
- **D1 (blind slit and seal):** unchanged. The slit stops at |X| 79.0, and a probe at 79.5 is solid.
- **D2 (captive screws):** unchanged. The thread-forming lip is now at the forward face of the
  forward ear.
- **D3 (ear location):** superseded.
  - The ears now stand above the boss's shadow and face the stream.
  - Frontal area normal to the flow (Y) is 8.8 mm × (28.6 − 15.05) mm ≈ 119 mm² (0.18 in²),
    computed. That is under 1 % of the 16,300 mm² station area, the same order as the
    112 mm² of D3.
  - The screw heads face upstream; D2's captive lip covers the FOD case.
- **D4 (SAE fasteners):** unchanged. The BOM now carries 4 × `SCREW-440-SHCS-SPAR`
  (#4-40 × 1/2 in) and 4 × `INSERT-440-BRASS-SPAR`. `PRINT-SPAR-COLLAR` is retired (qty 0).
- **D5 (service access):** the driver direction is superseded, from above to from forward. Reach
  is still from the belly panel, and **still to be verified on a printed hull**.
- **D6 (clear of the PCB and worm):** unchanged. The block at X 70 to 78.8 is clear of the
  tilt-controller board (X 52 to 60) and the worm wheel (X 42 to 47).

**Build and checks (2026-12-12).**
- **PUBLISHED 2026-12-12** (owner: rebuild from source), at the 0.080 in hull skin. The clamp was probed on the published cargo, both sides, all 14 probes as designed. Earlier note, kept as record: **Publish is HELD for an owner decision.** The published cargo STL (`16f73d0`, 2026-11-01) is
  older than its own merge script. The script's 2026-11-01 fore-landing-gear yaw change
  (−22.4° → −65.0°, `32c6138`) was never republished. A rebuild from source therefore also changes
  the fore gear-bay region, by +9.6 / −7.0 cm³ per side, as well as adding the clamp. On that
  rebuild, `gen_bay_a_fwd_mounts.py` also refused to write its hatch variant, which was not
  watertight.
- **Rebuild:** `CARGO_MERGE_OUT=… python3 merge_cargo_interior.py` gives a watertight, one-body
  hull of 19.50 in³ (319,540 mm³), up by 0.183 in³ (2,993 mm³).
- **Probes (both sides):**
  - solid: both ears, the wall between the holes, and the blind slit end;
  - void: the slit, both insert holes and both clearance holes.

**Still UNVERIFIED.**
- The #4-40 insert hole, 0.159 × 0.135 in (4.0 × 3.4 mm). Thread engagement with the
  1/2 in screw is about 0.10 in (2.5 mm).
- Screw and insert unit masses.
- Driver reach on a printed hull.
- The R25 seal.
