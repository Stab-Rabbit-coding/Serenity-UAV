# trial_cargo_6layer_x2_revU4: longer board, U2/regulator floorplan, full RGMII (2026-12-27)

This board is derived from `trial_cargo_6layer_x2_revU3.kicad_pcb`. The parent
files are unchanged. The edits were made by Claude Opus 5.5 (AI) with the
scripts in `tools/`, at the owner's request (Steve Griffing, GitHub
`Stab-Rabbit-coding`). The owner chose the U2 position (see Floorplan). Every
copper edit was gated by `kicad-cli pcb drc` using the project rules
(`trial_cargo_6layer_x2_revU4.kicad_pro` / `.kicad_dru`, copied from Rev U3; the FINE and
POWER_FINE clearances were lowered to 0.10 mm on 2026-12-28, see Decision log).

## Result

| Metric | Rev U3 | Rev U4 |
| --- | --- | --- |
| Board outline | 1.81 × 2.28 in (46 × 58 mm) | 1.97 × 2.28 in (50 × 58 mm) |
| Copper layers | 6 | 6 |
| Test points | 22 | 22 |
| Copper DRC errors | 0 | 0 |
| Unconnected items | 21 | 20 (see Remaining opens; 41 before the 2026-12-28 router fix) |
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

## Remaining opens (20, 2026-12-28)

Routed with the fixed router (`tools/net_astar.cpp`, see Decision log). U2's
three top-row GND pins (107, 109, 123) now tie inward to its exposed pad on
F.Cu; SW_SPI_MISO and SW_INT_N, which ran under U2's body between the pin
row and the exposed pad, were rerouted outside it.

| Group | Opens | Notes |
| --- | --- | --- |
| U2 power-pin ties (+1V2, +2V5, +3V3, GND) | 6 | 0.4 mm pitch pins; need a short fan-out stub to a via outside the pin row. |
| U3 (MCU) south and east pins: UART_TOF_RX/TX, UART_M2A, RS485_FLT_N, MCU_SWDIO, SW_SPI_SCK, SW_SPI_CS, SW_RESET_N, TPM_SPI_MOSI | 11 | U3 fan-out congestion against U_SOM's D column; placement rework next. |
| CAM_SDA (J_CAM_DS and J_CAM2 legs) | 2 | Pad C33 under U3's south pin row. |
| U_REG_1V2 +5V (pin 5) | 1 | — |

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

**Decision (owner, 2026-12-28, withdrawn the same day):** grow the board
with a 0.39 in (10 mm) top tab over board x 205–232, and move U3 and the
regulator column into it.

**Withdrawn (owner, 2026-12-28):** the tab is dropped. The board stays
2.0 × 2.3 in (50 × 58 mm) and rectangular. Parts are rearranged inside that
outline instead. Reasons:

- The 29-open plateau came from a defect in the scripted router
  (`net_astar.cpp`), not from lack of room. A via or plane drop needed a
  straight run of 2 grid cells, but runs were capped at `min_run`, so every
  call with `min_run = 1` (the power-tie pass and the rip-up trials) could
  never place a via. With the fix, the same rectangular board routes to
  24 opens.
- With the same fixed router, the tabbed board reached only 33 opens. Moving
  U3 and the regulator column broke routing that already worked, and
  CAM_SDA stayed open on both boards.

| Board, fixed router | Opens | Power | Signal |
| --- | --- | --- | --- |
| Rectangular 50 × 58 mm | 24 | 12 | 12 |
| With top tab | 33 | 16 | 17 |

The `OBSERVER_TAB` box and its limit row are removed from
`tools/cargo_duct_layout_fit.py`. Nothing may be built to the tab
dimensions.

**Fab rules (owner, 2026-12-28):** the layout is built to the stricter of
JLCPCB and PCBWay standard multilayer capability. The capability figures come
from the agent skill tables and **require verification** against each fab's
published capability page before ordering.

- Fine-pitch signal (FINE) and low-voltage power (POWER_FINE, ≤ 5 V)
  clearance 0.004 in (0.10 mm); both fabs list 0.0035 in (0.09 mm).
- Vias stay 0.020 in (0.5 mm) pad on a 0.008 in (0.2 mm) drill: 8:1 aspect
  ratio on the 0.063 in (1.6 mm) board, and PCBWay's 0.006 in (0.15 mm)
  annular ring. A smaller drill would exceed both fabs' standard aspect
  ratio.
- No via-in-pad: vias stay off SMD pads, since filled and capped vias are not
  part of the standard build.
- Ethernet, power, PGND and isolated-domain classes keep 0.008 in (0.2 mm).

## Open fabrication items

- The 41 opens above.
- RGMII skew check (NOTE above).
- The Rev U3 +2V5 inner-layer feed allowance (IR drop and thermal) is still not
  calculated.
- 5 dangling-copper DRC warnings, including two +5V stubs that carry a real
  connection. Silkscreen warnings are unchanged from Rev U3.
