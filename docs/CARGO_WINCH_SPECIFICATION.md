# Cargo Winch — Motor, Ratchet and Spool Support Specification

**Author:** Steve Griffing, PE(CSE), CISSP-ISSEP, CPP
**Drafted by:** Claude Haiku 4.5 (Anthropic), 2026-07-27
**Rev C drafted by:** Claude Sonnet 5 (Anthropic), 2026-08-02
**Rev C1 (§5.5 load-cell ADC change) drafted by:** Claude Sonnet 5.5 (Anthropic), 2026-10-20; owner decision by Steve Griffing
**License:** CC BY-SA 4.0 — creativecommons.org/licenses/by-sa/4.0 (SPDX-License-Identifier: CC-BY-SA-4.0)
**Revision:** C1 (2026-10-20)
**Supersedes:** the Rev P/Q/R N20 winch train (see "Superseded Hardware" below); Rev C
additionally supersedes Rev B's servo selection (STS3215 → SPT5425LV + LibreServo v2)

> **Rev C replaces the winch's servo — STS3215 → SPT5425LV + LibreServo v2 —
> as part of a fleet-wide standardisation across all three high-torque servos on
> the airframe** (this winch, plus the 2× nacelle tilt servos, previously
> DS3218MG). See §3.1/§3.1.1/§3.9/§5.1/§6/§7 below for what changed and why;
> everything else in Rev B (spool support architecture, ratchet, line-shed,
> containment) is carried forward unchanged. See
> `REFERENCES.md` "Servo Fleet Standardisation, 2026-08-02" for the fleet-wide
> rationale and REF-SENSOR-013/014/015 for the individual part records.

> **Rev B corrects four substantive errors in Rev A** (same date, first pass):
> Rev A specified PWM servo control (the STS3215 is a **TTL serial-bus** servo);
> invented a 50 lbf design load and 0.25 in line against the airframe's real
> 3.92 N payload load and 0.5 mm Dyneema; described the ratchet as a
> **bidirectional** lock when the requirement is a **one-way** ratchet
> (retract-free, pay-out-locked); and specified the line as permanently anchored
> to the spool, which directly contradicts the line-shed requirement. Rev A
> should not be used.

---

## 1. Scope and Requirements

Ten requirements drive this revision:

| # | Requirement | Where satisfied |
|---|---|---|
| R1 | Cargo winch motor is a **SPT5425LV servo converted with LibreServo v2** (Rev C; was STS3215 under Rev B) | §3.1 |
| R2 | **Normally-engaged** safety ratchet on the spool | §3.4 |
| R3 | Spool supported at **both ends**, not cantilevered on the motor axle | §3.2 |
| R4 | No power → spool may **retract**; power required to retract the catch and permit **pay-out** | §3.4, §5.2 |
| R5 | Line force above max available lift → **slow unwind, line runs off the spool** so the UAV cannot be fouled | §3.6, §4.3 |
| R6 | One **CAN-PERIPH-GW** (`N_STACKS=1`) drives both the servo and the catch | §5 |
| R7 | **Spool position reported to the aircraft throughout pay-out and shed**, until the line departs | §3.7 |
| R8 | Overload sacrifices a **cheap printed part**, never the servo | §3.8 |
| R9 | Servo operating mode suits multi-turn travel **and** a slipping spool | §3.9 |
| R10 | **The spool can never leave the cargo bay.** No failure — including its own designed wear — may release it as a projectile | §3.10 |

*"Everything is shiny." — Flight Engineer Frye*

---

## 2. Superseded Hardware

The Rev P/Q/R cargo winch train is retired in full. Every item below is removed
from the active BOM and must not be carried into the next letter revision.

| Superseded item | Rev P/Q/R definition | Why it is retired |
|---|---|---|
| **N20 300RPM 6V gearmotor** (`N20-WINCH`) | Brushed gearmotor, 3 mm D-shaft | Replaced by STS3215 (R1). Open-loop brushed motor with no position feedback and no bus interface. |
| **`cargo_winch_motor_mount.stl`** | CF-PETG U-channel, 36 × 28 × 15 mm, 25 g; zip-tie motor retention; 4× M2 self-tap into gondola ceiling | **Cantilever mount** — its docstring states "spool on motor output shaft hangs into gondola interior below the bracket." Directly violates R3. |
| **`cargo_winch_spool.stl`** | PETG, core OD 20 mm, flange OD 26 mm, 22 mm wide, 15 g; **3.15 mm D-bore for the N20 shaft**; M2 set-screw; **tangential Dyneema anchor slot** | Bore and set-screw exist only to hang the spool off the N20 shaft (violates R3); the anchor slot permanently ties the line to the spool (violates R5). |
| **DRV8833 as winch driver** | Dual H-bridge, 1.5 A/ch | The STS3215 is a bus servo with an integrated driver — no external H-bridge. **See note below.** |

> **DRV8833 scope note.** `cargo_drv8833_tray.stl` and `DRV8833-CARGO` are **not**
> deleted by this change. The Rev R BOM assigns both DRV8833 channels to the
> **door** and **payload-release** SG90 servos (Ch-A / Ch-B), not to the winch.
> Only the winch's dependency on it is removed. Consolidating the door and
> release servos onto the same CAN-PERIPH-GW is plausible (its `J_FLEX` header
> exposes a spare `FLEX_PWM_IO`) but is **out of scope here** and is filed as an
> open item in `airframe/fuselage-mid/WBS.md`.

**Retained unchanged:** `DYNEEMA-SK75` (0.5 mm braid × 2 m, ~300 N break,
60 N WLL), re-hosted onto the gateway rather than TACCO — see §5.
**Replaced 2026-10-20:** `HX711-LC` (24-bit tension ADC module) → `LC-ADC`
(TI ADS1231 sense board), also hosted on the gateway — see §5.5.

### 2.1 Why the cantilever fails, numerically

The retired mount hangs the 22 mm-wide spool off the N20's 3 mm output shaft,
placing the line load ~11 mm outboard of the gearbox bushing face:

```
M_bushing = F_line × 11 mm = 8.0 N × 0.011 m = 0.088 N·m
```

The 3 mm shaft itself survives this (σ = Mc/I = 88 × 1.5 / 3.976 = **33 MPa**),
but the load path terminates in the N20's sintered-bronze output bushing, which
is a locating bushing, not a load-bearing journal. Under the 2.5 g dynamic
factor this document uses for cargo events (`docs/structural_analysis.md` §6
landing-impact convention) the side load reaches **20 N at 11 mm**, and the
failure mode is bushing wear and output-shaft bind — a jammed winch with a
payload hanging under the aircraft. This is the concrete reason R3 exists.

---

## 3. Mechanical Design

### 3.1 Motor — SPT5425LV + LibreServo v2 (Rev C; supersedes the Rev B STS3215 selection)

> **SUPERSEDED 2026-12-20 (owner): Feetech STS3032, standard single-shaft (REF-SENSOR-071;
> the dual-shaft C036, REF-SENSOR-070, was also offered and also fits).** On the
> belly panel the SPT5425LV's 40.5 mm body cut the starboard lower hull wall with the
> spool on the centreline (`tools/winch_packaging_fit.py`). The STS3032 is
> 31.9 mm along the shaft, 32 x 12 mm across the ears, mounted long side aft, and clears the hull and every other
> cargo item with the spool and the fairlead on the centreline. Stall 4.5 kgf·cm at
> 6 V and 3.5 at 4.8 V, so about 4.0 kgf·cm at RAIL-2 5.4 V (linear interpolation,
> ESTIMATE) against the 3.2 kgf·cm requirement (§4.2); rated 1.5 kgf·cm at 6 V against
> 1.06 kgf·cm at the flange radius. 20.6 g (was 60 g). Native half-duplex TTL serial bus,
> which is what `J_FLEX` was built for, so the RS-485 transceiver item (§5.1.1) falls away
> (to confirm in §5). It has a 12-bit magnetic encoder, but its multi-turn count is lost
> at power-off, so the AK7455 spool encoder (§3.7) stays. Stall current 1.2 A at 6 V
> (published, replaces the 1.2 A placeholder). The text below is the SPT5425LV record.

**Rev C change.** The winch servo is now an **SPT5425LV** standard hobby servo body
with its factory control PCB replaced by **LibreServo v2** (the
`stab-rabbit-coding` fork), converting it into a serial-bus servo with a 360°
absolute magnetic position sensor. This is one of the three high-torque servos
on the airframe (the other two are the nacelle tilt servos, also converted —
`REFERENCES.md` "Servo Fleet Standardisation, 2026-08-02"), standardised onto
one physical servo/board combination. Unlike the STS3215 it replaces, the
SPT5425LV + LibreServo v2 combination has **published, sourced specifications**
(REF-SENSOR-013/014) — the STS3215's never-resolved scanned-PDF datasheet gate
does not carry forward.

| Parameter | Value | Provenance |
|---|---|---|
| Servo body | SPT5425LV (Shantou SiPaiTe / "SPT Servo") | REF-SENSOR-013 |
| Control board | LibreServo v2 (`stab-rabbit-coding` fork), <https://github.com/Stab-Rabbit-coding/LibreServo_v2> | REF-SENSOR-014 |
| Mechanical mod | Internal rotation-limiting pin **removed** — §3.1.2 | REF-SENSOR-013 |
| Interface | **RS-485 half-duplex serial bus**, daisy-chainable, CRC-16 | §3.1.1 |
| Supply | LibreServo v2 accepts 4.5–18 V (recommended 5–14 V); driven at 5.4 V nominal from Flight Engineer RAIL-2 `5V_OBS`, unchanged from Rev B | `docs/POWER_DISTRIBUTION.md` §3.2.1; REF-SENSOR-014 |
| Stall torque (servo body, native) | 24 kgf·cm (2.35 N·m) @ 4.8 V, 26 kgf·cm (2.55 N·m) @ 6.0 V | REF-SENSOR-013 — comfortably clears the §4.2 requirement below |
| Mass | ~57 g (servo body) + LibreServo v2 PCB (not separately published; treat as included in the ~57 g class figure pending a bench weigh-in) | REF-SENSOR-013 |
| Case envelope | 40.5 × 20 × 40.5 mm | REF-SENSOR-013 — resolves the §3.3 `PEDESTAL_PORT` case-envelope gate that blocked pedestal generation under Rev B |
| **Required** output torque | **≥ 3.2 kgf·cm (0.31 N·m)** at the coupler (unchanged) | Derived, §4.2 |
| **Required** side load on output | **0 N** — see §3.3 (unchanged) | Derived, R3 |
| **⚠ Not yet verified** | Stall/running current at 5.4 V (needed to finalize the §5.4 RAIL-2 budget) and the exact pin-removal procedure (§3.1.2) — neither figure is published by the sources above | REFERENCES.md "Open Standards Verification Items" |

