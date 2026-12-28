# Serenity UAV — Phased Physical Build — Flight Phases (Phases 5-10) Work Breakdown Structure (Detail)

**Author:** Steve Griffing, PE(CSE), CISSP-ISSEP, CPP
**License:** CC BY-SA 4.0 — creativecommons.org/licenses/by-sa/4.0 (SPDX-License-Identifier: CC-BY-SA-4.0)
**Current design revision:** Rev U (2026-11-03, see `docs/WBS.md` §6.5 for changelog)

> **Detail-holder for the root WBS.** The repository-root [`TODO.md`](../../TODO.md)
> is a compact index — headings, subheadings, and short (<=70-char) checkbox items
> only, per root `AGENTS.md`. This file carries the full task detail for the WBS
> branches the root indexes below. Close an item here first, then check it off in
> the root index as a commit prerequisite (root `AGENTS.md` "Revisions and Version
> Control").

*"Love keeps her in the air when she oughta fall down. — Capt. Skipper Reynolds"*

---

## §Phase5 — Minimum Viable Flyer ★ FIRST FLIGHT
*(root `WBS.md` §Phase5)*


**Goal:** CN1+FC1 (Shepherd's room / Bay A) and CN2+FC2 (Inara's shuttle / Bay B) installed and operational — first flight achieved.

> **Design shift, 2026-11-16** (`airframe/fuselage-mid/WBS.md` §1.1.1.4.0,
> `docs/plans/2026-11-15-002-feat-ramp-intake-edf-cooling-plan.md`): the tail EDF (QX 64 mm), its
> speed controller and the three RCS jets (owner decision 2026-11-18, `tools/rcs_jets.py`) are part of the first build and flight-critical in hover,
> so a nacelle-only first hover is no longer the plan. TEDF-16 brings their installation into
> Phase 5. The Galaxy X5 nacelle units and the ~2,768 g AUW below are pre-shift figures; the
> planning estimate
> for the hover mass is 15.08 lbm (6,840 g) with twin 2200 mAh cells and the tail hardware added (plan 002); the
> ledger baseline without the tail hardware is 14.49 lbm (6,572 g), `hover_twin_2200` in
> `current-specification/auw_ledger.json`, and gains the tail hardware under TEDF-14.

> **Pre-shift record — Aft EDF not installed** (former Phase 11). The 4 nacelle XFly Galaxy X5 EDFs (1240g each, 90%
> additive via stator = 2232g/nacelle × 2 = 4464g total) deliver T/W ≈ **1.61** at the
> Phase 5–10 AUW of ~2,768g — **full VTOL hover is achievable from Phase 5**. Former Phase 11
> adds the 55mm rear EDF for **forward-flight (cruise) thrust and RCS attitude authority** — it
> exhausts aft through the canonical nozzle and is not counted in hover (former Phase 11 hover T/W ≈ 1.43).

**Dependency:** Pilot (×2) and TACCO (×2) PCB assemblies received from JLCPCB.

**Power system:**

- [ ] Mount XT90 PDB at keel sta 130mm; solder 14AWG main leads to ESCs.

- [ ] Install 2× 40A BLHeli32 ESCs in bay C (port + stbd nacelle fore EDF = FC1; aft EDF = FC2).

- [x] (superseded 2026-11-16, TEDF-16) **Phase 11 only:** Install 50A ESC in Panel F for 55mm rear EDF (FC2 PRU Ch.2) — skip for Phase 5. *(Superseded 2026-11-16: the tail EDF's fifth Open-Secure-ESC is installed forward in the cargo duct in Phase 5, OSESC-TAIL-1 / TEDF-16.)*

- [ ] Install 5V/5A BEC; verify 5.00V ±0.05V under 1A bench load.

- [ ] Pull motor phase leads through conduit to ESCs; solder (verify rotation marking first).

- [ ] CAN FD termination: 120Ω SOLDERED to CN1 TACCO at Shepherd's room (Bay A, bus start); temporary 120Ω at FC2 Pilot in Inara's shuttle (Bay B, Phase 3 far-end; remove in Phase 7).

**ESC assignment (cross-nacelle redundancy — any FC failure retains 50% thrust both nacelles):**

| ESC | EDF | Nacelle | Controlled by |
|-----|-----|---------|---------------|
| ESC1 | EDF1 (fore) | Port | FC1 Pilot PRU Ch.0 |
| ESC2 | EDF2 (aft) | Port | FC2 Pilot PRU Ch.0 |
| ESC3 | EDF1 (fore) | Stbd | FC1 Pilot PRU Ch.1 |
| ESC4 | EDF2 (aft) | Stbd | FC2 Pilot PRU Ch.1 |
| ESC5 | QX 64 mm tail EDF (OSESC-NAC) | Fuselage, forward in the cargo duct | Per the G1 command-node decision (NFP-TEDF-2); installed in Phase 5 (TEDF-16, OSESC-TAIL-1) |

**CN1+FC1 installation — Shepherd's room (Bay A, nose) — XO / Pilot (v2 EM-hardened):**
> Shepherd's room (Bay A) is the CAN FD / RS-485 / 1553B bus start termination node.  Use XO (ADM2795E
> RS-485, ISOW1044 CAN FD, ADIN1300 Ethernet) and Pilot for 5 kV isolated transceivers at
> this end of the bus.  v2 placement is mandatory here (see TODO §1.2a node placement note).

- [ ] Mount CN1 XO on Shepherd's room (Bay A) floor standoffs (M2.5 nylon 6mm). Insert PB2-I. Secure.

- [ ] Mount FC1 Pilot on inter-cape standoffs (M2.5 nylon 20mm) above CN1. Insert second PB2-I.

- [ ] Flash OS to eMMC on CN1 and FC1 via USB-C before installation.

- [ ] Install log μSD (64GB) in CN1 TACCO log slot. Label: **CN1-LOG**.

- [ ] Seat the 49 MHz (Part 15 §15.235) sub-module on CN1 TACCO header; connect its coax to forward 49 MHz wire post.

- [ ] Connect CN1 radio pigtails: SiK 915MHz → belly port SMA; LoRa → belly stbd SMA; Wi-Fi → dorsal fwd SMA.

- [ ] Route FC1 GPS U.FL coax through cockpit-roof PTFE sleeve (sta ~59mm); mount GPS patch on hull dorsal, face UP.

- [ ] Daisy-chain CAN FD: 120Ω (soldered) → CN1 → FC1 → exit Shepherd's room (Bay A) toward Inara's shuttle (Bay B).

- [ ] Daisy-chain RS-485: CN1 → FC1 → exit toward Inara's shuttle (Bay B).

- [ ] Connect MIL-STD-1553: FC1 = Bus Controller (primary); CN1 = RT 0x01.

- [ ] Cap Simon's medbay (Bay D) end of ETH-EA conduit (will connect to FC4 in Phase 7); connect Shepherd's room (Bay A) end to CN1 TACCO ETH-2.

**CN2+FC2 installation — Inara's shuttle (Bay B, dorsal fwd) — XO / Pilot (Rev R):**
> Rev R: Inara's shuttle (Bay B) also uses v2 EMI-hardened capes (same as Shepherd's room). All four bays use Pilot + XO.

