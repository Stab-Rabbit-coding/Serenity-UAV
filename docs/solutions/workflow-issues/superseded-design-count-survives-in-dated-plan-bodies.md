---
title: "An owner decision that changes a count leaves the old count in plan bodies, BOM notes and build tasks"
date: 2026-12-05
category: workflow-issues
module: "docs/plans/, current-specification/bom_revU.{csv,json}, WBS.md federation"
problem_type: workflow_issue
component: development_workflow
severity: medium
applies_when:
  - "an owner decision changes a quantity or pattern (jets, valves, servos, prints) after a plan is written"
  - "a documentation scrub finds a dated plan or BOM note that disagrees with the decided design"
  - "closing a scrub that covered README/WBS text but not the BOM notes or the plan body"
related_components:
  - tools/rcs_jets.py
  - current-specification/bom_revU.json
  - docs/plans/2026-11-15-002-feat-ramp-intake-edf-cooling-plan.md
tags: [documentation, bom, plans, scrub, drift, rcs]
---

## What happened

The owner reduced the RCS from four jets to three on 2026-11-18. The plan got an inline
amendment on two requirements, but "four jets", "four valves" and the 245°/295° pair stayed in
about ten other places: the plan body, the BOM `SERVO-RCS-VALVE` note (JSON and CSV mirror),
the root and flight-phases WBS, and the GW-RCS gateway spec. The issue #318 scrub found the
gap only after the first pass had covered READMEs and WBS text.

## Rule

- The BOM reflects the design and never drives it. When a decision changes a count, update the
  BOM note text and the plan body in the same change, and edit the CSV and JSON together.
- A banner on a plan is not a substitute for reading the body. Mark numeric estimates that were
  computed for the old pattern as such instead of silently rewriting them.
- Grep gate before closing a scrub: the old count word and the old angles
  (`four (jets|valves)`, `4 RCS`, `245`), and the old material (`CF-PETG`), across the scoped
  active documents, then classify each match as active or historical.
