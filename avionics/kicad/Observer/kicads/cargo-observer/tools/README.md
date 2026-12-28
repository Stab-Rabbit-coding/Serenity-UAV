# cargo-observer routing scripts

These scripts were used to route `trial_cargo_6layer_x2_routed`,
`trial_cargo_6layer_x2_revU2`, `_revU3` and `_revU4` (2026-12-27). They were written by Claude
Opus 5.5 (AI) at the owner's direction.

License: MIT (`LICENSES/MIT`, [REF-LIC-003]). The repository licenses code by
output; see `docs/attribution_and_licensing.md`.

## Method

- Grid A* search [REF-ALG-001] (Hart, Nilsson and Raphael, 1968) over per-layer obstacle
  rasters, built from KiCad 9.0.2 `pcbnew` pad and track polygons.
- `pair_astar.cpp` routes coupled differential pairs.
- `net_astar.cpp` routes single nets, with an optional plane drop.
- Every edit is gated by `kicad-cli pcb drc` using the board's own project rules.
  An edit that adds a copper error is rolled back.

## Entry points

| Script | Purpose |
| --- | --- |
| `place_eth.py` | Ethernet chain placement |
| `rip_conflicts.py` | Rips copper that conflicts with the new placement |
| `prune_dangling.py` | Removes dangling tracks and vias |
| `pipe_pair.py` with `do_pair2.py` | Chip-side pairs |
| `route_line_side.py` | Line side |
| `step2.py`, `step3.py`, `step4_power.py` | Power and signal reroute |
| `pipe_csi.py` with `do_pair_gen.py` | CSI camera lanes (coupled trunks plus single-ended branches) |
| `tune_pair.py` | Rectangular-bump intra-pair length tuning |
| `hand.py` | Hand-placed jobs, kept only if DRC passes |
| `place_revU4.py` | Rev U4 floorplan: board +4 mm aft, U2 group +3 mm, U_REG_1V2 group +5 mm, MH2/MH3 +4 mm; rips the affected copper |
| `move_u2_back.py`, `move_u2_c.py` | Rev U4b/Rev U4c: U2 group back 1.5 mm, then 0.75 mm west (owner decisions); the In4 +1V2 island follows |
| `restore_removed.py` | Re-inserts ripped copper of chosen nets, then deletes what fails DRC |
| `pre_odd.py`, `k2s_echelon.py` | RGMII K2S fan-out: staggered A-side vias on U_SOM's A column, one via per 0.5 mm pad row |
| `s2k_echelon.py`, `s2k_c_ctl.py` | RGMII S2K fan-out: A-side vias + B.Cu stubs; C/CTL pin vias inside U2's pin ring |
| `rg_search.py` | Seeded order search over the RGMII nets (keeps the best board) |
| `cleanup_vias.py` | Removes stacked / near-duplicate same-net vias and dangling stubs (drill-file hygiene) |
| `ripup.py` | Rip-up and reroute: soft-route a blocked net, rip the ordinary signal nets it crosses, reroute all, keep only if DRC improves |
| `pin_escape.py` | For each open signal pad, rip ordinary nets within a radius on the pad's layer, route the trapped net first, reroute the rest, keep only if DRC improves |
| `move_fp.py` | Rev U4d: move named footprints by (dx, dy) and rip the copper they strand (U3 0.6 mm north, 2026-12-28) |

See `../trial_cargo_6layer_x2_revU2.md` for the KiCad 9.0.2 SWIG workarounds
these scripts need.
