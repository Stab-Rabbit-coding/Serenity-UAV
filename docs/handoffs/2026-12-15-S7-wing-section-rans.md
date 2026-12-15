---
schema: ce-handoff/v1
title: S7 close - wing-section 2-D RANS lean sweep
date: 2026-12-15
unit: S7
branch: claude/wing-section-rans
pr: 329
---

## What changed

- **RANS tools now run end to end** (`tools/wing_section_rans/`). There were
  three faults:
  - every v1912 function object aborts with the "sha1" error, so `post.py`
    integrates the wall loads from the written fields instead (owner);
  - the gmsh boundary-layer `Thickness` default made bad cells (owner, PR 329);
  - the tip section would not mesh. This sprint scales the boundary-layer
    stack with chord.
- My earlier work-arounds (lower relaxation, `cellLimited` gradients) were
  reverted. They only hid the bad mesh cells.
- **Lean sweep, 12 cases:** `docs/WING_SECTION_RANS_2026-12-15.md`, with
  per-case JSON in `docs/cfd/wing_section_rans_2026-12-15/`.
  - Root: Cl 1.64 at 8°, stalled by 12°.
  - Tip: separated at every angle run.
  - Status: UNVERIFIED.
- **Wing-incidence brainstorm (2026-12-14):** verdict is no change. Incidence
  cannot raise CL_max, and the wing carries 15 % of the weight or less at the
  speeds flown. The sweep does not change this. No plan was written.
- **Updated:**
  - WBS SPAR-20-AERO note;
  - pointer callout in `docs/flight_envelope.md` (the numbers are not yet
    substituted);
  - the gmsh solution doc;
  - new learning
    `docs/solutions/workflow-issues/cloud-container-pauses-background-runs-when-idle.md`.
- **Exit gate:** the sweep is complete; SPAR-20-AERO stays open.
- **MASS-01 review:** it is in PR #328 and outside this branch. CI is green and
  it waits on the owner.

## Close-out steps

The steps ran inline at their narrowest scope, not as full sub-skills (owner
asked to conserve tokens).

1. **Doc review:** WBS, flight envelope and the gmsh solution doc were
   updated. No plan under `docs/plans/` covers S7, so the plan review was N/A.
2. **Learnings refresh:** gmsh doc extended with the chord-scaling fix.
3. **Code review:** flake8 is clean. mypy reports only local import-resolution
   errors, which CI passes. shellcheck is not installed, so `run.sh` was not
   checked.
4. **Lesson:** container pauses while idle (the file above).
5. This handoff.
6. Commit and push to PR #329.

## Open findings and UNVERIFIED items (owner: SPAR-20-AERO)

- The RANS results are UNVERIFIED:
  - single mesh, no grid-convergence (GCI) check;
  - no root point at 10°;
  - the S1223 rows not compared with verified published data;
  - post-stall rows unsteady;
  - inflow turbulence Tu 0.2 % and νt/ν 5 ASSUMED.
- **Tip section separated (design risk):** the owner decides on tip thickness
  or section choice via Brief O.
- The `flight_envelope.md` V_min table still uses the old invalid CL_max.

## Budgets

No change to mass, power loss or clearance. AUW is unchanged on this branch:
the PR #328 figures stand, 14.88 lbm (6,745.8 g) for hover_twin_2200.

## Next sprint first read

1. `docs/WING_SECTION_RANS_2026-12-15.md`, Open items.
2. WBS SPAR-20-AERO.
3. Run `tools/wing_section_rans/run.sh` for root at 10°, then the GCI levels
   0.7 and 1.4. Keep the turn open with blocking waits.
