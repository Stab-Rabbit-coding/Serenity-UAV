# trial_cargo_6layer_x2_revU2: Ethernet chain re-placement and CSI reroute (2026-12-27)

This board is derived from `trial_cargo_6layer_x2_routed.kicad_pcb`. The parent
files are unchanged. Placement, rip-up and routing were done by Claude Opus 5.5
(AI) using the scripts in `tools/`, at the owner's request. The owner made three
decisions:

1. Rotate the transformers and move the CMCs.
2. Swap the IN and OUT chains north and south.
3. Reroute the camera (CSI) lanes away from U2.

Revision history of this file:

- Rev 2a (commit 4b30ef000): placement, OUT chip-side pairs, single-ended line side.
- Rev U2b (this text): CSI lanes rerouted off U2's west edge, IN chip-side pairs
  routed and tuned, U_SOM A37 GND fan-out shortened. Rev 2a's "IN pairs open"
  blocker section is withdrawn.

## Placement changes

| Part | Change | Reason |
| --- | --- | --- |
| T1 (IN), T2 (OUT), 749010012A, B.Cu | 180°, at x 206.40. T1 is at y 159.6 (north) and T2 at y 168.7 (south). | Chip side (pins 1–4) faces U2 (east); line side (pins 5–8) sits under the jacks (west). |
| J_ETH_IN + T1_D\*, J_ETH_OUT + T2_D\* | Slots swapped north and south. | KSZ9477 port 1 (pins 1–5) is north of port 2 (pins 12–16), so each port feeds the transformer on its own side and the chip-side pairs do not cross. The physical IN/OUT connector positions are swapped, so the **harness labels change**. |
| T1_CMC1/2, T2_CMC1/2 (SRF2012), F.Cu | 90°, in the free F.Cu bands beside each jack. | All line-side copper stays west of x 208.5, about 0.08 in (2 mm) from the chip-side pads at x ≥ 210.5. |
| TP_2V5, TP_GND1/2, TP_PORZ, TP_485A, R_485TERM (B.Cu) | Moved to the nearest free spot that clears copper and courtyards. | They sat inside the new transformer courtyards. |
| U2 pin 11 (+1V2) fan-out via | Moved from (224.695, 152.105) to (224.35, 151.75). | The old via blocked the ETH_OUT_KSZ_TXP escape. |

The fit is zero-margin. The transformer courtyard (±6.0 mm) ends at x 212.40,
exactly the U_SOM courtyard edge. The line-side pads sit exactly 0.020 in
(0.50 mm) from the Edge.Cuts line at x 200.00 (`min_copper_edge_clearance` = 0.5).

## Routing result

DRC (`kicad-cli pcb drc --severity-all`, project rules): **0 copper errors,
0 courtyard overlaps, 25 unconnected items** (listed below).

### Ethernet, chip side (U2 KSZ9477 → transformer)

All four pairs are coupled, 0.20 mm (0.008 in) width / 0.25 mm (0.010 in) gap
(ETH netclass), and stay east of x 210.45 (the isolation line).

| Pair | P (mm) | N (mm) | Skew (mm) | Vias P/N |
| --- | --- | --- | --- | --- |
| ETH_OUT_KSZ_TX (U2 → T2) | 24.76 | 24.77 | −0.004 | 2/2 |
| ETH_OUT_KSZ_RX (U2 → T2) | 29.72 | 29.87 | −0.152 | 2/2 |
| ETH_IN_KSZ_TX (U2 → T1) | 28.23 | 28.37 | −0.141 | 3/3 |
| ETH_IN_KSZ_RX (U2 → T1) | 35.36 | 35.36 | −0.000 | 3/3 |

ETH_IN_KSZ_RX was tuned with three rectangular bumps on In2.Cu (bump height
0.454 mm) near its first via pair. The other three pairs are untuned. Their skew
is 0.006 in (0.15 mm) or less, which is within the 0.020 in (0.50 mm) intra-pair
budget applied for 100BASE-TX in this pass. That budget is a design-practice
figure from the kicad-highspeed rule pack, not a cited standard; see
"Requirements for verification" below.

### Ethernet, line side (transformer → CMC → jack/ESD)

The line side is electrically complete but was routed **net by net, single-ended,
not coupled and not length-matched**. Per-net length differences reach about
+12 mm (0.47 in, worst on OUT_TX). Those figures are total net copper, so they
include the ESD-diode stub branches and overstate the true through-path skew.

**NOTE:** the line side shall be rerouted as coupled 100 Ω pairs before fab.

PGND_SHIELD was moved off F.Cu between the ESD diodes and the jack pins. It runs
19.4 mm (0.76 in) at 0.25 mm wide on the inner layers, with 2 vias.

### CSI camera lanes (U_SOM → J_CAM1, branch to J_CAM_DS)

