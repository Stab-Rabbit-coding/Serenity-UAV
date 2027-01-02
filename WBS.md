# Serenity UAV — Work Breakdown Structure (Master Index)

**Author:** Steve Griffing, PE(CSE), CISSP-ISSEP, CPP  
**License:** CC BY-SA 4.0 — creativecommons.org/licenses/by-sa/4.0 (SPDX-License-Identifier: CC-BY-SA-4.0)
**Last updated:** 2026-10-07  
**Current design revision:** Rev U (2026-11-03, see `docs/WBS.md` §6.5 for changelog) | **Build target:** 24-inch hull (REVN_BUILD_GUIDE_24IN.md)

> **This is the full historical record — every task ever defined, done or open,**
> for clear project-progression tracking. It is a compact *index* (one line per
> task, <=70 chars, headings/subheadings/checkboxes only, no prose) — full notes,
> rationale, and code references live in the subordinate `WBS.md` referenced under
> each heading ("→ detail: ..."). Close an item in its detail file first, then
> check the matching one-line item here as a commit prerequisite.
>
> **For a short list of what's actually left to do, see [`TODO.md`](TODO.md)** —
> it carries only the still-open items from this file, one line each, with a
> pointer back here for full context. Every subsystem folder follows the same
> `WBS.md` (full record) / `TODO.md` (open work only) pairing.
>
> **★ = critical path to first flight (Phase 5).**

---

## Quick-Reference: End State vs. Current State

| Domain | End State | Current Status |
|--------|-------------------|----------------|
| Hull   | 609.6 mm two-part SLS DuraForm PA CF (33% carbon-fibre-filled PA12) hull / PU foam / CF skeleton; CF-PETG for prototypes only | Rev U: one-piece head+cargo and one-piece middle+rear prints (the four named regions are design regions, not separate prints); the four SCAD region shells are the secondary sources; STLs pending regeneration where noted |
| Wings | Fixed CF spar (20 x 18 mm tube, chosen 2026-12-28, 35% root chord), S1223-derived section, gear-linked nacelle tilt drive | Rev S1g: spar bonded wing member (not rotating shaft), root joint splits shear(socket)/moment(80x60 flange); 14T/50T reduction drive; SPAR-20-2 station 45.15→28.0mm |
| Nacelles | Radially enlarged, QMx-proportioned shell around 2x64mm tandem EDFs, interstage stator, servo variable nozzle; axial length held | Rev U: the 64 mm nacelle is current and the 50 mm Rev S4c/S4d geometry is archived; NAC-64-SERVO-01: servo nozzle drive designed and fit-closed 2026-10-04, uniform x1.06 enlargement wired through a single source 2026-10-05 (pivot, CFD, mass/CG and bench gates open) |
| Nacelle EDFs | 2x QX-Motor 64mm EDF per nacelle, QF2822-2300KV (83.60 ozf / 2,370 gf at 24 V, 57.0 A; 70 A Open-Secure-ESC per OD-3, owner 2026-11-12, superseding the 80 A ESC of owner 2026-11-02); nominal 64mm thrust tube; QX 4xM3/16mm spider mounts | Rev U: the 64 mm QX configuration is current. Open item: complete the 64 mm fit, power, mass and thrust verification (the 50 mm XFly configuration is archived) |
| Landing gear | Sponson-mounted bays, 3.0in canonical leg is the flight article (1.5in leg retired to bench/handling, 2026-09-06) | Rev T (component design generation "R6" retained as its own permanent name): sponson wells CLOSED, leg length derived from nozzle clearance not belly height (`docs/LANDING_GEAR_ANALYSIS.md`) |
| Tail propulsion | QX-Motor 64 mm tail EDF (QF2822 2300 KV, 12-blade rotor, pusher; fifth Open-Secure-ESC), ramp intake through the sealed cargo duct, fixed elliptical tail nozzle (2.06x1.76 in / 52.3x44.7 mm) + 3 RCS jets (2 upper, 1 ventral; owner 2026-11-18) | *2026-11-16 design shift (`airframe/fuselage-mid/WBS.md` §1.1.1.4.0, `docs/plans/2026-11-15-002-feat-ramp-intake-edf-cooling-plan.md`):* the QX 64 mm tail EDF (QF2822 2300 KV, fifth Open-Secure-ESC) flies from the first build as a pusher, drawing all its air through the fuselage interior; flight-critical in hover (pitch trim couple and the three RCS jets); not counted in hover T/W. Pre-shift: 55 mm, deferred to former Phase 11 |
| Cargo bay | *2026-11-16 design shift (`airframe/fuselage-mid/WBS.md` §1.1.1.4.0, `docs/plans/2026-11-15-002-feat-ramp-intake-edf-cooling-plan.md`):* a sealed duct for the tail EDF: doors fused into the skin, one bolted belly service hatch, louvred and screened forward ramp intake, floor winch with the fairlead under the tilt pivot, external sling only. Pre-shift: clamshell doors + SG90 servos (OpenServoCore) + DRV8833 + SPT5425LV/LibreServo v2 winch + Dyneema + auto-latch + GPS ring + FPV bezel | 2026-12-28: winch drawn on the belly panel with an STS3032 servo and one slip clutch (Brief S7-PAWL C), all winch STLs exported, fit PASS; doors retired. Open: clutch bench test before slung flight, hull recut (S48) |
| PCBs | 8 nodes each carry a Pilot + TACCO cape pair; Flight Engineer is the PDB; one standalone Commo node (Rev T) at the antennas; Observer is a standalone vision/ToF/laser board | Rev T 2026-10-07: Pilot (120/120 placed) and TACCO (163 placed, 60 x 35 mm) are ERC 0 / DRC 0 / parity 0 before routing on corrected 4.80 mm PB2 rails; routing and Gerbers open on both. Flight Engineer DRC items open; Observer PCB resync not started; Commo Rev T in design; Bus-Gateway ~84% routed |
| Firmware | 8-node cooperative flight, PID governor, OA, cargo, logging | serenity-cn Phase 6 done; serenity-fc Phase 6 stub only; all Phase 7 items open |
| Physical build | Airborne, autonomous, cargo-capable | Not started — awaiting STL exports, PCB fabrication |
| Regulatory | FAA Part 107 [REF-FAA-002], Part 48 §48.205 [REF-FAA-001], §91.209 [REF-FAA-003], FCC Part 15 [REF-FCC-001, REF-FCC-002, REF-FCC-003 §15.235] | FAA registration placeholder; XCVR-49MHZ-2 pre-compliance pending |

---

## 0.0 — Standards Vetting and Regulatory Compliance

### 0.1 — FCC Part 95 Section Number Verification
→ detail: `docs/WBS.md` §0.1

- [x] Correct REF-FCC-003 in REFERENCES.md
- [x] Rework skipper_antenna_spec.md Link 4 compliance math
- [x] Update CLAUDE.md, TODO.md status lines, and other docs
- [x] Re-architect the 49 MHz link's power/range budget — RCRS rese…
- [x] §15.203 antenna/connector non-compliance, confirmed violation…
- [x] Remaining TODO.md references to "RCRS"/old Part 95 section numb…
- [x] Remaining non-TODO.md references to "RCRS"
- [x] Code-identifier "RCRS" naming renamed to "49MHZ_XCVR"/"XCVR-49MHZ…

### 0.2 — Incorrect Reference Correction
→ detail: `REFERENCES.md` "Removed / Superseded Citations"

- [x] Remove NIST SP 800-72 write-blocker citation

### 0.3 — 14 CFR Part 47 vs Part 48 Clarification
→ detail: `REFERENCES.md` "Open Standards Verification Items"

- [x] Replace 14 CFR Part 47 references with Part 48 §48.205 where ap…

### 0.4 — AUVSI/ASTM Standards Identification
→ detail: `REFERENCES.md` "Open Standards Verification Items"

- [x] Identify specific ASTM F38 Committee standards applicable to ai…

### 0.5 — Citation Completeness Audit (All Source Files)
→ detail: `docs/WBS.md` §0.5

- [x] Audit SVG build guide files for standards citations — priority…
- [x] Audit remaining firmware source files for standards citations —…
- [x] Audit KiCad companion Markdown files — done 2026-06-22.

### 0.6 — IEC 62368-1 PCB Layout Isolation Verification
→ detail: `avionics/emi-hardening/WBS.md` §0.6

- [x] Verify creepage and clearance distances in Pilot PCB layout
- [x] Verify creepage and clearance distances in XO PCB layout
- [x] Document verified creepage/clearance values

### 0.7 — CI Lint Scope and Repo-Wide Lint Debt
→ detail: `docs/WBS.md` §0.7