- [ ] Mount CN2 XO on Inara's shuttle (Bay B) floor standoffs; insert PB2-I; mount FC2 Pilot above.

- [ ] Flash OS to eMMC on CN2 and FC2 before installation.

- [ ] Install log μSD (64GB) in CN2 TACCO log slot. Label: **CN2-LOG**.

- [ ] Seat the 49 MHz (Part 15 §15.235) sub-module on CN2 XO J_XCVR header.

- [ ] Route FC2 GPS coax through dorsal PTFE sleeve (sta ~130mm); mount GPS patch on dorsal hull, face UP.

- [ ] Continue CAN FD daisy-chain Shepherd's room→Inara's shuttle: CN2 → FC2 + temporary 120Ω at FC2 (remove Phase 7).

- [ ] Continue RS-485 daisy-chain Shepherd's room (Bay A) → Inara's shuttle (Bay B).

- [ ] Connect ETH-AB (Shepherd's room → Inara's shuttle): FC1 Pilot ETH-1 → CN2 XO ETH-B (FC1↔CN2 Ethernet ring link).

- [ ] Cap River's room (Bay C) end of ETH-BD (will connect to CN3 in Phase 7).

- [ ] Power taps: connect CN1, FC1, CN2, FC2 power leads from PWR conduit; verify 5V ±0.05V at each header.

