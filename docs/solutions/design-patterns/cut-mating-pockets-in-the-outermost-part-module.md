---
title: "Cut a mating pocket in the module that outputs the printed part, not in a base module a wrapper adds to"
date: 2026-12-13
category: design-patterns
module: "airframe/openscad/nacelles/nacelle_nozzle_iris_64mm.scad (unison_ring, nz64_ring, wear_plate)"
problem_type: design_pattern
component: tooling
severity: medium
applies_when:
  - "adding a mating part, pocket, relief or counterbore to an OpenSCAD part built from a base module plus wrapper features"
  - "a wrapper module unions tabs, lugs or bosses onto a base module that already carries difference() cuts"
  - "a new cut on one face of a part could reach a groove or feature defined for a different purpose"
tags: [openscad, boolean, pocket, wrapper-module, mating-part, mirror]
---

## Context

Brief N option N1 (2026-12-13) added a 1/16 in bronze cam-slot wear plate to the nozzle unison ring.
The pocket for the plate, the slot relief and the screw counterbores were all cut inside the base
module `unison_ring()`. The printed ring, however, comes from the wrapper `nz64_ring()`, which unions a
stop tab onto `unison_ring()` after those cuts. The tab rose to Z 7.0 and refilled part of the pocket
(0.00016 in³, 2.56 mm³, at the tab azimuth). The plate would have rocked on a 0.023 in (0.59 mm)
ledge. The flap clash check, the assembly sweep and every other gate passed, because none of them
put the plate and the ring together. A close-out code review found it by booleaning the published
ring against the published plate.

The same review found that the new SHCS counterbores on the ring's inboard face broke into the
spring-cord groove, which another part of the file places at a fixed height on the same face.

## Guidance

- **Cut mating pockets in the outermost module that produces the printed part**, or repeat the cut
  after the wrapper's union. A `difference()` inside a base module does not protect against material
  that a later `union()` adds.
- **Gate every new mating part with a boolean against the published STLs**, both hands:
  `(ring ∩ plate).volume == 0`. Do not rely on the source's intent or on gates written before the part
  existed.
- **When a new cut goes on a face, list every feature already on that face** (grooves, anchors, bores)
  and check the Z and radial ranges against each one before rendering.
- **A flat cut part's mirror image is the same part turned over.** Do not call flat plates "handed".
  Say which face goes up on each side instead.

## Why This Matters

Assembly-level gates only find interference between the parts they are given. A fit-up between a new
part and an old part's internal pocket is not in any of them until someone adds it. The failure is
quiet: the published STL looks right in isolation, and only the shop would have found the rocking plate.

## When to Apply

Any time a pocket, recess, relief or counterbore is added to a part whose printed output comes from a
wrapper module, and any time a new part is meant to sit inside another part's cut.

## Examples

Fix used here (`nz64_ring()`): hold the wrapper's added feature below the pocket.

```openscad
cube([NZ64_STOP_TAB_R1 - (RING_OUTER_R - 1.0), NZ64_STOP_TAB_W,
      (WEAR_PLATE ? RING_H - WP_T : RING_H - 1.0) - 1.0]);
```

Gate run after the fix (both hands returned 0.0 mm³):

```python
r = man("nacelle_nozzle_ring_64mm_stbd_print.stl"); p = man("nacelle_nozzle_wear_plate_64mm_stbd.stl")
assert (r ^ p).volume() == 0
```

The groove clash was fixed by moving `SPRING_GROOVE_Z` from 1.5 to 3.0 mm, clear of the counterbores
(floor `WP_CB_FLOOR` 1.60 mm). The housing anchor rib follows the same parameter.

Related: `docs/solutions/design-patterns/envelope-gates-pass-while-real-parts-clash.md`.