- [x] Resolved (confirmed 2026-06-29). run-lint (github/super-linter@…
- [x] Repo-wide lint debt — remediation pass complete 2026-07-18

### 0.8 — Tilt-Spar Material Allowables + Hall Encoder Verification
→ detail: `docs/WBS.md` §0.8

- [ ] Verify REF-STD-GEAR-001 (ISO 53:1998) to clause level before gear release
- [ ] Verify 4130 / 17-4 PH / 7075 allowables vs MMPDS/AMS (REF-MAT-*)
- [ ] Add 4130 corrosion-finish spec (zinc/cad plate) to BOM/build guide
- [ ] AK7455 off-axis bench-cal: 10–70 mT window, INL cal (pinout verified)
- [ ] ASTM D3039/D695 coupon: CF-PLATE-2MM bending allowable (thwarts FOS 8.5)
- [ ] ★ CF spar tube chosen 2026-12-28 (20 x 18 mm); bend, clamp and heat tests open: SPAR-20-ALLOW
- [x] Measure procured 10 AWG silicone wire OD (5.5 mm bore chain is assumed) — wire named 2026-11-12, SPAR-20-WIREOD (mirror synced 2026-12-28)
- [x] Tilt servo angular range 180 vs 270° — VOID 2026-08-29 (drive is a reduction)
- [x] ★ Actuator re-select — DONE 2026-09-15 (D5), RE-CUT 2026-09-16 (Rev T5e): Pololu 20D 25:1 + six-start worm 6.67:1 + pin brake; the 25D pick could not clear the wheel (T5d-1) (`docs/TILT_ACTUATOR_SELECTION.md` §1a)
- [ ] LG-11 coupon — demoted at wing root (flange FOS 29.2); gates tenon/thwarts
- [ ] ★ Aero revalidation of the re-lofted wing (S1223/t17.7–t26.7; XFOIL/RANS)
- [ ] LG-PIN-SHEAR: verify 0.6 x Su pin shear for A2 pins (REF-MAT-005)
- [ ] ★ ENDURANCE-TGT — CAUTION: derived mission endurance target 318 s (5.3 min) airborne, two cells + payload, is NOT met (61 s PLANNING / 85 s NOMINAL hover) and is not reachable by battery capacity alone (mass-coupled). Leg durations and 30 % reserve ACCEPTED by owner 2026-10-26 (no better data); owner to choose a gap-closure path (docs/flight_envelope.md §6); tandem-pair thrust-stand hover-power measurement first
- [ ] MASS-DIET-2SORTIE — requirements in docs/plans/2026-10-26-003-feat-mass-diet-two-sortie-plan.md (−555 g: EMI hardening, gear, NoNFO stacks; two sorties); retrieval sortie R9 OPEN, propulsion gate R10 after tandem-pair thrust-stand test
- [ ] EDF-64-REDLINE: define a 64 mm QF2822 RPM redline in governor_config.h (flight_envelope §2.2)
- [ ] CELL-ORIGIN: Tattu cells retained (owner 2026-10-26) with PRC-origin flag on every BOM/procurement entry; evaluate a non-PRC equivalent before purchase (plan 2026-10-26-001 KTD4)
- [x] HEAD-CELL-G: head-cell catch load factor = 79.4 g, the gear design's 4 ft level peak (owner 2026-10-26; plan 2026-10-26-001 R7)
- [x] LTC4370/LTC4359 input-range check vs 25.2 V 6S: LTC4370 FAILS (24 V abs max, REF-PWR-014), LTC4359 PASSES (REF-PWR-015); plan 2026-10-26-002 KTD1 now 3 × LTC4359
- [x] analog.com URLs for REF-PWR-014/015 supplied by owner 2026-10-26
- [ ] Record Analog Devices domicile/control for LTC4359 (AGENTS.md §5)

#### 0.8.1 — Wing attach interface (Rev S1g), open requirements
→ detail: `docs/WING_ATTACH_INTERFACE.md` §5; `airframe/fuselage-mid/WBS.md` §1.1.1.5

- [x] WA-R1/R1b, R2, R4, R6 — fuselage side BUILT 2026-08-30 (Rev S1g)
- [x] WA-R15 — tilt actuator multi-turn on AK7455; 38T/38T fuselage stage
- [x] Owner decision — cargo bay stays clear; joint = socket + flange (2026-08-29)
- [ ] WA-R3/R17 — split-collar pinch clamp is not yet a part (BLOCKS wing refit)
- [x] ★ WA-R16 — holding provision DONE 2026-09-15: pin brake BRK-1..3 (`tilt_brake.scad`); solenoid part BRK-4 + bench BRK-5 open below
- [ ] ★ BRK-4 — brake solenoid part selection (Ø12×24 pull, 3 N, 6 V) — SOL-TILT-BRAKE
- [ ] BRK-4a — record the solenoid hold-in / dropout voltage (controller rail-droop threshold)
- [ ] BRK-5 — bench: pin-engaged hold, release under load, drift ≤ 0.63° (spec §7.3; 23.8:1 train)
- [ ] BRK-7 — SAE pin: convert PIN-2X22 (Ø2 x 22 mm brake pin; `tilt_brake.scad` PIN_D, guide bore and collar slots) to a 3/32 in dowel or name it an exception (moved from NAC-64-SAE-PINS 2026-12-19; Theme C, cargo bay)
- [ ] BRK-6 — bench: engage into motion at max slew (MCU-reset case); pin and castellation survival
- [ ] TILT-CTL-07 — owner to confirm the adopted rate ≥ 120 °/s, ≥ 4 Hz at ±5° (Rev T5e delivers 144 °/s no-load, 111 °/s at max efficiency)
- [x] TILT-CTL-08 — CLOSED 2026-09-17: controller = Open-Secure-ESC build 6s/10A/BRUSHED_CAN_485_isolation (REF-ESC-001); LibreServo CR superseded
- [x] TILT-CTL-10 — DECIDED 2026-12-28 (owner): the tilt controller closes the nacelle angle loop; Pilot sends the target and runs the differential-tilt check (spec §2)
- [ ] TILT-CTL-09 — brake-release authorization + asymmetric MAC fail policy (spec §5.5; controller firmware)
- [ ] TILT-CTL-02a — trip response executor and its independence from the loop MCU (controller `TRIP_IN`)
- [ ] ENC-DAUGHTER — AEAT-8800-Q24 sensor daughter for the brake-guide pocket + 6-pin lead (spec §4 / §7)
- [x] ★ WA-R18 — CLOSED 2026-10-19: mass/CG re-derived bottom-up (`tools/auw_ledger.py`): AUW 14.25 lbm (6,466 g) hover / 14.75 lbm (6,692 g) heaviest, CG Y +39.2, hover T/W 1.32 (1.28 heaviest) at 4 × 2135 gf *(superseded 2026-11-02: thrust is 4 × 2,370 gf, QF2822-2300KV; current T/W is in `current-specification/auw_ledger.json`)*
- [x] ★ A0 — CLOSED 2026-10-19: one AUW/CG/pitch-inertia ledger, `tools/auw_ledger.py` → `current-specification/auw_ledger.json`; every airborne BOM row classified (installed / in nacelle roll-up / excluded with reason) or the run fails
- [ ] ★ MA-1 — printed masses are now MEASURED in the ledger; BOM `Unit_Mass_g` rows themselves still stale; add the CI check (`auw_ledger.py --check`)
- [ ] ★ CG-SIZING — gear sizing used Y_CG 111.5 (nacelle-LOCAL pivot) and AUW 3.13 kg; now ledger-fed: fore leg 26 % static, thigh margin 0.51× at 4 ft → gear redesign (`airframe/landing-gear/WBS.md` LG-REMASS)
- [ ] ★ HOVER-TRIM — CG Y +39.2 is 18.2 mm aft of the tilt-pivot thrust line (Y +21.0); establish the pitch-trim authority / battery move
- [ ] ★ LEDGER-GAPS — no BOM rows for: Observer, 2 × CAN-PERIPH-GW-1, node pouches, FE can, epoxy (250.6 g estimated in the ledger); add rows and weigh
- [ ] ★ LEDGER-STATUS — owner confirm: PRINT-PYLON excluded (no Rev T source), PRINT-PISTONS kept (no source), belly panels kept (roof battery), Faraday cage 1 of 4 bays
- [ ] ★ NAC-64-BAYB-SHROUD — DECIDED A1: build the OD-3 four-bay 70 A layout
- [x] NAC-64-LEAD-AZ — DECIDED B1: enforce the X-mirror rule on ESC features — built 2026-12-06 (mirror synced 2026-12-28)
- [ ] NAC-64-SERVO-HOLD — servo cannot hold the closed nozzle (load study)
- [x] NAC-64-NOZ-EXIT — exit targets set on the flow surface (75.0 % / 104.5 % measured)
- [x] NAC-64-NOZ-BALANCE — rejected: the owner wants the hinge forward at the canonical petal root
- [x] NAC-64-NOZ-ROOT — DECIDED F1: hinge at the canonical petal root, canonical tip (brief F) — closed in the detail file (mirror synced 2026-12-28)
- [x] NAC-64-SERVO-F1B — F1 bellcrank drive designed (PASS); build into tools and SCAD — closed in the detail file (mirror synced 2026-12-28)
- [x] NAC-64-NOZ-ROOT-ESC — F1 x A1: 70 A ESC short 14.3 / 25.7 mm; owner: shorter board (Open-Secure-ESC issue) — closed in the detail file (mirror synced 2026-12-28)
- [ ] NAC-64-SERVO-RAIL — 6 V rail all-stall 5.53 A > 5 A BEC continuous
- [x] NAC-64-SERVO-PAIR — servo power pair missing from spar-bore census — closed in the detail file (mirror synced 2026-12-28)
- [x] LG-CLR-TOOL-64 — port landing_gear_ground_clearance.py to 64 mm — closed 2026-12-14 (mirror synced 2026-12-28)
- [ ] NAC-64-SPECK — zero-volume sliver in the stbd pod cavity
- [ ] ★ DATUM-R2 — one aircraft datum (centreline, nose tip, static ground on 3.0 in gear); migrate every frame coordinate (plan `docs/plans/2026-10-19-001-aircraft-datum-migration-plan.md` U1–U10) BEFORE the fuselage rebuild
- [x] ★ NAC-64-REBAKE — **DONE 2026-11-21 (S3): pods, trunnions, pinions re-rendered (x1.06, OD-17 shift, PIVOT_Z 118.9) and re-baked, watertight; ESC covers added; ledger boss row retired (spar +3.9 g/side kept as ESTIMATE until S6); AUW hover_twin_2200 6,887 g (15.18 lbm), was 6,632 g priced on the stale x1.00 pod.** Original: published 64 mm pods are x1.00 (axis X ±229.39 from centreline) but nacelle_64_scale.scad says x1.06; re-render + re-bake; **HOLD RELEASED by the owner 2026-11-12 (OD-4); Sprint 3 may proceed.** The re-bake brings in the x1.06 scale, the OD-17 joint shift (0.91 in (23 mm)), the wire channels and the stud inserts (+0.0055 lbm (+2.5 g) stbd, +0.0035 lbm (+1.6 g) port); both pods are also NOT watertight. At the re-bake delete the `OD-17 joint extension` rows in `tools/auw_ledger.py nacelle_items()` or the boss is counted twice (+0.046 lbm (+20.8 g) per nacelle), and retire the two `render delta + spar ESTIMATE` ledger rows
- [ ] ★ WEIGHT-13LB — owner target 13.0 lbm heaviest config (2026-10-19). Applied: bookkeeping −126 g, BOM cuts (pistons, Faraday cages→pouches, cradle, belly panel, tube shafts) + FE can 0.5 mm, battery → 624 g pack. Heaviest now ≈ 13.8 lbm with the pack; still open: nacelle pod foam core (−115 g, plan 2026-10-03-001), FE PDB forward re-route (−60 g), and ≈ 0.4 lbm more to find **2026-12-14:** heaviest config 15.34 lbm, 2.34 lbm over; the work is tracked in §0.15 MASS-02 under the standing rule MASS-01.
- [ ] ★ BATT-01 — listing VERIFIED 2026-10-26 (motionrc.com/eu: 624 g, 139×44×48, 60C, 10 AWG, EC5); weigh a pack
- [ ] ★ BATT-02 — BLOCKED 2026-10-26 (owner): the verified Admiral Pro 139×44×48 does NOT fit the cargo roof band (`tools/cargo_layout_fit.py`): 48 up → 5,828 mm³ into the shell, 44 up → 2,712 mm³, winch drums foul above it; the payload (Z ≤ 167) blocks growing down. Choose a ≤ 38 mm-tall 6S pack, split packs, or relocate the battery; options 2026-10-26 in `docs/BATTERY_SPLIT_OPTIONS.md` (split 2 × 6S 2200 cargo + head on the FE Phase-12 combiner, CG +22.6 → +14.3 mm, and an ad hoc third pack in the payload box)
- [ ] ★ SPLIT-BATT — execute `docs/plans/2026-10-26-001-feat-split-battery-head-rail-plan.md` U1–U7 (head R2 migration + audit, rail, catch/sled, cells, optional third cell, gates)
- [ ] ★ FE-MULTIBATT — execute `docs/plans/2026-10-26-002-feat-fe-multi-battery-pdb-plan.md` U1–U6 (combiner, fuses, connectors, harnesses, pwr_fault); closes PWR-CONN-01
- [ ] ★ PWR-CONN-01 — WARNING: battery/FE PDB path is specified XT60 at ~150 A hover; move to XT90 / AS150 class (fire risk)
- [ ] FE-CAN-05 — EMC pass to confirm the 0.5 mm FE can (low-frequency H-field absorption halves vs 1.0 mm)
- [ ] REF-NCEES-009 version — confirm FE Reference Handbook version and the Dynamics section numbers cited in `REFERENCES.md`
- [ ] ★ ASM-EXPORT-01 — `tools/export_assembly_meshes.py` double-applies placements (stbd tilt worm/wheel exported at dX −178.4 not −89.2); census sees them outside the hull
- [x] MA-5 — CLOSED 2026-09-15: standoff pads removed with the worm-drive bracket (−53.5 g + 23.4 g bosses)
- [x] MA-6 — CLOSED 2026-09-15: PRINT-BATT-TRAY retired; PRINT-BATT-CRADLE 39.4 g (`battery_cradle.scad`)
- [x] MA-7 — CLOSED 2026-10-19: met by the `tools/auw_ledger.py` classification gate (installed qty + reason per row, unclassified rows fail the run) instead of a BOM column
- [ ] ★ BOM-SYNC — `bom_revS.json` vs `.csv` parity: the "canonical" JSON had dropped 14 rows and an in-place CSV rewrite truncated the file (2026-09-16, `docs/solutions/logic-errors/bom-csv-json-mirror-drift-and-in-place-rewrite-truncation.md`); write `tools/bom_sync.py` (parity assertion, temp-file + `os.replace`, overflow fold) or amend `current-specification/README.md` to name the CSV as the edited file
- [ ] W1..W8 — ranked weight-reduction targets (W2 BOM reconciliation gates all)
- [x] WA-R15a — CLOSED 2026-09-15: pads gone; roof band re-proved by `tools/cargo_layout_fit.py` (PASS)
- [ ] TILT-CTL-02..06 — tilt control loop open items (TILT_DRIVE_CONTROL_SPEC §8; 01 closed by BRK)
- [ ] WA-R7..R12 — nacelle side: bore D20, ring gear, magnet, disconnect, nav 3-core
- [ ] WA-R13 — avionics: confirm zero-cal covers the drive-shaft/pinion field
- [ ] Spar stub / trunnion packaging — 13.5 mm stub, 2×6704ZZ, magnet 2.0 (0.0 mm margin)

### 0.9 — Licensing Updates
→ detail: `docs/WBS.md` §0.9

- [x] Correct misubisu Thingiverse model [REF-CAD-004] license to CC-BY-SA 4.0
- [x] Integrate REF-CAD-002/003/004 as Available Components under CERN-OHL-W 2.0
- [x] License wings, nacelles, landing gear, cargo, other airframe under CERN-OHL-W
- [x] License all avionics under CERN-OHL-W
- [x] License all documentation, code, scripts, drawings under CC-BY-SA
- [x] Create per-subsystem LICENSE files federated from root + attribution doc
- [x] Create OSHW certification supporting documents (readiness checklist)
- [x] Rename avionics boards to non-trademarked names — former Firefly-character names
    → Pilot/XO/Flight Engineer/Commo/Observer/Skipper (user-supplied names, 2026-08-01;
    files+content, KiCad ERC/DRC not verified — no kicad-cli in this environment; full
    former-name mapping in `AGENTS.md` §9 "Naming history")

### 0.10 Update and correct documentation touching every non-archived file.
→ detail: docs/WBS.md §0.10

*(Renumbered 2026-08-01 from a stale "0.9" — this file's own §0.6 was already taken by the
distinct, completed "IEC 62368-1 PCB Layout Isolation Verification" item above, so `TODO.md`'s
matching "§0.6" label for this item was also a collision, not a valid cross-reference; both
files are renumbered here to §0.10, which frees "0.9" cleanly for the new §0.9 "Licensing
Updates" item above. See docs/WBS.md §0.9 for the note.)*

#### 0.10.1 Systems
→ detail: docs/WBS.md §0.10.1

*(Audited 2026-08-22 — substantial fixes applied to all four; none fully closed, each has a
short honestly-scoped residual list. See docs/WBS.md §0.10.1 for exactly what was verified,
what was fixed, and what remains open per item.)*

- [ ] Verify and update airframe specifications vs as built for each component.
- [ ] Verify avionics specifications vs as- built.
- [ ] Verify and update all assessment and engineering documents.
- [ ] Verify and update all software, firmware, and scripts, along with their documentation.
- [x] Decide: fold landing gear's standalone "Rev R6" label into the Rev T letter chain,
    or amend AGENTS.md §8 for a documented per-component exception. **RESOLVED
    2026-09-06 (owner direction): folded in.** "R6" is retained as the leg design's own
    permanent generation name; the project-wide pointer now reads Rev T. See
    `airframe/landing-gear/WBS.md` header and `docs/WBS.md` §6.4.

#### 0.10.2 Documentation

→ detail: docs/WBS.md §0.10.2

*(Audited 2026-08-22 — items 1, 2, and 5 closed below; items 3 and 4 have real residual work,
see docs/WBS.md §0.10.2.)*

- [x] Verify and update all compliance and licensing documents. *(closed 2026-08-22 — found
    and fixed a stale duplicate policy doc with materially wrong license terms; see
    docs/WBS.md §0.10.2 item 1.)*
- [x] Verify and update all README files and the starting with subsystem ones and correcting
    the root README to match. *(closed 2026-08-22 — see docs/WBS.md §0.10.2 item 2.)*
- [ ] Verify and update the system specification files and BOM.
- [ ] Verify and update the WBS and TODO files.
- [x] Verify and update the REFERENCES.md file. *(closed 2026-08-22 — fixed a duplicate
    REF-ID bug, added 3 missing catalog entries, updated the timestamp; see docs/WBS.md
    §0.10.2 item 5.)*
- [ ] Renumber wings-nacelles WBS §1.1.4/§1.1.5 (collide with root LG/placeholders)
- [ ] Wire gen_todo_from_wbs.py --check into pre-commit/CI beside the index check
- [ ] Rewrite docs/AVIONICS_PB2_REDESIGN.md as a Rev T overview, then archive Rev Q/R

#### 0.10.3 Operator's Manual
→ detail: docs/WBS.md §0.10.3

*(Requirement opened 2026-11-02: no user's manual existed. Requirements OM-1..OM-8 and the
as-drafted record are in docs/WBS.md §0.10.3; the manual is
`docs/OPERATORS_MANUAL.md`, status DRAFT — pre-first-flight.)*

- [x] Draft Operator's Manual based on [REF-MIL-003] and in accordance with [REF-FAA-001]
    and [REF-FAA-002]. *(draft v0.1 written 2026-11-02, Claude Sonnet 5.5 under owner
    direction; docs/OPERATORS_MANUAL.md. Closed as a draft only — the items below gate
    release.)*
- [x] Auto-sync script in the commit chain (tools/sync_operators_manual.py, OM-9)
    *(done 2026-11-02: pre-commit + CI --check; single source flight_limits.json)*
- [ ] Owner (PE) review of Operator's Manual v0.1 — limits, WARNINGs, emergency procedures
- [ ] Cite QMx sheets 11/12 + Firefly plate as fan art in REFERENCES.md
- [ ] Fill Operator's Manual flight-test values from Phase 5/9 data (OM-5)
- [ ] Reconcile manual with first-flight gates D1-D5 and blockers (OM-6)
- [ ] Render Operator's Manual to PDF (no pandoc/weasyprint on this system)
- [ ] Add Operator's Manual to REFERENCES.md "Used in" and PROJECT_INDEX
- [ ] Catalogue extra Part 107 sections the manual needs (cert, preflight, reports)

### 0.11 — Upstream KiCad Defect: `sch erc` SIGSEGV on unresolvable `lib_id`

→ detail: `avionics/kicad/Pilot/KICAD_CLI_ERC_SEGFAULT_BUG.md`
→ submission pack: `avionics/kicad/Pilot/kicad_cli_erc_segfault_repro/UPSTREAM_SUBMISSION.md`

- [ ] Install `gdb` + `systemd-coredump` (+ dbgsym if available)
- [ ] Capture backtrace of the crash (command in submission pack §2)
- [ ] Re-test on newest reachable KiCad — if already fixed, do NOT file
- [ ] Search KiCad GitLab for a duplicate before filing
- [ ] File at gitlab.com/kicad/code/kicad/-/issues, attach repro zip

---

### 0.14 — Thermal Tool Reference Verification (2026-11-17, TEDF-01)

→ detail: `REFERENCES.md` REF-HT-001, REF-MAT-009; `tools/node_thermal_forced_air.py`

- [ ] REF-HT-001 edition and sections — read the heat-transfer text; record the edition, the equation numbers for the average laminar flat-plate Nusselt number and the insulated-tip fin efficiency, and the air property table; add a validated publisher URL
- [ ] Brass thermal conductivity — the 70 Btu/(hr ft F) (121.2 W/m-K) figure in `tools/node_thermal_forced_air.py` is not in [REF-MAT-009] (density only); cite a verified C26000 source (CDA or ASTM B19/B36 data) or flag it ASSUMED
- [ ] RCS jets (TEDF-05, owner/G1): ventral azimuth DECIDED 2026-11-18 (owner, option B): one ventral jet at 270 deg, canted 25 deg aft, exhaust sides on the centre belly panel joints (245.5/294.5 deg), Y 635-649, 0.66 in2 (428 mm2), shared table `tools/rcs_jets.py`; its passage carries 563/486 mm2 and its 3D path is clear. Upper passages DECIDED 2026-11-18 (owner, brief 4): 56 deg sectors (17-73 and 107-163 deg), 266 / 259 mm2 at the exhaust forward edge against 255, webs 19.9 mm or more. Still open: confirm the 12 deg jet half-angle and the passage loss (CFD U12 or the jet coupon); a stuck-closed ventral valve leaves the tilt-vectoring degraded mode as the only nose-down backup
- [x] RCS valve count (found 2026-12-05, issue #318; closed 2026-12-05): the BOM note `SERVO-RCS-VALVE` and plan 002 body now state three jets, valves and servos per the owner's 2026-11-18 decision (option B, `tools/rcs_jets.py`); the BOM follows the design. Qty stays 0 until TEDF-14 enters the ledger at 3
- [ ] GW-RCS servo path (issue #318 review; owner decision 2026-12-05): actuator = KST CM07; control board = OpenServoCoreSecure (owner's fork, `open-servo-core-secure`) if it can be made to work, else the edge gateway (configuration (b) of `docs/CARGO_DOOR_GATEWAY_SPEC.md` §9; mapping confirmed by the owner 2026-12-05). Open: prove the OpenServoCoreSecure board on the CM07 (bench), then recheck the gateway channel and ID counts for three valves; the spec's REF-SENSOR-015 citation is for upstream OpenServoCore and shall be updated if the fork is adopted (GH #298)
    - Scope (issue #298, X06H): the nozzle actuator is the KST CM07, which replaced the KST X06 on 2026-11-19 (owner D-SV-1,
      `airframe/wings-nacelles/nacelle-64/WBS.md`), so OpenServoCoreSecure for that servo is this item; the SG90 is `U4`.
      Owner confirmed 2026-12-26: the CM07 is selected over the X06, so the X06H is dropped; issue #298 closes with these items.
- [x] AUW ledger gate (found 2026-12-05, issue #318; CLOSED 2026-12-06: PRINT-SPAR-COLLAR classified at the spar station, `auw_ledger.py --check` PASS): `python3 tools/auw_ledger.py --check` fails on one unclassified airborne BOM row, `PRINT-SPAR-COLLAR` (qty 2, WA-R17 split-collar pinch clamp, `airframe/fuselage-mid/WBS.md`); classify it, then re-run the check. Not caused by the documentation reconciliation
- [ ] [CAUTION] RCS valves are not specified (found 2026-11-19, owner flag; aircraft loss: the jets are the hover pitch/yaw authority, R16). Plan 002 names three concepts for G1 (A thin sliding shutter in the 0.28-0.37 in tube-to-skin annulus, cable-driven; B hinged skin-plate flap; C servos aft at Y 590-600) but no valve has a drawing, seat, leakage limit, actuation force or stroke, response time against the U4 lag budget, fail position (the GW-RCS lost-heartbeat close rule is under KTD14 review), or bench test. Specify the chosen concept before U11 and the TEDF-11 parts; the servo station (KD11 forward vs concept C aft) is decided with it. Duct loads for sizing: 0.25 psi (1,721 Pa) at hover throttle, 0.39 psi (2,689 Pa) at full; about 0.15 lbf on an upper exhaust area and 0.26 lbf on the ventral at full throttle (`tools/tail_edf_flow.py`, ESTIMATE)
    - Fit check 2026-11-19 (session script on `tools/rear_cone_layout_fit.py`'s aft hull and pusher stack): concept C's three servos (SG90 envelope 32 x 16.2 x 35 mm, thin side radial) fit in the dead-air annulus between the pusher shroud (OD 69 mm) and the skin, one at each jet's azimuth (45, 135, 270 deg), between the inlet lip (ends Y 556.3) and the fan mounting ring (Y 601.3): servo Y about 560-599, only 4-6 mm of axial freedom. Clearance to the skin is 4.0-4.9 mm on the arc, but a flat servo body's outer corners stand 2.4-2.8 mm proud of that, leaving about 1.6-2.5 mm against the 2 mm static gap: marginal, so confirm in CAD. Links pass outside the ring (9-13 mm between ring and skin at Y 601-611), about 40-50 mm long, against about 12 in (310 mm) of cable from the forward station; then into the 7-9.4 mm tube-to-skin annulus shared with the RCS passages. CG: about +1.0 mm aft (27 g from Y about 320 to 580, on 6,840 g), which on today's ledger moves the projected hover CG toward the R23 window (1.0-3.9 mm aft), not out of it. Open: SG90 temperature rating beside the motor shroud (requires verification), vibration (mount to the hull, not the shroud), and the lip's outer flow. Service access (owner, 2026-11-19): the servos and valves are reached through the belly panel once the aft EDF is removed, so the servo mounts and links must be serviceable from that opening with the EDF out. KD11 (servos forward) is the owner's plan 002 decision; this feeds the G1 valve-concept choice.
    - Servo for the valves (owner, 2026-11-19): the KST CM07 (REF-ACT-006; BOM SERVO-RCS-VALVE), the same servo as the nacelle nozzle (D-SV-1), after conflicting heat ratings for SG90/MG90-class bodies (retailer SG90 sheets give 32-131 F, 0-55 C). Rated 14-149 F (-10 to +65 C); 1.80 kgf.cm at 6.0 V, about 9-18x the estimated 1-2 N.cm valve load. In the concept C annulus the CM07 envelope (28.5 x 11.5 x 25 mm with lugs, horn and cable exit) clears the skin by 5.1-10.4 mm after the flat-body corner stand-off, with Y0 560-574 of axial freedom (the SG90 cleared 1.6-2.5 mm). Still needed: the aft-cone air temperature measured against 149 F, and the secure slim board for the CM07 body.
- [ ] Tail EDF de-swirl (owner direction 2026-11-18: scoops de-swirl the RCS bleed, a thrust-tube stator de-swirls the main jet; owner chose the sparse stator the same day, keeping the planning taper: 12 vanes x 7 mm, solidity 0.57 against the nacelle stator's 1.36, `tools/rear_cone_layout_fit.py`): rotor hand decided (owner 2026-11-18): the tail rotor turns CW viewed from the intake, so its right-hand retaining screw (head aft) self-tightens under start-up torque; the scoop mouths open toward the oncoming swirl (the CCW side viewed from forward); use medium threadlocker and a witness mark checked at preflight (braking torque loosens); confirm the residual swirl, the residual roll torque on the airframe (up to about 0.16 N m (1.4 lbf in) at 80 % throttle with no swirl recovered, ESTIMATE) and the de-swirl vane loss (K 0.3 ASSUMED) by CFD (U12) or the jet coupon
- [ ] EDF first critical speed (TEDF-05, also the nacelle units): the plate stack's 12.35 mm rotor overhang gives margin 0.81 against 57,960 rpm on ASSUMED bearing geometry (FAIL; 1.25 required); measure the QF2822 bearing positions and shaft (NAC-64-FIT-02) and re-run before any EDF spins up on the plate; owner decision 2026-11-18: measure first (bearing positions, shaft, rotor mass, and a bench spin-up vibration sweep to full speed on one unit) before any EDF spins on its plate; fallbacks held: rear bearing in the tail hub fairing (tail), thin metal plate with a 0.5 mm gap (nacelles, about 1.0-1.05 on assumed bearings)
- [ ] Nacelle rotor retention (found 2026-11-18): the QX rotor is held by a right-hand screw; if the nacelle rotor screw faces the intake (tractor mount), the starboard units (CW from the intake) run the hand that loosens it under start-up torque. Check whether the CW rotor kit has a left-hand screw; if not, threadlocker and witness marks on the starboard units, checked at preflight (sides corrected 2026-12-14 with the rotation baseline: port CCW, starboard CW)
- [ ] CG shortfall: with the ledger gaps closed, the plan's own forward and aft moves project a final hover CG near the tilt pivot (about 0.0 mm), at least 1.0 mm short of the 1.0 to 3.9 mm aft window (R23). Owner/G1 decision: scale back the Flight Engineer box move (about 75 to 80 % of it, ESTIMATE, linear), add aft mass, or widen the window; weigh the nose ESTIMATE rows (camera, ToF, laser, pitot; 0.05 mm per gram) when built. TEDF-05 (pusher layout) puts the aft hardware at about 253 g, CG shift +9.4 mm (envelope ESTIMATE) against the plan's +7.6 mm; if that holds once weighed, the projected CG moves about 1.8 mm aft, into the window, so weigh the tail unit before resizing the Flight Engineer box move
- [ ] Hull mass basis: `head_cargo_shell24_2mm_merged_hatch.stl` (named in BAYA-FWD-09 for the assembly; its STL header carries no frame marker, unlike the published merged hull in `head_cargo_shell24_2mm_merged.stl.tar.gz`, which carries `SerenityUAV AIRCRAFT-FRAME R2`; re-bake it when rebuilt) is not a drop-in for the published merged hull (bounds X +-97.2 vs +-99.0, Z 268.0 vs 281.5, 132 g lighter by volume); rebuild it from source and re-price the hull row from the mesh that is actually printed, then the hatch cover can be a counted part
- [ ] Three tests fail on main before and after TEDF-01 and are NOT skipped or edited (reported 2026-11-17, `tools/tests`, full dev requirements installed): `test_nacelle_esc_service.py::NacelleEscServiceTest::test_committed_board_envelope_is_measured` and `::test_unknown_height_data_is_not_silently_resolved` (both read the owner's local Open-Secure-ESC checkout at an absolute path into the owner's home directory that does not exist in CI or the cloud build); `test_tail_strike_requirement.py::test_gear_tool_regression_at_13_lbm` (the gear tool's spring wire diameter is 4.23 mm where the test expects 4.00 mm within 0.5 %) **2026-11-21 (S4): the two `test_nacelle_esc_service` failures are fixed** — the board is vendored unmodified from the public Open-Secure-ESC repository (commit 1af3ea4) as `tools/tests/fixtures/open_secure_esc/`, provenance in its README; both pass, assertions unchanged. `test_gear_tool_regression_at_13_lbm` stays open (one failure, the S4 exit).
- [ ] TEDF-03 step 8 — recalibrate `tools/tail_edf_flow.py` to the owner's pre-G1 bench run (`docs/bench/tail_edf_coupon_<date>.json`); required before U8 (GH #292)
- [ ] [CAUTION] Flight Engineer Rev R power path is below today's loads (found 2026-11-19, aircraft loss): the single DSG FET, the 150 A main fuse, the XT30 outputs, the 10 A common-mode chokes and the 1 mOhm main shunt are all below the 190-214 A sustained bus and the 44 A per-fan branches; fix with the split (`docs/plans/2026-11-19-001-feat-flight-engineer-split-relayout-plan.md` R3-R9) before the FE fabrication order
- [ ] Flight Engineer box does not fit the cargo duct (TEDF-06, 2026-11-19, owner/G1): `tools/cargo_duct_layout_fit.py` finds no station for the 75 x 94 x 36 mm unit in any orientation -- the hull height and the floor winch stack (Y 342-392) reject it. Plan 002 risk table fallback: the winch and Cargo Observer moves of KD7 instead; or a slimmer FE can; or leave it in the middle neck and take the CG from the aft hardware (TEDF-05 projects +9.4 mm against the plan's +7.6) -- decide before U9. Owner 2026-11-19: split the FE into a bus-bar power module and a logic module that fit the duct, and rebuild the power path for the 190-214 A bus; the inner duct walls only may change (requirements in `docs/plans/2026-11-19-001-feat-flight-engineer-split-relayout-plan.md`)
- [ ] Cargo duct free area (TEDF-06 finding for TEDF-03): before U6 the kept equipment pinches the stream to about 6,000-6,900 mm2 at Y 412-428 (aft avionics nodes N2/N4 and the Observer tray) and about 9,200-9,500 mm2 at Y 288-296, below the 11,800-13,700 mm2 `tools/tail_edf_flow.py` assumes for a_cargo; re-run U3 with the least figure (and the k_cargo it implies) before G1
- [ ] Cargo Observer service access (TEDF-06, R12): its tray (Y 409.5-429.5) is 19 % inside the belly panel field; make the tray slide forward into the opening, or extend the panel aft, or accept service through its orifices. Owner 2026-11-19 (PR #309 review): grow the belly panel to reach every fuselage avionics unit without a dedicated hatch (`docs/plans/2026-11-19-001-feat-flight-engineer-split-relayout-plan.md` R12)
- [ ] Wing-spar bore at the pivot (TEDF-06, R25): the duct opens to the wing roots through the spar bore unless the spar's ends are capped or sealed; specify the seal in U13. Owner 2026-11-19 (PR #309 review): the bore carries the four nacelle EDF cables, so the seal is a pass-through around them and the bay keeps a cable corridor from the bore to the FE (`docs/plans/2026-11-19-001-feat-flight-engineer-split-relayout-plan.md` R11, R13)
- [ ] Critical-speed method source (TEDF-05 code review #6, 2026-11-18): `tools/rear_cone_layout_fit.py` derives the overhung-rotor stiffness k = 3 E I / (a^2 (L + a)) and the Dunkerley combination in its docstring with no catalogued reference; cite a verified machine-design or rotordynamics text with section numbers in REFERENCES.md, or keep it flagged as derived
- [ ] Momentum-theory / actuator-disc source for `tools/tail_edf_flow.py` and `tools/hover_trim_rcs.py` — cite a verified textbook or NASA page (the NASA Glenn host was not reachable from the 2026-11-17 session, so no reference was added); also the ISA sea-level air properties
- [ ] TEDF-04 — price the plan's forward and aft moves (Flight Engineer box, speed controller, RCS servos, QX unit) into the ledger so the `hover_twin_2200` CG is computed, not taken from the plan's table (`hover_trim_rcs.py --case projected` uses table deltas) (GH #292)
- [ ] Delta ASB02505SHA-AY6B datasheet [REF-FAN-001, never catalogued] — the fan leaves the thermal tool in TEDF-02; confirm no figure from it survives

---

### 0.13 — Joint-Torque Standards Section Verification (2026-11-02)

→ detail: `REFERENCES.md` REF-FAA-005, REF-NASA-004, REF-STD-BOLT-001, REF-STD-BOLT-002; plan `docs/plans/2026-11-02-001-feat-build-guide-joint-torque-and-sequence-plan.md`

- [ ] Verify AC 43.13-1B [REF-FAA-005] torque chapter/paragraph against the FAA PDF
- [ ] Verify NASA-STD-5020B [REF-NASA-004] TFSR numbers for preload and safety factor
- [ ] Obtain ISO 898-1:2013 [REF-STD-BOLT-001]; record property-class clauses and URL
- [ ] Obtain VDI 2230-1:2015 [REF-STD-BOLT-002]; record preload/embedding clauses
- [ ] Send 3D-printing provider the Z-axis tensile and insert pull-out data request (owner)

### 0.12 — Aft-Section SLS Sizing References (2026-10-31)

→ detail: `docs/AFT_SKIN_THINNING_STUDY.md`, `REFERENCES.md` Open Standards Verification Items

- [ ] Confirm the NASA SP-8007 [REF-NASA-002] bending-knockdown section against the NTRS PDF
- [ ] Confirm the Isogrid Design Handbook [REF-NASA-003] smear against §4.2 of the NTRS PDF
- [ ] Confirm the Roark [REF-STR-001] edition, table and case for the circular-plate patch load and the cantilever frequency
- [x] Validate an official 3D Systems URL for DuraForm PA CF 3DS-30108A [REF-MAT-015] — validated 2026-11-01 (PA11 Black [REF-MAT-016] also validated)
- [ ] Validate an official 3D Systems URL for DuraForm PA12 Black [REF-MAT-017]
- [ ] Obtain PA CF build-axis (Z) tensile and flexural data (coupon or vendor), replacing the 0.5 knockdown
- [ ] Owner sets the handling design load (now 20 lbf on a 5 mm radius patch, ASSUMED)
- [ ] Verify Brazier 1927 [REF-STR-002] DOI/pages and the Roark ring-crush case [REF-STR-001] used in `docs/SKID_FAILURE_MODE_STUDY.md`
- [x] ~~Size the PA11 skid root as a plastic hinge~~ — superseded 2026-10-31 by the PA12-CF elastic U-frame (owner); see `docs/SKID_FAILURE_MODE_STUDY.md` §8–10
- [ ] Skid bench acceptance: tip stiffness ≥ 1,207 lbf/in per skid (SKID study §10.1)
- [ ] Add I_roll to `tools/auw_ledger.py`; re-run the single-skid strike (§10.2); owner: roll-attitude limit or accepted fracture

---

### 0.13 — Airframe FDM CF-PETG → SLS Migration, bow to stern (2026-11-01)

→ detail: `docs/SLS_MIGRATION.md`, `tools/sls_dfm_audit.py`, `tools/sls_materials.py`, [REF-MFG-001]

- [x] Single SLS material source `tools/sls_materials.py` (PA CF / PA11 / PA12, Z knockdown)
- [x] Whole-aircraft SLS DFM audit `tools/sls_dfm_audit.py` (SLS 380 envelope, 1 mm wall, trapped powder, mesh)
- [x] Fixed nozzle: sealed 14 cc housing void opened with 3 × Ø3 mm powder-escape holes
- [x] Stbd gear-bay STLs (4) were inside-out (double winding flip in `generate_lg_bays.py`); fixed at source + files
- [x] Head-cell rail statics re-pointed to PA CF design values — PASS (min margin 1.70); part since retired, result historical
- [x] Gear bellcrank bearing re-pointed to PA CF — spreader discs grow 13→14 mm (A) and 17→18 mm (B)
- [ ] Locate an official 3dsystems.com URL for the SLS Design Guide [REF-MFG-001]
- [ ] Feather-edge review, part by part (thicken, truncate or accept) — list in `docs/SLS_MIGRATION.md` §4
- [ ] Re-point the remaining CF-PETG margin tools (list in `docs/SLS_MIGRATION.md` §5)
- [x] Build orientation for every current printed part (79), critical stress in the build plane, SLS 380 fit — `docs/SLS_PRINT_ORIENTATION.md`, `tools/sls_print_orientation.py` (2026-11-01)
- [x] Decision (owner 2026-11-01): final build orientation and machine are set with 3D Systems; repo orientations are the design-intent request (`docs/SLS_PRINT_ORIENTATION.md` §0)
- [ ] Owner + 3D Systems: agree orientation and machine per part (SLS 380 / sPro 140 / sPro 230); record in `tools/sls_print_orientation.py`
- [ ] Owner + 3D Systems: forward hull section (head+cargo, one piece) on the sPro 140 (lying down; strength orientation) vs SLS 380 on end
- [x] One-piece AFT hull section `middle_rear_shell24_2mm_merged.stl` (`tools/merge_middle_rear_shell.py`, blended loft Y 501–530.5); middle/rear collar retired (2026-11-01)
- [x] Hull seams vs QMx/Henning canon: forward seam waist step removed (loft), aft dorsal collar residue removed, cargo/middle ring step confirmed canonical — `docs/SLS_PRINT_ORIENTATION.md` §6
- [ ] Re-run the aft-dependent tools on the merged aft section (`aft_section_mass_audit.py`, `tail_strike_requirement.py`, AUW ledger) — they still read the separate middle/rear shells
- [x] Assembly + build guide refreshed for the 2-section SLS hull and twin pack tray (serenity_assembly.py, gen_build_guide_cards.py, REVN_BUILD_GUIDE_24IN.md Phase 0/1); card renders now EMBEDDED in the SVGs (linked PNGs showed blank in viewers) (2026-11-01)
- [ ] Re-home the two cargo node saddles (`PRINT-NODE-SADDLE`): they bolted to the retired battery cradle's aft wall; mount is OPEN
- [ ] Retire / regenerate void formers `void_former_cargo_{collar_rim,batt_chimney}` (their collar and cradle are retired); fix BOM `PRINT-VOID-FORMER-CARGO` qty 5 → 3
- [ ] Add BOM rows for the merged forward/aft hull sections and the twin pack tray/sleds/gate (guide Print Schedule shows "BOM rows pending")
- [x] Design review against the 3D Systems SLS Design Guide [REF-MFG-001] — `docs/SLS_MIGRATION.md` §7; citations corrected to pp. 4/15
- [x] Tilt-brake pin bore clearance 0.15 → 0.3 mm per side [REF-MFG-001 pp. 7, 12]; guides re-rendered
- [x] ~~Belly panel aft hole slot~~ — reverted 2026-11-01: belly panel is retired (BOM qty 0)
- [ ] Stator-vane and spider-arm root fillets [REF-MFG-001 p. 4], sized with a flow/thrust check
- [ ] Ask 3D Systems: bead-blast reach into blind heat-set boss holes, or add >2 mm vents [REF-MFG-001 p. 6]
- [ ] ESC cover rebate fit 0.25 → 0.3 mm per side at the next 64 mm nacelle re-export
- [x] ~~Battery-cradle hanger slotting~~ — moot: cradle retired by the one-piece hull (`d92c4f14`)
- [ ] Update BOM (`bom_revT.csv` + `.json`) and `tools/auw_ledger.py` for `d92c4f14`: drop separate head/cargo shells, head-cargo collar, cradle, head-cell rail/sled/catch; add merged forward + aft sections + twin pack tray/sleds/gate; drop middle/rear collar + separate middle/rear shells (cargo/middle collar stays)
- [ ] Run the twin pack gate/catch statics on PA CF (`docs/BATTERY_TRIM_ENDURANCE_OPTIONS.md` open items)
- [x] Trade: cargo doors print-in-place with the cargo shell vs separate — recommend SEPARATE (`docs/CARGO_DOOR_INTEGRATED_HINGE_TRADE.md`); owner to accept
- [x] (superseded 2026-11-16 by TEDF-10: the cargo doors are fused into the skin and the belly service panel with captive fasteners replaces them, plan 002 KD5 and R12; closed 2026-12-26, S8) Cargo door knuckles: print bores undersize, line-ream shell + door knuckles together at assembly (0.15 mm/side as-sintered is below [REF-MFG-001 p. 12]); update `generate_cargo_doors.py` + `generate_cargo_hinge_retention.py`
- [x] (superseded 2026-11-16 by TEDF-10: the cargo doors are fused into the skin and the belly service panel with captive fasteners replaces them, plan 002 KD5 and R12; closed 2026-12-26, S8) Order cargo doors in the same 3D Systems build as the cargo shell (shared powder lot / shrink)
- [ ] Verify the 15 confidence-V orientations (frame / load path) before the build is released
- [ ] Ask 3D Systems for DuraForm PA CF X/Y/Z (recoater-direction) properties — requires verification
- [ ] Owner: confirm FDM-only features to strip (4×0.6 mm perimeter wall sizing, brims, support-avoid chamfers) per part family
- [ ] Re-export the 64 mm nacelles and wing-root flanges watertight (audit R4)
- [ ] Re-run `tools/sls_auw_reconcile.py` after the above and update the AUW ledger
- [ ] Lever rib over the CF frame (Y 572–620) + forward 2×M3 tie; CF plate bearing coupon (§10.3)
- [ ] Skid-tip-to-hull measure-and-shim step at assembly, or owner accepts a 0.45 mm worst-case hull margin (§10.5)

### 0.16 — Airframe SLS → FDM Reversion (owner 2026-12-19, issue #335; OD-26)

→ detail: `docs/plans/2026-12-19-001-feat-fdm-reversion-plan.md`. Supersedes §0.13 as the flight-article print process; §0.13 stays as history.

**Decision (design shift, root AGENTS.md §10 step 1).** Every flight-article printed part moves from SLS (DuraForm PA CF / PA11, service bureau) to FDM. **Why:** owner video call with CFD-USA, 2026-12-19 (owner report in issue #335 and the project thread; verbal, no written quote): use FDM rather than SLS unless the build is commercial; SLS certification testing would cost over $100,000, and each SLS printing of Serenity at least $7,000 and possibly $15,000. **Considered and rejected:** staying on SLS (cost, above). **Not yet evaluated:** SLS for any single part that cannot meet its margins in FDM (plan U6 lists it as a fallback, owner decision per part). **Affected:** all printed parts (77 rows in `docs/sls-study/sls_print_orientation.json`), root `AGENTS.md` §7, `tools/sls_*.py`, `tools/check_bom_mesh_sync.py`, `tools/auw_ledger.py`, BOM printed-part masses, `docs/MATSPEC_SLS_PA_CF.md`, `docs/SLS_MIN_WALL_THICKNESS.md`; OD-13 (SLS vendor) and OD-25 (SLS wall rule) are superseded.

**Envelope finding (2026-12-19, trimesh extents of the published STLs):** the forward hull section `head_cargo_shell24_2mm_merged` is 7.79 × 17.11 × 7.93 in (198 × 435 × 202 mm), the only part larger than a 10 in (254 mm) cube; the aft section `middle_rear_shell24_2mm_merged` is 6.96 × 9.97 × 6.40 in (177 × 253 × 163 mm), 0.03 in (0.7 mm) inside 10 in; all 60 other rows with a published STL fit a 10 in cube. 17 orientation-table rows name STLs that are no longer in the tree (15 nacelle parts; the two hulls ship only as tarballs).

- [x] Decision recorded here, OD-26 in plan §5, root `AGENTS.md` §7 rewritten for FDM (2026-12-19)
- [ ] OD-27a (owner): FDM printer envelope. Owner 2026-12-19: the makerspace handles **at least 14 × 14 × 13 in (355.6 × 355.6 × 330.2 mm)**, possibly larger; owner is confirming. At 14 in only the forward hull (17.11 in long) exceeds it. **Do not split any part until the owner confirms the envelope.**
- [x] OD-27b (owner 2026-12-19): flight FDM material is **PA12-CF filament with 20 % carbon fiber** (owner correction 2026-12-19: the 20 % is fiber content, not infill; infill stays at the existing FDM rule, root §7, until FDM-U2). The owner gave a retail listing only as an example of the filament type, not an endorsement; per root §5 no property is taken from a seller listing. CF-PETG is retired as the flight material
- [x] FDM-U1 FDM material source `tools/fdm_materials.py` (2026-12-19): SUNLU PA12-CF, TDS SL-TE-WI-108 A/1 [REF-MAT-019] (owner-supplied); density 1.08 g/cm³ (0.0390 lbm/in³), XY tensile 86 MPa (12.5 ksi), flexural 160 MPa (23.2 ksi), flexural modulus 5,800 MPa (841 ksi); specimens at 100 % infill. owner-confirmed 2026-12-19 as the TDS on SUNLU's PA12-CF20 product page (20 % from the product name, not printed on the TDS); UNVERIFIED: tensile modulus (flexural used), all Z values (0.5 knockdown ASSUMED), effective density and stiffness at partial infill
- [ ] FDM-U1-COUPON X/Y/Z tensile and flexural coupons (ISO 527 / ISO 178 geometry) printed on the makerspace printer in the procured PA12-CF lot at the §7 settings, to replace the ASSUMED Z knockdown and the partial-infill values in `tools/fdm_materials.py`
- [x] Skin rule (owner 2026-12-19): wherever possible, every skin is **0.060 in (1.52 mm) PA12-CF backed by 0.5 in (12.7 mm) of 2 lbm/ft³ (32 kg/m³) pour foam**; root `AGENTS.md` §7. ESTIMATE: thinning the two 2.0 mm (0.079 in) hull shells (606.8 + 394.3 cm³ measured 2026-12-19) to 0.060 in removes about 24 % of their volume, about 238 cm³ (14.5 in³), if the shells are uniform 2.0 mm
- [ ] FDM-U2 FDM wall and perimeter rule replacing OD-25 (`docs/SLS_MIN_WALL_THICKNESS.md`): apply the 0.060 in skin + 0.5 in foam rule to every skin; list each wall that must stay thicker with its load basis; set PA12-CF perimeters and extrusion width for a 0.060 in wall
    - [x] FDM-U2a wings re-shelled 2026-12-19 (owner: apply the rule to nacelles and wings): 0.060 in skin, whole core foamed; detail WING-FDM-SKIN in `airframe/wings-nacelles/WBS.md`
    - [x] FDM-U2b nacelles: 0.060 in skin and foam annulus done 2026-12-19 (owner option A, service paths foam-free); open: draw the feed galleries, true skin thickness at the thin samples (NAC-64-FDM-SKIN-THIN); detail NAC-64-FDM-SKIN in `airframe/wings-nacelles/nacelle-64/WBS.md`
- [ ] FDM-U3 FDM DFM and orientation audit (bed fit, overhang and support, critical stress across layers) replacing `sls_dfm_audit.py` and `sls_print_orientation.py`; prune the 17 stale rows
- [ ] FDM-U4 (ON HOLD for OD-27a, owner 2026-12-19) Split the forward hull only if the confirmed envelope is shorter than 17.11 in at a collared joint (2-wall annulus and positive-stop shoulder, root §7); the aft section (9.97 in long) fits with 4.0 in (102 mm) to spare
- [ ] FDM-U5 Re-base BOM printed masses and the AUW ledger on the FDM density; `check_bom_mesh_sync.py` and hover/payload T/W re-reported (payload T/W is 1.17 against the 1.2 floor before this change)
- [ ] FDM-U6 Re-run every margin tool on the FDM allowables; list each failure with its fix options (thicken, re-orient, metal or CF insert, or SLS for that part) for the owner — *first pass 2026-12-19 (`docs/FDM_U6_MARGIN_RECHECK.md`, `tools/fdm_whatif.py`): no margin falls on the ASSUMED 0.5 Z factor; 0.060 in skin passes only foam-backed; final after FDM-U1-COUPON and U2*
- [ ] FDM-U7 Retire SLS-only rules and geometry (powder-escape holes kept only where they serve as foam-fill ports); archive the SLS material spec; refresh README, airframe README and build guide

---

### 0.15 — Mass Reduction (STANDING REQUIREMENT, always open; owner 2026-12-14)

**Requirement MASS-01 (owner 2026-12-14). This item is never closed.**

1. **Justify any increase.** Any change that adds mass to the aircraft shall carry a strong,
   written justification in its work record (commit, WBS item or brief). The justification
   states the mass added, in lbm (g), the need it meets, and why no lighter option meets it.
2. **Prefer the lighter option.** Where options meet the requirement, the one that reduces mass
   is preferred. A heavier pick needs the justification in rule 1.
3. **Report the change.** Every change that moves AUW reports the before and after values from
   `tools/auw_ledger.py`.

Why: the payload hover T/W is 1.223 against the 1.2 floor. The flight-envelope regeneration of
2026-12-14 (`docs/flight_envelope.md`, Rev U.1) found two consequences:

- the floor is held only up to about 650 ft density altitude with the payload aboard;
- the §8.3 glide fallback is not available, because V_min (about 105 kt) is above V_NE.

The planning hover endurance is 57 s.

- [ ] **MASS-02 — mass reduction for future sessions (opened 2026-12-14, owner).** Find and take
  mass out of the aircraft.
    - **Baseline:** hover_twin_2200 AUW 14.88 lbm (6,748.7 g) at T/W 1.264, two cells + payload
      at T/W 1.223, thrust 18.81 lbf (8,532 gf) with the ASSUMED 0.9 tandem factor.
    - **Targets:** restore the payload T/W margin over 1.2 to a useful density altitude (owner to
      set the altitude), and recover endurance.
    - **Starting points:**
        - the open MASS-DIET-2SORTIE plan (`docs/plans/2026-10-26-003-feat-mass-diet-two-sortie-plan.md`, -555 g);
        - the nacelle hardware harness (`tools/nacelle_hw_mass_harness.py`; its 2026-12-12 pass found no safe cut in the nacelle hardware);
        - the ledger's largest rows (`tools/auw_ledger.py`).
    - **Each cut:** record the mass saved, the pivot residual and the gates; no cut may break a
      structural or thermal margin without its own justification.
    - **Related:** NAC-64-TANDEM-FACTOR. A measured tandem factor above 0.9 would return margin
      without a mass change.
    - **Target: WEIGHT-13LB** (owner, 2026-10-19), 13.0 lbm in the heaviest configuration. At
      the S6 close (2026-12-14) the heaviest_4000_payload case is 15.34 lbm (6,957.5 g): **2.34 lbm
      over**; 15.33 lbm (6,954.6 g) after the MASS-01 keeper-wire cut (was misquoted as 6,952.7 g,
      the pre-I-C value; `docs/MASS01_THEME_N_REVIEW_2026-12-14.md` §0).
    - **Growth record** (`current-specification/auw_ledger.json` history, heaviest configuration):
      13.75 lbm on 2026-10-27; 14.62 lbm at the Theme N start (2026-11-07); a 15.78 lbm peak on
      2026-11-22; 15.34 lbm on 2026-12-14.
    - **Theme N period, 2026-11-07 to 2026-12-14:** +327.9 g (+0.72 lbm). By ledger row:
        - nacelles +103.7 g: the pod went from 275.6 to 332.6 g each, with ESC bays, covers and
          F1-layout features;
        - GAP (ESTIMATE) rows +77.2 g;
        - wing-tip fairing +42.0 g;
        - Bay A drawer, shelf and hatch flange +42.8 g;
        - hull and mid-rear shells +26.5 g;
        - joint hardware about +35 g;
        - cuts about -18 g.

      Re-run the row diff from the ledger history before each cut, to measure against it.
    - **MASS-01 retroactive review of Theme N (2026-12-14):** `docs/MASS01_THEME_N_REVIEW_2026-12-14.md`.

      | Item | Mass (aircraft) | Disposition |
      | --- | --- | --- |
      | Keeper wire brass → nylon | **−2.9 g, built** | AUW 6,748.7 → 6,745.8 g; pull-out bench check UNVERIFIED |
      | Trunnion I-C + R-E (ring, extension, band, flange, #2-56) | +16.8 g | justified; ring/extension shortening about −2 g after the thread coupon |
      | Nozzle ears, hard-stop sleeve | +3.4 g | justified (lighter options creep or put steel on PA-CF) |
      | Tip fairing | +42.0 g (+0.66 g of it today) | justified (OD-17 owner decision; I-C chosen to limit growth) |
      | Wear plate N1 | +21.2 g | owner re-decision candidate: N2 about 0 g |
      | ESC cover screws and inserts | +29.5 g | candidate up to −18 g (nylon or fewer screws; bay temperature UNVERIFIED) |
      | Tilt pinion, brass | +12.6 g | candidate −9.7 g (anodised aluminium; wear UNVERIFIED) |
      | Flaps 0.115 in, servo cover, motor screws | +26.9 g | justified (owner stiffness decision; access; motor threads) |
      | Pod 275.6 → 332.6 g each | +114 g | OPEN: per-feature attribution; foam-core plan −115 g |
      | Non-Theme-N: Bay A +42.8 g, shells +26.5 g, GAP rows +77.2 g | +146.5 g | listed for the owning themes |

## 1.0 — Design Artifacts (Pre-Fabrication)

### 1.1 — 3D Models: SCAD → STL Exports (Rev T baseline; hull carries forward from Rev S,
wings/nacelles at Rev S1g/S4c — see `docs/WBS.md` §6.4)

#### 1.1.0 — Hull-Frame Coordinate Standardisation (R1)
→ detail: `airframe/WBS.md` §1.1.0

- [x] tools/bake_hull_frame.py created
- [x] 9 STLs baked to hull frame
- [x] serenity_assembly.py Rev R1
- [x] 48 generator/analysis scripts stamped
- [x] Docs updated
- [x] Resolve nacelle port/stbd label swap.
- [x] Re-verify head↔cargo joint bosses in hull Y.
- [x] Regenerate cargo doors from the baked shell.
- [x] Correct hinge location: outboard flank, not centerline.
- [x] Consolidate duplicate cargo shell copies.
- [ ] Hull-frame placements for VERIFY parts
- [x] Generate battery_tray.stl and belly_panel.stl
- [x] Archive deprecated FreeCAD prototypes

#### 1.1.1 — Fuselage
→ detail: `airframe/fuselage-joints/WBS.md` §1.1.1 (1/3)

- [x] Built tools/verify_bow_pod.py
- [x] Located the canonical bow mounting flat
- [x] Placed + skin-verified all three apertures on the flat (3/3 PAS…
- [x] Confirmed fit:
- [ ] User FreeCAD fine-tune (fractional mm):
- [x] Merge bow_pod_cuts() into the canonical Blender head shell — DO…
- [x] Re-run mesh validation after head shell regen — DONE 2026-07-03
- [x] Designed bow_sensor_faceplate.scad
- [x] Superseded bow_camera_bezel.scad + bow_tof_laser_bezel.scad
- [ ] PMMA window spec finalised
- [ ] Procure PMMA discs
- [x] Laser down-angle review
- [x] Superseded 2026-07-03 — see §1.2c "Observer" below.
- [x] Wire TFmini-S UART to bow sensor MCU.
- [x] Wire bow camera video output to bow sensor MCU
- [x] Wire laser GPIO enable bow sensor MCU
- [x] Add laser enable command to MAVLink C2 interface
- [ ] Add standards REF-IDs to bow_sensor_pod.scad firmware integrati…
- [x] BOM updated
- [x] head_shell24_2mm_repaired.stl — 790 036 tri; X −232.9..−103.5 /…
- [x] cargo_sect_shell24_2mm_repaired.stl — 1 414 068 tri; X −267.0..…
- [x] middle_shell24_2mm_repaired.stl — 855 328 tri; X −258.5..−81.6…
- [x] rear_shell24_2mm_repaired.stl — 1 095 972 tri; X −246.1..−105.5…
- [x] Cargo section interior boss features
- [ ] Middle section inner neck — Phase 5-10 print guidance
- [ ] Deprecate SCAD fuselage shell files
- [x] Update REVN_BUILD_GUIDE_24IN.md fuselage shell source references
- [x] Head/Cargo joint boss design (hull Y ≈ −71 mm)
- [x] Cargo/Middle joint boss design (hull Y ≈ +131 mm)
- [x] Middle/Rear joint boss design (hull Y ≈ +203 mm)
- [x] JOINT-01 — cargo mating-face rims ragged + dorsal bite — RESOLV…

#### 1.1.1 — Fuselage (continued)
→ detail: `airframe/fuselage-covers/WBS.md` §1.1.1 (2/3)

- [x] MESH-01 add_structural_features.py boolean cuts left non-wate…
- [x] CF ring plate (CF-PLATE-2MM) — complete first-principles re-eva…
- [x] Hull keel (CF-BAR-6X3) — complete first-principles re-evaluatio…

#### 1.1.1 — Fuselage (continued)
→ detail: `airframe/fuselage-mid/WBS.md` §1.1.1 (3/3)

- [x] Access panel frames + covers (24" Rev R)
- [x] 49 MHz (Part 15 §15.235) wire posts
- [x] Verify head-cargo mating boss positions in slicer — SUPERSEDED,…
- [x] ★ CARGO-01 payload won't fit past the wing spar (BLOCKER)
- [x] CARGO-02 shell bores Ø12.3 for a spar the wing retired (8.3)
- [x] ★ CARGO-03 wing root mortise now penetrates — CLOSED
- [x] ★ CARGO-03b tenon/mortise on one datum — CLOSED
- [ ] ★ CARGO-03c coupon gates tenon vs second spar (15 MPa)
- [x] CARGO-04 conduits clear through the re-cut shell — CLOSED
- [ ] head_shell24.stl
- [ ] cargo_sect_shell24.stl
- [x] Mounting hardware — 8 STLs
- [x] Cargo gondola shell
- [x] (superseded 2026-11-16 by TEDF-10: the cargo doors are fused into the skin and the belly service panel replaces them, plan 002 KD5 and R12) Clamshell door halves
- [x] cargo_sect_shell24.scad Rev S
- [x] cargo_sect_shell24.scad Rev S1
- [x] cargo_sect_shell24.scad Rev S2
- [x] cargo_sect_shell24.scad Rev S3
- [x] nacelle_servo_bracket.scad
- [x] REVN_BUILD_GUIDE_24IN.md Phase 3 anti-rework
- [ ] cargo_sect_shell24.scad — shuttle exterior fairing profiles on…
- [x] Avionics dorsal access covers / Faraday tray lids for Inara and…
- [ ] Update REVN_BUILD_GUIDE_24IN.md bay layout table
- [ ] Regenerate cargo_sect_shell24.stl
- [x] (superseded 2026-09-21: DRV8833 and tray retired; closed 2026-12-26, S8) Add DRV8833-tray boss locations to cargo_sect_shell24.scad
- [x] (superseded 2026-11-16 by TEDF-10: the cargo doors are fused into the skin and the belly service panel with captive fasteners replaces them, plan 002 KD5 and R12) Add SG90 bell-crank boss to inner face of each door panel for p…
- [x] Cargo winch Rev B spec — STS3215, both-ends spool, ratchet
- [x] N20 winch train scrubbed from active files (Rev A withdrawn)
- [x] New winch hardware specified — 6 STLs + 7 BOM ref
- [x] ★ STS3215 datasheet gate — envelope/torque/mass/stall [SUPERCEDED]
- [x] Cargo winch Rev C spec — SPT5425LV+LibreServo v2 replaces STS3215, pin removed
- [x] Nacelle tilt servo bracket updated for SPT5425LV envelope (DS3218MG→SPT5425LV)
- [x] SG90 cargo servos specified to use OpenServoCore control board
- [x] ★ Bench-verify SPT5425LV stall current + pin-removal procedure (unblocks §5.4/§6) — superseded, part not used (mirror synced 2026-12-28)
- [x] RS-485 gateway integration for LibreServo v2 bus (J_FLEX has no local transceiver) — superseded, STS3032 (mirror synced 2026-12-28)
- [x] Winch coupler trade closed: slip clutch in the spool hub
- [x] ★ WINCH-PKG-01 — Rev C1 stack doesn't fit the hull: owner pick — closed 2026-12-28, Brief H1-B (mirror synced 2026-12-28)
- [ ] ★ Winch containment: 5 positive fixes (spool = projectile)
- [ ] Verify Part 107 dropped-object section number
- [ ] Containment checks on assembly + pre-flight cards
- [x] ★ Shed threshold vs maneuver envelope (2.0g = 0.98x) — decided 2026-12-20, OD-15 (mirror synced 2026-12-28)
- [x] Calibrate T_slip 0.060 N·m at the spool hub collar — superseded, WINCH-CLUTCH-TEST (mirror synced 2026-12-28)
- [ ] Set servo torque ceiling below T_slip (wear protection)
- [x] Servo mode: continuous rotation by construction (pin removed); confirm LibreServo v2 protocol commands — superseded, STS3032 (mirror synced 2026-12-28)
- [ ] Mark winch spool a consumable (wear item + spare)
- [ ] AK7455 spool encoder on gateway J_ENC (spec §3.7.3)
- [x] Implement the six Rev S winch STLs — done 2026-12-26, S7-PAWL C (mirror synced 2026-12-28)
- [x] Winch pedestal M3 boss stations in cargo_sect_shell24.scad — superseded, belly panel mount (mirror synced 2026-12-28)
- [x] RS-485 differential bus wiring for LibreServo v2 (was: half-duplex TTL on FLEX_TTL_GPIO) — superseded, STS3032 (mirror synced 2026-12-28)
- [ ] Catch solenoid drive (AO3400 + pull-down + SS34)
- [x] Bench-calibrate ratchet slip to 8.0 N ± 1.0 N — superseded, WINCH-CLUTCH-TEST (mirror synced 2026-12-28)
- [ ] Line-shed test (inboard end must NOT be anchored)
- [ ] Winch state machine firmware (Simon + gateway)
- [x] Re-run winch mass/CG once SPT5425LV+LibreServo v2 mass is bench-weighed — superseded, STS3032 (mirror synced 2026-12-28)
- [x] Blender canonical source baked
- [ ] Slicer verification
- [ ] Flight Engineer's room — PDB mounting in inner neck
- [ ] CF skid rod channels
- [ ] Simon bay — define avionics bay in the MIDDLE section (moved he…
- [ ] Flight Engineer room — PDB + battery bay, middle VENTRAL (2026-06-13).
- [ ] Avionics-bay interior name marks (DEFERRED, 2026-06-13).
- [x] (superseded 2026-11-16, TEDF-01) Former Phase 11 — aft EDF intake scoop cuts
- [x] (superseded 2026-11-16, TEDF-01) neck_intake_frame.stl (former Phase 11)
- [x] (superseded 2026-11-16, TEDF-01) aft_edf_plenum.stl
- [x] middle_canonical_shell24.stl
- [ ] Mount ant-collision strobe on belly of middle section in accord…
- [ ] Mount ant-collision steady white tail light on upper pod of rea…

- [x] BAYA-FWD-01..04 Bay A fwd, tray Y163, routes, mounts+hatch
- [x] BAYA-FWD-05 Verify hatch seams vs full-res QMx Sheet Six — checked 2026-12-27 (mirror synced 2026-12-28)
- [x] BAYA-FWD-06 Bay A retention statics (cite allowables) — done 2026-12-27 (mirror synced 2026-12-28)
- [x] BAYA-FWD-07 Select M2.5 heat-set insert (datasheet bore) — done 2026-12-27 (mirror synced 2026-12-28)
- [ ] BAYA-FWD-08 Mass ledger + CG for Bay A mounts/hatch
- [x] NODE-STATION-LEDGER Aft computers weighed where they hang; two foam pack spacers restore the hover balance (2026-12-28)
- [ ] PACK-SPACER-FIT Weigh the pack spacers (foam chosen 2026-12-29); try them with real packs and leads
- [ ] BAYA-FWD-09 Assembly/build guide: hatch hull + new parts
- [ ] BAYA-FWD-10 Hatch seal + cover PGND bond decision
- [ ] BAYA-FWD-11 Place TACCO antennas; cut MMCX coax to length
- [x] HULL-LEAK-01..03 Spar stale/roof holes/head crack sealed (rebuild)
- [x] HULL-FUSE-01 Wing-root flanges fused into head+cargo print
- [ ] HULL-LEAK-04 Belly service hatch gasket (was the cargo door seam; doors fused, TEDF-10) (S52)
- [ ] LG-AFT-BOLT-01 Aft-port gear bolt driver access vs wing
- [ ] HULL-FUSE-02 Fuse other bonded mounts into one-piece print
- [x] COOL-01 Rear-fan cooling: superseded by TEDF-01..17
- [x] TEDF-01 Tail EDF: record, references, ledger gaps (S42, closed 2026-11-17) (GH #292)
- [ ] TEDF-02 Tail EDF: thermal model refresh (S45) (GH #292)
- [x] TEDF-03 Tail EDF flow tool: thrust, stall margin (S43, closed 2026-11-17) (GH #292)
- [x] TEDF-04 Hover trim and RCS tool, CG window (S43, closed 2026-11-17) (GH #292)
- [ ] TEDF-05 Rear-cone layout: QX pusher, RCS exhausts (S44) (GH #292)
- [ ] TEDF-06 Cargo duct layout: FE box forward, hatch (S44) (GH #292)
- [ ] TEDF-07 Head layout: GNSS trade, ballast, inlets (S45) (GH #292)
- [ ] ★ TEDF-08 Gate G1 Owner Decision Brief (OD-22) (S46) (GH #292)
- [ ] TEDF-09 Aft hull provisions: ring, tube, RCS (S47) (GH #292)
- [ ] TEDF-10 Forward hull: ramp, fused doors, belly panel (S48) (GH #292)
- [ ] TEDF-11 Separate parts: shroud, valves, covers (S49) (GH #292)
- [ ] TEDF-12 CFD case, still air and cruise (S50) (GH #292)
- [ ] TEDF-13 Coupled cooling, thrust and trim analysis (S51) (GH #292)
- [ ] TEDF-14 Mass, CG, bench balance, gate G2 (OD-23) (S52) (GH #292)
- [ ] TEDF-15 Seal and aperture gate (S52) (GH #292)
- [ ] TEDF-16 Specifications, build guide, closeout (S54) (GH #292)
- [ ] TEDF-17 Control figures: mixer and tilt PID gains (S53) (GH #292)
- [ ] OSESC-TAIL-1 Fifth OSESC controller for the tail EDF (S49) (GH #292)
- [ ] OSESC-TAIL-2 Tail EDF controller fault behaviour spec (S54) (GH #292)
#### 1.1.2 — Wings
→ detail: `airframe/wings-nacelles/WBS.md` §1.1.2

- [x] wing_nacelle_pylon_revo.stl
- [x] wings_s1223_revo.stl
- [x] Spar bore de-skewed
- [x] Tip thickened for spar fit
- [x] EDF cableway added
- [x] Fuselage spar-interface mismatched — station RESOLVED (Rev S1b)
  (spar DIAMETER Ø12.3 vs 8.3 still open — see §1.1.1 CARGO-02)
- [x] ★ WING-01 S1223 section self-intersects at x/c 0.742 (BLOCKER)
- [x] SPAR-01 spars stop at the wall; CF thwarts fore/aft of bay
- [x] SPAR-02 DS3225 torque re-derived (aero+inertia only, gravity nulled by CG pivot) -- DS3225 clears at ~7.3% margin, no part change; 6 V tilt-servo rail resized to 2.3A/servo (RAIL-2 is unrelated -- winch/Observer rail, corrected citation)
- [x] SPAR-04 Hall tip jog crosses the spar bore — CLOSED
- [ ] ASTM D3039/D695 coupon test for the CF-PLATE-2MM bending allowable…
- [x] SPAR-02 — bulkhead servo mounts — closed 2026-12-14, D5 (mirror synced 2026-12-28)
- [x] Re-render and re-bake both wings (Rev S1b OML change) — done, wings re-shelled 2026-12-19 (mirror synced 2026-12-28)

#### 1.1.3 — Nacelles
→ detail: `airframe/wings-nacelles/WBS.md` §1.1.3

- [x] Rev R1 nacelle stator shells
- [x] nacelle_nozzle_iris.stl
- [x] nacelle_nozzle_idler.stl
- [x] Rebuild petals using the BamJr variable nozzle [REF-CAD-001]…
- [x] nacelle_sector_gear.stl
- [x] nacelle_pinion.stl
- [x] nacelle_bevel_pair.stl
- [x] nacelle_bevel_housing.stl
- [x] Map all nacelle-internal mechanism components to hull frame f…
- [x] Fix crown_pinion_boss() in nacelle_pod_50mm_tandem.scad
- [x] Resolve the unresolved Crown-Pinion-to-rack mesh radius in
- [x] Render updated/new gear-train STLs
- [x] Mesh-verify the regenerated nacelle gear-train STLs
- [x] Idler angular position about the nozzle axis
- [x] idler axial mesh-band mismatch — RESOLVED 2026-07-04
- [x] Confirm Sector Gear standoff distance from the nacelle face
- [x] nacelle_tip_cap_port/stbd.stl — ARCHIVED 2026-06-22
- [x] cargo_sect_shell24.scad's port/stbd mirroring used the wrong…
- [x] Trim the intake bell to the canonical leading nacelle dome
- [x] Move the port (red) / stbd (green) nav lights INWARD→OUTWARD fa…
- [x] Route nav-light wires through an internal cableway (not protrud…
- [x] Remove the exhaust WS2812B LED rings + harnesses from the desig…
- [x] Fix iris asm flap sign (nacelle_nozzle_iris.scad) — 8-flap loop…
- [x] Re-derive rotating-assembly CG for Rev S2 pushrod/cam drive…
→ also: `airframe/wings-nacelles/WBS.md` §1.1.4 (tilt-spar) and §1.1.5
  (trunnion) — the owner's LOCAL numbering, not root §1.1.4/§1.1.5
- [ ] [OPEN — VERIFY] Mass/CG impact of the shingle
- [ ] [OPEN — VERIFY] Seal-flap aerodynamic step
- [x] [OPEN — NO-GO, was VERIFY] Spatial RSSR linkage synthesis — closed 2026-09-28, servo drive (mirror synced 2026-12-28)
- [ ] [OPEN — IMPLEMENT] Adopted nozzle drive
- [ ] Re-hub `spar_crank()` onto the pinion
- [ ] [BLOCKED — needs an owner decision, do NOT assume resolved] The KTD3…
- [ ] [OPEN — parked, do NOT print] `nacelle_nozzle_sync_gears.scad`
- [ ] Pushrod clearance/interference check
- [ ] [OPEN — ACCEPTED RESIDUAL, not fixable by boss sizing] Hinge bosses…
- [ ] Spar-crank placement in serenity_assembly.py is first-pass (Y=0…
- [ ] User WIP `gear_option_compare.scad` / `gear_shell_compare.scad`…
- [ ] [OPEN — DESIGN] Nozzle drive protrudes ~10 mm past the nacelle OD…
- [x] WA-R10 — 4×10 AWG route drawn, clearance-proven (2026-11-11)
- [ ] [OPEN — FLIGHT SAFETY, LG-HOVER-01] Hover ground clearance is still…
- [ ] [OPEN — VERIFY] `serenity_assembly.py` still places the deleted parts
- [ ] [OPEN — PRINT-BLOCKING] `MOTOR_BOLT_R` is still 10.0 mm and still…
- [ ] [OPEN — NEW, and it is a safety item] The bay is now an unfiltered…
- [ ] [OPEN — the flow, not the geometry] Bay velocity is not verified
- [ ] 50 A sustained is not survivable on any path evaluated
- [x] WA-R10 (dup) — "route exists" superseded 2026-11-07 by measurement
- [ ] Window structural allowance
- [ ] [OPEN — cross-subsystem, rescoped 2026-07-26] `Pilot.md` §13 /…
- [ ] AK7455 off-axis bench validation
- [x] SPAR-20-8 (U8) — CLOSED 2026-12-06 SUPERSEDED by F1-B servo nozzle drive (see airframe/wings-nacelles/WBS.md). Re-datum the nozzle drive onto the fixed trunnion…
- [x] SPAR-20-9 (U9) — Mass/CG/T-W re-derive (spar 96.2 → 67.5 g/pair, but… — closed 2026-12-14 (mirror synced 2026-12-28)
- [ ] NAC-MOULD-01 — nacelle mould-line conformance + nozzle shortening
- [x] EDF-DATA-01 — datasheet or measured source for every EDF figure — closed 2026-12-14 (mirror synced 2026-12-28)
- [ ] NAC-64-SERVO-01 — radial 64 mm tandem-EDF nacelle + servo nozzle
- [x] NAC-64-ASM-01 — spigot vs cartridge: cartridge 3 mm short (OD-1)
- [x] NAC-64-ASM-02 — pinion sweep finding RETRACTED (sign error)
- [x] NAC-64-ASM-03 — bay floor, 0.138 in inserts, mouth open (2026-11-08)
- [ ] NAC-64-ASM-04 — assembly-check coverage gaps
- [x] SPAR-20-AERO — closed 2026-12-19 (owner aero sign-off: XFOIL + RANS meet O-3)
- [x] SPAR-20-TSCALE — `s1223_section()` carries a note that `t_scale` was… — closed 2026-11-28 (mirror synced 2026-12-28)
- [ ] SPAR-20-ALLOW — tube chosen 2026-12-28; bend, clamp and heat tests on it are open
- [x] SPAR-20-WIREOD — closed 2026-11-12 (owner): Daburn 2617/10 (mirror synced 2026-11-23)
- [x] SPAR-25-5 (U5) — superseded 2026-11-21 (OD-9 closed; servo drive, CM07)
- [x] SPAR-25-6 (U6) — Integration, load check, mass/CG, BOM, and the… — closed 2026-12-14, D5 (mirror synced 2026-12-28)

#### 1.1.4 — Landing Gear
→ detail: `airframe/landing-gear/WBS.md` §1.1.4

- [x] Build and render the Rev R5 post + wire SCAD/STL *(done —
- [x] Build assembled / exploded / deformed demonstration compound ST…
- [x] LG-12 Model the post per the §4.6 dimensions *(superseded and
      delivered as Rev R6, 2026-07-21)*
- [x] LG-10 Finalize the 4 bay placements *(closed 2026-08-17; all eight
      sub-items LG-10.1…10.8 done)*
- [x] Ground clearance check carried forward from Rev R1 *(closed
      2026-07-21; requirement corrected 2026-07-23)*
- [ ] LG-15 Procure both wire grades/tempers; coupon test
- [ ] LG-16 Confirm ductile wire temper survives jig-forming
- [ ] LG-13 Define wire-end retention detail at bay bosses
- [ ] LG-02 Bay mounting integration: backing plates, flank conform…
- [ ] ★ LG-LOADPATH-A1B — Option A balanced couple, form A1b (owner 2026-10-27; plan docs/plans/2026-10-27-001): two identical 6061-T6 tension fuses per row, push side in a reversing sleeve; CF backbone plate (Rock West QI 2 x 1/8 in, bearing coupon LG-11; Toray TC1225 RTL fallback)
  - [x] FBD + materials trade of A1/A1b/A2/A3 (tools/lg_couple_options.py)
  - [x] Packaging gate (tools/lg_a1b_packaging.py): aft PASS az 154 / reach 55
  - [x] Fore corners: canonical flank housing above each fore bay chosen (owner 2026-10-27)
  - [x] Merge tool: fore flank housing pocket + 2 mm wall (tooling, a975f6de)
  - [ ] A1B-POCKET-SCOPE — before the shell rebuild: the merge-tool housing pocket is relieved only against wing keep-outs; limit it to the flank skin band (or subtract every merged interior positive) and report what it removes (code review 2026-10-27, adversarial P1)
  - [ ] ★ MERGE-FINALIZE-NM — cargo shell rebuild fails in repair_exported -> ensure_open: after the float32 STL round trip finalize_watertight leaves 53 boundary + 12 non-manifold edges, manifold3d rejects the shell (NotManifold) and open_plug returns an empty mesh. Baseline (no housing) fails identically -> pre-existing. Blocks regenerating the shell with the housings
  - [x] Leg SCAD: crank r 10, A1b members, backbone (LOADPATH switch; 4af1848d)
  - [x] Sizing tool: couple sizing; R6 pin/boss checks labelled superseded (b442addc)
  - [x] Bays/STLs regenerated (all PASS, 7.6 g each); fore loose bodies gone; BOM rows (9c2dc7ee, 3e1c14e6, 0b0686d3)
  - [ ] A1B backbone detail: trim the aft tilt-bracket corner (17 mm^3); anchor-pin edge distance against a cited minimum
  - [ ] LG-11 bearing coupons on the Rock West plate before flight
- [x] Feet separated into individual STLs (foot_1 through foot_4 in l…
- [ ] Add top-face socket to canonical foot
- [ ] Assess foot grip on concrete/asphalt
- [x] Rev R1.4 corner V-brace (landing_leg_assy.scad) is retired
- [x] Rev R4 closed-ring wire fuse (wire_loop_fuse.scad) is retired
- [x] LG-03 CF rod channel in rear skid arms (superseded by LG-26)
- [x] landing_legs_hull_r1.stl is orphaned
- [ ] LG-06 Elastic bench check: quarter-AUW fixture, 1.5 ft drop
- [ ] LG-07 Confirm avionics enclosure shock rating
- [ ] LG-11 Coupon-test CF-PETG
- [ ] LG-14 Instrumented drop test (load cell + high-speed video) at…
- [ ] Reconcile the remaining-parts list
- [ ] Combine all airframe STLs
- [ ] Exploded view SVG — printed parts only
- [ ] Exploded view SVG — full build
- [x] LG-17 Drop-height decision: 6 ft vs 4 ft ductile wire schedule
      *(closed 2026-08-09 — 4 ft adopted)*
- [ ] LG-18 Mass-reduction pass (leg frame / bay / thigh)
- [ ] LG-19 Styling refinement pass vs REF-CAD-002 (cosmetic)
- [x] LG-25 Fore bay frame vs U5 tie-rod boss: 12mm proud (relieved boss)
- [x] LG-26 Rear skid CF-rod bore misses the skid tube (fixed)
- [ ] Render overview SVGs using FreeCAD TechDraw

#### 1.1.5 — Non-Printable Component Placeholders
→ detail: `airframe/WBS.md` §1.1.5

- [x] Generate all 65 component placeholder STLs
- [x] FreeCAD catalog assembly script
- [x] Faraday shielding hardware
- [x] Faraday cage foam voids
- [x] Foam-fill and void visualization STLs
- [ ] Rear skid reinforcement — SCAD update (TWO files)
- [ ] Run FreeCAD catalog
- [ ] Hull-frame placement pass
- [ ] Add Phase-11 (deferred) items to catalog
- [ ] Mesh watertightness audit
- [ ] FAR-FT-PANEL PCB design
- [x] Faraday mass budget review
- [ ] Link placeholders to BOM entries

### 1.2 — PCB Design: Pilot and TACCO (archived)
→ detail: `avionics/WBS.md` §1.2

- [x] Regenerate Pilot gerbers
- [x] Regenerate TACCO gerbers

### 1.2b — PCB Redesigns: Commo Rev S1 / XO Rev S1 / Flight Engineer Rev S1
→ detail: `avionics/rev-s1/WBS.md` §1.2b

- [ ] Commo Rev S1 — add LoRa, replace JST with P1+P2 socket rails
- [ ] XO (Cape-B-2) Rev S1 — remove LoRa, add P1+P2 passthrough rails
- [ ] Flight Engineer Rev S1 — remove 6 V BEC, add 5 V servo output

### 1.2c — PCB Design: Observer (Nose/Cargo-Bay Vision, ToF & Laser)
→ detail: `avionics/kicad/Observer/observer/WBS.md` §1.2c

- [x] Create avionics/kicad/Observer/kicads/Observer.kicad_sch
- [x] SoM re-scope — Observer = PHYTEC phyCORE PCM-071 SoM on a trapez…
- [x] FLEET-WIDE ISOW1044BDFMR footprint audit (flight-hardware error…
- [x] Confirm PCB fab/assembly house can handle the AM62Ax 484-ball F…
- [x] Source and cite a real Class 3B nose crosshair laser module
- [x] Design Class 3B interlock circuit for the nose laser
- [x] Reuse the existing 5 mW 650 nm Class 3R crosshair module and dr…
- [x] Shielded JST-GH connector selection
- [x] PGND/GND isolation barrier
- [x] EMI hardening gap — RESOLVED 2026-07-03.
- [x] Create avionics/kicad/Observer/kicads/Observer.kicad_pcb
- [x] Run ERC on the schematic — DONE, 0 shorts/net-conflicts, 116 ac…
- [x] Run DRC on the PCB layout (kicad-cli pcb drc --schematic-parity…
- [x] SoM-end-state rebuild re-verification — DONE 2026-07-13.
- [ ] Final component placement (user-reserved) + impedance-controlle…
- [ ] Generate production-ready Gerber files to avionics/kicad/Observer/…
- [x] Update PROJECT_INDEX.md — done in the same session (see PROJECT…
- [x] Observer mounting bosses added to head_shell24.scad
- [x] Flag: same legacy Y-as-dorsal axis bug found in head_shell24.sc…
- [ ] Flag stale laser bore dimensions:
- [x] Observer mounting bosses added to cargo_sect_shell24.scad
- [ ] Add cargo_tof_cut() and cargo_laser_cut() cutter modules
- [ ] Local sensor harness (both sites):
- [ ] External ring harness — nose:
- [ ] External ring harness — cargo:
- [ ] Flight Engineer second 5 V rail — cross-tied, mutually fault-tolerant…
- [ ] Observer 5 V harness:
- [ ] Laser — unify to a single 520 nm green source, Class 2 both sit…
- [ ] Both Class 2 caps must be hardware-enforced
- [ ] Nose camera strobe + frame-difference detection
- [x] *(No longer required — the Rev-A "nose Class 3B mechanical beam…
- [ ] Do not source

### 1.2d — Trust-Module MCU/TPM Retarget (MSPM0G351x-Q1 + SLB 9672)
→ detail: `avionics/WBS.md` §1.9.3

- [x] Verify MSPM0G351x-Q1 RGZ-48 pin map vs MSPM0G350x (identical, 48 + EP)
- [x] Re-pinmux gateway + FlightEngineer onto RHB-32 (PA0–PA27 only, no PBx)
- [x] Swap/re-anchor PCB footprints (gateway U1_1/U1_2, Observer U3)
- [x] Tie the TPM exposed pad to GND on all three boards
- [x] Correct the MCU land pattern (was an ADI LTC legacy QFN-48 outline)
- [x] Separate FlightEngineer's overlapping U_MCU / U_TPM symbols (+34.29 mm)
- [ ] ★ Re-route the gateway MCU area (48 → 32 pads; every trace dangling)
- [ ] Confirm MSPM0G351x-Q1 errata + TRM applicability (REF-SENSOR-018)
- [ ] Update firmware pinmux constants (CAN0 PF12, SPI1_CS2, UART1 PA8/9)
- [ ] Add MCU support parts per SLAAE76E Table 1-1 (10 µF, NRST 47k+10n)
- [ ] Add pull-up on the gateway PA0/PA1 FLEX UART (open-drain, 5 V-tol)
- [ ] Pull PA18 (BSL invoke) down on the gateway and Observer
- [ ] Add thermal vias under the MCU exposed pad (U1_2, Observer U3)
- [ ] Resolve FlightEngineer ground-net naming (CM2_OUT_N on 108 nodes)
- [ ] Clean up FlightEngineer's ~30 dangling no-connect flags
- [ ] Close the Observer sch↔pcb parity gap (RS485_DE/TX/RX on U3) (GH #273)
    - Scope (issue #273, CI KiCad 9.0.8 DRC on `Observer.kicad_pcb` 2026-12-26): beyond the RS485 pads this item also covers the
      25 `net_conflict` parity findings (pads missing a net, or on the wrong net: T2_D2 pads on GND vs ETH_* nets, PGND vs
      CANFD_H, 2 pads missing +3V3, 11 pads with no matching schematic pin); the 9 `copper_edge_clearance` hits are `OBSERVER-EDGE-DRC`.
      Both clear before `KiCad Validation` can pass on this board.
- [ ] Place gateway lanes 3 and 4 (U1_3/U1_4, U2_3/U2_4 not on the PCB)
- [ ] Decide whether Commo, Pilot, XO follow to the SLB 9672

### 1.2a — PCB Design: Pilot, XO, and Commo (EMI-Hardened Variants)
→ detail: `avionics/WBS.md` §1.2a

- [x] USB-to-Ethernet bridge (LAN9500A class) evaluated as an alter…
- [x] Wire second Ethernet (ETH2) on Pilot.
- [x] Separate the two Pilot PHYs onto independent MDIO buses
- [x] Wire the field-connector pins to their signals on Pilot
- [x] Source the 6 GPIO_EXP_A…F signals via an I2C GPIO expander.
- [x] Add an ESC-PWM output connector for DSHOT0–3.
- [ ] Reconcile Pilot.md §14 field-connector table with the actual P…
- [ ] Wire the MIL-1553 connector + transformer.
- [ ] Redesign the tamper mesh as a per-domain anti-tamper mesh (all…
- [ ] Carry the tamper signal over the link for the TPM-less boards.
- [ ] Route the rearranged capes.
- [ ] Clear residual DRC after mesh + routing
- [ ] Finish Pilot PCB (CAPE-A-2) close-out pass:
- [ ] Pilot ISOW §13.1 compliance re-floorplan (2026-10-12)
- [ ] Isolated CAN-FD GPS pucks for the two dorsal GPS cups
- [ ] Add SBUS/UART DIP switch to Pilot
- [ ] Generate Pilot gerbers
- [ ] Generate XO gerbers
- [ ] TACCO area recovery, mLRS bare-chip radio, fab-ready layout (2026-09-29)
- [x] TACCO PB2 header map rebuilt from the real PocketBeagle 2 schematic
- [x] TACCO DP83825I pin table rebuilt from TI SNLS638C Table 4-1
- [ ] TACCO Wi-Fi host: USB module on USB1 — part selection open (fab blocker)
- [ ] Pilot: re-derive PB2 header map and DP83825I table the same way
- [x] PB2 rail fix: Pilot + TACCO rails at 4.80 mm, male TSM-DV-LC
- [x] TACCO placed: 163 parts, 60 x 35 mm, DRC 0, parity 0 (2026-10-06)
- [x] TACCO manual placement, HI-6138 support parts (superseded)
- [ ] TACCO routing: freerouting, GND pours, DRC 0, Gerbers (U5/U6)
- [ ] Pilot routing + Gerbers (120/120 placed, DRC 0)
- [ ] Flight Engineer PCB: last DRC items, route, Gerbers
- [ ] Observer PCB resync to the ISOW1412/Section H schematic
- [ ] ★ OBSERVER-EDGE-DRC — 9 hard copper-to-edge clearance violations (0.5 mm req.) in Observer.kicad_pcb after the 1a6fb8d5 outline reshape; move copper or change outline; KiCad Validation CI fails until fixed (GH #273)
- [x] remove Wi-Fi, sik, and loRa antennas from XO. Use filtered cho…
- [x] Re-evaluate space / restore Ethernet to XO
- [ ] Zigbee RF chain was never actually added to XO — PCB scope g…
- [ ] Generate Commo gerbers
- [ ] FCC Part 15 §15.235 pre-compliance checklist for Commo
- [ ] EMI isolation validation checklist
- [ ] Merge claude/cape-em-harsh-variants-9Yfr1 → master
- [ ] Design Faraday cages / boxes to protect all PCBs
- [ ] Specify / implement tightly twisted pair bonded shielded wiring…

### 1.3 — PCB Design: XCVR-49MHZ-1 (SUPERSEDED)
→ detail: `avionics/rev-s1/WBS.md` §1.3

- [x] Resolve DDS choice
- [x] Evaluate PA options
- [x] Confirm TCM3105 availability
- [x] 50 Ω trace impedance check
- [x] Update PROJECT_INDEX.md

### 1.4 — EMI Hardening Beyond the PCBs (500 W/m^2 environment)
→ detail: `avionics/emi-hardening/WBS.md` §1.4

- [x] PB2-I + Pilot Enclosure (retired 2026-12-27)
- [x] PB2-I + XO Enclosure (retired 2026-12-27)
- [x] Resolve total antenna count per stack against the PACE radio ta…
- [x] Antenna mounts
- [x] Feedlines
- [x] Chokes
- [x] Second 49 MHz antenna for Simon's Medbay
- [x] Ensure all transceivers have antenna placement and wiring fro…
- [ ] CAN FD
- [ ] RS-485
- [ ] MIL-STD-1553B
- [ ] Ethernet
- [ ] UART
- [ ] I2C
- [ ] BDSHOT/DSHOT (ESC telemetry)
- [ ] PWM
- [ ] Add FlightEngineer/battery boss pattern to middle_canonical_shell24.sca…
- [ ] Add ventral battery-swap hatch cut to middle_canonical_shell24.…
- [ ] Create flight_engineer_battery_tray.scad.
- [ ] Create flight_engineer_pdb_tray.scad.
- [x] Flight Engineer PCB KiCad files generated (Rev A, 2026-06-10):
- [x] Flight Engineer PCB — DRC run and gerbers generated (Rev A, 2026-06-10):
- [ ] Update REVN_BUILD_GUIDE_24IN.md Phase 1

### 1.5 — Documentation
→ detail: `docs/WBS.md` §1.5

- [x] 1.5.1 serenity-rev-p.jsx
- [x] 1.5.2 Pilot: rename + dual Ethernet PHY
- [x] 1.5.3 XO: rename + Ethernet PHY
- [x] 1.5.4 Pilot: add missing field connectors
- [x] 1.5.5 XO: add missing field connectors
- [ ] Update PHASED_BUILD_GUIDE.md
- [ ] 1.5.6 Rebuild Graphical Buiild Guide — incl. BG-SEQ-1..6 per-step install order, wiring and torque (graphical-build-guide/WBS.md)
- [ ] Sync bom_revO.json ↔ bom_revO.csv
- [ ] Rewrite build-guide Phase 2/3 steps for the Rev T mechanism (after D2)
- [x] Create bom_revQ.json + bom_revQ.csv
- [x] 1.5.7 Consolidate CLAUDE.md/AGENTS.md into one AGENTS.md
- [ ] 1.5.8 Dimensioned drawing package for print shops (issue #334): GA views, every printed part, every PCB — `docs/WBS.md` §1.8

### 1.6 — Rev Q: Repo-Wide Architecture Propagation
→ detail: `docs/WBS.md` §1.6

- [x] 1.6.1 Rev Q documentation propagation

### 1.7 — Rev R: Component Revision Synchronisation + s_ Prefix Removal
→ detail: `docs/WBS.md` §1.7

- [x] 1.7.1 Rev R propagation to all active files
- [x] 1.7.2 Component revision synchronisation
- [x] 1.7.3 Remove s_ prefix from all SCAD and STL filenames

### 1.8 — Names
→ detail: `avionics/WBS.md` §1.8

- [x] The ground control station is named "Skipper" aka "CAPT Reynold…
- [x] The Flight Control Avionics Cape is named "Pilot" - "I'm a leaf…
- [x] The Comms/Logging/Payload Cape is named "XO" - "Big Damn Heros…
- [x] The Power Distribution Board is named "Flight Engineer" - "Everything is…
- [x] The Cargo handling system is named "Observer" - "I was aiming for…
- [x] The forward avionics bay is named "Shepherd's room" (Bay A) - "…
- [x] The second avionics bay is named "Inara's shuttle" (Bay B) - "M…
- [x] The third avionics bay is named "River's room" (Bay D) - "Also,…
- [x] The aft avionics bay is named "Simon's medbay" (Bay D) - "What…

### 1.9 — Avionics Workload Balancing
→ detail: `avionics/WBS.md` §1.9

### 1.10 — Avionics close-out plan (2026-08-25-001), unit index
→ detail: `avionics/WBS.md` §1.10

- [ ] ★ U1 — Retire Pilot J_ESC/J_SERVO PWM headers → CAN-FD/RS-485 trunk
- [ ] U2 — Open-Secure-ESC tilt controller on the trunk (REF-ESC-001); J_FLEX gap is winch-only
- [ ] U3 — Open-Secure-ESC 50A/6S CAN-FD integration + governor rewrite
- [ ] U4 — OpenServoCore SG90 TTL+CMAC bus finalize (re-check maturity) (GH #298)
- [ ] U5 — Observer pitot-tube airspeed sensor; fix Pilot's stale claim
- [ ] U6 — Fleet host+message auth wiring for ESC/servo/SG90 endpoints
- [ ] ★ U7 — Per-board ERC/DRC/gerber closeout (6 boards)
- [ ] ★ U8 — Pilot tamper-mesh creepage fix (fab blocker) + Faraday/shielding
- [ ] U9 — REFERENCES.md + WBS/TODO + AGENTS.md closeout for U1–U8
- [ ] ★ BAYA-FWD-T1 BLOCKER: CN1 sustained TX peak vs thermal cap
- [ ] BAYA-FWD-T2 Confirm design ambient (104 °F assumed)
- [ ] BAYA-FWD-T3 Cite/bench-measure Bay A thermal inputs
- [ ] BAYA-FWD-T4 Bay A bow-inlet geometry (no fan) (S44)
- [ ] BAYA-FWD-B1 Cite CAN-FD/RS-485 stub limits
- [ ] BAYA-FWD-B2 Airspeed sensor footprint at pitot hose turn
- [ ] BAYA-FWD-B3 Re-check bus lengths with routed Bay A runs

---

## 2.0 — Procurement (Before Physical Build)

BOM tables (not checkbox tasks) — referenced, not duplicated here:
- §2.1 Filament and CF Stock → `airframe/TODO.md`
- §2.2 Structural Hardware → `airframe/TODO.md`
- §2.3 Propulsion System → `airframe/TODO.md`
- §2.4 Avionics (Phase 6, 4-node minimum viable) → `avionics/TODO.md`
- §2.5 Avionics (Phase 7, remaining 4 nodes + ToF arrays) → `avionics/TODO.md`
- §2.6 Cargo System → `airframe/TODO.md`

---

## 3.0 — Physical Build

### Phase0 — Print All Parts + CF Cuts
→ detail: `graphical-build-guide/WBS.md` §Phase0

- [x] Flight Envelope Document
- [x] Failsafe Threshold Document
- [x] Electrical Fault Margin Validation
- [ ] Install hardened-steel nozzle (CF-PETG abrades brass)
- [ ] Calibrate E-steps and Pressure Advance for each filament
- [ ] Dry all filament 6 h at 65°C before printing
- [ ] Nacelle bore caliper: 55.0–56.0 mm ID at Z=10 mm and Z=80 mm
- [ ] Stator fins visible in Z=53–95 mm gap (between the two EDF seat…
- [ ] Hub bore clear at stator: 16 mm ID minimum (motor leads)
- [ ] Sector gear ↔ pinion dry-mesh: 0.1–0.2 mm backlash
- [ ] Unison ring gear seats flush in the throat housing; the 8 flaps…
- [ ] 4mm CF pivot rod slides through pivot housing with MF104ZZ bear…
- [ ] All access panel lids flush ±0.2 mm in frames
- [ ] Keel dry-fits through all hull sections without force
- [ ] Rear neck shell scoop windows covered with removable 3mm PETG b…

### Phase1 — Hull Structure + All Future Provisions
→ detail: `graphical-build-guide/WBS.md` §Phase1

- [ ] Epoxy keel through all hull sections; cure 2h. Datum marks at 9…
- [ ] Bond ring frames at all 5 station notches; cure 1h.
- [ ] Bond access panel frames A–F into hull sections (5-min epoxy, 3…
- [ ] Install M2.5 nylon standoffs in bays A, B, C, D (floor 6mm + in…
- [ ] Bond wing spar pocket inserts at wing root stations, both sides.
- [ ] Bond tilt servo mount brackets at wing root bay interior (one p…
- [ ] Install M3 heat-set inserts ×4 at belly cargo hard-point locati…
- [ ] Install SMA bulkheads: belly port (SiK 915MHz, X≈260mm), belly…
- [ ] Install 49 MHz (Part 15 §15.235) forward wire post (dorsal, X≈1…
- [ ] temporary
- [ ] String 49MHz top wire (0.3mm SS wire or 22AWG enamelled Cu) fro…
- [ ] Install 12× VL53L5CX flush-mount PETG frames (6.5mm hull cutout…
- [ ] Feed 8× PTFE conduits nose-to-tail; thread pull strings through…
- [ ] Install EPS void formers (waxed 2×) in bays A–E; verify pull st…
- [ ] Full dry-fit: all 8 pull strings accessible, standoffs clear, v…
- [ ] Do NOT foam nacelle bays, pivot housing, or access panel bays.
- [ ] Remove EPS void formers; IPA wipe bay walls; verify foam not in…
- [ ] Bond cockpit cap (verify cockpit bay wires and GPS coax accessi…
- [ ] Hull rigid — no flex when held at nose and tail
- [ ] All 8 pull strings accessible at both ends
- [ ] All standoffs in place; screws start freely
- [ ] Foam not in nacelle mounting bay, pivot housing, or panel bays
- [ ] All 6 access panel lids flush ±0.2 mm; latches/magnets engage

### Phase2 — Nacelle Assembly
→ detail: `graphical-build-guide/WBS.md` §Phase2

- [ ] Test EDF rotation direction on bench before installation: port…
- [ ] Install EDF2 (aft/downstream) from nozzle end; seat at Z=5mm sh…
- [ ] Install EDF1 (fore/upstream) from intake end; seat at Z=76mm; v…
- [ ] ESC pair: route to fuselage bay via spar conduit (ESC heat must…
- [ ] Cure 2h before proceeding.
- [ ] Repeat for stbd nacelle (opposite rotation direction).
- [ ] Press nacelle_nozzle_ring.stl onto nozzle exit face; confirm fl…
- [ ] Install nozzle inner ring (rack, R=28mm) inside base ring.
- [ ] Press a 2mm×4mm follower pin (PIN-2X4) into each of the 8 flaps…
- [ ] Hinge the 8 flaps to the throat housing on 3mm×18mm tangential…
- [ ] Dry-test: manually rotate the unison ring — flaps sweep smoothl…
- [ ] Mount sector gear to tilt bracket (FIXED — does not rotate with…
- [ ] Mount drive pinion on nacelle outer shell at pivot axis; mesh w…
- [ ] Install bevel gear pair in nacelle body (nacelle-axis → longitu…
- [ ] Thread 2mm steel longitudinal shaft through nacelle wall channe…
- [ ] Mount crown pinion on shaft at nozzle end; mesh with Idler-In o…
- [ ] Mount idler gear on its bracket to the nozzle outer housing; me…
- [ ] Full sweep test (Rev R1, 2026-06-22):
- [ ] Confirm petal closed position matches nacelle hull profile at 0…
- [ ] Port nacelle EDF rotation: CCW from intake; stbd: CW from intake (owner 2026-12-14: as the stators are printed)
- [ ] Stator fins visible and clear in Z=53–73mm gap on each nacelle
- [ ] Nozzle iris opens/closes smoothly through full nacelle sweep
- [ ] Petal closed: hull-match at 0°; petal open: all 8 even at 90°

### Phase3 — Tilt Mechanism
→ detail: `graphical-build-guide/WBS.md` §Phase3

- [ ] Press MF104ZZ bearings into pivot housing bores (both ends); fl…
- [ ] Insert 4mm CF pivot rod through wing spar pocket + pivot housin…
- [ ] Slide nacelle pivot housing onto pivot rod; verify <0.5mm axial…
- [ ] Install tilt servos in fuselage servo mount bracket at wing roo…
- [ ] Connect pushrods (servo arm → pivot arm): servo 0° = nacelle 0°…
- [ ] Install CF-PETG hard stop blocks; bond at −5° stop and 140° sto…
- [ ] Servo calibration: set FC software travel limits at −5° and 140…
- [ ] Both nacelles rotate freely on bearings — no grinding, no wobble
- [ ] Hard stops engage at −5° and 140° (servo stalls, does not strip)
- [ ] Nozzle opens/closes correctly via gear linkage through sweep (f…
- [ ] Sector gear does NOT rotate with nacelle
- [ ] Both nacelles synchronise to within 2° at 0° and 90°

### Phase4 — Hull Foam Pour + Close-up
→ detail: `graphical-build-guide/WBS.md` §Phase4

- [ ] All PTFE conduits routed — pull strings accessible at both ends
- [ ] All bay standoffs installed
- [ ] Cargo hard points installed
- [ ] SMA bulkheads installed and dusted
- [ ] EPS void formers waxed (2 coats) and seated
- [ ] Nacelle bays and pivot housings masked OFF
- [ ] Servo mount brackets clear of foam path
- [ ] Mix X-30 per manufacturer (2:1 ratio by volume, 2-min pot life,…
- [ ] After full cure: remove EPS void formers; IPA wipe bay walls; v…
- [ ] Pull all 8 pull strings — verify still move freely.
- [ ] Install all 6 access panel lids; verify flush fit.

### Phase5 — Minimum Viable Flyer ★ FIRST FLIGHT
→ detail: `graphical-build-guide/flight-phases/WBS.md` §Phase5

- [ ] Mount XT90 PDB at keel sta 130mm; solder 14AWG main leads to ES…
- [ ] Install 2× 40A BLHeli32 ESCs in bay C (port + stbd nacelle fore…
- [x] (superseded 2026-11-16, TEDF-16) Phase 11 only: 50A ESC in Panel F
- [ ] Install 5V/5A BEC; verify 5.00V ±0.05V under 1A bench load.
- [ ] Pull motor phase leads through conduit to ESCs; solder (verify…
- [ ] CAN FD termination: 120Ω SOLDERED to CN1 TACCO at Shepherd's r…
- [ ] Mount CN1 XO on Shepherd's room (Bay A) floor standoffs (M2.5…
- [ ] Mount FC1 Pilot on inter-cape standoffs (M2.5 nylon 20mm) above…
- [ ] Flash OS to eMMC on CN1 and FC1 via USB-C before installation.
- [ ] CN1-LOG
- [ ] Seat the 49 MHz (Part 15 §15.235) sub-module on CN1 TACCO head…
- [ ] Connect CN1 radio pigtails: SiK 915MHz → belly port SMA; LoRa →…
- [ ] Route FC1 GPS U.FL coax through cockpit-roof PTFE sleeve (sta ~…
- [ ] Daisy-chain CAN FD: 120Ω (soldered) → CN1 → FC1 → exit Shepherd…
- [ ] Daisy-chain RS-485: CN1 → FC1 → exit toward Inara's shuttle (Ba…
- [ ] Connect MIL-STD-1553: FC1 = Bus Controller (primary); CN1 = RT…
- [ ] Cap Simon's medbay (Bay D) end of ETH-EA conduit (will connect…
- [ ] Mount CN2 XO on Inara's shuttle (Bay B) floor standoffs; inser…
- [ ] Flash OS to eMMC on CN2 and FC2 before installation.
- [ ] CN2-LOG
- [ ] Seat the 49 MHz (Part 15 §15.235) sub-module on CN2 XO J_XCVR…
- [ ] Route FC2 GPS coax through dorsal PTFE sleeve (sta ~130mm); mou…
- [ ] Continue CAN FD daisy-chain Shepherd's room→Inara's shuttle: CN…
- [ ] Continue RS-485 daisy-chain Shepherd's room (Bay A) → Inara's s…
- [ ] Connect ETH-AB (Shepherd's room → Inara's shuttle): FC1 Pilot ET…
- [ ] Cap River's room (Bay C) end of ETH-BD (will connect to CN3 in…
- [ ] Power taps: connect CN1, FC1, CN2, FC2 power leads from PWR con…
- [ ] Provision TPM 2.0 (SLB9672) on CN1, FC1, CN2, FC2 — unique key…
- [ ] Verify CPLD write-blocker on CN1 and CN2: echo test > /mnt/flig…
- [ ] Configure forensic log mount in /etc/fstab (noexec, nodev, nosu…
- [ ] Flash serenity-cn Phase 6 daemon to CN1 and CN2.
- [ ] Flash serenity-fc Phase 6 stub to FC1 and FC2.
- [ ] Enable CAN FD interfaces at 1 Mbps / 8 Mbps on all 4 nodes.
- [ ] Verify 4-node CAN FD heartbeat ring: candump can0 shows frames…
- [ ] Configure MAVLink routing (mavlink-router) on elected FC master…
- [ ] Install the 49 MHz (Part 15 §15.235) daemon on CN1 and CN2 (sel…
- [ ] ESC calibration (full throttle power-on → drop to zero).
- [ ] Motor spin test (5% throttle 2s): all 5 motors spin in correct…
- [ ] Tilt servo calibration: 0° = nacelle horizontal ±0.5°, 90° = vertical…
- [ ] 190mm from nose
- [ ] GPS lock: HDOP ≤1.5 on both FC nodes; positions agree within 2m.
- [ ] Radio checks: MAVLink heartbeat in QGC (SiK + LoRa backup); 49…
- [ ] Node failover: kill FC master power → standby assumes authority…
- [ ] Tethered thrust test: 60% throttle 10s → lift exceeds AUW; ESC…
- [ ] Nav lights: 6-position ICAO cycle (RED port, GREEN stbd, WHITE…
- [ ] Apply FAA registration number
- [ ] Pre-flight ABCD checklist (Airframe, Battery, Comms, Docs)
- [ ] Tethered hover 1m AGL × 3 successful passes before free flight…
- [ ] Free hover 1m AGL (stability, ±10° authority, altitude hold ±0.…
- [ ] Free hover 3m AGL (yaw 360° both directions)
- [ ] Nacelle transition: ≥8m AGL, gradual sweep 90°→0° — altitude ho…
- [ ] Forward flight circuit: one lap ≤10m AGL, transition back to ho…
- [ ] Verify flight log written to CN1-LOG and CN2-LOG
- [ ] Stable hover 1m AGL in ≤15° headwind
- [ ] Nacelle transition without altitude excursion >1.5m
- [ ] All 4 nacelle ESCs ≤70°C at full hover power
- [ ] MAVLink telemetry live to QGC during all segments
- [ ] All 4-node CAN FD heartbeats confirmed
- [ ] Node failover: standby assumes within 100ms of master power-kill
- [ ] Flight log on both CN μSDs; CPLD write-block verified

- [ ] Generate tail nozzle and RCS STLs; mesh-verify them
- [ ] Bench-test tail EDF; seat it; bond its retaining ring
- [ ] Route tail EDF motor leads to its ESC; install the ESC
- [ ] Bond the fixed tail nozzle flush to the hull
- [ ] Install 3 RCS nozzles and valves (owner 2026-11-18, `tools/rcs_jets.py`); calibrate; bench authority
- [ ] Move 49 MHz aft post to the tail nozzle; re-string wire
- [ ] Enable tail EDF ESC in FC firmware; build GW-RCS gateway
- [ ] RCS valves in the mixer as signed RCS_COMMAND frames
- [ ] Verify all 5 ESC heartbeats on CAN FD
- [ ] Tail EDF and RCS pass criteria met (seat, ESC, nozzle, valves, post)

### Phase6 — Full 8-Node Architecture + ToF Obstacle Avoidance
→ detail: `graphical-build-guide/flight-phases/WBS.md` §Phase6

- [ ] Remove temporary Phase 6 CAN FD 120Ω from FC2 Pilot in Inara's s…
- [ ] Mount CN3 XO on River's room (Bay C) floor standoffs; insert P…
- [ ] CN3-LOG
- [ ] Seat the 49 MHz (Part 15 §15.235) sub-module on CN3 XO J_XCVR…
- [ ] Route FC3 GPS coax through dorsal PTFE sleeve (sta ~275mm); mou…
- [ ] Continue CAN FD chain: Inara's shuttle (Bay B) FC2 → River's ro…
- [ ] Continue RS-485 chain Inara's shuttle (Bay B) → River's room (B…
- [ ] Connect ETH-BD (Inara's shuttle → River's room): FC2 Pilot ETH-1…
- [ ] Power tap River's room (Bay C); verify 5V ±0.05V.
- [ ] Mount CN4 XO on Simon's medbay (Bay D) standoffs; insert PB2-I…
- [ ] CN4-LOG
- [ ] Seat the 49 MHz (Part 15 §15.235) sub-module on CN4 header.
- [ ] Route FC4 GPS coax through dorsal PTFE sleeve (sta ~350mm); mou…
- [ ] 120Ω PERMANENT
- [ ] Connect ETH-DE (River's room → Simon's medbay): FC3 Pilot ETH-…
- [ ] Connect ETH-EA ring-close (Simon's medbay → Shepherd's room): F…
- [ ] Power tap Simon's medbay (Bay D); verify 5V ±0.05V.
- [ ] TPM 2.0 on CN3, FC3, CN4, FC4 — unique key material per node.
- [ ] CPLD write-blocker verification on CN3 and CN4.
- [ ] Verify RSTP ring: bridge vlan show; disconnect one ETH cable →…
- [ ] Verify full 8-node CAN FD ring: candump can0 shows frames 0x001…
- [ ] MIL-STD-1553 final config: FC1=BC, FC2=standby BC, FC3/FC4/CN1–…
- [ ] Install 6× VL53L5CX in Array B flush-mount frames; wire to TCA9…
- [ ] Install 6× VL53L5CX in Array A flush-mount frames; wire to TCA9…
- [ ] Apply 0.5mm PMMA disc over each sensor aperture with UV adhesiv…
- [ ] Configure OA fusion in firmware: halt at 1.0m obstacle clearanc…
- [ ] GPS clearance check for 49MHz wire post proximity: bench-verify…
- [ ] All 8 CAN FD heartbeats (0x001–0x008) confirmed
- [ ] Ethernet RSTP ring heals on single-link disconnect within 1s
- [ ] MIL-STD-1553: all 8 RTs respond within 9μs
- [ ] CN3 and CN4 log μSD write-block verified
- [ ] All 12 ToF sensors return valid range at ≤4m
- [ ] OA halt test: approach wall at 0.5m/s → stops at 1.0m clearance
- [ ] Array failure mode: either FC1 or FC3 loss → remaining array pr…
- [ ] 3-waypoint autonomous mission with GPS, altitude hold, RTL on s…

### Phase7 — Cargo System
→ detail: `graphical-build-guide/flight-phases/WBS.md` §Phase7

- [ ] Bond cargo gondola shell into belly void at 4× M3 hard points (…
- [x] (superseded 2026-11-16 by TEDF-10: the cargo doors are fused into the skin and the belly service panel with captive fasteners replaces them, plan 002 KD5 and R12) Install 3mm CF door hinge pins; attach clamshell door halves (s…
- [ ] Install STS3032 winch, clutch spool + ratchet on the belly panel; wind Dy…
- [x] (superseded 2026-11-16 by TEDF-10: the cargo doors are fused into the skin and the belly service panel with captive fasteners replaces them, plan 002 KD5 and R12; closed 2026-12-26, S8) Install SG90 door-actuator servo (spring-assist open, servo pul…
- [x] (superseded 2026-12-27 (owner): no release servo; the winch pays its line off the spool to release the load) Install SG90 payload-release servo on the cargo gateway
- [ ] Route control leads through PWR conduit belly tap to CN master…
- [ ] Seal gondola-hull perimeter with 3M foam gasket tape.
- [ ] Configure CN master GPIO: winch deploy/retract…
- [x] (superseded 2026-11-16 by TEDF-10: the cargo doors are fused into the skin and the belly service panel with captive fasteners replaces them, plan 002 KD5 and R12; closed 2026-12-26, S8) Door open/close × 10: no binding
- [ ] Winch deploy 1.5m: straight descent, line clear
- [ ] Winch retract: pawl seats, holds load with solenoid off
- [ ] 250g load test: winch deploy + retract × 5; latch holds
- [ ] Hover with 250g payload: altitude-hold degradation ≤10%
- [ ] Autonomous delivery: 3-waypoint mission, deploy at waypoint 2,…

### Phase8 — Finishing
→ detail: `graphical-build-guide/flight-phases/WBS.md` §Phase8

- [ ] Replace FAA N00000 placeholder in serenity/diagrams/decal_sheet…
- [ ] Print decal sheet on waterslide decal paper; seal with clear co…
- [ ] Apply decals per build_guide_26_markings.svg: Serenity l…
- [ ] Final airworthiness inspection: all fasteners, propulsion, elec…
- [ ] Documentation archive: build log (photos + test results), Cape-…
- [ ] FAA compliance final check: registration visible without moving…

### Phase9 — Performance Tuning and Flight Envelope Expansion
→ detail: `graphical-build-guide/flight-phases/WBS.md` §Phase9

- [ ] Thrust stand calibration
- [ ] PID governor tuning
- [ ] Nacelle transition tuning
- [ ] Endurance test
- [ ] Cross-wind hover
- [ ] Extended autonomous mission
- [ ] T/W measured ≥1.10 (nacelles only) on thrust stand
- [ ] Hover altitude hold ±0.15 m for 60 s
- [ ] Nacelle transition altitude excursion ≤0.5 m
- [ ] Endurance ≥8 min at hover (6S 4000mAh baseline)
- [ ] Logs on all 4 CN nodes; write-block verified

- [ ] Tail EDF in the forward-thrust schedule, not the hover mixer
- [ ] Forward-thrust test at 60% throttle; ESC temps <=70C

### Phase10 — Advanced Autonomy and Long-Range Operations
→ detail: `graphical-build-guide/flight-phases/WBS.md` §Phase10

- [ ] BVLOS communication validation
- [ ] Extended waypoint missions
- [ ] Payload delivery mission
- [ ] Simulated node failure during flight
- [ ] Emergency RTL validation
- [ ] Regulatory readiness review
- [ ] Mission continues on any single surviving radio link
- [ ] 10-waypoint autonomous mission completed without intervention
- [ ] Autonomous cargo delivery within 2 m of target
- [ ] Node failure: remaining FCs maintain flight ≥30 s
- [ ] RTL on link loss: lands within 3 m of takeoff point
- [ ] All regulatory documentation current and on file

### Phase11 — Aft EDF Integration (dissolved 2026-11-17)
→ detail: `deferred/WBS.md` §Phase11

> **2026-11-16:** the tail EDF, its speed controller and the RCS moved into the first build (TEDF-01..16, `airframe/fuselage-mid/WBS.md` §1.1.1.4.0). The items below are the pre-shift record; TEDF-01 closes or rewrites them.

- [x] (superseded 2026-11-16, TEDF-01) Scoop windows must be re-sized for the 55 mm EDF (reduced area).
- [x] (superseded 2026-11-16, TEDF-01) Remove temporary window covers from existing neck shell, or swa…
- [x] (superseded 2026-11-16, TEDF-01) Regenerate
- [x] (superseded 2026-11-16, TEDF-01) Regenerate
- [x] (superseded 2026-11-16, TEDF-01) Dry-fit neck_intake_frame.stl into the resized scoop windows; r…
- [x] (superseded 2026-11-16, TEDF-01) Verify aerodynamic orientation: intake lips face forward (−Y /…
- [x] (superseded 2026-11-16, TEDF-01) Apply structural epoxy to tongues + shoulder flanges; press fra…
- [x] (superseded 2026-11-16, TEDF-01) Fillet all gaps between flange and hull; cure 2h.
- [x] (superseded 2026-11-16, TEDF-01) Dry-fit aft_edf_plenum.stl; verify intake arm alignment and 55m…
- [x] (superseded 2026-11-16, TEDF-01) Bond plenum forward arms to intake frame exits; fillet joints;…
- [x] (superseded 2026-11-16, TEDF-01) Bond rcs_distribution_manifold.stl to the 4 plenum bleed taps;…
- [x] (superseded 2026-11-16, TEDF-01) Pressure-test: seal EDF face with tape; cover all but one scoop…
- [x] (superseded 2026-11-16, TEDF-01) Bench-test 55mm EDF (correct rotation, no vibration).
- [x] (superseded 2026-11-16, TEDF-01) Install EDF retaining ring at station ~430mm inside Panel F; bo…
- [x] (superseded 2026-11-16, TEDF-01) Seat EDF in plenum 55mm inlet; press forward to retaining lip;…
- [x] (superseded 2026-11-16, TEDF-01) Intake frame tongues fully seated in the resized scoop windows

### Phase12 — Cargo-bay Range-Extender Battery Module (PROMOTED 2026-10-26; now Phase 11 — anchor keeps its old ID)
→ detail: `deferred/WBS.md` §Phase12 (superseded)

- [x] Promoted to the active build (owner 2026-10-26): the split main pack needs the multi-input combiner. Now `docs/plans/2026-10-26-001-feat-split-battery-head-rail-plan.md` (cells, rail, optional third cell, head audit) and `docs/plans/2026-10-26-002-feat-fe-multi-battery-pdb-plan.md` (FE PDB, harnesses)

---

## 4.0 — Firmware and Software

### 4.1 — Completed
→ detail: `avionics/firmware/WBS.md` §4.1

- [x] Firmware directory structure (serenity/firmware/) *(done 2026-0…
- [x] KISS/AX.25 UART driver for XCVR-49MHZ-1 — serenity/firmware/cn/…
- [x] Si5351A I²C driver — serenity/firmware/cn/src/si5351.c/.h *(don…
- [x] AM6254 device tree overlays — Pilot and TACCO DTSs *(done 202…
- [x] serenity-cn Phase 6 daemon (XCVR KISS driver + argparse + SIGTE…
- [x] serenity-fc Phase 6 stub (signal handling, idle loop placeholde…

### 4.2 — FC Node (Pilot) - Phase 7 Firmware
→ detail: `avionics/firmware/WBS.md` §4.2

- [ ] EDF ESC PID governor
- [ ] Nacelle tilt servo command generation (RS-485/LibreServo v2, was PWM under DS3218MG — see REFERENCES.md "Servo Fleet Standardisation, 2026-08-02")
- [ ] IMU / barometer sensor fusion
- [ ] ToF sensor array management
- [ ] u-blox M10Q GNSS integration
- [ ] MIL-STD-1553B RT implementation
- [ ] TPM-bound attestation
- [x] governor_cal.py
- [x] governor_config.h

### 4.3 — CN Node (XO) - Phase 7 Firmware
→ detail: `avionics/firmware/WBS.md` §4.3

- [ ] CAN FD heartbeat and telemetry forwarding
- [ ] MIL-STD-1553B BC/RT tasks
- [ ] RS-485 inter-board messaging
- [ ] Ethernet RSTP ring management
- [ ] Signed-log write via CPLD write-blocker
- [ ] TPM-bound HMAC on all outbound AX.25 payloads
- [ ] Cargo control
- [ ] MAVLink routing configuration

### 4.4 — Both Nodes
→ detail: `avionics/firmware/WBS.md` §4.4

- [ ] Node role election protocol
- [ ] Autonomous navigation
- [ ] OA integration
- [ ] GPS cross-check
- [ ] Security message signing

### 4.5 — Ground Control (Skipper / "CAPT Reynolds")

#### 4.5.1 — Skipper Hardware Design
→ detail: `gcs/WBS.md` §4.5

- [ ] Decide Skipper ground radio loadout vs aircraft radio changes
- [ ] Create Skipper host computer specification
- [ ] Skipper field enclosure — print and fit-check
- [ ] Gimbal STL generation and mesh verification
- [ ] Gimbal servo wind-load torque check
- [ ] Procure Skipper comms node hardware:
- [ ] Procure antenna hardware
- [ ] Procure gimbal hardware:

#### 4.5.2 — Skipper Comms Node Setup (Phase Skipper-2)
→ detail: `gcs/WBS.md` §4.5

- [ ] Flash Debian Linux to Skipper PB2-I eMMC
- [ ] Apply TACCO device tree overlay for Skipper
- [ ] Provision TPM 2.0 (SLB9672) on Skipper's PB2-I
- [ ] Verify CPLD write-blocker on Skipper's log μSD
- [ ] Build and install Skipper PB2-I firmware:
- [ ] Install and configure mavlink-router on Skipper's PB2-I
- [ ] Enable all 5 radio interfaces on Skipper's PB2-I
- [ ] Configure Wi-Fi transmit power

#### 4.5.3 — Skipper Host PC Software Setup (Phase Skipper-3)
→ detail: `gcs/WBS.md` §4.5

- [ ] Install Debian Linux on GCS host PC
- [ ] Run installation scripts in order:
- [ ] Configure QGroundControl:
- [ ] Configure Wi-Fi Tx power on host PC
- [ ] Run tracking software tests:
- [ ] Implement gcs/skipper/firmware/pb2i/src/skipper_comms.c and skipper_com…

#### 4.5.4 — Tracking and Gimbal Integration (Phase Skipper-3)
→ detail: `gcs/WBS.md` §4.5

- [ ] Bench test gimbal hardware
- [ ] Gimbal calibration:
- [ ] Run telemetry_feed.py bench test
- [ ] Run tracker.py bench test
- [ ] Run gimbal_ctrl.py bench test
- [ ] End-to-end tracking test (outdoor):

#### 4.5.5 — Skipper Integration Testing (Phase Skipper-4)
→ detail: `gcs/WBS.md` §4.5

- [ ] Multi-link communication bench test:
- [ ] 915 MHz link margin test (open field, 1 km):
- [ ] Wi-Fi link margin test (open field, 200 m):
- [ ] 49 MHz (Part 15 §15.235) link test (1 km):
- [ ] Gimbal pointing accuracy test (outdoor, aircraft at 200–500 m):
- [ ] MAVLink authentication test:
- [ ] Node loss with Skipper active:

### 4.6 — Observer Node (Nose/Cargo Vision, ToF & Laser) — Firmware

#### 4.6.1 — TI AM62Ax Vision Pipeline Bring-Up
→ detail: `avionics/kicad/Observer/observer/WBS.md` §4.6.1

- [ ] MIPI CSI-2 camera sensor bring-up
- [ ] VPAC/ISP pipeline configuration
- [ ] H.264/H.265 hardware encoder pipeline
- [ ] Kernel/BSP integration
- [ ] Bench test:

#### 4.6.2 — TI MSPM0G3507 Control Firmware
→ detail: `avionics/kicad/Observer/observer/WBS.md` §4.6.2

- [ ] MCAN (CAN-FD) driver bring-up
- [ ] TFmini-S UART driver
- [ ] KSZ9477 Ethernet switch management driver
- [ ] Laser GPIO driver (both sites Class 2 — docs/OBSERVER_LASER_ANALYS…
- [ ] Laser strobe + crosshair-metrology routine (AM62A7 ISP):
- [ ] SPI driver to Infineon SLB9672 TPM
- [ ] Signed telemetry:

#### 4.6.3 — Integration Testing
→ detail: `avionics/kicad/Observer/observer/WBS.md` §4.6.3

- [ ] Bench test:
- [ ] Ring failure test:
- [ ] Laser safety interlock test (nose only):

---

## 5.0 — Regulatory Compliance

### 5.1 — FCC (external radio systems)
→ detail: `docs/WBS.md` §5.1

- [ ] XCVR-49MHZ-1/2 FCC Part 15 §15.235 compliance
- [x] SiK 915MHz
- [x] LoRa RFM95W 915MHz
- [x] Wi-Fi (WL1837MOD)
- [x] ZigBee 2.4GHz (if used)

### 5.2 — FAA (airworthiness and operations)
→ detail: `docs/WBS.md` §5.2

- [ ] Aircraft registration
- [ ] Remote Pilot Certificate
- [ ] Navigation lights compliance
- [ ] sUAS data plate
- [ ] Pre-flight area check
- [ ] Airspace waiver (if applicable)

### 5.3 — Industry Standards Compliance
→ detail: `docs/WBS.md` §5.3

- [ ] Structural validation
- [ ] IEEE/ISA/AUVSI best practices
- [ ] Tamper-evident logging

### 5.4 — Open Source Hardware Certification
→ detail: `docs/WBS.md` §0.9

- [ ] Submit OSHW self-certification — requires the human maintainer to act

---

## 6.0 — Version Control and Repository Maintenance

### 6.1 — Branch Reconciliation (2026-06-09)
→ detail: `docs/WBS.md` §6.1

- [x] claude/aft-edf-phase-11-CMM8b
- [x] claude/cape-em-harsh-variants-9Yfr1
- [x] claude/cargo-equipment-mounts-70I3i
- [x] claude/docs-scrub-revision-p-Y7pja
- [x] claude/kicad-silk-labels-HnUIe
- [x] claude/revision-q-avionics-archive-BXwZI
- [x] claude/revt-nacelle-simplified-3Ri7A
- [x] claude/todo-implementation-2LV2X
- [x] claude/todo-implementation-8bRee
- [x] claude/todo-implementation-AY2pY
- [x] claude/todo-implementation-by1W7
- [x] claude/wing-root-nacelle-mounts-5bSEA
- [ ] Delete stale feature branches

### 6.2 — STL Mesh Repair (2026-06-09)
→ detail: `docs/WBS.md` §6.2

- [x] Removed duplicate SEARCH_PATHS (airframe/stls/fuselage, nacelle…
- [x] Added per-body watertightness check: a mesh passes CI if mesh.i…
- [x] nacelle_nozzle_closed_asm.stl — repaired: 1704 → 1648 faces, wt…
- [x] nacelle_nozzle_petal.stl — repaired: 213 → 206 faces, wt=True
- [x] head_shell24_2mm_repaired.stl — repaired: 227428 → 226812 faces…
- [x] cargo_sect_shell24_2mm_repaired.stl — repaired: 368352 → 367506…
- [x] cargo_sect_shell24_2mm_repaired_largest.stl — repaired: 367514…
- [x] regenerated
- [x] feet_x_4_scaled24.stl — 4 feet (4 bodies, each wt=True)
- [x] rear_shell24_2mm_repaired.stl — 15 bodies, all wt=True
- [x] middle_shell24_2mm_repaired.stl — 10 bodies, all wt=True
- [x] dorsal_antenna_fin.stl — 3 bodies, all wt=True
    - **MESH FIX 2026-08-25** (surfaced by `airframe/freecad/assembly/
        SerenityAssembly.FCStd` failing to open cleanly — "mesh data
        structure has some defects"): re-measured, the published file
        actually carried 7 bodies — the 3 real ones this line recorded, plus
        4 degenerate zero-area single-triangle fragments not caught by a
        per-body watertight check (each fragment IS trivially "watertight"
        alone; the whole-file `trimesh.is_watertight` was False). Two of the
        3 real bodies also had inverted (negative-volume) winding. Fixed:
        dropped the 4 degenerate fragments, corrected winding
        (`trimesh.fix_normals`), unioned the 3 real bodies via `manifold3d`
        (same primitive as the sleeve fix above) — result is 1 body, 22
        faces (was 56 total across all 7), fully watertight, volume 2800 mm³
        matching the largest single real body exactly (the smaller box and
        the mast were both fully contained within its footprint — genuine
        duplicate/leftover fragments, not distinct features; visually
        re-verify this reads as the intended flat blade fin, not a
        mistakenly-collapsed multi-part design, before next print).
- [x] cargo_sect_shell24.stl — 190 bodies, all wt=True

### 6.3 — Rev S Checkpoint (2026-07-04)
→ detail: `docs/WBS.md` §6.3

### 6.4 — Rev T Checkpoint (2026-09-06)
→ detail: `docs/WBS.md` §6.4

### 6.5 — Rev U Checkpoint (2026-11-03)
→ detail: `docs/WBS.md` §6.5
- [x] PHASE-RENUMBER — rear-EDF Phase 11 dissolved; battery is Phase 11
- [ ] PHASE-RENUMBER-RESIDUAL — SCAD and generator comment labels
- [ ] REVU-RELABEL — stamp every component Rev U at the Rev U close

---

*"Love. You can learn all the math in the 
'verse, but you take a boat in the air that you don't love, she'll shake you
off just as sure as the turning of the worlds. Love keeps her in the air when
she oughta fall down, tells you she's hurtin' 'fore she keels. Makes her
a home." — Capt. Skipper Reynolds*
