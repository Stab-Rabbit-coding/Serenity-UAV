# CAN-PERIPH-GW-1 — TPM-Secured Dual-Isolated-Bus (CAN-FD + RS-485) Peripheral Gateway

**Author:** Steve Griffing, PE(CSE), CISSP-ISSEP, CPP
**Drafted by:** Claude Fable 5 (Anthropic), 2026-07-25/26
**License:** CC BY-SA 4.0 — creativecommons.org/licenses/by-sa/4.0 (SPDX-License-Identifier: CC-BY-SA-4.0)
**BOM designator:** `SKIPPER-CAN-PERIPH-GW-PCB`
**Revision:** 2 (2026-07-26) — promoted to `N_STACKS=4` (deployed configuration)
**Status:** Schematic + PCB regenerated at the deployed configuration, **`N_STACKS=4`**
(one board per nacelle side — GW-PORT / GW-STBD — covering 2× ESC + 1× tilt servo +
1× AK7455 tilt encoder each, see "Deployment" below; superseded the earlier
`N_STACKS=1` prototype, backed up to `CAN-PERIPH-GW-1-backups/`). `kicad-cli` ERC
**0 errors**. PCB placement is the user's own manually-packed single-stack layout,
captured into `gen_can_periph_gw_pcb.py` as a real per-stack template (not an
invented grid) and mechanically tiled ×4 along a 50 mm lane pitch — verified via a
sandboxed dry run that this placement logic is DRC-clean (0 shorts/clearance/
courtyard from placement) at both N=1 (exact match to the real board) and N=4.
Back-silkscreen attribution block added, matching the Pilot/XO pattern.
**Routing: freerouted via the Specctra DSN/freerouting 2.2.4 bridge**, 20-pass
autorouter session, 296 → 47 unrouted nets (~84% routed), session self-terminated
cleanly (this is the fixed 2.2.4 behavior — the earlier "never self-exits" finding
was specific to 2.1.0 and no longer applies). DRC after import: **1 hard violation**
(a freerouted via 0.055 mm short of the 0.2 mm board-edge-clearance rule — left
as-is rather than risk breaking its routed connections with an automated nudge;
fix by hand in the KiCad GUI at final layout review). Gerbers generated reflecting
this ~84%-routed state; the remaining 47 nets are open manual/GUI routing work.

---

## Purpose

`SKIPPER-CAN-PERIPH-GW-PCB` is a standalone, TPM-secured gateway node that bridges a
sensor or actuator onto **both** of this project's onboard digital buses — CAN-FD
and RS-485, both galvanically isolated — signing every republished message with
its on-board TPM. It is a clean-room remix of the *concept* behind VimDrones'
"AP_Periph Pico" (a small dedicated MCU + CAN transceiver running ArduPilot
AP_Periph firmware to bridge serial/I²C/PWM sensors onto DroneCAN), extended with
the three components requested for this task:

| Addition | Part | Datasheet in repo |
| --- | --- | --- |
| Trusted platform module | Infineon OPTIGA™ TPM SLB 9672 TPM2.0 | `avionics/datasheets/SLB_9672XU20_Infineon.pdf` |
| Isolated CAN-FD transceiver | TI ISOW1044BDFMR | `avionics/datasheets/ti/isow1044.pdf` |
| Isolated RS-485 transceiver | ADI ADM2795E | `avionics/datasheets/adm2795e.pdf` |

**Not a PocketBeagle 2 Industrial cape** — standalone board, own 5 V power input,
connects to the airframe only via its CAN-FD and RS-485 daisy-chain connectors
plus a local power connector, matching Observer's own "standalone board" pattern.

## Why VimDrones' concept, but not VimDrones' hardware

