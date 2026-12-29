---
artifact_contract: "ce-handoff/v1"
created_at: "2026-12-28T22:00:00Z"
title: "Theme H close-out for S9, with S7, S8 and the S6 leftovers"
summary: "S8 stays closed. S7 closed once the owner reworded its exit. S9 is open: camera, GPS and balance work, then the hull recut and tests. S6 is open only on three tests of the chosen spar tube. The tilt controller and wing gateway boards moved to Theme A. Found: the aft computers are weighed in the wrong place, and the hover balance fails when that is corrected."
keywords: ["theme-h", "s9", "s7", "s8", "s6", "sprint-close", "winch", "spar-tube", "hover-trim", "theme-a"]
cwd: "/home/user/Serenity-UAV"
resume_focus: "NODE-STATION-LEDGER first: correct the weight position and restore the hover balance in one change"
repository: "Stab-Rabbit-coding/Serenity-UAV"
repo_root_sha: "109eb83c"
branch: "claude/project-thread-udb0de"
supersedes: []
---

## Result by sprint

| Sprint | State | What keeps it open |
| --- | --- | --- |
| S6 wings and spar | Open, tests only | Bend, clamp squeeze and feed heating tests on the received tube (SPAR-20-ALLOW). The tube itself is chosen: Easy Composites CFT-WF-20-18-1, 0.787 x 0.709 in (20 x 18 mm) [REF-MAT-022] |
| S7 winch | Closed 2026-12-28, after the owner reworded the exit | Nothing; WINCH-CLUTCH-TEST before slung flight |
| S8 cargo doors | Closed 2026-12-26, re-checked | Nothing |
| S9 Bay A and cargo bay | Open | See "Open findings" |

The landing gear is on hold until Theme G, and Theme G waits for Themes H, A and C (owner, 2026-12-28).

## What changed

- **Spar tube:** the selection is recorded as decided in the plan and WBS. Three documents still used the old 0.642 in
  (16.3 mm) bore: `docs/flight_envelope.md`, `docs/TILT_SPAR_ANALYSIS.md` and `docs/FIRST_FLIGHT_READINESS.md`. The first also used
  217.6 ksi (1,500 MPa) for strength; its text now matches `tools/flight_envelope_endurance.py`.
- **Winch:** 13 old work items closed, each with its reason. Most described the servo and slip setting that the owner
  replaced in December.
- **S9:** BHD-09 and BHD-10 closed, because the parts they describe have moved and now fit.
- **Root `WBS.md`:** 28 lines still showed open for work already closed or replaced, now synced. Two spar lines reworded.
- **Theme A:** new item TILT-CTL-BOARD, and WING-GW completed with its remaining steps (`avionics/WBS.md`; plan S18). Theme G's
  hold note names both.
- **Tool fix:** `route_wing_gw.py` could write a part-routed board over the good one. It now stops.

## Exit gate evidence (2026-12-28)

| Check | Result |
| --- | --- |
| `assembly_integrity_check.py` | PASS |
| `winch_packaging_fit.py` | PASS |
| `cargo_duct_layout_fit.py` | PASS, provisional |
| `cargo_bay_mounts_check.py` | exit 0; each tilt bracket overlaps the gear by 0.001 in³ (17 mm³), listed OPEN (TILT-GEAR, waits on S12) |
| `cargo_layout_fit.py` | **FAIL**, 1 gap and 2 overlaps, all at the old node seats |
| `bay_a_way_out.py`, `pack_bay_way_in.py` | PASS |
| `check_bom_mesh_sync.py` | PASS; 4 rows not covered, none from the winch or the node saddle |
| `hover_trim_rcs.py` | PASS as stored, **FAIL when the ledger error below is corrected** |

## Open findings

1. **NODE-STATION-LEDGER.** River's boards, 3.46 oz (98 g), are weighed 0.58 in (14.7 mm) too far aft. Corrected in a
   trial, the hover balance margin goes from +0.0075 in (+0.19 mm) to -0.0008 in (-0.02 mm). Not applied, because it needs
   the balance fix in the same change. The option without added weight is to slide the packs about 0.1 in (2.3 mm) aft
   (ESTIMATE, fit not checked).
   **CORRECTED 2026-12-28:** closed. Two foam pack spacers, no tray change; margin +0.0056 in (+0.14 mm).
