# trial_cargo_6layer_x2_revU3: open-net pass and fabrication blockers (2026-12-27)

This board is derived from `trial_cargo_6layer_x2_eth_rev2.kicad_pcb` (Rev U2b,
merged in PR #368). The parent files are unchanged. The edits were made by
Claude Opus 5.5 (AI) with the scripts in `tools/`, at the owner's request.
Every edit was gated by `kicad-cli pcb drc` using the project rules.

## Result

| Metric | Rev U2b | Rev U3 |
| --- | --- | --- |
| Copper DRC errors | 0 | 0 |
| Unconnected items | 25 | 21 |

## Changes

| Net | Change |
| --- | --- |
| +1V2 (U2 pins 84, 87) | Two U_SOM GND fan-out vias moved east, (241.938, 151.605) → (242.35, 151.55) and (241.938, 153.105) → (242.30, 153.105), each with a 0.25 mm B.Cu stub back to its U_SOM pad end. Both pins then reach the existing +1V2 via at (242.575, 152.35) through 0.15 mm F.Cu doglegs. |
| +2V5 (U2 pins 72, 83) | Pin 72 escapes east to a new via at (242.35, 157.5). It then runs about 18.9 mm (0.74 in) of 0.15 mm (0.006 in) track on In3/In2 to the +2V5 network at (233.795, 147.405). Pin 83 doglegs to a via at (242.65, 153.95) and joins that In3 run. |
| GND (T2_D2N pin 2) | 0.15 mm F.Cu link to the line-side GND track. It clears the diode's ETH_OUT_RXN pad by 0.25 mm. |

**NOTE:** the +2V5 feed to pins 72 and 83 is a long, thin inner-layer run.
Check it against the KSZ9477 +2V5 supply current and the decoupling placement
before fab. The thermal and IR-drop allowance has not been calculated.

## Remaining opens (21) and why they did not route

All of these returned NO PATH from the grid router at 0.12 mm and 0.15 mm
width, or were rejected by the DRC gate. They are placement or congestion
problems. More router passes will not close them.

| Open | Blocker |
| --- | --- |
| +3V3 U2 pins 68, 61 | Pin 68 is fenced on F.Cu by the +1V2 trace from pin 66 (x 242.4–243.2) and by two U_SOM GND fan-out vias. U2 also sits inside the In4 +1V2 island (x 223.22–243.17, y 144.33–164.28), so a +3V3 plane via has to land outside the island. |
| U_REG_1V2 +5V (pin 3 to pin 5) and GND (pin 2 to U_SOM B13) | U_REG_1V2 sits directly over the U_SOM connector on B.Cu. Every via escape lands on a U_SOM pad, and on F.Cu pins 5 and 2 are fenced by the +1V2 and +5V traces. |
| RGMII_S2K_D1/D2/D3 (U2 pins 62–64 to U_SOM A28/A30/A31) | U_SOM fan-out congestion at U2's south edge. |
| MCU_SWCLK, MCU_SWDIO, SW_SPI_MISO/MOSI/SCK, UART_M2A, UART_TOF_TX, RS485_FLT_N, LASER_EN, TPM_SPI_MOSI, SOC_PORZ (2) | U3's east pins (x 220.91) are fenced on every layer by the ETH_IN chip-side pairs and their via pairs (x 222–224). The Rev U2b ETH_IN routing, made possible by the CSI reroute, uses this corridor. |
| TERM485_MID | A path was found, but its via clipped ETH_IN_KSZ_RXP on In2, so the DRC gate rolled it back. |

## Options (owner decisions)

1. **Move U3 west or south by about 3 mm (0.12 in).** This opens a fan-out
   channel between U3 and the ETH_IN pairs, and should free most of the U3
   signal opens. The courtyards around J_SWD, U5 and R_PORZ need checking
   first.
2. **Move U_REG_1V2 (with its inductor and capacitors) off the U_SOM
   footprint.** That gives its pins legal via escapes.
3. **Re-plan the U2 east-edge power fan-out.** Redraw the +1V2 trace from
   pin 66 and the U_SOM GND fan-out vias as one design, so pins 68 (+3V3) and
   69/70/71 each get an escape.
4. **Add two signal layers (8-layer stackup).** This would relieve all three
   congestion zones at once, at fab cost.

## Fabrication requirements still open

- No stackup or impedance definition. The 100 Ω Ethernet and MIPI CSI pair
  geometry (0.20/0.25 mm) is not yet backed by a fab stackup. Get the
  dielectric data from the fab (Sunstone) and re-derive the geometry.
- The Ethernet line side is single-ended and not length-matched (see
  `trial_cargo_6layer_x2_eth_rev2.md`).
- The CSI trunk skews, +0.62 mm and −0.73 mm, are untuned. The single-ended
  stubs to J_CAM_DS are unterminated, so it needs an owner decision whether
  J_CAM1 and J_CAM_DS are ever populated together.
- Duplicate track segments (the same start, end and net, written up to three
  times) exist in the GND line-side fence near T2_D2N. DRC does not flag
  them, but they should be de-duplicated before fab output.

## Tools added

- `tools/move_via.py`: text-level via move with an optional reconnecting
  stub. Locked vias cannot be edited reliably through the 9.0.2 SWIG bindings.
- `tools/refill.py`: zone refill after any text-level copper edit. Without
  it, DRC reports stale plane clearances.
