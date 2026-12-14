---
title: "When a derate moves into the single source, delete every downstream copy — or it is applied twice"
date: 2026-12-14
category: logic-errors
problem_type: logic_error
module: "tools/auw_ledger.py, tools/flight_envelope_endurance.py, current-specification/flight_limits.json, tools/sync_operators_manual.py"
component: tooling
severity: high
applies_when:
  - "adding a correction factor (derate, efficiency, margin) to a single-source value that other tools read"
  - "a tool already carries its own copy of a factor that is being centralised"
tags: [single-source, derate, tandem, thrust, double-counting]
related_components:
  - tools/auw_ledger.py
  - tools/flight_envelope_endurance.py
  - tools/sync_operators_manual.py
---

## Context

On 2026-12-14 the owner set a 0.9 tandem factor on nacelle thrust. It went into the single
source (`flight_limits.json` `fan.tandem_factor`, `auw_ledger.py` `TANDEM_FACTOR`), and
`flight_envelope_endurance.py` was changed to read the derated per-fan thrust. That tool's
PLANNING case already carried its own `stack=0.90` from an older study, so its T/W and endurance
were derated twice (0.81). Every gate passed: the ledger check, the manual sync and the tests all
compare one value against its source, and none of them sees two factors multiplied. A correctness
review found it.

## Guidance

When a factor moves into the shared source, search for the factor's **meaning**, not only its
name, in every reader before committing. Grep for the number (`0.9`, `0.90`, `90 %`) and the
words (`stack`, `tandem`, `efficiency`, `derate`) in each tool that reads the source. Delete or set to
1.0 every local copy, with a comment saying where the factor now lives.

Then make the drift check compare the factor itself, in both directions (`ledger == limits`, a
missing key read as 1.0), not only the product. A check that skips when one side lacks the key
passes silently.

## Why This Matters

A doubled derate is invisible to range checks: 0.81 and 0.9 both give plausible T/W numbers.
Here it shortened the planning endurance and moved the control-floor cut-off early, the
conservative direction, so nothing looked wrong. The same mistake with a factor above 1 would hide
a real shortfall.

## When to Apply

Any time a value gains a correction at its source (thrust, mass growth margin, battery usable
fraction, efficiency) while other tools already applied their own version of it.