The VimDrones "AP_Periph Pico" (<https://dev.vimdrones.com/products/vimdrones_can_periph_pico/>,
spec table read 2026-07-25) is: STM32L431 MCU, single **non-isolated** CAN port,
5 V supply, 120 Ω switchable termination (default off), 15×11 mm, running AP_Periph
firmware to convert Serial/I²C sensors (GPS, compass, baro, airspeed, telemetry,
ELRS) to DroneCAN. VimDrones' own published KiCad source
(<https://github.com/VimDrones/AM32_esc_development_board>, and the same MCU
family confirmed again on the ESC S50 spec page) is **GPL-3.0-licensed** —
incompatible with this project's CC BY 4.0 terms per root `AGENTS.md` §3
("confirm license compatibility before integrating; only license-compatible
items are integrated"). **No VimDrones file, symbol, footprint, or schematic
geometry is reused anywhere in this board.** Only the public spec facts (MCU
family choice, CAN-bridge concept, 5 V supply, switchable termination) informed
the design below; every symbol here is either this project's own
already-verified clean-room part or newly authored directly from the OEM
datasheet.

The MCU is **TI MSPM0G3507** (this project's fleet-standard part, REF-SENSOR-004
— already used on Observer; native CAN 2.0/CAN-FD peripheral, 4× UART, 2× SPI, up to
60 GPIO, QEI-capable timer), not VimDrones' STM32L431 — so this gateway shares its
brain with the rest of the fleet instead of introducing a one-off part, and no
GPL-licensed VimDrones schematic content needs to be touched at all.

## Architecture

```text
                    +5V in ──► TLV62569 buck ──► +3V3
                                                    │
        AK7455 tilt encoder ──SPI──┐               │
        (ENC-NACELLE-1 pigtail)    │        ┌───────┴────────┐
                                   ├──────► │  U1 MSPM0G3507  │
        UART/TTL/PWM/BSHOT ────────┘        │  (MCU, native   │
        (ESC S50 / AM32, or any             │   CAN-FD periph)│
         other UART/TTL/PWM/                └───┬────────┬────┘
         bidirectional-DShot device)             │        │
                                          SPI0    │        │  UART0 + GPIO
                                     ┌────────────┘        └────────────┐
                                     ▼                                  ▼
                          U2 SLB9672 TPM                    U3 ISOW1044 ── U4 ADM2795E
                          (signs every                      (isolated      (isolated
                           republished                       CAN-FD)       RS-485)
                           message)                             │              │
                                                          CAN-FD trunk    RS-485 trunk
                                                        (daisy-chain,   (daisy-chain,
                                                         120R term)      120R term)
```

U1 reads the local sensor/actuator (AK7455 SPI, or ESC UART/TTL/PWM/BSHOT), has
the TPM sign the outgoing telemetry/command frame, and republishes it on **both**
isolated buses so every other node on the airframe (River, Simon, Pilot/XO at
every stack, etc.) can see it without trusting an unsigned local link.

## Deployment (3 use cases, same board type)

### 1. Nacelle tilt-encoder gateway (ENC-PORT / ENC-STBD, 2×)

Reads the local **AK7455** off-axis tilt encoder (`ENC-NACELLE-1.md`,
`SKIPPER-TILT-ENC-PCB`) over its **existing, unmodified** 7-wire SPI+ERROR pigtail —
`J_ENC` on this board uses the identical `Serenity-Custom:Pigtail_7W_DirectSolder`
footprint with the same pad 1–7 assignment as ENC-NACELLE-1's own P1
(GND, CSN, SCLK, MOSI, MISO, +3V3, ERROR), so the existing pigtail plugs in
unchanged.

**This resolves the open cross-subsystem item recorded in `ENC-NACELLE-1.md`
"Host assignment" and `airframe/wings-nacelles/WBS.md`**: previously, River
(primary) / Simon (alternate) were expected to read the AK7455 SPI bus directly
over a long wire run through the airframe, and `Pilot.md` §13 still listed a
legacy AS5600 I²C `J_ENC`. With this gateway in place, **River/Simon no longer
read the encoder directly at all** — they receive the TPM-signed tilt angle over
CAN-FD/RS-485 like every other piece of telemetry on the airframe. `Pilot.md` §13
still needs a documentation pass to drop the stale `J_ENC` I²C line (flagged in
TODO.md; not edited here since it is Pilot's own file, out of this board's scope).

**Station (trial, 2026-12-28, WING-GW).** The 49.0 × 25.5 mm board has no place in the
cargo bay, and aft of the tilt shaft the wing leaves it only 0.06 in (1.6 mm) of depth. A
narrow board fits on edge between the spar and the tilt shaft, on the encoder cableway:

- Board 0.49 x 2.17 in (12.5 x 55 mm), 0.031 in (0.8 mm) thick, stepped down to 0.45 in
  (11.4 mm) from 1.10 in (28 mm) outboard, where the wing thins. The earlier 11.4 mm limit was
  too low for the bus chips: TI's land pattern is 11.8 mm across (`isow1044.pdf` p. 46). The
  board's lower edge drops 0.08 in (2 mm) below the pocket floor, into the opening down to the
  cover. Checked on the trial wing and cover meshes with a 5.8 mm deep envelope: no overlap,
  0.014 in (0.36 mm) to the wing and 0.020 in (0.5 mm) to the cover at least.
- Placement (`wing/`, WING-GW-1, 40 parts): both transceivers end to end with the
  processor and TPM outboard on the tall face; regulator, capacitors and all wires on the other.
  Schematic ERC: no electrical violation. DRC: no courtyard overlap, pads 0.014 in (0.35 mm)
  from the edge. The TLV62569 land pattern has 0.006 in (0.15 mm) between its own pads, which
  `WING-GW-1.kicad_dru` allows for that part only.
- Routed 2026-12-28 by `wing/scripts/route_wing_gw.py` (four layers; the same seed gives the
  same board). DRC: 0 violations, 0 unconnected, schematic parity clean. The old placement was
  changed for it: processor turned 90 degrees and TPM 180 degrees, and several small parts moved.
  **Not reviewed; do not order.** Edit the scripts, not the `.kicad_pcb`.
- Isolation on the board: bus-side and logic-side copper keep 0.126 in (3.2 mm) apart on all four
  layers, and the two buses keep 0.028 in (0.7 mm) from each other. `WING-GW-1.kicad_dru` checks
  both. The first was tested with a ground via put under U3, which was reported. The gap is a project
  choice, set by the 0.49 in (12.5 mm) board height; it is smaller than the bus chips' own package
  distance, and no isolation voltage is claimed for the board.
- Supply copper (computed with the method of Open-Secure-ESC `copper_rating.py`, 1 oz): 5 V drops 6 mV at an assumed 0.50 A, and the most in one via
  is 0.19 A. The bus chips draw 211 mA (`isow1044.pdf` §8.10) and 158 mA (`isow1412.pdf` §8.9)
  at most; the rest is an estimate.
- One three-wire drop per bus, so the trunk stays at the root disconnect. TI's 10 nF capacitors
  and ferrite beads are fitted on both isolated supplies.
- Pocket 0.30 x 0.47 x 2.20 in (7.5 x 12.0 x 55.9 mm) above the cover opening; from the
  opening's lower end at the cover to the roof is 0.47 to 0.59 in (12.0 to 14.9 mm). Skin left
  over the roof 0.065 in (1.65 mm) or more; 0.11 in (2.8 mm) to the spar and shaft bores. A cover
  sits in the lower skin on two #2-56 screws. Drawn in
  `wings_s1223_revo.scad`, `WING_GW_POCKET` (off until the board is laid out).
- Weight: wing +0.040 oz (1.1 g), cover 0.038 oz (1.1 g), each side, plus the board.
- Strength (computed): the cover is not counted. The spar takes the bending and the
  0.41 N·m ultimate pitching moment (`docs/WING_ATTACH_INTERFACE.md` §3.5).
- Heat: the two transceivers' data-sheet maximums add up to 2.2 W, which is a limit at full
  load, not an expected figure. Measure the temperature in a closed pocket.

### 2. Per-EDF ESC gateway (ESC-{PORT,STBD}-{FWD,AFT}, 4×)

Bridges a **VimDrones ESC S50** (<https://dev.vimdrones.com/products/vimdrones_esc_s50/>,
spec table read 2026-07-25: STM32L431KCU6, TOSHIBA TPHR8504PL FETs, 50 A
continuous, 2S–6S, 120 Ω switchable CAN term, 40×17 mm — informational reference
only, same GPL-3.0/no-source-copied caveat as above) — run in AM32's
**"Standard" firmware** mode (DSHOT/PWM command in, **BDSHOT**/EDSHOT telemetry
out: RPM, voltage, current, temperature) rather than its DroneCAN firmware
variant. `J_FLEX` on this board carries the DSHOT/PWM command line out and the
BDSHOT (bidirectional DShot) telemetry line back — this is exactly why
`FLEX_BSHOT_IO` and `FLEX_PWM_IO` exist on the flexible header (the "bshot"
requirement in the original task). One gateway per EDF (4× total: 2 nacelles ×
2 EDFs each, per the propulsion baseline in root `AGENTS.md`); each republishes
that EDF's TPM-signed `uavcan.equipment.esc.Status`-equivalent telemetry
(RPM/voltage/current/temperature) on both isolated buses, and relays incoming
signed setpoint commands back down to the ESC as DShot.

### 3. Servo actuator gateway (nacelle tilt / nozzle-drive servos, reuses the same header)

`FLEX_PWM_IO` and `FLEX_TTL_GPIO` are wired to plain MSPM0G3507 GPIOs, which
are bidirectional/timer-capable in both directions — the same physical pin
that captures BDSHOT telemetry (input) can instead **generate** a standard
50 Hz / 1000–2000 µs servo PWM command (output), and `FLEX_TTL_GPIO` covers a
TTL-level digital servo protocol (e.g. a serial-bus servo) on the same header.
No extra circuitry is needed for this beyond the MCU's own GPIO — this is a
firmware-mode choice, not a hardware change — so this board type also serves
as a signed CAN-FD/RS-485-to-servo command bridge (e.g. nacelle tilt or
nozzle-drive actuators) using the identical `J_FLEX` header already described
above. Net renamed `FLEX_PWM_IN` → `FLEX_PWM_IO` to reflect this (bidirectional,
not capture-only).

Using one reusable gateway board type for all three roles (rather than bespoke
designs) matches root `AGENTS.md`'s explicit goal: *"Avionics, comms, and
software are designed for reuse on other UAV/UGV/USV/robot platforms, not just
this airframe."*

**Nacelle tilt no longer uses this drop (2026-09-17).** The tilt actuator is a
brushed gearmotor driven by its own Open-Secure-ESC build (`REFERENCES.md`
REF-ESC-001), a self-signing node on the CAN-FD/RS-485 trunk; this gateway's
tilt role narrows to relaying the signed AK7455 angle (Section 1), which that
controller verifies as a trust boundary. The `J_FLEX` question below remains
live for the **winch** only.

**⚠ Open item, added 2026-08-02 — LibreServo v2 needs differential RS-485, not
single-wire TTL.** The cargo winch servo (and, until 2026-09-17, the nacelle
tilt servos) migrated to SPT5425LV converted with LibreServo v2 (`REFERENCES.md`
"Servo Fleet Standardisation, 2026-08-02"; `docs/CARGO_WINCH_SPECIFICATION.md`
Rev C §3.1.1). LibreServo v2's daisy-chain bus is genuine differential RS-485
(an A/B pair through an onboard transceiver), not the single-wire half-duplex
TTL scheme `FLEX_TTL_GPIO` was designed for above. `J_FLEX` exposes a bare
`FLEX_UART_TX/RX` pair but no RS-485 transceiver of its own for this local
servo drop — this board's own isolated RS-485 trunk (Section E, ISOW1412,
`RS485_A`/`RS485_B`) is dedicated to the board-to-board uplink to Pilot/XO,
not intended as a shared local servo sub-bus without further isolation/
topology review. **Not resolved here.** Two interim options, neither selected:
(1) add a local RS-485 transceiver fed from `FLEX_UART_TX/RX`, dedicated to
the servo drop; or (2) extend the existing isolated RS-485 trunk to also
carry the local servo traffic, if that can be done without compromising the
isolation/topology it exists for. **Longer-term:** per the LibreServo v2 fork
maintainer, the fork's in-progress isolated-RS-485/isolated-CAN-FD/SLB9672-TPM
upgrade is intended so a converted servo can attach *directly* to the
airframe's isolated CAN-FD/RS-485 trunks and sign its own frames — no gateway
bridge needed for this application once that ships (not yet — schematic-only,
TPM not started as of 2026-08-02). Filed in `airframe/fuselage-mid/WBS.md`
§1.1.1.2.1b and `avionics/WBS.md`.

