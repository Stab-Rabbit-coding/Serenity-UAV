---
title: Foam-Core Wing - Plan
date: 2026-12-12
type: feat
artifact_contract: ce-unified-plan/v1
artifact_readiness: requirements-only
product_contract_source: ce-brainstorm
theme: N (wings and nacelles), sprint S6
---

# Foam-Core Wing - Plan

## Goal Capsule

- Objective: cut the mass of each S1223 wing from 101 g (solid SLS PA12-CF, 5.55 in³ / 91.0 cm³) to 60 g or less by printing it as a thin PA-CF skin with a 2 lb/ft³ (32 kg/m³) foam core, with no loss of structure, function or outer shape.
- Active scope: the port and starboard wings only. Nacelle pod-shell thinning and small-hardware swaps (bearings, ring magnet, ESC covers, flaps, studs) were brainstormed on 2026-12-12 and are deferred to later plans.
- Product authority: owner, 2026-12-12 (focus "foam-core wings", skin sized by "handling + hard landing", approach A).
- Open blockers: none. Two inputs are ASSUMED (see Assumptions).

## Product Contract

### Problem

The wing is printed solid. Rev T1 thickened the section (x1.46 root, x2.20 tip) so the 0.80 in (20.4 mm) CF spar fits inside, which filled the wing with material that carries little load. The wing is the largest single printed mass in Theme N after the pod shells, and it does not move the nacelle CG, so it is the lowest-risk cut.

### Requirements

- R1. The outer mold line of each wing is unchanged (deviation 0.005 in / 0.13 mm or less), so the canonical appearance and the aerodynamics stay as published.
- R2. The skin is 0.059 in (1.5 mm) or thicker everywhere, per the load-bearing, foam-backed row of `docs/SLS_MIN_WALL_THICKNESS.md`.
- R3. The spar bore, the 0.17 in (4.4 mm) tilt-drive shaft bore and the conduit keep wall material around them, and the wing stays a bonded structural member of the spar as `airframe/openscad/wings/wings_s1223_revo.scad` describes.
- R4. The cavity is filled with 2 lb/ft³ (32 kg/m³) foam through ports on the root face. The same ports drain the unsintered powder, and no port is visible on the outer surface.
- R5. The wing survives the handling load (a 10 lbf / 44.5 N thumb press on a 0.25 in / 6.35 mm radius) without permanent dent, per the same doc.
- R6. The wing survives a hard landing, with the nacelle load (984.6 g per side) reaching it through the spar and trunnion at the current gear g-load.
- R7. The wing-tip pinion, tip fairing and wing-root flange interfaces fit unchanged.
- R8. The AUW ledger prices the wing from the measured skin mesh plus foam, replacing the solid-wing rows, and T/W rises from 1.42.

### Acceptance

- AE1. Each published wing weighs 60 g or less in the ledger (skin x 1.11 g/cc + foam).
- AE2. `tools/wing_airfoil_integrity.py` passes; the SLS wall check reports no wall under 0.059 in.
- AE3. Handling and hard-landing checks pass with the margins reported against named failure modes (skin dent, face wrinkling, skin-to-bore shear).
- AE4. The nacelle assembly checks (static, sweep, wires) still pass on both sides.

### Key Decisions

- Approach A, foam-backed skin, over a ribbed hollow (about 10 to 15 g heavier, harder powder removal) and over ribs plus foam (heaviest). session-settled: owner 2026-12-12.
- Skin sized by handling and hard landing, not by lift (lift is about 1.7 lbf / 7.6 N per wing). session-settled: owner 2026-12-12.
- Construction follows the OD-17 tip fairing precedent (foam-filled PA-CF shell, `tools/nacelle64_wing_fairing.py`).

### Assumptions

- The 10 lbf thumb-press load is ASSUMED in `docs/SLS_MIN_WALL_THICKNESS.md`; no standard sets it.
- The 2 lb/ft³ foam density and the 60 g target are ESTIMATES (skin about 45 cm³ plus bore walls about 5 cm³, x 1.11 g/cc, plus about 1 g of foam).
- Foam expansion pressure is low enough not to bulge a 0.059 in skin. To be confirmed by the pour procedure or a coupon.

### Out of Scope

- Nacelle pod-shell thinning, which needs pivot-CG rebalancing.
- Hardware swaps: thin-section bearings, ring magnet, ESC covers, flaps, studs.
- Any change to the airfoil, planform or spar.

### How This Work Fits Together

This is the first of three tentative Theme N mass cuts from the 2026-12-12 brainstorm (total about 310 to 490 g / 0.7 to 1.1 lbm across all three). The wing goes first because it does not touch the nacelle pivot. The hardware swaps and the pod shell are candidates for later plans, not commitments.
