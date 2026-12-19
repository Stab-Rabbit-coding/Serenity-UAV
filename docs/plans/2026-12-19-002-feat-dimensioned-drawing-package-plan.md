---
title: Dimensioned Drawing Package - Plan
date: 2026-12-19
type: feat
artifact_contract: ce-unified-plan/v1
artifact_readiness: requirements-only
theme: D (docs, BOM, compliance); issue #334
---

# Dimensioned Drawing Package - Plan

License: CC BY-SA 4.0 — see LICENSES/CC-BY-SA 4.0 (SPDX-License-Identifier: CC-BY-SA-4.0)

Author: Steve Griffing, PE(CSE), CISSP-ISSEP, CPP (Stab-Rabbit-coding). Plan written by Claude
(Anthropic, Claude Opus 5.5) under the author's direction, 2026-12-19.

## Goal Capsule

- Objective: a print shop or makerspace can quote and print Serenity from drawings alone: a
  general arrangement, a dimensioned drawing of every printed part, and a fabrication drawing of
  every PCB.
- Product authority: owner, issue #334 ("a full set of detailed engineering 2d dimensioned
  drawings of all 6 views, plus high and low isometric drawings from all four quadrants. 2d
  dimensioned drawings of each printed piece and each pcb are also needed") and the 2026-12-19
  project-thread report of the CFD-USA call (missing drawings made the requirements hard to
  communicate).
- Record: `docs/WBS.md` §1.8 (root `WBS.md` §1.5.8).
- Done 2026-12-19: DRW-GA, drawing SUAV-GA-001 (two ANSI D sheets) from `tools/gen_ga_drawings.py`.

## Requirements

- R1. Every drawing is generated from the published models by a committed script, so it can be
  re-run when the model changes; no hand-drawn geometry.
- R2. Dimensions in inches with millimeters in brackets (root `AGENTS.md` §5), measured on the
  model in the aircraft datum frame R2.
- R3. Third-angle projection; each sheet carries a title block (drawing number, sheet, Rev U,
  scale, units, datum, author, drawn-by tool and model, source commit, licence).
- R4. Part drawings carry the FDM process note from root `AGENTS.md` §7 and the part's mating and
  fastener features; tolerances come from the owning design note, never invented.
- R5. PCB drawings come from the KiCad board files (outline, holes, thickness, stack-up, drill
  table); a board's coordinates stay in KiCad (root `AGENTS.md` §5).
- R6. Standards cited on a drawing are catalogued in `REFERENCES.md` first (DRW-STD).

## Units of work

Each unit is one PR. Est. = sessions, optimistic / likely / pessimistic.

- **DRW-GA (done).** Six principal views, dimensioned, and eight isometrics. Rendering: Blender
  Cycles + Freestyle hidden-line images (`tools/blender_drawing_views.py`); sheet layout and
  dimensions in matplotlib. Hull meshes are decimated to 30,000 faces for the render only (the
  16 GB container runs out of memory above that); dimensions use the full meshes.
- **DRW-GA-2.** Station dimensions (wing and nacelle pivot station, gear track and wheelbase,
  nacelle centerline span) from `tools/hull_datums.py`. Est. 1/1/1.
- **DRW-PART-1.** Hull sections first: forward and aft sections and the splice collar, with
  splice-joint detail views. Generalize `gen_ga_drawings.py` to one part per sheet (three views +
  isometric, ANSI B or C by size). Est. 1/2/3.
- **Status 2026-12-19:** first pass of DRW-PART-1/2 done: `docs/drawings/parts/SUAV-PRT-001.pdf`
  (73 STLs, overall extents) from `tools/gen_part_drawings.py`; feature dimensions remain open.
- **DRW-PART-2.** Remaining printed parts (about 57), batch-generated, with feature dimensions
  read from each part's SCAD parameters where they exist. Est. 2/3/5.
- **DRW-PCB.** One fabrication drawing per board via `kicad-cli pcb export` (outline and
  dimension layer to PDF/SVG) plus a stack-up and drill table page. Boards: Bus-Gateway, Commo,
  Encoder, FlightEngineer, Observer, Pilot, TACCO. Est. 1/2/3.
- **DRW-STD.** Catalog ASME Y14.3 and Y14.5 from a verified copy. Est. 1/1/1.

## Dependencies

- Part drawings should follow FDM-U2 and FDM-U3 (`docs/plans/2026-12-19-001-feat-fdm-reversion-plan.md`)
  for the wall and orientation notes, and FDM-U4 only if the owner's confirmed printer envelope
  forces a hull split (on hold, owner 2026-12-19).

## Known limitations of SUAV-GA-001

- The dorsal antenna fin STL has no frame-R2 header and sits at the origin, so it is left off
  (DRW-DUP).
- Decimation leaves short stray lines on the hull surface; they are noted on the sheet.
- Dimensions are overall mesh extents, reference only, not inspection dimensions.
