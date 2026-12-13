---
artifact_contract: "ce-handoff/v1"
created_at: "2026-12-07T11:30:00Z"
title: "Theme N S5 close: F1 default, Briefs J/L decided, ESC 0.105 in cap, Brief M spar clamp (M1 WIP)"
summary: "S5 build work is done. F1 is the default layout; pivot 106.3 mm; all 64 mm parts re-baked; the COVERAGE GAP is closed; the ASM-04 sweep runs. Briefs J (J1a) and L (option A, #1-72 aft screw) are decided. The bellcrank moved 0.5 mm outboard with a 2.0 mm floor. ESC bays carry a 0.105 in (2.67 mm) part cap in all four bays. Brief M picked M1 (hull-integral pinch clamp) with requirements D1 to D6. The M1 build is WIP: its ears are clipped by the OML. AGENTS.md now requires SAE fasteners, and the metric-to-SAE conversion is queued. The S5 scope and exit rewrite is still owner-gated."
keywords: ["theme-n", "s5", "f1", "esc", "0.105in", "brief-m", "spar-clamp", "m1", "sae", "sprint-close"]
cwd: "/home/user/Serenity-UAV"
resume_focus: "S5 COMPLETE 2026-12-12. Next: re-site the M1 clamp ears inside the OML, build, verify and publish the hull; then the project-wide metric-to-SAE fastener conversion"
repository: "Stab-Rabbit-coding/Serenity-UAV"
repo_root_sha: "de4afbb5"
branch: "Theme-N-S2-S6"
---

## What changed (70354e9..HEAD)

### Owner decisions (2026-12-06 to 2026-12-07)

- **Brief J:** J1a adopted.
- **Brief L:**
  - cover option A;
  - heat-set cover inserts;
  - aft lug screw #1-72 UNF SHCS (Fastenere 842176101361);
  - rectangular aft nut.
- **ESC heights:**
  - ESC power bays at 0.104 in, then **0.105 in (2.67 mm) in all four bays**, per Open-Secure-ESC #23
    (RW-20 isolators are 2.65 mm max);
  - ESC A takes the H1 housing.
- **Bellcrank** moved outboard without breaking the canonical mold line: +0.020 in (+0.5 mm).
- **Brief M:**
  - M1 is preferred;
  - the duct review (Theme C) added D1 to D6;
  - build M1.