**Security provisioning (before first flight):**

- [ ] Provision TPM 2.0 (SLB9672) on CN1, FC1, CN2, FC2 — unique key material per node.

- [ ] Verify CPLD write-blocker on CN1 and CN2: `echo test > /mnt/flightlog/test.txt` must return read-only error.

- [ ] Configure forensic log mount in `/etc/fstab` (noexec, nodev, nosuid, ro) on CN1 and CN2.

**Tail EDF, speed controller and RCS installation** *(moved here 2026-11-17 from `deferred/WBS.md` §Phase11: first-build steps, not an add-on after Phase 10; owner direction. Updated 2026-11-17 to plan `docs/plans/2026-11-15-002-feat-ramp-intake-edf-cooling-plan.md`: the QX 64 mm unit, an aft hull with the nozzle, mounting ring, scoops and exhausts built in (TEDF-09), the OSESC-TAIL-1 controller forward in the cargo duct, and the valve concept chosen at G1. TEDF-16 restates this procedure in the build guide.)*:

- [ ] **Build the fixed tail nozzle into the one-piece aft hull** (TEDF-09, `tools/aft_edf_provisions.py`): open the tail at the nozzle and fair it into the measured skin. Exit 2.06×1.76 in (52.3×44.7 mm, ~1,836 mm² = 2.85 in²). **Fixed — no iris, no servo.** There is no separate nozzle part.

- [ ] **Print the separate RCS parts** (TEDF-11): the valve for the concept the owner chooses at G1 (sliding shutter, hinged skin-plate flap, or servos aft at Y 23.2–23.6 in (590–600 mm)), its cable guides, and the servo and gateway mounts, in the material root `AGENTS.md` §7 sets. The scoops, passages and trapezoidal exhausts are cut into the aft hull (TEDF-09), so there is no separate manifold, thruster nozzle or bleed tap.

- [ ] Run `python3 tools/validate_stls.py` on every regenerated hull and part STL (root `AGENTS.md` §7); report findings here and resolve.

- [ ] Bench-test the QX-Motor 64 mm tail EDF (QF2822 2300 KV motor, 12-blade rotor, the same part numbers as the nacelle EDFs) on its speed controller: correct rotation, no vibration.

- [ ] Seat the pusher shroud, stator and motor mount in the aft-hull mounting ring (the ring ends forward of Y 24.6 in (625 mm)), motor ahead of the rotor, with the stated static gap to the hull. The owner chooses the drive (rotor on the motor shaft, or a short shaft) at G1 (TEDF-11).

- [ ] Route the motor leads forward to the tail speed controller (lead length and gauge are reported for G1, TEDF-06). Route its signal and CAN FD leads to the node the G1 PACE assignment names (NFP-TEDF-2 / OD-22).

- [ ] Install the tail EDF speed controller (OSESC-TAIL-1, the fifth Open-Secure-ESC) forward in the cargo duct at its TEDF-06 station, with its cooling air. Complete its bench qualification at about 80 % continuous duty (P3 bench phase) before applying thrust.

- [ ] Verify the fixed tail nozzle in the printed aft hull: the exit measures 2.06×1.76 in (52.3×44.7 mm) within tolerance and fairs flush into the canonical outer mold line. **Fixed — no moving petals.**

- [ ] Check the three RCS jets in the printed aft hull: scoop at Y 24.7 in (628 mm) in the thrust-tube wall, a passage to each trapezoidal exhaust on the canon plate pattern, exhausts at 45° and 135° (radial) and one ventral exhaust at 270° (canted 25° aft, its sides on the belly-panel joints at 245.5° and 294.5°); each exhaust open from scoop to skin, with its flow area within tolerance.

- [ ] Install the three RCS valves and their servos for the G1 valve concept (TEDF-11): each valve, closed, blocks its scoop and, open, passes the design area. Cables, not pushrods, run from the forward servos.