### 4. Cargo-door servo gateway (GW-CARGO-DOOR, 1×, `N_STACKS=1`) — added 2026-09-21

Hosts the three SG90-class cargo servos (port door, starboard door, payload
release — `SERVO-CARGO` ×3, OpenServoCore swap boards per REF-SENSOR-015) as a
TPM-signed trunk node. Full specification: `docs/CARGO_DOOR_GATEWAY_SPEC.md`
(BOM `CAN-PERIPH-GW-DOOR`, tray `PRINT-GW-DOOR-TRAY`). Why its own board and
not a lane on the winch gateway: `docs/CARGO_WINCH_SPECIFICATION.md` §5.1
already uses every `J_FLEX` signal of that board (D-GW-1 there). `J_FLEX`
assignment on this instance:

| Pin | Net | MCU | Primary (osc-native chain) | Fallback (stock SG90 PWM) |
|---|---|---|---|---|
| 1/2 | `FLEX_UART_TX/RX` | PA0/PA1 UART0 | all three servos, IDs 1–3 | — |
| 3 | `FLEX_TTL_GPIO` | PA24 | reserved: bus direction/enable if osc-native is half-duplex (VERIFY) | release servo, software-timed 50 Hz (PA24 timer function VERIFY) |
| 4 | `FLEX_PWM_IO` | PA25 TIMA0_C3 | spare | port door |
| 5 | `FLEX_BSHOT_IO` | PA26 TIMG8_C0 | spare | starboard door |
| 6–8 | `+5V` / `+3V3` / `GND` | — | GND only — servo power is a fused 6 V rail branch, never this header | same |

