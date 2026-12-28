# trial_cargo_6layer_x2_revU4: longer board, U2/regulator floorplan, full RGMII (2026-12-27)

This board is derived from `trial_cargo_6layer_x2_revU3.kicad_pcb`. The parent
files are unchanged. The edits were made by Claude Opus 5.5 (AI) with the
scripts in `tools/`, at the owner's request (Steve Griffing, GitHub
`Stab-Rabbit-coding`). The owner chose the U2 position (see Floorplan). Every
copper edit was gated by `kicad-cli pcb drc` using the project rules
(`trial_cargo_6layer_x2_revU4.kicad_pro` / `.kicad_dru`, copied unchanged from Rev U3).

## Result

| Metric | Rev U3 | Rev U4 |
| --- | --- | --- |
| Board outline | 1.81 × 2.28 in (46 × 58 mm) | 1.97 × 2.28 in (50 × 58 mm) |
| Copper layers | 6 | 6 |
| Test points | 22 | 22 |
| Copper DRC errors | 0 | 0 |
| Unconnected items | 21 | 41 (see Remaining opens) |
| RGMII nets routed | 9 of 12 | **12 of 12** |
| Ethernet chip-side pairs | 4 coupled | 4 coupled, re-routed |
| CSI trunks and J_CAM_DS branches | routed | re-routed |
| Stacked / near-duplicate vias | – | 0 (`cleanup_vias.py`) |

The open count went up because the floorplan move ripped all copper around U2
and U_REG_1V2. Most of the new opens are U2 power-pin ties (below).

## Floorplan

| Item | Change | Why |
| --- | --- | --- |
| Board outline | Aft (+x) edge 0.16 in (4 mm) longer: x 200–250 | Routing room east of U_SOM's A column. Checked against the mount and duct (Mechanical). |
| MH2, MH3 | +4 mm with the edge | Keep the corner-hole inset at 2.2 mm. |
| U2 group (U2, Y1, R_ISET, R_REXT) | Net +0.75 mm east of Rev U3. Rev U4 moved it +3 mm; owner then chose −1.5 mm and a further −0.75 mm. | At +3 mm U2's south-east pins sat over U_SOM's A column and closed the RGMII via escape. |
| In4 +1V2 island | Follows U2 (+0.75 mm net) | Stays under U2's core-supply pins. |
| U_REG_1V2 group | +5 mm east | Off the U_SOM connector footprint (Rev U3 blocker). |
| R_FB1B, R_FB1T | +0.25 mm east each | Makes room for the RGMII_K2S_C A-side via. Both remain at the regulator's FB pin. |
| Edge keep-outs and planes | Strips and the In1 GND / In4 +3V3 planes extended to the new edge | — |

## Routing

- **Ethernet (100BASE-TX, 100 Ω differential):** all four chip-side pairs
  re-routed as coupled pairs with `pipe_pair.py`. Intra-pair skew: IN_RX
  0.12 mm, IN_TX 0.17 mm, OUT_TX 0.00 mm, OUT_RX 0.29 mm. All are under the
  0.5 mm (0.020 in) target of the kicad-highspeed pack (§1). The worst case,
  0.29 mm, is about 2 ps, against an 8 ns bit time.
- **RGMII:** a sequential router cannot fan out U2's south row onto U_SOM's A
  column (0.5 mm pitch, B.Cu, directly under U2). Even with 40+ seeded orders
  it left three nets open. The fan-out is now fixed geometry:
    - **K2S** (`pre_odd.py`, `k2s_echelon.py`): A-side vias on two staggered
      columns (x 242.0 and 243.3, with C at 242.65). Five nets drop through a pin
      via on their own A-pad row and run straight east on In3 (CTL on In2).
      Because each row has one via at 0.5 mm pitch, every run clears the other
      vias by 0.5 − 0.25 − 0.075 = 0.175 mm. That is above the FINE clearance of
      0.15 mm. K2S_D0 is router-placed.
    - **S2K** (`s2k_echelon.py` A-side half, `s2k_c_ctl.py`): A-side vias are
      staggered at x 242.6 and 243.3 with B.Cu stubs. The pin-side vias sit inside
      U2's pin ring, west of U_SOM's B column: the B/A inter-column channel is
      0.6 mm, too narrow for a via. S2K_D0 (U2 pin 65, east column) has a direct
      F.Cu stub.
    - The RGMII nets are routed but not length-matched as a bus. **NOTE:** check
      the RGMII skew budget against the KSZ9477 and AM62A timing (with internal
      delay mode) before fab.
- **CSI:** trunks and J_CAM_DS branches re-routed with `pipe_csi.py`. A no-via
  box keeps trunk via pairs out from under U2's body, so each branch can leave
  on a free layer. A branch may not add a via within 1.2 mm of its trunk via pair
  (`do_pair_gen.py`). CLK trunk skew is 0.73 mm; D0 is 0.60 mm.
- **Signals and power:** `step3.py` (track-width ladder 0.15 / 0.12 / 0.10 mm)
  and `step4_power.py`.

## Placement score (passive-to-pin distance)