- [ ] Calibrate each RCS valve: 0% = closed; 100% = full jet. Map the jets to pitch and yaw per the RCS mixer matrix (TEDF-17); the RCS gives pitch authority in both directions about the trim point, and yaw (R31).

- [ ] Bond permanent aft 49 MHz (Part 15 §15.235) wire post to top of the tail nozzle (5-min epoxy).

- [ ] Remove temporary aft post from station ~22.8 in (580 mm).

- [ ] Restring 49 MHz top wire (~18.5 in (470 mm)) from forward post to nozzle aft post with ~0.7 ozf (20 gf) tension.

**Software configuration:**

- [ ] Flash serenity-cn Phase 6 daemon to CN1 and CN2.

- [ ] Flash serenity-fc Phase 6 stub to FC1 and FC2.

- [ ] Enable CAN FD interfaces at 1 Mbps / 8 Mbps on all 4 nodes.

- [ ] Verify 4-node CAN FD heartbeat ring: `candump can0` shows frames 0x001–0x004 within 100ms.

- [ ] Configure MAVLink routing (mavlink-router) on elected FC master → SiK 915MHz on CN master.

- [ ] Install the 49 MHz (Part 15 §15.235) daemon on CN1 and CN2 (select channel per 47 CFR §15.235; not §95.623, which does not apply to this band).

- [ ] Enable the tail EDF speed controller (OSESC-TAIL-1) on the node the G1 PACE assignment names (NFP-TEDF-2 / OD-22); configure the BDSHOT governor for the QX 64 mm unit. Hold the minimum cooling throttle (R7) as ground idle, and keep the tail EDF inhibited until the Bay A hatch is closed (R25).

- [ ] **GW-RCS — build the RCS valve gateway** *(first build since 2026-11-16, TEDF-10/TEDF-11 and the G1 valve-concept and failsafe decisions of plan 002; latency is measured on the repurposed `N_STACKS=1` board, not on the retired door gateway; the placement depends on the valve concept, not Panel F by default)* (specified 2026-09-21, `docs/CARGO_DOOR_GATEWAY_SPEC.md` §9; `avionics/kicad/CAN-PERIPH-GW-1/CAN-PERIPH-GW-1.md` Deployment 5): one `SKIPPER-CAN-PERIPH-GW-PCB` in the Panel F bay beside the 50 A ESC — `N_STACKS=1` on an osc-native chain if OpenServoCore has shipped (GW-DOOR-2), else `N_STACKS=2` `END_TO_END` for four hardware timer channels; tray = `gateway_door_tray.scad` re-parameterised (`GW_PCB_L`) on bosses cut into the rear-cone shell (blocked on its MESH-01 regeneration); `J_PWR` from the aft 5 V feed, valves on a fused 6 V branch; trunks extended aft through the inner neck. ~+23 g to the Phase 11 mass line.

- [ ] Add the 3 RCS proportional-valve channels to the attitude-control mixer **as signed `RCS_COMMAND` frames to GW-RCS (≥ 50 Hz, fail-CLOSED on heartbeat/MAC loss — RCS authority absent when `RCS_STATUS` stops)**, not as FC2 local PWM (`avionics/WBS.md` U1); measure the per-frame signing latency on the repurposed `N_STACKS=1` gateway board (the door gateway is retired); calibrate pitch/yaw authority via `governor_cal.py`.

**Ground tests:**

- [ ] ESC calibration (full throttle power-on → drop to zero).

- [ ] Motor spin test (5% throttle 2s): all 5 motors spin in correct directions.

- [ ] Tilt servo calibration: 0° = nacelle horizontal (cruise) ±0.5°, 90° = vertical (hover) ±0.5°; range −5° to +135°.

- [ ] Static CG: **190mm from nose** (adjust battery position on rail).

- [ ] GPS lock: HDOP ≤1.5 on both FC nodes; positions agree within 2m.

- [ ] Radio checks: MAVLink heartbeat in QGC (SiK + LoRa backup); 49 MHz (Part 15 §15.235) RC channels correct; Wi-Fi GCS telemetry.

- [ ] Node failover: kill FC master power → standby assumes authority within 100ms on tether.

