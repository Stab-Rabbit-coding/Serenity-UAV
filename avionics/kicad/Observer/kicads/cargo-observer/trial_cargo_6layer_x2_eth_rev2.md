# trial_cargo_6layer_x2_eth_rev2: Ethernet chain re-placement (2026-12-27)

This board is derived from `trial_cargo_6layer_x2_routed.kicad_pcb`. The parent
files are unchanged. Placement, rip-up and routing were done by Claude Opus 5.5
(AI) using the scripts in `tools/`, at the owner's request. The owner decided
two things:

- rotate the transformers and move the CMCs;
- swap the IN and OUT chains north and south.

## Placement changes

| Part | Change | Reason |
| --- | --- | --- |
| T1 (IN), T2 (OUT), 749010012A, B.Cu | 180°, at x 206.40. T1 is at y 159.6 (north) and T2 at y 168.7 (south). | Chip side (pins 1–4) faces U2 (east); line side (pins 5–8) sits under the jacks (west). |
| J_ETH_IN + T1_D\*, J_ETH_OUT + T2_D\* | Slots swapped north and south. | KSZ9477 port 1 (pins 1–5) is north of port 2 (pins 12–16), so each port now feeds the transformer on its own side. The chip-side pairs no longer cross. The physical IN/OUT connector positions are swapped, so the **harness labels change**. |
| T1_CMC1/2, T2_CMC1/2 (SRF2012), F.Cu | 90°, in the free F.Cu bands beside each jack. The RX CMC of the north jack sits above it, the two middle-band CMCs sit between the jacks, and the TX CMC of the south jack sits below it. | All line-side copper stays west of x 208.5, about 2 mm (0.08 in) from the chip-side pads (x ≥ 210.5). |
| TP_2V5, TP_GND1/2, TP_PORZ, TP_485A, R_485TERM (B.Cu) | Moved to the nearest free spot that clears copper and courtyards. | They sat inside the new transformer courtyards. |
| U2 pin 11 (+1V2) fan-out via | Moved from (224.695, 152.105) to (224.35, 151.75). | The old via blocked the ETH_OUT_KSZ_TXP escape. |

The fit is zero-margin. The transformer courtyard (±6.0 mm) ends at x 212.40,
which is exactly the U_SOM courtyard edge. U_SOM is a 32 × 43 mm module that
hangs under the board there. The line-side pads sit exactly 0.50 mm from the
Edge.Cuts line at x 200.00 (`min_copper_edge_clearance` = 0.5).

## Routing result

DRC (`kicad-cli pcb drc`, project rules):

- 0 copper errors;
- 0 courtyard overlaps;
- 23 unconnected items.

| Segment | P (mm) | N (mm) | Skew (mm) | Notes |
| --- | --- | --- | --- | --- |
| ETH_OUT_KSZ_TX (U2 → T2) | 24.76 | 24.77 | −0.00 | Coupled pair, 0.20/0.25 mm, 1 via pair. |
| ETH_OUT_KSZ_RX (U2 → T2) | 29.72 | 29.87 | −0.15 | Coupled pair, 1 via pair. |
| ETH_IN_KSZ_TX / RX (U2 → T1) | — | — | — | **Open.** See the blocker below. |
| Line side, all 4 ports × TX/RX | routed | routed | up to +12 | **Single-ended, not coupled or matched.** The numbers include the ESD stub branches. |

**NOTE:** the line side (transformer → CMC → jack/ESD) is electrically complete but
was routed net by net. It shall be redone as coupled 100 Ω pairs before fab.
PGND_SHIELD was moved off F.Cu between the ESD diodes and the jack pins. It now
runs 19.4 mm at 0.25 mm wide on the inner layers.

## Blocker: IN port chip-side pairs

U3 sits directly west of U2, so all four pairs must pass through the 1.9 mm
(0.075 in) corridor between U2's west pins and U3. That corridor also carries:

- the CSI_CLK_P lane on F.Cu;
- the CSI_D0_P lane on In2, which runs across the front of pins 4–10;
- the +1V2/+2V5 fan-out vias of pins 10, 11 and 14.

The OUT pairs drop to In2 at their pins and take the corridor. The IN pairs then
have no way out: CSI_D0_P blocks In2 south of y 150.4, and the corridor below
y 151.9 is the OUT escape. Feeding pin 11 from inside the pin row was tried, but
it is blocked by the +2V5 via at (226.295, 151.705).

Candidate fixes, all owner decisions:

1. Move U3 west or south by about 3 mm to widen the corridor.
2. Reroute CSI_CLK_P/N and CSI_D0_P/N away from U2's west edge. They are
   uncoupled today anyway, with P on In2 and N on In3.
3. Redesign the U2 west-edge power fan-out.

## Other opens (unchanged blockers from the routed pass)

- U2 +1V2 84/87, +2V5 72/83, +3V3 61/68, RGMII_S2K_D1..D3: blocked by the U_SOM
  connector fan-out.
- U_REG_1V2 EN/GND.
- SW_SPI_MOSI/SCK, TPM_SPI_MOSI.
- RS485_A, RS485_DE, RS485_FLT_N, TERM485_MID (long runs to J_RS485_OUT/SJ_485),
  SOC_PORZ, and T2_D2N GND.

## Tool fixes made in this pass

- `obst.py`: vias are always painted at their full annulus. Vias whose unused
  inner pads are removed returned an empty shape on In2/In3, but DRC still sees
  the barrel.
- `emit_pair.py`:
  - the leg between two via pairs now reads the previous pair;
  - added the horizontal (W) transformer split;
  - added the via-size patch.
- `pair_astar.cpp`: via pairs are left straight on or straight back only. A 45°
  exit made P and N cross at the vias.
- `do_net.py` and `hand.py`: the KiCad 9.0.2 SWIG `PCB_VIA.SetWidth()` call is a
  no-op, so vias were saved with a size of 0 or 0.000002. The saved text is now
  patched to 0.5 mm, and zones are refilled after the patch.
- `crtyd.py`: reads courtyards from the file text, because `GetCourtyard()` and
  `GraphicalItems()` crash in 9.0.2.
