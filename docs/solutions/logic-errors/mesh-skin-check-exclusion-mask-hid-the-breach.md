---
title: "A skin-thickness tool's exclusion mask hid the worst breach, and a per-sample 'fill' override credited a wire it never covered"
date: 2026-11-23
category: logic-errors
module: "tools/brief_od17_breach_fig.py; airframe/openscad/nacelles/nacelle_pod_64mm_tandem.scad (od17_wire_channels, esc_disconnect_bay)"
problem_type: logic_error
component: tooling
symptoms:
  - "the decision brief recommended a 2.0 mm pad that 'closes the breach', yet one 10 AWG channel ran 7.4 mm through open air"
  - "two runs disagreed on the same wire's minimum skin (0.54 vs 1.59 mm)"
  - "the open stretch was shaded on the figure as a 'designed opening' and never measured"
  - "after the fix option was added, a wire outside the fill in Y still read as covered"
root_cause: logic_error
resolution_type: code_fix
severity: high
related_components:
  - docs/THEME_N_DECISION_BRIEFS.md
  - airframe/wings-nacelles/WBS.md
tags: [ray-cast, containment, exclusion-mask, trimesh, boolean, skin-thickness, decision-brief, canonical-shell, silent-pass]
---

# A skin-thickness tool's exclusion mask hid the worst breach

## Problem

`tools/brief_od17_breach_fig.py` measured the skin over four 10 AWG wire channels in the 64 mm pod.
Its numbers backed an owner decision brief (Brief I, NAC-64-OD17-BREACH). Two shortcuts in the tool
made the brief recommend a fix that would not have closed the breach. A fresh-context adversarial
review caught both, one per review cycle.

## Symptoms

- The first issue of the brief recommended a pad sized to the tool's minimum. At the H1 pivot, ESC A +
  in fact ran 0.29 in (7.4 mm) through air.
- One wire read 0.54 mm in one run and 1.59 mm in another.
- The figure shaded Z 64.6–77 mm as "bay mouth (designed open)".

## What Didn't Work

- **Excluding "the bay's designed open mouth" by a radius threshold.** The tool skipped samples where
  the pod surface was below r 40 mm and called the band Z 65–77 the bay mouth. In the SCAD the bay
  ends at `ESC_DISC_Z + ESC_DISC_H/2` = 68.09 mm. The skipped band held a socket in the imported
  canonical shell. It spans Y −6.5 to +2.5 and Z 69–77.5, with its floor 9.4 mm below the face. None
  of the project's cuts makes it.
- **Taking the outermost ray hit as "the skin".** Beyond an air gap, the farthest hit belonged to a
  fairing or collar, so open stretches read as covered.
- **Modelling the candidate fill as a per-sample override keyed on Z only:**
  `m = max(m, 46.8 - (r + 3.25))` for any sample in the fill's Z range. ESC B − is outside the socket
  in Y, but it got the fill credit. Its pad shrank to two short strips when it needed one continuous
  pad over Z 68.1–81.

## Solution

In `tools/brief_od17_breach_fig.py`:

- `_skin_one()` tests containment first: a channel centre outside the pod is open, with negative
  skin. Otherwise it takes the **first** outward crossing on the ray, not the last.
- The only exclusions are the bend chamber and the disconnect bay, with `BAY_Z1` taken from the SCAD
  parameters (61.09 + 14/2). The socket band is shaded on the figure as a finding, not as a designed
  opening.
- `filled()` boolean-unions a box over the socket (`trimesh.boolean.union`), and the same `skin_along`
  measures that solid. This replaced the per-sample override.
- `TARGET` is the material study's 1.5 mm floor (`docs/SLS_MIN_WALL_THICKNESS.md`), not a typed-in
  2.0 mm.

To trace the socket, I rendered every subtractive module alone, clipped to a box around the defect,
and all came back empty. Then I rendered `nacelle_shell_imported()` alone, and it held the socket.

## Why This Works

A mask defines what the tool cannot see. When the mask came from memory ("the mouth is Z 65–77")
rather than from the geometry's own parameter, it covered the defect. Containment plus first crossing
removes the "something lies beyond the gap" false pass. Modelling the option as geometry means the
tool measures the part that would be built, not a number patched onto the samples.

## Prevention

- Take every exclusion's bounds from the SCAD parameter, shade it on the figure, and probe inside it
  once.
- Test containment before reading a thickness; take the first crossing, not the farthest.
- Model each option as a boolean solid and measure it with the same function as the baseline.
- When a defect traces to none of your features, render the imported or canonical source alone in the
  same box.
- Have a fresh-context reviewer re-derive the decision numbers by an independent method. Here the
  reviewer's own boolean fill caught the second error.
- Still open (Brief I C2-5): the radial ray over-reads skin on a sloping face by 1/cos. A
  minimum-distance check from the channel surface is the next step.

## Related Issues

- `docs/solutions/logic-errors/mesh-boolean-layout-proofs-silent-zero-volumes-and-shared-profiles.md`
  covers other silent failures in mesh booleans and ray casts.
- SecureControllers `.claude/skills/decision-brief/references/grounding-checklist.md` carries the same
  rules for future briefs.
