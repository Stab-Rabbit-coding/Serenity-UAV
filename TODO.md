# Serenity UAV — TODO (Open Work Only)

**Author:** Steve Griffing, PE(CSE), CISSP-ISSEP, CPP  
**License:** CC BY-SA 4.0 — creativecommons.org/licenses/by-sa/4.0 (SPDX-License-Identifier: CC-BY-SA-4.0)
**Last updated:** 2026-12-26

> **This file lists only currently-open (unchecked) tasks — one line each,
> <=70 chars, no prose — for a fast "what's actually left" view.** Every
> item here also appears in [`WBS.md`](WBS.md), which is the full historical
> record (done + open, for project-progression tracking) and the index into
> each subsystem's own `WBS.md` for full task detail. When an item is
> completed: check it off in the subsystem `WBS.md` first, then delete the
> line here (it stays checked, in context, over in `WBS.md`).

---

### 0.8 — Tilt-Spar Material Allowables + Hall Encoder Verification
→ detail: `docs/WBS.md` §0.8

- [ ] Verify REF-STD-GEAR-001 (ISO 53:1998) to clause level before gear…
- [ ] Verify 4130 / 17-4 PH / 7075 allowables vs MMPDS/AMS (REF-MAT-*)
- [ ] Add 4130 corrosion-finish spec (zinc/cad plate) to BOM/build guide
- [ ] AK7455 off-axis bench-cal: 10–70 mT window, INL cal (pinout verified)
- [ ] ASTM D3039/D695 coupon: CF-PLATE-2MM bending allowable (thwarts FOS…
- [ ] ★ ASTM D3039/D695 certificate for the 20 x 16.3 CF spar tube (FOS 9.0)
- [ ] Measure procured 10 AWG silicone wire OD (5.5 mm bore chain is…
- [ ] LG-11 coupon — demoted at wing root (flange FOS 29.2)
- [ ] ★ Aero revalidation of the re-lofted wing (S1223/t17.7–t26.7
- [ ] LG-PIN-SHEAR: verify 0.6 x Su pin shear for A2 pins (REF-MAT-005)
- [ ] ★ ENDURANCE-TGT — CAUTION: derived mission endurance target 318 s…
- [ ] MASS-DIET-2SORTIE — requirements in docs/plans/2026-10-26-003-feat-ma…
- [ ] EDF-64-REDLINE: define a 64 mm QF2822 RPM redline in…
- [ ] CELL-ORIGIN: Tattu cells retained (owner 2026-10-26) with PRC-origin…
- [ ] Record Analog Devices domicile/control for LTC4359 (AGENTS.md §5)

#### 0.8.1 — Wing attach interface (Rev S1g), open requirements
→ detail: `docs/WING_ATTACH_INTERFACE.md` §5; `airframe/fuselage-mid/WBS.md` §1.1.1.5

- [ ] WA-R3/R17 — split-collar pinch clamp is not yet a part (BLOCKS wing…
- [ ] ★ BRK-4 — brake solenoid part selection (Ø12×24 pull, 3 N, 6 V)
- [ ] BRK-4a — record the solenoid hold-in / dropout voltage (controller…
- [ ] BRK-5 — bench: pin-engaged hold, release under load, drift ≤ 0.63°…
- [ ] BRK-7 — SAE pin: convert PIN-2X22 (Ø2 x 22 mm brake pin
- [ ] BRK-6 — bench: engage into motion at max slew (MCU-reset case)
- [ ] TILT-CTL-07 — owner to confirm the adopted rate ≥ 120 °/s, ≥ 4 Hz at…
- [ ] TILT-CTL-09 — brake-release authorization + asymmetric MAC fail…
- [ ] TILT-CTL-02a — trip response executor and its independence from the…
- [ ] ENC-DAUGHTER — AEAT-8800-Q24 sensor daughter for the brake-guide…
- [ ] ★ MA-1 — printed masses are now MEASURED in the ledger
- [ ] ★ CG-SIZING — gear sizing used Y_CG 111.5 (nacelle-LOCAL pivot) and…
- [ ] ★ HOVER-TRIM — CG Y +39.2 is 18.2 mm aft of the tilt-pivot thrust…
- [ ] ★ LEDGER-GAPS — no BOM rows for: Observer, 2 × CAN-PERIPH-GW-1, node…
- [ ] ★ LEDGER-STATUS — owner confirm: PRINT-PYLON excluded (no Rev T…
- [ ] ★ NAC-64-BAYB-SHROUD — DECIDED A1: build the OD-3 four-bay 70 A layout
- [ ] NAC-64-LEAD-AZ — DECIDED B1: enforce the X-mirror rule on ESC features
- [ ] NAC-64-SERVO-HOLD — servo cannot hold the closed nozzle (load study)
- [ ] NAC-64-NOZ-ROOT — DECIDED F1: hinge at the canonical petal root…
- [ ] NAC-64-SERVO-F1B — F1 bellcrank drive designed (PASS)
- [ ] NAC-64-NOZ-ROOT-ESC — F1 x A1: 70 A ESC short 14.3 / 25.7 mm; owner
- [ ] NAC-64-SERVO-RAIL — 6 V rail all-stall 5.53 A > 5 A BEC continuous
- [ ] NAC-64-SERVO-PAIR — servo power pair missing from spar-bore census
- [ ] LG-CLR-TOOL-64 — port landing_gear_ground_clearance.py to 64 mm
- [ ] NAC-64-SPECK — zero-volume sliver in the stbd pod cavity
- [ ] ★ DATUM-R2 — one aircraft datum (centreline, nose tip, static ground…
- [ ] ★ WEIGHT-13LB — owner target 13.0 lbm heaviest config (2026-10-19)
- [ ] ★ BATT-01 — listing VERIFIED 2026-10-26 (motionrc.com/eu
- [ ] ★ BATT-02 — BLOCKED 2026-10-26 (owner): the verified Admiral Pro…
- [ ] ★ SPLIT-BATT — execute `docs/plans/2026-10-26-001-feat-split-battery…
- [ ] ★ FE-MULTIBATT — execute `docs/plans/2026-10-26-002-feat-fe-multi-bat…
- [ ] ★ PWR-CONN-01 — WARNING: battery/FE PDB path is specified XT60 at…
- [ ] FE-CAN-05 — EMC pass to confirm the 0.5 mm FE can (low-frequency…
- [ ] REF-NCEES-009 version — confirm FE Reference Handbook version and…
- [ ] ★ ASM-EXPORT-01 — `tools/export_assembly_meshes.py` double-applies…
- [ ] ★ BOM-SYNC — `bom_revS.json` vs `.csv` parity
- [ ] W1..W8 — ranked weight-reduction targets (W2 BOM reconciliation…
- [ ] TILT-CTL-02..06 — tilt control loop open items (TILT_DRIVE_CONTROL_SP…
- [ ] WA-R7..R12 — nacelle side: bore D20, ring gear, magnet, disconnect…
- [ ] WA-R13 — avionics: confirm zero-cal covers the drive-shaft/pinion…
- [ ] Spar stub / trunnion packaging — 13.5 mm stub, 2×6704ZZ, magnet 2.0…

#### 0.10.1 Systems
→ detail: docs/WBS.md §0.10.1

- [ ] Verify and update airframe specifications vs as built for each…
- [ ] Verify avionics specifications vs as- built.
- [ ] Verify and update all assessment and engineering documents.
- [ ] Verify and update all software, firmware, and scripts, along with…

#### 0.10.2 Documentation
→ detail: docs/WBS.md §0.10.2

- [ ] Verify and update the system specification files and BOM.
- [ ] Verify and update the WBS and TODO files.
- [ ] Renumber wings-nacelles WBS §1.1.4/§1.1.5 (collide with root…
- [ ] Wire gen_todo_from_wbs.py --check into pre-commit/CI beside the…
- [ ] Rewrite docs/AVIONICS_PB2_REDESIGN.md as a Rev T overview, then…

#### 0.10.3 Operator's Manual
→ detail: docs/WBS.md §0.10.3

- [ ] Owner (PE) review of Operator's Manual v0.1
- [ ] Cite QMx sheets 11/12 + Firefly plate as fan art in REFERENCES.md
- [ ] Fill Operator's Manual flight-test values from Phase 5/9 data (OM-5)
- [ ] Reconcile manual with first-flight gates D1-D5 and blockers (OM-6)
- [ ] Render Operator's Manual to PDF (no pandoc/weasyprint on this system)
- [ ] Add Operator's Manual to REFERENCES.md "Used in" and PROJECT_INDEX
- [ ] Catalogue extra Part 107 sections the manual needs (cert, preflight…

### 0.11 — Upstream KiCad Defect: `sch erc` SIGSEGV on unresolvable `lib_id`
→ detail: `avionics/kicad/Pilot/KICAD_CLI_ERC_SEGFAULT_BUG.md`

- [ ] Install `gdb` + `systemd-coredump` (+ dbgsym if available)
- [ ] Capture backtrace of the crash (command in submission pack §2)
- [ ] Re-test on newest reachable KiCad — if already fixed, do NOT file
- [ ] Search KiCad GitLab for a duplicate before filing
- [ ] File at gitlab.com/kicad/code/kicad/-/issues, attach repro zip

### 0.14 — Thermal Tool Reference Verification (2026-11-17, TEDF-01)
→ detail: `REFERENCES.md` REF-HT-001, REF-MAT-009; `tools/node_thermal_forced_air.py`

- [ ] REF-HT-001 edition and sections — read the heat-transfer text
- [ ] Brass thermal conductivity — the 70 Btu/(hr ft F) (121.2 W/m-K)…
- [ ] RCS jets (TEDF-05, owner/G1): ventral azimuth DECIDED 2026-11-18…
- [ ] GW-RCS servo path (issue #318 review; owner decision 2026-12-05)
- [ ] [CAUTION] RCS valves are not specified (found 2026-11-19, owner flag
- [ ] Tail EDF de-swirl (owner direction 2026-11-18
- [ ] EDF first critical speed (TEDF-05, also the nacelle units)
- [ ] Nacelle rotor retention (found 2026-11-18)
- [ ] CG shortfall: with the ledger gaps closed, the plan's own forward…
- [ ] Hull mass basis: `head_cargo_shell24_2mm_merged_hatch.stl` (named in…
- [ ] Three tests fail on main before and after TEDF-01 and are NOT…
- [ ] TEDF-03 step 8 — recalibrate `tools/tail_edf_flow.py` to the owner's…
- [ ] [CAUTION] Flight Engineer Rev R power path is below today's loads…
- [ ] Flight Engineer box does not fit the cargo duct (TEDF-06…
- [ ] Cargo duct free area (TEDF-06 finding for TEDF-03)
- [ ] Cargo Observer service access (TEDF-06, R12)
- [ ] Wing-spar bore at the pivot (TEDF-06, R25)
- [ ] Critical-speed method source (TEDF-05 code review #6, 2026-11-18)
- [ ] Momentum-theory / actuator-disc source for `tools/tail_edf_flow.py`…
- [ ] TEDF-04 — price the plan's forward and aft moves (Flight Engineer…
- [ ] Delta ASB02505SHA-AY6B datasheet [REF-FAN-001, never catalogued]

### 0.13 — Joint-Torque Standards Section Verification (2026-11-02)
→ detail: `REFERENCES.md` REF-FAA-005, REF-NASA-004, REF-STD-BOLT-001, REF-STD-BOLT-002; plan `docs/plans/2026-11-02-001-feat-build-guide-joint-torque-and-sequence-plan.md`

- [ ] Verify AC 43.13-1B [REF-FAA-005] torque chapter/paragraph against…
- [ ] Verify NASA-STD-5020B [REF-NASA-004] TFSR numbers for preload and…
- [ ] Obtain ISO 898-1:2013 [REF-STD-BOLT-001]; record property-class…
- [ ] Obtain VDI 2230-1:2015 [REF-STD-BOLT-002]; record preload/embedding…
- [ ] Send 3D-printing provider the Z-axis tensile and insert pull-out…

### 0.12 — Aft-Section SLS Sizing References (2026-10-31)
→ detail: `docs/AFT_SKIN_THINNING_STUDY.md`, `REFERENCES.md` Open Standards Verification Items

- [ ] Confirm the NASA SP-8007 [REF-NASA-002] bending-knockdown section…
- [ ] Confirm the Isogrid Design Handbook [REF-NASA-003] smear against…
- [ ] Confirm the Roark [REF-STR-001] edition, table and case for the…
- [ ] Validate an official 3D Systems URL for DuraForm PA12 Black…
- [ ] Obtain PA CF build-axis (Z) tensile and flexural data (coupon or…
- [ ] Owner sets the handling design load (now 20 lbf on a 5 mm radius…
- [ ] Verify Brazier 1927 [REF-STR-002] DOI/pages and the Roark ring-crush…
- [ ] Skid bench acceptance: tip stiffness ≥ 1,207 lbf/in per skid (SKID…
- [ ] Add I_roll to `tools/auw_ledger.py`; re-run the single-skid strike…

### 0.13 — Airframe FDM CF-PETG → SLS Migration, bow to stern (2026-11-01)
→ detail: `docs/SLS_MIGRATION.md`, `tools/sls_dfm_audit.py`, `tools/sls_materials.py`, [REF-MFG-001]

- [ ] Locate an official 3dsystems.com URL for the SLS Design Guide…
- [ ] Feather-edge review, part by part (thicken, truncate or accept)
- [ ] Re-point the remaining CF-PETG margin tools (list in…
- [ ] Owner + 3D Systems: agree orientation and machine per part (SLS 380…
- [ ] Owner + 3D Systems: forward hull section (head+cargo, one piece) on…
- [ ] Re-run the aft-dependent tools on the merged aft section…
- [ ] Re-home the two cargo node saddles (`PRINT-NODE-SADDLE`)
- [ ] Retire / regenerate void formers `void_former_cargo_{collar_rim,batt_…
- [ ] Add BOM rows for the merged forward/aft hull sections and the twin…
- [ ] Stator-vane and spider-arm root fillets [REF-MFG-001 p
- [ ] Ask 3D Systems: bead-blast reach into blind heat-set boss holes, or…
- [ ] ESC cover rebate fit 0.25 → 0.3 mm per side at the next 64 mm…
- [ ] Update BOM (`bom_revT.csv` + `.json`) and `tools/auw_ledger.py` for…
- [ ] Run the twin pack gate/catch statics on PA CF (`docs/BATTERY_TRIM_END…
- [ ] Cargo door knuckles: print bores undersize, line-ream shell + door…
- [ ] Order cargo doors in the same 3D Systems build as the cargo shell…
- [ ] Verify the 15 confidence-V orientations (frame / load path) before…
- [ ] Ask 3D Systems for DuraForm PA CF X/Y/Z (recoater-direction)…
- [ ] Owner: confirm FDM-only features to strip (4×0.6 mm perimeter wall…
- [ ] Re-export the 64 mm nacelles and wing-root flanges watertight (audit…
- [ ] Re-run `tools/sls_auw_reconcile.py` after the above and update the…
- [ ] Lever rib over the CF frame (Y 572–620) + forward 2×M3 tie
- [ ] Skid-tip-to-hull measure-and-shim step at assembly, or owner accepts…

### 0.16 — Airframe SLS → FDM Reversion (owner 2026-12-19, issue #335; OD-26)
→ detail: `docs/plans/2026-12-19-001-feat-fdm-reversion-plan.md`. Supersedes §0.13 as the flight-article print process; §0.13 stays as history.

- [ ] OD-27a (owner): FDM printer envelope
- [ ] FDM-U1-COUPON X/Y/Z tensile and flexural coupons (ISO 527 / ISO 178…
- [ ] FDM-U2 FDM wall and perimeter rule replacing OD-25…
- [ ] FDM-U3 FDM DFM and orientation audit (bed fit, overhang and support…
- [ ] FDM-U4 (ON HOLD for OD-27a, owner 2026-12-19) Split the forward hull…
- [ ] FDM-U5 Re-base BOM printed masses and the AUW ledger on the FDM…
- [ ] FDM-U6 Re-run every margin tool on the FDM allowables
- [ ] FDM-U7 Retire SLS-only rules and geometry (powder-escape holes kept…

### 0.15 — Mass Reduction (STANDING REQUIREMENT, always open; owner 2026-12-14)

- [ ] MASS-02 — mass reduction for future sessions (opened 2026-12-14…

#### 1.1.0 — Hull-Frame Coordinate Standardisation (R1)
→ detail: `airframe/WBS.md` §1.1.0

- [ ] Hull-frame placements for VERIFY parts

#### 1.1.1 — Fuselage
→ detail: `airframe/fuselage-joints/WBS.md` §1.1.1 (1/3)

- [ ] User FreeCAD fine-tune (fractional mm):
- [ ] PMMA window spec finalised
- [ ] Procure PMMA discs
- [ ] Add standards REF-IDs to bow_sensor_pod.scad firmware integrati…
- [ ] Middle section inner neck — Phase 5-10 print guidance
- [ ] Deprecate SCAD fuselage shell files

#### 1.1.1 — Fuselage (continued)
→ detail: `airframe/fuselage-mid/WBS.md` §1.1.1 (3/3)

- [ ] ★ CARGO-03c coupon gates tenon vs second spar (15 MPa)
- [ ] head_shell24.stl
- [ ] cargo_sect_shell24.stl
- [ ] cargo_sect_shell24.scad — shuttle exterior fairing profiles on…
- [ ] Update REVN_BUILD_GUIDE_24IN.md bay layout table
- [ ] Regenerate cargo_sect_shell24.stl
- [ ] Add DRV8833-tray boss locations to cargo_sect_shell24.scad
- [ ] ★ Bench-verify SPT5425LV stall current + pin-removal procedure…
- [ ] RS-485 gateway integration for LibreServo v2 bus (J_FLEX has no…
- [ ] ★ WINCH-PKG-01 — Rev C1 stack doesn't fit the hull: owner pick
- [ ] ★ Winch containment: 5 positive fixes (spool = projectile)
- [ ] Verify Part 107 dropped-object section number
- [ ] Containment checks on assembly + pre-flight cards
- [ ] ★ Shed threshold vs maneuver envelope (2.0g = 0.98x)
- [ ] Calibrate T_slip 0.060 N·m at the spool hub collar
- [ ] Set servo torque ceiling below T_slip (wear protection)
- [ ] Servo mode: continuous rotation by construction (pin removed)
- [ ] Mark winch spool a consumable (wear item + spare)
- [ ] AK7455 spool encoder on gateway J_ENC (spec §3.7.3)
- [ ] Implement the six Rev S winch STLs
- [ ] Winch pedestal M3 boss stations in cargo_sect_shell24.scad
- [ ] RS-485 differential bus wiring for LibreServo v2 (was
- [ ] Catch solenoid drive (AO3400 + pull-down + SS34)
- [ ] Bench-calibrate ratchet slip to 8.0 N ± 1.0 N
- [ ] Line-shed test (inboard end must NOT be anchored)
- [ ] Winch state machine firmware (Simon + gateway)
- [ ] Re-run winch mass/CG once SPT5425LV+LibreServo v2 mass is…
- [ ] Slicer verification
- [ ] Flight Engineer's room — PDB mounting in inner neck
- [ ] CF skid rod channels
- [ ] Simon bay — define avionics bay in the MIDDLE section (moved he…
- [ ] Flight Engineer room — PDB + battery bay, middle VENTRAL (2026-06-13).
- [ ] Avionics-bay interior name marks (DEFERRED, 2026-06-13).
- [ ] Mount ant-collision strobe on belly of middle section in accord…
- [ ] Mount ant-collision steady white tail light on upper pod of rea…
- [ ] BAYA-FWD-05 Verify hatch seams vs full-res QMx Sheet Six
- [ ] BAYA-FWD-06 Bay A retention statics (cite allowables)
- [ ] BAYA-FWD-07 Select M2.5 heat-set insert (datasheet bore)
- [ ] BAYA-FWD-08 Mass ledger + CG for Bay A mounts/hatch
- [ ] BAYA-FWD-09 Assembly/build guide: hatch hull + new parts
- [ ] BAYA-FWD-10 Hatch seal + cover PGND bond decision
- [ ] BAYA-FWD-11 Place TACCO antennas; cut MMCX coax to length
- [ ] HULL-LEAK-04 Belly service hatch gasket (was the cargo door seam
- [ ] LG-AFT-BOLT-01 Aft-port gear bolt driver access vs wing
- [ ] HULL-FUSE-02 Fuse other bonded mounts into one-piece print
- [ ] TEDF-02 Tail EDF: thermal model refresh (S45) (GH #292)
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

- [ ] ASTM D3039/D695 coupon test for the CF-PLATE-2MM bending allowable…
- [ ] SPAR-02 — bulkhead servo mounts
- [ ] Re-render and re-bake both wings (Rev S1b OML change)

#### 1.1.3 — Nacelles
→ detail: `airframe/wings-nacelles/WBS.md` §1.1.3

- [ ] [OPEN — VERIFY] Mass/CG impact of the shingle
- [ ] [OPEN — VERIFY] Seal-flap aerodynamic step
- [ ] [OPEN — NO-GO, was VERIFY] Spatial RSSR linkage synthesis
- [ ] [OPEN — IMPLEMENT] Adopted nozzle drive
- [ ] Re-hub `spar_crank()` onto the pinion
- [ ] [BLOCKED — needs an owner decision, do NOT assume resolved] The KTD3…
- [ ] [OPEN — parked, do NOT print] `nacelle_nozzle_sync_gears.scad`
- [ ] Pushrod clearance/interference check
- [ ] [OPEN — ACCEPTED RESIDUAL, not fixable by boss sizing] Hinge bosses…
- [ ] Spar-crank placement in serenity_assembly.py is first-pass (Y=0…
- [ ] User WIP `gear_option_compare.scad` / `gear_shell_compare.scad`…
- [ ] [OPEN — DESIGN] Nozzle drive protrudes ~10 mm past the nacelle OD…
- [ ] [OPEN — FLIGHT SAFETY, LG-HOVER-01] Hover ground clearance is still…
- [ ] [OPEN — VERIFY] `serenity_assembly.py` still places the deleted parts
- [ ] [OPEN — PRINT-BLOCKING] `MOTOR_BOLT_R` is still 10.0 mm and still…
- [ ] [OPEN — NEW, and it is a safety item] The bay is now an unfiltered…
- [ ] [OPEN — the flow, not the geometry] Bay velocity is not verified
- [ ] 50 A sustained is not survivable on any path evaluated
- [ ] Window structural allowance
- [ ] [OPEN — cross-subsystem, rescoped 2026-07-26] `Pilot.md` §13 /…
- [ ] AK7455 off-axis bench validation
- [ ] SPAR-20-9 (U9) — Mass/CG/T-W re-derive (spar 96.2 → 67.5 g/pair, but…
- [ ] NAC-MOULD-01 — nacelle mould-line conformance + nozzle shortening
- [ ] EDF-DATA-01 — datasheet or measured source for every EDF figure
- [ ] NAC-64-SERVO-01 — radial 64 mm tandem-EDF nacelle + servo nozzle
- [ ] NAC-64-ASM-04 — assembly-check coverage gaps
- [ ] SPAR-20-TSCALE — `s1223_section()` carries a note that `t_scale` was…
- [ ] SPAR-20-ALLOW — No verified CF tube flexural allowable exists in…
- [ ] SPAR-25-6 (U6) — Integration, load check, mass/CG, BOM, and the…

#### 1.1.4 — Landing Gear
→ detail: `airframe/landing-gear/WBS.md` §1.1.4

- [ ] LG-15 Procure both wire grades/tempers; coupon test
- [ ] LG-16 Confirm ductile wire temper survives jig-forming
- [ ] LG-13 Define wire-end retention detail at bay bosses
- [ ] LG-02 Bay mounting integration: backing plates, flank conform…
- [ ] ★ LG-LOADPATH-A1B — Option A balanced couple, form A1b (owner…
- [ ] Add top-face socket to canonical foot
- [ ] Assess foot grip on concrete/asphalt
- [ ] LG-06 Elastic bench check: quarter-AUW fixture, 1.5 ft drop
- [ ] LG-07 Confirm avionics enclosure shock rating
- [ ] LG-11 Coupon-test CF-PETG
- [ ] LG-14 Instrumented drop test (load cell + high-speed video) at…
- [ ] Reconcile the remaining-parts list
- [ ] Combine all airframe STLs
- [ ] Exploded view SVG — printed parts only
- [ ] Exploded view SVG — full build
- [ ] LG-18 Mass-reduction pass (leg frame / bay / thigh)
- [ ] LG-19 Styling refinement pass vs REF-CAD-002 (cosmetic)
- [ ] Render overview SVGs using FreeCAD TechDraw

#### 1.1.5 — Non-Printable Component Placeholders
→ detail: `airframe/WBS.md` §1.1.5

- [ ] Rear skid reinforcement — SCAD update (TWO files)
- [ ] Run FreeCAD catalog
- [ ] Hull-frame placement pass
- [ ] Add Phase-11 (deferred) items to catalog
- [ ] Mesh watertightness audit
- [ ] FAR-FT-PANEL PCB design
- [ ] Link placeholders to BOM entries

### 1.2b — PCB Redesigns: Commo Rev S1 / XO Rev S1 / Flight Engineer Rev S1
→ detail: `avionics/rev-s1/WBS.md` §1.2b

- [ ] Commo Rev S1 — add LoRa, replace JST with P1+P2 socket rails
- [ ] XO (Cape-B-2) Rev S1 — remove LoRa, add P1+P2 passthrough rails
- [ ] Flight Engineer Rev S1 — remove 6 V BEC, add 5 V servo output

### 1.2c — PCB Design: Observer (Nose/Cargo-Bay Vision, ToF & Laser)
→ detail: `avionics/kicad/Observer/observer/WBS.md` §1.2c

- [ ] Final component placement (user-reserved) + impedance-controlle…
- [ ] Generate production-ready Gerber files to avionics/kicad/Observer/…
- [ ] Flag stale laser bore dimensions:
- [ ] Add cargo_tof_cut() and cargo_laser_cut() cutter modules
- [ ] Local sensor harness (both sites):
- [ ] External ring harness — nose:
- [ ] External ring harness — cargo:
- [ ] Flight Engineer second 5 V rail — cross-tied, mutually fault-tolerant…
- [ ] Observer 5 V harness:
- [ ] Laser — unify to a single 520 nm green source, Class 2 both sit…
- [ ] Both Class 2 caps must be hardware-enforced
- [ ] Nose camera strobe + frame-difference detection
- [ ] Do not source

### 1.2d — Trust-Module MCU/TPM Retarget (MSPM0G351x-Q1 + SLB 9672)
→ detail: `avionics/WBS.md` §1.9.3

- [ ] ★ Re-route the gateway MCU area (48 → 32 pads; every trace dangling)
- [ ] Confirm MSPM0G351x-Q1 errata + TRM applicability (REF-SENSOR-018)
- [ ] Update firmware pinmux constants (CAN0 PF12, SPI1_CS2, UART1 PA8/9)
- [ ] Add MCU support parts per SLAAE76E Table 1-1 (10 µF, NRST 47k+10n)
- [ ] Add pull-up on the gateway PA0/PA1 FLEX UART (open-drain, 5 V-tol)
- [ ] Pull PA18 (BSL invoke) down on the gateway and Observer
- [ ] Add thermal vias under the MCU exposed pad (U1_2, Observer U3)
- [ ] Resolve FlightEngineer ground-net naming (CM2_OUT_N on 108 nodes)
- [ ] Clean up FlightEngineer's ~30 dangling no-connect flags
- [ ] Close the Observer sch↔pcb parity gap (RS485_DE/TX/RX on U3) (GH…
- [ ] Place gateway lanes 3 and 4 (U1_3/U1_4, U2_3/U2_4 not on the PCB)
- [ ] Decide whether Commo, Pilot, XO follow to the SLB 9672

### 1.2a — PCB Design: Pilot, XO, and Commo (EMI-Hardened Variants)
→ detail: `avionics/WBS.md` §1.2a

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
- [ ] TACCO area recovery, mLRS bare-chip radio, fab-ready layout…
- [ ] TACCO Wi-Fi host: USB module on USB1 — part selection open (fab…
- [ ] Pilot: re-derive PB2 header map and DP83825I table the same way
- [ ] TACCO routing: freerouting, GND pours, DRC 0, Gerbers (U5/U6)
- [ ] Pilot routing + Gerbers (120/120 placed, DRC 0)
- [ ] Flight Engineer PCB: last DRC items, route, Gerbers
- [ ] Observer PCB resync to the ISOW1412/Section H schematic
- [ ] ★ OBSERVER-EDGE-DRC — 9 hard copper-to-edge clearance violations…
- [ ] Zigbee RF chain was never actually added to XO — PCB scope g…
- [ ] Generate Commo gerbers
- [ ] FCC Part 15 §15.235 pre-compliance checklist for Commo
- [ ] EMI isolation validation checklist
- [ ] Merge claude/cape-em-harsh-variants-9Yfr1 → master
- [ ] Design Faraday cages / boxes to protect all PCBs
- [ ] Specify / implement tightly twisted pair bonded shielded wiring…

### 1.4 — EMI Hardening Beyond the PCBs (500 W/m^2 environment)
→ detail: `avionics/emi-hardening/WBS.md` §1.4

- [ ] PB2-I + Pilot Enclosure
- [ ] PB2-I + XO Enclosure
- [ ] CAN FD
- [ ] RS-485
- [ ] MIL-STD-1553B
- [ ] Ethernet
- [ ] UART
- [ ] I2C
- [ ] BDSHOT/DSHOT (ESC telemetry)
- [ ] PWM
- [ ] Add FlightEngineer/battery boss pattern to middle_canonical_shell24.s…
- [ ] Add ventral battery-swap hatch cut to middle_canonical_shell24.…
- [ ] Create flight_engineer_battery_tray.scad.
- [ ] Create flight_engineer_pdb_tray.scad.
- [ ] Update REVN_BUILD_GUIDE_24IN.md Phase 1

### 1.5 — Documentation
→ detail: `docs/WBS.md` §1.5

- [ ] Update PHASED_BUILD_GUIDE.md
- [ ] 1.5.6 Rebuild Graphical Buiild Guide — incl
- [ ] Sync bom_revO.json ↔ bom_revO.csv
- [ ] Rewrite build-guide Phase 2/3 steps for the Rev T mechanism (after D2)
- [ ] 1.5.8 Dimensioned drawing package for print shops (issue #334)

### 1.10 — Avionics close-out plan (2026-08-25-001), unit index
→ detail: `avionics/WBS.md` §1.10

- [ ] ★ U1 — Retire Pilot J_ESC/J_SERVO PWM headers → CAN-FD/RS-485 trunk
- [ ] U2 — Open-Secure-ESC tilt controller on the trunk (REF-ESC-001)
- [ ] U3 — Open-Secure-ESC 50A/6S CAN-FD integration + governor rewrite
- [ ] U4 — OpenServoCore SG90 TTL+CMAC bus finalize (re-check maturity)…
- [ ] U5 — Observer pitot-tube airspeed sensor; fix Pilot's stale claim
- [ ] U6 — Fleet host+message auth wiring for ESC/servo/SG90 endpoints
- [ ] ★ U7 — Per-board ERC/DRC/gerber closeout (6 boards)
- [ ] ★ U8 — Pilot tamper-mesh creepage fix (fab blocker) +…
- [ ] U9 — REFERENCES.md + WBS/TODO + AGENTS.md closeout for U1–U8
- [ ] ★ BAYA-FWD-T1 BLOCKER: CN1 sustained TX peak vs thermal cap
- [ ] BAYA-FWD-T2 Confirm design ambient (104 °F assumed)
- [ ] BAYA-FWD-T3 Cite/bench-measure Bay A thermal inputs
- [ ] BAYA-FWD-T4 Bay A bow-inlet geometry (no fan) (S44)
- [ ] BAYA-FWD-B1 Cite CAN-FD/RS-485 stub limits
- [ ] BAYA-FWD-B2 Airspeed sensor footprint at pitot hose turn
- [ ] BAYA-FWD-B3 Re-check bus lengths with routed Bay A runs

### Phase0 — Print All Parts + CF Cuts
→ detail: `graphical-build-guide/WBS.md` §Phase0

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
- [ ] Port nacelle EDF rotation: CCW from intake; stbd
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
- [ ] Install 3 RCS nozzles and valves (owner 2026-11-18…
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
- [ ] Install SPT5425LV/LibreServo v2 winch + twin-pedestal spool + ratchet
- [ ] Install SG90 door-actuator servo (spring-assist open, servo pul…
- [ ] Install SG90 payload-release servo; connect to DRV8833 IN1/IN2…
- [ ] Route control leads through PWR conduit belly tap to CN master…
- [ ] Seal gondola-hull perimeter with 3M foam gasket tape.
- [ ] Configure CN master GPIO: door open/close, winch deploy/retract…
- [ ] Door open/close × 10: no binding
- [ ] Winch deploy 1.5m: straight descent, line clear
- [ ] Winch retract: auto-latch clicks and holds at top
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

### 4.2 — FC Node (Pilot) - Phase 7 Firmware
→ detail: `avionics/firmware/WBS.md` §4.2

- [ ] EDF ESC PID governor
- [ ] Nacelle tilt servo command generation (RS-485/LibreServo v2, was PWM…
- [ ] IMU / barometer sensor fusion
- [ ] ToF sensor array management
- [ ] u-blox M10Q GNSS integration
- [ ] MIL-STD-1553B RT implementation
- [ ] TPM-bound attestation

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
- [ ] Implement gcs/skipper/firmware/pb2i/src/skipper_comms.c and…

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

### 5.1 — FCC (external radio systems)
→ detail: `docs/WBS.md` §5.1

- [ ] XCVR-49MHZ-1/2 FCC Part 15 §15.235 compliance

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

### 6.1 — Branch Reconciliation (2026-06-09)
→ detail: `docs/WBS.md` §6.1

- [ ] Delete stale feature branches

### 6.5 — Rev U Checkpoint (2026-11-03)
→ detail: `docs/WBS.md` §6.5

- [ ] PHASE-RENUMBER-RESIDUAL — SCAD and generator comment labels
- [ ] REVU-RELABEL — stamp every component Rev U at the Rev U close

---

*"Get on with it, Pilot." — Capt. Skipper Reynolds*