`scripts/placement_score.py` measures the board as it stands: per-part excess
over the tolerances in `placement_by_function.py`. Rev U3 scores 164.85 and Rev U4
scores 166.83, a change of +2.0. The 1.2 V regulator move did not push
U_REG_1V2's own passives out of tolerance. The 30.82 baseline in the PR 368
thread comes from `placement_by_function.py`. That script re-places the
passives itself and scores its own placement, so it is not comparable with a
measure of the routed board.

## Remaining opens (41)

| Group | Opens | Notes |
| --- | --- | --- |
| U2 power-pin ties (+1V2, +2V5, +3V3, GND on U2's pins, R_ISET and U_SOM A29) | 25 | Pin-to-pin and pin-to-plane escapes inside U2's ring, closed by the floorplan rip. Most need a short via to the In4 +1V2 island or the In1 GND plane. |
| U3 (MCU) east and south pins: UART_TOF_RX/TX, UART_M2A, RS485_TX/RX/FLT_N, MCU_SWDIO, SW_SPI_SCK, SW_RESET_N, TPM_SPI_MOSI | 12 | The same U3 fan-out congestion reported in Rev U3. |
| CAM_SDA (J_CAM_DS and J_CAM2 legs) | 2 | — |
| U_REG_1V2 +5V (pin 5) and GND (pin 2) | 2 | — |

**NOTE:** LASER_EN routed at 3.2 in (80.6 mm) with 8 vias. It is a static
enable, so that is acceptable electrically, but it should be shortened when U3's
fan-out is reworked.

## Mechanical changes (same branch)

- `airframe/openscad/fuselage/cargo/cargo_observer_mount.scad`: `BL` changes
  from 46 to 50 mm. The two aft panel screws move 4 mm aft, from Y 417 to 421
  and from 413 to 417.
- `tools/cargo_duct_layout_fit.py`: `OBSERVER_EDGE` changes to (20, 54, 62).
  All 37 duct-fit checks still pass. Least stream area is 8.22 × 10³ mm²
  (≥ 8,000 required). Belly-panel reach is 0.778 (≥ 0.5). The board still lies
  in line with the flow.
- `docs/CARGO_SECTION_LAYOUT.md`: the Observer row is updated.
- **CAUTION:** the matching hull panel pads and #2-56 inserts (S48) have not
  been moved yet. The frame will not mount until they follow the two aft screws.

## Decision log (2026-12-28)

Routing was stuck at 29 opens on the 50 × 58 mm outline. These attempts
were tried and rejected (owner decisions and Claude Opus 5.5 results):

| Attempt | Opens | Result |
| --- | --- | --- |
| Rev U4 plus power-tie pass (baseline) | 29 | Kept as the reference |
| U3 0.6 mm north (Rev U4d) | 38 | Rejected; frees CAM_SDA pad C33 only |
| U3 rotated 90 / 180 / 270° | n/a | Rejected; airwire length +5 % or more, crossings same or worse |
| Blind vias F.Cu–In2.Cu, B.Cu–In3.Cu | 29 | Rejected; In2/In3 are full, so vias had nowhere to land |
| Rip 22 ordinary nets, shortest-first reroute | 51 | Rejected |
| 8 layers | n/a | Not tried; owner: a larger board costs less than 2 extra layers |

**Decision (owner, 2026-12-28):** grow the board with a local top tab.
The outline need not be rectangular.

- Tab: 0.39 in (10 mm) above the top edge, over board x 205–232
  (1.06 in, 27 mm). It does not change the forward, aft or bottom edges, the
  mount upright or the screw holes.
- The regulator column moves 0.39 in (10 mm) north into the tab: J_CAM_DS,
  U_REG_2V5, U_REG_3V3 and their passives, TP_485B, TP_1V2, TP_3V3, TP_PG3,
  SJ_485 and R_PORZ.
- U3, C_VCORE and R_NRST move only 0.24 in (6 mm). At 10 mm, U3's exposed
  pad lands on the U_SOM alignment hole (NPTH at board 217.7, 142.1).
- CMC5, TP_CANH, TP_CANL, J_TOF_DS, TP_PORZ and TP_2V5 stay where they are.
  Moving them collides with J_CANFD and J_RS485_OUT.
- Placement DRC on the tabbed outline is clean. All moved nets were ripped,
  so it leaves 126 opens to reroute.
- The fit check passes (`RESULT: PASS -- PROVISIONAL`, 2026-12-28).
- Height limit of parts inside the tab: 0.17 in (4.4 mm) on the port
  (connector) face and 0.24 in (6 mm) on the starboard (SoM) face. Node N4
  FC3 (hull X ≥ 11.1 mm) and the Flight Engineer logic module (Z ≥ 169 mm)
  set these limits, each with the 2 mm design gap.
- Checked by `tools/cargo_duct_layout_fit.py` (`OBSERVER_TAB`, limit row
  "Cargo Observer top tab"). A 14 mm tab hits the FE logic module, and a tab
  at the full envelope thickness (X −5..15) hits node N4.
- Blind vias are not used. The sequential-lamination fab item is withdrawn.

## Open fabrication items

- The 41 opens above.
- RGMII skew check (NOTE above).
- The Rev U3 +2V5 inner-layer feed allowance (IR drop and thermal) is still not
  calculated.
- 5 dangling-copper DRC warnings, including two +5V stubs that carry a real
  connection. Silkscreen warnings are unchanged from Rev U3.
