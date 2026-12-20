# Theme N WBS Triage, 2026-12-19

License: CC BY-SA 4.0 — see LICENSES/CC-BY-SA-4.0 (SPDX-License-Identifier: CC-BY-SA-4.0)

**Owner request (Stab-Rabbit-coding, 2026-12-19):** "Sort the remaining wbs items into their
appropriate themes and sprints. Start closing out those that are in theme n."

**Authorship.** Requirement and decisions: Stab-Rabbit-coding (owner). Triage, evidence checks and
the bearing re-run: Claude Sonnet 5.5 (Anthropic), AI-generated, unreviewed. ENGINEERING REVIEW
REQUIRED for the bearing figure in the section "What was closed".

## Scope

Every unchecked item (`- [ ]`) in the four wings-and-nacelles WBS files on `main` at `71892a4`:
61 in `nacelle-64/WBS.md`, 14 in `tilt-spar/WBS.md`, 6 in `nacelles/WBS.md` and 1 in
`wings-nacelles/WBS.md`, 82 in all. The coordinator counted 81; the extra one is the CF-PLATE-2MM
coupon line in the parent file. Line numbers below are the lines on `main` at `71892a4`.

Themes, sprints and physical blocks are those of
`docs/plans/2026-11-07-001-feat-rev-u-completion-execution-plan.md` (sections 6 and 7). `FDM-U1` to
`FDM-U7` are the units of `docs/plans/2026-12-19-001-feat-fdm-reversion-plan.md`, which lives on
draft PR #336 and is not on `main` yet. Re-shelling the nacelles is draft PR #338 and is not
duplicated here.

## Result

