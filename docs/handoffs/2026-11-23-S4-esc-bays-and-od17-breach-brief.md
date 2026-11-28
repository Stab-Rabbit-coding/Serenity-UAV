---
artifact_contract: "ce-handoff/v1"
created_at: "2026-11-23T15:30:00Z"
title: "Theme N S4 (ESC bays) close-out, with S2 carry-over and Brief I (OD-17 skin breach)"
summary: "S4.1-S4.4 are built (G1 four-bay layout, ESC A flat covers, H1 housings as ESC B covers, cavity keep-outs, trunnion lip, lead routes). Brief I recommends X3 (fill a vestigial canonical-shell socket plus a continuous ESC B - pad) after two adversarial review cycles; it awaits the owner. S4.5 (pivot to Z 109.27, re-bake, gates) is next. The decision-brief skill gained process fixes (SecureControllers PR #22)."
keywords: ["theme-n", "s4", "esc-bays", "od-17", "nac-64-od17-breach", "brief-i", "decision-brief", "sprint-close"]
cwd: "/home/user/Serenity-UAV"
resume_focus: "Owner decision on Brief I (X3) and the skin load category, then S4.5"
repository: "Stab-Rabbit-coding/Serenity-UAV"
repo_root_sha: "b34c411"
branch: "Theme-N-S2-S6"
---

## What changed (this sprint)

- **S4.1–S4.4 built** on `nacelle_pod_64mm_tandem.scad` and `nacelle_esc_cover_64mm.scad`:
  - the G1 bay table (`ESC_BAYS`), with keep-outs in the corrected render frame (ESC A at az 210/268);
  - ESC A flat covers and the H1 housings split as the ESC B covers;
  - covers at 1.5 mm, the SLS study floor;
  - the cavity bulkhead and the trunnion lip (2.0 mm);
  - motor lead routes re-clocked;
  - new tools: `nacelle64_esc_outline.py` (rigid-panel outline against the real covers) and
    `nacelle64_hollow_skin_check.py` (`--side`, `--pod-nocavity`, grazing and feature classes).
- **Brief I (NAC-64-OD17-BREACH)** in `docs/THEME_N_DECISION_BRIEFS.md`:
  - at the H1 pivot, ESC A + runs 0.29 in (7.4 mm) open through a vestigial socket in the canonical
    shell (Y −6.5..+2.5, Z 69–77.5; present on both shells);
  - ESC B − is under 1.5 mm over Z 68.1–81 (minimum 0.54 mm);
  - recommendation: X3, filling the socket and adding a continuous 10.5 mm wide ESC B − pad up to
    0.96 mm proud, about 0.9 g per nacelle;
  - adversarial review: cycle 1 "does not stand", cycle 2 "stands with changes"; all findings
    answered.