The rev 2a CSI lanes ran in front of U2's west pins. CSI_D0_P was on In2 across
pins 4–10, CSI_CLK_P was on F.Cu, and the N legs were on In3. Each lane was
73–97 mm long and uncoupled. They were ripped and rerouted east of a keep-out
box (x < 225.05, y 147.6–176.0). No CSI copper is left inside that box.

| Segment | Type | P (mm) | N (mm) | Skew (mm) | Via pairs |
| --- | --- | --- | --- | --- | --- |
| CLK_CAM1 trunk (U_SOM B31/B32 → J_CAM1 1/2) | coupled | 60.42 | 59.80 | +0.622 | 4 |
| D0_CAM1 trunk (U_SOM A35/A36 → J_CAM1 3/4) | coupled | 64.95 | 65.69 | −0.733 | 6 |
| CLK branch to J_CAM_DS | single-ended | 22.48 | 23.87 | — | 2 / 2 vias |
| D0 branch to J_CAM_DS | single-ended | 28.16 | 28.46 | — | 3 / 4 vias |

The trunks use the FINE netclass: 0.20/0.25 mm pair, 0.15 mm clearance. No
coupled path fits to J_CAM_DS, so its branches are 0.15 mm single-ended stubs
T'd off the trunks. Those stubs are unterminated, which is acceptable only if
J_CAM1 and J_CAM_DS are never populated at the same time. **This needs an owner
decision.**

**NOTE:** the trunk skews, +0.62 mm and −0.73 mm (0.024/0.029 in), have not been
tuned. Tune them against the MIPI D-PHY budget for the camera's lane rate
before fab. The ripped nets CANFD_RX and LASER_EN were rerouted. LASER_EN is
still open.

### Other change

The U_SOM A37 GND fan-out was shortened. The via at (242.045, 155.705) and its
segment were deleted, and a B.Cu track now runs from (241.088, 155.605) to the
existing via at (242.745, 155.595). This freed a CSI exit.

## Remaining unconnected items (25)

| Net(s) | Count | Known blocker |
| --- | --- | --- |
| +1V2, +2V5, +3V3 (U2 pins 84/87, 72/83, 61/68) | 5 | U_SOM connector fan-out |
| +5V, GND | 3 | Includes U_REG_1V2 EN/GND (carried from the routed pass) |
| RGMII_S2K_D1/D2/D3 | 3 | U_SOM fan-out |
| SW_SPI_MISO/MOSI/SCK, TPM_SPI_MOSI | 4 | Not yet analysed |
| MCU_SWCLK, MCU_SWDIO | 2 | Not yet analysed |
| SOC_PORZ | 2 | Not yet analysed |
| UART_TOF_TX | 2 | Not yet analysed |
| LASER_EN, UART_M2A, RS485_FLT_N, TERM485_MID | 4 | Not yet analysed |

## Requirements for verification

- The board has no stackup or impedance definition, so "100 Ω" and the MIPI
  impedance are not yet achieved by design. Define the stackup with the fab
  (Sunstone) and re-derive the 0.20/0.25 mm geometry.
- The intra-pair skew budgets used here (0.50 mm for 100BASE-TX) are
  design-practice figures. They have not been verified against the KSZ9477
  layout guide or IEEE 802.3, so they are not cited.

## Tool changes made in this pass

- `obst.py`: vias are always painted at their full annulus. A via with its unused
  inner pads removed returns an empty shape on In2/In3, but DRC still sees the
  barrel.
- `emit_pair.py`:
    - the leg between two via pairs now reads the previous pair;
    - added the horizontal (W) transformer split;
    - added the GEN fan-stub approach;
    - added the via-size patch with zone refill.
- `pair_astar.cpp`:
    - via pairs exit only straight on or straight back, because a 45° exit made
      P and N cross at the vias;
    - new optional `start_run` parameter (the run credit at the start). ETH uses
      min_run; GEN starts use 0, which stops the miter folding back at the pad.
- `do_pair2.py`: paints the pair's own transformer pads as obstacles. Without
  this, IN_RX placed its N via on its own P pad.
- `do_pair_gen.py` (new): generic pad-to-pad pair router with T-branches.
- `pipe_csi.py` (new): CSI jobs and the U2 keep-out.
- `tune_pair.py` (new): rectangular-bump length tuning. The rip runs in a
  subprocess because of the SWIG `Remove()` crash below.
- `do_net.py`, `hand.py`: the KiCad 9.0.2 SWIG `PCB_VIA.SetWidth()` call is a
  no-op, so vias were saved with size 0 or 0.000002. The saved text is now
  patched to 0.5 mm and zones are refilled.
- `crtyd.py`: reads courtyards from the file text, because `GetCourtyard()` and
  `GraphicalItems()` crash in 9.0.2.
- After `Remove()`, `Tracks()` iteration crashes in a long-lived 9.0.2 session,
  so every rip runs in its own process (`rip_nets.py`).