| Disposition | Count | Meaning |
| --- | ---: | --- |
| Carry | 23 | Open by nature: needs a bench, a built part or outside data. Goes to a physical block (P1 to P3) or the owner. |
| CLOSED | 16 | Closed in this change, with evidence in the WBS note (two added by owner decisions 2026-12-19, see the update below). |
| Re-scope | 12 | Open, but the answer changes when the nacelles are re-shelled to the FDM skin rule (PR #338) or the SLS rules retire (FDM-U6, FDM-U7). Re-run there; closing now would close stale evidence. |
| Agent, open | 13 | Agent work with no outside input. Not started here; it is queued behind PR #338 where the mesh will change. |
| Move | 9 | Belongs to another theme or repository. Stays open here until that sprint takes it. |
| Umbrella | 6 | Parent items that close when their children do. |
| Owner decision | 0 | All three settled 2026-12-19 (update below). |
| Owner closed | 1 | Closed by the owner on 2026-12-19; PR #338 records it. |
| Blocker | 1 | Blocks the S6 exit. |
| Dormant | 1 | Applies only if a bench test fails. |
| **Total** | **82** | |

## What was closed (14)

Each has a dated `CLOSED 2026-12-19 (Theme N triage)` note in its WBS file with the evidence.

- **ESC bay chain, closed by the G1 and H1 decisions and Open-Secure-ESC #23 (closed 2026-12-13):**
  NAC-64-NOZ-ROOT-ESC and its lead-slot and "await #23" sub-items; NAC-64-ESC-OUTLINE and its
  re-issue and cavity-sliver sub-items; NAC-64-ESC-KEEPOUT-FRAME and its shortfall sub-item;
  NAC-64-ESC-SKIN-RAY and NAC-64-ESC-BLISTER. Evidence: Open-Secure-ESC #23 comments 7461210877
  (2026-12-06), 7470357602 (2026-12-07, governs) and 7662687797 (2026-12-13, final bay specs);
  Open-Secure-ESC PR #35.
- **OD-3 record.** The 70 A decision line is a record; its conditions stay open in
  NAC-64-ESC70-QUAL and NAC-64-FUSE-COORD.
- **Stale servo item.** Brief L option 1 was decided 2026-12-06 and NAC-64-SERVO-F1B is closed.
- **NAC-64-NOZ-01.** Its "OPEN:" list was empty.
- **NAC-64-TRUN-C0.** `tools/nacelle_tilt_dynamics.py` was re-run on a fresh render of the 64 mm
  pod (`nacelle_pod_64mm_tandem.scad`). For the built pair of 6804-ZZ bearings on a 0.551 in
  (14.0 mm) stack with a 0.276 in (7.0 mm) span, the combined ultimate radial load P0 is 161 lbf
  (718 N) against C0r 551 lbf (2,450 N) [REF-BRG-002], so fs is 3.41 against a target of 2.0, with
  the bounding aero case. Rotor spin data are still ASSUMED (NAC-64-FIT-02). C0r was not re-read
  from the JTEKT page because the session network blocks that host; it is the value catalogued in
  `REFERENCES.md`. The 50 mm baseline rows of that run used a stand-in mesh and are not reported.

## What blocks closing Theme N

Theme N closes only when the owner says so (`docs/SPRINT_GOVERNANCE.md` section 8). These are
the gates, in the order they clear.

1. **S6 exit:** SPAR-20-ALLOW (procurement and an ASTM D7264 coupon). The owner may instead move
   it to a later theme, as the S6 exit text allows. SPAR-20-AERO is closed by the owner's sign-off
   and PR #338.
2. **After PR #338 (nacelle re-shell):** the 12 re-scoped items and 12 agent items re-run on the
   new pods. NAC-64-OD17-BREACH passed its both-sides re-measure on 2026-12-19, and its CAUTION is withdrawn.
3. **Owner decisions:** settled 2026-12-19 (update below).
4. **Carry items** move to P1 to P3 with the owner. They are bench and procurement work, not
   agent work, so Theme N exits with them recorded as carried (plan rule 3).

## Update 2026-12-19 (owner decisions)

- **Nav 3-core crossing (NAC-64-NAV-CROSS):** route it through the spar-bore centre twist with the four
  10 AWG feeds. Stays open for the lead OD, the pod-side exit and `--stage wires`. No EMI separation rule
  is written in the repo.
- **ESC bay louvres:** keep the 1.2 mm slots with a fine mesh behind them; no drain, because the nacelle
  rotates and has no fixed low point. Closed; the mesh is specified when the covers are next regenerated.
- **SAE inserts held at M3:** this triage listed it as open, but the owner decided it 2026-12-12. Closed.
- PR #338 (nacelle re-shell) merged 2026-12-19 18:50 UTC, so the "after PR #338" items can run now.

## Register

State key: see "Result". The destination names a sprint of the Rev U plan, a physical block, an
FDM unit, or a repository.

### `airframe/wings-nacelles/nacelle-64/WBS.md` (61)

| Line | Item | State | Destination | Why |
| ---: | --- | --- | --- | --- |
| 18 | NAC-64-SERVO-01 (radial scale-up) | Umbrella | Theme N, closes with its children | 60 open sub-items below it; no work of its own. |
| 53 | NAC-64-FIT-01 | Carry | P2 (physical build) | Owner adjudicated 2026-10-03 (+0.01 in margin); needs the measured motor, NAC-64-FIT-02. |
| 71 | NAC-64-FIT-02 | Carry | P2 (physical build) | Needs a physical QF2822 and rotor in hand. |
| 94 | NAC-64-VANE-CFD | Carry | P3 (bench) | Measured loaded rpm and swirl survey on a built stack. |
| 96 | NAC-64-LEAD-FOAM | Re-scope | FDM-U2 nacelle re-shell (PR #338) | The pour-foam annulus decision sets whether the stage-1 lead conduit stays open. |
| 97 | NAC-64-NOZ-01 | CLOSED | Theme N S5 (done) | The "OPEN:" list is empty; open nozzle points have their own items. |
| 101 | NAC-64-PETAL-FUSE | Move | Theme G, S12 (OD-7) | Frangible flap link is gated like the gear hierarchy (`tools/lg_thigh_variants.py`) and OD-7, the nozzle strike case. |
| 114 | NAC-64-SERVO-01 (nozzle servo drive) | Umbrella | Theme N, closes with its children | 36 open sub-items below it; S5 exit already met 2026-12-12. |
| 119 | NAC-64-SERVO-HOLD | Carry | P3 (bench), with SERVO-01.c | Passes by 4 % on CFD (load study section 10); friction and spring rate need the bench. |
| 169 | NAC-64-NOZ-TABBOSS | Owner decision | Theme N S5 follow-on | Diagnosed 2026-12-19: the lever tab passes through the solid housing deck and the central hinge boss. The owner picks the hinge layout, then the relief is cut. |
| 181 | NAC-64-NOZ-LIFE | Carry | P3 (bench) | Owner specification, 100,000 strokes; verified by NAC-64-NOZ-WEARTEST. |
| 191 | NAC-64-NOZ-WEARTEST | Carry | P3 (bench), owner | Plan drafted; who runs it is open (plan section 8); ASTM G133/G99 need verification. |
| 200 | Theme N build-guide review (umbrella) | Umbrella | Theme B, S29; kids below | Nine open sub-items; each is an open step in the build guide. |
| 232 | NAC-64-FAIR-CFD | Re-scope | Theme N S2, after FDM-U2 | Re-run the OD-17 junction CFD once the tip fairing is re-skinned. |
| 235 | NAC-64-ASM-POD-MANIFOLD | Re-scope | FDM-U2 nacelle re-shell (PR #338) | Re-shelled pods are new meshes; re-test the loader on them. |
| 240 | NAC-64-NAV-CROSS | Closed 2026-12-19 | Theme N S2 | Routed through the spar-bore centre twist, channel cut, pods re-baked (PR 339). Owner: the BOM max OD 0.087 in (2.2 mm) is the purchase spec; no measurement owed. |
| 256 | NAC-64-TILT-BUSH | Wing side closed 2026-12-19 | Theme N S6; hull seat Theme H | Owner chose B: 4 x 6 plain sleeve in a wing-tip boss (drawn, baked). The inboard hull seat stays open. |
| 259 | NAC-64-ESC-RETAIN | Owner decision | Theme N S4 follow-on | Checked 2026-12-19: the boards are captive, not held, with 0.024 in of play per side. The owner chooses the retention; RTV dots in the mount gap are recommended. |
| 261 | NAC-64-SPAR-LEN | Agent, open | Theme N S6, after PR #338 | Cut length follows the wing root and the OD-17 joint shift; compute on the re-shelled wing. |
| 263 | NAC-64-TRUN-C0 | CLOSED | Theme N S6 (done) | Re-run: fs 3.41 on 2 x 6804-ZZ. |
| 266 | NAC-64-SAE-PINS | Closed 2026-12-19 | Theme N (S5) | Converted to ASME B18.8.2 dowels and spring pins, with #2-56 brass Hall screws. The tilt-brake pin (PIN-2X22) moves to Theme C because it sits in the cargo bay. |
| 270 | Stale servo item (F1B lug hole) | CLOSED | Theme N S5 (done) | Brief L option 1 decided 2026-12-06; F1B closed. |
| 272 | NAC-64-NOZ-FATIGUE | Re-scope | P1 coupons, FDM-U1-COUPON | Coupons were commissioned for SLS CF-PA12; the process is now FDM PA12-CF. |
| 426 | NAC-64-SERVO-THERMAL | Carry | P3 (bench) | Carried as an ESTIMATE per the S5 exit; bench confirms the pad. |
| 481 | Pod touching edges at r 37, az 271-276 | Re-scope | FDM-U2 nacelle re-shell (PR #338) | Defect in the old pod; check the new one. |
| 495 | Forward-lug spring tab | Agent, open | Theme N S5 follow-on, after FDM-U2 | Strip width, rate and cover recess depend on the new cover skin. |
| 527 | F1 / F1-B wall re-check against the SLS study | Re-scope | FDM-U6 margins | The SLS wall study is retired by OD-26; re-check walls on PA12-CF values. |
| 536 | NAC-64-NOZ-ROOT-ESC | CLOSED | Theme N S4 (done) | G1 built; Open-Secure-ESC #23 closed. |
| 553 | Lead slot re-site (ESC B) | CLOSED | Theme N S4 (done) | Superseded by the G1 lead re-clock. |
| 589 | Await shorter-board layout (#23) | CLOSED | Theme N S4 (done) | #23 closed 2026-12-13; Open-Secure-ESC PR #35. |
| 590 | NAC-64-ESC-BAYS | Carry | Theme N S4 gates: FDM-U3, then P2 | 15 sub-items done; print-orientation and fit gates remain. |
| 674 | NAC-64-ESC-OUTLINE | CLOSED | Theme N S4 (done) | Outline measured; envelope re-issued; full rectangles under H1. |
| 692 | Re-issue #23 envelope | CLOSED | Theme N S4 (done) | Comments 7461210877 and 7470357602. |
| 712 | Cavity slivers and collar wall | CLOSED | Theme N S4 (done) | Cavity gate PASS; lip 1.99 mm; re-baked 2026-12-13. |
| 714 | NAC-64-ESC-KEEPOUT-FRAME | CLOSED | Theme N S4 (done) | All sub-items closed or superseded. |
| 733 | ESC A logic shortfall | CLOSED | Theme N S4 (done) | Gone: full rectangles under H1. |
| 739 | NAC-64-ESC-SKIN-RAY | CLOSED | Theme N S4 (done) | Fix in; H1 decided; blisters built. |
| 758 | NAC-64-ESC-BLISTER | CLOSED | Theme N S4 (done) | The blisters are the H1 housings. |
| 824 | NAC-64-HOLLOW-SKIN-2 | Re-scope | FDM-U2 nacelle re-shell (PR #338) | The remaining thin-wall work targets the old SLS pod; new skin rule replaces it. |
| 861 | Thin walls made by other cuts (44 cells) | Re-scope | FDM-U2 nacelle re-shell (PR #338) | Voxel screen found real clusters; re-run on the re-shelled pod. |
| 876 | NAC-64-OD17-BREACH | Closed 2026-12-19 | Theme N (S4) | Re-measured on the re-baked pods (`tools/nacelle64_od17_skin_check.py`). One 0.040 in spot was fixed by extending the X3 pad to all four feeds. Every skin is now at least 0.063 in, and the CAUTION is withdrawn. |
| 906 | NAC-64-SERVO-RAIL | Move | Theme D S27 (fuse BOM row); P3 (stall timeout) | Fuse part is a BOM row; the stall timeout under 100 ms is a bench setting. |
| 914 | NAC-64-SERVO-PAIR | Closed 2026-12-20 | Theme N S2 | Owner option A: servo data, servo power and DSHOT leads one per free spar lune, pod channels cut (`tools/nacelle64_lune_leads.py`), `--stage wires` LUNE OK; BOM WIRE-26AWG-NSV-PWR. |
| 956 | SERVO-01.c (U8 bench) | Carry | P3 (bench) | Flap load, fail-open, refit. |
| 970 | NAC-64-GW-V2 | Move | Theme A, S18 (gateway) | Gateway spec and board; command path per KTD4 of the nozzle-servo plan. |
| 974 | CENSUS-01 | Move | Theme H, S11 (FreeCAD catalog run) | Needs FreeCAD on the owner workstation; the cloud container has none. |
| 1012 | NAC-64-ESC-COVER-RENDER | Re-scope | FDM-U2 nacelle re-shell (PR #338) | Covers regenerate on the new skin; fix the offset-grid self-touch there. |
| 1022 | NAC-64-BAYB-SHROUD | Carry | Theme N S4 gates: FDM-U3, then P2 | Decision A1 is built through NAC-64-ESC-BAYS; doublers, discharge slots and webs close with its gates. |
| 1069 | NAC-64-SPECK | Re-scope | FDM-U2 nacelle re-shell (PR #338) | A zero-volume sliver in the old pod. |
| 1177 | NAC-64-ASM-04 | Agent, open (narrowed 2026-12-19) | Theme N S5 follow-on | 6804 pair, hull clearance at tilt (3.137 in) and the nav lead are in the check; phase leads remain. |
| 1194 | NAC-64-SAE (nacelle batch) | Umbrella | Theme N S5 follow-on | One owner decision held (below). |
| 1210 | NAC-64-SAE owner decision (held at M3) | CLOSED | Theme N S5 (done) | Already decided 2026-12-12 by the fit choices under it (#2-56 covers, #6-32 studs); the box was never checked. |
| 1248 | NAC-64-SVC-01 | Carry | Theme B, S29 and P2 | Install and remove path is adopted; the build guide must carry it and a fit trial proves it. |
| 1268 | OD-3 decided (record) | CLOSED | Theme N S4 (done) | Decision record; conditions tracked in ESC70-QUAL and FUSE-COORD. |
| 1280 | NAC-64-ESC70-QUAL | Carry | P3 (bench), Open-Secure-ESC | Thermal, desync, SOA and ripple tests on a built board. |
| 1452 | NAC-64-ESC-80A.h | Move | Open-Secure-ESC repository | MCU package and IRFB4110 sheet are board-repo items [OSE 49]; keep a pointer here. |
| 1478 | NAC-64-LIP-02 | Carry | P3 (bench) | Static thrust and inlet taps; the cruise CFD case can run any time after FDM-U2. |
| 1482 | NAC-64-CANON-01 (umbrella) | Umbrella | Theme N S5 follow-on | Two open sub-items. |
| 1501 | NAC-64-CANON-01.c | Owner decision | Theme N S5 follow-on | Matching the canon's notched edge is the owner's call. If it is modelled, the 75-105 % area schedule must be held. |
| 1506 | NAC-64-CANON-01.d | Re-scope | FDM-U7 (retire SLS) | Powder-escape vents are an SLS concern; OD-26 makes the flight build FDM. |
| 1513 | NAC-64-TILT-01 | Carry | P2 (rotor data); bearing check done | Bearing row passes (TRUN-C0). Rotor spin data stay ASSUMED until a rotor is weighed. |

### `airframe/wings-nacelles/tilt-spar/WBS.md` (14)

| Line | Item | State | Destination | Why |
| ---: | --- | --- | --- | --- |
| 179 | NAC-MOULD-01 | Owner decision | Theme N S5 follow-on | Re-measured 2026-12-19: the housing is at most 0.096 in proud, and the ring bore stops the wall from following the mould line. The owner accepts the residual or re-sizes the ring. |
| 232 | NAC-64-TANDEM-FACTOR | Carry | P3 (thrust stand) | Ledger uses the owner 0.9 until a stand test. |
| 256 | SPAR-20-AERO | Owner closed | PR #338 | Owner sign-off 2026-12-19; PR #338 closes the box. |
| 280 | SPAR-20-ALLOW | Blocker | Theme N S6 exit; P1 | Buy a tube whose maker publishes flexural data; ASTM D7264 coupon before flight. |
| 297 | WIRE-10AWG-MASS | Re-scoped 2026-12-19 | Theme H S9 | Nacelle + spar share set (1.54 m, 107 g lower bound); fuselage run filed as fuselage-mid FEED-10AWG-FUSE; BOM row updates once. |
| 305 | NAC-64-WIRE-QUAL | Carry | P3 (bench), owner | Twist cycle test on the real spar length. |
| 313 | NAC-64-FEED-THERM | Carry | P3 (bench); P1 (spar resin Tg) | Load-bank the four feed conductors in the spar. |
| 320 | NAC-64-DESIGN-AMPS | Move | Theme F, S22; Theme C, S53 | Needs the flight-control allocation and the hover CG offset. |
| 325 | NAC-64-PHASE-TEST | Carry | P3 (bench) | Phase-lead load bank at 38 A RMS. |
| 330 | NAC-64-FUSE-COORD | Move | Theme A, S17 (Flight Engineer) | Coordination study of fuse, wire and ESC limit; holder bay space. |
| 475 | OD17-FALLBACK-CLR | Dormant | Waits on NAC-64-WIRE-QUAL (P3) | Applies only if the wire qualification fails. |
| 486 | NAC-64-WIRE-TWIST | Umbrella | Theme N S6; P3 | Two open sub-items below. |
| 503 | Wire fatigue life (strain-life curve) | Carry | P3 (bench) | No strain-life curve for the strand temper was found. |
| 506 | Real twist length and wing-side exit | Closed 2026-12-19 | Theme N S6 | Exit at the spar inboard mouth; 4.97 in (126 mm) free twist, 0.25 % strand shear; provisional on the SPAR-LEN datum. |

### `airframe/wings-nacelles/nacelles/WBS.md` (6)

| Line | Item | State | Destination | Why |
| ---: | --- | --- | --- | --- |
| 90 | Servo-drive verification (U8) | Carry | P3 (bench) | Hinge moment, sweep, stall current, fail-open. |
| 734 | LG-HOVER-01 hover clearance | Move | Theme G, S12 (OD-5) | Thin margin (+0.08 in at 5 deg, -0.16 in at 8 deg); the owner re-confirms. |
| 1017 | Bay is an unfiltered path to the fan | CLOSED | Theme N S4 (done) | Owner decided 2026-12-19: 1.2 mm slots plus a fine mesh behind them; no drain (the nacelle rotates). |
| 1031 | Bay velocity not verified | Carry | P3 (bench) or CFD | K = 3 is ASSUMED. |
| 1151 | Pilot.md section 13 J_ENC row | Move | Theme A, S14 (Pilot route) | Obsolete connector; remove it from the schematic and the table. |
| 1180 | AK7455 off-axis bench validation | Carry | P3 (bench) | 10-70 mT, INL calibration, ERROR pin. |

### `airframe/wings-nacelles/WBS.md` (1)

| Line | Item | State | Destination | Why |
| ---: | --- | --- | --- | --- |
| 180 | CF-PLATE-2MM coupon (ASTM D3039/D695) | Carry | P1 (coupons) | Plan section 7 lists it under P1. |

## Not done here

- No edit to the plan. Sprint status lines for S2, S4 and S6 should be replaced when PRs #336 and
  #338 merge, so this change does not collide with them.
- No sprint tags written into the WBS items of the open items, for the same reason. This
  register is the map until then.
- No mesh-based re-measure (OD-17 breach, hollow skin, slivers). The nacelle pods are about to
  change under PR #338, so a pass now would be on a part that is being replaced.