> **Gate resolved, one gate remains.** Rev B's blocking issue was the STS3215's
> unreadable scanned datasheet — case envelope, torque, mass and stall current
> were all unverifiable. The SPT5425LV's envelope, stall torque and mass are
> published on the manufacturer's own product page and an independent servo
> database (REF-SENSOR-013), which **unblocks pedestal/mounting-hardware
> generation** (§3.3). Stall current is still not published anywhere sourced,
> so the RAIL-2 budget in §5.4 below carries the old STS3215-era 1.2 A figure
> forward as a placeholder — bench-measure before final sizing. Per root
> `AGENTS.md` §4, this is logged in `REFERENCES.md` REF-SENSOR-013 and the Open
> Standards Verification Items table. **Do not fabricate the current figure.**

#### 3.1.1 Interface — RS-485 differential serial bus, not single-wire TTL

LibreServo v2's daisy-chain bus is **genuine differential RS-485** (an A/B
pair driven by an onboard transceiver — SIT3485 on the shipped v2.3.1 board,
being upgraded upstream to an isolated ADM2587E), at up to 9 Mbps with CRC-16
framing. This is a materially different electrical scheme from the STS3215's
**single-wire half-duplex TTL** bus that Rev B designed around, and it changes
the electrical integration story in §5.1 below:

- Rev B's plan reused `CAN-PERIPH-GW-1`'s `J_FLEX.FLEX_TTL_GPIO` — a single
  bidirectional MCU GPIO pin — with an open item to add direction-steering
  hardware for the STS3215's single-wire half-duplex protocol (§5.1.1, now
  historical).
- Rev C's SPT5425LV/LibreServo v2 servo instead needs a true differential
  RS-485 link. `J_FLEX` exposes a bare `FLEX_UART_TX/RX` pair but **no RS-485
  transceiver of its own for this local servo drop** — the gateway's onboard
  ISOW1412 (`RS485_A`/`RS485_B`) is dedicated to the board's own isolated
  uplink trunk to Pilot/XO, not intended as a shared local servo sub-bus
  without further isolation/topology review.
- **This is an open item, not resolved here** — see §5.1 and
  `REFERENCES.md` "Open Standards Verification Items" ("LibreServo v2 fork —
  RS-485 differential bus electrical integration").

#### 3.1.2 Mechanical mod — rotation-limiting pin removed for continuous rotation

Like most analog/digital hobby servos, the SPT5425LV's output gear/potentiometer
assembly includes a small internal mechanical stop that limits the output shaft
to roughly one physical turn, matched to the servo's stock potentiometer. This
is the "rotation blocking pin" the migration removes. Two things make removal
safe here, where it would not be on an un-converted servo:

1. **LibreServo v2 replaces the potentiometer with a 360° absolute magnetic
   encoder** (AEAT-8800, 16-bit) — the pin's only job, protecting the
   potentiometer wiper from over-travel, no longer applies once the
   potentiometer itself is gone.
2. **Position feedback and range limiting move from mechanical to firmware.**
   With the pin removed the servo can rotate continuously; whether a given
   installation actually *uses* that continuous range is a firmware/mode
   choice, not a hardware one (§3.9 for the winch's own mode).

The same physical mod is applied to all three high-torque servos for
commonality (one spare part, one firmware image with per-application
configuration) — see `REFERENCES.md` "Servo Fleet Standardisation,
2026-08-02" for why this is safe for the nacelle-tilt application too (its
real range limit is the external CF-PETG hard-stop blocks in the gear train,
not the servo's own internal pin).

**⚠ Not yet verified:** the exact pin location and removal procedure for this
specific part number. "Remove the limit pin/tab for continuous rotation" is a
well-documented technique on hobby servos generally, but has not been
confirmed by teardown of an actual SPT5425LV unit. Document the verified
procedure (with photos) in `graphical-build-guide/` before it is added to the
build guide as a build step — do not assume it matches a different
manufacturer's servo internals.

### 3.2 Shaft and spool support — supported at both ends (R3)

**Changed 2026-12-26 (Brief S7-PAWL, option C).** The former design clamped a fixed 0.16 in (4 mm) axle in both
pedestals. The servo sits on the same axis, so its bore through the port pedestal cut the port clamp away and left
the axle held at one end only. A steel tube that turns now replaces the axle, sleeve and circlips.

![Winch section and side view](figures/winch_pawl_engagement.png)

- **Tube:** 304 stainless, 0.375 in OD × 0.035 in wall × 1.77 in (9.53 × 0.89 × 45 mm). It runs through every
  printed part, so a cracked part stays captive (R10).
- **Bearings:** one R1038ZZ (3/8 × 5/8 × 5/32 in) in each pedestal, in a blind pocket with a positive-stop shoulder.
- **Ratchet ring and clutch collar:** each keyed to the tube by a 1/16 × 3/4 in cross pin. The pin sits in a slot
  closed at both ends, and the clutch springs hold the slot on the pin, so the pin cannot work out.
- **Drum:** free to turn on the tube. Only the clutch (§3.8) holds it.
- **Drive:** the servo coupler carries two ears in slots in the tube's port end. It transmits torque only. The horn
  screw (M2.3 × 5, REF-SENSOR-071 6-13) goes in through the tube bore.

**Assembly order:** ring pin into the tube; ring; drum with its two linings; pressure plate; springs and shims; collar.
Press the collar against the springs, insert the collar pin, and release. Fit the bearings and pedestals last.

### 3.3 New printed parts

All CF-PETG unless noted; 0.15 mm layers, 4 perimeters, 40 % gyroid infill
(root `AGENTS.md` §7). Load-bearing joints carry a 2-wall contact annulus and a
positive-stop shoulder — no friction-only fits.

| Part (STL) | Mass | Function |
|---|---|---|
| `cargo_winch_pedestal_port.stl` | 0.40 oz (11.3 g) | Port bearing pocket, and two posts that hold the STS3032 by its ears with four #2-56 x 3/8 in screws. Redrawn 2027-01-02: the cradle before it ran past the panel edge into the hull's port wall. Print foot down, support under the posts |
| `cargo_winch_pedestal_stbd.stl` | 0.70 oz (19.8 g) | Starboard bearing pocket; pawl pivot held on both sides; pawl spring pocket; solenoid saddle; hook pocket in its foot (§3.6.2). Print foot down, with support inside the pocket |
| `cargo_winch_spool_r2.stl` | 0.21 oz (6.0 g) | Drum; **no anchor slot** |
| `cargo_winch_ratchet_ring.stl` | 0.07 oz (2.0 g) | 24 teeth and the starboard clutch face; print flat |
| `cargo_winch_pressure_plate.stl` | 0.03 oz (0.9 g) | Port clutch face; print flat |
| `cargo_winch_clutch_collar.stl` | 0.06 oz (1.8 g) | Clutch spring seat; print flat |
| `cargo_winch_pawl.stl` | 0.01 oz (0.4 g) | Locking pawl; print flat |
| `cargo_winch_dog_coupler.stl` | 0.01 oz (0.3 g) | Lost-motion servo coupler; print on end |
| `cargo_winch_fairlead.stl` | 0.09 oz (2.6 g) | Line exit and hook socket: a 40° cone, 0.45 in (11.3 mm) mouth radius, into a 0.22 in (5.7 mm) radius bore. Keeps the retracted hook shut; three #4-40 screws |

Material: FDM PA12-CF (OD-26, OD-27).

**Spool geometry:** core OD 0.787 in (20 mm), usable width 0.614 in (15.6 mm), flanges 1.024 × 0.079 in (26 × 2 mm).
The 59 in (1,500 mm) of line needs 0.52 in (13.2 mm). The tangential anchor slot stays deleted (R5, §3.6).

### 3.4 Safety ratchet — normally engaged, one-way (R2, R4)

The ratchet is a **one-way** device, not a lock. Its default state permits
retraction and blocks pay-out. Since 2026-12-26 it only locks; the clutch (§3.8) sets the shed load:

| State | Power | Retract (wind in) | Pay out (unwind) |
|---|---|---|---|
| **Engaged** (default) | none | **Permitted** — pawl ratchets over the ramp faces | **Blocked** — pawl seats on the locking faces |
| **Retracted** | solenoid energised | Permitted | Permitted |

This is exactly R4: *without power the spool can retract, but power is required
to retract the catch to allow the spool to unwind.*

**Ratchet ring** — a separate part, pinned to the tube:

| Parameter | Value |
|---|---|
| Outside diameter | 30.0 mm (pitch radius 15.0 mm) |
| Teeth | 24 (15.0° pitch) |
| Face width | 3.0 mm |
| Tooth height | 2.0 mm |
| **Wind-in (ramp) face** | 30° from tangent — pawl rides over and clicks |
| **Pay-out (locking) face** | **10° undercut** — pulls the pawl in under load, so it never cams out |

**Pawl** — a strut 0.71 in (18 mm) from pivot to tooth, with its pivot on the tooth's tangent line. The pivot is a
#2-56 × 5/8 in button-head screw and locknut, held on both sides of the pawl, head inboard (a taller head takes the
Cargo Observer clearance). The nose drops 0.067 in (1.7 mm) into a
0.079 in (2 mm) tooth at every ring position.

**Pawl spring** — 0.225 lbf (1.0 N) at 0.342 in (8.7 mm) installed, in a blind pocket with shims at its closed end
(Brief S7-FM5 D). It only seats the pawl; it no longer sets a safety value.

**To pay out,** the servo first winds in about 1.5° to unload the pawl, the solenoid lifts the nose, and the servo then
lowers the load. Without the wind-in the undercut holds the pawl and the solenoid cannot lift it (firmware item).

**Hardware selected 2026-12-26** (`tools/winch_hardware_sizing.py`; McMaster sizes read on the product
page, Lee Spring values from a search excerpt and UNVERIFIED):

| Item | Selection | Result |
|---|---|---|
| Spring | Lee Spring CI 012E 05 S, 0.180 in OD × 0.012 in wire × 0.500 in free, 1.42 lbf/in | 0.225 lbf (1.0 N) at 0.342 in (8.7 mm) |
| Shims | McMaster 98126A017, 0.004 in × 0.1875 in OD | 0.025 N each; 0.200 in (5.1 mm) bore |
| Keeper insert | McMaster 94459A240, #2-56 × 0.157 in, 0.128 in (3.25 mm) hole | 0.063 in (1.6 mm) boss wall |
| Port pedestal servo column | Hollow, 0.079 in (2.0 mm) walls, open at the panel | 0.59 oz (16.8 g), was 1.35 oz (38.4 g) |
| Keeper post | 0.256 × 0.256 in (6.5 × 6.5 mm) PA12-CF, both pedestals | Bending FS 43 at the 1.80 lbf (8.0 N) shed load; the wall rule governs, not strength |

> **WITHDRAWN 2026-12-20 with the 2:1 rig (single line restored; slip stays
> 8.0 N, spring 1.0 N).** Former note: the slip shall shed at 4.0 N
> (0.90 lbf) of line tension, half the single-line 8.0 N, so the load still sheds
> at 8.0 N (1.80 lbf). The cam-out tooth force scales with the pawl spring force
> for a fixed undercut and lever ratio (friction held constant), so the planning
> spring is **0.5 N ± 0.1 N** installed (ESTIMATE, linear scaling); the bench
> trim with the set screw against a hanging test load sets the final value. The
> solenoid pull requirement (2.5 × spring) stays met. With the 8 oz payload the
> line carries 1.11 N, 3.6 × below the shed point, as before. Check on the bench
> that 0.5 N still re-seats the pawl under the vibration environment (open).

### 3.5 Catch actuator — fail-safe by construction

| Parameter | Value |
|---|---|
| Type | Pull-type linear solenoid |
| Supply | 5.4 V (RAIL-2), **only while paying out**: full voltage to pull in, then a reduced hold current by PWM on `FLEX_PWM_IO` |
| Part, accepted by the owner 2026-12-27 for the bench test | Adafruit 2776: 4.5 Ω, 1.1 A at 5 V, 0.18 lbf (80 gf, 0.8 N) at 0.12 in (3 mm), 0.44 oz (12.6 g) with its own return spring [REF-SENSOR-073]. DigiKey lists it as intermittent duty (search excerpt); body size is UNVERIFIED |
| Alternate | Delta DSTL-0216-05: continuous duty, 27 Ω, 0.2 A, 0.106 in (2.7 mm) stroke, 0.378 × 0.520 in body [REF-SENSOR-072]. DigiKey no longer carries it, and its pull force was not found |
| Link to the pawl | Loop of 0.032 in lockwire through a 0.047 in hole in the pawl's side lug and the plunger |
| Stroke | ≥ 0.07 in (1.7 mm) |
| **Required** pull | **≥ 0.11 lbf (0.5 N) over 0.07 in (1.7 mm)**; computed need 0.09 lbf (0.4 N) with the pawl unloaded |
| De-energised | Spring drives the pawl **into** engagement |

> **CAUTION:** The provisional solenoid is not rated for continuous duty. Holding it at full voltage dissipates about
> 6.5 W and can burn the coil or soften the printed saddle. Firmware shall drop to the hold current after pull-in and
> shall limit the on-time. Set both on the bench.

A solenoid is chosen over a second servo because de-energised means *engaged*
with no firmware involvement — the failure state is the safe state. (A limp
servo back-driven by the pawl spring would also work, but depends on the servo
being genuinely free when unpowered, which is a weaker guarantee.)

### 3.6 Overload line-shed (R5)

Two independent mechanisms, per the redundancy requirement of root `AGENTS.md`
§1 — one mechanical and powerless, one sensed:

**(a) Mechanical slip — primary, works with no power.** Above the shed load the drum slips between its two
clutch linings (§3.8). The pawl and ring stay locked. The line **pays out under a steady drag** instead of
releasing in free fall.

**(b) Sensed shed — secondary.** The load cell, read by the `LC-ADC` board (ADS1231, §5.5), reports line
tension to the gateway; above threshold the gateway energises the solenoid and
commands a de-rated pay-out (§5.3). This is the graceful path and it produces
telemetry; (a) is what protects the aircraft when power or firmware is gone.

**Line runs off the spool.** The Dyneema anchor slot is **deleted**. The inboard
end is whipped and heat-sealed and laid in a shallow tangential relief, retained
by wrap friction alone. Capstan holding force on the last two turns:

```
F_hold = F_tail · e^(µθ),  µ ≈ 0.1 (Dyneema on PETG),  θ = 2 turns = 4π rad
F_hold ≈ 0.2 N × e^(0.1 × 12.57) = 0.2 × 3.51 ≈ 0.7 N
```

0.7 N is far below the 8.0 N slip threshold, so once the spool has paid out to
its last turns the line **pulls free of the drum entirely** and falls away. The
`cargo_winch_fairlead.stl` throat keeps the freed end from wedging between
flange and pedestal on its way out.

#### 3.6.1 The winch is the only load release (owner, 2026-12-27)

The payload-release servo and its gateway are retired (plan 2026-11-15-002 OQ10). To set a load
down, the winch lowers it until the load cell reads slack, and the ground crew unhooks it. To drop
a load, the gateway lifts the pawl and the servo pays out until the line runs off the spool. The
line and hook leave with the load, so the spool needs a new line before the next slung flight.

> **WARNING:** Dropped line and load can injure people below. A commanded release should need two
> separate operator actions. The area below shall be clear.

> **CAUTION:** Without winch power, the line sheds only above the 1.80 lbf (8.0 N) slip load. An
> 8 oz (227 g) load weighs 0.50 lbf (2.2 N) and stays attached. The retired servo had the same limit:
> it also needed power.

The load must overcome the 0.16 lbf (0.7 N) that the last two turns hold (estimate above). An 8 oz
load does so with a factor of 3.2. A load lighter than about 2.5 oz (71 g) may hang on; measure
this in the line-shed bench test.

#### 3.6.2 Gravity cargo hook (owner, 2026-12-27)

![Hook in four positions](figures/cargo_hook.png)

A scissor claw hangs on the line. It has no servo and no spring. `tools/cargo_hook_fit.py` holds the
geometry and is the gate (PASS 2026-12-27); `--figure` draws the figure.

1. **Pick up.** The hook comes down over a knob on the payload. Its own weight drives the claws apart
   on the knob. The worst opening margin is 2.4 with friction 0.30 [ASSUMED].
2. **Hold.** Line tension shuts the claws under the knob. A slack line does not open them: with the
   knob inside, the weight of the claws shuts them.
3. **Transit.** Pulled home, the linkage elbows seat in a cone in the fairlead. The claws can open
   only if the elbows move out and up, into the cone. Each tip can move 0.023 in (0.6 mm); it needs
   0.125 in (3.2 mm) to free the knob.
4. **Shed.** The cone does not wedge the hook: its half angle is 40°, against a friction angle of
   16.7°. By that analysis the hook and load drop out when the line runs free. Bench-test this.

| Item | Value |
|---|---|
| Payload knob | 1/2 in (12.7 mm) ball on a 1/4 in (6.35 mm) neck, neck about 5/8 in (16 mm) clear |
| Widest neck the socket locks | 0.63 in (16 mm) |
| Lead-in | the knob center within about 0.25 in (6 mm) of the hook center |
| Parts | 4 arms, 3 links, 1 spacer, all 0.060 in 304 stainless; 4 pins, 1/16 in |
| Mass | 0.56 oz (15.9 g). The weight works the claws and pulls the line out |
| Strength | factor 18 on yield [REF-MAT-006] at 2.37 lbf (10.55 N), the top of the clutch's shed range |
| Pulled home, upright | hangs 1.45 in (37 mm) below the belly skin |

Socket asked of the fairlead, from the belly's outside face (drawn 2026-12-27, WBS
CARGO-HOOK; the envelope passes the duct layout check, provisional): mouth radius 0.446 in (11.32 mm); cone at 40° half angle to 0.264 in (6.70 mm);
bore radius 0.224 in (5.70 mm) to 0.705 in (17.9 mm); line lip to 0.823 in (20.9 mm). The hook seats and
locks in Theme H's drawn fairlead mesh (checked 2026-12-27).
The friction angle needs a test on the printed cone.

