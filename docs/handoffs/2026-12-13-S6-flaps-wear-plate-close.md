---
artifact_contract: "ce-handoff/v1"
created_at: "2026-12-13T23:00:00Z"
title: "Theme N S6 close: 0.115 in flaps printed flat, Brief N1 bronze wear plate, pivot 107.25 mm"
summary: "Flaps are 0.115 in (2.92 mm) DuraForm PA CF printed flat, sized from refined CFD. Brief N decided N1, screwed: a 1/16 in C51000 cam-slot wear plate with 3 x #0-80 SHCS and 2 x 3/16 in dowels; close-out review fixes applied (stop tab, cord groove, counterbore, dowel and screw lengths). Pivot re-converged to 107.25 mm, all 64 mm parts re-baked, residual +0.032 mm. Nozzle life 100,000 strokes per nozzle is an OWNER SPECIFICATION, not a standard. S6 exit stays open: owner rewrite of the collar exit, actuator call, outside data, N1 bench test."
keywords: ["theme-n", "s6", "nozzle", "flaps", "wear-plate", "brief-n", "pivot", "sprint-close"]
cwd: "/home/user/Serenity-UAV"
resume_focus: "Theme N remainder: owner rewrite of the S6 exit (collar -> M1), SPAR-25-6 vs SPAR-02 actuator, Brief N1 bench wear test plan, card 13 drive steps and render, flap-loads tool F0 constants, servo hold re-check against L1"
repository: "Stab-Rabbit-coding/Serenity-UAV"
repo_root_sha: "dd7aee5"
branch: "Theme-N-S2-S6"
---

## What changed (since the #322-#324 split, PR #326)

- **Flaps:** 0.115 in (2.92 mm) DuraForm PA CF, **printed flat**. Stiffness-sized to a 0.0067 in (0.17 mm)
  tip deflection under the refined axisymmetric CFD load (`docs/NOZZLE_64MM_LOAD_STUDY.md` section 8,
  `tools/nozzle64_cfd/`). WBS NAC-64-NOZ-FLAP-T.
- **Brief N decided: N1, screwed** (owner 2026-12-13).
    - 1/16 in C51000 bronze plate carries the 8 spiral slots (`nacelle_nozzle_wear_plate_64mm_stbd.dxf`).
    - The port plate is the starboard plate turned over.
    - 3 x #0-80 x 1/4 in SHCS from the ring's inboard face into tapped bronze; 2 x 1/16 x 3/16 in dowels.
    - Ring: cam face lowered by the plate, slot relieved 0.016 in (0.4 mm) per side.
- **Close-out review fixes** (code review medium + coherence and feasibility doc reviews):
    - the stop tab refilled the plate pocket: held below it;
    - the SHCS counterbores broke into the spring-cord groove: groove moved Z 1.5 -> 3.0 mm, and the housing
    anchor rib follows it;
    - dowel bore deepened to 3.3 mm so a stock 3/16 in dowel ends 0.005 in below the face;
    - counterbore floor 1.60 mm so a stock 1/4 in screw ends 0.002 in below the face;
    - `nacelle_mass_cg_64.wear_plate_g()` honours `--nozzle-dir`; hardware mass 0.4 -> 0.5 g.
- **Life:** 100,000 full strokes per nozzle, an **OWNER SPECIFICATION, not from any standard**
  (NAC-64-NOZ-LIFE).
- **Pivot:** PIVOT_Z_64_F1 106.3 -> 106.65 -> 107.25 mm; every 64 mm part re-rendered and re-baked twice.
- **Records:** BOM rows (plate, screws, dowels), joint J-NOZ64-WEARPLATE, REF-MAT-018 (CDA C51000, content-checked),
  build guide step 2B-1 and card 13, CF-PA12 flap-fatigue coupon (ASTM D7774-22) added to the coupon emails.
- **Learning:** `docs/solutions/design-patterns/cut-mating-pockets-in-the-outermost-part-module.md`.

## Exit-gate result

**S6 exit: NOT met; left open** with a dated note in the plan. Wings are watertight and the ledger is recorded,
but the exit text still names the split collar (replaced by M1). Gates run 2026-12-13 on the final geometry:

