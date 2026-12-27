# Serenity UAV — Airframe Subsystem

> **Pre-shift figures (note 2026-11-17).** This document predates the 2026-11-16 design shift (`docs/plans/2026-11-15-002-feat-ramp-intake-edf-cooling-plan.md`): the tail EDF (QX 64 mm) and the RCS are part of the first build (Phase 5). "Former Phase 11" below means the pre-shift aft-EDF configuration (55 mm or 120 mm EDF, 3,130 g design case). Its figures are history, not current values; current values are in `current-specification/auw_ledger.json` and the plan.

> [!NOTE]
> **Print process changed to FDM (owner 2026-12-19, issue #335; OD-26).** Flight-article parts are
> no longer SLS. SLS text below is the record until plan
> `docs/plans/2026-12-19-001-feat-fdm-reversion-plan.md` re-sizes, re-masses and re-documents each
> part for FDM (root `WBS.md` §0.16, root `AGENTS.md` §7).

**License:** CC BY-SA 4.0 — creativecommons.org/licenses/by-sa/4.0 (SPDX-License-Identifier: CC-BY-SA-4.0)
**Current design revision:** Rev U (2026-11-03, see `docs/WBS.md` §6.5 for changelog)
**Last updated:** 2026-12-05 (documentation reconciliation, issue #318)

> Structural design, 3D CAD, STL generation, and fabrication guidance for the Serenity UAV
> airframe: a 24-inch two-part SLS DuraForm PA CF (33% carbon-fibre-filled PA12) fuselage,
> carbon-fiber wings with tilt-drive nacelles, and integrated landing gear. This describes the
> adopted design (Rev U); hardware status is tracked in the WBS files, not here. Material and
> process rules: root `AGENTS.md` §7 and `docs/MATSPEC_SLS_PA_CF.md`.

## Current Status (design intent; updated 2026-12-05)

- **Hull:** two primary SLS prints, a one-piece head+cargo section and a one-piece
  middle+rear section, joined by one internal splice collar (root `AGENTS.md` §7). The four
  named fuselage regions (head, cargo, middle, rear) remain the design vocabulary; they are no
  longer four separate prints. Both published merged hulls are gzip tarballs under
  `stls/fuselage/` and carry the frame R2 header marker. Open hull work (the Bay A hatch mass
  basis, fit, sealing, and cooling gates) is tracked in `fuselage-mid/WBS.md` §1.1.1.4.0 and
  root `WBS.md`.
- **Tail EDF and cargo bay (design shift adopted 2026-11-16):** the tail EDF flies in the first
  build and draws its air through the fuselage. The cargo bay is a sealed duct with the doors
  fused shut and one belly service hatch; cargo rides externally on a sling and floor winch with
  the fairlead under the tilt pivot (`docs/plans/2026-11-15-002-feat-ramp-intake-edf-cooling-plan.md`).
  The earlier actuated clamshell doors, hinges, and latches are retired. Fit, sealing, thermal,
  and qualification gates are open.
- **RCS:** three jets, two upper (45° and 135°) and one ventral (270°, canted 25° aft)
  (owner decision 2026-11-18; `tools/rcs_jets.py`). Earlier four-jet figures are history.
- **TACCO envelope (2026-10-06):** the TACCO board grew to 60 × 35 mm, so the airframe
  stations were re-proved: nose Faraday tray 65 mm, cargo chin pouches 63 mm with a 1.5 mm
  static gap (`tools/cargo_layout_fit.py` Rev T5g), Simon's CN4 slot 63 mm
  (`tools/middle_layout_fit.py` Rev T6a). The printable STLs (`chin_node_shelf`,
  `simon_node_saddle`, `void_former_cargo_node_bay`, `head_shell24`) still need re-export
  (item TACCO-60); `tools/check_tacco_envelope_sync.py` reports them as pending.
- **Nacelles:** the 64 mm tandem-EDF nacelle (NAC-64-SERVO-01) is the Rev U nacelle; the 50 mm
  geometry (Rev S4c/S4d) is archived in `archives/rev-T-frozen.tar.gz`. A servo-driven variable
  nozzle was designed and fit-closed 2026-10-04, and a uniform ×1.06 enlargement through a
  single source was wired 2026-10-05. Pivot, CFD, mass/CG, and bench gates are open; current
  masses are in `current-specification/auw_ledger.json`.
- **Nozzle drive:** one sub-micro servo per nacelle (owner decision 2026-09-28) replaced the
  passive gear and linkage drives (`docs/NOZZLE_DRIVE_TRADE.md`).
- **Tilt drive:** Pololu 20D 25:1 motor with a six-start worm and a pin brake (Rev T5e,
  2026-09-16).
- **Landing gear:** the 3.0 in (76 mm) canonical leg is the flight article (2026-09-06); the
  1.5 in (38 mm) leg is retired to bench use (`docs/LANDING_GEAR_ANALYSIS.md`).
- **Cargo winch:** SPT5425LV with LibreServo v2 replaced the STS3215 on 2026-08-02; winch STL
  status is tracked in `fuselage-mid/WBS.md`.

## Design Philosophy

- **Printed structure:** Flight-article fuselage and nacelle shells (except landing-gear wire)
  are SLS DuraForm PA CF (33% carbon-fibre-filled PA12), with PA11 at impact points, per
  `docs/MATSPEC_SLS_PA_CF.md`. FDM CF-PETG (0.15 mm layers, ≥4 perimeters, ≥40% infill for
  load-bearing parts) remains the specification for prototype prints and parts not yet moved to SLS
- **Integrated provisions:** Cable runs, cooling ducting, battery bay, avionics racks, and
  mounting bosses are designed into the shell geometry; separate fastening is minimal
- **Watertight hull:** Outer shell hollow to 2.0 mm; interior foam-filled with 2 lb/ft³
  low-density polyurethane for buoyancy, flotation, and EMI shielding
- **Modular sections:** Four named fuselage regions (head, cargo bay, middle neck/horseshoe
  ring, rear) built as two SLS prints, plus wings and tilting nacelles, allow field
  disassembly for transport and maintenance

### Section roles (moved from `airframe/AGENTS.md` "Geometry Reference Points", 2026-11-17)

- **Head** — forwardmost; tapers to a narrow nose (most negative Y extent)
- **Cargo** — immediately aft of head; largest cross-section; wing attachment flanges on upper outer edges; since 2026-11-16 a sealed duct for the tail EDF: doors fused into the skin, one belly service hatch, louvred forward ramp intake (pre-shift: bay door opens toward −Z, ventral)
- **Middle** — narrow horseshoe-ring neck between cargo and rear; open at −Z (ventral); the inner-neck tube is the open air passage from the cargo duct to the tail EDF (2026-11-16, `airframe/fuselage-mid/WBS.md` §1.1.1.4.0); the Flight Engineer box moves forward into the cargo duct and the former Phase 11 intake scoops are retired
- **Rear** — aftmost; houses engine room, dorsal pod, and two landing skids extending aft
- **Wings** attach to the cargo section lateral walls; **nacelles** are at the pylon tips, outboard of the wings, stored in forward-flight attitude, and tilt to vertical thrust in hover

## Coordinate Standard (frame R2)

All design artifacts (SCAD, STL, Blender/FreeCAD scripts) use the **aircraft datum, frame R2**
(`airframe/AGENTS.md` "Aircraft Datum"; WBS DATUM-R2):

- **X-axis:** +port (lateral); X = 0 is the centreline
- **Y-axis:** +aft (longitudinal); Y = 0 at the nose tip
- **Z-axis:** +dorsal (vertical); Z = 0 on the static ground plane (3.0 in landing gear)
- Frame R2 = frame R1 + (169.85, 305.70, 80.00) mm. A file is in frame R2 only if its STL header
  carries `SerenityUAV AIRCRAFT-FRAME R2` or its code imports `tools/hull_datums.py`. Numbers in
  documents dated before 2026-10-19 are frame R1 (origin at the FreeCAD assembly world origin,
  nose tip at Y ≈ −305.6 mm).

Primary component STLs are baked to the aircraft frame by `tools/bake_hull_frame.py` and import
into FreeCAD with identity placement. See `HULL_FRAME_REFERENCE.md` for the bake workflow and
the validated component extents.

## Structure Overview

| Section | Role | Length | Key Features |
|---------|------|--------|--------------|
| **Head** | Nose cone + sensor mount | ~90 mm | Bow sensor pod apertures; cockpit cap (GPS antenna access) |
| **Cargo Bay** | Sealed tail-EDF air duct + external-cargo winch | ~150 mm | Doors fused into the skin, one belly service hatch, louvred forward ramp intake; STS3032 winch on the belly service panel, fairlead under the tilt pivot (the clamshell doors and the gondola shell are retired) |
| **Middle / Neck** | Avionics + power + fuel (battery) | ~230 mm | Horseshoe ring frame; Flight Engineer PDB mount; battery bay; 4× avionics bays (A–D); foam fill; keel rod |
| **Rear** | Tail cone + tail EDF pusher shroud | ~140 mm | Tail EDF and fixed elliptical tail nozzle (first build); three RCS exhausts; landing-gear hard points |
| **Wings** | Port + stbd lift surfaces | 486 mm span (19.1 in) | Fixed, bonded 20 mm CF spar (Rev T1); bonded root moment flanges; wing + spar clamps into the fuselage (releasable) |
| **Nacelles** | Two tilting propulsion pods | ~200 mm each | 64 mm tandem EDF pair (QX-Motor QF2822-2300KV, 12-blade); servo-driven variable nozzle; trunnion on 2 × 6804ZZ, concentric with the fixed spar, driven by the cargo-bay worm drive |

## Mass Budget (pre-shift, nacelles only — history)

> **NOTE:** This table is the pre-2026-11-16 nacelles-only roll-up, kept as a dated record. Its
> landing-gear row still quotes the retired 1.5 in leg, and its totals exclude the tail EDF, RCS,
> and cargo-duct hardware now in the first build. The current mass, CG, and AUW are in
> `current-specification/auw_ledger.json` (gated by `tools/auw_ledger.py --check`), not here.

| Component | Mass (g) | Mass (oz) | Notes |
|-----------|----------|-----------|-------|
| Fuselage (printed) | ~1,101 | 38.8 | Rev U, at the SLS PA CF datasheet density 1.11 g/cc: forward head+cargo one-piece 653g (includes the fused gear box) + aft middle+rear one-piece 431g + cargo/middle splice collar 17g; `bom_revU` PRINT-HEAD-CARGO-ONEPIECE/PRINT-MIDDLE-REAR-ONEPIECE/PRINT-CARGO-MIDDLE-COLLAR. The aft part misses the 333g plan target (that target was set on the FDM basis; 431g at 1.11 g/cc). |
| Wings | ~180 | 6.3 | Span 486 mm, spar + skin, no cargo nacelles |
| Nacelle assembly (2× complete: EDFs + shells + pivot + iris) | ~625 | 22.0 | Includes 4× XFly Galaxy X5 (70g mass each), shells, hubs, pivot, iris mechanism |
| Tilt mechanism (servos, linkage, frame) | ~200 | 7.1 | 2× SPT5425LV (converted with LibreServo v2, ≥25 kg·cm @ 6V), rods, brackets |
| Landing gear (wire + mounts) | ~436 | 15.4 | R6 canonical (1.5 in): leg+bay+foot 310g + wires 91g + pins/bolts 34g; see docs/LANDING_GEAR_ANALYSIS.md §11.6 (open item LG-18: target ≤300g pending mass-reduction pass) |
| Avionics (all 8 nodes, capes, TPM, SD cards) | ~432 | 15.2 | 8× PB2-I (104g) + 4× Pilot (124g) + 4× TACCO (160g) + Commo (Rev T: one standalone node, mass pending PCB roll-up; the two Rev S capes were 40g) + 4× microSD (4g); excludes cable/conduit |
| Power (battery + PDB + ESCs) | ~925 | 32.6 | 6S 4000 mAh LiPo (750g) + Flight Engineer PDB (75g) + 4× 40A BLHeli32 ESCs (100g) |
| Cargo bay internals (winch, servo; estimate made with the retired gondola and doors) | ~180 | 6.3 | STS3032 winch servo, clutch, ratchet, Dyneema line; the ledger holds the current mass |
| Payload bay (empty) | — | — | Rated for 226 g (8 oz) cargo |
| **Total AUW** | ~3,911 | ~137.9 | Phase 5–10 (no aft EDF); corrected 2026-08-22 from a stale ~2,768g figure — see TODO.md §0.10.1 |
| **Former Phase 11 addition (aft EDF, RCS)** | ~+362 | ~+12.8 | 55 mm EDF, RCS solenoids/valves, rear nozzle housing |
| **AUW former Phase 11** | ~4,273 | ~150.7 | Full system with rear propulsion |

Thrust: 9.84 lbf (4,464 g) nacelles-only; hover T/W ≈ 1.14 at 8.62 lbm (3,911 g) AUW — VTOL capable with a thin margin. The earlier 1.61 used the stale 2,768 g AUW. Former Phase 11 hover T/W is ≈ 1.04 at 9.42 lbm (4,273 g), because the rear EDF adds mass but no hover thrust. Both figures are provisional until the bottom-up AUW recompute closes (`docs/WBS.md` §0.10.1).

## Printing Specifications

**Flight articles:** SLS DuraForm PA CF (33% carbon-fibre-filled PA12), service-bureau printed;
PA11 at impact points; walls and process per `docs/MATSPEC_SLS_PA_CF.md` and
`docs/SLS_MIN_WALL_THICKNESS.md` (root `AGENTS.md` §7). The FDM parameters below apply to
prototype prints and parts not yet moved to SLS.

**FDM material:** 20% CF-PETG (carbon-fiber-filled polyethylene terephthalate - 20% CF)  [REF-MAT-002]
**Nozzle temperature:** 240–250°C  
**Bed temperature:** 80–90°C  
**Layer height:** 0.15 mm (all parts)  
**Nozzle diameter:** 0.4 mm (hardened steel or tungsten carbide — CF abrades brass)  

**Shell design:**

- **Outer surface:** 2.0 mm hollow, watertight, no voids
- **Perimeters:** ≥4 (0.16 mm pitch) for structural integrity
- **Infill:**
  - Load-bearing parts (spar pockets, boss regions, tilt servo mounts): ≥40% gyroid
  - Non-structural (interior walls, access panels): 25% gyroid
- **Supports:** Print with support material; remove and sand smooth before assembly

**Post-print finishing:**

- Trim all support marks flush
- Epoxy-bond all section mating faces (2-part structural epoxy, 2 h cure)
- Fill voids with 2 lb/ft³ PU foam (inert, closed-cell, chemically neutral to CF-PETG and PA CF)
- Sand outer mold line to ±0.5 mm if detail requires it (e.g., nacelle body fairings)
- Apply matte polyurethane clear coat (1–2 coats) for UV protection and dirt resistance

## Assembly Sequence (Phase 0–4)

See `graphical-build-guide/` for detailed visual assembly steps (SVGs + photos):

1. **Phase 0:** Print all parts; calibrate extrusion, pressure-advance, filament dry time
2. **Phase 1:** Bond keel, ring frames, access panels; install standoffs and cable runs
3. **Phase 2:** Assemble nacelles (EDFs, servo-driven variable nozzle, trunnion bearings, tilt encoder)
4. **Phase 3:** Install tilt mechanism (pivot rod, servo linkage, hard stops)
5. **Phase 4:** Foam pour and close hull; install access panel lids

Phases 5–10 add avionics, comms, cargo, and flight testing.

## CAD / Generation Scripts

| File / Tool | Purpose | Input | Output |
|-------------|---------|-------|--------|
| `freecad/assembly/SerenityAssembly.FCStd` | Master FreeCAD assembly (all components, bill of materials) | — | Placement reference, mass, CG, rendered views |
| `FreeCAD-scripts/serenity_assembly.py` | FreeCAD Python script to regenerate/modify assembly | SerenityAssembly.FCStd | Updated FCStd, exported STLs, mass report |
| `blender-scripts/serenity_render_views.py` | Blender Python script (headless) to render isometric/cardinal views for build guides | STL geometry | PNG/SVG silhouettes for graphical build guide |
| `FreeCAD-scripts/` (placeholder and flat-pattern generators) | OpenSCAD → STL pipeline for non-printable parts (e.g., FreeCAD sketch exports, legacy compatibility) | *.scad scripts | *.stl files |

## STL Outputs

All generated STLs go to `stls/` subdirectories by section:

- `stls/fuselage/` — the two merged hull prints (head+cargo, middle+rear, each a gzip tarball),
  the per-region repaired shells they derive from; splice collars; access covers;
  wing-root flanges; battery tray; belly panel; bow sensor faceplate
- `stls/fuselage/cargo/` — winch parts, FPV bezel, chin node shelf, tilt-actuator parts (the
  retired clamshell door, hinge, and latch STLs are history, not the flight configuration)
- `stls/fuselage/landing-gear/` — landing-gear parts
- `stls/nacelles/` — 64 mm nacelle pods, trunnions, stage-2 cartridges, and the canonical engine
  shell meshes (`eng_*_shell24_50mm_repaired.stl`, the canon reference the 64 mm pod is scaled from;
  not a 50 mm design); `nozzles/` holds the 64 mm iris parts
- `stls/wings/` — `wing_{port,stbd}_s1223_revo.stl`, tilt pinions

**Mesh validation:** All STLs are validated for watertightness, manifold topology, and correct
normals by `tools/validate_stls.py` before commit. Findings and any manual repairs are logged
in `TODO.md`.

## Documentation Files

| File | Purpose |
|------|---------|
| `AGENTS.md` | Airframe subsystem policy: design standards, coordinate system, fabrication specs |
| `WBS.md`, `TODO.md` | Work breakdown and open items (structures, CAD, STL generation, landing gear, cargo) |
| `fuselage-joints/WBS.md` | Bow sensor pod, fuselage-to-fuselage bond lines, access panel design |
| `fuselage-covers/WBS.md` | Access panel hinges, latch mechanisms, removable covers |
| `fuselage-mid/WBS.md` | Middle section (horseshoe ring), avionics bay layout, Kaylee PDB, cargo gondola, winch |
| `wings-nacelles/WBS.md` | Wing/nacelle pylon design, EDFs, nozzle iris, tilt drive mechanism |
| `landing-gear/WBS.md` | Wire selection, drop-height analysis, bay mounting, impact tests |

## References

- **Standards and materials:** [REF-ASTM-001] ASTM F2910-22 (sUAS design and construction),
  [REF-MAT-002] CF-PETG process-parameter study
- **Regulatory:** [REF-FAA-001] 14 CFR Part 48 (sUAS registration), [REF-FAA-002] Part 107
  (remote pilot cert)
- **Design reference** (authority order): [REF-CAD-003] QMx 2007 Official Serenity Blueprints
  Reference Pack, [REF-CAD-002] Nick Henning Serenity renders, [REF-CAD-004] misubisu
  Thingiverse model (CC BY-SA 4.0); [REF-CAD-001] BamJr variable-area EDF nozzle concept

See root [`REFERENCES.md`](../REFERENCES.md) for complete reference catalog.

## License

**Airframe CAD, SCAD, STL files, and scripts:** CERN-OHL-W 2.0  
**Documentation and images:** CC BY-SA 4.0  
**Third-party CAD references:** [REF-CAD-002] [REF-CAD-003] (see REFERENCES.md for license chains)

See root [`LICENSE`](../LICENSE) and [`docs/attribution_and_licensing.md`](../docs/attribution_and_licensing.md)
for full licensing details.

---

*"She's got a lot of spirit. You can't crush her." — Capt. Mal Reynolds*
