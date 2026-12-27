# trial_cargo_6layer_x2_routed — surgical routing pass (2026-12-27)

Derived from `trial_cargo_6layer_x2.kicad_pcb` (unchanged). All existing copper
was kept; only open nets were touched. Routing by Claude Opus 5.5 (AI), using the
scripted A* routers in `tools/` (C++ grid search, 0.025 mm (0.001 in) raster),
each edit gated by `kicad-cli pcb drc`: any edit adding a copper error was rolled back.

## Result

| Metric | Original | Routed |
| --- | --- | --- |
| Unconnected items | 30 | 27 |
| Copper DRC errors (hole_to_hole, dangling via/track) | 11 | 0 |
| Silk / library warnings | unchanged | unchanged |

Done: 7 duplicate vias merged; dangling +1V2 vias and slivers removed; U_REG_3V3
pad 5 to pad 3 (+5V); T2_D1 GND stub; U_SOM B1/B2 via-in-pad pair reduced to one;
CSI_D0_N, SW_SPI_MOSI, SW_SPI_MISO, TPM_RESET_N, MCU_SWDIO routed.
Ripped for rerouting (still open): ETH_OUT_KSZ_TXP, ETH_IN_TXP, ETH_IN_KSZ_TXP.

**NOTE:** CSI_D0_N was closed by a 4.7 mm (0.19 in) single-ended stub with one via.
Check the intra-pair skew against CSI_D0_P before fab.

## Blockers (need placement / owner decisions)

**NOTE:** blocker 1 (Ethernet) and the CSI notes in this file are superseded by
`trial_cargo_6layer_x2_eth_rev2.md`, where all four chip-side pairs are routed
and the CSI lanes are rerouted as coupled pairs.

1. **Ethernet chain (all 8 KSZ pairs + line side).** T2 sits north of T1, and both
   have their line side facing north, so T1's line side faces T2's chip side across
   a 4.5 mm strip. T1_CMC2/T2_CMC2 sit 20 to 25 mm from their transformers. No
   isolation-respecting landing exists for the OUT pairs. Proposed fix: rotate T1/T2
   so the chip side faces U2 (east) and the line side faces the jacks (west), and put
   each CMC beside its jack. Then rerun `tools/do_pair.py`, which does coupled
   0.2/0.25 mm pairs with length match.
2. **U2 east/south power pins** (+3V3 61/68, +2V5 72/83, +1V2 84/87) and
   **RGMII_S2K_D1..D3**: boxed in by U_SOM's B.Cu connector fan-out vias under U2.
   The U_SOM fan-out needs a redesign.
3. **U_REG_1V2 (TLV62569)**: EN (pad 5) and GND (pad 2) are boxed in by the +1V2
   track through the package centre and by U_REG_1V2_CI. With GND open the regulator
   cannot work. Re-place U_REG_1V2_CI or reroute the +1V2 FB/out link.
4. **SW_SPI_SCK, TPM_SPI_MOSI**: their fine-pitch U3 pins are sealed in by
   neighboring copper.

## Findings

- No stackup or impedance definition exists, so 100 Ω (Ethernet) and the MIPI
  impedance cannot be verified.
- The `.kicad_dru` `insideCourtyard` rules never match, because the footprints have
  no courtyards.
- KiCad 9.0.2 SWIG: `PCB_VIA.SetWidth()` saves vias with a size of about 0. The
  `tools/do_net.py` script patches the saved text.