| Gate | Result |
| --- | --- |
| Pivot residual (`nacelle_hw_mass_harness.py`) | +0.032 / +0.031 mm (stbd / port) |
| `check_nacelle_deps --strict-parts`, `check_datum_drift`, `check_bom_mesh_sync`, `auw_ledger --check` | PASS |
| Assembly check, both sides | no static overlaps; sweep clear at 29 angles; 4/4 wires OK |
| Plate vs ring boolean, both hands | 0.0 mm³ |
| Iris clash over the stroke | unchanged from baseline (known lever-tab item NAC-64-NOZ-TABBOSS) |
| pytest | 296 passed, 1 failed: `test_gear_tool_regression_at_13_lbm` (pre-existing, landing gear) |
| markdownlint (repo config `.github/linters/.markdown-lint.yml`) | 1,811 errors on the affected files vs 1,812 on main: no new errors. CI does not pin the linter version |
| `tools/precommit_doc_wording.py` | PASS |
| Standoff audit | every new clearance states a basis (`WP_FIT`, `WP_RELIEF`, counterbore +0.5 mm, dowel and screw tip margins) |

## Subsystems and documents reviewed

wings-nacelles: iris SCAD, scale SCAD, pod R11 copy, mass and ledger tools, Makefile, BOM, joint register,
WBS, Brief N, load study s7-s8, build guide 2B and card 13, REFERENCES.md. Dated S5 pivot and flap claims in
the WBS and plan carry "superseded" pointers. `docs/solutions/` refresh: 4 learnings in scope, all kept.

## Open findings

- **UNVERIFIED, NAC-64-NOZ-WEARPLATE:** C51000-on-stainless dry wear rate (bench test 5.0 lbf (22 N),
  0.26 ft/s (0.08 m/s), 0.95 mi (1.53 km)); #0-80 torque; dowel press bore; screw and dowel masses.
- **Doc review, left for the owner:** the Brief N option tables keep the pre-decision 0.040/0.060 in analysis
  as the record (as-built values added beside them).
- **Card 13:** steps 4-6 describe the retired pull-link drive, and the render predates the plate (guide WBS 1.5.6).
- **`tools/nozzle64_flap_loads.py`:** still carries F0 constants (R_HINGE 34.5, FLAP_L 36, PIN_O 38.0), and
  its servo-hold result (16.9 N vs 8.9 N stall) uses the pre-L1 drive ratio: re-check against L1.
- **F1 closed exit** reads 69.5 % of bore against the 75 % target in the loads tool: confirm against the SCAD.
- **Counterbore wall** to the ring bore is 0.033 in (0.83 mm), not a threaded boss but under the 2.0 mm figure;
  owner to accept or move the hole circle.
- **Grid convergence:** the flap CFD has two meshes that disagree; a third mesh is needed for a formal GCI.

## Budgets

- Mass: AUW 14.73 lbm (6,683 g); nacelle 2.206 lbm (1,000.6 g) each; T/W 1.419 (displays 1.42).
- Clearances: pin-to-plate 0.008 in (0.2 mm) per side; relief 0.016 in (0.4 mm) per side; plate fit 0.004 in
  (0.1 mm); screw tip 0.002 in and dowel tip 0.005 in below the cam face; motor can to closed flaps 0.69 in.
- Loss: not changed this sprint.

## Next sprint's first read

1. `docs/plans/2026-11-07-001-feat-rev-u-completion-execution-plan.md`, Theme N S6 (the open-exit note).
2. `docs/THEME_N_DECISION_BRIEFS.md` Brief N; `airframe/wings-nacelles/WBS.md` NAC-64-NOZ-*.
3. This handoff's open findings. Resume with `/ce-handoff resume docs/handoffs/2026-12-13-S6-flaps-wear-plate-close.md`.

## Addendum 2026-12-13 (same session, owner close-out items)

- **S6 exit reworded** in the execution plan: the split collar is replaced by the M1 clamp (Brief M
  §8.5, BOM SCREW-440-SHCS-SPAR / INSERT-440-BRASS-SPAR, joint J-WING-SPAR-CLAMP). **S6 stays open:**
  SPAR-02 and SPAR-25-6 await the owner's close-by-reference to D5; SPAR-20-ALLOW and SPAR-20-AERO need
  outside data.
- **Brief O** (spars): the actuator conflict was already settled by D5
  (`docs/TILT_ACTUATOR_SELECTION.md`); the WBS lines were never closed against it.
- **Brief P** (counterbore tear-out): assembly torque governs, at about 0.29 in·lbf (0.032 N·m) max on
  a stand-in allowable. New finding: the cord groove leaves 0.40 mm and 0.54 mm walls beside the screw
  and dowel bores. Recommended P1 + P2 + P3 now, P4 (move the groove) at the next re-bake.
