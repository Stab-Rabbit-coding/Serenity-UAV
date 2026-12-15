---
title: "gmsh BoundaryLayer field ignores NbLayers: the layer grows to the 0.01 default Thickness and simpleFoam diverges at the trailing-edge fan"
date: 2026-12-14
category: runtime-errors
module: "tools/wing_section_rans/ (mkcase.py, post.py, run.sh)"
problem_type: runtime_error
component: tooling
severity: medium
symptoms:
  - "Every wing-section case failed; removing any one function object did not help"
  - "With all function objects removed, simpleFoam ran, then hit a floating-point exception in GAMG near iteration 200 (kOmegaSSTLM and kOmegaSST alike)"
  - "Continuity errors grew from about 1e-4 at iteration 60 to 1e17 at iteration 200; the blow-up sat about 0.04c aft and 0.05c above the trailing edge"
  - "checkMesh: 5 faces over 70 deg non-orthogonality and 14 low-interpolation-weight faces on one line from the trailing edge to (1.045c, 0.06c)"
root_cause: "Two faults stacked. (1) The Ubuntu OpenFOAM v1912 build aborts every function object with a 'sha1' IOstream error. (2) gmsh's BoundaryLayer field reads NbLayers only with BetaLaw; Thickness stayed at its 0.01 default (0.39 in (0.01 m), 0.078c on a 5.08 in (0.129 m) chord), and the over-thick layer's outer edge met the trailing-edge fan in a row of sliver cells"
resolution_type: code_fix
tags: [gmsh, boundary-layer, openfoam, simpleFoam, function-objects, divergence, airfoil]
related_components:
  - tools/wing_section_rans/mkcase.py
  - docs/solutions/runtime-errors/openfoam-v1912-ubuntu-build-and-steady-rans-pitfalls.md
---

License: CC BY-SA 4.0 — see LICENSES/CC-BY-SA-4.0 (SPDX-License-Identifier: CC-BY-SA-4.0)
Author: Claude (Claude Opus 5.5, Anthropic) under the direction of Stab-Rabbit-coding.

# gmsh BoundaryLayer thickness and the wing-section divergence

## How it was found

1. Every function object (`forceCoeffs`, `wallShearStress`, `yPlus`), alone and through
   `simpleFoam -postProcess -func`, aborts with the "sha1" IOstream error already recorded in
   `openfoam-v1912-ubuntu-build-and-steady-rans-pitfalls.md`. Removing one at a time can never
   pass; remove all of them.
2. With `functions { }` the case diverged near iteration 200. Bisection on the s1223 case at
   Re 2e5, alpha 4 deg:

| Variant | Result |
|---|---|
| as generated (LM) | diverged, iteration 201 |
| SST instead of LM | diverged by iteration 200 (not the transition model) |
| SIMPLE instead of SIMPLEC, p relaxed 0.3 | diverged sooner |
| first-order upwind U | stable 200 (second-order gradients on bad cells) |
| finer trailing-edge fan (`Mesh.BoundaryLayerFanElements` 15) | diverged, iteration 662 |
| 2 non-orthogonal correctors, limited 0.333, cellLimited grads | stable 1,500 (hides the mesh) |
| **BoundaryLayer `Thickness` set to the intended stack** | **stable 1,500; max non-orthogonality 62 deg** |

3. The gmsh 4.15.2 library describes the options as "Maximal thickness of the boundary layer"
   (`Thickness`) and "Number of Layers in the Beta Law" (`NbLayers`); `field.getNumber` on a new
   BoundaryLayer field returns Thickness 0.01 and BetaLaw 0. Without BetaLaw the layer grows
   geometrically from `Size` by `Ratio` until it reaches `Thickness`, so `NbLayers` had no effect
   (changing it from 36 to 24 gave an identical 109,174-cell mesh).

## Fix

- Set `Thickness` to the geometric sum of the intended stack,
  `FIRST_H * (BL_RATIO**BL_N - 1) / (BL_RATIO - 1)` (0.19 in (4.84 mm), for a first cell of 3.9e-4 in (1e-5 m), ratio 1.12, 36 layers).
- Write `functions { }`; integrate forces, wall shear and y+ from the written fields
  (`tools/wing_section_rans/post.py`, same near-wall-cell method as `tools/od17_junction_cfd/post.py`).
- Source `/usr/share/openfoam/etc/bashrc` before `gmshToFoam` (`run.sh` does), or it stops with
  "Could not find mandatory etc entry 'controlDict'".

- Scale the stack with chord (`Thickness * min(1, c / 0.129 m)`): the full 4.84 mm stack on the
  0.093 m tip chord fails with "Edge not recovered" (2026-12-15); any meshing algorithm fails the same.

## Check next time

Run `checkMesh -allGeometry` on every new gmsh mesh and look at where flagged faces sit before
blaming the solver or turbulence model. Do not rely on `NbLayers` without `BetaLaw`.