`J_ENC` unused. Termination jumpers open (mid-chain: chin nodes → this board →
cargo Observer). `J_PWR` from `RAIL-2 5V_OBS`. **Mechanical host constraint on
the build:** the tray (`airframe/openscad/fuselage/cargo/gateway_door_tray.scad`)
grips the board's two short edges and the bottom long edge in card-edge rails —
keep parts ≥ 2.5 mm from those three edges on both faces; the tray is
parametric on the 49.0 × 25.5 mm `N_STACKS=1` outline (`GW_PCB_L/W` in
`tools/cargo_layout_fit.py`), so a repack that changes the outline shall update
those two numbers. Build this instance from the DRC-clean `N_STACKS=1` layout in
`CAN-PERIPH-GW-1-backups/CAN-PERIPH-GW-1_N1_2026-07-26.kicad_pcb` (the live
`.kicad_pcb` is the user-packed 2-lane nacelle board).

### 5. RCS bleed-valve gateway (GW-RCS — first build since 2026-11-16; SPECIFIED ONLY, not built)

The four RCS valve servos of the tail EDF (`SERVO-RCS-VALVE`
×4) get a second instance in the rear engine cone: `N_STACKS=1` on one
osc-native chain if OpenServoCore ships, otherwise `N_STACKS=2` (`END_TO_END`)
so that two lanes' `FLEX_PWM_IO` + `FLEX_BSHOT_IO` give the four **hardware**
timer channels an attitude effector needs at loop rate (no bit-banging).
Fail-closed (all valves shut on heartbeat/MAC loss), `RCS_COMMAND ≥ 50 Hz` —
the per-frame signing latency on this MCU/TPM shall be measured on the door
gateway first. `docs/CARGO_DOOR_GATEWAY_SPEC.md` §9; `deferred/WBS.md` §Phase11.

## Stackable: N complete trust modules on one PCB

Set `N_STACKS` at the top of `scripts/gen_can_periph_gw_sch.py` (and the PCB
generator reads the same value automatically — see below) to place multiple
**complete** trust modules on one board to conserve area/connector count when
several sensors or actuators live at the same physical location — the
motivating case is a single nacelle's two EDFs sharing one gateway PCB
(`N_STACKS=2`) instead of two separate boards.

**Orientation, added 2026-07-27:** `STACK_ORIENTATION` in
`scripts/gen_can_periph_gw_pcb.py` picks which axis additional stacks tile
along:

- `"END_TO_END"` (default) — tiles along X (`LANE_DX` pitch, 50 mm).
  Adjacent stacks meet short-side-to-short-side, like train cars coupling
  at their narrow ends: the board grows long and thin.
- `"SIDE_BY_SIDE"` — tiles along Y (`LANE_DY` pitch, 30 mm). Adjacent
  stacks meet long-side-to-long-side instead: the board grows wide and
  short. Useful when board outline/enclosure constraints favor width over
  length.

Both pitches are sized from the real per-stack footprint cluster's own
bounding-box span on that axis plus each edge footprint's own body
half-width, verified via DRC (0 shorts/clearance/courtyard from placement)
at `N_STACKS=4` in a sandboxed dry run for both orientations.