> **WARNING:** The simple claw grips again if the line is reeled in with the knob still inside it.
> After a set-down, the ground crew shall spread the claws and lift the hook clear before hoisting.
> Keep hands away from the hook while the winch has power. (Owner, 2026-12-27: the crew lifts the hook
> off; no alternating latch.)

> **CAUTION:** The hook pulled home leaves about 1.7 in (43 mm) under it on the landing gear, and
> about 0.5 in (12 mm) after a hard landing. Set the load down before landing: a carried load touches first.

**Stowed flat when not in use** (owner, 2026-12-27; `tools/cargo_hook_stow_fit.py` PASS; drawn into
the starboard winch foot, `generate_cargo_mounts.py`). An empty hook lies in a closed pocket in the belly panel, starboard and aft of the
fairlead, with nothing below the skin. A slung load still rides upright in the socket, claws locked.

![Hook stowed flat in the belly panel](figures/cargo_hook_stowed.png)

![The pocket is one part with the starboard winch foot](figures/winch_foot_pocket.png)

| Item | Value |
|---|---|
| Pocket | 1.22 × 2.46 in (31 × 62.5 mm) outside; top 0.38 in (9.6 mm) above the belly's outside face, 0.54 in (13.6 mm) over the fingertip recess |
| Forward end | the ring slides under a lip 0.16 in (4 mm) long; line tension pulls it farther in |
| Claw end | two printed snap fingers. Computed hold 2.0 to 3.7 lbf (8.9 to 16.6 N) for friction 0.10 to 0.40 [ASSUMED] |
| Socket | the cone keeps its shape. A groove 0.063 in (1.6 mm) wide for the line meets it; the hook is 0.24 in (6.1 mm) thick and cannot enter |
| Printed part | one part with the starboard winch pedestal (`generate_cargo_mounts.py`). It drops through a cutout in the belly panel, flush with the panel's outside face, which is the canonical belly (Z 3.15 in / 80 mm; until 2027-01-02 both were drawn 0.28 in / 7 mm too high), and its flange bears on the panel's inside face. The solenoid column stands on the pocket's roof |
| Screws | four #4-40 flat heads from outside with locknuts: two through the flange, two up the claw-end corners. They replace the foot's two M3 bolts and its backing plate |
| Strength | 99.5th percentile stress 2,575 psi (17.8 MPa) at the 67.4 lbf (300 N) line break x 1.5, and 1,152 psi (7.9 MPa) at the 79.4 g crash load x 1.5, against 5,802 psi (40 MPa); the solid foot it replaces reads 2,836 and 1,514 psi (`tools/winch_foot_strength.py`, flat panel, screws rigid). One corner brick at the panel cutout reaches 6,100 psi (42 MPa) at line break: round the cutout's corners (S48) |
| Panel removal | tip the starboard edge down while lowering, to 30° at 1.2 in (30 mm) down, then lower it out (`tools/belly_panel_way_out.py`, 2027-01-02, against the published hull walls). Was 24° after 0.9 in, which cleared the frame lands but not the hull's port wall |
| Added mass | 0.18 oz (5.0 g): 2.6 g printed, 2.4 g fasteners less the plate, ESTIMATE |

To stow: pay out about 6 in (150 mm) of line. Slide the ring under the lip with the claws low, and lay
the line in its groove. Press the claws up until both fingers snap. Take in the slack. To deploy: hook a
fingertip over the claws in the recess and pull down, then slide the ring aft.

> **CAUTION:** The winch shall be inhibited while the hook is in the pocket. Paying out piles loose line
> in the bay, and reeling in pulls the hook against the pocket up to the shed load. Nothing senses this
> state.

**Winch inhibit, PROVISIONAL** (not yet confirmed by the owner; not yet in firmware). The winch gateway shall
refuse every winch command unless a cargo flight is set and the crew has confirmed that the hook is out of
its pocket. The default at power-up shall be off. This adds no parts, but it relies on the crew's check.

If the fingers fail, the hook stays on the line and hangs just below the belly.

### 3.7 Spool position sensing, and the servo back-drive problem (R7)

**The question this section answers:** during an overload shed, does the servo
turn as the line pays out, and can its encoder keep reporting spool position?

**Under the Rev B coupling, yes — but that answer is load-bearing in a way Rev B
did not acknowledge, and it is conditional on something not yet verified.**
The dog coupler's lost motion is only a few degrees of dead band; once taken up,
the spool bears on the servo dog and back-drives it. Servo and spool are rigidly
coupled for all but that dead band, in both directions. So the spool cannot pay
out *unless* it can turn the servo's gear train.