- [ ] Tethered thrust test: 60% throttle 10s → lift exceeds AUW; ESC temps ≤60°C.

- [ ] Nav lights: 6-position ICAO cycle (RED port, GREEN stbd, WHITE tail, WHITE belly strobe).

- [ ] **Apply FAA registration number** (14 CFR Part 48 — replaces N00000 placeholder on airframe).

- [ ] Verify all 5 ESC heartbeats (four nacelle, one tail) on CAN FD; confirm the cross-drive capability of the nodes the G1 PACE assignment names for the tail ESC.

- [ ] Bench-test RCS attitude authority: pitch in both directions about the trim point, and yaw (R31).

**First flight sequence (per REVN_BUILD_GUIDE_24IN.md §Phase 5):**

- [ ] Pre-flight ABCD checklist (Airframe, Battery, Comms, Docs)

- [ ] Tethered hover 1m AGL × 3 successful passes before free flight (nacelles at 90°, ~60% throttle)

- [ ] Free hover 1m AGL (stability, ±10° authority, altitude hold ±0.3m)

- [ ] Free hover 3m AGL (yaw 360° both directions)

- [ ] Nacelle transition: ≥8m AGL, gradual sweep 90°→0° — altitude hold ±1.5m during transition

- [ ] Forward flight circuit: one lap ≤10m AGL, transition back to hover, land

- [ ] Verify flight log written to CN1-LOG and CN2-LOG

**Phase 5 pass criteria:**

- [ ] Stable hover 1m AGL in ≤15° headwind

- [ ] Nacelle transition without altitude excursion >1.5m

- [ ] All 4 nacelle ESCs ≤70°C at full hover power

- [ ] MAVLink telemetry live to QGC during all segments

- [ ] All 4-node CAN FD heartbeats confirmed

- [ ] Node failover: standby assumes within 100ms of master power-kill

- [ ] Flight log on both CN μSDs; CPLD write-block verified

- [ ] All regenerated hull and part STLs pass `tools/validate_stls.py`

- [ ] Seal and aperture gate passed (TEDF-15): the only openings are the ramp, the bow inlets, the nozzle, the RCS exhausts, the belly panel seal, the Bay A hatch seal, the fairlead and the Observer orifices

- [ ] Tail EDF seated in the aft-hull mounting ring, centerline ±0.08 in (2 mm); rotation verified before sealing

- [ ] OSESC-TAIL-1 installed forward in the cargo duct; its signal routed to the node the G1 PACE assignment names

- [ ] Fixed tail nozzle flush with the hull outer mold line; exit 2.06×1.76 in (52.3×44.7 mm) verified

- [ ] All 3 RCS valves calibrated; pitch/yaw authority confirmed on bench

- [ ] 49 MHz aft wire post on the tail nozzle; top wire re-strung at full ~18.5 in (470 mm) span

---

### Phase 6 — Full 8-Node Architecture + ToF Obstacle Avoidance

**Goal:** All 8 nodes installed, full ring redundancy, 12× VL53L5CX dual-redundant obstacle avoidance operational.

**CN3+FC3 installation — River's room (Bay C, dorsal aft) — XO / Pilot (Rev R):**
> Rev R: River's room (Bay C) also uses v2 EMI-hardened capes. All four bays uniform.

- [ ] Remove temporary Phase 6 CAN FD 120Ω from FC2 Pilot in Inara's shuttle (Bay B).

- [ ] Mount CN3 XO on River's room (Bay C) floor standoffs; insert PB2-I; mount FC3 Pilot above.

- [ ] Flash OS to eMMC; install log μSD. Label: **CN3-LOG**.

- [ ] Seat the 49 MHz (Part 15 §15.235) sub-module on CN3 XO J_XCVR header.

- [ ] Route FC3 GPS coax through dorsal PTFE sleeve (sta ~275mm); mount GPS patch, face UP.

- [ ] Continue CAN FD chain: Inara's shuttle (Bay B) FC2 → River's room (Bay C) CN3 → FC3 → exit toward Simon's medbay (Bay D).

- [ ] Continue RS-485 chain Inara's shuttle (Bay B) → River's room (Bay C) → Simon's medbay (Bay D).