Each stack keeps its **own, independent** MCU, TPM, isolated CAN-FD
transceiver, isolated RS-485 transceiver, and encoder/flex headers — every
stack signs its own messages with its own TPM identity. Only the truly shared
physical infrastructure is generated once for the whole board:

| Shared once per board | Per-stack (own copy each) |
| --- | --- |
| +5V input connector + TLV62569 3V3 buck | U1 MSPM0G3507 MCU |
| CAN-FD bus connectors (IN/OUT) + 120 Ω term | U2 SLB9672 TPM |
| RS-485 bus connectors (IN/OUT) + 120 Ω term | U3 ISOW1044BDFMR (+ its own integrated isolated DC-DC) |
| `CAN_H` / `CAN_L` / `ISO_GND_CAN` nets | U4 **ISOW1412** (+ its own integrated isolated DC-DC — REF-SENSOR-010) |
| `RS485_A` / `RS485_B` / `ISO_GND_485` nets | `J_ENC`, `J_FLEX`, `J_SWD` (independent programming/debug per MCU) |

This matches real CAN-FD/RS-485 electrical behavior, not just a schematic
convenience: both buses are genuine **multi-drop** topologies — every node's
transceiver taps the *same two physical wires* — so N stacks' transceivers on
one board are electrically in parallel on that shared pair regardless of
`N_STACKS`, exactly as N separate boards on the same bus segment would be.
Both isolated-supply nets stay **per-stack**, not shared:

- **`ISO_5V_CAN`** (`ISO_5V_CAN_1`, `ISO_5V_CAN_2`, …) because each ISOW1044
  generates it from its own *integrated* isolated DC-DC.
- **`ISO_3V3_485`** (`ISO_3V3_485_1`, `ISO_3V3_485_2`, …) — **updated
  2026-07-26**: this board originally used ADM2795E (no integrated DC-DC, so
  its VDD2 input could legitimately share one external isolated supply across
  every stack). Now that RS-485 is **ISOW1412** (own integrated isolated
  DC-DC, same as ISOW1044 above — REFERENCES.md REF-SENSOR-010), paralleling
  N independently-regulated outputs would be bad practice, so `ISO_3V3_485` is
  per-stack in the current generator, same reasoning as `ISO_5V_CAN`. No
  external isolated RS-485 DC-DC module is needed at all any more.

Deployed configuration (2026-07-26): **`N_STACKS=4`**, one board per nacelle
side (see "Deployment" above) — verified DRC-clean placement (see Status).
Historically also verified at `N_STACKS=1` (shipped default) and `N_STACKS=3`
regenerating to
`kicad-cli sch erc` **0 errors** and `kicad-cli pcb drc` **0 errors beyond the
2 (or 2×N) documented `starved_thermal` exceptions already tracked below** —
the PCB generator (`gen_can_periph_gw_pcb.py`) imports `N_STACKS` directly from
the schematic generator so the two can never drift out of sync.

## Section-by-section design (see `scripts/gen_can_periph_gw_sch.py`)

- **A — Power:** JST-GH 2P +5V/GND in → TI TLV62569 buck → +3V3 (identical
  topology to Observer's own Section A, reused verbatim — already-verified
  regulator circuit).
- **B — MCU (U1, TI MSPM0G3507):** `Observer_MSPM0G3507_RGZ` clean-room symbol
  reused verbatim (QFN-48-1EP 7×7 mm, ERC-0-proven on Observer). NRST 10 kΩ
  pull-up, VCORE 1 µF decouple, SWD 4-pin program header.
- **C — TPM (U2, Infineon SLB9672):** `SLB9672_TPM` clean-room symbol
  reused verbatim (QFN-32-1EP 5×5 mm). RST# gets an explicit 10 kΩ pull-up
  (datasheet notes only a *weak* internal pull-up); pin 1 and pin 14 tied to
  VDD and pin 16 to GND per the datasheet's own TCG-compliance notes (Table 5).
  **This is current as-built** — see the planned-but-not-implemented change
  immediately below before assuming U2 stays an SLB9672.

> **⚠ Planned change, NOT implemented (2026-08-06): SLB9672 → OPTIGA™ Trust M.**
> At the user's direction, U2 on this board is slated to move from the SPI
> SLB9672 TPM to the Infineon OPTIGA™ Trust M I²C secure element, citing the
> SLB9672's TPM-2.0 startup/self-test sequence as a boot-latency concern —
> see REF-SENSOR-016. **Nothing in this section, or `.kicad_sch`, has been
> edited to reflect that yet.** Two things block it: (1) the primary OPTIGA
> Trust M datasheet was unreachable in the session that recorded this
> decision (`infineon.com` blocked by network egress policy), so there is no
> verified pin-to-pad table to build a clean-room symbol from — exactly the
> same category of gate the STS3215 servo datasheet hit (`docs/CARGO_WINCH_SPECIFICATION.md`
> §3.1, historical); (2) `kicad-cli` was not available in that session, so
> even a verified edit could not be ERC-checked before committing, and this
> board's own `N_STACKS` templating makes a per-stack part swap higher-risk
> than a single-instance edit. Because OPTIGA Trust M is I²C rather than
> SPI, this is not a drop-in pin-for-pin substitution: it removes the
> dedicated TPM SPI bus (freeing those MCU pins) and needs an I²C bus
> assignment instead — a real design decision, not just a part-number
> change. Tracked in `avionics/WBS.md` §1.9.2. **Until this is resolved, U2
> is an SLB9672 in every design artifact on this board.**
- **CAN supply, corrected 2026-12-28 (GW-CAN-5V):** U3 VDD (pin 9) is on `+5V`; it was on
  `+3V3`, below TI's 4.5–5.5 V range (`isow1044.pdf` p. 5). VIO stays on `+3V3`. `C_ISO3`
  (10 µF) is new on VDD and `C_ISO2` on VISOOUT goes from 1 to 10 µF (`isow1044.pdf`
  §11.2.1). **The PCB and gerbers in this folder still have the fault. Do not order them.**
  The schematic was edited in place: the generator holds the same change but no longer
  reproduces the committed sheet.
