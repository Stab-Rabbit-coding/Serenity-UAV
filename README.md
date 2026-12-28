<div align="center">

# Serenity UAV

### A flight-worthy, security-hardened EDF tilt-rotor replica of the Firefly-class ship *Serenity*

[![Hardware License: CERN-OHL-W 2.0](https://img.shields.io/badge/hardware-CERN--OHL--W%202.0-004488)](LICENSE)
[![Docs License: CC BY-SA 4.0](https://img.shields.io/badge/docs-CC%20BY--SA%204.0-8250df)](docs/attribution_and_licensing.md)
[![Software License: MIT](https://img.shields.io/badge/software-MIT-2ea44f)](LICENSES/MIT)
[![CAD: FreeCAD | OpenSCAD | Blender](https://img.shields.io/badge/CAD-FreeCAD%20%7C%20OpenSCAD%20%7C%20Blender-fe7d37)](airframe/README.md)
[![PCB: KiCad 9](https://img.shields.io/badge/PCB-KiCad%209-1BA94C)](avionics/README.md)
[![Firmware: C | Python](https://img.shields.io/badge/firmware-C%20%7C%20Python-2f81f7)](avionics/firmware/)
[![Status: Rev U — design, not yet built](https://img.shields.io/badge/status-Rev%20U%20%E2%80%94%20design%2C%20not%20yet%20built-dfb317)](#project-status-2026-12-15)

*"Can't stop the signal, and can't take the sky from me."*

<img src="graphical-build-guide/pngs/07_iso_port_bow_dorsal.png" width="720" alt="Serenity UAV — port-bow-dorsal isometric render of the Rev U master assembly">

*Rev U master assembly, port-bow-dorsal isometric, rendered 2026-12-15 at `4981bbd`. The port
nacelle is at cruise (0°) and the starboard nacelle at hover (90°). Render pipeline:
[Rendering](#rendering).*

</div>

## Overview

Serenity UAV is a fully functional electric ducted fan (EDF) tilt-rotor aircraft engineered as an
actual physical build of the Firefly-class transport *Serenity* (Joss Whedon, 2002). Every
component here is fabricated or procured, not conceptual. A two-part SLS-printed hull (a one-piece
forward head+cargo section and a one-piece aft middle+rear section, joined by one internal splice
collar) carries two tilting tandem-EDF nacelles and a tail EDF that draws all of its air through
the fuselage to cool the avionics. The cargo bay is a sealed air duct; the payload rides outside
the hull on a sling from a floor-mounted winch. Six PocketBeagle 2 Industrial compute nodes and a
standalone Commo radio node share every flight-critical function under PACE
(Primary/Alternate/Contingency/Emergency) failover.

The design is held to the same rigor as a certifiable aircraft: real mass/CG/load budgets, US
FAA/FCC/NIST standards vetting first on every design decision with any effect beyond cosmetics,
redundant power and control paths throughout, and a zero-trust security model. Every onboard
message is signed, authenticated, and logged to hardware-enforced non-executable storage, and the
boards carry their own isolation, filtering and surge protection against EMI. Avionics, comms,
and software are built for reuse across other UAV/UGV/USV platforms, not just this airframe. See
[`AGENTS.md`](AGENTS.md) for the full authoritative project policy that governs every design
decision in this repository.

<table>
<tr>
<td width="50%" valign="top">

### Nominal Mission Profile

1. Take off VTOL.
2. Land vertically and load and secure a 4 in × 3 in × 3 in, 8 oz payload.
3. Take off VTOL with payload.
4. Fly into a 500 W/m² broadband RF environment (under review: the boards alone carry the EMI
   hardening since 2026-12-27, and operation at this level is not shown by analysis or test).
5. Lower and release the payload onto a platform.
6. Identify a 4 in × 3 in × 3 in payload on a moving platform.
7. Synchronize flight with the platform.
8. Attach the payload to the hoist and lift it from the platform.
9. Winch the payload up to the aircraft and secure it on its external sling (the cargo bay is a
   sealed duct, not a payload hold).
10. Exit the hazardous environment and return to origin.

> **NOTE:** Steps 2, 5, 8, and 9 are written for the adopted Rev U configuration (external sling,
> floor winch, fairlead under the tilt pivot; `airframe/fuselage-mid/WBS.md` §1.1.1.4.0). The
> winch spool arrangement (OD-2) and its shed threshold (OD-15) wait on owner decisions; hoist,
> sling, and release qualification are open work.

Throughout the mission, the aircraft shall also:

- Identify, categorize, log, and report rogue or unauthorized C2 commands or malicious logic from
  any transmitter, authorized or not.
- Identify unauthorized or unsafe behavior from any onboard compute node.
- Isolate the affected node(s), gracefully fail over its functions, and log/report to ground
  control, all while maintaining safety of flight.

</td>
<td width="50%" valign="top">

### Specifications

| Parameter | Value |
|-----------|-------|
| Length | 24.0 in (609 mm), canonical (maintainer-confirmed 2026-08-22, `airframe/SPEC_VERIFICATION_0.6.1.md`) |
| Wing span | 19.1 in (486 mm) (`airframe/README.md`) |
| Width over the nacelles | 23.9 in (608 mm), measured from the exported assembly 2026-12-15 |
| Height on the 3.0 in gear | 10.6 in (268 mm), ground plane to head crown, measured from the exported assembly 2026-12-15 |
| AUW, two cells + 8 oz payload (governing) | 15.58 lbm (7,066 g) = ledger `hover_twin_2200` + 226.8 g payload |
| AUW, two cells, no payload | 15.08 lbm (6,840 g); CG 0.058 in (1.5 mm) aft of the tilt pivot (ledger `hover_twin_2200`), 0.008 in (0.20 mm) inside the hover trim window (`tools/hover_trim_rcs.py`) |
| AUW, heaviest ledger case | 15.54 lbm (7,048 g) (ledger `heaviest_4000_payload`) |
| Payload (minimum) | 8.0 oz (226.8 g), 4 in × 3 in × 3 in, on the external sling |
| Thrust, nacelles | 13.79 lbf (6,257 gf) = 4 × 83.60 ozf (2,370 gf) × 0.66 tandem factor; QX QF2822-2300KV 64 mm EDF at 24 V, 57.0 A [REF-EDF-003]. The factor comes from CFD (`docs/NACELLE_TANDEM_THRUST_CFD.md`); a thrust stand has yet to confirm it (WBS NAC-64-TANDEM-FACTOR) |
| T/W, nacelles only (hover) | **0.89 with payload, 0.91 without: the aircraft cannot hover** (floor 1.2; `docs/flight_envelope.md`). Thrust fixes are under study |
| Tail EDF in hover | QX 64 mm unit; pitch trim and RCS bleed-air supply only; never counted toward hover lift or T/W |
| Nacelle tilt | −5° to +135°, 0° = horizontal (`current-specification/flight_limits.json`) |
| Battery | Two Tattu R-Line 6S 2,200 mAh cells in the twin head tray (`bom_revU` CELL-6S-2200) |
| Compute | 7 × PocketBeagle 2 Industrial (AM6254) nodes, PACE failover (`avionics/WBS.md` §1.11) |
| Onboard buses | CAN FD, MIL-STD-1553C, RS-485, Ethernet; galvanic isolation at every bus terminal |
| External C2 | Five links: Wi-Fi 5 GHz, ZigBee 2.4 GHz, mLRS, SiK 915 MHz, AX.25 49 MHz (47 CFR §15.235) |
| EMI hardening | On the boards only: isolation, filters, surge protection (no cages or ferrites) |

*Masses, CG, and T/W come from `tools/auw_ledger.py` (run 2026-12-28, `--check`
PASS) and `docs/flight_envelope.md`. They remain provisional: about 0.83 lbm (377 g) of the
ledger is gap allowance and several rows are ESTIMATE. The tail EDF, its speed controller and
the RCS hardware entered the BOM and the ledger on 2026-12-15 (+11.75 oz (333 g)), mostly as
envelope estimates until TEDF-14 prices them from meshes (plan 2026-11-15-002, Theme C). The 0.66 tandem factor is
computed (CFD, `docs/NACELLE_TANDEM_THRUST_CFD.md`), not yet measured.*

</td>
</tr>
</table>

## Project Status (2026-12-15)

**Rev U, design. Nothing is fabricated or assembled; the physical build has not started.**
The path to "complete" is the Rev U completion plan
([`docs/plans/2026-11-07-001-feat-rev-u-completion-execution-plan.md`](docs/plans/2026-11-07-001-feat-rev-u-completion-execution-plan.md)):
eight design themes in sprints S0–S54, then six owner-executed build blocks (P1–P6) that climb the
L1 (design-complete) to L5 ladder. Open work is in [`TODO.md`](TODO.md), generated from the full
record in [`WBS.md`](WBS.md).

**Burndown at `4981bbd`:** 754 work items closed and 702 open across the subsystem `WBS.md`
files, against a 2026-11-07 baseline of 556 closed and 712 open (`tools/wbs_burndown.py`).

| Theme | State (plan §6 and WBS, 2026-12-15; themes N, H, G and A 2026-12-28) |
|-------|------|
| N: Nacelles | S1 and S5 (servo nozzle drive) complete. Assembly clash-free over a 29-angle tilt sweep; 4 × 10 AWG route proven; pivot residual +0.027 mm; 0.115 in flaps and a C51000 bronze cam-slot wear plate built. **S6 (wings and spar) still open** on tests only: the carbon spar tube is chosen (20 × 18 mm, 2026-12-28), and its bend, clamp and heating tests (SPAR-20-ALLOW) remain. The section aero data was accepted by the owner 2026-12-19 |
| H: Hull and cargo | Two-part SLS hull and splice collar published; Winch (S7) drawn on the belly panel, open on one layout check and a clutch bench test before slung flight; cargo doors (S8) closed, retired; S9 (Bay A and cargo-duct furniture) open; S10 (middle and rear bays) in work |
| C: Tail EDF cooling and RCS | S42–S43 items closed and S44 layout gates in work; S47–S49 (hull provisions, separate parts, tail ESC) wait on gate G1 (OD-22) |
| G: Landing gear | 3.0 in canonical leg is the flight article; gear design close (S12) on hold (owner, 2026-12-28) until Themes H, A and C are complete; OD-5 and OD-7 open |
| A: Avionics | Stern stack (S34–S37) done. Pilot and TACCO placed (ERC 0, DRC 0 before routing); no board is routed to Gerbers. The nacelle tilt controller and the wing gateway are routed but not reviewed (S18). Fab-ready sprints S13–S21 not started; S16, S18, and S21 wait on owner decisions |
| F: Firmware | `serenity-cn` Phase 6 done and `serenity-fc` a Phase 6 stub (`avionics/README.md`, 2026-10-07); S22–S25 not started |
| D: Docs, BOM, compliance | `bom_revU` (2026-11-03) has 259 rows; pricing waits on the SLS vendor quote (OD-13); Operator's Manual v0.1 waits on PE review (OD-14) |
| B: Build guide | Rev U card regeneration (S29–S32) not started; the 17 stills below were re-rendered 2026-12-15 |

Owner decisions that gate the next work: OD-2 and OD-15 (winch), OD-22 and OD-23 (tail EDF
cooling gates G1 and G2), OD-13 (SLS vendor and prices), OD-14 (Operator's Manual review), and
OD-16 (first-flight decisions). The full queue is plan §5.

## Subsystems

<table>
<tr>
<td width="50%" valign="top">
<img src="graphical-build-guide/pngs/01_port.png" width="100%" alt="Airframe — port profile of the Rev U master assembly"><br><br>

**Airframe**

SLS-printed (DuraForm PA CF) hull in two sections (forward head+cargo and aft middle+rear) joined
by one internal splice collar, hollow-walled and foam-filled to the canonical Firefly outer mold
line. Each wing is a thickness-scaled S1223 section (root t/c 17.7 %, tip 26.7 %) on a fixed,
bonded 0.79 in (20 mm) OD carbon-fiber tube spar, clamped by a hull-integral spar clamp (joint
J-WING-SPAR-CLAMP).

[Airframe README →](airframe/README.md)

</td>
<td width="50%" valign="top">
<img src="graphical-build-guide/pngs/16_closeup_gear.png" width="100%" alt="Landing gear — close-up of the 3.0 in legs and conforming bays"><br><br>

**Landing Gear**

Four corner legs on the 3.0 in (76 mm) canonical leg pair a rigid post with spring and ductile
wire braces, giving a progressive, field-replaceable failure mode. The ductile wires are sized for
a 4 ft (1.22 m) drop (LG-17, decided 2026-08-09); the re-check at the current AUW is open work in
Theme G.

[Landing Gear Analysis →](docs/LANDING_GEAR_ANALYSIS.md)

</td>
</tr>
<tr>
<td width="50%" valign="top">
<img src="graphical-build-guide/pngs/17_closeup_nacelle.png" width="100%" alt="Nacelles — close-up of the port 64 mm tandem-EDF nacelle"><br><br>

**Nacelles**

Two tilting pods each carry a tandem 64 mm EDF pair (QX-Motor QF2822-2300KV, 2,370 gf each
[REF-EDF-003]) in a uniform ×1.06 enlargement of the canonical shell. The pod turns −5° to +135°
on a trunnion (2 × 6804ZZ) concentric with the spar, driven by a Pololu 20D gearmotor and worm.
A variable-area nozzle is driven by one KST CM07 servo per pod [REF-ACT-006], and each motor has
its own Open-Secure-ESC (70 A, OD-3) in covered power and logic bays in the pod.

[Nozzle-Drive Trade Study →](docs/NOZZLE_DRIVE_TRADE.md)

</td>
<td width="50%" valign="top">
<img src="graphical-build-guide/pngs/06_stern.png" width="100%" alt="Powerplant — stern view of the Rev U master assembly"><br><br>

**Powerplant and Tail EDF**

Four nacelle EDFs give 13.79 lbf (6,257 gf) at the computed 0.66 tandem factor, a hover T/W of
0.89 with payload (below hover; `docs/NACELLE_TANDEM_THRUST_CFD.md`), fed from
two 6S cells through the Flight Engineer power distribution box. The QX 64 mm tail EDF draws its air through the fuselage, exhausts through the
fixed elliptical tail nozzle, and feeds three RCS bleed-air jets; it is the only hover pitch trim.

[Power Distribution →](docs/POWER_DISTRIBUTION.md)

</td>
</tr>
<tr>
<td width="50%" valign="top">
<img src="graphical-build-guide/build_guide_17_avionics_nodes.svg" width="100%" alt="Avionics nodes — build guide card 17"><br><br>

**Avionics**

Six PocketBeagle 2 Industrial nodes: Shepherd and River are full Pilot + TACCO stacks, Inara and
Simon are each one merged Pilot-NoNFO board on one PB2-I, and **Commo** is a standalone 49 MHz
+ SiK radio node at the antennas. Every node has isolated buses (5 kV at PB2-I nodes),
TPM- or SE-backed signed logging, and MIL-STD-1553C; the **Skipper** ground control station
closes the loop.

[Avionics README →](avionics/README.md)

</td>
<td width="50%" valign="top">
<img src="graphical-build-guide/pngs/15_closeup_nose.png" width="100%" alt="Bow sensor suite — close-up of the nose"><br><br>

**Bow Sensor Suite**

The forward **Observer** node (camera, Time-of-Flight array, and an eye-safe laser indicator) in
the nose handles obstacle avoidance and rough size/orientation sizing of the mission payload.

[Observer Board →](avionics/kicad/Observer/Observer.md)

</td>
</tr>
<tr>
<td colspan="2" valign="top">
<img src="graphical-build-guide/pngs/04_bottom.png" width="100%" alt="Cargo handling — ventral view of the Rev U master assembly"><br><br>

**Cargo Handling**

The cargo bay is a sealed tail-EDF air duct with the doors fused into the skin and one belly
service panel. An STS3032 servo winch mounted on that panel raises and lowers an 8 oz payload
on an external sling through a fairlead under the tilt pivot, guided by the downward-facing cargo
**Observer** node.

[Cargo Winch Specification →](docs/CARGO_WINCH_SPECIFICATION.md)

</td>
</tr>
</table>

## Rendering

The 17 stills in `graphical-build-guide/pngs/` render every placed mesh of the FreeCAD master
assembly (`airframe/FreeCAD-scripts/serenity_assembly.py`), so they show what the airframe
places, not a hand-kept list. The 2026-12-15 set was made at `4981bbd` with FreeCAD 1.0.2 and
Blender 4.2.5 LTS, headless (`tools/TOOL_REFERENCE.md`):

```bash
# 1. Unpack the two hull tarballs (the inflated STLs are gitignored)
(cd airframe/stls/fuselage && tar xzf head_cargo_shell24_2mm_merged_hatch.stl.tar.gz \
    && tar xzf middle_rear_shell24_2mm_merged.stl.tar.gz)
# 2. Export the placed meshes in the aircraft frame
LC_ALL=C.UTF-8 xvfb-run -a freecadcmd -c "import sys; sys.argv=['x','--','/tmp/asm']; \
    __file__='tools/export_assembly_meshes.py'; exec(open(__file__).read())"
# 3. Render the 17 views into graphical-build-guide/pngs/
xvfb-run -a blender --background --python airframe/blender-scripts/serenity_render_views.py -- /tmp/asm
```

The renders skip only the dorsal antenna fin (not yet placed). The master assembly still places
the former clamshell door panels; they stand in for the belly skin until S48 fuses the doors into
the hull (plan 2026-11-15-002).

---

## Table of Contents

- [Project Status](#project-status-2026-12-15)
- [Subsystems](#subsystems)
- [Rendering](#rendering)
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
above summarize the current design baseline; each figure names its source, and the source wins
where the two differ. Full engineering detail for each subsystem lives in that subsystem's own
README or doc (see the link on each card in [Subsystems](#subsystems) above). The narrative that
used to live directly in this file (full Airframe/Powerplant/Avionics/Cargo Handling write-ups) is
preserved verbatim, for historical reference, in
[`archives/root-readme-deep-dive-2026-08-03.tar.gz`](archives/MANIFEST.md) (unpack per [`archives/README.md`](archives/README.md)).

---

## References

- Design conversation: [claude.ai/share/a1e3900e-d2bf-4690-ba63-25178e7de666](https://claude.ai/share/a1e3900e-d2bf-4690-ba63-25178e7de666)
- Rev U completion plan: `docs/plans/2026-11-07-001-feat-rev-u-completion-execution-plan.md`
- Bill of materials: `current-specification/bom_revU.json` (Rev U, 2026-11-03)
- Mass, CG, and T/W: `current-specification/auw_ledger.json` (`tools/auw_ledger.py`) and
  `docs/flight_envelope.md`
- [REF-EDF-003] QX-Motor 64 mm 12-blade EDF with QF2822 motor; [REF-ACT-006] KST CM07 servo
  (full entries in `REFERENCES.md`)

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
canonical-reference geometry. Revision U, December 2026.

## Attribution

> "Serenity Tiltrotor Drone Project — hardware CERN-OHL-W 2.0, software MIT, docs CC BY-SA 4.0, based on:
> · Serenity Firefly-class hull by misubisu (thingiverse.com/thing:7330462, CC BY-SA 4.0)
> · Variable-area EDF nozzle by BamJr (thingiverse.com/thing:2991269, CC BY 4.0)
> Include a link to the applicable license and indicate if changes were made."

### Component License Map

| Component | Original Author | Source | License | Derivative Notes |
|-----------|----------------|--------|---------|-----------------|
| Hull | misubisu | [thingiverse.com/thing:7330462](https://www.thingiverse.com/thing:7330462) | CC BY-SA 4.0 (Available Component under CERN-OHL-W 2.0) | Scaled to 24 in, hollowed to a 0.079 in (2.0 mm) SLS DuraForm PA CF shell, foam-filled |
| Nozzle mechanism concept | BamJr | [thingiverse.com/thing:2991269](https://www.thingiverse.com/thing:2991269) | CC BY 4.0 | Iris petal concept reference; all Rev O/P/Q nozzle geometry original |
| Design (hardware/CAD/PCB) | This project | — | CERN-OHL-W 2.0 | All original work: PCBs, mechanical/CAD, wiring |
| Design (docs and images) | This project | — | CC BY-SA 4.0 | Specifications, build guides, renders, this document |
| Design (software) | This project | — | MIT | Firmware, ground software, analysis and CI tools |

### What This License Covers

Covered under **CERN-OHL-W 2.0** (hardware):

- 3D-printable hull, nacelle, and nozzle design files (STL/SCAD/FCStd)
- PCB schematics and Gerber files for Pilot, TACCO, Flight Engineer, Commo, and Observer
- Circuit diagrams, pinout tables, and wiring specifications
- Mechanical drawings and assembly specifications
- Any derived hardware shall carry CERN-OHL-W 2.0 (or a compatible license) and attribute
  all upstream authors

Covered under **CC BY-SA 4.0** (documentation and all images):

- Firmware architecture specifications and algorithm descriptions
- This design document in all its revisions (A–R and beyond)
- Renders and SVG diagrams
- Any derived works shall carry CC BY-SA 4.0 and attribute all upstream authors

Covered under **MIT** (code whose end result is software or firmware): firmware, device trees,
ground software, and analysis, verification, and CI tools.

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
