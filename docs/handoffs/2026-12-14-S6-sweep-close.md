---
artifact_contract: "ce-handoff/v1"
created_at: "2026-12-14T16:30:00Z"
title: "Theme N S6 close 2: Briefs O/P built, open-item sweep worked, 0.9 tandem factor; all findings to the child session"
summary: "Briefs O and P decided and built. Theme N open-item sweep: group B closed by reference, group A worked (tools, analyses, XFOIL, intake CFD at 23.24 N). Owner set a 0.9 tandem thrust factor: hover T/W 1.265. S6 exit stays open. Every open finding is turned over to the child session (session_0174NeiBAqautAL7jABX1rAy)."
keywords: ["theme-n", "s6", "sweep", "brief-o", "brief-p", "tandem-factor", "xfoil", "sprint-close", "handover"]
cwd: "/home/user/Serenity-UAV"
resume_focus: "Child session: the open-findings list below, starting with the CI lint failures in its files, the wing-tip fairing for I-A + R-E, and the flight-envelope regeneration"
repository: "Stab-Rabbit-coding/Serenity-UAV"
repo_root_sha: "1d720f1"
branch: "Theme-N-S2-S6"
---

## What changed (PR #326, since the 2026-12-13 S6 close)

- **Brief O (owner 2026-12-14):** SPAR-02 and SPAR-25-6 closed against D5; SPAR-20-ALLOW carries
    the named-tube plus ASTM D7264 path.
- **Brief P (owner 2026-12-14), built:**
    - P1: 0.25 in·lbf with blue threadlocker, in build-guide step 2B-1.
    - P2: radial slots in the bronze dowel holes.
    - P3: slip-fit ring dowel bores.
- **Open-item sweep** (`docs/THEME_N_OPEN_ITEMS_SWEEP_2026-12-14.md`, status section at the end):
    - Group B: 26 items closed by reference.
    - Group A closed:
        - burndown by identity;
        - assembly dead code;
        - linkage virtual work;
        - LG clearance tool on the 64 mm roll-up;
        - rigid-panel `ring_width_fit`;
        - one fairing section module;
        - SPAR-20-9;
        - EDF-2300KV;
        - pod window allowance;
        - EDF-DATA-01;
        - seal-flap step.
- **Thrust:** owner 0.9 tandem factor, in `auw_ledger.py`, `flight_limits.json`, the envelope
    tool and the manual sync. A double derate in the envelope tool was found in review and removed.
- **Analyses:**
    - XFOIL section polars (`docs/WING_SECTION_XFOIL_2026-12-14.md`);
    - intake CFD re-run at 23.24 N (lip unchanged);
    - voxel thin-wall screen (`tools/nacelle64_voxel_walls.py`).

**Exit gate (S6): not met.** It waits on SPAR-20-ALLOW (procurement) and SPAR-20-AERO (owner:
does XFOIL meet O-3, or is a RANS run owed; then a 3-D build-up).

## Budgets (ledger at close)

| Case | AUW | T/W (0.9 tandem) |
| --- | --- | --- |
| hover_twin_2200 | 14.87 lbm (6,743.9 g) | 1.265 |
| hover_4000 | 14.83 lbm (6,725.9 g) | 1.269 |
| cargo_2800_payload | 15.11 lbm (6,853.7 g) | 1.245 |
| heaviest_4000_payload | 15.33 lbm (6,952.7 g) | 1.227 (floor 1.2) |

- Nacelle: 2.220 lbm (1,007.0 g); pivot residual +0.052 mm.
- Thrust: 18.81 lbf (8,532 gf).
- 6 V servo rail, all-stall: 6.24 A, against the BEC's 5 A continuous and 7 A for ≤ 100 ms.
- Hover nozzle clearance on the 3.0 in gear: +0.08 in (+2.02 mm) over the reserve at 5°.

## Sprint-close steps

1. **Doc review:** coherence and feasibility reviewers ran; 12 fixes applied.
2. **Learnings refresh:** 3 scanned; the burndown learning updated, 2 kept.
3. **Code review:** correctness and testing reviewers ran, reduced roster with no cross-model pass;
      all 5 fixable findings fixed.
4. **Learning:**
      `docs/solutions/logic-errors/move-a-derate-to-the-source-then-delete-every-downstream-copy.md`.
5. **This handoff.**
6. **Commit, push, update PR #326.**