- **D — Isolated CAN-FD (U3, TI ISOW1044BDFMR):** `Observer_ISOW1044BDFMR`
  clean-room symbol reused verbatim. STB tied to GND (normal mode); EN/FLT
  routed to a spare MCU GPIO (`CANFD_FLT_N`) for fault visibility rather than
  left floating — a real, datasheet-supported feature of the part, not
  scope creep. VISOOUT/VSIN/VISOIN shorted together (`ISO_5V_CAN`) and
  GND2/GISOIN×3 shorted together (`ISO_GND_CAN`) per the datasheet's own
  application-circuit note. Two `Conn_JST_GH_03P` bus connectors (daisy-chain
  in/out) + a 120 Ω termination resistor in series with an **open-by-default**
  solder jumper, replicating VimDrones' own "120 Ω switchable, default OFF"
  feature.
- **E — Isolated RS-485 (U4, ADI ADM2795E) — NEW clean-room symbol:** see
  "ADM2795E clean-room symbol" below. Same daisy-chain-connector +
  switchable-termination pattern as Section D.
- **F — `J_ENC`:** AK7455 pigtail-compatible 7-pad direct-solder header, wired
  to a **second, dedicated** MCU SPI bus (`ENC_SPI_*`) separate from the TPM's
  own SPI bus — SPI naturally supports multiple devices via separate chip
  selects, so this needed no bus-sharing logic.
- **G — `J_FLEX`:** 1×8 2.54 mm header — `FLEX_UART_TX/RX`, `FLEX_TTL_GPIO`,
  `FLEX_PWM_IO`, `FLEX_BSHOT_IO`, `+5V`, `+3V3`, `GND`. Each signal is its own
  labeled pin (not a multiplexed/analog-switched shared pin) — the simplest,
  most robust hardware choice for a field-configurable header; firmware
  decides which lines are active per deployment. `FLEX_PWM_IO` and
  `FLEX_TTL_GPIO` are plain bidirectional/timer-capable MCU GPIOs, so the same
  pins serve equally as **servo PWM/TTL command outputs** (see deployment
  mode 3 above) or as sensor/telemetry inputs — direction is a firmware
  choice, not a hardware one.

## ADM2795E clean-room symbol (`GW_ADM2795E`) — SUPERSEDED, historical record

**This board no longer uses ADM2795E or the `GW_ADM2795E` symbol at all** — RS-485
is TI **ISOW1412** fleet-wide as of 2026-07-26 (REFERENCES.md REF-SENSOR-010; see
"Stackable" above). Kept below as the historical record of the defect that was
found and fixed in Pilot/XO while this board was still being designed against
ADM2795E; that fix (`avionics/kicad/fix_wash_zoe_isolators.py`) has since shipped.

**The `ADM2795EBRWZ` symbol already embedded in `Pilot.kicad_sch` and
`XO.kicad_sch` has incorrect pin numbers** — found while researching this
board. Its pin list assigns a pin **17** to a 16-pin part and a duplicate pin
number **20** to two different pin names (`VCC1` and `GND2`), inconsistent with
the real ADM2795E datasheet (Analog Devices Rev D, 16-lead SOIC_W / RW-16
package). It was evidently cloned from the ISOW1044 (20-pin) symbol template and
never corrected. **This board does not reuse that symbol.** `GW_ADM2795E` was
authored fresh from Table 10 ("Pin Function Descriptions") of
`avionics/datasheets/adm2795e.pdf`, read directly for this task:

| Pin | Name | Pin | Name |
| --- | --- | --- | --- |
| 1 | VDD1 | 9 | GND2 |
| 2 | GND1 | 10 | GND2 |
| 3 | TxD | 11 | A |
| 4 | DE | 12 | GND2 |
| 5 | RE̅ | 13 | VDD2 |
| 6 | RxD | 14 | B |
| 7 | NIC | 15 | GND2 |
| 8 | GND1 | 16 | VDD2 |

