<div align="center">

# Serenity UAV

### A flight-worthy, security-hardened EDF tilt-rotor replica of the Firefly-class ship *Serenity*

[![Hardware License: CERN-OHL-W 2.0](https://img.shields.io/badge/hardware-CERN--OHL--W%202.0-004488)](LICENSE)
[![Docs License: CC BY-SA 4.0](https://img.shields.io/badge/docs-CC%20BY--SA%204.0-8250df)](docs/attribution_and_licensing.md)
[![Software License: MIT](https://img.shields.io/badge/software-MIT-2ea44f)](LICENSES/MIT)
[![CAD: FreeCAD | OpenSCAD | Blender](https://img.shields.io/badge/CAD-FreeCAD%20%7C%20OpenSCAD%20%7C%20Blender-fe7d37)](airframe/README.md)
[![PCB: KiCad 9](https://img.shields.io/badge/PCB-KiCad%209-1BA94C)](avionics/README.md)
[![Firmware: C | Python](https://img.shields.io/badge/firmware-C%20%7C%20Python-2f81f7)](avionics/firmware/)
[![Status: Rev U — Phase 5 build](https://img.shields.io/badge/status-Rev%20U%20%E2%80%94%20Phase%205%20build-dfb317)](TODO.md)

*"Can't stop the signal, and can't take the sky from me."*

<img src="docs/img/assembled-iso.png" width="720" alt="Serenity UAV — isometric render of the full assembly">

*Isometric render of the Rev S assembly — port/bow/dorsal view. Predates the Rev S1g wing
spar and Rev S4c nacelle geometry; re-render pending (see `TODO.md` §0.10).*

</div>

## Overview

Serenity UAV is a fully functional electric ducted fan (EDF) tilt-rotor aircraft engineered as an
actual physical build of the Firefly-class transport *Serenity* (Joss Whedon, 2002) — every
component here is fabricated or procured, not conceptual. A two-part SLS-printed hull (one-piece forward head+cargo section and one-piece aft middle+rear section) carries two tilting EDF nacelles, a sealed cargo-bay air duct with a floor winch that handles the payload externally on a sling (the actuated clamshell doors were retired in the 2026-11-16 design shift),
and an 8-node cooperative avionics architecture with PACE (Primary/Alternate/Contingency/Emergency)
failover across every flight-critical function.

The design is held to the same rigor as a certifiable aircraft: real mass/CG/load budgets (no
"TBD" specs), FAA/FCC/NIST/IEC standards vetting on every design decision with any effect beyond
cosmetics, redundant power and control paths throughout, and a zero-trust security model — every
onboard message is signed, authenticated, and logged to hardware-enforced non-executable storage —
engineered to keep operating correctly inside a 500 W/m² RF field. Avionics, comms, and software
are built for reuse across other UAV/UGV/USV platforms, not just this airframe. See
[`AGENTS.md`](AGENTS.md) for the full authoritative project policy that governs every design
decision in this repository.

<table>
<tr>
<td width="50%" valign="top">

### Nominal Mission Profile

1. Take off VTOL.
2. Land vertically and load and secure a 4″ × 3″ × 3″, 8 oz payload.
3. Take off VTOL with payload.
4. Fly into a 500 W/m² broadband RF environment.
5. Lower and release the payload from the cargo bay onto a platform.
6. Identify a 4″ × 3″ × 3″ payload on a moving platform.
7. Synchronize flight with the platform.
8. Attach the payload to the hoist and lift it from the platform.
9. Winch the payload up to the aircraft and secure it on its external sling (the cargo bay is a sealed duct, not a payload hold).
10. Exit the hazardous environment and return to origin.

> **NOTE:** Steps 2, 5, 8, and 9 are written for the adopted Rev U configuration (external sling,
> floor winch, fairlead under the tilt pivot; `airframe/fuselage-mid/WBS.md` §1.1.1.4.0). The
> original mission text assumed an internal bay with clamshell doors; hoist, sling, and release
> qualification are open work.

Throughout the mission, the aircraft shall also:

- Identify, categorize, log, and report rogue or unauthorized C2 commands or malicious logic from
  any transmitter, authorized or not.
- Identify unauthorized or unsafe behavior from any onboard compute node.
- Isolate the affected node(s), gracefully fail over its functions, and log/report to ground
  control — all while maintaining safety of flight.

</td>
<td width="50%" valign="top">

### Specifications

| Parameter | Value |
|-----------|-------|
| Length | 24.0 in (609 mm) |
| Wingspan | 19.1 in (486 mm) |
| Height | 7.93 in (201.5 mm) |
| AUW — two cells + 8 oz payload (Rev T-SB) | 13.93 lbm (6,318 g), provisional (`docs/flight_envelope.md`) |
| AUW — with tail EDF and RCS (first build) | 15.08 lbm (6,840 g) planning estimate (plan 2026-11-15-002); ledger baseline without the tail hardware 14.49 lbm (6,572 g), `current-specification/auw_ledger.json` |
| Payload capacity (minimum) | 8.0 oz (226 g) in a 4″ × 3″ × 3″ bay |
| Thrust — nacelles only | 18.81 lbf (8,532 g) = 4 × 83.60 ozf (2,370 gf) × 0.9 tandem factor (ASSUMED until a thrust-stand test, WBS NAC-64-TANDEM-FACTOR), QF2822-2300KV at 24 V, 80 A ESCs [REF-EDF-003; manufacturer manual, static, not measured on this airframe] |
| Thrust — tail EDF (QX 64 mm) | installed thrust is the TEDF-03 flow tool's output; not yet stated |
| T/W — nacelles only (hover) | ≈ 1.50 with payload (design floor 1.2; provisional pending mass truth) |
| Tail EDF in hover | pitch trim and RCS supply only; not counted toward hover lift or T/W |
| Compute | 8× PocketBeagle 2 Industrial (AM6254), PACE failover |
| Onboard buses | CAN FD, MIL-STD-1553C, RS-485, Ethernet RSTP ring |
| External comms | Five C2 links: Wi-Fi 5 GHz, Zigbee 2.4 GHz, mLRS, SiK/MAVLink 915 MHz, 49 MHz AX.25 |
| EMI design objective | 500 W/m² RF field, correct operation |

*Mass/thrust/T-W figures are the corrected 2026-08-22 baseline (the earlier 1.61 hover T/W used a
stale 2,768 g AUW) and remain provisional until the bottom-up AUW ledger recompute closes — see
`current-specification/README.md` and `docs/WBS.md` §0.10.1.*

</td>
</tr>
</table>

## Project Status (2026-11-03)

**Rev U, design and PCB layout. Nothing is fabricated or assembled; the physical build has not
started.** The path to first flight is in `docs/FIRST_FLIGHT_READINESS.md`; open work is in
[`TODO.md`](TODO.md), generated from the full record in [`WBS.md`](WBS.md).

| Area | State |
|------|-------|
| Airframe | SCAD shells at Rev S baseline, carried into Rev U; STL re-exports pending after the TACCO 60 × 35 mm change; cargo-shell mesh defect open |
| Nacelles | The 64 mm tandem-EDF nacelle (NAC-64-SERVO-01) with a servo-driven nozzle is the Rev U nacelle; the 50 mm nacelle is archived. Pivot (residual +9.6 mm), CFD, mass, and bench gates are open; the published pod STLs need a re-bake, and the 64 mm ESC bay covers are not yet generated (`tools/check_nacelle_deps.py`) |
| Avionics PCBs | Pilot and TACCO placed with ERC 0 / DRC 0 before routing, on corrected 4.80 mm PB2 rails; routing and Gerbers open. Flight Engineer, Observer, and Commo Rev T need further PCB work |
| Buses | Fleet MIL-STD-1553C via the Holt HI-6138 on every Pilot and TACCO (2026-09-28) |
| Comms | mLRS on a bare STM32WLE5JC; Wi-Fi USB module selection is a fab blocker; Commo becomes one standalone node (Rev T, 2026-09-29) |
| Firmware | `serenity-cn` Phase 6 done; `serenity-fc` Phase 6 stub; Phase 7 open |
| Ground station | Skipper in design; ground-side radio loadout decision open |
| BOM | `bom_revU` published 2026-11-03 (carry-forward of `bom_revT`, 2026-09-28); avionics rows lag the 2026-10 PCB changes |
| Build guide | Hand-drawn pre-Rev-T art; rebuild open (task 1.5.6) |

## Subsystems

<table>
<tr>
<td width="50%" valign="top">
<img src="graphical-build-guide/pngs/01_port.png" width="100%" alt="Airframe — hull, wings, and nacelles"><br><br>

**Airframe**

SLS-printed (DuraForm PA CF) hull with high-lift wings: in two sections (forward head+cargo and aft middle+rear), hollow-walled
and foam-filled to the canonical Firefly outer mold line. Rev S1g gave the wing a fixed,
bonded 20×16.3 mm carbon-fiber spar as its primary bending member, replacing the earlier
rotating-shaft design.

[Airframe README →](airframe/README.md)

</td>
<td width="50%" valign="top">
<img src="docs/img/leg.png" width="100%" alt="Landing Gear — vertical post and wire-brace legs"><br><br>

**Landing Gear**

Four corner legs pair a rigid post (material per `docs/LANDING_GEAR_ANALYSIS.md`; flight parts are SLS PA CF with PA11 at impact points) with spring and ductile wire braces, giving a
deliberately progressive, field-replaceable failure mode rated for a 6 ft full-AUW drop.

[Landing Gear Analysis →](docs/LANDING_GEAR_ANALYSIS.md)

</td>
</tr>
<tr>
<td width="50%" valign="top">
<img src="docs/img/starboard-nacelle-vert.png" width="100%" alt="Nacelles — tilting tandem EDF pods"><br><br>

**Nacelles**

Two tilting pods each carry a tandem 64 mm EDF pair (QX-Motor QF2822-2300KV, 2,370 gf each [REF-EDF-003]), with a
variable-area nozzle scheduled on measured tilt (−5° to +135° pivot; 0° = horizontal) and driven by one KST X06
sub-micro servo per pod. The 64 mm pod is a uniform ×1.06 enlargement of the canonical shell with an integral
stage-1 motor plate and a removable stage-2 cartridge. The earlier 50 mm pods (Rev S4c) are archived.

[Nozzle-Drive Trade Study →](docs/NOZZLE_DRIVE_TRADE.md)

</td>
<td width="50%" valign="top">
<img src="docs/img/transparent-nacelle.png" width="100%" alt="Powerplant — EDF thrust and power distribution"><br><br>

**Powerplant**

Four nacelle EDFs give 9.84 lbf combined hover thrust at a T/W of ≈1.14, fed by a 6S LiPo through
the EMI-hardened Flight Engineer power distribution board.

[Power Distribution →](docs/POWER_DISTRIBUTION.md)

</td>
</tr>
<tr>
<td width="50%" valign="top">
<img src="graphical-build-guide/build_guide_17_avionics_nodes.svg" width="100%" alt="Avionics nodes — Rev T+ build guide card 17"><br><br>

**Avionics**

Eight PocketBeagle 2 Industrial nodes in four PACE-redundant stacks handle flight control, comms,
and payload functions, all with 5 kV galvanic isolation, TPM-backed signed logging, MIL-STD-1553C,
and a standalone **Commo** radio node (Rev T), plus the **Skipper** ground control station.

[Avionics README →](avionics/README.md)

</td>
<td width="50%" valign="top">
<img src="graphical-build-guide/pngs/15_closeup_nose.png" width="100%" alt="Bow Sensor Suite — nose vision, ToF, and laser pod"><br><br>

**Bow Sensor Suite**

The forward **Observer** node — camera, Time-of-Flight array, and an eye-safe laser indicator — in
the nose pod handles obstacle avoidance and rough size/orientation sizing of the mission payload.

[Observer Board →](avionics/kicad/Observer/Observer.md)

</td>
</tr>
<tr>
<td colspan="2" valign="top">
<img src="graphical-build-guide/shellview/cargoax_iso.png" width="100%" alt="Cargo Handling — belly cargo bay (pre-shift render with clamshell doors)"><br><br>

**Cargo Handling — Observer**

A floor-mounted powered winch and hoist loads/releases an 8 oz payload externally on a sling in
flight (the pre-shift render above shows the retired clamshell doors), guided by the downward-facing **Observer** node for close-in 3D imaging of the payload.

[Cargo Winch Specification →](docs/CARGO_WINCH_SPECIFICATION.md)

</td>
</tr>
</table>

---

## Table of Contents

- [Project Status](#project-status-2026-10-07)
- [Authoritative Project Instructions](#authoritative-project-instructions)
- [References](#references)
- [License](#license)
- [Attribution](#attribution)
    - [Component License Map](#component-license-map)
    - [What This License Covers](#what-this-license-covers)
    - [Patent Notice](#patent-notice)
    - [Forensic Evidence Integrity Note](#forensic-evidence-integrity-note)

---

## Authoritative Project Instructions

The canonical workspace instructions and design policy are maintained in `AGENTS.md`. All
contributors and automated tools (including AI assistants) shall follow the requirements and
standards documented there (coding style, fabrication specs, licensing, and attribution).
`CLAUDE.md` is a one-line pointer to the same file, kept for tooling that looks for that name.

The [Nominal Mission Profile](#nominal-mission-profile) and [Specifications](#specifications)
above are the current design baseline. Full engineering detail for each subsystem lives in that
subsystem's own README/doc — see the link on each card in [Subsystems](#subsystems) above. The
narrative that used to live directly in this file (full Airframe/Powerplant/Avionics/Cargo
Handling write-ups) is preserved verbatim, for historical reference, in
[`archives/root-readme-deep-dive-2026-08-03.tar.gz`](archives/MANIFEST.md) (unpack per [`archives/README.md`](archives/README.md)).

---

## References

- Design conversation: [claude.ai/share/a1e3900e-d2bf-4690-ba63-25178e7de666](https://claude.ai/share/a1e3900e-d2bf-4690-ba63-25178e7de666)
- Latest design revision BOM: `current-specification/bom_revU.json` (Rev U, 2026-11-03)

---

## License

Licensed by Steve Griffing, PE(CSE), CISSP-ISSEP, CPP, according to what each file produces:

- **Hardware — and any code that defines, creates or renders hardware** (OpenSCAD,
  KiCad files and scripts, FreeCAD, Blender, G-code/slicer profiles, and tools that
  write or render meshes/CAD/PCB) — **CERN-OHL-W 2.0** (SPDX `CERN-OHL-W-2.0`).
  Full text: `LICENSE` (root) / `LICENSES/CERN-OHL-W 2.0`.
- **Code whose end result is software or firmware** (firmware, device trees, ground
  software, analysis/verification/CI tools) — **MIT** (SPDX `MIT`). Full text:
  `LICENSES/MIT`.
- **Documents** (Markdown, text, specifications, build guides, and all images — SVG,
  PNG, JPG, WebP, including renders produced by hardware tools) — **CC BY-SA 4.0**
  (SPDX `CC-BY-SA-4.0`). Full text: `LICENSES/CC-BY-SA 4.0`.

See `docs/attribution_and_licensing.md` for the full policy, the per-subsystem `LICENSE`
federation map, and the CERN-OHL-W "Available Component" treatment of upstream
canonical-reference geometry. Revision U, November 2026.

## Attribution

> "Serenity Tiltrotor Drone Project — hardware CERN-OHL-W 2.0, software MIT, docs CC BY-SA 4.0, based on:
> · Serenity Firefly-class hull by misubisu (thingiverse.com/thing:7330462, CC BY-SA 4.0)
> · Variable-area EDF nozzle by BamJr (thingiverse.com/thing:2991269, CC BY 4.0)
> Include a link to the applicable license and indicate if changes were made."

### Component License Map

| Component | Original Author | Source | License | Derivative Notes |
|-----------|----------------|--------|---------|-----------------|
| Hull | misubisu | [thingiverse.com/thing:7330462](https://www.thingiverse.com/thing:7330462) | CC BY-SA 4.0 (Available Component under CERN-OHL-W 2.0) | Scaled to 24 in, hollowed to 0.079 in (2.0 mm) CF-PETG shell, foam-filled |
| Nozzle mechanism concept | BamJr | [thingiverse.com/thing:2991269](https://www.thingiverse.com/thing:2991269) | CC BY 4.0 | Iris petal concept reference; all Rev O/P/Q nozzle geometry original |
| Design (hardware/CAD/PCB) | This project | — | CERN-OHL-W 2.0 | All original work: PCBs, mechanical/CAD, wiring |
| Design (docs/code/scripts) | This project | — | CC BY-SA 4.0 | Firmware spec, tooling, build guides, this document |

### What This License Covers

Covered under **CERN-OHL-W 2.0** (hardware):

- 3D-printable hull, nacelle, and nozzle design files (STL/SCAD/FCStd)
- PCB schematics and Gerber files for Pilot, TACCO, Flight Engineer, Commo, and Observer
- Circuit diagrams, pinout tables, and wiring specifications
- Mechanical drawings and assembly specifications
- Any derived hardware shall carry CERN-OHL-W 2.0 (or a compatible license) and attribute
  all upstream authors

Covered under **CC BY-SA 4.0** (documentation, code, scripts, non-hardware drawings):

- Firmware architecture specifications and algorithm descriptions
- This design document in all its revisions (A–R and beyond)
- Build automation/tooling scripts and non-hardware SVG diagrams
- Any derived works shall carry CC BY-SA 4.0 and attribute all upstream authors

Not covered / separate terms:

- Third-party commercial components (EDFs, ESCs, PocketBeagle 2, etc.) — their own terms
- SiK radio firmware — GPL-3.0
- ArduPilot / QGroundControl — GPL-3.0
- tpm2-tools / tpm2-tss — BSD-2
- CPLD Verilog write-blocker firmware — separately MIT licensed
- Proprietary flight controller firmware (your compiled code) — your terms
- FAA/ICAO regulatory compliance is YOUR responsibility as operator

### Patent Notice

This license does NOT grant rights to any patents held by component manufacturers or the
design authors. The design uses standard open hardware interfaces (CAN FD, Ethernet, SDIO,
SPI, I²C, MAVLink). If you commercialise products based on this design, conduct your own
freedom-to-operate analysis. The write-blocker CPLD design implements append-only log
enforcement consistent with log data protection principles in NIST SP 800-92 §4.4.2
[REF-NIST-004]; no patent claims are made on the implementation.

### Forensic Evidence Integrity Note

The write-blocker and NX enforcement hardware described in this design are intended to
support operational log integrity, not forensic evidence collection.  They implement
log data protection principles consistent with NIST SP 800-92 §4.4.2 [REF-NIST-004].
They are NOT certified forensic tools under NIST CFTT (Computer Forensics Tool Testing)
Program specifications or SWGDE (Scientific Working Group on Digital Evidence) standards.
Do not use this design as the sole mechanism for evidence preservation in legal proceedings
without independent verification of the implementation against your jurisdiction's
evidence handling requirements.
