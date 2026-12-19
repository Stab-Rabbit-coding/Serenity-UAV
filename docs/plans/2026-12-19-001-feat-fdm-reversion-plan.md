---
title: Airframe SLS to FDM Reversion - Plan
date: 2026-12-19
type: feat
artifact_contract: ce-unified-plan/v1
artifact_readiness: requirements-only
theme: H / N / G (all printed airframe parts); issue #335
---

# Airframe SLS to FDM Reversion - Plan

License: CC BY-SA 4.0 — see LICENSES/CC-BY-SA 4.0 (SPDX-License-Identifier: CC-BY-SA-4.0)

Author: Steve Griffing, PE(CSE), CISSP-ISSEP, CPP (Stab-Rabbit-coding). Plan written by Claude
(Anthropic, Claude Opus 5.5) under the author's direction, 2026-12-19.

## Goal Capsule

- Objective: every flight-article printed part of Serenity is specified, sized, massed and
  checked for FDM printing, with no SLS-only rule, allowable or mass basis left in force.
- Product authority: owner, issue #335 ("SLS is too expensive for this build. Switch to FDM
  printing.") and the 2026-12-19 project-thread message reporting the CFD-USA video call.
- Decision record: root `WBS.md` §0.16 (design-shift gate step 1, root `AGENTS.md` §10);
  OD-26 decided, OD-27 open, in `docs/plans/2026-11-07-001-feat-rev-u-completion-execution-plan.md` §5.
- OD-27 envelope: the owner's makerspace handles at least 14 × 14 × 13 in (355.6 × 355.6 ×
  330.2 mm), possibly larger; the owner is confirming (2026-12-19). No part is split until then.
- OD-27 material decided by the owner 2026-12-19: **FDM PA12-CF filament with 20 % carbon
  fiber** ("the type of fdm filament that I want to build against"). The 20 % is fiber content,
  not infill (owner correction, same day); infill stays at the root `AGENTS.md` §7 rule until
  FDM-U2. The retail listing the owner gave is an example of the type, not an endorsement, and
  is not a property source (root `AGENTS.md` §5).

## Problem

Rev U moved every printed part from FDM CF-PETG to SLS DuraForm PA CF / PA11 on 2026-11-01
(`docs/SLS_MIGRATION.md`). The owner has since learned from CFD-USA (video call, 2026-12-19,
owner report; verbal figures, no written quote) that SLS fits a commercial build, not this one:
certification testing would cost over $100,000 and each SLS printing of the aircraft at least
$7,000 and possibly $15,000. FDM is the process for this build.

The SLS move changed more than the material name. It set the mass basis (1.11 g/cc solid,
`tools/sls_materials.py`), the wall rule (OD-25, `docs/SLS_MIN_WALL_THICKNESS.md`), the print
orientation table, the DFM audit, the hull split (two pieces sized for SLS machines), and the
margin of every sizing tool. Each of those has to be redone for FDM, and FDM brings its own
limits: bed size, layer-line (build-axis) weakness, overhangs and supports, and walls built from
whole extrusion widths.

## What is measured today (2026-12-19)

Extents of the published STLs, measured with trimesh in the cloud container:

| Part | Extents | Fits a 10 in (254 mm) cube? |
| --- | --- | --- |
| Forward hull `head_cargo_shell24_2mm_merged` | 7.79 × 17.11 × 7.93 in (198 × 435 × 202 mm) | No; length 17.11 in (also over a 14 in envelope) |
| Aft hull `middle_rear_shell24_2mm_merged` | 6.96 × 9.97 × 6.40 in (177 × 253 × 163 mm) | Yes, by 0.03 in (0.7 mm) |
| Other 60 rows of `docs/sls-study/sls_print_orientation.json` with a published STL | — | All yes |

17 rows of that table name STLs not in the tree (15 nacelle parts; the two hulls ship only as
tarballs). So the printer envelope governs one split (the forward hull) and one tight fit (the
aft hull); it does not force splits elsewhere at 10 in or larger.

Printed-mass basis: the legacy FDM ledger basis is 1.05 g/cc (`RHO_FDM_BULK_G_MM3` in
`tools/sls_materials.py`), against 1.11 g/cc for PA CF. The source of the 1.05 figure is not
cited in that file, so U1 shall replace it with a cited value before any mass is re-based.

## Requirements

- R1. One FDM material source (`tools/fdm_materials.py`) carries the PA12-CF flight material's density,
  XY strength and modulus, and build-axis (Z) values, each cited [REF-ID §...]; a missing value
  is written UNVERIFIED with its basis and a coupon-test item (root `AGENTS.md` §5).
- R2. Skins are 0.060 in (1.52 mm) PA12-CF with 0.5 in (12.7 mm) of 2 lbm/ft³ pour foam behind
  them wherever possible (owner 2026-12-19); thicker walls only with a stated load basis.
- R3. Every printed part has an FDM orientation chosen so its critical stress lies in the layer
  plane, fits the OD-27 envelope, and has its support and overhang needs listed.
- R4. The forward hull splits at a collared joint with a 2-wall contact annulus and a
  positive-stop shoulder (root `AGENTS.md` §7), keeping the canonical outer mold line.