#### 3.7.1 Back-drive is in series with the safety threshold

The shed threshold is not set by the pawl alone. The spool must overcome the
pawl cam-out **and** the servo's back-drive resistance:

```
F_shed = ( T_pawl + T_backdrive ) / r_line
```

`T_backdrive` is unknown, and the budget for it is brutally small. §3.6 sets the
threshold at 8.0 N with a bench-calibration tolerance of ±1.0 N. At
r_line = 10.3 mm that entire tolerance is:

```
±1.0 N × 0.0103 m = ±0.0103 N·m = ±0.105 kgf·cm
```

**0.105 kgf·cm is the whole error budget.** A high-ratio geared servo of the
SPT5425LV's 25 kgf·cm class will typically resist back-drive by *several*
kgf·cm — one to two orders of magnitude more. If that holds here, then:

- the ratchet cams out at 8.0 N exactly as designed, **and the spool still does
  not turn**, because the servo gearbox holds it;
- the powerless mechanical shed (§3.6a) — the path that exists precisely for
  when power and firmware are gone — **does not function at all**;
- worse, `T_backdrive` varies with temperature, wear and lubricant, so even if
  shed does occur the threshold is not repeatable, which is unacceptable for a
  safety function whose whole purpose is a predictable release point.

This was the top open item as written. **§3.8 supersedes it** (2026-12-26): the clutch sits between the drum and
the tube, so the drum slips whether or not the servo can be back-driven. No `T_backdrive` measurement is needed.

#### 3.7.2 Three couplings, and why the servo encoder cannot be the answer

| Coupling | Normal lowering | Powerless shed | Servo encoder during shed |
|---|---|---|---|
| **(A) Rigid dog** (Rev B as written) | Servo controls descent ✓ | **Only if back-drivable** — threshold polluted by `T_backdrive` | Tracks ✓ |
| **(B) Torque-limiting slip clutch** above working torque, below overload | Servo controls descent ✓ | Clean — `T_backdrive` out of the equation ✓ | **Does not track** ✗ (servo stays put) |
| **(C) Overrunning one-way clutch** | **Broken** ✗ — servo could never pay out under control | Clean ✓ | Does not track ✗ |

(C) is rejected outright: it would make controlled lowering impossible.
**§3.8 selects (B)** and locates the clutch on the drum flanges, which is
why the "does not track" column costs nothing — the AK7455 is on the spool
(§3.7.3) and reads true angle through any slip. The trade is closed; no
`T_backdrive` measurement is needed to decide it.

Two further defects apply to the servo encoder **even in case (A)**, where it
does rotate:

1. **It wraps.** Paying out 1500 mm at r = 10.3 mm is **23.2 spool turns**. A
   single-turn absolute servo encoder wraps ~23 times, so it reports angle, not
   position, without firmware turn-accumulation.
2. **It can be outrun.** If a snag releases, the payload approaches free fall:
   over 1.5 m that is 5.4 m/s, **527 rad/s ≈ 5,030 rpm** at the spool. Nyquist
   alone needs > 168 samples/s; reliable wrap-counting needs **≥ 840 Hz**
   (10 samples/rev). Above that the accumulated turn count is simply wrong.

And the case the mechanical shed exists for — **total power loss — has no
telemetry at all.** No power, no encoder, no gateway, no CAN frame. Encoder
coverage applies to the *powered* overload path (§3.6b) only. Nothing reports
spool position during a powerless shed, by construction.

#### 3.7.3 Resolution — sense the spool, not the servo

Spool position is measured **directly at the spool**, independent of the servo
and of whichever coupling §3.7.1 resolves to:

| Parameter | Value |
|---|---|
| Sensor | **AKM AK7455** off-axis magnetic angle sensor [REF-SENSOR-008] |
| Why this part | Already fleet-standard for nacelle tilt; clean-room symbol and footprint exist; **no new part number** |
| Interface | SPI → the gateway's **existing `J_ENC`** 7-pad header, on a dedicated SPI bus separate from the TPM's — **no board change** |
| Target | **Ring magnet around the tube**, 16 mm OD × 10 mm ID × 5 mm, magnetised across its diameter, bonded in the port face of the spool and closed in by the pressure plate. Turns with the drum |
| Sensor position | `ENC-NACELLE-1` board on a printed post under the drum, chip 0.65 in (16.5 mm) from the axle, board square to the axle; two brass #2-56 screws |
| Flux at the chip | 16 to 35 mT computed; the part needs 10 to 70 mT off-axis [REF-SENSOR-008]. Turn the low-flux alarm (about 15 mT) off |
| Error before calibration | About ±22°, always turning the same way, so the sensor's own linearity table can correct it. AKM's off-axis calibration steps are still needed |
| Sample rate | **≥ 1 kHz** (covers the 840 Hz wrap-tracking floor with margin) |
| Multi-turn | Accumulated in gateway firmware; `turns` invalidated, not guessed, if `|Δθ|` between samples exceeds half a revolution |

**Changed 2026-12-26.** The former 4 mm magnet off to one side of the drum cannot work: the field at the chip swings back
and forth instead of turning, so the angle is ambiguous. Two to six small magnets fail the same way. The numbers above are
from `tools/winch_hardware_sizing.py` check 8, which assumes N42 and no steel nearby; the wave washers may shift them.
No stock magnet of this size was found, so it is a special order.

This satisfies R7 in every branch of the §3.7.2 trade: whether the coupler ends
up rigid (A) or slipping (B), the aircraft is told the true spool angle for as
long as it has power. The servo's own encoder becomes a cross-check — a
divergence between servo angle and AK7455 angle is a direct, and useful,
indication that a slip clutch has slipped or a dog has stripped.

*"Takes a mechanic to tell you the wheel's turning. Takes a good one to tell you
it isn't."*

### 3.8 The clutch sets the shed load (R5, R8)

**Owner decision 2026-12-26: Brief S7-PAWL, option C.** The former §3.8 put a 0.53 lbf-in (0.060 N·m) hub clutch in
parallel with a cam-out pawl. Their torques add, so the line would have shed at 3.11 lbf (13.8 N), not
1.80 lbf (8.0 N). One clutch now sets the shed load, and the pawl only locks.

#### 3.8.1 How it works

The ring, pressure plate and collar turn with the tube. The drum sits between the ring and the plate with a greased lining
on each flange. Springs behind the plate press the stack together. The pawl locks the ring, so the servo's own drag does
not matter while the pawl is seated. A stalled servo loads the pawl, not the drum.

> **WARNING:** The load hangs on this clutch alone. Oil on a lining, a missing lining or missing springs lets the load
> fall on anyone below; a clutch that sticks lets a snag hold the aircraft. Check the shed load with a hanging weight
> after assembly, after any trim, and before each slung flight. A broken spring gives no other sign.

#### 3.8.2 Design

All values from `tools/winch_hardware_sizing.py`.

| Parameter | Value |
|---|---|
| Shed load | 1.80 lbf (8.0 N); 1.24 to 2.37 lbf (5.5 to 10.6 N) over friction ±30 % |
| Lining | Two rings, 1.008 in OD × 0.764 in ID × 0.020 in (25.6 × 19.4 × 0.5 mm), friction 0.10 ASSUMED. Material PROVISIONAL, below |
| Spring force | 7.84 lbf (34.9 N) |
| Springs | Two nested pairs of wave washers, 0.440 in ID × 0.618 in OD, 3 to 5 lbf each at 0.025 in (PIC Design D6-5 or SDP/SI A7X9-3W06108; search excerpts, UNVERIFIED), with a 0.010 in flat washer between the pairs |
| One washer broken | 67 % of the force: holds 8 oz (227 g) at 2.4 g, or 1.65 g with friction 30 % down |
| Trim | 0.002 in shims under the collar. One shim, or that much lining wear, moves the shed load about 7 % |
| Low end | 2.48 g, just under the 2.5 g slung limit |
| Strength, servo stalled on a seated pawl | Lowest FS 4.3 (coupler stub) against 4 required; ring tooth 7.1; pawl arm 6.8; cross pins 5.7 |

The brief asked for two springs so that one break does not drop the load. Two nested *pairs* do the same and also halve the
stack's stiffness, so shims and wear change the shed load half as much.

**Lining shortlist. The owner accepted choice 1 on 2026-12-27 for the bench test, not yet for flight.** No maker publishes friction against printed PA12-CF, so the bench
test decides. All values are from search excerpts, UNVERIFIED.

| Choice | Listed friction | For | Against |
|---|---|---|---|
| **1. Rulon J filled PTFE, dry** | 0.12 to 0.20 | Made for start and stop without stick-slip, and for soft mating faces including plastics; no grease to dry out or migrate | Needs an etched face to bond; oil still lowers the friction |
| 2. PTFE with Super Lube 21030 grease | not published | Closest to the 0.10 design value; grease rated about −45 to 450 °F (−43 to 232 °C) | Grease must be renewed; PTFE creeps |

At friction 0.16 the springs must press about 4.9 lbf (21.8 N) instead of 7.84 lbf. The same four washers give that with
less squeeze; the shims are set on the bench.

#### 3.8.3 Four-layer protection hierarchy

Each layer is cheaper to consume than the one below it:

| # | Layer | Set at | Protects |
|---|---|---|---|
| 1 | Servo torque limit (firmware) | below 0.73 lbf-in (0.082 N·m) | the linings, from routine wear |
| 2 | **Clutch** | **1.80 lbf (8.0 N) at the line** | the aircraft: this is the shed |
| 3 | Line break (Dyneema SK75) | ~67 lbf (~300 N) | nothing; it is the last resort |

Layer 1 shall allow the short wind-in that unloads the pawl.

### 3.9 Servo operating mode (R9) — Rev C: continuous rotation by construction, not by register

**Rev B context (historical).** The STS3215 exposed position/servo, stepper,
and encoded-continuous-rotation as **register-selected modes** on otherwise
identical hardware, and Rev B selected encoded continuous rotation.

**Rev C.** SPT5425LV + LibreServo v2 does not have a mode register in the same
sense — with the rotation-limiting pin physically removed (§3.1.2) and the
stock potentiometer replaced by the AEAT-8800 360° absolute magnetic encoder,
the servo is a continuous-rotation actuator **by construction**, not by a
selectable mode. The same three failure modes Rev B rejected the other two
STS3215 modes for still apply, so the winch's control architecture is
unchanged in substance — only the mechanism by which continuous rotation is
achieved has changed:

| Requirement | Why it still holds under LibreServo v2 |
|---|---|
| Must express 23.2 spool turns (§3.7.2) | The physical rotation limit is gone (§3.1.2); LibreServo's own position tracking is continuous relative to its own boot reference, not single-turn absolute — firmware still must not rely on the servo's own turn count as spool position |
| Must not go fictional after a hub slip (§3.8) | Unchanged reasoning: whatever the servo reports about its own shaft position, only the **AK7455 on the spool itself** reads true spool angle through a slip (§3.7.3) — the servo's own sensor is a cross-check, never authoritative, exactly as under Rev B |
| Needs closed-loop *speed* control + a settable torque ceiling (protection layer 1, §3.8.3) | LibreServo v2 "generates their own curves (sine ramps, trapezoidal ramps, hermitian curves...)" and has current sensing (ACS711, ±15 A) on-board — rate/torque commanding is a firmware-protocol question for the winch state machine (`avionics/firmware/WBS.md`), not resolved here |

