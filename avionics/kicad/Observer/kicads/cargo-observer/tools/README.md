# cargo-observer routing scripts

These scripts were used to route `trial_cargo_6layer_x2_routed` and
`trial_cargo_6layer_x2_eth_rev2` (2026-12-27). They were written by Claude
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

See `../trial_cargo_6layer_x2_eth_rev2.md` for the KiCad 9.0.2 SWIG workarounds
these scripts need.