2. **CARGO-LAYOUT-TOOL.** Owner: name the two current tools in the S7 exit, or have the old tool rebuilt.
   **CORRECTED 2026-12-28:** the owner named the two current tools; both pass, so S7 is closed.
3. **Before the S9 exit:** OBS-CARGO needs maker drawings of the camera and laser; GPS-ANT needs its carrier board
   and ground plane; ENC-DAUGHTER needs its board (Theme A).
4. **Hull recut (S48):** cup screw holes, GPS seats, encoder slot, roof hatches, PACK-LOAD gates, HULL-JOIN-Y260 (build-blocking).
5. **Tests:** WINCH-CLUTCH-TEST before slung flight; 20D shaft thrust rating; hatch seals; antenna noise and coupons.
6. **Thrust:** the ledger gives T/W 0.91 in hover and 0.89 at the heaviest load against the 1.2 floor. Theme N owns it.
7. **`cargo_bulkhead_context.py`** stops with KeyError 'payload' (known before this sprint).
8. **One test fails, on main as well:** `test_gear_tool_regression_at_13_lbm` expects a 0.157 in (4.00 mm) spring wire and
   the gear tool gives 0.166 in (4.22 mm). The other 382 tests in `tools/tests` pass. Logged in LG-THEME-G.
9. Briefs H6 and H7 have not had their fresh-context review.

## Theme A hand-over: two boards

| Board | Files | Work record |
| --- | --- | --- |
| Nacelle tilt controller | Open-Secure-ESC `builds/6s/10A/BRUSHED_CAN_485_isolation/` | `avionics/WBS.md` TILT-CTL-BOARD; that repo's `WBS.md` §18 |
| Wing gateway WING-GW-1 | `avionics/kicad/Bus-Gateway/wing/` | `avionics/WBS.md` WING-GW; wing pocket in `airframe/wings-nacelles/WBS.md` |

Both are routed with no design rule errors. Neither has been reviewed by a qualified person, and nothing shall be ordered before
that review.

## Budgets

- Mass: 15.09 lbm (6,843 g) in hover, 15.55 lbm (7,052 g) heaviest. This close-out adds none.
- Clearances: no new clearance or keep-out was set. Standoff audit: nothing to list.
- Losses: not changed.
- Burndown: subsystem files 722 open before this close-out, 709 after; root 665 before, 638 after.

## Close-out steps

Lean tier (`docs/SPRINT_GOVERNANCE.md` §4), run in one context without separate reviewers, so nothing here counts as an independent review.

1. **Document review:** plan sections S6 to S9, S12 and S18. Fixed: OD-2 shown as undecided, and the S9 items list.
2. **Learnings refresh:** three read; one updated (single source of layout stations), two kept.
3. **Code review:** correctness and project standards on the branch's gateway scripts. One finding, fixed (above). The route was run again
   to a scratch file: every connection made, no conflicts.
4. **Learning:** `docs/solutions/workflow-issues/a-moved-part-leaves-its-old-seat-in-other-tools.md`.
5. **This handoff.**
6. **Commit, push, PR 388.**

- **Subsystems touched:** fuselage-mid, wings and tilt spar, avionics, landing gear (records only).
- **Search terms for dependents:** `N_AFT_`, `16.3`, `SPT5425LV`, `TC-BOARD`, `S48` with the gear, `1,578`. Matches left are
  dated history or studies.

## Unverified

- Bending strength of the spar tube: 43.5 ksi (300 MPa) is a stand-in (SPAR-20-ALLOW).
- Nose weights are ASSUMED (BAYA-FWD-08) and matter more than the balance margin.
- Pack shift of 0.1 in (2.3 mm): ESTIMATE.

## Next sprint first read

- `airframe/fuselage-mid/WBS.md`: NODE-STATION-LEDGER, CARGO-LAYOUT-TOOL, PACK-LOAD.
- `tools/auw_ledger.py` `NODE_ST`, and `tools/hover_trim_rcs.py` `limits()`.
- Plan §6, S7 and S9 current status.
- `avionics/WBS.md`: TILT-CTL-BOARD and WING-GW.

**Usage:** lean tier; Claude Opus 5.6; one session for this close-out. Token count not available here.