The cascaded-loop architecture is unchanged: outer position on true spool
angle (AK7455), inner rate/torque in the servo. Degradation is unchanged too —
if the AK7455 fails, the winch still has commanded-rate control and the
ratchet still protects the aircraft; it simply loses payload-height readout
(`encoder_fail`, §5.3).

**⚠ Open item.** LibreServo v2's own wire protocol (`LibreServo Commands`,
linked from REF-SENSOR-014) has not yet been reviewed against the winch state
machine's requirements (rate command, torque-ceiling set, position readback).
This replaces Rev B's "confirm STS3215 mode indices/register" open item —
same category of gap, different part. Do not invent LibreServo command/register
values here; read them from the protocol documentation linked in REF-SENSOR-014
when the firmware task starts.

> **⚠ Mode semantics are part of the §3.1 datasheet gate.** The three modes are
> as described by the user; exact mode indices, the register that selects them,
> and whether the torque ceiling is settable per-mode are **not** verified here
> and must be read off the datasheet before firmware is written. No register
> number is invented in this document.

### 3.10 Containment — the sacrificial spool must never become a projectile (R10)

**§3.8 created this hazard and did not address it.** Designating the spool as the
sacrificial element means planning for it to degrade in service. A wear item
directly above the belly panel must therefore be
*positively captive*, and Rev B's retention was not. *(2026-12-26: the doors are retired and the
winch rides on the belly service panel, so the panel and its fasteners are part of the containment:
21.9 lbf (97.5 N) per fastener at line break, §8 note.)*

#### 3.10.1 The defect this exposes

§3.2 retains the axle with "a split-collar seat in each pedestal with one M3
pinch screw." **That is friction retention**, and root `AGENTS.md` §7 is explicit:

> *"Load-bearing mating joints require a minimum 2-wall contact annulus **and** a
> positive-stop shoulder — friction fit alone is never acceptable for a
> flight-critical joint."*

A pinch collar carrying the entire spool assembly over an open cargo bay is a
flight-critical joint by any reading. This is a self-inflicted violation, not an
inherited one, and it is corrected below.

#### 3.10.2 What is at stake

At the §107.51(b) ceiling of 400 ft AGL [REF-FAA-002], ignoring drag (an upper
bound — drag reduces it):

| Released | Mass | Impact speed | Kinetic energy |
|---|---|---|---|
| Spool alone | 16 g | 48.9 m/s | **19.1 J (14.1 ft·lbf)** |
| Full assembly (spool + bearings + axle + line) | 26.6 g | 48.9 m/s | **31.8 J (23.5 ft·lbf)** |

These are engineering magnitudes, not a compliance claim — see the verification
item in §8 for the dropped-object regulation, whose section number is **not**
asserted here because it is not yet verified in `REFERENCES.md`.

#### 3.10.3 Failure modes and positive fixes

| # | Release path | Rev B state | Fix |
|---|---|---|---|
| **FM1** | Shaft slides out of a pedestal | **Friction only** (M3 pinch screw) | *(2026-12-26)* **Cross pins trapped in closed slots** in the ring and collar; both bosses sit between the two bearings, which stop on shoulders in the pedestals. No circlips, no clamp. |
| **FM2** | Printed drum cracks; spool leaves the axle in pieces | Bearings pressed **into printed plastic** | **Continuous steel tube** through the drum, ring, plate, collar and both bearings. |
| **FM3** | Pedestal tears out of the hull | M3 heat-set inserts in printed shell | **Through-bolts with an aluminum backing plate** on the far side of the bay floor (port). Starboard since 2026-12-27: four through-screws, and a flange inside the panel that line pull seats. Positive, and inspectable without disassembly. |
| **FM4** | Any single retention omitted at assembly, or a pedestal cracks | *(nothing)* | **Keeper bar** spanning both pedestals over the spool, bolted at both ends. Independent secondary capture — the assembly cannot fall clear even if FM1–FM3 all fail. |
| **FM5** | Pawl-spring preload adjuster turns or departs | *(2026-12-26, owner Brief S7-FM5 D)* | **No adjuster:** spring in a blind fixed-seat pocket with 0.004 in (0.1 mm) shims at its closed end; nothing threaded can turn. Trim by removing the pawl pivot screw. The clutch springs trim with shims under the collar (§3.8.2). |

#### 3.10.4 The governing principle

**The sacrificial element must fail by *slipping*, never by *releasing*.**

Wear of the clutch linings lowers the shed load, which is the safe direction for the aircraft but drops the load
sooner (§3.8.1 WARNING). Wear shall never degrade *retention*: the linings and the cross pins are separate features,
and the steel tube stays whole when the linings are used up.

**Containment shall hold without help from the hull.** The winch hangs on the belly panel, so a part that gets loose
has only the panel, its fasteners and the fairlead opening between it and free air. Every fix above works inside the
winch itself.

---

### 3.11 Packaging in the one-piece forward hull (2026-11-07) — the stack does not fit as specified

`tools/winch_packaging_fit.py` places this section's stack (spool Ø0.79 in (Ø20 mm) core / Ø1.02 in (Ø26 mm) flanges, Ø1.18 in (Ø30 mm) ratchet
ring, dog coupler, port pedestal, the 1.59 × 0.79 × 1.59 in (40.5 × 20 × 40.5 mm) SPT5425LV envelope with its
spline along X, the starboard pedestal and the catch solenoid) in the fused forward hull, slice by slice every
0.08 in (2 mm) of Y.
Its findings, with the assumed items flagged (servo shaft offset along its length, solenoid placement,
pedestal heights are **ASSUMED**):

1. **At the layout reservation** (spool on the payload centre line, X 0, Y 14.04 in (356.5 mm), axle Z 8.72 in (221.4 mm)) the servo
   clashes with the hull wall by 0.37 in² (241 mm²) of section, and both pedestals (0.022 and 0.067 in²
   (14 and 43 mm²)) and the solenoid (0.034 in² (22 mm²)) also clash. The servo's 1.59 in (40.5 mm) length
   along the axle runs out to X +2.56 in (+65 mm), but at servo-top height (Z 9.09 in (231 mm)) the bay is
   only ±1.46 in (±37 mm) wide; it is 4.83 in (122.6 mm) wide at the axle height itself.
2. **Against the hull alone**, 523 placements in X −2.36…1.57 in (−60…40 mm), Y 12.99…15.35 in (330…390 mm), Z 7.48…9.06 in
   (190…230 mm) are clear. The nearest to the payload centre line are 0.20 in (5 mm) off in X but at Y
   14.96–15.35 in (380–390 mm) and Z 7.48–7.56 in (190–192 mm), which puts the line 0.94–1.34 in (24–34 mm)
   aft of the payload centre.
3. **Against the other cargo-bay equipment** (layout tool solids, retired battery and cradle excluded), none
   of the 30 hull-clear placements nearest the payload centre line is also clear. The servo hits the
   tilt-actuator worm, motor and brake collar (up to 0.354 in³ (5,800 mm³) at the closest).
4. **The layout reservation itself is stale.** `tools/cargo_layout_fit.py` still checks the old separate
   cargo shell and models the retired battery cradle; its FAIL (5 envelopes, 8 pair overlaps) is identical
   on `main` before this change. Its twin-line bridle (decision D-T5-2) was chosen because the battery
   blocked a centred line; with the battery in the head tray that reason is gone, but a single centred
   line is what the stack cannot reach.

**So the winch cannot be drawn as specified without an owner decision.** Options, none chosen here:
(a) accept an aft/low spool and add a bridle or fairlead to bring the line to the payload centre;
(b) relocate the servo so the axle-direction envelope shrinks (right-angle or belt drive);
(c) relocate the tilt-actuator hardware that shares the roof band; (d) re-decide a two-spool layout as in
the old reservation. Until then the six Rev C printed parts have no mesh, their BOM rows are not covered by
`tools/check_bom_mesh_sync.py`, and only the two retired-design STLs (`cargo_winch_motor_mount.stl`,
`cargo_winch_spool.stl`) exist.

## 4. Load Analysis

### 4.1 Design loads

| Quantity | Value | Source |
|---|---|---|
| Payload mass | 400 g → **3.92 N** | `docs/bom_revR.json` `cargo.winch.line` |
| Total nacelle thrust | 4,464 gf → **43.79 N** | root `AGENTS.md` §1 (2,232 gf × 2 nacelles) |
| AUW, Phase 5–10 | 2,768 g → **27.15 N** | `docs/flight_envelope.md` |
| **Max available lift (excess)** | 43.79 − 27.15 = **16.64 N (3.74 lbf)** | Derived |
| Dynamic factor, cargo events | 2.5 g | `docs/structural_analysis.md` §6 |
| Line, Dyneema SK75 0.5 mm | ~300 N break, 60 N WLL (5:1) | `DYNEEMA-SK75` |

### 4.2 Slip threshold

R5 sets the threshold by the **max available lift**. Shedding must begin while
the aircraft still holds usable lift authority, so the threshold is placed at
roughly half the excess:

```
F_slip = 8.0 N (1.80 lbf)
      = 2.04 × nominal payload load (3.92 N)
      = 48 %  of available excess lift (16.64 N)
      = 13 %  of line WLL (60 N)
      = 2.7 % of line break strength (300 N)
```

8.0 N is also exactly the tension the retired spool was already documented to
carry ("max line tension ~8 N well below PETG yield"), so the drum sizing
carries over unchanged.

Torque and the resulting servo requirement:

```
r_line   = 10.3 mm (first layer, core R 10 mm + ½ line Ø)
T_spool  = 8.0 N × 0.0103 m = 0.082 N·m = 0.84 kgf·cm
T_full   = 8.0 N × 0.0130 m = 0.104 N·m = 1.06 kgf·cm   (at flange radius)
T_req    = 3 × T_full = 0.31 N·m = 3.2 kgf·cm            → §3.1 requirement
F_tooth  = T_spool / 0.015 m = 5.5 N tangential at the ratchet ring
```

### 4.3 Structural margins

**Tube, bearings, pins, pawl and coupler** (2026-12-26): `tools/winch_hardware_sizing.py` holds the computation. Tube bending
FS 51 and bearing static FS 22 at 4.5 lbf (20 N), 2.5 × the shed load. The bearing rating is the lowest listing found for
the size, 50 lbf, UNVERIFIED. The tooth estimate below predates that tool.

**Ratchet tooth** — cantilever, 3.0 mm face × 2.0 mm root, F_t = 5.5 N:

```
M = 5.5 N × 2.0 mm = 11.0 N·mm ;  Z = bh²/6 = 3.0 × 2.0² / 6 = 2.0 mm³
σ = 5.5 MPa   vs. CF-PETG flexural ≈ 70 MPa  →  FOS = 12.7   ✓
```

All exceed the AUVSI 4.0 target used elsewhere in this project.

