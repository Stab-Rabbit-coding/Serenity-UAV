---
title: "A derived design target (the H1 pivot) silently assumed work from a later sprint; check its basis against the built state before building to it"
date: 2026-11-28
category: workflow-issues
module: "tools/esc_f1_pivot_iter.py, tools/nozzle64_hinge_root_brief.py, tools/nacelle_mass_cg_64.py; airframe/openscad/nacelles/nacelle_64_scale.scad (PIVOT_Z_64)"
problem_type: workflow_issue
component: tooling
severity: medium
applies_when:
  - "a sprint builds to a number that another tool derived (pivot, CG, envelope, keep-out)"
  - "the deriving tool takes a basis or delta block from a different tool than the one that verifies the build"
tags: [pivot, cg, mass-properties, basis, sequencing, fixed-point, sprint-order]
---

# A derived target silently assumed work from a later sprint

## Context

S4.5 was to move the tilt pivot to H1 (Z 109.27 mm), decided with Brief H. That value came from
`tools/esc_f1_pivot_iter.py`, which builds on the F1 weight block from
`tools/nozzle64_hinge_root_brief.py --json` (`set_basis`). That block already removes the F1 nozzle's
mass from the tail: −59.9 g, −5.8 mm of CG. F1 is S5 work, not yet built. The repo's convergence tool,
`tools/nacelle_mass_cg_64.py`, measures the pod as built, and it put the tilting CG at 117.3 mm. That is
8 mm aft of the target.

Part of the gap was also stale: the mass tool still carried the pre-G1 ESC stations (52.7 g at
Z 125.4 / 136.4). G1 has 47.6 g at Z 110.3 / 125.0.

## Guidance

- Before building to a derived number, run the tool that verifies the build (here the fixed-point
  check in `nacelle_mass_cg_64.py`) on the current geometry. Compare it with the target.
- When they disagree, decompose the gap into the deltas the deriving tool assumed: F1 −5.8 mm, G1 ESC
  rows −1.3 mm, housings and small items. Mark each one built or not built.
- If a delta depends on unbuilt work, order the sprints so that work lands first. Converge and
  re-bake once.
- Keep both tools on the same rows. A layout change, such as the G1 ESC stations, has to update the
  verifying tool too, or the two drift apart silently.

## Why This Matters

Building the pivot at H1 before F1 would have left the nacelle about 8 mm off balance in tilt. Every
pod part (pods, four covers per side, stage-2 mount) would also have been re-baked twice. The owner
re-ordered the work: S5 first, then converge the pivot (plan status 2026-11-28).

## When to Apply

Any sprint step that sets a geometry value computed elsewhere: pivot, CG, envelopes for other teams
(Open-Secure-ESC issue #23), or keep-outs.

## Examples

On the S4.5 pod with the G1 rows corrected, the measured CG is 115.6 mm. Applying F1's −5.8 mm gives
about 109.8 mm, which agrees with H1 (109.27) to within 0.5 mm. The target was right; it was just early.