- [ ] Connect ETH-BD (Inara's shuttle → River's room): FC2 Pilot ETH-1 → CN3 XO ETH-B.

- [ ] Power tap River's room (Bay C); verify 5V ±0.05V.

**CN4+FC4 installation — Simon's medbay (Bay D, aft service) — XO / Pilot (v2 EM-hardened):**
> Simon's medbay (Bay D) is the CAN FD / RS-485 / 1553B bus end termination node and is physically closest to the
> nacelle motor wiring and rear 55mm EDF.  Use XO / Pilot for 5 kV isolated
> transceivers at this end of the bus.  v2 placement is mandatory here.

- [ ] Mount CN4 XO on Simon's medbay (Bay D) standoffs; insert PB2-I; mount FC4 Pilot above.

- [ ] Flash OS to eMMC; install log μSD. Label: **CN4-LOG**.

- [ ] Seat the 49 MHz (Part 15 §15.235) sub-module on CN4 header.

- [ ] Route FC4 GPS coax through dorsal PTFE sleeve (sta ~350mm); mount GPS patch, face UP.

- [ ] Terminate CAN FD bus end: CN4 → FC4 + **120Ω PERMANENT** soldered to FC4 Pilot.

- [ ] Connect ETH-DE (River's room → Simon's medbay): FC3 Pilot ETH-1 → CN4 TACCO ETH-2.