- **Fasteners:** `AGENTS.md` now says all fasteners are SAE, never metric. The conversion uses the
  nearest size (M2 → #2-56, M3 → #4-40, …). Metric threads on bought parts are swapped where an SAE
  alternative exists; otherwise they are listed as named exceptions.

### Built

- **F1 is the default** (`e12ce2c`):
  - `PIVOT_Z_64_F1` 4.19 in (106.3 mm);
  - every 64 mm part re-baked;
  - the assembly check passes on both sides;
  - AUW hover_twin_2200 14.64 lbm (6,641 g), T/W 1.43.
- **Internals reference envelopes** (`nacelle_internals_ref_64mm.scad`) close the COVERAGE GAP.
- **ASM-04 nozzle and drive tilt sweep** (`4be5a93`).
- **Bellcrank** (`8d9a84a`):
  - pivot r 39.797887 mm;
  - plate sweep;
  - pocket floor over the cartridge bore 0.078 in (1.99 mm, rendered).
- **ESC bays** (`d78f608`):
  - `ESC_BAYS` envelope 0.262 in (6.67 mm) in every row;
  - housing tool `ENV` set to match;
  - `esc70_design_f1.json` h_outer 2.667;
  - housings A and B regenerated (PASS);
  - covers and internals re-rendered;
  - ledger re-run.
- **Briefs:**
  - Brief M (`docs/SPAR_COLLAR_DECISION_BRIEF.md`) with the §8 duct addendum. M2 and M3 were
    withdrawn because the spar ends at the boss, at X 69.85 mm.
  - A supersede note now points the M3 BOM step at D4 (#4-40).

### Exit gate

The S5 build items are done. **The exit stays open:** the S5 scope and exit rewrite (2026-12-05
handoff items F1 to F3) still waits for the owner. The plan status was updated on 2026-12-07.

## S5 completion (verified 2026-12-12)

**CORRECTED 2026-12-12:** the "Exit gate" above ("the exit stays open") is superseded. The owner
approved the scope and exit rewrite on 2026-12-11 (`ed43fbe`), and every criterion was verified on
2026-12-12. S5 is **COMPLETE**. The section above is kept as a record; do not cite it as current.
The evidence is in the plan's S5 status (2026-12-12):

| Exit criterion | Result |
|---|---|
| F1 default | PASS (`e12ce2c`) |
| Drive tool at `CLR` 0.6 mm | PASS; analytic ESC web 0.109 in (2.76 mm) |
| ESC webs ≥ 0.10 in (2.6 mm), both sides | PASS: starboard 0.120 in (3.06 mm), port 0.119 in (3.01 mm) |
| 0 in³ moving vs fixed, −5…135°, both sides | PASS; only the trunnion and pinion gear mesh, 2 to 26 mm³, as modelled |
| No COVERAGE GAP | PASS (all placement STLs published; checked statically, no FreeCAD) |
| Pivot residual ≤ 0.04 in (1.0 mm); pods closed | PASS: +0.00 mm at 4.19 in (106.3 mm); 0 open edges |
| Thermal | Carried as an ESTIMATE (0.5 mm pad) |

Added to S5 by the owner (2026-12-12): the PA12-CF coupon STLs (`airframe/stls/coupons/`, `b13e656`)
and the four bureau request emails (`docs/coupon-requests/`, drafts for the owner to send).
- **UNVERIFIED:** the D638 and D790 nominal dimensions and the #2-56 insert bore.
- **No STL for D953:** the bureau builds those specimens.

Findings 1 to 6 below carry to S6 and the SAE conversion; none blocks S5.

## Reviewed and updated

- **Plan:** S5 status 2026-12-07.
- **WBS:** NAC-64-ESC-BAYS entry.
- **Brief M:** D4 supersede note; reviewer's unit fix (torque 112 lbf·in (12.6 N·m)).
- **Learning updated:** `docs/solutions/design-patterns/annular-esc-bay-length-is-set-by-radial-stack-not-panel-width.md`
  (superseded 2.0 mm cap).
- **Code comments updated:**
  - `tools/nacelle64_esc_housing.py:116`
  - `nacelle_esc_cover_64mm.scad:54`
- **Search terms:** `2.64`, `6.64`, `6.65`, `h_outer`, `0.104`.
  - Old values remain only as dated history.
  - The cargo-route `6.64 mm` in `docs/solutions/workflow-issues/a-recorded-route-or-clearance-goes-stale-when-its-part-changes.md`
    is a different quantity (a harness bundle).

## Open findings

1. **M1 spar clamp WIP** (`de4afbb`, `merge_cargo_interior.py`).
   - The clock-0 ears are clipped by the OML pocket (dy +16 to +28 mm, Z −6 to +2 mm, X 71 to 78 mm).
   - Re-site them inside the envelope and clear of the hull, PCB and worm wheel. Then rebuild and
     probe the feature.
   - The merge docstring line 92 still says "M3 heat-set bores".
   - Insert hole 4.0 × 3.4 mm is **ASSUMED** (verify against the vendor).
2. **Metric fasteners** still in this diff:
   - the servo cover M2 inserts;
   - the M2 aft-lug nut and slot (`NSV_NUT_HOLE` 2.2), **which mismatch the #1-72 screw: most urgent**;
   - the M2 bellcrank taps;
   - Brief L and WBS text.
   - All of these go to the SAE conversion.
3. **Units:** most new Brief M/L and WBS dimensions are in mm only (coordinates and geometry).
   Converting them is deferred.
4. **Standoffs:**
   - The M1 slit width of 2.2 mm and the ear thickness of 8 mm have no stated basis. Add the basis
     when M1 is built.
   - The nut slot clearance of 0.3 mm per face is not tied to `docs/MATSPEC_SLS_PA_CF.md`.
5. **Tests:**
   - No tests for `servo_cover_bosses.py`, `nozzle64_iris_clash.py`, `brief_l_lug_wall.py` or
     `brief_l_spring_tab.py`.
   - No consistency test pins the ESC envelope across the SCAD table, the housing tool and the JSON.
6. **Board clearance not re-run:** the board-to-pod check (0 mm³) was not re-run after the
   0.026 mm growth.
7. **Owner gate:** the S5 scope and exit rewrite, then the S5 checkbox.

## UNVERIFIED

- #4-40 heat-set insert hole 4.0 × 3.4 mm (Brief M D4, WBS WA-R3).
- All SAE hole sizes except #1-72 (No. 53 tap drill, verified).

## Budgets

- **Mass:** AUW hover_twin_2200 14.64 lbm (6,641 g); T/W 1.43. The ledger was re-run after the ESC
  change; the delta is negligible.
- **Clearance:**
  - ESC envelope 0.262 in (6.67 mm);
  - cover running clearance 0.016 in (0.4 mm);
  - bellcrank pocket floor 0.078 in (1.99 mm).
- **Loss:** no change this sprint.

## Process notes

- **Doc review and code review:** one combined subagent. Its P1 (stale S5 status) and P2s (comments,
  Brief M M3) were fixed; the rest are listed above.
- **Compound-refresh:** one learning updated; no others stale.
- **Learning:** `docs/solutions/design-patterns/free-space-scan-must-include-the-envelope-that-clips-positives.md`.
- **markdownlint:**
  - The repo has no config, and CI neither runs nor pins it.
  - The errors are pre-existing (`WBS.md` MD022/MD032/MD009 in old sections) and were not fixed.
- **Doc-wording check:** pass.
- **CI on PR #321** passed at `d78f608` and `de4afbb`.

## Next sprint: first read

1. This handoff.
2. `docs/SPAR_COLLAR_DECISION_BRIEF.md` §8 (D1 to D6).
3. `airframe/blender-scripts/merge_cargo_interior.py`: `spar_clamp_positives`, `spar_clamp_negatives`.
4. `AGENTS.md` units and fasteners bullet.

Order of work:

1. Re-site the M1 ears.
2. Rebuild the hull chain:
   - `merge_cargo_interior.py`;
   - copy the result to `cargo_sect_shell24_2mm_repaired.stl`;
   - `merge_head_cargo_shell.py`;
   - `gen_bay_a_fwd_mounts.py`.
3. Update the BOM, the ledger and WBS WA-R3/R17.
4. Do the SAE conversion with a single-source fastener table.

Resume with `/ce-handoff resume docs/handoffs/2026-12-07-S5-f1-flip-esc-cap-brief-m.md`.