### 4.4 ⚠ Unresolved: the shed threshold sits inside the maneuver envelope

Checking `F_slip` against maneuver loads on the suspended payload surfaces a
conflict this specification does **not** resolve:

| Condition | Line tension | vs. 8.0 N threshold |
|---|---|---|
| Static payload | 3.92 N | 0.49× — holds |
| 1.5 g | 5.88 N | 0.73× — holds |
| **2.0 g** | **7.84 N** | **0.98× — on the edge** |
| **2.5 g** | **9.80 N** | **1.23× — sheds** |

The 2.5 g factor is the cargo dynamic factor this document already uses for the
axle and bearings (§4.3, from `docs/structural_analysis.md` §6). Applied to the
*line*, it means **a 2.5 g maneuver with a slung load drops the payload**, and a
2 g maneuver is within 2 % of doing so.

That may well be the correct behavior — hard maneuvering with a slung load is
poor airmanship, and shedding beats losing the aircraft. But it is currently an
**accident of where the threshold landed**, not a stated decision, and it needs
one. Three options:

1. **Accept and document** — declare a maneuver limit (≈1.5 g) whenever a
   payload is slung, and put it in the flight envelope. Costs nothing mechanical.
2. **Raise the threshold to ~12 N** — 3.06× static payload, still only 72 % of
   the 16.64 N excess lift, leaving 4.6 N of margin at the moment of shed. Buys
   maneuver headroom; spends lift margin.
3. **Reduce slung payload mass** — moves both numbers, but 400 g is a
   requirement input, not a free variable.

The threshold cannot simply be raised without limit: it is bounded above by
available excess lift (§4.2), and the whole point of R5 is to shed *before* the
aircraft is dragged down. **Option 1 is recommended** — it is free, it is honest,
and it matches how slung-load limits are handled on crewed rotorcraft — but this
is a flight-envelope decision, not a winch decision, so it is referred rather
than taken. Cross-reference `docs/flight_envelope.md` when resolved.

---

## 5. Electrical Integration — one CAN-PERIPH-GW (R6)

One `SKIPPER-CAN-PERIPH-GW-PCB` at `N_STACKS=1`, mounted in the cargo bay, drives
**both** the servo and the catch. **No board respin is required** — every signal
lands on the existing `J_FLEX` header.

### 5.1 Signal assignment

**Rev C change.** The STS3215's single-wire half-duplex TTL bus (Rev B,
historical — see §5.1.1) is replaced by LibreServo v2's genuine differential
RS-485 bus (§3.1.1). `J_FLEX` was designed for the former, not the latter —
see the open item below.

| Gateway net (`J_FLEX`) | Direction | Connects to | Function |
|---|---|---|---|
| `FLEX_UART_TX/RX` | bidirectional | SPT5425LV/LS2 servo, via an RS-485 transceiver — **§5.1.1, open item** | Servo command/telemetry bus |
| `FLEX_PWM_IO` | output | AO3400 N-FET gate | Solenoid enable — high = catch retracted |
| `FLEX_TTL_GPIO` | — | `LC-ADC` board, ADS1231 (§5.5; replaces the HX711, which had moved here from the now-vacated `FLEX_UART_TX/RX` role) | Line-tension ADC (SCLK / DRDY-DOUT), bit-banged on a plain GPIO pair |
| `ENC_SPI_*` (`J_ENC`) | input | **AK7455 on the spool** | Spool angle (§3.7.3) — existing header, dedicated SPI bus, no board change |
| `+5V`, `GND` | power | Servo, solenoid | RAIL-2 `5V_OBS` |
| `+3V3` | power | `LC-ADC` AVDD and DVDD | Gateway 3V3 buck — **not** RAIL-2 (§5.5, 5.4 V exceeds the ADS1231 supply limit) |

**Solenoid drive** — AO3400 SOT-23 N-FET (already a project-standard part; see
`avionics/kicad/Observer/Observer.md` Q1), 100 Ω gate resistor, 10 kΩ gate pull-down
so an un-driven or resetting MCU leaves the catch **engaged**, and an SS34
flyback diode across the coil.

#### 5.1.1 RS-485 bus note — **open item** (supersedes the Rev B half-duplex-TTL open item)

Rev B's open item here was whether the MSPM0G3507 could drive a single-wire
half-duplex UART on `FLEX_TTL_GPIO` for the STS3215. That is moot under Rev C:
LibreServo v2 needs genuine **differential RS-485** (an A/B pair through a
transceiver), which `J_FLEX`'s bare `FLEX_UART_TX/RX` pins do not provide by
themselves. Two interim ways to close this, **neither selected here**:

1. **Add a local RS-485 transceiver at the gateway or in the servo harness**,
   fed from `FLEX_UART_TX/RX`, dedicated to this one servo drop.
2. **Reuse the gateway's own isolated RS-485 trunk** (`RS485_A`/`RS485_B` via
   ISOW1412) if it can be shared with a local servo sub-bus without
   compromising the isolation/topology that trunk exists for — this needs
   deliberate review, not an assumption.

**Intended end state (per the LibreServo v2 fork maintainer, 2026-08-02,
not yet shipped):** the fork's in-progress isolated-RS-485 + isolated-CAN-FD +
SLB9672 TPM upgrade (`PCB/RS485-CANFD-TPM-upgrade.md`, schematic-only as of
this writing — see REF-SENSOR-014) is intended to let a converted servo **drop
directly onto the airframe's isolated CAN-FD and RS-485 trunks as a
self-signing bus node, with no `CAN-PERIPH-GW-1` bridge required for this
application at all.** If and when that lands, options 1/2 above become moot —
the servo attaches to the same isolated trunks Pilot/XO/Observer/the gateway
boards already use, TPM-signs its own frames, and `CAN-PERIPH-GW-1`'s role for
the winch/nacelle-tilt servos (bridging RS-485 command traffic onto the
CAN-FD/RS-485 trunk) goes away. **Not yet true** — the fork's TPM work has not
started, the RS-485/CAN-FD work is schematic-only (no footprints, no board,
no firmware port), so options 1/2 remain the near-term path until it ships.
Tracked for re-check; see `avionics/WBS.md`.

Filed in `avionics/WBS.md` and `REFERENCES.md` "Open Standards Verification
Items" ("LibreServo v2 fork — RS-485 differential bus electrical
integration"). Do not wire either interim option as a permanent architecture
decision; it changes the gateway's BOM and possibly its schematic, and may be
short-lived once the fork's direct-bus-attach capability ships.

### 5.2 Failsafe state table

| Condition | Solenoid | Ratchet | Spool | Outcome |
|---|---|---|---|---|
| Normal, stowed | off | engaged | retract-only | Payload held |
| Commanded pay-out | **on** | retracted | free both ways | Controlled descent |
| Overload, powered | on | retracted | slow pay-out (servo de-rated) | Sensed shed (§3.6b) |
| **Overload, unpowered** | off | engaged | **clutch slips at 8.0 N** | **Mechanical shed (§3.6a)** |
| Comms loss / watchdog | off | engaged | retract-only | Payload held, cannot pay out |
| Total power loss | off | engaged | retract-only | Payload held; the clutch still sheds above 8.0 N |

Watchdog ownership follows the PACE table in root `AGENTS.md` §9 — **Simon** is
payload-primary, **Shepherd** is the watchdog that cuts RAIL-2 on heartbeat
timeout. Cutting RAIL-2 de-energises the solenoid, which *engages* the catch.

### 5.3 CAN-FD messages

Every frame is TPM-signed by the gateway before republication on both isolated
buses, per NIST SP 800-207 [REF-NIST-001 §2.1].

```text
WINCH_STATUS   (10 Hz, gateway → bus)
  state        : 0 STOWED │ 1 UNLOCKING │ 2 PAYING_OUT │ 3 RETRACTING
                 4 OVERLOAD │ 5 LINE_SHED │ 6 FAULT
  servo_pos    : SPT5425LV/LS2 reported position
  servo_load   : SPT5425LV/LS2 reported load
  line_tension : ADS1231 (LC-ADC), mN
  spool_angle  : AK7455, 0-4095 (single-turn absolute)
  spool_turns  : accumulated in firmware; INVALID if |dtheta| > half a rev
                 between samples (see §3.7.2 outrun case)
  flags        : bit0 catch_engaged   bit1 slip_detected
                 bit2 servo_comm_fail bit3 loadcell_fail
                 bit4 encoder_fail    bit5 turns_invalid
                 bit6 servo_vs_spool_divergence (coupler slipped/stripped)
  signature    : TPM

WINCH_COMMAND  (event, Simon → gateway)
  cmd          : 0 HOLD │ 1 PAY_OUT │ 2 RETRACT │ 3 ABORT
  rate         : commanded pay-out rate
  signature    : TPM (rejected if unverified)
```

`ABORT` de-energises the solenoid and releases the servo; the catch springs
engaged. Message IDs are assigned in the firmware task, not here — this document
does not invent bus IDs.

### 5.4 Power budget — RAIL-2 `5V_OBS`

| Load | Current @ 5.4 V | Power |
|---|---|---|
| SPT5425LV/LS2, moving | **⚠ stall current not yet published — §3.1** — 1.2 A carried forward from the STS3215-era budget as a placeholder | 6.5 W |
| Solenoid, hold (pay-out only); pull-in 1.2 A for a moment, §3.5 | 0.20 A (target, set on the bench) | 1.1 W |
| Gateway (MSPM0 + TPM + 2 isolators) | 0.10 A | 0.5 W |
| `LC-ADC` (ADS1231 + bridge), fed from the gateway 3V3 buck — §5.5; η = 0.9 assumed | 0.007 A | 0.04 W |
| AK7455 spool encoder | 0.02 A | 0.1 W |
| **Total, worst case** | **≈ 1.53 A** | **≈ 8.2 W** |

RAIL-2 is planned at ~2.4 A typical / ~4.2 A peak
(`docs/POWER_DISTRIBUTION.md` §3.2.1), so the winch fits with margin — **subject
to the SPT5425LV/LS2 stall current, still not published by either sourced
listing (REF-SENSOR-013).** If bench-measured stall exceeds ~2.5 A the RAIL-2
sizing must be revisited. LibreServo v2's own motor driver is rated for up to
16 A continuous (WSD3069DN56 MOSFETs, REF-SENSOR-014) — that is a board
capability ceiling, not a prediction of what this particular servo motor will
actually draw.

### 5.5 Line-tension ADC — HX711 rejected, ADS1231 selected (2026-10-20)

**Rejected: `HX711-LC` (Avia Semiconductor HX711, Rev S–T BOM).** Page 1 of the
datasheet (`avionics/datasheets/avia-semiconductor/hx711.pdf`) prints Avia's
contact as "(P. R. China)". Under the component-sourcing rule (root `AGENTS.md`
§5, owner rule 2026-10-17) a semiconductor whose manufacturer is domiciled in the
PRC shall not be designed in. The BOM entry was also a generic breakout module
with no named manufacturer, which fails the same rule's generic-part clause.
**Do not propose the HX711, or a breakout module built on it, again.**