- [ ] Connect ETH-EA ring-close (Simon's medbay → Shepherd's room): FC4 Pilot ETH-1 → [Shepherd's room CN1 TACCO ETH-2 already connected]. Closes the 8-node RSTP ring.

- [ ] Power tap Simon's medbay (Bay D); verify 5V ±0.05V.

**Security provisioning — remaining 4 nodes:**

- [ ] TPM 2.0 on CN3, FC3, CN4, FC4 — unique key material per node.

- [ ] CPLD write-blocker verification on CN3 and CN4.

**Full ring integration:**

- [ ] Verify RSTP ring: `bridge vlan show`; disconnect one ETH cable → traffic re-routes within 1s.

- [ ] Verify full 8-node CAN FD ring: `candump can0` shows frames 0x001–0x008 within 100ms.

- [ ] MIL-STD-1553 final config: FC1=BC, FC2=standby BC, FC3/FC4/CN1–CN4=RT; all 8 RT addresses respond within 9μs.

**ToF sensor installation:**

Array B (hosted by FC1, Shepherd's room / Bay A):

| Sensor | Station | Position |
|--------|---------|----------|
| S1B | 50mm | Nose ring |
| S2B | 510mm | Rear bell rim |
| S3B | 180mm | Port hull |
| S4B | 180mm | Stbd hull |
| S5B | 315mm | Dorsal keel |
| S6B | 265mm | Belly blister |

- [ ] Install 6× VL53L5CX in Array B flush-mount frames; wire to TCA9548A ch.0–5 in Shepherd's room (Bay A); MCP23008 GP0–GP5 → XSHUT; I²C to FC1 Pilot.

Array A (hosted by FC3, River's room / Bay C):

| Sensor | Station | Position |
|--------|---------|----------|
| S1A | 30mm | Nose ring |
| S2A | 525mm | Rear bell rim |
| S3A | 240mm | Port hull |
| S4A | 240mm | Stbd hull |
| S5A | 215mm | Dorsal keel |
| S6A | 195mm | Belly blister |

- [ ] Install 6× VL53L5CX in Array A flush-mount frames; wire to TCA9548A ch.0–5 in River's room (Bay C); separate I²C bus (electrically isolated from Array B).
- [ ] Apply 0.5mm PMMA disc over each sensor aperture with UV adhesive.
- [ ] Configure OA fusion in firmware: halt at 1.0m obstacle clearance; either array independent on single-FC failure.
- [ ] GPS clearance check for 49MHz wire post proximity: bench-verify HDOP ≤1.5 with the 49 MHz (Part 15 §15.235) link transmitting; if GPS degrades, move GPS patch to ≥165mm from forward post.

**Phase 6 pass criteria:**

- [ ] All 8 CAN FD heartbeats (0x001–0x008) confirmed

- [ ] Ethernet RSTP ring heals on single-link disconnect within 1s

- [ ] MIL-STD-1553: all 8 RTs respond within 9μs

- [ ] CN3 and CN4 log μSD write-block verified

- [ ] All 12 ToF sensors return valid range at ≤4m

- [ ] OA halt test: approach wall at 0.5m/s → stops at 1.0m clearance

- [ ] Array failure mode: either FC1 or FC3 loss → remaining array provides full OA coverage

- [ ] 3-waypoint autonomous mission with GPS, altitude hold, RTL on simulated link loss

---

### Phase 7 — Cargo System

**Goal:** 250g payload delivery via autonomous winch deploy with auto-latch cradle.

- [ ] Bond cargo gondola shell into belly void at 4× M3 hard points (installed Phase 1). Cure 24h.

- [x] (superseded 2026-11-16 by TEDF-10: the cargo doors are fused into the skin and the belly service panel with captive fasteners replaces them, plan 002 KD5 and R12) Install 3mm CF door hinge pins; attach clamshell door halves (spring-loaded to open).

- [ ] Install the winch on the belly service panel: STS3032 servo, both pedestals, the 3/8 in steel
    tube in its two bearings, the spool between its two clutch linings, ratchet ring, pressure plate,
    springs and collar, pawl, solenoid, spool angle board and keeper bar. Wind 4.9 ft (1.5 m) of Dyneema.
    **Do NOT anchor the inboard end**: it is held by friction so the line can shed at overload
    (`docs/CARGO_WINCH_SPECIFICATION.md` §3.6). Set the clutch with shims to shed at 1.80 lbf (8.0 N) and
    check it with a hanging weight before each slung flight (§3.8). The pawl spring sets no load.

- [x] (superseded 2026-11-16 by TEDF-10: the belly service panel with captive fasteners replaces the doors, plan 002) Install SG90 door-actuator servo (spring-assist open, servo pull-close via bell-crank).

- [x] (superseded 2026-12-27 (owner): no release servo; the winch pays its line off the spool to release the load; bench-test the release per `docs/CARGO_WINCH_SPECIFICATION.md` §3.6.1) Install SG90 payload-release servo, driven by the cargo gateway (the DRV8833 is retired). *(2026-11-16: whether the release servo survives the fused doors is G1 question OQ10 of plan 002; the DRV8833 breakout row was removed from the BOM.)*

- [ ] Route control leads through PWR conduit belly tap to CN master (CN1 or CN2 — winner of CN master election).

- [ ] Seal gondola-hull perimeter with 3M foam gasket tape.

- [ ] Configure CN master GPIO: winch deploy/retract, payload latch status (microswitched). *(The door open/close output is superseded 2026-11-16 by TEDF-10.)*

**Phase 7 pass criteria:**

- [x] (superseded 2026-11-16 by TEDF-10: the cargo doors are fused into the skin and the belly service panel with captive fasteners replaces them, plan 002 KD5 and R12) Door open/close × 10: no binding

- [ ] Winch deploy 1.5m: straight descent, line clear

- [ ] Winch retract: pawl seats and holds the load with the solenoid off

- [ ] 250g load test: winch deploy + retract × 5; latch holds

- [ ] Hover with 250g payload: altitude-hold degradation ≤10%

- [ ] Autonomous delivery: 3-waypoint mission, deploy at waypoint 2, retract empty, complete mission

---

### Phase 8 — Finishing

**Goal:** Aircraft legally compliant, aesthetically complete, and fully documented.

- [ ] Replace FAA N00000 placeholder in `serenity/diagrams/decal_sheet.svg` with issued FAA registration number (via FAA DroneZone, 14 CFR Part 48).

- [ ] Print decal sheet on waterslide decal paper; seal with clear coat; dry 24h.

- [ ] Apply decals per `build_guide_19_decal_placement.svg`: Serenity lettering, FAA blocks, universe markings (宁静 Chinese name, Alliance registry), safety labels, weathering.

- [ ] Final airworthiness inspection: all fasteners, propulsion, electronics, battery, CG.

- [ ] Documentation archive: build log (photos + test results), TACCO CPLD bitstream, TPM endorsement key fingerprints, final AUW + CG measurements.

- [ ] FAA compliance final check: registration visible without moving any part; remote pilot certificate current; AUW <55 lbs; LAANC authorization for any controlled airspace.

---

### Phase 9 — Performance Tuning and Flight Envelope Expansion

**Goal:** Optimise PID governor coefficients, measure actual thrust and efficiency, and expand the
safe flight envelope beyond the minimum parameters established in Phase 5.

**Dependency:** Phase 6 (all 8 nodes + ToF OA) and Phase 7 (cargo system) complete.

- [ ] **Thrust stand calibration** — run `airframe/scripts/governor_cal.py` on bench against all 4 nacelle EDFs (tandem pairs); measure actual thrust vs. RPM; update `EDF_THRUST_K` in `governor_config.h`.

- [ ] **PID governor tuning** — in-flight hover trim: adjust attitude PID gains until hover hold ±0.15 m altitude, ±2° attitude; log CAN FD governor data for analysis.

- [ ] **Nacelle transition tuning** — refine tilt servo rate and cross-axis coupling compensation; target altitude excursion ≤0.5 m during 90°→0° nacelle sweep.

- [ ] **Endurance test** — full charge 6S 4000mAh, hover 1m AGL until 3.7V/cell cutoff; measure hover time and battery health.

- [ ] **Cross-wind hover** — verify stable hover in ≥10 kt headwind; document max demonstrated crosswind.

- [ ] **Extended autonomous mission** — 5-waypoint GPS mission, altitude hold, RTL on link loss; verify log integrity on all 4 CN μSDs.

- [ ] Add the tail EDF's forward thrust to the cruise schedule, not the hover lift mixer. In hover its throttle follows pitch trim and RCS authority (about 80 %, R8).

- [ ] Forward-flight thrust test with the tail EDF at 60% throttle.

**Phase 9 pass criteria:**

- [ ] T/W measured ≥1.10 (nacelles only) on thrust stand

- [ ] Hover altitude hold ±0.15 m for 60 s

- [ ] Nacelle transition altitude excursion ≤0.5 m

- [ ] Endurance ≥8 min at hover (6S 4000mAh baseline)

- [ ] Logs on all 4 CN nodes; write-block verified

- [ ] Forward-thrust test passed; tail EDF's forward thrust NOT counted toward hover lift (it is the hover pitch trim); ESC temps ≤70°C

- [ ] All 5 ESC telemetry visible on CAN FD; ESC temps ≤70°C at cruise power

---

### Phase 10 — Advanced Autonomy and Long-Range Operations

**Goal:** Validate extended autonomous mission capability, BVLOS readiness, and multi-link
communication redundancy sufficient for real-world deployment.

**Dependency:** Phase 9 complete.

- [ ] **BVLOS communication validation** — verify handover between all 4 radio links (SiK, LoRa, Wi-Fi, 49 MHz (Part 15 §15.235)) in a degraded RF environment; mission continues on any single surviving link.

- [ ] **Extended waypoint missions** — ≥10-waypoint autonomous mission at ≤400 ft AGL; verify all obstacle avoidance halts function through the full mission.

- [ ] **Payload delivery mission** — fully autonomous: takeoff → 3-waypoint transit → cargo deploy → return → land; pass criteria: payload delivered within 2 m of target, cradle auto-latched on return.

- [ ] **Simulated node failure during flight** — kill one FC node mid-hover; verify remaining 3 FC nodes maintain flight for 30 s; RTL executed correctly.

- [ ] **Emergency RTL validation** — disable all control links; verify automatic RTL initiates within 5 s of link loss; lands within 3 m of takeoff point.

- [ ] **Regulatory readiness review** — FAA Part 107 waiver pre-application checklist; confirm LAANC authorization for planned operational area; update flight log and maintenance record.

**Phase 10 pass criteria:**

- [ ] Mission continues on any single surviving radio link

- [ ] 10-waypoint autonomous mission completed without intervention

- [ ] Autonomous cargo delivery within 2 m of target

- [ ] Node failure: remaining FCs maintain flight ≥30 s

- [ ] RTL on link loss: lands within 3 m of takeoff point

- [ ] All regulatory documentation current and on file

---