- R5. BOM `Unit_Mass_g` for every printed part equals its mesh mass at the FDM density, the AUW
  ledger is re-run, and hover and payload T/W are re-reported against the floors.
- R6. Every margin tool is re-run on FDM allowables; each failure is listed with fix options.
- R7. No SLS rule, allowable or mass basis remains in force; SLS documents are archived or marked
  superseded with a pointer here.

## Units of work

Each unit is one PR (`docs/SPRINT_GOVERNANCE.md`). Est. = sessions, optimistic / likely / pessimistic.

- **FDM-U1 — Material source.** Write `tools/fdm_materials.py` for PA12-CF FDM filament:
  choose a representative 20 % CF filament whose manufacturer publishes a technical data sheet,
  catalog it, and carry its XY and build-axis (Z) properties and density. Derive the effective
  density and stiffness at the root §7 infill from a cited source, or mark them UNVERIFIED and
  open a coupon test. Exit: module, unit test, REFERENCES rows. Est. 1/2/3.
  *Status 2026-12-19: done on the owner-supplied SUNLU PA12-CF TDS [REF-MAT-019]; Z values
  ASSUMED (0.5) and coupons opened as FDM-U1-COUPON (root WBS §0.16).*
- **FDM-U2 — Wall rule.** Owner rule 2026-12-19: wherever possible, every skin is 0.060 in
  (1.52 mm) PA12-CF backed by 0.5 in (12.7 mm) of 2 lbm/ft³ (32 kg/m³) pour foam (root §7). This
  unit replaces `docs/SLS_MIN_WALL_THICKNESS.md` with it, lists each wall that must stay thicker
  with its load basis, sets perimeters and extrusion width for a 0.060 in wall, and re-shells the
  hull, nacelle and wing skins (Blender hollowing pipeline). Exit: doc, checker, re-baked
  meshes. Est. 2/3/5.
  - **Progress 2026-12-19 (owner: "Apply the 0.060\" skin + foam rule to the nacelles and
    wings").** Wings done (WING-FDM-SKIN): neither wing is thicker than 1.02 in (25.9 mm), so
    the 0.5 in layer is unavailable and the whole core is foam; shell 51.5 cm³ (3.14 in³) per
    side, was 91.0 cm³ solid; foam 1.26 g per side; measured minimum skin 0.0596 in (1.513 mm).
    Nacelles done (NAC-64-FDM-SKIN, owner option A: foam the annulus, keep the service paths
    open): skin 0.060 in along the surface normal, foam 123.2 cm³ (3.95 g) per pod, pod shell
    290.6 cm³, was 299.6; S1 and S2 checks unchanged, S3 pivot residual +0.28 mm. Open: the four
    feed galleries are ASSUMED and the thinnest skin samples are unmeasured (NAC-64-FDM-SKIN-THIN).
    Full record: service paths grown 0.071 in (1.8 mm) so a 0.060 in wall bounds each; lip ring
    cavity poured with the annulus; five sealed scraps (up to 0.0004 in³) kept solid; foam
    compartments 106.3, 14.1, 1.48 and 1.48 cm³; foam CG about 58.4 mm from the intake face;
    S3 residual was +0.49 mm without the foam row and +0.28 mm with it; `prep_nacelle_64_bake.py`
    welds the pod to a 3e-5 mm grid (the thin skin pinched the main body at float32, leaving the
    CI validator zero watertight bodies; 1e-5 and 1e-3 grids were worse). Thinnest sample 0.87 mm
    (0.034 in) at a concave corner, where nearest-point distance reads low.
    The perimeter and extrusion-width rule waits on FDM-U1.
- **FDM-U3 — DFM and orientation audit.** FDM versions of `sls_dfm_audit.py` and
  `sls_print_orientation.py`; prune the 17 stale rows. Exit: JSON plus per-part table. Est. 1/2/3.
- **FDM-U4 — Forward hull split, ON HOLD** (owner 2026-12-19: do not split until the makerspace
  envelope is confirmed). Needed only if the confirmed envelope is shorter than the 17.11 in
  forward section; the aft section fits whole at 14 in. Split station, collar, shoulder, mesh gate,
  re-bake, tarball. Exit: `validate_stls.py` and `assembly_integrity_check.py` pass. Est. 1/2/3.
- **FDM-U5 — Mass re-base.** BOM, `check_bom_mesh_sync.py`, `auw_ledger.py`, T/W. Exit: CI green,
  T/W reported. Est. 1/1/2.
- **FDM-U6 — Margins.** Re-run every sizing tool on U1 values; owner decision brief for each
  failure. Exit: pass/fail table. Est. 1/2/4.
- **FDM-U7 — Retire SLS.** Archive SLS specs, update README, airframe README, current
  specification and build guide. Exit: no live SLS rule (grep gate). Est. 1/1/2.

## Risks

- **Build-axis strength.** FDM parts are weakest across layers, and no FDM PA12-CF value of any
  kind is catalogued yet.
- **Mass.** Payload T/W is 1.17 against the 1.2 floor before this change (README flight envelope,
  PR #333). Any FDM wall growth makes that worse; U5 reports it.
- **Verbal cost figures.** The CFD-USA figures are the owner's report of a call, not a written
  quote; they are recorded as the reason for the decision, not as a BOM price.
