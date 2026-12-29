---
schema: ce-handoff/v1
title: S9 close - Cargo Observer Rev U4 routing, top tab withdrawn
date: 2026-12-28
unit: S9
branch: feat/cargo-observer-revU4-notab
pr: 387
supersedes: none
---

## What changed

- **Board** (`avionics/kicad/Observer/kicads/cargo-observer/trial_cargo_6layer_x2_revU4.kicad_pcb`):
  rectangular 1.97 × 2.28 in (50 × 58 mm), 6 layers, 22 test points. Routes
  to **20 unconnected items, 0 copper DRC errors** (`kicad-cli pcb drc`,
  project rules). It was 29 at the start of the sprint.
- **Router defect fixed** (`tools/net_astar.cpp`): vias and plane drops were
  gated on `run >= 2` with `run` capped at `min_run`, so every `min_run = 1`
  call could never place a via. Now `VRUN = min(2, min_run)`. Lesson:
  `docs/solutions/logic-errors/router-plateau-was-a-via-gate-defect-not-board-area.md`.
- **Router tools** (`tools/`): `obst.py` builds the off-board mask from the
  real Edge.Cuts outline; `do_net.py` treats a router failure as "no path"
  and blocks via-in-pad on the routed net's own SMD pads; new
  `pin_escape.py`; `step3.py`, `ripup.py` and `step4_power.py` route at
  0.10 mm clearance.
- **U2 GND ties:** pins 107, 109 and 123 tie inward to U2's exposed pad on
  F.Cu. SW_SPI_MISO and SW_INT_N, which ran under U2 between the pin row and
  the pad, were rerouted outside it.
- **Top tab withdrawn** (owner, 2026-12-28). It was approved and merged in
  #378 the same day; with the fixed router the tabbed board reached only 33
  opens. `OBSERVER_TAB` and the tab keep-outs are removed from
  `tools/cargo_duct_layout_fit.py`, `tools/belly_panel_fastener_fit.py` and
  `tools/cargo_bay_mounts_check.py`. The mounting-hardware work builds to the
  rectangle.
- **Fab rules** (owner): the stricter of JLCPCB and PCBWay standard
  multilayer. FINE and POWER_FINE clearance 0.004 in (0.10 mm); vias
  0.020 in (0.5 mm) on a 0.008 in (0.2 mm) drill; no via-in-pad.
- **Also this session:** PR #376 merge conflicts resolved; PR #387 index-sync
  CI fixed (stale operator's manual).

**Exit gate:** S9's gate (every part placed with 0 in³ clash in
`assembly_integrity_check.py`) is **not met** by this work and stays open;
the plan carries a dated note.

## Reviewed and updated

- `trial_cargo_6layer_x2_revU4.md` (Result, Remaining opens, Decision log),
  `tools/README.md`, `cargo_observer_mount.scad` comment, the S9 section of
  `docs/plans/2026-11-07-001-feat-rev-u-completion-execution-plan.md`.
- Tier: **full** (code and design changed). Steps 1–4 were run inline by the
  session model, not through the separate review skills, to save usage.

## Open findings

1. **UNVERIFIED:** JLCPCB and PCBWay capability figures come from the agent
   skill tables, not the fabs' pages (`trial_cargo_6layer_x2_revU4.md`,
   Decision log). Verify before ordering.
2. `net_astar.cpp` was edited without a local clang-format (not installed);
   CI's clang-format step is the first check.
3. The full `cargo_duct_layout_fit.py` run was not repeated after the tab box
   was removed (removal frees space only).
4. 20 opens remain: 6 U2 power-pin fan-outs, 11 U3 south/east pins, 2
   CAM_SDA legs, 1 U_REG_1V2 +5V. U3 placement rework is next.
5. RGMII length matching, S48 insert moves and the thin +1V2/GND power ties
   (0.10 mm) remain open fabrication items.
6. Standoff audit: the only clearance changed is the 0.10 mm FINE/POWER_FINE
   rule, based on the fab capability above. The removed tab keep-outs needed
   no basis.

7. Gates: markdownlint is clean on the handoff, lesson, board note and
   tools README. The Rev U completion plan carries 96 lint errors (MD060,
   MD007, MD013, MD025) that are identical on `main`; this sprint's note adds
   none. `check_plan_status.py` passes; `precommit_doc_wording.py` reported
   nothing. Board DRC: 0 copper errors, 20 unconnected.

## Budgets

- Mass: no change (outline unchanged).
- Loss: no change.
- Clearance: board stays inside the 20 × 54 × 62 mm observer envelope; the
  tab's 0.39 in (10 mm) rise above the top edge no longer exists.

## Next sprint's first read

- `avionics/kicad/Observer/kicads/cargo-observer/trial_cargo_6layer_x2_revU4.md`
  lines 81–111 (Remaining opens) and 112–167 (Decision log).
- Working copy: the session scratch board was copied into the repo; rerun
  `reroute_all.sh` from a scratch folder with `tools/` and the board renamed
  `work.kicad_pcb` (the tools read that name via `step2.BOARD`).

Usage: Claude Opus 5.5, one long session (several context compactions).
