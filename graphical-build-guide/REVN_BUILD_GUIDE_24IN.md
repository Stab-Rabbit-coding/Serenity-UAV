<!-- markdownlint-disable MD041 -->
<!-- Intentional accessibility font-loading preamble (OpenDyslexic, CC BY 4.0) must precede the document's H1. -->
<!-- OpenDyslexic font for screen reading (CC BY 4.0) -->
<link rel="stylesheet" href="https://fonts.cdnfonts.com/css/opendyslexic">
<style>
body,p,li,td,th,code,pre{font-family:'OpenDyslexic','OpenDyslexicMono',sans-serif!important;line-height:1.8}
@media screen{body{background:#0d1117;color:#e6edf3}a{color:#58a6ff}
  h1,h2,h3,h4{color:#58a6ff;border-bottom:1px solid #30363d;padding-bottom:6px}
  code{background:#161b22;color:#e6edf3;padding:2px 6px;border-radius:4px}
  th{background:#21262d;color:#79c0ff}tr:nth-child(even)td{background:#161b22}
  blockquote{border-left:4px solid #388bfd;color:#8b949e;padding-left:12px}}
@media print{body{background:#fff!important;color:#111!important}a{color:#003399!important}}
</style>

# Serenity-Class Tiltrotor UAV — Build Guide Rev U (24-inch)

> **Pre-shift guide (note 2026-11-17).** This guide predates the 2026-11-16 design shift (`docs/plans/2026-11-15-002-feat-ramp-intake-edf-cooling-plan.md`): the tail EDF, its speed controller and the RCS are installed in Phase 5, and TEDF-16 rewrites this guide. Its nacelle figures (XFly Galaxy X5, 6.10 lbm AUW) are also pre-shift. Statements below that the aft EDF or RCS is "deferred to Phase 11" are superseded; the current procedure is `graphical-build-guide/flight-phases/WBS.md` §Phase5.

**Author:** Steve Griffing, PE(CSE), CISSP-ISSEP, CPP  
**License:** CC BY-SA 4.0 — creativecommons.org/licenses/by-sa/4.0 (SPDX-License-Identifier: CC-BY-SA-4.0)
**Year:** 2026 | **Status:** Rev U refresh (2026-10-31). Phases 0–3 now describe the Rev U
airframe in `airframe/FreeCAD-scripts/serenity_assembly.py`. No phase has been built or bench
tested; steps marked **DRAFT — not bench-verified** have not been proven.

> **Rev U note (2026-10-31):** This guide used to describe the Rev P/Rev S baseline. Phases 0–3
> now follow the Rev U airframe. In Rev U the wing spar is a fixed, bonded CF tube (Rev T1). The
> nacelle tilts on a trunnion (Rev T4) through a worm drive with a pin brake (Rev T5e). Each
> nozzle is driven by its own servo (2026-09-28). The landing gear is the 3.0 in R6 flight article
> with conforming bays and the A1b balanced couple. Every figure comes from the regenerated master
> assembly and the renders in [Current Assembly Views](#current-assembly-views). The Rev T BOM
> (`current-specification/bom_revU.csv`) still lags parts of this design; see
> `current-specification/README.md` "Not yet in the Rev T BOM." Phases 4–11 have not been
> re-audited for Rev U (`graphical-build-guide/WBS.md` task 1.5.6).
>
> Fan engineering work inspired by the Firefly-class transport ship *Serenity*  
> from *Firefly* (Fox, 2002) and *Serenity* (Universal, 2005).  
> © Joss Whedon / Mutant Enemy Productions — **Not an officially licensed product.**

---

## Attribution

| Work | Author | License | Source |
|------|--------|---------|--------|
| Hull geometry | misubisu | CC BY-SA 4.0 | thingiverse.com/thing:7330462 |
| Hull geometry (historical, Rev M and earlier 18") | Peter Farell | CC BY 4.0 | printables.com/model/548545 |
| Iris nozzle concept (nacelle) | BamJr | CC BY 4.0 | thingiverse.com/thing:2991269 |
| Blueprint proportions | Mandel + Earls / QMx / Universal | © 2007 QMx | 269 ft × 170 ft × 79 ft ratios |
| All other design (hardware/CAD/PCB) | Steve Griffing | CERN-OHL-W 2.0 | This project |
| All other design (docs/code/scripts) | Steve Griffing | CC BY-SA 4.0 | This project |

---

## Rev U Configuration

Performance figures (AUW, thrust, T/W) are provisional until the bottom-up AUW ledger
recompute closes, so this guide does not restate them. Read them in `docs/WBS.md` §0.10.1 and
`current-specification/auw_ledger.json`.

| Subsystem | Rev U configuration | Authority |
|-----------|----------------------|-----------|
| Hull | 24.00 in (609.6 mm) SLS DuraForm PA CF shell in **two sections**: forward (head+cargo) and aft (middle horseshoe ring + inner neck + rear), joined by one internal cargo/middle splice collar. Foam-filled. | `docs/SLS_PRINT_ORIENTATION.md` §3, §6 |
| Datum | Aircraft datum R2: nose tip at Y 0, centerline at X 0, 3.0 in gear ground plane at Z 0 | `tools/hull_datums.py` |
| Wing | S1223-derived section (t17.7 root / t26.7 tip) on a **fixed, bonded** 20 mm CF spar (`SPAR-CF-20X16`). The root moment goes to the hull through a bonded root flange (`PRINT-WING-ROOT-FLANGE`). | Rev T1 / T1c |
| Nacelle | 64 mm tandem-EDF pod (QX QF2822 2300KV, two stages in series) on a trunnion with 2 × 6804ZZ bearings (20 × 32 × 7 mm, `BRG-6804ZZ`; owner 2026-10-03, `nacelle_trunnion_64mm.scad`). Stage 1 is integral to the pod; stage 2 is a removable keyed cartridge. | `docs/NACELLE_64MM_VERIFICATION.md` |
| Tilt drive | Per side: Pololu 20D 25:1 gearmotor driving a six-start worm and 40T wheel in the cargo bay, with a solenoid pin brake. Drives a 4 mm shaft to a 14T pinion on the trunnion's 50T ring gear. Commanded range −5° to 135° (0° = cruise, 90° = hover). Mechanical hard stops at −5° and 140° are required but **not yet designed** (WBS NAC-64-TILT-STOPS). | `docs/TILT_ACTUATOR_SELECTION.md` |
| Tilt sensing | AKM AK7455 off-axis encoder per nacelle, published on the bus | `docs/TILT_ENCODER_WIRING_EMI_SPEC.md` |
| Nozzle | Rev T3 shingled 8-flap nozzle (4 master + 4 seal flaps), F1 layout (hinge at the canonical petal root), bronze cam-slot wear plate (Brief N1). One KST CM07 servo per nacelle drives the ring through the F1-B bellcrank, scheduled on measured tilt: 75 % of bore at 0°, 105 % from 90° to 140°. A Dyneema spring cord returns it to 105 % on any fault. | `docs/NOZZLE_DRIVE_TRADE.md` (2026-09-28), `docs/NOZZLE_64MM_LOAD_STUDY.md` |
| Landing gear | 3.0 in (76 mm) R6 leg frames with the A1b balanced-couple absorber, in four conforming bays (port/stbd distinct mirror prints) | `docs/LANDING_GEAR_ANALYSIS.md` |
| Cargo | Sealed duct, no doors; one belly service panel with captive fasteners; STS3032 winch on the panel, fairlead under the tilt pivot | `docs/CARGO_WINCH_SPECIFICATION.md` |
| Avionics | 8-node baseline (4 Pilot + 4 TACCO) plus Observer, Flight Engineer, and Commo | `avionics/AGENTS.md` |

### Current Assembly Views

Rendered 2026-10-31 by `airframe/blender-scripts/serenity_render_views.py` from every placed
mesh of the master assembly (`tools/export_assembly_meshes.py`). The default attitude shows the
**port nacelle at cruise (0°)** and the **starboard nacelle at hover (90°)**. The dorsal antenna
fin is left out: its assembly placement is still a VERIFY placeholder at the datum origin.

| | |
|---|---|
| ![Port-bow-dorsal isometric](pngs/07_iso_port_bow_dorsal.png) | ![Starboard-stern-dorsal isometric](pngs/10_iso_stbd_stern_dorsal.png) |
| Port bow, dorsal | Starboard stern, dorsal |
| ![Port side](pngs/01_port.png) | ![Bow](pngs/05_bow.png) |
| Port side | Bow |
| ![Ventral](pngs/04_bottom.png) | ![Port-bow-ventral isometric](pngs/11_iso_port_bow_ventral.png) |
| Ventral (gear, bays; the retired doors stand in for the belly skin until S48) | Port bow, ventral |
| ![Landing gear close-up](pngs/16_closeup_gear.png) | ![Port nacelle close-up](pngs/17_closeup_nacelle.png) |
| 3.0 in gear and conforming bays | Port nacelle, trunnion, tilt pinion |

All 17 views are in `pngs/`. To regenerate after any STL change:

```bash
# 0. Unpack the two hull tarballs (the inflated STLs are gitignored)
(cd airframe/stls/fuselage && tar xzf head_cargo_shell24_2mm_merged_hatch.stl.tar.gz \
    && tar xzf middle_rear_shell24_2mm_merged.stl.tar.gz)
# 1. Export the placed meshes of the master assembly (FreeCAD 1.0, headless).
#    __file__ must be set: the export script finds the assembly from its own path.
LC_ALL=C.UTF-8 xvfb-run -a freecadcmd -c "import sys; sys.argv=['x','--','/tmp/asm']; \
    __file__='tools/export_assembly_meshes.py'; exec(open(__file__).read())"
# 2. Render the 17 views into graphical-build-guide/pngs/
blender --background --python airframe/blender-scripts/serenity_render_views.py -- /tmp/asm
```

---

## Anti-Rework Rules — Read Before Phase 0

> **CAUTION:** Several rules below (foam pour, nacelle sealing/fiberglass, TPM provisioning)
> describe irreversible steps. Complete every dependent check first — there is no going back
> once these are done.

1. **Print everything before first epoxy joint.** Filament costs pennies compared to build time.
2. **Install every conduit, standoff, void former, and sensor mount before the foam pour.** Once foam cures these cannot be added.
3. **The foam pour is the point of no return.** Do a full dry-fit with all wiring and components before mixing.
4. **Do NOT foam the nacelle interior.** Nacelles are SLS PA CF structural shells — foam in the bore traps EDF heat and ruins the press-fit.
5. **Verify EDF rotation direction before nacelle installation.** Port EDFs shall rotate **CCW** from the intake end; starboard **CW**. The printed stator vanes are handed to these directions (`nacelle_pod_64mm_tandem.scad`, port `SWIRL_DIR` −1). Swap any two motor leads to reverse if wrong. Once nacelle is sealed and fiberglassed, this is a full disassembly.
6. **Bond the wing-root flanges, and keep the spar passage clear, before the foam pour.** The flange carries the root moment through a bond to the inner sidewall, and foam seals it in. The spar is **not** bonded into the hull. It bonds into the wing, and the wing + spar assembly clamps into the fuselage so the joint stays releasable (`docs/WING_ATTACH_INTERFACE.md` §3.3–3.4). Foam in the spar passage makes the wing unremovable.
7. **FAA registration on airframe before first untethered flight.** Replace placeholder with your issued number.
8. **TPM 2.0 provisioning is non-reversible.** Provision all 8 nodes before first flight.
9. **Prove the nozzle fail-safe before closing the nacelle covers.** With the nozzle servo unpowered, the spring cord shall drive the unison ring to the hard 105 % stop from any position.

---

## Phase Overview

| Phase | Name | Milestone | Est. Cost |
|-------|------|-----------|-----------|
| 0 | Print All Parts + CF Cuts | All parts ready | ~$75 |
| 1 | Hull Structure + Provisions | Hull sealed, all conduits installed, foam-ready | ~$90 |
| 2 | Nacelle Assembly | Both nacelles complete with EDFs, stators, trunnion, servo-driven nozzle | ~$190 |
| 3 | Tilt Mechanism | Nacelles mount, pivot, and tilt on fuselage | ~$80 |
| 4 | Hull Foam Pour + Close-up | Structural foam cured, all access panels fitted | ~$30 |
| 5 | Minimum Viable Flyer (4 nodes) | ★ **FIRST FLIGHT** — nacelle EDFs only; forward flight / partial hover | ~$640 |
| 6 | Full 8-Node Architecture | All 8 nodes, full ring redundancy, ToF OA operational | ~$480 |
| 7 | Cargo System | 250 g delivery operational | ~$30 |
| 8 | Finishing: Decals + FAA + Docs | Legal, complete, documented | ~$25 |
| 9 | Performance Tuning | PID governor optimisation, endurance, cross-wind hover | ~$0 |
| 10 | Advanced Autonomy | BVLOS readiness, extended missions, multi-link redundancy | ~$0 |
| (former 11) | **Aft EDF Integration** *(superseded 2026-11-16: first build, Phase 5)* | ★ **CRUISE + RCS** — 55mm rear EDF + canonical nozzle + 4 RCS jets | ~$70 |

> Costs are USD estimates as of 2026. PCB assembly assumes JLCPCB pricing.
> The former Phase 11 (aft EDF + RCS) is no longer deferred: since 2026-11-16 it is part of the first build, Phase 5.
> `deferred/aft-edf/` holds the pre-shift design files.

---

## Phase 0 — Order the SLS Parts + CF Cuts

**Goal:** Every printed part delivered and dry-fitted before Phase 1 begins.

### SLS Ordering (replaces FDM printer setup, 2026-11-01)

All airframe parts are SLS, ordered from 3D Systems. No part is printed in FDM CF-PETG.

| Item | Value |
|------|-------|
| Structural material | DuraForm PA CF (PA12-CF) [REF-MAT-015]: shells, collars, pods, brackets, gears, trays, wings, gear leg frames |
| Impact material | DuraForm PA11 Black [REF-MAT-016]: gear feet |
| Machines | SLS 380, 15 × 13 × 18 in; sPro 140, 22 × 22 × 18 in; sPro 230, 22 × 22 × 30 in [REF-MFG-001 p. 17] |
| Per-part material + requested orientation | `docs/SLS_PRINT_ORIENTATION.md` §4 (generated by `tools/sls_print_orientation.py`) |
| Forward hull section | Request the sPro 140 so it builds lying down (§3 of the orientation document) |
| Design rules | `docs/SLS_MIGRATION.md` §7 (3D Systems SLS Design Guide review) |

> **NOTE:** The repo orientations are a design-intent request. Final orientation and machine
> are agreed with 3D Systems (owner decision 2026-11-01).
>
> **CAUTION:** On delivery, confirm that bead blast cleared every blind hole and boss
> [REF-MFG-001 p. 6] before any insert or bond.

### Print Schedule

The Rev U printed parts are the ones the master assembly places
(`airframe/FreeCAD-scripts/serenity_assembly.py`), plus parts that never get a flight
position (void formers, nozzle flaps, ESC covers). **Order the `*_print.stl` sibling**
wherever one exists; it is the same part in its leg-local frame.

| Group | STL (under `airframe/stls/`) | Qty | BOM ref |
|-------|------------------------------|-----|---------|
| Hull | `fuselage/head_cargo_shell24_2mm_merged.stl` (forward), `fuselage/middle_rear_shell24_2mm_merged.stl` (aft) | 1 each | `PRINT-HEAD-CARGO-ONEPIECE`, `PRINT-MIDDLE-REAR-ONEPIECE` |
| Splice collar | `fuselage/cargo_middle_splice_collar.stl` | 1 | `PRINT-CARGO-MIDDLE-COLLAR` |
| Main battery | `fuselage/head/twin_pack_tray.stl`, `pack_hatch.stl`, `pack_hatch_rail_{stbd,port}.stl`, `pack_hatch_bar_aft.stl` (sleds and gate retired) | 1 each | `PRINT-TWIN-PACK-TRAY`, `PRINT-PACK-HATCH`, `PRINT-PACK-HATCH-RAILS` |
| Wing | `wings/wing_port_s1223_revo.stl`, `wings/wing_stbd_s1223_revo.stl` | 1 each | `PRINT-WINGS-S1223` |
| Wing root | `fuselage/wing_root_flange_port.stl`, `fuselage/wing_root_flange_stbd.stl` (PA CF, essentially solid at 5 mm) | 1 each | `PRINT-WING-ROOT-FLANGE` |
| Nacelle | `nacelles/nacelle_port_64mm.stl`, `nacelles/nacelle_stbd_64mm.stl` (master-assembly pods; see the 64 mm note in the configuration table) | 1 each | `PRINT-NAC64-POD` |
| Stage-2 cartridge | `nacelles/edf_motor_mount_64mm_stage2_{port,stbd}_print.stl` (handed: the stator vanes follow the rotation) | 1 each | `PRINT-NAC64-CARTRIDGE` |
| Trunnion | `nacelles/nacelle_trunnion_64mm_port.stl`, `nacelles/nacelle_trunnion_64mm_stbd.stl` | 1 each | `PRINT-NAC64-TRUNNION` |
| Nozzle | `nacelles/nozzles/nacelle_nozzle_flap_64mm_print.stl` (master) + `nacelle_nozzle_flap_seal_64mm_print.stl` (seal); `nacelle_nozzle_throat_64mm_{port,stbd}_print.stl` and `nacelle_nozzle_ring_64mm_{port,stbd}_print.stl` (handed) | 4 + 4 per nacelle; 1 throat and 1 ring per side | `PRINT-NOZ64-FLAP`, `PRINT-NOZ64-FLAP-SEAL`, `PRINT-NOZ64-THROAT`, `PRINT-NOZ64-RING` |
| Nozzle servo | `nacelles/servo/nacelle_nozzle_servo_bellcrank_64mm_{port,stbd}.stl` (order this, not the `_prototype` CF-PETG test file) and `nacelles/servo/nacelle_nozzle_servo_cover_64mm_{port,stbd}_print.stl` | 1 each | `PRINT-NOZ64-BELLCRANK`, `PRINT-NOZ64-SERVO-COVER` |
| ESC bay covers | `nacelles/esc/nacelle_esc_cover_64mm_{port,stbd}_{a,b}_{power,logic}_print.stl`: **eight** distinct parts, 4 per nacelle (A power, A logic, B power, B logic) | 1 each | `PRINT-NAC64-ESC-COVER` |
| Wing-tip fairing | `wings/wing_tip_fairing_{port,stbd}.stl` (wing-fixed, behind the tilt collar) | 1 each | `PRINT-WING-TIP-FAIRING` |
| Tilt drive (cargo) | `fuselage/cargo/tilt_actuator_bracket_{port,stbd}.stl`, `tilt_actuator_worm.stl` ×2, `tilt_actuator_wheel.stl` ×2, `tilt_brake_guide.stl` + `tilt_brake_guide_stbd.stl` (stbd is a **mirrored** print, not a copy) | as listed | `PRINT-TILT-*` |
| Landing gear | `fuselage/landing-gear/lg_r6_3_0in_leg_frame.stl` (aft) and `lg_r6_3_0in_leg_frame_fore.stl` (fore); `lg_r6_common_foot.stl` ×4; bays `lg_r6_3_0in_bay_{fore,aft}-{port,stbd}_print.stl`, four distinct mirror parts | as listed | `PRINT-LG-*` |
| Cargo | `fuselage/cargo/cargo_winch_{pedestal_port,pedestal_stbd,spool_r2,ratchet_ring,pressure_plate,clutch_collar,pawl,dog_coupler,fairlead}.stl`, `fuselage/cargo/cargo_fpv_bezel.stl`, `fuselage/cargo/cargo_gps_retention_ring.stl`, `fuselage/cargo/chin_node_{shelf,tail_bar,toe}.stl` | as listed (toe × 2) | `PRINT-CARGO-*`, `PRINT-CHIN-*` |
| Void formers | `fuselage/cargo/void_former_cargo_{harness_trunk_port,harness_trunk_stbd,node_bay}.stl` (`collar_rim` and `batt_chimney` are obsolete) | 1 each | `PRINT-VOID-FORMER-CARGO` |
| Former Phase 11 (pre-shift deferral) | Rear canonical nozzle, RCS nozzles, RCS manifold: superseded. The nozzle and RCS exhausts are built into the aft hull (TEDF-09); the separate parts are under TEDF-11 | — | — |

> **NOTE:** The winch has no hull-frame STLs yet (WBS LEDGER-GAPS), so it is not in the
> master assembly or the renders. Order its parts from the `PRINT-CARGO-WINCH-*` rows.
> The two cargo node saddles (`PRINT-NODE-SADDLE`) bolted to the retired battery cradle;
> their mount is OPEN (WBS 0.13). Don't install them yet.
> Retired parts are **not** ordered: `wings/spar_split_collar.stl` (`PRINT-SPAR-COLLAR`, replaced by the clamp built into the hull socket boss, Brief M option M1); everything in `tools/sls_retired_parts.py` (separate
> head/cargo/middle/rear shells, head/cargo and middle/rear collars, battery cradle,
> head-cell rail/sled/catch, belly panel, keel battery tray), the Thingiverse feet/legs, the MF104ZZ pivot housing and
> pins, the sector-gear tilt bracket, the bevel/crown nozzle gear train, the N20 winch mount and
> spool, and the DRV8833 tray (`ARCHIVE_INDEX.md`).

### CF Cuts and Machined Parts

| Part | Material | Dimension | Notes |
|------|----------|-----------|-------|
| Keel | CF flat bar 6×3 mm, 2 lap-spliced segments | See Phase 1 step 1 | Bar oriented 3 mm lateral (X) × 6 mm vertical (Z) |
| Wing spars | Roll-wrapped CF tube 20 mm OD × 18 mm ID, Easy Composites CFT-WF-20-18-1 (`SPAR-CF-20X16`) | 2. The stub shall stand **0.81 in (20.5 mm)** proud of the wing-tip face (`SPAR_TIP_PROTRUSION_64N`, `wings_s1223_revo.scad`). Overall cut length: **UNVERIFIED** (the OD-17 joint shift lengthened it; derive it from the baked assembly, WBS NAC-64-SPAR-LEN) | **Fixed, bonded wing member**, not a rotating shaft (Rev T1) |
| Tilt drive shafts | Steel tube 4 mm OD × 0.5 mm wall (`SHAFT-TILT-4MM`) | 2 × ~250 mm (9.8 in) | Fuselage worm wheel to the trunnion pinion; runs in bronze bushings (`BUSH-TILT-4MM`) |
| Tilt pinions, 14T | **Brass or steel, machined, NOT printed** (`airframe/openscad/wings/wing_tilt_pinion.scad`; geometry in `wings/wing_tilt_pinion_{port,stbd}.stl`) | 1 per side | A printed pinion falls short of the ≥ 76 MPa allowable (`docs/NACELLE_64MM_VERIFICATION.md` §5c). `PINION-TILT-14T`. Cross-drill for its retaining spring pin (Phase 3). |
| A1b backbone cheeks | CF quasi-isotropic plate 1/8 in (3.2 mm) (`LG-A1B-CF-CHEEK`) | 8, waterjet | 2 per leg |
| Ring frames | CF plate 2 mm | 2 profiles | See `airframe/diagrams/ring_frames/*.dxf` |

> ⚠ **CF dust hazard.** Wear N95 mask + safety glasses. Cut outdoors or with dust extraction.

### Phase 0 Checks

- [ ] Every STL in the print schedule sliced from the current `main` checkout (not from a stale branch)
- [ ] Port and starboard mirror parts (gear bays, brake guide, all eight ESC covers, stage-2 cartridges, nozzle throats and rings, servo covers and bellcranks) are the correct hand
- [ ] A 1.10 in (27.9 mm) gauge rod passes aft-to-fore through each pod's stage-1 stator vane roots to the motor plate (the motor can has 0.4 mm of clearance there)
- [ ] Trunnion bearing seats accept 6804ZZ (Ø32 mm H7; ream or scrape, do not heat)
- [ ] Nozzle master and seal flaps lap without interference on the ring (dry fit, 8 flaps)
- [ ] Worm turns the 40T wheel freely by hand on the bracket; brake pin enters a collar slot
- [ ] Wing-root flange back face matches the inner cargo sidewall (dry fit, no rocking)
- [ ] All access panel lids flush ±0.2 mm in frames

---

## Phase 1 — Hull Structure + All Future Provisions

**Goal:** Structurally complete hull with every conduit, standoff, void former, access panel, and cargo hard point installed — ready for foam pour.

### Buy List

| Item | Qty | Notes |
|------|-----|-------|
| West System 105/206 epoxy | 1 kit | Keel + spar bonding |
| 5-minute epoxy syringe 25mL | 3× | Access frames, sensor mounts, standoffs |
| X-30 polyurethane foam 2-part | ~600 mL kit | 2 lb/ft³, 4× expansion, 2-min pot life |
| EPS blue foam board 25mm | 500×250mm | Void formers A–E (bay + cargo cutouts); Owens Corning Foamular 150 |
| Johnson's Paste Wax | 1 tin | 2 coats on all EPS void surfaces (release agent) |
| 3M 4016 closed-cell gasket tape | 1 roll | Seal all access panel frame lips |
| PTFE tube 5mm OD × 3mm ID | 6 m | 8 conduits (CAN FD, RS-485, 1553, ETH×4, PWR) |
| M2.5 nylon hex standoffs 6mm | 16× | TACCO floor mounts (4 per bay × 4 bays) |
| M2.5 nylon hex standoffs 20mm | 16× | Pilot inter-cape spacing |
| M2.5 × 8mm SS button screws | 64× | Standoff attachment + panel B/E fasteners |
| M3 heat-set inserts | 4× | Cargo gondola belly hard points |
| N42 neodymium disc magnet 6×2mm | 8× | Panel D (4 in frame + 4 in lid) |
| SMA panel-mount bulkhead | 3× | 915MHz SiK (belly) + LoRa (belly) + Wi-Fi (dorsal fwd). Note: the 49MHz (Part 15 §15.235) link now uses a dorsal wire antenna — no belly SMA for that system |
| PETG wire post (49MHz fwd + aft) | 2× | Print from s_rcrs49_wire_post.scad: forward post (~120mm from nose, dorsal) + aft post (top of rear nozzle cone). Both ~10mm tall insulated hooks |
| 0.3mm stainless steel wire or 22AWG enamelled Cu | ~500mm | 49MHz (Part 15 §15.235) top wire |
| Ceramic bead insulator (3mm ID) | 1× | Aft end of 49MHz wire (insulated/open) |
| Wing-root flanges (printed) | 2× | `PRINT-WING-ROOT-FLANGE`; bond with West System 105/206 |

### Installation Sequence

> **Critical:** Complete steps 1–12 before mixing any foam (step 13).
>
> **NOTE (2026-11-01):** The hull is now two sections (forward head+cargo, aft middle+rear)
> with one collar at the cargo/middle joint; the middle/rear joint no longer exists. The keel
> stations below are still in the R1 datum: re-derive them in R2 before cutting notches
> (WBS 1.5.6 re-audit).

**1. Epoxy keel segments into the cargo and rear keel runs only** (the head and middle runs are
keelless — see docs/structural_analysis.md §4.1–§4.2). Keel spans hull Y −71 mm → +384 mm
(455 mm / 17.9 in) as two lap-spliced CF-BAR-6X3 segments: cargo (hull Y −71..+132 mm) and rear
(hull Y +203..+384 mm), bar oriented 3 mm lateral (X) × 6 mm vertical (Z). Lap-splice the two
segments with a 100 mm (3.9 in) overlap centered on the middle/rear joint (hull Y ≈ +203 mm),
bonded with West System 105/206 + peel-ply prep. Ring-notch datum marks at hull Y = +30 mm and
+290 mm (supersedes the stale 91/165/251/320/388 mm nose-station marks, which were tied to the
pre-Rev N ring-plate layout). Cure 2 h minimum.

**2. Bond ring frames to keel** at the 2 station notches: hull Y = +30 mm (cargo, wing-spar zone) and +290 mm (rear, landing zone) — down from 5 stations in the pre-Rev N layout (see airframe/diagrams/ring_frames/*.dxf; the cargo profile is PROVISIONAL pending the open cargo-mesh fix, TODO §1.1.1). Cure 1 h.

**3. Bond access panel frames A–F into hull sections:**

| Panel | Station | Bay | Closure |
|-------|---------|-----|---------|
| A — Nose | retired | CN1+FC1 | Superseded by the Bay A roof hatch, [step 5a](#bay-a-steps) |
| B — Dorsal Fwd | 3.58–6.50 in (91–165 mm) | CN2+FC2 | 4× M2.5 screws |
| C — Cargo Belly | 6.30–9.88 in (160–251 mm) | Cargo | Hinge + latch |
| D — Dorsal Aft | 9.88–12.60 in (251–320 mm) | CN3+FC3 | 4× N42 magnets |
| E — Aft Service | 12.60–15.28 in (320–388 mm) | CN4+FC4 | 4× M2.5 screws |
| F — Rear | 15.28–23.98 in (388–609 mm) | EDF access | Bayonet PETG frame |

**4. Install M2.5 nylon standoffs in bays A, B, D, E.** *(Superseded for Bay A by [step 5a](#bay-a-steps).)*
- Floor standoffs (6mm): TACCO (55×35mm) hole pattern
- Inter-cape standoffs (20mm): Pilot (55×35mm) hole pattern above TACCO
- **Note:** the 44 mm total and these standoffs predate the measured stacks. Each node is one PB2-I on one cape: TACCO 0.829 in (21.05 mm), Pilot 0.947 in (24.06 mm), bare (`tools/pb2i_stack.py`). Use the Theme H node mounts.

**5. Wing root, spar clamp inserts, and the wing + spar sub-assembly.** **DRAFT — not bench-verified.**

1. **Bond the wing-root flanges** (`wing_root_flange_{port,stbd}.stl`) to the inner cargo sidewall with
   West System 105/206, following the adhesive maker's cure schedule.
2. **Install the spar-clamp inserts.** The clamp is built into the hull's spar socket boss (Brief M
   option M1, `docs/SPAR_COLLAR_DECISION_BRIEF.md` §8.5): a blind slit on top of the boss (clock 90)
   with two ears. Heat-set 2 × #4-40 brass inserts (`INSERT-440-BRASS-SPAR`) per side into the
   **aft** ear. Pull-test each insert by hand.
3. **Dry-fit the bare spar** through the flange and the socket boss with **no adhesive**, then withdraw
   it. Fit the bore seal or cap that keeps foam and duct air out of the spar passage (clamp
   decision D1). Its design is OPEN: requirement R25 of
   `docs/plans/2026-11-15-002-feat-ramp-intake-edf-cooling-plan.md`, listed as open in
   `docs/SPAR_COLLAR_DECISION_BRIEF.md` §8.
4. **Bond the spar into the wing** as a separate wing + spar sub-assembly
   (`docs/WING_ATTACH_INTERFACE.md` §3.3–3.4). Set the stub **0.81 in (20.5 mm)** proud of the
   wing-tip face, and slide a trunnion with its two bearings (step 2A-1) onto the stub while the
   bond is still wet: it shall seat fully and turn freely. Let the bond cure with the spar square to
   the tip face.

The wing is fitted to the hull in Phase 3 step 1, after the foam pour region is sealed.

<a id="bay-a-steps"></a>

**5a. Bay A mounts and roof hatch frame (CN1 + FC1).** **DRAFT — not bench-verified.**

> **WARNING:** ENGINEERING REVIEW REQUIRED before flight use. A node that breaks loose in flight can
> take the flight controls with it. The drawer bond needs 99 psi (0.68 MPa) and no adhesive data
> sheet for PA12-CF is held. Do not bond flight parts until a bond coupon passes.

- **Hull:** use `head_cargo_shell24_2mm_merged_hatch.stl`, which has the hatch opening cut.
- **Parts** (`airframe/stls/fuselage/head/`): `bay_a_cn1_drawer`, `bay_a_hatch_flange` (the frame),
  `bay_a_hatch_cover`. Do not use prints made before 2026-12-28.
- **Hardware:** 6 × `INSERT-M25-BRASS`, 6 × #2-56 hex nut, `GASKET-ROOF-HATCH` strip.
- **Order matters.** With the drawer in place there is no known way in for the frame, or the other
  way round. The battery tray goes in after both.

1. **Prepare the frame.** Heat-set the six #2-56 inserts into its bosses, holes 0.128 in (3.25 mm).
2. **Prepare the drawer.** Press two nuts into the pockets under the floor. Slide four nuts into the
   shelf-screw bosses from outboard. Start a screw in each. The floor nuts cannot be reached once the
   drawer is bonded.
3. **Dry-fit in this order, without adhesive:** roll the drawer on edge, lower it through the roof
   opening, and level it. Slide it aft 3.5 in (90 mm), resting on the hull. Tilt the frame, lower it
   through the opening, level it, and raise it straight up against the skin. Slide the drawer
   forward to its seat, lifting it about 0.1 in (2 to 4 mm) over the last 0.8 in (20 mm).
4. **Check the way out** before any bonding. Fit the Observer. Put both nodes in and take them out as
   in [step 5A](#bay-a-nodes), with their leads. The room is about 0.04 in (1 mm) at the tightest
   point and the leads are not in the model.
5. **Bond the frame** to the skin all round with the drawer parked aft. Use the cover and its six
   screws to hold it level while the bond cures. Keep adhesive off the gasket ledge and the cover.
6. **Bond the drawer** floor edges to the chin skin.
7. **Bond the gasket** to the ledge in one unbroken ring, 10.2 in (260 mm). From 2.5 to 3.1 in (64 to
   79 mm) aft of the nose there is no ledge: stand the strip on edge against the cut face of the
   hull there, lapped to the flat strip at both ends. The adhesive is not selected (WBS BAYA-FWD-10).

*Check:* all six cover screws seat the cover hard on the bosses, the cover sits flush with the roof,
and a strip of paper is gripped at every point round the edge. A water test is still to be written.

*Common mistake:* bonding the drawer first. The frame then does not go in.

**5b. Battery tray and flight pack roof hatch.** **HOLD. Do not cut the hull.** The hull is cut at S48, after three
checks pass: the printed fit gauge with real packs and leads, the battery tray check, and the bay
load test (`docs/THEME_H_DECISION_BRIEFS.md` Brief H5). The steps after the cut are below.

- **When:** after [step 5a](#bay-a-steps), before anything else goes into the cargo bay, and before the
  forward hull is joined to the aft hull. The tray only goes in through the open aft end.
- **Order matters.** With the tray in, neither rail goes in. With the aft bar in, the tray does not.
- **Parts** (`airframe/stls/fuselage/head/`): `pack_hatch_rail_port`, `pack_hatch_rail_stbd`,
  `twin_pack_tray`, `pack_hatch_bar_aft`, `pack_hatch`; `arming_plug_socket` one folder up. Do not use
  tray or rail prints made before 2026-12-28.

1. **Dry-fit all five without adhesive,** in the order of steps 2 to 5, and take them out again. The way in
   was found on the model (`tools/pack_bay_way_in.py`), which has no hands, clamps or wires in it.
2. **Arming plug socket:** in through the aft end, turned on its side, and up into its opening. Bond it.
3. **Rails:** port first, then starboard, each on end down through the hatch opening. Bond them to the
   skin and to the socket's aft wall.
4. **Battery tray:** in through the aft end, front end first and about level, 0.24 in (6 mm) below
   its seat. For the last 2.4 in (60 mm) raise the nose about 9 degrees to pass under the rails, and
   level it as it comes forward. It rises about 0.06 in (1.6 mm) into place over the last 0.08 in (2 mm). Bond the side walls
   to the skin. The room is about 0.012 in (0.3 mm) at the rails. **Bond the aft gasket ledge down to
   the tray as well:** spread adhesive on the tray's aft top edge before the last lift, so that the same
   0.012 in is filled. The ledge is thin there and bends under the gasket if it hangs free.
5. **Aft bar:** in through the aft end, up behind the tray. Bond it to the skin and to both rail ends.
   Keep adhesive off the gasket ledge.
6. Fit the two Camloc 5R2 receptacles [REF-STD-BOLT-003] to the starboard pads and the studs to the
   ears of `pack_hatch`. Receptacle depth and stud grip **require verification**.
7. Bond the gasket to the ledge in one unbroken ring, 13.1 in (333 mm), inside the stud holes.
8. Slide each pack aft against the tray's aft plate and push a foam spacer, 0.16 x 0.53 x 1.52 in
   (4 x 13.5 x 38.5 mm), in ahead of it, in the middle of the pack end so the leads pass each side (`PACK-SPACER`).
   Make it from 1/8 in and 1/32 in PORON 4701-60 [REF-MAT-023]; add or drop the thin layer to suit the measured gap.
   **CAUTION:** both spacers shall be in place for flight. Without them the packs can slide forward and
   the hover balance check fails.
9. Hook the three port tongues under the sill, lower the starboard edge, and lock both studs.

**6. Tilt drive in the cargo bay.** **DRAFT — not bench-verified.**

1. **Mount each tilt bracket** (`tilt_actuator_bracket_{port,stbd}.stl`) on its three shell feet:
   3 × #4-40 screws per side into #4-40 brass heat-set inserts (`INSERT-M3-WING`) in the shell
   bosses. Screw length and torque UNVERIFIED (joint J-TILT-BRACKET-MOUNT).
2. **Fit each brake guide** (`tilt_brake_guide.stl` port, `tilt_brake_guide_stbd.stl` starboard,
   a **mirrored** print) with 2 × #2-56 screws through the bracket web at Z ±0.43 in (±11 mm).
   Put the brake pin (`PIN-2X22`, Ø2 × 22 mm hardened) in the guide and the brake solenoid
   (`SOL-TILT-BRAKE`) in its saddle.
3. **Press the diametric magnet** (`MAG-6X2.5-DIA`) into the worm's brake-collar pocket. The worm
   itself goes on the gearmotor in Phase 3, and the 40T wheel goes on the tilt shaft in Phase 3.
4. **Tilt-shaft bushings**, one pair per side: the inboard `BUSH-TILT-4MM` (4 × 8 × 5 mm flanged
   bronze) seat in the hull is **not yet drawn** (OPEN, WBS NAC-64-TILT-BUSH); bond the outboard
   `BUSH-TILT-4X6` (4 × 6 × 5 mm plain bronze) flush into its 0.238 in (6.05 mm) seat in the wing-tip boss. When the seats exist, press the inboard bushings **before the
   foam pour**, because foam closes their access.

Then install the four conforming landing-gear bays in their sponson rebates (port and starboard are
distinct mirror prints).

**7. Install M3 heat-set inserts ×4** at belly cargo hard-point locations.

**8. Install antenna posts and SMA bulkhead pass-throughs:**
- Belly port, X≈**260mm**: SiK 915MHz SMA-RP bulkhead *(relocated forward from 310mm — station 310mm is now the neck intake ring; 260mm is in cargo bay belly, Panel C, clear of intake frame)*
- Belly stbd, X≈260mm: LoRa RFM95W 915MHz SMA-RP bulkhead
- Dorsal, X≈**120mm**: **49MHz (Part 15 §15.235) forward wire post** — PETG insulated mast (~10mm tall, 12×12mm foot), bonded to dorsal hull skin just aft of bridge/cockpit section; loading coil + LC pi-network at this post; RG-316 coax routed internally to Bay A Commo (XCVR-49MHZ-2) module *(replaces dorsal fin + vertical whip — wire now runs nose-to-tail along hull spine)*
- Aft dorsal hull, X≈580mm: **49MHz (Part 15 §15.235) temporary aft wire post** — PETG hook post (~10mm tall) bonded to aft dorsal hull skin near station ~580mm with 5-min epoxy; electrically open (insulated end). *(Note: the permanent aft post on the canonical tail nozzle (`rear_nozzle_canonical.stl`) is a former Phase 11 item. This temporary post is removed and replaced in former Phase 11.)*
- Dorsal fwd, X≈140mm: Wi-Fi 2.4/5GHz antenna
- **49MHz top wire**: 0.3mm stainless steel wire or 22AWG enamelled copper, strung from forward post hook (~120mm) to temporary aft post hook (~580mm) with light tension (~20g); CF keel bar connected to Commo (XCVR-49MHZ-2) GND as counterpoise
- **⚠ GPS clearance check**: forward wire post at ~120mm is ~43mm from GPS patch (both dorsal face). Bench-verify GPS HDOP ≤1.5 with Commo (49 MHz) transmitting before flight. If GPS degrades, move GPS patch to ≥165mm from nose.

**9. Install 12× ToF sensor flush-mount PETG frames** (6.5mm hull cutouts):

| Sensor | X (mm) | Position | Array |
|--------|---------|----------|-------|
| S1A / S1B | 30, 50 | Nose ring | A / B |
| S3B / S4B | 180 | Port / Stbd hull sides | B |
| S3A / S4A | 240 | Port / Stbd hull sides | A |
| S6A / S6B | 195, 265 | Belly blisters | A / B |
| S5A / S5B | 215, 315 | Dorsal keel | A / B |
| S2B / S2A | 510, 525 | Rear bell rim | B / A |

**10. Feed 8× PTFE conduits nose-to-tail.** Thread pull strings immediately:

| Conduit | Route | Signal |
|---------|-------|--------|
| CAN-FD | Port keel rail | CAN FD ring — 120Ω term at CN1 and FC4 |
| RS-485 | Stbd keel rail | RS-485 multidrop — 120Ω at CN1 and FC4 |
| 1553-A | Port upper | MIL-STD-1553 bus A |
| 1553-B | Stbd upper | MIL-STD-1553 bus B |
| ETH-1 | Port lower | Ethernet ring segment |
| ETH-2 | Stbd lower | Ethernet ring segment |
| SERVO-PWR | Belly centerline | 6V servo bus + PWM signal harness |
| MAIN-PWR | Belly centerline | 10AWG main power from battery to PDB |

**11. Install EPS void formers** (waxed 2×) in all bays. Verify pull strings clear voids.

**12. Full dry-fit verification:**
- [ ] All 8 conduits routed and pull strings accessible at both ends
- [ ] All standoffs installed and fastener access clear through access panel opening
- [ ] EPS void formers seated without gaps at hull inner wall
- [ ] SMA bulkheads installed and dusted
- [ ] Cargo inserts flush with belly skin

**13. Foam pour.** Mix per manufacturer ratio. Pour in sections from aft forward. Do NOT pour into nacelle bays or pivot housing areas. Allow 24 h full cure before removing void formers.

**14. Remove EPS void formers.** Strip wax film with isopropyl alcohol. Install access panel lids; verify flush fit.

### Phase 1 Checks

- [ ] Hull rigid — no flex when held at nose and tail
- [ ] All 8 pull strings accessible
- [ ] All standoffs in place; screws start freely
- [ ] Foam not in nacelle mounting bay, pivot housing, or access panel bays

> **NOTE (skid-tip height, SLS ring and skid frame, Rev S+):** The skid tips must sit
> **0.256 in (6.5 mm) below the lowest hull point** (the ventral cross member) when the
> aircraft rests nose-up on the aft feet at the 25.6° tip-back attitude. The printed parts
> can be off by about ±0.025 in (±0.63 mm), which eats most of the 0.039 in (1 mm) hull
> margin (worst case 0.018 in left). At assembly, before torquing the ring-to-hull bolts:
>
> 1. Measure the skid-tip-to-cross-member height on both sides, using a height gauge or
>    feeler stack on a flat plate.
> 2. Shim the ring-to-hull joint so that both tips read 0.256 in ±0.008 in
>    (6.5 mm ±0.2 mm) and match each other within 0.008 in.
> 3. Record the shim stack in the build log.
> 4. Bench-check each skid's tip stiffness: at least **1,207 lbf/in** (`docs/SKID_FAILURE_MODE_STUDY.md` §10.1).

---

## Phase 2 — Nacelle Assembly

**Goal:** Both nacelles fully assembled: trunnion built and fastened to the pod, both EDF stages
installed and spin-checked, ESCs in their bays with the eight covers closed, shingled nozzle fitted,
nozzle servo installed and its spring fail-safe proven. The nacelle goes onto the wing in Phase 3.

### Materials Needed — Phase 2

Printed parts are listed in the Phase 0 Print Schedule. Per aircraft:

| Item | Qty | BOM ref | Notes |
| --- | --- | --- | --- |
| QF2822 2300KV motor | 4 | `MOTOR-QF2822-2300KV` | 2 per nacelle |
| QX 64 mm 12-blade rotor with spinner | 4 | `ROTOR-QX64-12B` | 2 per nacelle |
| M3 countersunk screw (ISO 10642), motor to plate | 16 | `SCREW-M3-CSK-MOTOR` | Named metric exception: the motor's own M3 threads. Length UNVERIFIED (NAC-64-FIT-02) |
| Open-Secure-ESC nacelle controller | 4 | `OSESC-NAC` | 1 per motor, hinged board pair in its bay |
| 6804ZZ bearing, 20 × 32 × 7 mm | 4 | `BRG-6804ZZ` | 2 per trunnion |
| Diametric ring magnet, 41.2 OD × 26 ID × 2.0 mm | 2 | `HALL-RING-MAG` | 1 per trunnion; tilt encoder target |
| #2-56 × 1/4 in brass SHCS, trunnion flange | 6 | `SCREW-440-BRASS-TRUN` | 3 per side. **Brass only** (inside the encoder's non-ferrous zone). Length UNVERIFIED |
| #2-56 brass heat-set insert, pod collar rim | 6 | `INSERT-440-BRASS-TRUN` | 3 per side |
| Trunnion retaining ring, printed, 1-3/8-16 UN (handed) | 2 | `PRINT-NAC64-TRUN-RETAINER` | 1 per side |
| #6-32 brass stud + nut + heat-set insert | 8 | `STUD-M3-BRASS` | 10 AWG disconnect, 4 per nacelle |
| #2-56 button-head screw, ESC covers | 44 | `SCREW-M3-BUTTON-8` | 22 per nacelle; length VERIFY against the cover + boss stack |
| #2-56 brass heat-set insert, ESC cover bosses | 44 | `INSERT-256-BRASS-ESC` | Into the 0.276 in (7.0 mm) bosses |
| FOD screen, no-see-um mesh | 4 | `MESH-FOD-NOSEEUM` | 1 per power-bay cooling inlet (A power and B power, 2 per nacelle), bonded at the rim only; inlet location on the H1 housings UNVERIFIED |
| 10 AWG feed wire, Daburn 2617/10 | 4 conductors per side | `WIRE-10AWG` | 0.207 in (5.30 mm) OD |
| Copper foil tape, 3M 1125, 2 in wide | 7 in (178 mm) | `TAPE-CU-1125` | Noise foil on the feeds, step 2A-5a |
| Polyimide tape, 1/2 in wide | 1 roll | `TAPE-PI-05` | Under and over the foil, step 2A-5a |
| West System 105/206 epoxy | — | — | Trunnion flange bond and ring magnet |
| Wire sleeve 8 mm | ~500 mm | — | Bundle ESC + motor leads |

Nozzle and servo hardware is listed in 2B and 2C.

### 2A — Trunnion, EDFs and ESCs

> **WARNING:** The EDF spins at high speed on bench power. Keep hands, tools, and loose
> clothing clear of the duct during the rotation-direction test.

Stations below are pod Z, measured aft from the nacelle nose, from
`airframe/openscad/nacelles/nacelle_pod_64mm_tandem.scad`. Stage 1's motor plate and stator are
**printed with the pod**; stage 2's are in the removable cartridge (`edf_motor_mount_64mm.scad`).
Motor and rotor stations are **VERIFY** until NAC-64-FIT-02 measures a physical QF2822 and rotor.
**DRAFT — not bench-verified.**

| Station | Pod Z |
| --- | --- |
| Stage 1 motor plate (front face) and stator vanes | 1.66 in (42.2 mm); vanes 0.71 in (18 mm) long |
| Stage 1 rotor + motor | 1.20–4.06 in (30.5–103.2 mm) |
| Interstage running gap | 0.04 in (1.0 mm) |
| Cartridge forward stop (bore step) | 4.08 in (103.7 mm) |
| Stage 2 rotor + motor | 4.10–6.96 in (104.2–176.9 mm) |
| Bulkheads (10 AWG disconnect bay between them, at Z 57.6) | 1.78 in (45.2 mm) and 2.76 in (70.1 mm) |
| ESC bays (hinged, behind the covers) | from 3.40 in (86.35 mm) aft |

**2A-1. Build the trunnion and fasten it to the pod** (per side; `nacelle_trunnion_64mm.scad`,
`nacelle_trunnion_retainer_64mm.scad`; owner decision I-A + R-E, 2026-12-14,
`docs/TRUNNION_POD_INTERFACE_BRIEF.md`).

1. Ream or scrape the trunnion's Ø32 mm seat to an H7 fit. Do not heat the part.
2. Press 2 × 6804ZZ into the seat from its open end (the threaded end) until the stack lands on the
   flange-base shoulder. Press on the outer race only.
3. **Fit the retaining ring** (`PRINT-NAC64-TRUN-RETAINER`, the side's own handed ring). Screw it
   into the 1-3/8-16 UN thread at the open end of the seat, by hand and then with a pin spanner in
   its two 0.10 in holes, until its land seats on the outboard outer race. Snug only (torque
   UNVERIFIED); mark ring and trunnion with a witness line. The bearings shall still spin freely.
   The printed thread fit is UNVERIFIED: trial-fit a ring before the bearings go in.
4. Bond the ring magnet flush (0 to 0.004 in (0.1 mm) proud) in the flange seat with West System
   105/206.
5. Set 3 × #2-56 brass heat-set inserts in the pod's collar rim bores, on the Ø1.982 in (50.3 mm)
   circle at 175.4°, 252.5° and 329.6° (the collar's raised rim; owner I-C, 2026-12-14).
6. **Enter the trunnion from the wing side, ring end first.** Pass the retaining ring, the gear and
   the bearing barrel through the collar's Ø1.669 in (42.4 mm) opening into the pod until the
   register band seats in the opening and the flange sits on the collar rim, with its three holes
   on the inserts and its shaft slot over the pinion relief. Butter the flange face with West System
   105/206 first, then fit 3 × #2-56 × 1/4 in **brass** SHCS through the flange into the inserts. Tighten
   evenly by hand (torque UNVERIFIED). The heads sit outside the magnet ring's carrier.
7. **Check with a magnet** that no fastener on the trunnion is ferrous. A steel screw here corrupts
   the tilt angle (`docs/TILT_ENCODER_WIRING_EMI_SPEC.md` §6.2).
8. Let the bond cure. The trunnion shall spin freely on its bearings with no grit or drag.

**2A-2. Test EDF rotation direction before installation.** Connect each motor to a bench ESC and power
supply (safe prop and duct test only).
- Port EDFs shall spin **CCW viewed from the intake** (fore end).
- Starboard EDFs shall spin **CW viewed from the intake**.
- The stator vanes are printed for these directions. To reverse a motor, swap any two phase wires at
  the ESC.

**2A-3. Fit motor 1 (stage 1)**, with the stage-2 cartridge out of the pod.
1. Pass the 1.10 in (27.9 mm) gauge rod check (Phase 0). Scrape any vane root that binds.
2. Feed motor 1 forward from the **exhaust (aft) end** through the Ø64 mm bore, can first, until its
   boss seats on the aft face of the stage-1 plate. Clock it to the four screw holes.
3. Draw its three phase leads forward along the can, one lead at a time, through the hollow lead vane
   and out to the ESC B power bay. The vane passes a 4 mm bullet connector.
4. From the **intake end**, drive 4 × M3 countersunk screws through the plate into the motor with a
   2 mm hex key. The heads sit flush: the rotor hub runs only 0.04 in (1.0 mm) ahead of the plate.
5. Fit rotor 1 on the shaft from the intake end.

**2A-4. Build and fit the stage-2 cartridge.**
1. Fit motor 2 to the cartridge plate the same way: boss on the aft face, 4 × M3 countersunk from the
   front, leads forward through the cartridge's lead vane to the wall exit.
2. Fit rotor 2 from the cartridge's forward face.
3. Slide the cartridge into the pod from the **aft end**, on its keys at 30° and 150°, until it seats
   on the bore step at Z 103.7 mm. Lay the motor-2 leads in the pod's axial lead slot; they run to the
   ESC A power bay.
4. **No adhesive.** The cartridge comes out for service (WBS NAC-64-SVC-01). It is held aft by the
   nozzle throat's spigot (2B-2).
5. **Spin-check both stages by hand:** no rub at the bore, the stator roots or the 1.0 mm interstage
   gap.

**2A-5. Power routing, PDB to ESC.** Each ESC's feed is one 10 AWG branch (+ and −) from the Flight
Engineer PDB `J_ESCn` connector, fused per ESC by `FUSE-ESC-40A`
(`avionics/kicad/FlightEngineer/FlightEngineer.md`), 300 mm (11.8 in) maximum per branch. Each
nacelle carries **4 conductors** (2 ESCs × + and −) of `WIRE-10AWG`.

| Leg | Path | Status |
| --- | --- | --- |
| 1 | PDB `J_ESCn` in the fuselage → wing root → spar mouth | **OPEN: wing-side route not yet drawn** (WBS WA-R10 wing side) |
| 2 | Through the bore of the **fixed** 20 mm CF spar. The 18 mm ID bore lets the 4-wire bundle (0.52 in (13.28 mm) circumscribed) twist through the tilt sweep instead of flexing across an arc | `airframe/wings-nacelles/WBS.md` SPAR-20-1/-2 |
| 3 | Spar tip → the trunnion's bend chamber → the nacelle **10 AWG disconnect bay** (pod Z 57.6 mm) through the four drawn pod wire channels | Drawn, WA-R10 closed 2026-11-11 |
| 4 | Disconnect bay → each ESC bay, strain-relieved | Pod channels drawn; lengths per build |

In the disconnect bay, heat-set 4 × #6-32 brass inserts, fit the 4 brass studs, and land each 10 AWG
ring terminal under a brass nut (torque UNVERIFIED: contact resistance sets the minimum).

> **CAUTION:** Leg 1 has no drawn route. Before you cut leads, measure the actual run from the PDB
> through the spar to each ESC and confirm it is within the 300 mm (11.8 in) branch limit, and that
> nothing chafes at the trunnion through the full −5° to 135° commanded travel.

**2A-5a. Wrap the feeds in foil (DRAFT, not bench-verified; owner 2026-12-28).** The foil cuts the
speed controller noise that reaches the 49 MHz antenna wires (Brief H6,
`docs/THEME_H_DECISION_BRIEFS.md`). Wrap each side's bundle before it goes into the spar. The foil
covers about 3.5 in (89 mm): from the power module end, through the spar's inboard mouth, to the wing
root.

1. Bundle the four feeds. Keep the signal leads (nav light, servo) outside the foil.
2. Mark the wing root on the bundle. Wrap the bundle in polyimide tape, half lapped, from the power
   module end to 1/4 in (6 mm) past the mark.
3. Cut a strip of copper foil tape 1.9 in (48 mm) wide and 3.5 in (89 mm) long. Fold 1/8 in (3 mm) of
   one long edge under, so that copper touches copper at the seam. The tape's adhesive does not
   conduct.
4. Wrap the foil once around the bundle, with the seam running lengthwise. Stop it at the wing root
   mark. The feeds twist outboard of there as the nacelle tilts, and foil would crack.
5. Solder a short ground lead to the foil at the power module end, on the strip before you wrap it.
   Connect it to power ground there. Leave the wing end unconnected.
6. Cover the foil with polyimide tape, half lapped, 1/4 in (6 mm) past both ends. No copper shall
   show: the carbon spar conducts.
7. Check the size: no more than 0.55 in (14.0 mm) across. The spar bore is 0.709 in (18 mm).
8. Slide the bundle in from the inboard mouth. Lay the signal leads on its flats. Do not put foil or
   tape on the outside of the spar, where it is bonded and clamped.

- [ ] A meter shows no connection between the foil and the spar, or between the foil and any feed's
  positive conductor, and shows a connection from the foil to power ground.
- [ ] The nacelle turns through its full tilt with no tape or foil moving at the wing root.

> **CAUTION:** Bare foil that touches a damaged positive feed shorts the battery. If the outer tape or
> a wire jacket is cut, strip the wrap and start again.

**2A-6. Install the ESCs and close the bays.** Each pod has four bays: ESC A power, ESC A logic,
ESC B power and ESC B logic, each closed by its own printed cover (all four are H1 canonical-styled
housings since 2026-12-06).
1. Heat-set the #2-56 brass inserts in every cover boss (22 per nacelle).
2. Fit each `OSESC-NAC` hinged board pair in its bay and connect the motor leads and the 10 AWG feed.
   **How the board pair is held in the bay is not yet specified** (OPEN, WBS NAC-64-ESC-RETAIN).
3. Bond a no-see-um FOD screen into each power bay's cooling inlet (A power and B power), at the rim
   only.
4. Close each bay with its own cover (`nacelle_esc_cover_64mm_<side>_<bay>_print.stl`; the bay name
   is printed in the file name) and #2-56 button-head screws, 22 per nacelle. The per-cover screw
   count follows the cover's holes (6, 6, 6 and 4; UNVERIFIED split). Torque UNVERIFIED.

### 2B — Shingled Nozzle Assembly (Rev T3) — DRAFT, not bench-verified

#### Step 2B-1: Fit the cam-slot wear plate to the unison ring (Brief N option N1, owner 2026-12-13) — DRAFT, not bench-verified

**Objective.** Make the eight flap follower pins run on bronze, not on the printed ring. The plate
carries the spiral cam slots; the printed slot below it is relieved 0.016 in (0.4 mm) per side so a
pin never touches the nylon. One plate per nozzle. **One plate design fits both nozzles**: the port
plate is the starboard plate turned over, so fit it starboard-DXF-face up on the starboard ring and
face down on the port ring.

**Materials and tools** (per nozzle)

| Qty | Item | BOM ref | Notes |
| --- | --- | --- | --- |
| 1 | Unison ring, DuraForm PA CF | PRINT-NOZ64-RING | `airframe/stls/nacelles/nozzles/nacelle_nozzle_ring_64mm_{stbd,port}_print.stl` |
| 1 | Wear plate, C51000 phosphor bronze, 1/16 in (0.0625 in) | HW-NOZ64-WEARPLATE | Cut from `nacelle_nozzle_wear_plate_64mm_{stbd,port}.dxf` by laser or waterjet [REF-MAT-018] |
| 3 | #0-80 socket head cap screw, alloy steel, **1/4 in long** | SCREW-080-SHCS-WP | Tip ends 0.002 in below the cam face; dress any tip that stands proud |
| 2 | 1/16 in stainless dowel pin, **3/16 in long** | DOWEL-062-SS-WP | Slip fit in the ring bore (Brief P); the plate holds it in; ends 0.005 in below the cam face |
| — | #0-80 UNF tap and tap handle; #0-80 hex key; deburring tool; fine file or lapping stick; 0.094 in and 0.095 in gauge pins; 0.008 in feeler gauge; isopropyl alcohol; micro torque screwdriver reading 4 in·ozf (0.25 in·lbf, 0.028 N·m); medium-strength (blue) threadlocker | | Gauge sizes from the slot drawing (SPIRAL_SLOT_W 2.4 mm) |

**Instructions**

1. **Check which face goes up.** Lay the plate on the ring's cam face. The eight slots must sit
   exactly over the eight relieved slots in the ring, and the two dowel holes over the two dowel
   bores. The unequal dowel spacing means it fits only one face up for a given ring: starboard
   with the DXF face up, port with it down.
2. **Deburr both faces** of the plate, and the edges of every slot.
3. **Size each slot** to 0.094 +0.001/−0 in (2.4 mm). The 0.094 in pin must slide the full slot
   length; the 0.095 in pin must not enter. Lap or file any tight spot; stop as soon as the go pin
   runs.
4. **Finish the small holes, then tap.** Have the shop cut the three screw holes and two dowel holes
   undersize; laser and waterjet taper is larger than these holes' tolerance in 1/16 in bronze.
   Finish-drill the screw holes to the #0-80 tap drill (No. 56, 0.0465 in). The two dowel holes are
   short radial slots, 0.010 in longer than wide (Brief P): finish each to a 1/16 in slip fit across
   its width only, and do not drill out the slot. Check each size, then tap #0-80 UNF. Clear the
   chips and deburr.
5. **Drop the two 3/16 in dowels** into the ring's cam-face bores until they bottom. They are a
   slip fit, not a press fit (Brief P): a press fit would split the thin wall beside the cord
   groove. They end 0.005 in (0.13 mm) below the plate's top face; the plate holds them in.
6. **Clean both mating faces** with isopropyl alcohol. The plate runs dry: no grease or oil.
7. **Seat the plate** over the dowels and press it flat into the lowered cam face. Keep the ring
   face down from here on, or the dowels fall out.
8. **Fit the three 1/4 in #0-80 SHCS from the ring's inboard face**, through the ring, into the
   plate's tapped holes. Put one small drop of blue threadlocker on each screw's threads only; keep it off the nylon
   (its effect on PA CF is UNVERIFIED). Tighten evenly to **4 in·ozf (0.25 in·lbf, 0.028 N·m),
   no more** (Brief P, P1). More torque crushes the nylon under the head and can split the
   0.032 in (0.81 mm) counterbore wall. This value rests on a stand-in allowable: see WBS
   NAC-64-NOZ-WEARPLATE. Check each screw tip is at or below the plate's top face; dress any that stand proud.

**Illustrations.** Card 13 (`build_guide_13_nozzle_servo.svg`); the plate profile is the DXF
itself.

**Verification checkpoint**

- [ ] Plate flush with the ring's rim: no step you can feel at the outer edge
- [ ] All three screw heads flush or below the ring's inboard face (it runs against the housing floor)
- [ ] Each follower pin (or a 0.079 in gauge pin) slides the full slot with no bind, and a 0.008 in
      (0.2 mm) feeler fits beside it on each side
- [ ] With a light, look down each slot: the pin bears on bronze only, never on the nylon below
- [ ] Record the plate's starting slot widths, so later wear checks have a baseline

**Common mistakes**

- Fitting the plate the wrong face up. It will not seat on the dowels; turn it over, do not force
  it or open the holes.
- Leaving a burr in a slot: it scores the pin and sets the wear rate from the first stroke.
- Over-tightening: the screw heads bear on printed nylon, which creeps under heavy clamp load.
- Lubricating the slots: dust sticks to grease and turns it into lapping paste.

**Troubleshooting**

| Symptom | Likely cause | Action |
| --- | --- | --- |
| Plate rocks or stands proud | Dowel not fully home, or print warp in the lowered face | Re-press the dowel; check face flatness to 0.004 in; reprint if warped |
| Pin binds at one end of a slot | Laser taper or burr | Re-gauge and lap that slot only |
| Screw spins without clamping | Stripped thread in the bronze | Replace the plate; do not oversize the screw |

**In service.** The nozzle life is **100,000 full strokes per nozzle: an OWNER SPECIFICATION
(2026-12-13), not taken from any standard.** The flight software counts strokes. Re-gauge the
slots at the inspection interval, and **replace the plate when any slot reaches 0.102 in (2.6 mm)**,
1.5 times the as-built clearance: 0.012 in (0.3 mm) per side against 0.008 in (0.2 mm). This is a
proposed limit, pending the bench wear test; it stays inside the 0.016 in (0.4 mm) relief, so a worn
pin still never reaches the nylon.

#### Step 2B-2: Assemble the nozzle module and fit it to the pod

**Parts** (per nozzle): throat and housing (`nacelle_nozzle_throat_64mm_<side>_print.stl`), unison ring
with its wear plate (2B-1), 4 master flaps (`nacelle_nozzle_flap_64mm_print.stl`), 4 seal flaps
(`nacelle_nozzle_flap_seal_64mm_print.stl`), 8 hinge pins (`PIN-3X18`, 3 × 18 mm stainless dowel),
8 follower pins (`PIN-2X4`, 2 × 4 mm stainless dowel).

1. **Fit the unison ring** (with its wear plate) over the throat housing, wear plate toward the flaps.
   Its stop tab enters the blind stop pocket in the housing wall.
2. **Press a follower pin** into each flap's lever tab, so 0.16 in (4 mm) of pin engages the ring's
   cam slot.
3. **Hang the 8 flaps**, alternating **master** and **seal**. Push a hinge pin tangentially through
   each flap's clevis and the housing's hinge boss, and enter each follower pin in its cam slot. Each
   seal flap laps 0.2 mm outboard of its neighbors, so the band closes without interpenetration.
   Hinge-pin retention is UNVERIFIED (joint J-NOZ-FLAP-HINGE). The flaps are 0.115 in (2.92 mm)
   DuraForm PA CF and **must be printed flat** (panel normal on the build axis); do not fit flaps
   printed in any other orientation (`docs/NOZZLE_64MM_LOAD_STUDY.md` section 8).
4. **Dry test by hand:** rotate the ring through its full stroke. The exit shall open smoothly from
   75 % to 105 % of bore with no flap binding, and the ring's stop tab shall reach both ends of its
   pocket (75 % closed stop, 105 % open stop).
5. **Fit the module to the pod** (stage-2 cartridge already in, 2A-4). Enter the throat's 0.12 in
   (3 mm) spigot into the pod's sleeve bore with its two key lugs in the 30° and 150° slots, until the
   spigot bears on the cartridge's aft face. **Do not bond it:** the nozzle comes off for cartridge
   service.
6. **Retain the module** (WBS NAC-64-NOZ-RET-F1, joint J-NOZ64-POD-EARS). First set one #2-56 brass
   heat-set insert (`INSERT-256-BRASS-NOZ64`) in each of the housing's two radial bosses at az 302° and
   316°, flush with the boss face. With the module seated (step 5), the two pod ears at the top of the
   pod's aft rim, beside the servo spine (az 302°/316°, mirrored on port), sit over the bosses; their
   counterbored holes line up with the inserts. Drive one #2-56 × 3/16 in button-head socket cap screw
   (`SCREW-256-BH-NOZ64`) through each ear into its insert. Snug only; screw torque is UNVERIFIED. The
   3/16 in length leaves about 0.11 in (2.8 mm) of thread in the 0.16 in (4.0 mm) insert (UNVERIFIED
   until the first fit check). If an ear hole does not line up, the module is not fully home on the
   cartridge or a key lug is out of its slot; do not force it.
   **Do not run the EDFs until both screws are in:** the nozzle is also the cartridge's aft lock.

### 2C — Nozzle Servo Drive (F1-B bellcrank, owner decisions 2026-09-28 and 2026-11-22) — DRAFT, not bench-verified

The nozzle is **not** geared to the tilt pivot; that passive drive is retired. One KST CM07 servo
per nacelle sits in the dorsal-spine pocket forward of the nozzle housing and **pushes** the unison
ring toward 75 % through the F1-B chain: a 0.28 in (7.1 mm) horn, a 0.71 in (18.0 mm) link, a
bellcrank on a radial pivot pin, and a 0.52 in (13.2 mm) push rod whose ball sits in the ring
ear's **open cup** (`tools/nozzle64_f1_drive.py`, `nozzle_servo_f1b_params.scad`). The open cup can
only be pushed; nothing holds the ball in it, so a dead or seized servo cannot hold the nozzle
closed. A Dyneema spring cord in the ring's rim groove returns the ring to the 105 % stop
(plan 2026-09-28-001 KTD3). The gateway that reads the AK7455 schedules the servo on measured tilt
angle (`docs/NOZZLE_DRIVE_TRADE.md`). The pull-only slotted link and torsion spring of earlier
drafts are retired: a seized pull link can block the ring from opening.

**Parts** (per nacelle): KST CM07 (`SERVO-KST-CM07`); printed bellcrank and spine cover (Phase 0);
bellcrank pivot, Ø2 × 12 mm steel dowel (`PIN-2X12-BELLCRANK`); #2-56 threaded rod with 2 × #2-56
ball links for the link and the push rod (`HW-NOZ64-LINKAGE`); #1-72 UNF × 3/16 in SHCS and a
0.15 × 0.15 × 0.047 in (3.8 × 3.8 × 1.2 mm) steel nut plate, drilled #53 and tapped #1-72
(`SCREW-172-SHCS-CM07`, `NUTPLATE-172-CM07`); 301 stainless spring tab, 0.015 × 0.24 in
(0.381 × 6 mm) (`TAB-SS-CM07`); 2 × #2-56 cover screws and 2 × #2-56 brass heat-set inserts
(`SCREW-256-COVER-NSV`, `INSERT-256-BRASS-NSV`); 0.5 mm Dyneema SK75 spring cord (`CORD-NOZ64-SPRING`).

1. **Prepare the pocket.** Heat-set the two #2-56 cover inserts in the two cover bosses at az 300°.
   Set the tapped nut plate in the slot under the **aft** lug seat. Press the bellcrank pivot dowel
   into its floor boss.
2. **Seat the servo.** Lay the CM07 in the dorsal-spine pocket. Aft lug: one #1-72 SHCS from above
   through the lug and the clearance hole into the nut plate (no thread in the printed part).
   Forward lug: held down by the stainless spring tab, which is clamped under the forward cover screw
   at step 7. Lengths and torques UNVERIFIED.
3. **Fit the drive chain:** horn at its closed index, link, bellcrank on its pivot dowel, push rod.
   Every joint shall move freely through the full servo sweep.
4. **Set the rod ball in the ring ear's open cup.** The rod pushes the ring toward 75 % only.
5. **Fit the spring cord** in the ring's rim groove, knotted at the ear and looped round the
   housing's anchor rib. Turn the ring by hand to each end and confirm the ring's stop tab meets both
   ends of its pocket.
6. **Fail-safe check:** with the servo unpowered, move the ring to 75 % by hand and release it.
   The cord shall lift the ball out of the cup and return the ring to the 105 % stop every time.
7. Route the servo lead to the nacelle harness port. Fit the spine cover: slide its forward tongue
   under the skin lip, then fit the 2 × #2-56 screws into the inserts, the forward one through the
   spring tab.

> **CAUTION:** Never test the nozzle schedule with the EDFs spinning until the gateway's fault
> logic (105 % command, then load-switch trip) has been verified on the bench.

Metric parts in Theme N:

> **NOTE:** These Theme N parts are metric while the project rule is SAE (AGENTS.md §5): the hinge
> and follower dowels (`PIN-3X18`, `PIN-2X4`), the bellcrank and brake dowels, the encoder's M2 brass
> screws and the pinion's ISO 8752 spring pin. Only the QF2822 and gearmotor screws are named
> exceptions. An SAE substitution review is open (WBS NAC-64-SAE-PINS).

### 2D — Nacelle Final Check

- [ ] Trunnion bearings spin freely; retaining ring snug and witness-marked; 3 brass screws
  fitted, magnet check passed; flange bond cured
- [ ] Port nacelle EDF rotation: **CCW** from intake; starboard: **CW** from intake
- [ ] Both stages spin by hand with no rub; stage-2 cartridge seated on its bore step, **not bonded**
- [ ] All four ESCs connected; all eight covers (4 per nacelle) seated flush with every screw fitted
- [ ] Nozzle opens and closes smoothly between 75 % and 105 %; flaps lap evenly; stop tab reaches both pocket ends
- [ ] Spring cord returns the unpowered nozzle to the 105 % stop
- [ ] Nozzle module retained: 2 × #2-56 button-head screws through the pod ears into the housing inserts

---

## Phase 3 — Tilt Mechanism

**Goal:** Both wings clamped into the hull, the encoder and tilt shaft fitted, both nacelles hung on
their spar stubs and driven through the cargo-bay worm drive. Pin brakes engage, and both sides
track to the encoder.

**DRAFT — not bench-verified.** Sources: `docs/TILT_ACTUATOR_SELECTION.md`,
`docs/TILT_DRIVE_CONTROL_SPEC.md`, `docs/TILT_SPAR_ANALYSIS.md`,
`docs/SPAR_COLLAR_DECISION_BRIEF.md` §8.5, `nacelle_trunnion_64mm.scad` (assembly order).

### Materials Needed — Phase 3

The printed tilt-drive parts were fitted in Phase 1 step 6.

| Item | Qty | BOM ref |
| --- | --- | --- |
| #4-40 UNC × 1/2 in SHCS, alloy steel, spar clamp | 4 | `SCREW-440-SHCS-SPAR` |
| Pololu 20D 25:1 CB 6 V gearmotor | 2 | `GM-TILT-20D` |
| M2.5 × 6 mm screw, gearmotor face (named exception: the gearmotor's own M2.5 threads) | 4 | `SCREW-M25-GM-TILT` |
| #4-40 set screw (worm on the gearmotor shaft, wheel on the tilt shaft) | 4 | `SETSCREW-440-TILT` |
| Tilt controller (Open-Secure-ESC brushed build) | 2 | `OSESC-TILT-TC` |
| Pull solenoid, brake | 2 | `SOL-TILT-BRAKE` |
| 3 A mini blade fuse (one per tilt path) | 2 | `FUSE-TILT-3A` |
| 4 mm steel tilt shaft | 2 | `SHAFT-TILT-4MM` |
| Flanged bronze bushing 4 × 8 × 5 mm | 4 | `BUSH-TILT-4MM` (seats OPEN, Phase 1 step 6) |
| Machined 14T tilt pinion | 2 | `PINION-TILT-14T` |
| ISO 8752 Ø1.5 × 8 mm slotted spring pin, pinion to shaft | 2 | `PIN-SPRING-15X8` |
| AK7455 tilt-encoder PCB | 2 | `SKIPPER-TILT-ENC-PCB` |
| M2 × 6 mm **brass** pan-head screw, encoder PCB | 4 | `HALL-SCR-M2-BRASS` |
| Brass hard-stop sleeve, 3/16 in OD × 0.21 in, on the tilt shaft | 2 | `SLEEVE-TILT-STOP` |
| Nylon keeper line, 0.065 in × 4.0 in (string-trimmer line size) | 2 | `KEEPER-WIRE-NAC64` |
| Medium-strength threadlocker; ball-end hex driver for #4-40 | — | — |

### Installation

1. **Clamp each wing into the hull.** Enter the wing + spar sub-assembly (Phase 1 step 5) through the
   wing-root flange into the hull's spar socket boss until the wing root seats on the flange. From
   forward, reaching in through the belly service panel with a ball-end hex driver, fit 2 × #4-40 ×
   1/2 in SHCS per side through the forward clamp ear into the brass inserts in the aft ear. Put
   medium threadlocker on the threads. Tighten evenly to **2.7 lbf·in (0.3 N·m), ASSUMED**
   (`docs/SPAR_COLLAR_DECISION_BRIEF.md` D4; the slip and torque coupon has not been run). The screws
   are captive in the forward ear: when loosened they stay in the ear and do not fall into the duct.
   Confirm the spar-passage seal (Phase 1 step 5) is in place.
2. **Fit the tilt encoder** before the nacelle goes on: the board sits in the wing-tip pad, 0.06 in
   (1.5 mm) from the trunnion magnet, and is reachable only with the nacelle off. Screw the
   `SKIPPER-TILT-ENC-PCB` into the pad pocket with 2 × M2 **brass** screws (never steel: ferrous
   fasteners corrupt the angle) and route its lead through the wing's encoder conduit per
   `docs/TILT_ENCODER_WIRING_EMI_SPEC.md`.
3. **Run the tilt shaft.** Press the bushings into their seats (**seats OPEN**, WBS
   NAC-64-TILT-BUSH). Run each 4 mm shaft from the cargo bay out through the hull and wing bores to the
   wing tip. Slide the 40T wheel (`tilt_actuator_wheel.stl`) onto the inboard end, meshing it with
   the worm position, and lock it with its #4-40 set screw.
4. **Fit the stop sleeve, then the 14T pinion.** Slide one brass hard-stop sleeve
   (`SLEEVE-TILT-STOP`, 3/16 in OD × 0.21 in) onto the outboard end of the shaft so it sits
   against the wing-tip pad; it stays loose on the shaft. Then fit the 14T pinion on the outboard
   end of the shaft. Cross-drill pinion and shaft together for one ISO 8752 Ø1.5 × 8 mm slotted
   spring pin at mid-face (`wing_tilt_pinion.scad` "Retention"), and drive the pin.
5. **Bond the wing-tip fairing first** (`wing_tip_fairing_<side>.stl`) to the wing tip behind the
   tilt collar, before the nacelle goes on. It is fixed to the wing and does not tilt. Its two
   inward ribs (the keeper ribs, on its aft half) must sit square to the spar. Adhesive UNVERIFIED
   (BOM note: "bonds to the wing tip").
6. **Hang the nacelle.** Slide the nacelle (with its trunnion, Phase 2) onto the wing's spar stub,
   through the fairing's bore, meshing the pinion with the trunnion's 50T ring gear. The trunnion's
   pilot spigot lands 0.012 in (0.3 mm) off the wing-tip pad, which sets the 0.06 in (1.5 mm)
   encoder air gap. The bearings slide on the stub; nothing is bonded to the spar.
7. **Fit the keeper line (R-E; WBS NAC-64-TRUN-AXIAL).** Line the groove in the pod collar's
   keeper band up between the fairing's two ribs. Push the 0.065 in nylon line
   (`KEEPER-WIRE-NAC64`, 4.0 in) in tangentially from the top front of the collar, round the aft
   half, until it comes out at the bottom front. Melt each end into a small bulb (a soldering iron
   tip) outside the fairing's front edges so it cannot walk out. The nacelle shall now have no end
   play on the spar and shall still tilt freely. **To remove the nacelle:** cut one bulb off, pull
   the line out, slide the nacelle off the spar.
8. **Mount the gearmotor.** Fit the worm (`tilt_actuator_worm.stl`) on the gearmotor's D-shaft with
   its #4-40 set screw on the flat. Mount the gearmotor on the bracket with 2 × M2.5 × 6 mm screws
   through the face plate, meshing the worm with the wheel. Wire the motor and the brake solenoid
   through the tilt path's 3 A fuse to its tilt controller.
9. **Brake check:** with the motor unpowered, the brake pin shall lock the worm collar, and the
   nacelle shall not back-drive under hand load. The train is **not** self-locking, so the brake
   is what holds attitude.
10. **Sweep and calibrate.** The hard stops are the ends of the trunnion flange's shaft slot: the
    brass sleeve on the wing shaft touches them at −6° and +141°, 1° beyond the controller's soft
    limits (`docs/TILT_DRIVE_CONTROL_SPEC.md` §4; WBS NAC-64-TILT-STOPS). First, by hand with the
    brake released and the motor unpowered, rotate each nacelle to both stops: the sleeve, not the
    pinion or the bare shaft, shall touch each slot end, and the pinion shall stay in mesh. Then set
    the soft limits to −5° and 140°, command −5° → 90° → 140° and back, record the encoder zero at 0°
    (cruise), and run the in-situ zero and INL calibration with the bearings, shaft and pinion
    installed (`docs/TILT_DRIVE_CONTROL_SPEC.md` §7.5). The loop must never reach a stop in normal
    operation.

> **CAUTION:** The worm train is not self-locking. Never leave a nacelle unbraked and unpowered
> with a load on it. It will back-drive.

Before Phase 4:

> **CAUTION:** Phase 4 foam must not reach the spar passage, the clamp, the tilt-shaft bores or the
> bushings. Confirm every seal before the pour.

### Phase 3 Checks

- [ ] Both spar clamps tightened with threadlocker; screws captive in the forward ear
- [ ] Encoder boards fitted with brass screws; leads routed
- [ ] Pinion pinned to the shaft; wheel set screw tight on the shaft
- [ ] Both nacelles rotate freely on their trunnions with no grinding or wobble
- [ ] Keeper line fitted through the collar groove and fairing ribs, both ends bulbed; no end play
- [ ] Pin brake holds each nacelle against hand load with the motor unpowered
- [ ] Hard stops: the brass sleeve touches both flange slot ends (−6° and +141°) by hand
- [ ] Encoder reads 0° at cruise and tracks through the commanded −5° to 140° range
- [ ] Both nacelles synchronize to within 2° at 0° and 90°
- [ ] Nozzle schedule follows measured tilt (75 % at 0°, 105 % from 90° to 140°)

---

## Phase 4 — Hull Foam Pour + Close-up

**Goal:** Structural foam cured throughout hull interior; all void formers removed; hull rigid.

### Pre-Pour Final Checklist

- [ ] All PTFE conduits routed — pull strings accessible at both ends
- [ ] All bay standoffs installed
- [ ] Cargo hard points installed
- [ ] SMA bulkhead pass-throughs installed
- [ ] EPS void formers waxed (2 coats) and seated
- [ ] Nacelle bays and pivot housings masked OFF — do not foam
- [ ] Servo mount brackets clear of foam path

### Pour Sequence

Mix and pour per X-30 datasheet (2:1 ratio by volume, 2-min pot life, 4× expansion).
Pour from aft forward in three shots to control expansion direction:
1. Rear bay (aft of Panel E)
2. Mid bays (D + C)
3. Forward bays (B + A)

**Allow 24 h full cure before opening or removing void formers.**

After cure:
- Remove EPS void formers
- Wipe bay walls with IPA to remove wax film
- Verify foam did not intrude into access panel bays, cargo bay, or conduit runs
- Test all 8 pull strings — should still move freely

---

## Phase 5 — Minimum Viable Flyer (CN1 + FC1 + CN2 + FC2)

**Goal:** ★ **FIRST FLIGHT** with 4-node avionics — full VTOL hover using nacelle EDFs only.

> **Pre-shift record — superseded 2026-11-16 (the tail EDF and RCS are installed in Phase 5).** Aft EDF not installed. The 55mm fuselage EDF is deferred to former Phase 11. The 4 nacelle EDFs
> (XFly Galaxy X5, 2.73 lbf / 1,240 gf each, 90% additive via stator = 4.91 lbf (2,232 gf)/nacelle × 2 = 9.84 lbf (4,464 gf) total)
> deliver nacelle T/W ≈ **1.61** at the Phase 5–10 AUW of 6.10 lbm (2,768 g) — **sufficient for full VTOL
> hover**. Former Phase 11 adds the rear EDF for forward-flight (cruise) thrust and RCS attitude authority — it
> fires aft through the canonical nozzle and does not boost hover (former Phase 11 hover T/W ≈ 1.43).

### Node Install Order

Install **CN1 + FC1** in Bay A (nose) through its roof hatch, **CN2 + FC2** in Inara's shuttle / Bay B (dorsal fwd).

<a id="bay-a-nodes"></a>

**5A — Bay A (CN1 + FC1).** **DRAFT — not bench-verified.** Each node is one PocketBeagle 2
Industrial on one cape. The capes need 0.071 in (1.8 mm) corner holes.

1. **Build each node on the bench.** Lay the cape on the plate posts, outer face down: TACCO on
   `bay_a_cn1_carrier`, Pilot on `bay_a_fc1_shelf`. Put four #0-80 nuts in the plate and fit four
   #0-80 × 5/16 in socket head screws.
2. **Plug on the PB2-I,** then tie it down with two lacing ties, each around both boards and under its
   lugs in the plate edge. The tie tape is not selected (WBS NODE-PB2-TIE).
3. **CN1 first.** Hold it nose up, on end, over the hatch opening. Lower it, level it as it comes
   down 1.4 in (36 mm) aft of its seat, then slide it forward under the drawer lip. Fit two #2-56
   screws at the aft tab.
4. **FC1 second.** Lower it tail first with the nose about 39° up. Level it as it settles on the four
   bosses, then fit four #2-56 screws.
5. **Connect the leads** and check that nothing lies on the gasket.
6. **Close the hatch:** set the cover straight down and fit six #2-56 screws.

*To remove:* the same steps in reverse, with the leads unplugged. FC1 always comes out before CN1.
The Observer stays in place. `tools/bay_a_way_out.py` holds both paths.

*Check:* neither node moves when pushed by hand, and no lead is pinched by FC1's shelf.

> **CAUTION:** Plug the PB2-I on after the four board screws are in, and fit its two ties. Pin
> friction alone may let it leave the cape, which can damage both boards.

**For the other bays** (pre-shift steps, not yet re-audited; use the Theme H node hangers):
1. Seat TACCO (CN node) on floor standoffs (M2.5 × 6mm). 4 screws.
2. Seat Pilot (FC node) on 20mm inter-cape standoffs above TACCO. 4 screws.
3. Plug 72-pin expansion connector between PB2-I and Cape.
4. Connect CAN FD, RS-485, 1553, ETH chain connectors per bus harness.
5. Connect ESC DSHOT signal leads to Pilot PRU-ICSS header.
6. Connect the two tilt controllers (`OSESC-TILT-TC`, DRV8874-Q1 brushed drive) to the bus, each with its gearmotor and brake solenoid on its own `FUSE-TILT-3A` feed. Connect the two nozzle servos to their gateway. The 4 RCS valve servos are former Phase 11.
7. Connect GPS patch antenna coax to Pilot GPS header. Mount GPS patch antenna on hull dorsal surface at nearest bay location.

### ESC Assignment — Cross-Nacelle Redundancy

ESCs are split across FC1 and FC2 so that each flight controller drives **one EDF per nacelle**.
If either FC fails, the surviving FC retains 50% thrust in both nacelles — the aircraft can still
hover rather than losing one nacelle entirely.

| ESC | EDF | Nacelle | Position | Controlled by |
| --- | --- | ------- | -------- | ------------- |
| ESC1 | Stage 1 (fore) | Port | pod Z 30.5–103.2 mm | **FC1** |
| ESC2 | Stage 2 (aft) | Port | pod Z 104.2–176.9 mm | **FC2** |
| ESC3 | Stage 1 (fore) | Starboard | pod Z 30.5–103.2 mm | **FC1** |
| ESC4 | Stage 2 (aft) | Starboard | pod Z 104.2–176.9 mm | **FC2** |
| ESC5 | tail EDF (pre-shift: 55mm rear EDF) | Fuselage | — | **SUPERSEDED — first build (Phase 5, TEDF-16)** |

> **Failure mode (nacelles only):** FC1 loss → FC2 holds ESC2 (port aft) + ESC4 (stbd aft).
> FC2 loss → FC1 holds ESC1 (port fore) + ESC3 (stbd fore). Half-thrust in both nacelles either way.
> Pre-shift: ESC5 and the Panel F 50A ESC were not installed until the former Phase 11. Now the tail EDF's speed controller (OSESC-TAIL-1) is installed forward in the cargo duct in Phase 5 (TEDF-16).

### Wiring Connections for 4-Node Minimum Build

| Signal | From | To | Via |
|--------|------|----|-----|
| ESC1 DSHOT (port EDF1) | Pilot FC1 PRU Ch.0 | ESC1 | Conduit Shepherd's room (Bay A) → port wing root |
| ESC3 DSHOT (stbd EDF1) | Pilot FC1 PRU Ch.1 | ESC3 | Conduit Shepherd's room (Bay A) → stbd wing root |
| ESC2 DSHOT (port EDF2) | Pilot FC2 PRU Ch.0 | ESC2 | Conduit Inara's shuttle (Bay B) → port wing root |
| ESC4 DSHOT (stbd EDF2) | Pilot FC2 PRU Ch.1 | ESC4 | Conduit Inara's shuttle (Bay B) → stbd wing root |
| ESC5 / tail EDF | — | — | **SUPERSEDED — first build (Phase 5)**; the controlling node is assigned at G1 (NFP-TEDF-2 / OD-22) |
| Nacelle tilt drive (port) | Tilt controller, bus-networked | 20D gearmotor + brake solenoid | Fused tilt feed `F_TILT_P` |
| Nacelle tilt drive (stbd) | Tilt controller, bus-networked | 20D gearmotor + brake solenoid | Fused tilt feed `F_TILT_S` |
| 4× RCS valve servos | — | — | **SUPERSEDED — first build (Phase 5, TEDF-11)** |
| CAN FD bus | CN1→FC1→CN2→FC2 | Ring (open at FC2 end) | CAN conduit, 120Ω term at CN1 |

### Firmware Flash

1. Flash OS image (Debian/Ubuntu for AM6254) to each PB2-I via USB-C to eMMC.
2. Flash Rev N PID governor firmware binary to M4F coprocessor on each FC node.
3. Upload via CN1 MAVLink → ETH ring → TPM-verified flash on FC1, FC2.
4. Verify `GOV_STATE = NORMAL` on all active ESCs via MAVLink.

### Pre-Flight Checklist

- [ ] All 4 nacelle EDFs spin-tested on bench with correct rotation direction
- [ ] Both tilt drives move smoothly through the commanded −5° to 135° range; pin brakes hold with motors unpowered
- [ ] Nozzles follow the measured-tilt schedule (75 % at 0°, 105 % from 90° to 140°); unpowered spring return reaches 105 %
- [ ] CAN FD bus: all 4 active nodes heartbeat visible in MAVLink
- [ ] GPS lock achieved on all 4 FC nodes (CN1/CN2 may relay for minimum flight)
- [ ] FAA registration applied
- [ ] Battery C-rating confirmed for peak draw
- [ ] *(Pre-shift note, superseded 2026-11-16: the tail EDF, 4× RCS valves and the tail speed controller are Phase 5 items; follow `graphical-build-guide/flight-phases/WBS.md` §Phase5)*

### First Flight Protocol

**Tethered hover test first — nacelle EDFs only (T/W ≈ 1.61).**

> **WARNING:** Keep all personnel clear of the nacelle intakes/exhausts and the tether radius
> before applying throttle. Spinning EDFs and a tethered airframe under power are a bodily
> injury hazard if the tether fails or someone enters the thrust path.

1. Secure tether lines to belly hard points. 11.0 lbm (5 kg) breaking strength minimum, 9.8 ft (3 m) length.
2. Bring up on throttle to 30% with nacelles at 90° (hover position) — verify all 4 EDF sounds and lift response.
3. Increase to 60% — verify stable hover and altitude-hold authority on tether.
4. Verify each nacelle nozzle reaches 105 % at 90° tilt on its servo schedule.
5. **Only after 3 successful tethered hover passes:** proceed to free hover at 1 m AGL.
6. Free hover: altitude hold ±0.3 m for 30 s; yaw response; then nacelle transition forward flight circuit.

> **CAUTION:** Rolled (one-skid-first) hard landing. Each aft skid is sized to share a
> nose-high 4 ft drop *with the other skid and the aft gear*. If the aircraft touches down
> rolled, so that one skid takes the strike alone, that skid can be driven past its ultimate
> strength (about 355 lbf, 1.27 × ultimate, conservative pitch-only estimate) and **fracture
> at the ring root**. The tail cross member and hull can then touch the ground. Inspect both
> skids, the ring root and the ventral strut pads after any rolled or hard landing, and
> replace a cracked skid frame before the next flight. Avoid rolled touchdowns until the
> I_roll re-analysis (WBS §0.12) sets a roll-attitude limit.

---

## Phase 6 — Full 8-Node Architecture

**Goal:** All 8 nodes installed, full ring redundancy, obstacle avoidance operational.

Install **CN3 + FC3** in River's room / Bay C (dorsal aft), **CN4 + FC4** in Simon's medbay / Bay D (aft service). Same procedure as Phase 5 for each bay.

Connect remaining CAN FD / RS-485 / 1553 / ETH ring segments (CN3→FC3→CN4→FC4). Terminate CAN FD bus at FC4 (120Ω).

Install 12× ToF sensor array:

- Array A sensors on FC3 (River's room / Bay C): S1A, S3A, S4A, S5A, S6A, S2A
- Array B sensors on FC1 (Shepherd's room / Bay A): S1B, S3B, S4B, S5B, S6B, S2B

Verify full obstacle avoidance in firmware (dual-redundant arrays — A and B cover identical fields, any single FC failure leaves full coverage on the other).

---

## Phase 7 — Cargo System

There are no cargo doors. The belly is closed by one service panel with captive quarter-turn fasteners (TEDF-10; built in S48 and S49), and the winch mounts on that panel.

1. Assemble the winch on the bench: both pedestals, the 3/8 in steel tube in its two bearings, the spool between its two clutch linings, the ratchet ring, pressure plate, springs and collar, the pawl and its spring, the solenoid, the spool angle board and the keeper bar. **The tube shall be held at both pedestals; never hang the spool off the servo.**
2. Bolt the pedestals and the fairlead through the panel onto their backing plates.
3. Wire the STS3032 servo bus, the solenoid, the spool angle board and the load cell (LC-ADC board, WBS CARGO-LC-01) to the cargo-bay CAN-PERIPH-GW, not to TACCO. Use the latched quick-disconnect lead so the panel can come off.
4. Set the clutch with shims to shed at 1.80 lbf (8.0 N), checked with a hanging weight. The pawl spring sets no load.
5. Test pay-out and retrieval with an 8 oz (227 g) dummy load.

Ref: `docs/CARGO_WINCH_SPECIFICATION.md`.

---

## Phase 8 — Finishing

1. **Decals and paint.** Airbrush or hand-paint hull sections in Serenity's distinctive brown. Panel lines with thin pilot.
2. **NAV lights.** Port = red, starboard = green, aft/top = white strobe
   [REF-FAA-003 §91.209(a)] / [REF-ICAO-001 Ch.3 §3.1.9]. Wire to TACCO CN4 GPIO.
3. **FAA registration.** Display on hull exterior per 14 CFR Part 48 §48.205(b)(1)
   [REF-FAA-001 §48.205] — minimum 3 in (76 mm) characters, clearly visible.
   Replace N00000 on decal sheet with your FAA-issued number.
   Note: 14 CFR Part 47 applies to manned aircraft; the applicable UAS regulation is Part 48.
4. **Firmware security provisioning.** Program TACCO CPLD write-blocker (ATF16V8BQL). Provision SLB9672 TPM 2.0 endorsement keys on all 8 nodes. Keys cannot be regenerated without physical node replacement.
5. **Weight and balance.** Measure actual AUW with battery. CG should be at 40–45% of hull length from nose. Adjust battery position in cargo bay for trim if needed.
6. **Documentation.** Log all configuration in `governor_config.h`. Archive MAVLink parameter file. Photograph completed build for insurance / forensic baseline.

---

## Structural Specifications Summary

| Component | Spec | Analysis |
|-----------|------|----------|
| Wing spar | Fixed, bonded CF tube 20 mm OD × 18 mm ID (`SPAR-CF-20X16`, Rev T1) | `docs/TILT_SPAR_ANALYSIS.md` §3.6; root joint splits shear (socket) and moment (bonded root flange), `docs/structural_analysis.md` §7.3 |
| Keel | CF flat bar 6×3mm | Carries fuselage bending; adequate for 24-inch hull at <5g maneuver |
| Tilt bearings | 2 × 6804ZZ per trunnion (20 × 32 × 7 mm, C0r 2.45 kN [REF-BRG-002]), concentric with the spar | The load per bearing in `docs/NACELLE_64MM_VERIFICATION.md` §5b was computed for the retired 6704ZZ pair; re-run it for the 6804ZZ stack (WBS NAC-64-TRUN-C0) |
| Foam fill | 2 lb/ft³ closed-cell PU | Provides hull rigidity, crash absorption; adds ~0.397 lbm (~180 g) to total AUW |
| Tilt drive | Pololu 20D 25:1 + six-start worm / 40T wheel + 14T/50T trunnion stage, solenoid pin brake | Train is **not** self-locking; the brake holds attitude. Sizing: `docs/TILT_ACTUATOR_SELECTION.md`, `docs/NACELLE_64MM_VERIFICATION.md` §5b |
| Nacelle shell | SLS DuraForm PA CF, fully dense (REF-MAT-015) | Margins re-pointed to PA CF design values (`tools/sls_materials.py`, 0.5 Z knockdown ASSUMED) |

---

## Blender Script Reference

> **Fuselage shell source — Rev R1 canonical (Blender pipeline, supersedes SCAD regen).**
> The four 2 mm hollow fuselage shells (head, cargo, middle, rear) are NO LONGER
> regenerated from OpenSCAD.  Their **authoritative canonical sources** are the
> Blender-derived, repaired STLs in `airframe/blender-scripts/files-hollowed-24in/`
> (`head_shell24_2mm_repaired.stl`, `cargo_sect_shell24_2mm_repaired.stl`,
> `middle_shell24_2mm_repaired.stl`, `rear_shell24_2mm_repaired.stl`).  To (re)publish:
> (1) edit/copy the source in `airframe/blender-scripts/files-hollowed-24in/`;
> (2) copy it to `airframe/stls/fuselage/` (or `fuselage/cargo/` for cargo);
> (3) run `python3 tools/bake_hull_frame.py` to bake hull-frame coords + header marker;
> (4) verify Z-range/watertightness before committing.  The SCAD shell files
> (`s_head_shell24.scad`, `s_middle_canonical_shell24.scad`,
> `s_rear_neck_intake_shell24.scad`, `cargo_sect_shell24.scad`) are **secondary
> references only** (cargo SCAD still sources interior boss geometry pending the
> §1.1.1.0a merge).  See `airframe/AGENTS.md` "Blender Pipeline" and
> TODO.md §1.1.1.0a.

| Script / File | Tool | Purpose | Output |
|---------------|------|---------|--------|
| `airframe/blender-scripts/files-hollowed-24in/` → `tools/bake_hull_frame.py` | Blender + bake | **Canonical** 2 mm hollow fuselage shells (head/cargo/middle/rear) | `*_shell24_2mm_repaired.stl` (baked, hull-frame) |
| `blender_shells_v3.py` | Blender | *(legacy)* hollow/scale hull STLs to 24" — superseded by the canonical Blender sources above | `*_shell24.stl` (all hull sections) |
| `blender_nacelle_integrated_v1.py` | Blender | Generate nacelle shells with integrated stators | `s_eng_left_stator_shell24.stl`, `s_eng_right_stator_shell24.stl` |
| ~~`blender_intake_cut.py`~~ | ~~Blender~~ | ~~Cut 120mm belly intake in s_middle~~ | **Superseded** — belly scoop removed in Rev N; use canonical middle shell instead |
| `blender_nozzle_gen.py` | Blender | Generate nacelle iris nozzle petals and rings | `nacelle_nozzle_petal.stl`, `nacelle_nozzle_ring.stl` |
| `serenity/stl/middle_canonical_shell24.scad` | OpenSCAD | Canonical middle fuselage shell (belly restored) | `middle_canonical_shell24.stl` |
| `deferred/aft-edf/openscad/rear_neck_intake_shell24.scad` | OpenSCAD | Rear neck shell with reduced-area scoop windows (55mm EDF) *(former Phase 11 — regen)* | `rear_neck_intake_shell24.stl` |
| `deferred/aft-edf/openscad/neck_intake_frame.scad` | OpenSCAD | CF-PETG structural intake frame ring (55mm) *(former Phase 11 — regen)* | `neck_intake_frame.stl` |
| `deferred/aft-edf/openscad/aft_edf_plenum.scad` | OpenSCAD | Plenum: 55mm EDF inlet + 4 RCS bleed taps *(former Phase 11 — regen)* | `aft_edf_plenum.stl` |
| `deferred/aft-edf/openscad/rear_nozzle_canonical.scad` | OpenSCAD | Fixed canonical elliptical tail nozzle (2.06×1.76 in) *(former Phase 11 — new)* | `rear_nozzle_canonical.stl` |
| `deferred/aft-edf/openscad/rcs_thruster.scad` | OpenSCAD | RCS bleed-jet nozzle + manifold + valve bracket *(former Phase 11 — new)* | `rcs_thruster_nozzle.stl`, `rcs_distribution_manifold.stl`, `rcs_valve_bracket.stl` |

Blender scripts run headless: `blender --background --python <script>.py`  
OpenSCAD STLs: `openscad -o <output>.stl <file>.scad`

---

---

## Phase 9 — Performance Tuning and Flight Envelope Expansion

**Goal:** Optimise PID governor, characterise real-world thrust and endurance, and expand the
demonstrated flight envelope beyond Phase 5 minimums.

**Dependency:** Phase 6 (all 8 nodes + ToF OA) and Phase 7 (cargo) complete.

1. **Thrust stand calibration** — bench-test all 4 nacelle EDFs with production ESCs; run
   `airframe/scripts/governor_cal.py`; record actual `EDF_THRUST_K` values; update `governor_config.h`.
2. **PID hover tuning** — in-flight trim with all 8 nodes active; target altitude hold ±0.15m,
   attitude hold ±2° in calm air.
3. **Nacelle transition refinement** — sweep rate and cross-axis coupling; target altitude
   excursion ≤0.5m during 90°→0° nacelle sweep.
4. **Endurance baseline** — hover or slow forward flight until 3.7V/cell battery cutoff;
   record flight time and battery degradation.
5. **Cross-wind test** — demonstrate stable forward flight in ≥10 kt (5.1 m/s) crosswind.

**Phase 9 pass criteria:**
- [ ] Measured nacelle-only T/W ≥0.55 on thrust stand
- [ ] Hover / slow-speed altitude hold ±0.15m for 60 s
- [ ] Nacelle transition altitude excursion ≤0.5m
- [ ] Endurance ≥6 min under nacelle-only power
- [ ] All 8 CAN FD node logs verified

---

## Phase 10 — Advanced Autonomy and Long-Range Operations

**Goal:** Validate extended autonomous missions, multi-link communication redundancy, and
regulatory readiness for real-world deployment.

**Dependency:** Phase 9 complete.

1. **Multi-link failover mission** — fly 5-waypoint mission; disable each radio link in sequence
   (SiK → LoRa → Wi-Fi → 49 MHz Commo); verify mission continues on surviving link.
2. **10-waypoint autonomous mission** — full mission at ≤120m AGL including obstacle avoidance halts.
3. **Autonomous cargo delivery** — takeoff → transit → deploy payload at waypoint → return → land;
   cradle auto-latched on return.
4. **Simulated node failure in flight** — cut one FC node; verify remaining nodes maintain flight ≥30s; RTL.
5. **Emergency RTL validation** — disable all links; verify RTL within 5s of link loss, lands within 3m of home.
6. **Regulatory documentation review** — FAA Part 107 [REF-FAA-002] Remote Pilot Certificate
   current; FAA Part 48 [REF-FAA-001 §48.205] registration number visible on hull exterior;
   pre-flight checklist signed; flight area LAANC authorised.

**Phase 10 pass criteria:**
- [ ] Mission completes on any single surviving radio link
- [ ] 10-waypoint mission completed without intervention
- [ ] Autonomous cargo delivery within 2m of target
- [ ] Node failure: sustained flight ≥30s; correct RTL
- [ ] RTL on link loss: lands within 3m of home point
- [ ] All regulatory documentation current and on file

---

## Former Phase 11 — Aft EDF Integration *(pre-shift record; superseded 2026-11-16, now Phase 5)*

> **Superseded.** The steps below describe the pre-shift design (55 mm EDF, plenum, bleed taps, separate nozzle part). The current procedure is `graphical-build-guide/flight-phases/WBS.md` §Phase5; TEDF-16 rewrites this chapter.

**Goal:** Install the 55mm fuselage EDF, reduced-area intake, the fixed canonical elliptical tail
nozzle, and 4 EDF-fed RCS bleed-air thrusters — adding forward-flight (cruise) thrust and pitch/yaw
attitude authority. The rear EDF exhausts aft and contributes no hover lift.

**Dependency:** Phases 0–10 complete and proven in flight.
**Design files:** `deferred/aft-edf/` — see `deferred/aft-edf/README.md` for full detail.
**NOTE (Rev R1 redesign):** the 120mm SCAD/STLs in `deferred/aft-edf/` are superseded. All rear-EDF
geometry shall be regenerated for the 55mm fan, the canonical nozzle, and the RCS system before fabrication.

> This phase was deferred per the project design philosophy: *"The large fuselage EDF is now an
> optional addition once everything else works."* (root AGENTS.md)

### 11A — Procurement

| Item | Qty | Approx. Cost |
|------|-----|-------------|
| 55mm 6S EDF (~1,500 gf) | 1× | ~$35–55 |
| 50A 6S BLHeli32 ESC | 1× | ~$18–28 |
| SG90-class proportional valve servo (RCS) | 4× | ~$12 |

### 11B — Intake Frame and Plenum (regenerate for 55mm + RCS)

1. **Regenerate and print** `neck_intake_frame.stl` from `deferred/aft-edf/openscad/neck_intake_frame.scad`
   (CF-PETG, 0.15mm, 40% gyroid, 4 walls) — sized for the 55mm intake area.
2. **Regenerate and print** `aft_edf_plenum.stl` from `deferred/aft-edf/openscad/aft_edf_plenum.scad`
   (PETG, 0.20mm, 20% gyroid) — 55mm EDF inlet + 4 RCS bleed taps.
3. Remove temporary window covers from rear neck hull section.
4. Dry-fit intake frame into the reduced-area scoop windows (tongues ~0.2mm clearance); verify lip orientation (forward, nose-ward).
5. Bond with West System 105/206; cure 24h. Fillet all joints; cure 2h.
6. Dry-fit plenum against intake frame exits; bond and fillet; cure 2h.
7. Pressure-test: shop-vac one scoop — confirm draft at the 55mm EDF inlet and all 4 RCS bleed taps, no joint leaks.

### 11C — 55mm EDF Installation

1. Bench-test EDF (correct rotation, no vibration). Verify fan rotation direction before installation.
2. Install EDF retaining ring at station ~430mm inside Panel F. Bond; cure 1h.
3. Seat EDF in plenum 55mm inlet; press to retaining lip; bond with 4 dabs slow-cure epoxy.
4. Route motor leads to 50A ESC in Panel F bay; route DSHOT signal lead forward to FC2 PRU Ch.2.
5. Bond 50A ESC in Panel F bay (foam tape + cable tie). Cure 2h before thrust application.

### 11D — Canonical Nozzle + RCS Thrusters

1. Generate and print `rear_nozzle_canonical.stl` (fixed canonical elliptical tail nozzle, 2.06×1.76 in exit; CF-PETG).
2. Bond the canonical nozzle to the tail-cone exit at Panel F aft, blending into the canonical hull outer mold line. **Fixed — no moving petals, no servo.**
3. Generate and print `rcs_distribution_manifold.stl` (×1), `rcs_thruster_nozzle.stl` (×4), `rcs_valve_bracket.stl` (×4).
4. Bond the RCS manifold to the 4 plenum bleed taps; route bleed ducts to the 4 RCS jet stations.
5. Install 4× SG90-class proportional valves on their brackets; link each to its bleed duct.
6. Calibrate RCS valves: 0% = closed, 100% = full bleed jet. Map 2 jets to pitch, 2 to yaw.

### 11E — 49MHz Antenna Upgrade

1. Bond permanent aft 49MHz (Part 15 §15.235) wire post to the top of `rear_nozzle_canonical.stl` (5-min epoxy).
2. Remove temporary aft post from ~580mm hull station.
3. Restring 49MHz top wire (~470mm full span) from forward post to nozzle aft post; ~20g tension.

### 11F — Software and Commissioning

1. Enable ESC5 in FC2 firmware (PRU Ch.2 BDSHOT); configure `EDF_THRUST_K` for the 55mm motor.
2. Add the 4 RCS proportional-valve channels to the attitude-control mixer (2 pitch + 2 yaw); calibrate authority.
3. Verify all 5 ESC heartbeats on CAN FD; confirm FC2 cross-drive on single-FC failure scenario.
4. Run `governor_cal.py` bench calibration for ESC5; update `governor_config.h`.
5. **Bench RCS test** — confirm pitch/yaw authority from the 4 bleed jets at cruise throttle.
6. **Forward-flight thrust test** — rear EDF at 60% throttle; verify forward thrust and ESC temps ≤70°C. **Do not use the rear EDF for hover lift.**

### Former Phase 11 Checks (pre-shift)

- [ ] All regenerated rear-EDF STLs pass mesh watertightness verification
- [ ] Intake frame tongues fully seated; shoulder flanges bonded flush; no gaps
- [ ] Plenum + RCS manifold pressure-test passed — draft at EDF inlet and all 4 RCS jets; no leakage
- [ ] EDF at station ~430mm, centerline ±2mm; rotation verified before sealing
- [ ] 50A ESC installed; ESC5 DSHOT signal to FC2 PRU Ch.2
- [ ] Canonical nozzle bonded flush to hull outer mold line; exit 2.06×1.76 in verified
- [ ] All 4 RCS valves calibrated; pitch/yaw authority confirmed on bench
- [ ] Permanent 49MHz aft wire post on canonical nozzle; top wire at full ~470mm span
- [ ] Forward-thrust test passed; rear EDF NOT used for hover; ESC temps ≤70°C
- [ ] All 5 ESC telemetry on CAN FD; ESC temps ≤70°C at cruise power

---

*Rev U refresh 2026-10-31 (first 24-inch build documented as Rev N, May 2026)*  
*Supersedes Rev M (18-inch, 80mm EDF, AM6254 upgrade)*  
*Former Phase 11 (Aft EDF): deferral superseded 2026-11-16 (first build, Phase 5)*
