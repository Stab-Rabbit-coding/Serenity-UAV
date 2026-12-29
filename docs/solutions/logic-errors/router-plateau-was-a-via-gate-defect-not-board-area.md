---
title: "A routing plateau can be a router defect: prove the router can place a via before blaming board area"
date: 2026-12-28
category: logic-errors
module: "avionics/kicad/Observer/kicads/cargo-observer/tools/net_astar.cpp, do_net.py, obst.py"
problem_type: logic_error
component: pcb_routing_tooling
severity: high
applies_when:
  - "a scripted PCB router stops closing opens and the next idea is a bigger board, more layers or blind vias"
  - "a plane-drop or power-tie pass places almost nothing while signal passes still work"
  - "the board outline changes and the router keeps a fixed grid or a rectangular edge band"
---

## Problem

The Cargo Observer Rev U4 board stalled at 29 unconnected items. The plateau
was read as a lack of signal-layer room. Blind vias, a U3 move and rotation,
a global rip-up and finally a 10 mm top tab on the outline were tried. None
helped, and the owner approved the tab before the cause was found.

## Root cause

`net_astar.cpp` allowed a via or plane drop only when the straight-run
counter `run >= 2`, but it caps `run` at `min_run`. Every call with
`min_run = 1` (the power-tie pass and the rip-up trial routes) could never
place a via, so the router returned "no path" (exit 1) for any net that had
to change layers. Two further defects hid behind it after the tab was added:
the obstacle grid in `obst.py` was a fixed rectangle that did not cover the
tab, and its edge band blocked only the grid border, not the real outline.

## Fix

- `VRUN = std::min(2, min_run)` gates vias and plane drops.
- `obst.edge_mask()` builds the off-board mask from the real Edge.Cuts
  outline.
- `do_net.connect()` returns "no path" on a router failure instead of
  crashing, and blocks via-in-pad on the routed net's own SMD pads.

With the fix, the rectangular 50 × 58 mm board routed to 24 opens and then
20; the tabbed board reached only 33. The tab was withdrawn (PR #387).

## How to apply

Before changing a board to buy routing room, take one failing net and check
the router's own inputs: is the start cell free, does a region reachable from
it contain a via-legal cell, and does the router still return "no path"?
If the inputs say a path exists, the router is wrong. Fix it, then rerun the
unchanged board as the baseline before comparing any outline or placement
change.