**Selected: TI ADS1231 (`ADS1231IDR`, SOIC-16)** — [REF-SENSOR-063]. TI is
US-domiciled and the datasheet (SBAS414D) is public with no NDA. Digi-Key
296-43578-1-ND: Active, USD 6.48 each, 3,332 in stock on 2026-10-20.

| Parameter | HX711 (rejected) | ADS1231 (selected) |
|---|---|---|
| Resolution | 24-bit | 24-bit |
| PGA gain used | 128 (A channel; 64 and the B channel unused) | 128, fixed |
| Full-scale input | ±20 mV at AVDD = 5 V | ±19.5 mV at 5 V; ±11.7 mV at 3 V |
| Data rates | 10 / 80 SPS | 10 / 80 SPS |
| Noise, gain 128 | 50 nV rms (10 SPS) / 90 nV rms (80 SPS) | 35 nV rms (10 SPS) / 102 nV rms (80 SPS) |
| Supply | 2.6 – 5.5 V | **3 – 5.3 V** (AVDD, DVDD; absolute max 6 V) |
| Supply current | < 1.5 mA normal | 0.9 mA analog + 0.06 – 0.095 mA digital |
| Bridge excitation switch | none on chip | on-chip low-side switch (`SW`): RON 3.5 Ω typ / 5 Ω max at 5 V, **4 Ω typ / 7 Ω max at 3 V**; 30 mA max |
| Temperature | −40 to +85 °C | −40 to +85 °C |
| Package | SOP-16 (bought as a module) | SOIC-16 bare IC — needs a board |

Sources: HX711 datasheet p.1 and electrical-characteristics table; ADS1231
datasheet "Electrical Characteristics", "Pin Configuration", "Low-Side Power
Switch" [REF-SENSOR-063].

**Design consequences of the swap**

1. **It is a board, not a module.** The `LC-ADC` PCB (ADS1231IDR, support
   passives per the datasheet "Application Example" Figure 24, 4-pin JST-GH to
   `J_FLEX`) must be designed and fabricated: WBS CARGO-LC-01. The BOM carries a
   3 g allowance and a 22 × 14 × 5 mm placeholder until the outline exists.
2. **Supply is `+3V3`, not RAIL-2.** RAIL-2 is nominally 5.4 V (§5.4), which is
   above the ADS1231's 3 – 5.3 V supply range; the HX711 tolerated 5.5 V, so this
   is a new constraint. AVDD and DVDD both take the gateway `+3V3` from `J_FLEX`.
3. **Ratiometric range is supply-independent.** Full scale is ±0.5·VREF/128 =
   ±12.9 mV at 3.3 V, i.e. ±3.9 mV per volt of excitation. A 2 mV/V cell reads
   51 % of full scale at any supply.
4. **Common-mode window is narrow at 3.3 V.** The input common mode must stay
   between GND + 1.5 V and AVDD − 1.5 V = 1.5 – 1.8 V. With `SW` at its 7 Ω
   maximum, a 350 Ω bridge draws 9.2 mA and sits at ≈ 1.68 V (0.12 V margin to
   the top edge). A 120 Ω bridge draws 26 mA (inside the 30 mA switch limit) and
   sits at ≈ 1.74 V (0.06 V margin) — **a bridge below 350 Ω requires a 5.0 V
   AVDD instead** (diode drop or LDO from RAIL-2), which opens the window to
   1.5 – 3.5 V.
5. **Power.** ADS1231 ≈ 1.0 mA plus bridge excitation (350 Ω: 9.2 mA at 3.3 V,
   and the chip opens `SW` in standby and power-down) ≈ 10.2 mA = 34 mW at 3.3 V,
   ≈ 7 mA on RAIL-2 through the gateway buck at an **assumed** 90 % efficiency
   (§5.4).
6. **Driver differs from the HX711's.** There are no gain-select clock pulses:
   wait for `DRDY/DOUT` low, then clock 24 bits (a 25th SCLK returns `DRDY/DOUT`
   high). Holding `SCLK` high for t_STANDBY after `DRDY/DOUT` goes low (≥ 12.5 ms at
   80 SPS, ≥ 100 ms at 10 SPS) enters Standby (datasheet "Standby Mode"), so the
   driver shall return `SCLK` low after every read. `PDWN` is tied high and
   `SPEED` selects 10 or 80 SPS (default 10 SPS pending the §4.4 shed-latency
   analysis).

---

## 6. Mass and Balance

Per root `AGENTS.md` §5, real masses — no TBD.

| | Item | Mass |
|---|---|---|
| **−** | `cargo_winch_motor_mount.stl` | −25 g |
| **−** | `cargo_winch_spool.stl` | −15 g |
| **−** | N20 gearmotor *(≈10 g, typical N20 — confirm at teardown)* | −10 g |
| | **Removed** | **−50 g** |
| **+** | 8 winch printed parts (§3.3) and the fairlead | +49 g |
| **+** | Steel tube, two cross pins, springs, shims and linings (2026-12-26; replaces axle, sleeve and circlips) | see `bom_revU.csv` |
| **+** | 2× R1038ZZ bearings | see `bom_revU.csv` |
| **+** | Pawl spring and pivot screw, M3 screws/inserts | +4 g |
| **+** | AK7455 spool encoder + diametric magnet + pigtail | +4 g |
| **+** | Keeper bar, 1 mm Al — FM4 | +5 g |
| **+** | 2× pedestal backing plates — FM3 | +4 g |
| **+** | Pull solenoid | +15 g |
| **+** | SPT5425LV + LibreServo v2 board *(~57 g servo body, REF-SENSOR-013; LibreServo v2 PCB mass not separately published — carried at the same ~60 g class total pending a bench weigh-in of the converted unit)* | +60 g |

> **Note:** The totals and the T/W figures below predate 2026-12-26 and are history. The current masses are in
> `current-specification/auw_ledger.json`.

| | Former total | Mass |
|---|---|---|
| | **Added** | **+167.4 g** |
| | **NET** | **+117.4 g (+0.26 lbm)** |

Consequence at Phase 5–10:

```
AUW  : 2 768 g → 2 885 g  (+4.2 %)
T/W  : 43.79/27.15 = 1.613 → 43.79/28.31 = 1.547
Excess lift : 16.64 N → 15.48 N
Slip threshold as fraction of excess : 48 % → 52 %   (still conservative)
```

T/W stays above 1.5 and the winch remains a cargo-bay-centered mass, so the
longitudinal CG shift is small. **The converted servo's real mass dominates
this table** — the SPT5425LV body alone (~57 g) is close to the 60 g carried
here, but the LibreServo v2 PCB adds an unweighed increment; re-run this
section once a converted unit has been bench-weighed.

---

## 7. Bill of Materials — new items

### 7.1 Printed

See §3.3. All are STLs from
`airframe/stls/fuselage/cargo/generate_cargo_mounts.py`, which must be extended
(`make_motor_mount()` and `make_winch_spool()` are **deleted** and replaced).

### 7.2 Purchased

| Ref | Description | Qty | Notes |
|---|---|---|---|
| `SPT5425LV-WINCH-LS2` | SPT5425LV servo, converted with LibreServo v2 (rotation-limiting pin removed) | 1 | REF-SENSOR-013/014; ⚠ stall current not yet published — §3.1 |
| `SOL-CATCH-5V` | Pull solenoid, ≥ 0.11 lbf (0.5 N) over 0.07 in (1.7 mm), 5 V, provisional part §3.5 | 1 | De-energised = engaged |
| `BRG-R1038ZZ` | R1038ZZ bearing, 3/8 × 5/8 × 5/32 in | 2 | One in each pedestal |
| `TUBE-WINCH-375` | 304 tube, 0.375 in OD × 0.035 in wall × 1.77 in | 1 | FM2: one steel part through the whole stack (§3.2) |
| `PIN-WINCH-0625` | Cross pin, 1/16 × 3/4 in | 2 | FM1: ring and collar |
| `SPRING-WINCH-WAVE` | Wave washers for the clutch | 4 | §3.8.2, UNVERIFIED source |
| `LINING-WINCH` | Clutch lining ring | 2 | Provisional material §3.8.2 |
| `SHIM-WINCH-CLUTCH` | Clutch shims, 0.002 in | set | Shed load trim |
| `SPRING-PAWL` | Lee Spring CI 012E 05 S, 1.0 N ± 0.2 N installed, stainless | 1 | Shim-stack seat (§3.4) |
| `SCREW-256-PAWL` | #2-56 × 5/8 in button-head screw and locknut | 1 | Pawl pivot |
| `LC-ADC` | Load-cell ADC sense board: TI `ADS1231IDR` (SOIC-16) + passives + 4-pin JST-GH, custom PCB | 1 | [REF-SENSOR-063]; replaces `HX711-LC` (§5.5). Mass 3 g is an allowance — WBS CARGO-LC-01 |
| `MAG-RING-WINCH` | Ring magnet 16 × 10 × 5 mm, magnetised across the diameter | 1 | Special order (§3.7.3) |
| `SCREW-256-ENC` | #2-56 × 3/16 in brass button-head screw | 2 | Encoder board to its post |
| `ENC-AK7455-SPOOL` | AKM AK7455 off-axis angle sensor board, `ENC-NACELLE-1` | 1 | [REF-SENSOR-008], fleet-standard; mates the gateway's existing `J_ENC` pigtail — **no new part number, no board change** (§3.7.3) |
| `KEEPER-WINCH` | Keeper bar, 1 mm Al, pedestal-to-pedestal | 1 | FM4 — independent secondary capture; #2-56 screws and inserts (§3.4) |
| `PLATE-PEDESTAL` | Aluminium backing plate, port pedestal through-bolt | 1 | FM3 — replaces heat-set-insert-only mounting |
| `FET-AO3400` | AO3400 N-FET, SOT-23 | 1 | Existing project part |
| `DIODE-SS34` | SS34 flyback diode | 1 | Across solenoid coil |
| — | M3 heat-set inserts + M3 × 8 SHCS | 8 + 8 | Pedestals → cargo frame |

**Retained:** `DYNEEMA-SK75`.
**Replaced:** `HX711-LC` → `LC-ADC` (§5.5).
**Deleted:** `N20-WINCH`.

---

## 8. Open Items