- **Decision-brief skill** (SecureControllers, draft PR #22, CI green). It now:
  - audits measuring-tool masks and pins targets to the study;
  - models options as geometry, and renders inherited geometry alone;
  - reviews before hand-over and re-reviews any re-issue;
  - has a subagent hand step 7 back to the main session.
- **Learnings:** `docs/solutions/logic-errors/mesh-skin-check-exclusion-mask-hid-the-breach.md` (new)
  and one refreshed path note.

## Exit gate

S4 is **not closed**: S4.5 (the pivot move to Z 109.27, the re-bake of the pods, four covers per side
and the stage-2 mount, gates, ledger) has not run. The PR #313 CI was green on b600a57.

## Open owner decisions

1. **Brief I: X0 / X1 / X2 / X3** (recommend X3).
2. **Skin load category.** Non-load-bearing means the 1.5 mm floor. Load-bearing means 2.0 mm
   (XY fixed) or 2.8 mm. Under load-bearing, X3 gives 1.72 mm over ESC A +: it needs an outward pad
   there, or X2 becomes the answer. Decide this **before** any SCAD work.
3. **Does the pivot move belong to S3 (PIVOT-RC) or S4.5?** The plan and the briefs assign it
   differently.
4. **A new OD ID for the breach decision.** The plan files it under OD-17, which closed 2026-11-11.

## Open findings carried from the close-out reviews

Doc review (`ce-doc-review`; applied: superseded-handoff pointer, S2 exit amended to `--stage wires`,
socket extents, pad width vs length):

- **The plan has no defined S4.1–S4.5.** Its S4 scope and exit predate the A1, G1 and H1 decisions:
  - flush covers "from the scaled skin";
  - "4 STLs" against eight covers per pod;
  - the A1 four-bay build is not named.
  Rewrite S4 and define S4.5's exit: minimum-distance skin ≥ 1.5 mm on both sides, and 0 mm³ clash
  for the ESC B − pad against the bay closure, stud access and fairing.
- **The plan's S2 status puts the breach at Z 79–86.** Brief I measures Z 68–86 at H1.
- **S5's exit** should re-run `brief_od17_breach_fig.py` after the servo pocket is cut.
- **X3's fill stops at X 46.8**, 0.5 mm short of the face at X 47.3. Decide whether to fill flush.

Code review (`ce-code-review`, report-only; correctness, adversarial and testing lenses on the
sprint's measurement tools; cross-model peer not run). Fixed: the `brief_od17_breach_fig.py`
docstring now matches the code. Open, ranked:

1. P0, `nacelle64_hollow_skin_check.py:190`. Passing the same or a stale mesh as `--pod-nocavity`
   turns every defect into `feature_*`, and the gate passes. Reject a no-cavity mesh that is not a
   distinct, larger-volume render, and cap the feature share.
2. P1, `nacelle64_hollow_skin_check.py:194`. The grazing exemption is backwards: a radial chord
   over-reads the wall, so a thin grazing cell is certainly thin. Gate on t·|cos| or on the normal
   thickness.
3. P1, `:197`. Any cover hit at any radius counts as "covered". Require hits that bracket the skin
   radius.
4. P1, `nacelle64_esc_outline.py:74`. A ray that misses the cover reads as unlimited room. A wrong
   frame, a cover inside the ray origin, or a louvre slot then passes at full width; the #23 envelopes
   depend on this.
5. P2, the same tool and `nacelle64_esc_housing.measure()` treat misses as inf. They need negative
   controls.
6. P2, `nacelle64_hollow_skin_check.py`. NaN cells silently pass; an internal boss reads as skin; only
   grid nodes are probed; the figure says "starboard" on a PORT render.
7. P2, `brief_od17_breach_fig.py`. Radial and not normal (C2-5); the bay exclusion covers all Y; NaN
   samples are dropped silently; no `is_watertight` assert.
8. P2, tests:
   - `test_nacelle_esc_service.py` fails collection from `tools/` (`from tools.` import);
   - the keep-out regression test does not load the real keep-outs;
   - `esc_f1_pivot_iter.py` and `nacelle64_hollow_skin_check.py` have no tests.
9. P3, `esc_f1_pivot_iter.py:169`. The shell mass is placed at the solid centroid.

Test run: 30 passed (outline, housing, cooptimize, hollow_profile). `test_nacelle_esc_service.py`
passes from the repo root only.

## UNVERIFIED added this sprint

- The X3 fill and the ESC B − pad as built; port-side channel paths. Pending S4.5 (Brief I "Still
  unverified").
- Whether the STL repair created the socket. Only the `_repaired` shell STL exists.
- The fuse-coordination eval surfaced Flight Engineer power-path concerns, none of them checked
  against datasheets yet. Check them and log them in the WBS:
  - main fuse F1 150 A against a hover draw of about 152–162 A;
  - the battery protector's 50 A and 150 A trips;
  - XT30, chokes and shunts;
  - FC disarm at 55 A.

## Budgets

- **Mass:** Brief I X3 adds about 0.002 lbm (0.9 g) per nacelle (ESTIMATE; upper bound 1.1 g). The
  ledger update waits for S4.5.
- **Clearances:**
  - ESC A rigid-panel margins are about −0.094 in (−2.4 mm) for power and −0.29 in (−7.3 mm) for
    logic, against the real covers. Issue #23 re-issue is pending.
  - X3 departs at most 0.038 in (0.96 mm) from the OML.
- **Loss:** no change this sprint.

## Process notes

- `/sprint-close` is on SecureControllers `main` but not on the session branch. It was read from
  `origin/main`.
- markdownlint: the repo has no config and CI does not lint Markdown. The default 80-column MD013
  flags older lines in `docs/THEME_N_DECISION_BRIEFS.md`, so the linter version is not pinned.
- Not done this sprint: the S2 agent items (CFD-BLOCKAGE relaunch, JUNC-RETEST, WIRE-TWIST with
  copper.org data, FALLBACK-CLR); grading the skill evals and building the review viewer.

## Next sprint: first read

1. This handoff, then Brief I ("Bottom line", "Still unverified", "If chosen").
2. `docs/plans/2026-11-07-001-feat-rev-u-completion-execution-plan.md`, sections S4 and S5.
3. `airframe/wings-nacelles/WBS.md`: NAC-64-OD17-BREACH, NAC-64-ESC-BAYS, NAC-64-ESC-OUTLINE.
4. Files: `airframe/openscad/nacelles/nacelle_pod_64mm_tandem.scad` (`smooth_boss_fill()`, the place
   for `smooth_socket_fill()`), `tools/brief_od17_breach_fig.py`, `tools/nacelle64_hollow_skin_check.py`.

Resume with `/ce-handoff resume docs/handoffs/2026-11-23-S4-esc-bays-and-od17-breach-brief.md`.