Gates:
- markdownlint passes on the new docs.
- doc wording passes.
- flake8 is clean on my files.
- pytest: the burndown and ESC tests pass; the only known failure is
    `test_gear_tool_regression_at_13_lbm`, which predates this sprint.
- `auw_ledger --check`, the manual sync check and BOM mesh sync pass.
- **Standoff audit:** WP_DOWEL_SLOT (0.25 mm) is based on the thermal mismatch, labelled
    ESTIMATE. WP_DOWEL_PRESS (+0.05 mm) is based on running clearance.
- markdownlint version: the repo config is used, and CI's super-linter pins its own version.

## Open findings, all turned over to the child session

**CI red, in its files:**
- `tools/gen_build_guide_cards.py:594` E501;
- `tools/trunnion_interface_brief.py` mypy errors at lines 116, 131 and 214.

**Already in its hands:**
- the wing-tip fairing for I-A + R-E;
- NAC-64-NOZ-TABBOSS (1,650-1,780 mm³ on F1);
- the spring tab (sizing numbers sent);
- BALLSTUD-M3: BOM quantity 4, but the ledger excludes it;
- the flight-envelope regeneration (manual T/W 1.35, against 1.265 in the ledger;
    `POWER_DISTRIBUTION.md` §8.3 still says 1.61).

**From the sweep, now its work:**
- **Pod geometry:**
    - voxel thin walls: ESC A logic window 0.45 mm; nav channel at Z 113, 0.4-1.0 mm; ESC B power
        edge 0.40-0.60 mm (WBS 2884);
    - NAC-64-ESC-COVER-RENDER: the offset skin grid self-touches;
    - NAC-64-SPECK;
    - two non-manifold pod edges.
- **Design work:**
    - PETAL-FUSE;
    - F1 walls against the SLS study;
    - ASM-04 remainder: bearings, leads, hull at tilt;
    - NAC-64-NAV-CROSS.
- **Compute:**
    - ESC bay airflow CFD (WBS 1776);
    - cruise spillage CFD (NAC-64-LIP-02);
    - nozzle canon check (CANON-01.c, owner visual).
- **Electrical:**
    - F_NOZ fuse part (1 A slow-blow, ESTIMATE);
    - servo stall timeout on the SG90s;
    - F_NOZ pair wire choice and pod-side exit (it fits the spar's 5.7 mm centre void).
- **Not runnable here:** CENSUS-01 needs FreeCAD, which this container's package sources don't
    carry.
- **Test gaps from step 3:**
    - virtual-work ear force in `nozzle_servo_linkage_64.py`;
    - ledger TANDEM_FACTOR into `thrust_gf`;
    - the burndown `closed+` column format.
- **Doc review, for the owner:**
    - O-3: does XFOIL meet it, or is a RANS run owed;
    - the XFOIL CLmax is at cruise Re only; add a stall-speed Re run;
    - XFOIL blunt-trailing-edge limits.

**Owner decisions pending:**
- O-3 above;
- in-spar twist length and wing-side exit route (WBS 3824);
- louvre FOD (1762);
- OD-17 breach (2892);
- bay-B shroud (3016);
- fasteners held at M3 (3204);
- servo hold, x1.04 on the CFD load.

**Physical or outside parties:**
- group C (bench tests, coupons, thrust stand for the tandem factor);
- group D (Open-Secure-ESC #23, 3D Systems).

## UNVERIFIED and assumed items added this sprint

- Tandem factor 0.9, ASSUMED (NAC-64-TANDEM-FACTOR).
- Brief P torque on a tensile stand-in, ASSUMED (NAC-64-NOZ-WEARPLATE).
- Threadlocker effect on PA CF, UNVERIFIED (build-guide 2B-1).
- PA CF CTE, UNVERIFIED (Brief P).
- S1223 reference CLmax, UNVERIFIED (XFOIL doc).
- Seal-step drag coefficient 0.2, ASSUMED (WBS 903 closure).
- F_NOZ fuse 1 A, ESTIMATE (NAC-64-SERVO-RAIL).
- Pod load factor n 5.7, ASSUMED (window allowance closure).

## Next sprint's first read

- `docs/THEME_N_OPEN_ITEMS_SWEEP_2026-12-14.md` (status section).
- This handoff's open-findings list.
- `docs/TRUNNION_POD_INTERFACE_BRIEF.md`.
- `airframe/wings-nacelles/WBS.md`: NAC-64-TANDEM-FACTOR, SPAR-20-AERO and NAC-64-TRUN-AXIAL.