> **Note:** OD-15 decided 2026-12-20 (owner): the slip shed point stays at
> 8.0 N (1.80 lbf). With the 8 oz (227 g) payload the line sheds at about 3.6 g,
> so flight with a slung load is limited to 2.5 g load factor, which keeps
> margin below the shed point. This load-factor limit belongs in the operating
> limits of the Operator's Manual.
>
> **Belly panel fastener minimum spec (owner 2026-12-20):** with the winch on the
> panel (H1-B), each captive quarter-turn fastener and its receptacle shall carry
> at least 5.32 lbf (23.7 N) ultimate tension, and shall hold 21.9 lbf (97.5 N)
> at line break without the panel releasing. Source: `tools/belly_panel_fastener_load.py`
> (WBS HATCH-FAST-1). Fastener selection is a Theme H deliverable.
>
> **SUPERSEDED 2026-12-20 (owner): single line restored.** A fixed or commanded
> anchor cannot shed a snag without power, so the paid-out line would stay tied to
> the hull (entanglement). Owner rule: the line shall fail safe with a controlled,
> not catastrophic, shed that avoids entanglement; the single line does this with
> no power (slip pays out tooth by tooth, then the line leaves the drum, §3.6).
> With the STS3032 servo (§3.1 note) the winch and the fairlead are on the
> centerline, so the slung load adds no roll trim. Slip stays 8.0 N; pawl spring 1.0 N.
> The withdrawn 2:1 text follows for the record.
>
> ~~2:1 snatch-block rig (owner 2026-12-20):~~ the winch and fairlead sit 0.30 in (7.5 mm) to port of the
> centerline (servo clearance to the starboard wall). The line runs from the
> drum through the fairlead, down round a snatch block on the cargo hook, and
> back up to an anchor on the hull 0.30 in to starboard, so the load hangs on
> the centerline. Consequences, each a requirement until the hardware is built:
> 1. **Anchor release (R5).** A fixed anchor would hold a snagged load after the
>    line pays off the spool. The anchor shall carry its own fail-safe solenoid
>    release, fired by the same shed command. As in §3.5 the de-energised state
>    is the safe state: a spring holds the pin IN (load held) and the pull
>    solenoid withdraws it only while commanded. Releasing on loss of power would
>    drop the load (WARNING, §3.10). Note this makes the anchor half of the shed
>    commanded, not passive like the slip: a snag shed now needs power and the
>    shed command (firmware item, avionics WBS).
> 2. **Slip setting.** Each line carries half the load, so the slip shall be
>    reset to 4.0 N (0.90 lbf) of line tension to keep shedding the load at
>    8.0 N (1.80 lbf), the OD-15 point; the 2.5 g slung-flight limit stands.
> 3. **Reach.** The 1,500 mm of line gives about 2.4 ft of hook travel (half
>    the line less the fairlead-to-anchor run). More line, if needed, fits the
>    4.8 mm of unused drum width (to be checked).
> 4. **Hoist speed** halves at the hook for the same spool speed.
> 5. **Belly panel:** the anchor is a second load point beside the fairlead;
>    the fastener minimum spec is unchanged (total load the same).
> Parts to design (S7): snatch block on the hook, anchor boss with release.
>
> **CLOSED 2026-12-20 (2:1 rig withdrawn, no anchor):** ~~Open: anchor release drive.~~ Every `J_FLEX` net on the winch
> gateway is in use (§5.1), so the second solenoid has no output. It cannot share
> the catch FET: the catch retracts on every pay-out, and the anchor must open
> only on a shed. It needs one more switched output (a second AO3400 + SS34 and
> a gateway GPIO, or a channel on another cargo-bay gateway). That is a board or
> harness decision for Theme A; until it is made, the 2:1 rig has no snag shed.

1. **★ CONTAINMENT — implement all five FM fixes before any flight with a slung
   load (§3.10.3).** Trapped cross pins and bearing shoulders (FM1), steel tube
   (FM2), pedestal through-bolts + backing plates (FM3), keeper bar (FM4), captive
   spring shims (FM5). A released spool carries **19.1 J** and the full assembly
   **31.8 J** from 400 ft. **This gates flight, not just fabrication.**
2. **Verify the dropped-object regulation.** 14 CFR Part 107 contains a provision
   on dropping objects from a small UA in a manner creating an undue hazard; the
   **exact section number is deliberately not asserted here** because it is not in
   `REFERENCES.md`. Look it up, add it to REF-FAA-002's applied-sections table with
   a validated URL, then cite it in §3.10.2. Per root `AGENTS.md` §4 — do not guess
   a section number. Note the winch *intentionally* releases a payload (R5), so the
   distinction between a commanded release and an uncommanded structural release
   needs to be stated explicitly against the real regulatory text.
3. **Add a containment check to the assembly and pre-flight cards** — both cross pins
   seated in their slots (visual), keeper bar fitted and torqued, backing plates present, slip
   collar witness-mark intact. Every belly panel fastener locked.
4. **★ FLIGHT-ENVELOPE DECISION — the shed threshold sits inside the maneuver
   envelope (§4.4).** At 8.0 N, a 2.0 g maneuver on the slung payload reaches
   0.98× the threshold and 2.5 g sheds the load. Choose: declare a ≈1.5 g
   slung-load maneuver limit (recommended, free), raise the threshold to ~12 N
   (spends lift margin), or reduce payload. **Referred to the flight envelope,
   not decided here.** Blocks the pawl-spring calibration target.
5. **Clutch bench test** (§3.8.2): shed load new, worn, oily, after a rest, under vibration, and with one spring washer
   removed; sliding against static friction. Test Rulon J dry first (§3.8.2). Also set the solenoid hold current and
   on-time, and calibrate the spool angle with the ring magnet fitted.
6. **Set the servo torque ceiling below the clutch** (protection layer 1, §3.8.3),
   and add the wind-in step before every pay-out (§3.4).
7. **⚠ SPT5425LV/LibreServo v2 stall-current + pin-removal verification (§3.1/§3.1.2).**
   Envelope, torque and mass are now published/sourced (REF-SENSOR-013) and no longer
   block STL generation or the §6 mass figures; stall current and the exact
   pin-removal procedure are still unverified. `TODO §0.x`. (Historical: this item
   was "STS3215 datasheet gate" under Rev B, superseded 2026-08-02.)
8. **RS-485 bus wiring (§5.1.1)** — decide and implement the gateway-side RS-485
   transceiver for LibreServo v2's differential bus (`J_FLEX.FLEX_UART_TX/RX` has
   no transceiver of its own for this drop). Historical: this item was "half-duplex
   TTL bus wiring on `FLEX_TTL_GPIO`" under the Rev B STS3215 selection.
9. **Pawl cycle test** — at least 100 lock and release cycles, with vibration. The pawl spring sets no safety value since 2026-12-26.
10. **Line-shed test** — confirm the line actually runs clear of the drum and
    fairlead under load; capstan estimate (§3.6) is analytic, not measured.
11. **Generator rewrite** — delete `make_motor_mount()` / `make_winch_spool()`,
    add the six parts in §3.3; mesh-validate per root `AGENTS.md` §7.
12. **Pedestal mounting stations** — CLOSED 2026-12-26 (S8): the pedestals bolt through the belly
    service panel onto backing plates (H1-B, FM3), so the hull needs no bosses for them. The panel itself is TEDF-11.
13. ~~**DRV8833 consolidation (optional)** — door/release servos could move to the
    gateway's spare `FLEX_PWM_IO`, retiring `DRV8833-CARGO` and its tray.~~
    **CLOSED 2026-09-21, differently:** `FLEX_PWM_IO` is not spare — §5.1 assigns
    it to the catch solenoid. The door/release servos get their **own**
    `N_STACKS=1` gateway (`CAN-PERIPH-GW-DOOR`, `docs/CARGO_DOOR_GATEWAY_SPEC.md`
    D-GW-1); `DRV8833-CARGO` and its tray are retired by that document.
14. **AK7455 spool-encoder integration (§3.7.3)** — magnet pocket in the port
    flange, off-axis (the tube occupies the centerline). The pressure plate and springs now cover that face; the sensor position is not drawn; confirm flux
    at the IC for the chosen magnet and gap, the same bench item already open for
    the nacelle encoders; ≥ 1 kHz sampling; firmware turn-accumulation with the
    `turns_invalid` guard rather than a guessed count.
15. **The linings are consumables** (§3.8) — mark them as a wear
    item in the build guide, define an inspection interval and a slip-witness
    mark, and keep a spare in the field kit. Hand-tool replacement per
    `AGENTS.md` §7.
16. **Confirm LibreServo v2 wire-protocol commands** (§3.9) — rate command,
    torque-ceiling set, position/telemetry readback, against the protocol
    documentation linked in REF-SENSOR-014. Supersedes the Rev B "confirm
    STS3215 mode semantics" item (that register-based mode scheme does not
    apply to LibreServo v2); no command/register value is invented in this
    document.
18. **★ Bench-verify the SPT5425LV/LibreServo v2 conversion** (§3.1) — stall
    current at 5.4 V (for RAIL-2 sizing), converted-unit mass (for §6), and the
    rotation-limiting-pin removal procedure (photograph and document before it
    becomes a build-guide step). None of these three figures is published by
    the sources cited in REF-SENSOR-013/014.
19. **Nacelle-tilt servo migration (out of scope for this document)** — the 2×
    nacelle tilt servos are migrating from DS3218MG to the same SPT5425LV +
    LibreServo v2 combination as this winch, per `REFERENCES.md` "Servo Fleet
    Standardisation, 2026-08-02". That migration's own mounting-hardware and
    firmware items are tracked in `airframe/wings-nacelles/WBS.md` and
    `avionics/WBS.md`, not here — this document is the winch's own spec.
17. **Accept that a powerless shed is un-telemetered** (§3.7.2) — no power means
    no encoder and no CAN frame. If post-event knowledge of a shed is required,
    that needs a separate mechanism (e.g. a latching mechanical indicator), not
    the encoder.
18. **Select the load-cell element.** The Rev S–T BOM never carried the strain-gauge
    element — the `HX711-LC` row was the ADC module only. Pick a cell whose
    capacity brackets the 8.0 N shed threshold (§4.2) with overload margin, with
    **bridge resistance ≥ 350 Ω** (§5.5 item 4) and sensitivity ≤ 3.9 mV/V, and add
    it to the BOM. Until then `line_tension` has no sensor behind it.
19. **Complete WBS CARGO-LC-01** — `LC-ADC` schematic, PCB, mass roll-up and
    bench test with a known mass. The 3 g / 22 × 14 × 5 mm figures are allowances.
20. **Confirm the second GPIO.** §5.1 describes the tension ADC as a GPIO *pair*
    (SCLK, DRDY/DOUT) but lists only `FLEX_TTL_GPIO`. This ambiguity predates the
    ADS1231 swap; assign the second pin on `J_FLEX` in the gateway document.

---

## 9. References

- REF-SENSOR-013 (SPT5425LV), REF-SENSOR-014 (LibreServo v2) — §3.1, current servo spec
- REF-SENSOR-063 (TI ADS1231, SBAS414D) — §5.5 line-tension ADC
- `docs/references/108090023_STS3215-C001_Datasheet.pdf` — REF-SENSOR-012 (**superseded, historical**, §3.1)
- `avionics/kicad/CAN-PERIPH-GW-1/CAN-PERIPH-GW-1.md` — gateway, `J_FLEX`, `N_STACKS`
- `docs/POWER_DISTRIBUTION.md` §3.2.1, §11.1 — RAIL-2 `5V_OBS`
- `docs/flight_envelope.md` — AUW 2,768 g / 27.15 N
- `docs/structural_analysis.md` §6 — 2.5 g cargo dynamic factor
- `docs/bom_revR.json` — superseded winch entries (§2)
- `airframe/fuselage-mid/WBS.md` §1.1.1.2.1 — cargo-handling geometry
- [REF-NIST-001 §2.1] NIST SP 800-207 — signed telemetry
- root `AGENTS.md` §1 (redundancy, thrust baseline), §5 (units, mass), §7 (CF-PETG, joints)

---

*"Takes a man of honor to sit a winch that won't let go until you tell it to."*