Footprint: `Package_SO:SOIC-16W_7.5x10.3mm_P1.27mm` (real KiCad system
footprint, matches the datasheet's RW-16 package body). **The Pilot/XO defect
has since been fixed** (`avionics/kicad/fix_wash_zoe_isolators.py`, 2026-07-26)
as part of the same fleet-wide swap to ISOW1412 — see REFERENCES.md
REF-SENSOR-010 and "Removed / Superseded Citations".

## Open items

1. **Signal routing — in progress, 2026-07-26.** Superseded the earlier
   "reverted naive routing" state below: the headless Specctra DSN/SES bridge
   (`tools/export-specctra-dsn.py` + freerouting 2.2.4 + `tools/import-specctra-ses.py`)
   is a real, collision-aware autorouter and **does** work in this environment
   (the "no `freerouting` binary" limitation below was from an earlier session
   without it installed). Routing the deployed `N_STACKS=4` board is in
   progress at time of writing; see `avionics/WBS.md` for the current
   unrouted-net count. ~~An earlier attempt at automatic straight-line routing
   was tried and reverted: a naive minimum-spanning-tree route made DRC
   measurably worse (114 unconnected → 266 errors, including 48 actual shorts)
   — that finding is about naive straight-line routing, not freerouting, and
   no longer applies.~~
2. **RESOLVED, 2026-07-26.** The `starved_thermal` class (GND pads that can't
   get 2 thermal-relief spokes at QFN/fine pitch) is fixed board-wide by
   `avionics/kicad/fix_starved_thermal_pads.py` — a general, DRC-driven fixer
   (re-derives the offending pad list from a fresh DRC pass each run, not
   hardcoded to specific references) that sets those pads to a solid zone
   connection. Verified at both `N_STACKS=1` and `N_STACKS=4`. DRC is
   **0 hard violations**.
3. **RESOLVED, 2026-07-26 — moot.** This item assumed ADM2795E (signal-only,
   needs an external isolated DC-DC for VDD2). RS-485 is now **ISOW1412**
   (REFERENCES.md REF-SENSOR-010), which has its **own integrated isolated
   DC-DC** — no `U_ISO_DCDC` module is needed at all, and none is placed.
4. **MSPM0 GPIO → peripheral pinmux** (SPI0/SPI1/UART0/UART1/CAN/GPIO
   assignments) is a defensible datasheet-capable assignment, not yet
   cross-checked against the MSPM0G3507 pinmux tables — the same caveat
   Observer's own carrier schematic already carries for this same MCU.
5. **Firmware** is out of scope for this hardware task. The gateway needs an
   AP_Periph-derived (not stock) firmware image: DroneCAN publish/subscribe on
   CAN-FD, a mirrored publish on RS-485, TPM-backed message signing, plus
   (encoder role) an AK7455 SPI driver or (ESC role) a DShot/BDShot master.
   Firmware in ArduPilot's AP_Periph is GPLv3 — a separate licensing domain
   from this CC-BY-4.0 hardware design (same relationship every ArduPilot-based
   board in this project already has).
6. **`Pilot.md` §13** still lists a legacy AS5600 I²C `J_ENC` — needs a
   documentation-only edit to note the encoder is now read via this gateway,
   not directly. Flagged, not edited here (Pilot's own file).
7. **LibreServo v2 RS-485 servo bus (added 2026-08-02), not resolved — winch
   only since 2026-09-17.** See "Servo actuator gateway" above — `J_FLEX` has
   no local RS-485 transceiver for the differential bus the SPT5425LV/LibreServo
   v2 winch servo needs. The nacelle tilt is moot here: its Open-Secure-ESC
   controller (REF-ESC-001) sits on the trunk directly. Decide the interim
   transceiver approach (dedicated part fed from `FLEX_UART_TX/RX`, or extend
   the existing isolated RS-485 trunk) before winch firmware bring-up. **Watch for a bigger change:**
   per the LibreServo v2 fork maintainer, the fork's in-progress isolated
   RS-485 + isolated CAN-FD + SLB9672 TPM upgrade is intended to let a
   converted servo attach **directly** to the airframe's isolated CAN-FD/
   RS-485 trunks as its own self-signing bus node — no gateway bridge at all
   for that application. Not shipped yet (schematic-only, no firmware port,
   TPM not started as of 2026-08-02); if/when it lands, this board's role for
   the winch/nacelle-tilt servos may be eliminated rather than just rewired.
   Re-check before committing to either interim transceiver option above.
8a. **Cargo-door gateway instance (added 2026-09-21).** Deployment 4 above is
   specified and its shell mount points are cut (`docs/CARGO_DOOR_GATEWAY_SPEC.md`
   §8 GW-DOOR-1..7): build the `N_STACKS=1` instance, resolve the OpenServoCore
   physical layer (`FLEX_TTL_GPIO` role) and the PWM-fallback bench items before
   wiring `J_FLEX`. The RCS instance (Deployment 5, first build) is specification only until TEDF-11 and the G1 valve concept.
8. **SLB9672 → OPTIGA™ Trust M (added 2026-08-06), not resolved.** See the
   callout in "Section-by-section design" §C above and REF-SENSOR-016.
   Blocked on primary-datasheet access (network egress) and `kicad-cli`
   availability (ERC verification) — do not edit `U2`'s symbol/footprint
   until both are available and a real pin-to-pad table is in hand. Also
   needs an I²C bus assignment decision (this is not a pin-for-pin swap).

## Verification

- `kicad-cli sch erc CAN-PERIPH-GW-1.kicad_sch --severity-all`: **0 errors**,
  74 warnings — all `lib_symbol_issues` (no project sym-lib-table entry for the
  embedded lib_symbols) and `endpoint_off_grid` (auto-placed label coordinates
  off the 50 mil grid). Confirmed identical warning classes appear on this
  project's own `Observer.kicad_sch` (0 errors / 141 warnings) — a pre-existing,
  accepted characteristic of this project's generator-script workflow, not a
  defect introduced here.
- `kicad-cli pcb drc CAN-PERIPH-GW-1.kicad_pcb --severity-all`: 2 errors
  (documented above), 5 warnings (silk/copper edge-clearance and one isolated-
  copper sliver — cosmetic, first-pass placement), 86 unrouted nets (documented
  above).

## Bill of Materials (new parts introduced by this board)

| Ref | Part | Package | Datasheet |
| --- | --- | --- | --- |
| U1 | TI MSPM0G3507 | QFN-48-1EP 7×7 mm | REF-SENSOR-004 |
| U2 | Infineon SLB9672XU2.0 | PG-UQFN-32-1,-2 | `SLB_9672XU20_Infineon.pdf` |
| U3 | TI ISOW1044BDFMR | SOIC-20W 7.5×12.8 mm | `isow1044.pdf` |
| U4 | ADI ADM2795EBRWZ | SOIC-16W 7.5×10.3 mm | `adm2795e.pdf` |
| U_REG_3V3 | TI TLV62569DBVR | SOT-23-6 | ti.com/lit/ds/symlink/tlv62569.pdf |
| U_ISO_DCDC | TBD — isolated 1 W DC-DC | TBD | open item |

## Related Files

- `avionics/kicad/ENC-NACELLE-1.md` — the AK7455 tilt-encoder board this
  gateway's `J_ENC` mates with.
- `avionics/kicad/Observer/Observer.md` — source of the MSPM0G3507/SLB9672/ISOW1044
  clean-room symbols reused here.
- `docs/references/vimdrones_can_periph_pico_v1.0.stl`,
  `docs/references/vimdrones_esc_s50_v1.0.step` — mechanical reference models
  already in the repo for the two VimDrones products this board's concept
  draws on (informational/fit reference only, not electrically reused).
- `REFERENCES.md` — REF-SENSOR entries for ISOW1044/ADM2795E/SLB9670, and the
  Wash/Zoë ADM2795E pin-numbering defect note.

---

## 2026-08-03 — Trust-module MCU/TPM retarget

The trust module on this board now uses **TI MSPM0G3518-Q1 (`M0G3518QRHBRQ1`)** (32-pin RHB VQFN 5×5 mm, 256 KB flash / 128 KB SRAM) and the
**Infineon SLB 9672AU2.0** TPM (PG-UQFN-32-1,-2, extended −40 to +105 °C), superseding the
MSPM0G3507 and SLB9670VQ2.0.  Parts and the specifications applied are catalogued as
REF-SENSOR-017 and REF-SEC-002 in `REFERENCES.md`; the change was applied by
`avionics/kicad/retarget_mspm0g351x_slb9672.py` and `avionics/kicad/retarget_pcb_footprints.py`,
which also wrote `.pre-g351x` backups beside each edited file.

Each of the four tiled lanes drops from the 48-pin RGZ to the 32-pin RHB package. The
RHB-32 bonds out **PA0–PA27 only** — no PBx port exists (SLASFA6B Fig 6-6) — so the five
signals that were on PBx were rehomed onto free PA pins that still carry the required
function:

| Signal | was | now | function |
|---|---|---|---|
| `RS485_TX` | PB15 pad 25 | PA8 pad 12 | `UART1_TX` PF2 |
| `RS485_RX` | PB16 pad 26 | PA9 pad 13 | `UART1_RX` PF2 |
| `RS485_DE` | PB2 pad 14 | PA21 pad 25 | GPIO |
| `RS485_FLT_N` | PA8 pad 16 | PA22 pad 26 | GPIO |
| `FLEX_PWM_IO` | PB3 pad 15 | PA25 pad 29 | `TIMA0_C3` PF5 |
| `FLEX_BSHOT_IO` | PB6 pad 20 | PA26 pad 30 | `TIMG8_C0` PF4 |

PA10, PA11 and PA27 are left spare. All 30 connections per lane are accounted for; the
schematic netlist was verified pad-for-pad against this table after the change.

**The PCB needs re-routing.** `U1_1` and `U1_2` were re-anchored on their original origins
and rotations, but going from 48 pads at 7×7 mm to 32 pads at 5×5 mm leaves every trace
into them dangling. `U1_3`/`U1_4` are in the schematic but were never placed, so only two
lanes exist on the board today.

Open items from this pass are tracked in `TODO.md` §1.2d — read those before ordering
anything from this board.
- `REFERENCES.md` — REF-SENSOR entries for ISOW1044/ADM2795E/SLB9672, and the
  Pilot/XO ADM2795E pin-numbering defect note.

### DRC status after the retarget

Measured in place (a `.kicad_pcb` copied away from its project directory loses the
sibling `.kicad_pro` custom rules and netclasses, and the counts become meaningless):

| Board | before | after |
|---|---|---|
| Observer | 289 | 289 — unchanged |
| CAN-PERIPH-GW-1 | 743 | 804 |

The gateway's +61 are `clearance` violations in the MCU area, where the 48-pin traces
still run to a footprint that is now 32 pads at 5 x 5 mm. They clear with the manual
re-route tracked in TODO.md 1.2d.

The exposed-pad corrections are applied as an in-place edit of the placed footprint
(library reference, Value and the thermal pad only). Rebuilding the footprint from the
library instead would discard whatever the board author tuned on that instance — mask
margins, pad clearance overrides, zone connections — which showed up as ~180 spurious
clearance / solder-mask-bridge / shorting violations on Observer before this was fixed.
