---
title: "A spacing reserve for unfinished design hardened into an unexplained requirement; state every standoff's basis and retire reserves"
date: 2026-11-30
category: workflow-issues
module: "tools/esc70_design*.json (servo keep-out), tools/nozzle64_f1b_search.py (--lug-z-min), docs/THEME_N_DECISION_BRIEFS.md Briefs J and K"
problem_type: workflow_issue
component: tooling
severity: medium
applies_when:
  - "a keep-out, buffer or clearance is carried from one tool, sprint or brief into another"
  - "a decision turns on where a margin is measured to, or what it is for"
  - "a spacing was added 'for now' while a neighbouring design was unfinished"
tags: [standoff, keep-out, buffer, clearance, requirements, provenance, sprint-close]
---

# A reserve for unfinished design hardened into a requirement

## Context

On 2026-10-04 the owner asked for a "Z buffer for unfinished linkage": the nozzle-servo keep-out
was set 10 mm forward of the servo pocket, to protect ESC bay planning while the linkage was
undesigned. The number was carried into the ESC optimiser input as "cover 4 mm ahead, 10 mm owner
buffer -> Z 107.35" with no reason attached, and later re-read as "10 mm aft of ESC A's board end".

By 2026-11-29 the linkage (F1-B) existed. Brief J's recommendation then turned on where the 10 mm
was measured to (two readings, 2 mm apart, flipped the choice), and nobody could say what it was
for. The owner asked whether there was a first-principles reason; there was none.

## Guidance

- Every keep-out, buffer or clearance states its basis where it is defined: a running clearance, a
  wall rule, a print tolerance, or a best-estimate physical need (thermal, EMI, service) labelled
  ESTIMATE / ASSUMED. Put the basis in the constant's comment and in the tool or brief that uses
  it, not only in a session log.
- A reserve for unfinished design is dated and names what it reserves for. Retire it when that
  design exists: replace it with the physical stack.
- When a margin is carried between tools, carry its definition (from which edge, to which edge),
  not just its value. A value whose reference edge changed is a different requirement.
- Build the stack from sourced terms and apply it to every edge it governs, not one. Brief K's
  stack (ESC cover band 8.0 + land 2.0 + 2 x 0.3 mm tolerance + 0.6 mm clearance) also caught a
  side wall the axial buffer never checked.
- Test whether spacing is even the right control. The thermal estimate showed the wall thickness
  to ESC A barely changes the servo case temperature; the real requirement is a heat path.

## Why This Matters

The unexplained 10 mm nearly drove a whole-drive re-solve. It also hid the legitimate constraints
(a skin web between two cover openings, a side web, a heat path) behind one arbitrary number.

## When to Apply

Every sprint close (the `/sprint-close` "Standoff audit" gate) and any brief whose options differ by
a margin. Standing rule: `airframe/AGENTS.md`, "Standoffs reserve only required spacing".

## Examples

Brief K and its standoff audit in `docs/THEME_N_DECISION_BRIEFS.md`:

- the 10 mm reserve was retired;
- the cover clearance for moving parts went from 1.0 mm (no basis)
  to 0.6 mm (2 x the SLS tolerance);
- the thermal need became a labelled heat-path requirement
  (WBS NAC-64-SERVO-THERMAL) rather than a spacing.
