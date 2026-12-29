---
title: "A moved part leaves its old seat in other tools: search for every reader of the old station, the weight ledger first"
date: 2026-12-28
category: workflow-issues
module: "tools/auw_ledger.py; tools/cargo_layout_fit.py; tools/cargo_duct_layout_fit.py"
problem_type: workflow_issue
component: development_workflow
severity: high
applies_when:
  - "a part moves to a new station and a new or different tool now proves the fit"
  - "a comment says a station constant is superseded, but the constant is still imported"
  - "a balance or clearance margin is smaller than the move of a part"
  - "a sprint exit names a check tool and the layout has changed since the exit was written"
related_components:
  - tools/cargo_bay_mounts_check.py
  - tools/hover_trim_rcs.py
  - airframe/fuselage-mid/WBS.md
tags: [stale-station, weight-and-balance, layout, single-source, exit-gate, cargo-bay]
---

# A moved part leaves its old seat in other tools

## Context

On 2026-12-27 the two aft avionics nodes moved from a strip seat to roof hangers. The fit tools for the new place
passed. A comment in `tools/cargo_layout_fit.py` said the old seat was superseded, but the constants (`N_AFT_*`) stayed.
At the sprint close a day later:

- `tools/auw_ledger.py` still read `N_AFT_Y0`, so 3.46 oz (98 g) of boards was weighed 0.58 in (14.7 mm) too far
  aft. The hangers themselves were at the right place, so the parts list looked complete.
- With the station corrected, the hover balance margin fell from +0.19 mm to -0.02 mm: the check that had passed
  all week fails.
- `cargo_layout_fit.py`, which the S7 exit names, failed on a layout that no longer exists.

## Rule

1. When a part moves, search for every reader of its old station constant (`grep -rn N_AFT_`), not only the fit tool.
   Look at the weight ledger first, because it fails silently.
2. Point the reader at the new station, or delete the old constant so that a missed reader breaks loudly. A
   "superseded" comment does neither.
3. Compare the ledger station of the bracket with that of the item on it. If they differ by more than the part's
   size, one is stale.
4. When a sprint exit names a tool, check that the tool still holds the present layout before reading its result
   either way. If it does not, ask the owner to reword the exit; do not count another tool's pass as this one's.

## Related

- [one module is the single source of layout stations](../design-patterns/one-module-is-the-single-source-of-layout-stations.md)
- [a recorded route or clearance goes stale when its part changes](a-recorded-route-or-clearance-goes-stale-when-its-part-changes.md)
