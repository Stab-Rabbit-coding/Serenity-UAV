---
title: "A free-space scan must include the envelope that clips the positives"
date: 2026-12-07
category: design-patterns
module: "airframe cargo bay merge (merge_cargo_interior.py), spar clamp M1 (Brief M)"
problem_type: design_pattern
component: tooling
severity: medium
applies_when:
  - "a feature is sited by scanning a published hull for free (material-free) space"
  - "the generator intersects added positives with an envelope (OML, duct, keep-in) before the union"
  - "a rebuild passes watertight/one-body checks but the new feature looks smaller than drawn"
---

## Problem

The M1 spar pinch-clamp ears were sited at clock 0 around the spar socket boss. The site came from
a clash scan of the hull: the scan looked only for hull material, and found the ear volume free.
The cargo merge builds `(shell + (positives ∩ envelope)) − negatives`, so every positive is cut
back to the fuselage OML envelope first.

The rebuild passed its gates: watertight, one body, 316,547 mm³. But most of the ears were
missing. Aft of the spar, the envelope has a pocket (dy +16 to +28 mm, Z −6 to +2 mm at X 71 to
78 mm). The ear block crossed that pocket, so the intersection deleted it. Watertight and
one-body gates cannot see a positive that was clipped away.

## Lesson

- **Free space means three things:** no hull material, inside every envelope the generator
  clips positives to, and clear of the keep-outs. Map all three before choosing a site.
- **Gate the feature, not just the body.** After the rebuild, probe that each new positive
  exists. Check its volume, or sample points inside it on both sides. The rebuild is not proof.

## Where it applies

- `airframe/blender-scripts/merge_cargo_interior.py`: `build_positives`, `spar_clamp_positives`.
- Any generator that intersects its add-ons with a keep-in envelope: duct, OML, bay.
