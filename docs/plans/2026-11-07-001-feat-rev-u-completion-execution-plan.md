---
title: Rev U Completion — Measurable Execution Path, Roadmap and Sprint Plan
date: 2026-11-07
type: feat
artifact_contract: ce-unified-plan/v1
artifact_readiness: plan
product_contract_source: owner request 2026-11-07
execution: mixed (agent sprints + owner decisions + physical build blocks)
---

# Rev U Completion — Measurable Execution Path, Roadmap and Sprint Plan

**Author:** Steve Griffing, PE(CSE), CISSP-ISSEP, CPP (owner, request) — plan drafted by Claude
(Anthropic, Claude Opus 5.5) under the author's direction, using the `project-overseer`,
`product-management:roadmap-update` and `product-management:sprint-planning` skills.
**License:** CC BY-SA 4.0 — see LICENSES/CC-BY-SA-4.0 (SPDX-License-Identifier: CC-BY-SA-4.0)

## Goal Capsule

**Objective.** Take Serenity from its current Rev U state to *complete*: every design item closed,
every part procured and built, and the flight phases flown. The open items in the WBS/TODO federation
are the work list. This plan puts them in order, groups them into sprints that each fit one
5-hour token-capped session, and gives each sprint numbers that say whether it finished.

**Units.** Inches first, millimetres in parentheses (`AGENTS.md` §5). Product designations such as "64 mm nacelle" and "50 mm" are names (the 2.52 in (64 mm) duct), not measurements, and are kept as the repo writes them.

**Mode.** Governed (`AGENTS.md` + the `WBS.md`/`TODO.md` federation, `docs/WBS_FEDERATION.md`). This
plan creates no second task list. Every item it names lives in an owning `WBS.md`. A sprint closes
items there first, then regenerates `TODO.md` with `tools/gen_todo_from_wbs.py`, as `AGENTS.md` §10
requires.

**Product authority.** Owner (Stab-Rabbit-coding). Sprint order is a recommendation. Each owner-decision
gate (§5) needs the owner's word, and nothing here closes one.

**Status of this plan.** **Approved by the owner 2026-11-08.** **Theme C (tail EDF cooling, S42–S54) added 2026-11-16 on the owner's direction.** S0 and S1 are closed. **OD-17 decided 2026-11-11** (option D, rounded end plate with fillets, 22.8° taper kept); **S2 implements it**; the 2026-11-11 handoff (`docs/plans/2026-11-11-001-sprint-2-handoff.md`) is superseded, and the S2 status lines below are the current source.

## 1. Definition of "complete"

"Complete" is a ladder of five levels, L1–L5 (not to be confused with the first-flight owner decisions D1–D5 in `docs/plans/2026-09-15-001-first-flight-readiness-plan.md`). Each level has a test you can run or a flight you can log.

| Level | Name | Done when (measurable) |
|---|---|---|
| **L1** | Design-complete | Agent-executable items in every subsystem `TODO.md` = 0. All CI jobs green. `pytest tools/tests` 0 failed. Every BOM row priced and mesh-synced (`check_bom_mesh_sync.py`: 0 drift, NOT COVERED = tooling only). Every PCB has DRC 0, ERC 0, Gerbers. |
| **L2** | Build-complete | Phases 0–4 in `graphical-build-guide/TODO.md` all checked from the physical build (photos/measurements recorded in the WBS). |
| **L3** | First flight | Phase 5 "Minimum Viable Flyer" in `graphical-build-guide/flight-phases/TODO.md` all checked, and every hard blocker in `docs/FIRST_FLIGHT_READINESS.md` §1 closed. |
| **L4** | Full system | Phases 6–8 checked (8-node architecture + ToF OA, cargo system, finishing). |
| **L5** | Envelope + autonomy | Phases 9–10 checked; Operator's Manual filled from flight data (OM-5). |

**Explicitly out of scope ("Won't" for Rev U):** the Phase 11 aft EDF items (`deferred/TODO.md`,
43 items) that TEDF-01 does not bring into the first build. On 2026-11-16 the tail EDF, its speed
controller and the RCS moved into the first build (Theme C, S42–S54); the items left in `deferred/`
are reported, not burned down.

## 2. Baseline (measured 2026-11-07, commit after 92dbfb45)

`python3 tools/wbs_burndown.py --json docs/plans/2026-11-07-001-burndown-baseline.json`

| File | Open | Mostly |
|---|---:|---|
| `airframe/TODO.md` | 10 | design (A) |
| `airframe/fuselage-joints/TODO.md` | 12 | design (A), 1 procurement |
| `airframe/fuselage-mid/TODO.md` | 80 | design (A), bench (P) for the winch |
| `airframe/landing-gear/TODO.md` | 21 | design (A) + coupon/drop tests (P) |
| `airframe/wings-nacelles/TODO.md` | 32 | design (A) + bench (P) |
| `avionics/TODO.md` | 85 | PCB layout (A), owner RF choices (O) |
| `avionics/emi-hardening/TODO.md` | 26 | specs + SCAD (A), bench (P) |
| `avionics/firmware/TODO.md` | 20 | code (A), bench (P) |
| `avionics/kicad/Observer/observer/TODO.md` | 34 | PCB + firmware (A), bench (P) |
| `avionics/rev-s1/TODO.md` | 3 | PCB (A) |
| `docs/TODO.md` | 31 | docs (A), compliance actions (O/P) |
| `gcs/TODO.md` | 35 | code + specs (A), procurement/tests (P) |
| `graphical-build-guide/TODO.md` | 141 | 56 SVG/sequence items (A), 85 build steps (P) |
| `graphical-build-guide/flight-phases/TODO.md` | 139 | flight tests (P) |
| `deferred/TODO.md` | 43 | out of scope |
| **Total (subsystem files)** | **712** open, 556 closed (any depth; baseline at a7bdbc95) | root `WBS.md` (658 open) indexes many of these and also owns project-wide items (§0.x, §5, §6); reported on its own row |

Other baselines that sprints are measured against:

| Measure | Baseline | Command |
|---|---|---|
| Unit tests | 101 passed, **3 failed** (`test_nacelle_esc_service` ×2, `test_tail_strike_requirement::test_gear_tool_regression_at_13_lbm`; pre-existing) | `python3 -m pytest tools/tests -q` (≈ 2.5 min) |
| CI | no failed check suite on 92dbfb45 (PR #281) | GitHub Actions `ci.yml` |
| BOM printed rows with no mesh | 11 (winch ×6, node saddle, Hall hub, void formers, neck intake frame, 64 mm ESC covers) | `python3 tools/check_bom_mesh_sync.py` |
| 64 mm nacelle required parts unpublished | 4 (ESC covers) | `python3 tools/check_nacelle_deps.py` |
| Nacelle assembly clashes | spigot 0.095 in³ (1,562 mm³), **0 after OD-1**; pinion sweep **0** (a first 0.137 in³ (2,237 mm³) reading was a sign error, retracted); cable route none | `tools/nacelle64_assembly_check.py` |
| Pivot residual | +0.372 in (+9.45 mm) after OD-1; +0.356 in (+9.04 mm) after NAC-64-ASM-03 (2026-11-08); not converged | `tools/nacelle_mass_cg_64.py` |
| Winch packaging | FAIL (no placement clears hull + layout) | `tools/winch_packaging_fit.py` |
| Cargo layout | FAIL, stale tool (old shell) | `tools/cargo_layout_fit.py` |

**Work classes.** Every item is one of: **A** agent-executable (CAD, PCB, code, docs, analysis);
**O** owner decision; **P** physical (procure, print, build, bench, flight), which the owner does and
the agent prepares and records. Each sprint's scope is A items only. O items are gates in front of
sprints. P items are grouped into build blocks (§7), and each block has an agent record sprint after it.

## 3. Roadmap (Now / Next / Later)

| Horizon | Theme | Outcome | Status |
|---|---|---|---|
| **Now** | S0 Record + plan | Findings recorded, plan and burndown in place | **Done** this session |
| **Now** | N — Nacelle mechanical close | Assembly clashes 0, cable route found, pivot converged, pods re-baked | Unblocked: OD-1 (2026-11-07), OD-3 (2026-11-12, 70 A) and OD-4 (2026-11-12) decided |
| **Next** | H — Hull and cargo close | Winch built to an owner-chosen layout; doors, latches, Bay A, mid/rear bays | S7 and S8 closed; S9 done but for hull cuts (S48) that wait on gate G1 (its avionics fits are held for Theme A, §6); S10 and S11 follow |
| **Next** | A — Avionics fab-ready | Pilot, TACCO, Commo, FE, gateway, Observer: DRC 0, ERC 0, Gerbers | OD-6, OD-11, OD-12 |
| **Later** | G — Landing gear close | LG design items closed, gear re-massed for the measured aircraft | **On hold (owner, 2026-12-28)** until Themes H, A and C are complete; then OD-5, OD-7 |
| **Later** | F — Firmware | Phase-5 firmware set, then security buses, then autonomy | depends on A |
| **Later** | D — Docs, BOM, compliance | Every row priced, standards verified, Operator's Manual v1.0 | OD-13, OD-14 |
| **Later** | B — Build guide | Rev U build guide and SVG cards regenerated, stale Phase 0–4 steps reconciled | depends on N, H, G |
| **Later** | P — Physical blocks | L2 → L5 | owner |

## 4. Sprint mechanics

**Size.** A sprint is planned against one session under the 5-hour token cap, but it may run over
several (Theme N's ran over 2 to 4; `docs/THEME_N_LESSONS_LEARNED_2026-12-15.md` §4). Capacity is
counted in points of about 30 minutes of agent work: 10 points per session. Plan **7 points** of
scope, keep 1.5 for the close-out ritual and 1.5 for overrun (70 % loading, per the sprint-planning
skill). Heavy steps have known costs: an OpenSCAD pod render ≈ 11 min of CPU (start it at session
start and keep the turn open while it runs); the full pytest suite ≈ 2.5 min; a CI round trip ≈ 6 min.

**Weekly window (owner, 2026-12-15).** Agent work happens from Saturday, when the weekly token
allowance resets, until it runs out, usually Monday. Plan each week's sprints to fit that window,
put heavy runs and owner-decision briefs early in it so the owner can decide before Monday, and
close out (at least the lean tier) before the allowance runs out. A sprint still open at the end
of the window is closed early with honest carry-over (rule 3) and resumes the next Saturday from
its handoff's first-read list.

**Rules.**
1. One sprint goal, one sentence. If an owner decision it needs is not in, the sprint does not start;
   take the next ready sprint instead.
2. Scope is item IDs from an owning `WBS.md`. A sprint closes items there with full notes, then runs
   `gen_todo_from_wbs.py`.
3. Carry-over is honest: an unfinished item stays open with a dated note saying what is left.
4. Branch per `AGENTS.md`/session rules; never push to `main`. One PR per work item or owner
   decision; merge on green (`docs/solutions/workflow-issues/keep-prs-small-one-pr-per-work-item.md`).
5. When a sprint passes its most-likely estimate, record a one-line re-plan under its current
   status instead of silently continuing.
6. Each sprint section keeps one `**Current status (YYYY-MM-DD): ...**` bullet; older status text
   moves under `**History**` (`tools/check_plan_status.py`, hook and CI;
   `docs/SPRINT_GOVERNANCE.md`).
7. A sprint that hits an owner gate after it starts closes early with honest carry-over and the
   decision brief; the next ready sprint starts instead of holding this one open.
8. A theme closes through the `theme-close` skill (SecureControllers `.claude/skills/theme-close/`)
   after its last sprint's `sprint-close`: exit gates, burndown, full check suite, specification
   roll-up, README refresh, lessons-learned recap, reviews, plan status and one handoff
   (`docs/SPRINT_GOVERNANCE.md` §8; owner, 2026-12-15).

**Close-out ritual (every sprint, in this order).** Run the `sprint-close` skill (SecureControllers
`.claude/skills/sprint-close/`), which calls the `ce-*` skills in the order below. Its **lean tier**
(inline steps at their narrowest scope, mechanical steps on a Sonnet or Haiku subagent) is the
default inside the weekly window; its **full tier** runs at theme close and before a merge that
closes a theme. The handoff records the tier, the model or models used and the session count. The
rules live in `docs/SPRINT_GOVERNANCE.md`.

| Step | Skill | Measurable output |
|---|---|---|
| 1 | `/ce-doc-review` (plan always in the set) | `gen_todo_from_wbs.py --check`, `check_plan_status.py`, `precommit_index.py --check`, `sync_operators_manual.py --check` exit 0; findings fixed or logged |
| 2 | `/ce-compound-refresh` (scoped) | stale learnings in the touched area refreshed, or "none" |
| 3 | `/ce-code-review` on the sprint diff | findings fixed or answered; flake8 (100 col) + mypy clean on changed tools |
| 4 | `/ce-compound` | ≥ 1 solution doc, or a one-line note in the PR saying why none |
| 5 | `/ce-handoff` | handoff with `supersedes:`, a first-read list and a usage line |
| 6 | `/ce-commit-push-pr` | one PR per work item; CI green on the head commit |
| 7 | burndown | `python3 tools/wbs_burndown.py --baseline docs/plans/2026-11-07-001-burndown-baseline.json`: `closed+` (subsystem total) rises by at least the sprint's target; new findings recorded in the sprint raise `d_open` and are listed in the PR, never held back |

## 5. Owner-decision queue (gates)

Every decision below is put to the owner as an **Owner Decision Brief** (`docs/DOC_TEMPLATES.md`): statics and
dynamics, function, structural integrity, mechanism and component interactions, weight and balance, and canonical
shape, each with a picture and vectors where loads or motion are involved (owner direction 2026-11-08).

| ID | Decision | Item | Needed before |
|---|---|---|---|
| OD-1 | Nozzle spigot vs cartridge: shorten cartridge 0.12 in (3 mm) or drop the spigot — **DECIDED 2026-11-07: option A; implemented, NAC-64-ASM-01 closed** | NAC-64-ASM-01 | S1 |
| OD-2 | Winch layout: (a) aft/low spool + bridle, (b) right-angle/belt servo, (c) move tilt hardware, (d) two spools — **narrowed 2026-11-16: floor winch at its present station, fairlead under the tilt pivot (Theme C)** — **DECIDED 2026-12-19 (owner, Brief H1-B): winch on the belly panel** | WINCH-PKG-01 | S7 |
| OD-3 | ESC part and rating (70 A vs 80 A) — **decided 2026-11-12: 70 A Open-Secure-ESC** | NAC-64-ESC-80A, NAC-64-ESC70-QUAL | S4 |
| OD-4 | Release the NAC-64-REBAKE hold — **RELEASED by the owner 2026-11-12** | NAC-64-REBAKE | S3 |
| OD-5 | Hover ground-clearance margin / mandatory gear height | LG-HOVER-01 | S12 |
| OD-6 | Bay A forward thermal tier — **overtaken 2026-11-16: the tail EDF supplies the airflow (Theme C); the sustained transmit limit is re-stated from S51** | BAYA-FWD-T1 | S21 |
| OD-7 | Nozzle strike during a full ductile-fuse arrest | LG-28 | S12 |
| OD-8 | Nozzle-servo gateway variant (with D-SV-1/D-SV-2 of the nozzle-servo plan, indexed as S5.0–S5.6) | D-NZ-1 | S5 |
| OD-9 | Wing SPAR-25-5 decision (§1.1.3.1) — **closed 2026-11-21 (owner): superseded by the servo nozzle drive; nozzle servo = KST CM07** | SPAR-25-5 | S6 |
| OD-10 | Commo RF: 1553 coupling, 49 MHz channel list, re-baselined RF current, antenna-shell bond | avionics "Owner:" items | S16 |
| OD-11 | TPM path: SLB9672 vs OPTIGA Trust M on gateway + FE | avionics §1.9.2 | S18 |
| OD-12 | 2026-10-18 branch reconciliation | avionics "Reconcile 2026-10-18" | S21 |
| OD-13 | SLS vendor + quotes; source for part prices — **SUPERSEDED 2026-12-19 by OD-26 (FDM)** | BOM, §6.5 | S27 |
| OD-14 | PE review of the Operator's Manual v0.1 | docs §0.10.3 | S28 |
| OD-15 | Winch shed threshold vs maneuver envelope — **DECIDED 2026-12-20 (owner): keep the 8.0 N (1.80 lbf) shed point; slung-load flight limited to 2.5 g** (8 oz payload sheds at 3.6 g) | fuselage-mid ★ | S7 |
| OD-18 | NoNFO-Pilot-PB2 bus architecture — **DECIDED 2026-11-14: B+** | avionics §1.11 NFP-OD18 | S34 |
| OD-19 | PACE re-balance from node capability and loading (owner direction 2026-11-14) — **DECIDED 2026-11-14: option B** (`docs/PACE_REBALANCE_BRIEF.md`) | avionics §1.11 NFP-OD19 | S34 |
| OD-20 | USB Wi-Fi module part (TACCO and NoNFO-Pilot-PB2) — **DECIDED 2026-11-14: Ezurio Sterling-LWB5+ solder-down, USB mode** | avionics §1.11 NFP-OD20 | S35 |
| OD-21 | Mass floor for the merged stern board — **DECIDED 2026-11-14: no floor; minimise, BBE-Black outline kept** | avionics §1.11 NFP-OD21 | S34 |
| OD-22 | AX88772E is 0 to 70 C only — **CLOSED 2026-11-17: no temperature specification applies (owner); part stays** | avionics §1.11 NFP-OD22 | — |
| OD-23 | Logging medium — **DECIDED 2026-11-17: microSD on the USB hub (USB2641i card reader)** | avionics §1.11 NFP-OD23 | S36 |
| OD-17 | WA-R10 power crossing: A clock-spring / B enclosed loop / C slip ring / D joint 0.91 in (23 mm) outboard — brief `docs/NACELLE_64MM_POWER_CROSSING_BRIEF.md` — **DECIDED 2026-11-11: D + aft fairing + rounded end plate with fillets; 22.8° taper kept** | WA-R10 | S2 |
| OD-22 | Tail EDF cooling gate G1: aft CG window; RCS exhaust outlines, scoop and passage shapes, 50° ventral spacing and 25° cant; RCS valve concept; drive arrangement; louvre form and the minimum R27 pressure margin; GNSS antenna placement; thrust monitor sensor, pitch-excursion limit and trim authority bound; command node (NFP-TEDF-2) and the PACE assignment of the two added roles; minimum credited hover height; response to a tail EDF, RCS or intake-blockage fault and the GW-RCS failsafe state; payload-release servo; headline ledger configuration; Cargo Observer subject; hover endurance estimate — brief `docs/FUSELAGE_COOLING_LAYOUT_BRIEF.md` | TEDF-08 | S47 |
| OD-23 | Tail EDF cooling gate G2: hover CG outside the OD-22 window on mesh-derived masses | TEDF-14 | S53 |
| OD-24 | OD-17 follow-on: wires exit check, fairing CFD hold, unbound wires, fairing skin — **DECIDED 2026-11-11** (renumbered 2026-11-16 from a colliding "OD-18"; brief `docs/NACELLE_64MM_POWER_CROSSING_BRIEF.md`) | WA-R10, OD17-FAIR-CFD, NAC-64-WIRE-QUAL | S2 |
| OD-25 | SLS minimum-wall rule — **DECIDED 2026-11-11: option A; SUPERSEDED 2026-12-19 by OD-26 (FDM wall rule, FDM-U2)** (renumbered 2026-11-16 from a colliding "OD-19"; `docs/SLS_MIN_WALL_THICKNESS.md`, `AGENTS.md` §7) | airframe OD-25 | S2 |
| OD-26 | Print process for flight articles — **DECIDED 2026-12-19 (owner, issue #335): FDM, not SLS** (CFD-USA advice on SLS cost; root `WBS.md` §0.16, `AGENTS.md` §7, plan `docs/plans/2026-12-19-001-feat-fdm-reversion-plan.md`) | root §0.16 | FDM-U1 |
| OD-27 | FDM printer envelope (owner 2026-12-19: makerspace handles at least 14 × 14 × 13 in, possibly larger; owner confirming; no part is split until then) and flight FDM material — **material DECIDED 2026-12-19 (owner): PA12-CF filament, 20 % carbon fiber** | root §0.16 | FDM-U1 |
| OD-16 | First-flight decisions D1–D4 and D6 (scope, nozzle datum, 3.0 in gear, hover T/W floor, XO board area; D5 decided) — D2 overlaps OD-9, D3 closes OD-5 | `docs/plans/2026-09-15-001-first-flight-readiness-plan.md` | S3 (D4 sets the T/W target), P4 |

## 6. Agent sprints

Notation: **Est.** = sessions, optimistic / most likely / pessimistic. **Exit** = what has to measure
true at close-out. **−n** = minimum number of items closed in the sprint (`closed+` in `wbs_burndown.py`; closures, not the net open count, so recording new findings never fails a sprint). Theme D items owned by the root `WBS.md` count on its row.

### S0 — Record findings and plan (this session) — DONE 2026-11-07
- Recorded NAC-64-ASM-01..04, the WA-R10 correction, WINCH-PKG-01 in the owning WBS files; the Rev U
  checkpoint (`docs/WBS.md` §6.5) records the assembly check.
- This plan, `tools/wbs_burndown.py` + baseline snapshot, the close-out ritual run once.
- Exit: `gen_todo --check` 0; indexes in sync; CI green.

### Theme N — Nacelle mechanical close (`airframe/wings-nacelles/WBS.md`)

**Reopened 2026-12-27 (owner): tandem fan thrust, PARKED.** CFD gives a hover T/W of 0.91 with payload, so the rotor,
stator and nozzle work reopens this theme. It is held here and is not part of Theme H. Item NAC-64-TANDEM-FACTOR
(`tilt-spar/WBS.md`); brief and owner limits: `docs/THEME_N_DECISION_BRIEFS.md` Brief H3.

**Added 2026-12-28 (owner): WING-GW-POCKET**, the encoder gateway's place and pocket in each wing
(`airframe/wings-nacelles/WBS.md`). The board is Theme A, S18.

**S1 — Clear the assembly clashes.** Goal: the 64 mm nacelle assembles and tilts with zero interference on
both pod renders. Scope after the 2026-11-07 corrections: NAC-64-ASM-01 (spigot/cartridge, **done**, OD-1);
NAC-64-ASM-02 (pinion sweep, **retracted**: a sign error in the first check, the pod relief is sufficient);
NAC-64-ASM-03 (bay floor, stud insert spec, pocket mouth) moved to S2 because the route ends at that pocket and the insert depth is a BOM-affecting choice (WBS has the arithmetic; the 0.157 in (4.0 mm) insert first proposed fails the 0.079 in (2.0 mm) minimum wall, 0.138 in (3.5 mm) passes).
- Exit: `nacelle64_assembly_check.py` on both renders: static overlaps only rib contact (≤ 0.0009 in³
  (15 mm³)), `pinion_pocket_mm3` = 0 — **met 2026-11-07**; `check_nacelle_deps.py` PASS. S1 closed with
  −2 (ASM-01 and the retracted ASM-02).

**S2 — Draw the 4 × 10 AWG route (WA-R10).** Goal: the bundle has a drawn, clearance-proven path from the spar
bore to the disconnect bay. (The bay itself, NAC-64-ASM-03, was closed 2026-11-08: floor, 0.138 in (3.5 mm)
inserts, open mouth.)
- Open an exit from the bore mouth (trunnion/collar side port or a spar-tip exit slot), route to the
  bay, set harness lengths; SPAR-20-WIREOD (record the measured or datasheet wire OD, cite it).
- Exit (amended by the owner, OD-24 item 1): `--stage wires` passes on both sides (was `--stage cable` at r 0.32 in (8.14 mm)); routed length recorded;
  centreline bend radius ≥ 3 × wire OD (the repo's NASA-STD-8739.4A citation; verify the clause, per
  `REFERENCES.md`) at every bend. Both WA-R10 entries closed. −3.
- Est. 1 / 2 / 3.
- **Current status (2027-01-02): CLOSED with carry-over.** Every exit criterion is met: WA-R10 closed
  (both entries), the routed length is recorded (NAC-64-WIRE-TWIST, 126.2 mm per wire in the spar), and
  `--stage wires` passed on both pods at PIVOT_Z 104.25 (PR 356, 2026-12-27: NAV OK, LUNE OK); the channel
  bend is 0.65 in (16.5 mm) centreline against 3 x 0.209 in OD = 0.626 in (15.9 mm).
  NAC-64-OD17-BREACH is closed (aae0b11; min skin 0.064 in after PR 356). Carried to the physical build
  block, because each needs the bench rig (rule 7): NAC-64-WIRE-QUAL (owner bench test),
  NAC-64-WIRE-TWIST's fatigue-life box, and OD17-FALLBACK-CLR, which is acted on only if WIRE-QUAL
  fails. The nacelle thrust work that reopened Theme N on 2026-12-27 has not changed the feed route;
  a stator or nozzle change there would re-run `--stage wires`.
- **History** (newest first):
    - **Status 2026-12-15:** Route built and WA-R10 closed
      2026-11-11; `--stage wires` PASS on both pods in the 2026-12-12 closeout checks (S6 below).
      OD17-JUNC-RETEST and OD17-CFD-BLOCKAGE are closed. Still open in the nacelle WBS:
      OD17-FALLBACK-CLR, NAC-64-WIRE-TWIST and NAC-64-OD17-BREACH (agent; the breach box stays open
      although Brief I X3 was built at S4.5), and NAC-64-WIRE-QUAL (owner bench test). Last handoff
      on S2: `docs/handoffs/2026-11-23-S4-esc-bays-and-od17-breach-brief.md`.
    - **Status 2026-11-23 (S2 audit before Theme N close-out):** OD17-FAIR-BORE closed 2026-11-21 (owner,
      brief C option C1); OD17-FAIR-WALL closed by reference; root mirror of SPAR-20-WIREOD synced. Still
      open in S2: OD17-FALLBACK-CLR, NAC-64-WIRE-TWIST, OD17-JUNC-RETEST, OD17-CFD-BLOCKAGE (agent, after
      S4) and NAC-64-WIRE-QUAL (owner bench test). **New S2 defect:** NAC-64-OD17-BREACH (found 2026-11-22):
      the drawn route breaks through the inboard pod skin at Z 79-86 mm -- the S2 exit proved bend radius and
      duct clearance but never the skin. Owner decided 2026-11-28 (OD-17 amendment, Brief I): X3, fill the canonical-shell socket plus a continuous ESC B − pad; skin non-load-bearing; built at S4.5. `--stage wires` and `--stage bay` re-checked
      PASS on the G1 pod source; re-run after the pivot converges after S5 (owner 2026-11-28). Not S2: OD17-TOOLS-01 and WBS-BURNDOWN-01
      (excluded by the handoff); the 2026-11-11 feed-wire decisions (FEED-THERM, DESIGN-AMPS, PHASE-TEST,
      FUSE-COORD, WIRE-10AWG-MASS) belong to the bench blocks and the power work.
    - **Status 2026-11-16:** route built and WA-R10 closed 2026-11-11; the exit was amended by the owner
      (OD-24 item 1) to the `--stage wires` check, since option D fans the four wires out
      after the bend. Open in S2: the 2026-11-16 brief review close-out (OD17-FAIR-BORE capped-bore run,
      OD17-FALLBACK-CLR, NAC-64-WIRE-TWIST, OD17-JUNC-RETEST, OD17-CFD-BLOCKAGE) and the owner bench test
      NAC-64-WIRE-QUAL. The 2026-11-11 handoff is superseded.

**S3 — Pivot, gates and re-bake.** Needs OD-4.
- NAC-64-PIVOT-RC, NAC-64-GEOM-05 (port the trunnion/ESC-bay/mass gates to the 64 mm wrapper),
  NAC-64-REBAKE (both pods watertight), LG-HOVER-01 recompute.
- Exit: pivot residual ≤ 0.04 in (1.0 mm); `check_datum_drift.py` PASS; published pods watertight
  and equal in volume to the source render (±0.1 %); `auw_ledger.py --check` PASS. −4.
- Est. 1 / 1 / 2.
- **Current status (2027-01-02): CLOSED.** All four named items are closed in the nacelle WBS
  (NAC-64-PIVOT-RC, NAC-64-GEOM-05, NAC-64-REBAKE, the S3 LG-HOVER-01 recompute of 2026-11-21).
  Exit re-run on `main` @ 5f333ac: `nacelle_mass_cg_64.py` residual −0.008 in (−0.20 mm), CONVERGED at
  PIVOT_Z 104.25; `check_datum_drift.py` PASS; `validate_stls.py` 198 of 198 watertight; published pods
  equal the source render in volume (+0.000 %, both sides); `auw_ledger.py --check` PASS. Carried
  elsewhere, not S3: the LG-HOVER-01 margin and the 3.0 in gear shortfall (LG-32, Theme G).

**S4 — ESC bays.** Needs OD-3.
- NAC-64-GEOM-02 (cooling ports), NAC-64-GEOM-03 (ESC covers from the scaled skin → 4 STLs),
  window structural allowance (section modulus with and without the windows), fix the two
  `test_nacelle_esc_service` failures.
- Exit: `check_nacelle_deps.py --strict-parts` PASS; BOM NOT COVERED −1 row; pytest failures 3 → 1. −3.
- Est. 1 / 1 / 2.
- **Current status (2027-01-02): CLOSED.** Exit re-run on `main` @ 5f333ac:
  `check_nacelle_deps.py --strict-parts` PASS (24 SCAD files); no nacelle row is left in BOM NOT COVERED
  (the four left are hull parts: PRINT-PACK-HATCH, PRINT-NECK-INTAKE-FRAME, PRINT-VOID-FORMER-CARGO,
  PRINT-BAY-A-HATCH-COVER); `test_nacelle_esc_service` 2 passed. NAC-64-GEOM-02, NAC-64-GEOM-03 and the
  window allowance were already closed.
- **History** (newest first):
    - **Status 2026-12-15:** NAC-64-GEOM-02 and
      NAC-64-GEOM-03 are closed in the nacelle WBS, the pod window allowance closed in the 2026-12-14
      sweep (`docs/handoffs/2026-12-14-S6-sweep-close.md`), and `check_nacelle_deps --strict-parts`
      passed in the 2026-12-12 closeout checks with 1 pytest failure
      (`test_gear_tool_regression_at_13_lbm`, landing gear, pre-existing). The BOM NOT COVERED row was
      not re-measured; record it at the next sprint close that touches S4.
    - **Status 2026-12-05 (S4):** ESC A's bay geometry waits on Brief J's servo station (K1 stack; the
      10 mm buffer was retired by the 2026-11-30 standoff audit). The S4.5 open findings in the 2026-11-28
      handoff still stand.
    - **Status 2026-11-28 (owner): pivot after S5.** H1 (Z 109.27 mm) assumes the F1 nozzle (S5,
      −5.8 mm). On the built pod with G1 ESC rows the tilting CG is 115.6 mm, which is about 109.8 mm
      with F1, in agreement with H1. So S4.5 builds Brief I X3 (done, eefc73a) and fixes the mass/CG
      ESC rows. The pivot is converged with `tools/nacelle_mass_cg_64.py` after S5, and every pod part
      is re-baked once.

**S5 — Nozzle servo drive implementation.** Needs OD-8.

- **Current status (2026-12-12): CLOSED.** All seven exit criteria verified (first History
  entry). Last S5 handoff: `docs/handoffs/2026-12-07-S5-f1-flip-esc-cap-brief-m.md`; S5 work after
  it is recorded in the S6 handoffs. Blocks: none.
- **History** (newest first):
    - [x] **Status 2026-12-12: S5 COMPLETE. Every exit criterion of the 2026-12-11 rewrite is verified.**
      Evidence (renders of the live SCAD, `Theme-N-S2-S6` @ `ed43fbe`):
      1. F1 is the default (`P64_NOZ_LAYOUT`, `e12ce2c`).
      2. `nozzle64_f1_drive.py` PASS at `CLR` 0.6 mm.
         - Analytic ESC web 0.109 in (2.76 mm).
         - Monotonic; dead-centre margins ≥ 21.5°; 0 case and boss violations.
      3. `brief_j_measure.py` `web_pass` on both sides: starboard 0.120 in (3.06 mm), port 0.119 in
         (3.01 mm), against 0.10 in (2.6 mm).
      4. `nacelle64_assembly_check.py --stage sweep` with the iris (flaps closed and open) and the
         servo drive as moving parts, −5…135° in 5° steps.
         - 0 in³ (0 mm³) against the wing, spar, pinion and fairing, starboard and port. Port was
           X-mirrored into the tool frame.
         - The only contact is trunnion and pinion, 0.0001 to 0.0016 in³ (2 to 26 mm³): the gear mesh
           as modelled, carried in ASM-04.
      5. No COVERAGE GAP. Every 64 mm placement STL that `serenity_assembly.py` loads is published,
         including `nacelle_internals_ref_64mm_{port,stbd}`.
         - Checked statically: FreeCAD is not in the CI container.
      6. Pivot: `nacelle_mass_cg_64.py` residual +0.00 mm (≤ 1.0 mm), PIVOT_Z 4.19 in (106.3 mm),
         CONVERGED.
         - Baked pods are closed: 0 open edges, manifold3d NoError, both sides.
      7. Thermal carried as an ESTIMATE: a 0.020 in (0.5 mm) pad (NAC-64-SERVO-THERMAL).
      - **Also in S5 (owner 2026-12-12):** the PA12-CF qualification coupon STLs
        (`airframe/stls/coupons/`, `b13e656`) and the four bureau request emails
        (`docs/coupon-requests/`, DRAFTS for the owner to send).
    - **Status 2026-12-07 (sprint close): S5 build work done; the exit stays open until the owner
      rewrites the scope.**
      - **F1 is the default layout** (`e12ce2c`). The pivot converged at 4.19 in (106.3 mm) (S5 record; now 4.22 in (107.25 mm), 2026-12-13); every
        64 mm part was re-baked; the assembly check passes on both sides.
      - **Internals references** close the 64 mm COVERAGE GAP (`a69af05`).
      - **ASM-04:** the nozzle and drive tilt sweep runs (`4be5a93`).
      - **Briefs:** J (J1a) and L (cover option A; aft lug #1-72 SHCS) were decided by the owner.
      - **Bellcrank** pivot moved +0.020 in (+0.5 mm) outboard, with a 0.079 in (2.0 mm) pocket floor
        (`8d9a84a`).
      - **ESC bays:** 0.105 in (2.67 mm) part cap in all four bays, per Open-Secure-ESC #23 (`d78f608`).
      - **Carried to S6 (WA-R3/R17):** the Brief M spar clamp M1 is in progress (`de4afbb`, WIP). Its
        ears must be re-sited inside the OML.
      - **Carried, owner direction 2026-12-07:** convert all fasteners from metric to SAE.
      - **Still owner-gated:** the S5 scope and exit rewrite (plan-review items F1 to F3 in the
        2026-12-05 handoff). Handoff: `docs/handoffs/2026-12-07-S5-f1-flip-esc-cap-brief-m.md`.
    - **Status 2026-12-05 (sprint close): S5 open.** F1 builds behind `P64_NOZ_LAYOUT` (F0
      unchanged). F1-B was re-solved with the CM07 lugs and floor pedestals. Briefs J and K are written;
      the standoff audit retired the 10 mm reserve. Blockers: servo cover retention (forward tongue,
      owner; the screw bosses must be floor-anchored, because no rim site is solid), Brief J's
      re-issue and decision, shroud, cam, flaps, flip, then pivot and re-bake. Handoff:
      `docs/handoffs/2026-12-05-S5-f1b-lugs-standoffs-briefs-j-k.md`. The audit's thermal estimate requires
      a CM07 heat path: a 0.020 in (0.5 mm) pad to the duct-cooled floor (NAC-64-SERVO-THERMAL, ESTIMATE).
      The S5 scope and exit below predate F1-B; their rewrite awaits the owner (handoff, plan review).
- **Indexed 2026-11-16 (owner):** `docs/plans/2026-11-16-001-feat-nozzle-servo-selection-osc-integration-plan.md`
  runs as S5's sub-sprints **S5.0–S5.6** (its U1–U7, Sprints 0–6) and goes first. Its D-SV-1 (servo) and
  D-SV-2 (nozzle rail voltage) gate the geometry units below; its KTD4 (osc-native command path in place
  of PWM) is the proposed answer to OD-8 (gateway variant), confirmed or reopened at its U3 gate. Its U2
  (nozzle tools on a servo table) absorbs this sprint's "servo linkage + schedule tool" item.
- **Scope (rewritten 2026-12-11, owner-approved, plan-review items F1 to F3 of the 2026-12-05 handoff):**
  - Servo linkage and schedule tool (U2); ring stops, spring seat and slotted pull (U3).
  - Servo mount and pod pocket (U4), with the F1-B bellcrank drive and the CM07 lugs (Briefs J and L).
  - The servo cover: a forward tongue under a skin lip, with option A bosses (Brief L). It replaces
    the "flush cover" of the original scope.
  - The `P64_NOZ_LAYOUT` flip to F1, with `P64_Z_NOZ_F0` readers kept for F0.
  - The F1 shroud regeneration, cam and iris flaps.
  - NAC-64-SERVO-THERMAL: closed, or carried as an ESTIMATE.
  - The pivot re-converged and every 64 mm part re-baked.
  - BOM and REFERENCES (U7), NAC-MOULD-01, the Makefile follow-up.
  - `serenity_assembly.py` placements for deleted parts.
  - ASM-04 coverage of the flaps and linkage.
  - PA12-CF qualification coupons: STLs and bureau request emails (owner 2026-12-12).
  - Tracked follow-ups (F3): the keep-out modelled as a distance (code review P1-2 and P2-1), with
    tests for the drive tool.
- **Exit (rewritten 2026-12-11; all must hold):**
  1. F1 is the default nozzle layout.
  2. `tools/nozzle64_f1_drive.py` passes at `CLR` 0.024 in (0.6 mm).
  3. The ESC webs are ≥ 0.10 in (2.6 mm) on both sides (`web_pass`, `tools/brief_j_measure.py`).
  4. The assembly check finds 0 in³ (0 mm³) of interference between the moving nozzle and drive
     parts and the fixed parts, over the full nozzle stroke and tilt −5…135°, on both sides.
  5. `serenity_assembly.py` reports no COVERAGE GAP for the 64 mm nacelle.
  6. The pivot residual is ≤ 0.04 in (1.0 mm), and the pods are re-baked watertight.
  7. The thermal item is closed, or carried as an ESTIMATE.
  −7 (burndown, unchanged from the original exit line).
- Est. 1 / 2 / 3.

**S6 — Wings and spar.** Needs OD-9 (closed 2026-11-21: SPAR-25-5 superseded).
- **Current status (2026-12-28): OPEN on SPAR-20-ALLOW only, and that only on tests.** The spar tube is
  selected (owner, 2026-12-28): Easy Composites CFT-WF-20-18-1, 0.787 x 0.709 in (20 x 18 mm)
  [REF-MAT-022]. What closes S6: a bend test, a clamp squeeze test and a feed heating test on the
  received tube, or the owner moves them to a later theme. Every other exit item is met. Handoff:
  `docs/handoffs/2026-12-28-S9-theme-h-close-out.md`. Blocks: first flight, not Theme H.
- **History** (newest first):
    - **Status 2026-12-19: OPEN on SPAR-20-ALLOW only** (procurement: the named tube plus the
      ASTM D7264 path, Brief O). SPAR-20-AERO closed 2026-12-19 by the owner's aero sign-off (XFOIL and
      the UNVERIFIED RANS sweep accepted as meeting O-3). The same day the wings were re-shelled to the
      owner's FDM skin rule (0.060 in skin, foam core; FDM-U2 in plan 2026-12-19-001): both wings
      re-render and validate watertight, `wing_internal_clearance.py` and `assembly_integrity_check.py`
      PASS, and the ledger is re-run (hover_4000 6,976 g (15.38 lbm), T/W 1.22).
    - **Open, 2026-12-15.** The exit was blocked by SPAR-20-ALLOW and SPAR-20-AERO (owner: whether
      the 2-D RANS lean sweep, UNVERIFIED, meets Brief O-3). The RANS sprint is labelled "S7" in its
      handoff; it is not plan S7 (winch). Handoff: `docs/handoffs/2026-12-15-S7-wing-section-rans.md`.
    - **Open, 2026-12-14 sprint close (`docs/handoffs/2026-12-14-S6-sweep-close.md`).** Briefs O/P built; sweep
      groups B and A worked. Exit still blocked by SPAR-20-ALLOW (procurement) and SPAR-20-AERO (owner: O-3 by
      XFOIL or RANS). All open findings turned over to the child session.
    - **Open, 2026-12-13 sprint close (`docs/handoffs/2026-12-13-S6-flaps-wear-plate-close.md`).** Wings watertight and ledger
      recorded (T/W 1.419); the exit text was reworded the same day (above). SPAR-25-6 and SPAR-02 closed against D5
      2026-12-14 (owner, Brief O). Still blocking: SPAR-20-ALLOW, SPAR-20-AERO
      (outside data); Brief N1 bench wear test and the Brief P bench check (ring coupons at 0.25 / 0.5 / 1.0 in·lbf, 48 h at 140 °F (60 °C)); P1-P3 decided and built 2026-12-14 (0.25 in·lbf + threadlocker, slotted bronze dowel holes, slip-fit ring dowel bores).
    - **Status 2026-11-28 (triage).**
      - **Done.**
        - Both wings re-render watertight. Each is 5.55 in³ (91.0 cm³), the same as the published
          meshes, so no re-bake is needed.
        - SPAR-20-TSCALE closed: airfoil integrity PASS at root t/c 17.7 % and tip t/c 26.7 %.
        - The ledger is recomputed: hover_twin_2200 AUW 15.28 lbm (6,933 g), T/W 1.37.
      - **Unblocked, not yet done.** WA-R3/R17, the split-collar part (mesh plus BOM row). This is the
        exit item left that needs no outside input.
      - **Blocked on outside data.**
        - SPAR-20-ALLOW needs a CF tube coupon or mill allowable.
        - SPAR-20-AERO needs wing CFD or bench lift data before any S1223 performance claim.
        - The SPAR-02 bolt pattern needs the physical part.
      - **Needs an owner call.** SPAR-25-6's actuator re-select (a gearmotor or stepper on the AK7455)
        conflicts with SPAR-02's "DS3225 stands". (Closed 2026-12-14 against D5, Brief O O-1.)
      - **Stale.** SPAR-20-8 (re-datum the nozzle drive on the trunnion, delete the spar crank) predates
        the servo nozzle drive (F1-B), and F1-B supersedes it.
- **Theme N closeout checks 2026-12-12.**
  - S2 wires (`nacelle64_assembly_check.py --stage wires`): both pods PASS; 10 AWG bend R ≥ 0.650 in (16.5 mm), wire to duct wall ≥ 0.088 in (2.24 mm), sweep interference 0 in³. Tool fix: degenerate faces dropped before the non-manifold split.
  - S3 datum drift PASS; S4 `check_nacelle_deps --strict-parts` PASS.
  - pytest 296 pass, 1 fail: `test_gear_tool_regression_at_13_lbm` (pre-existing, landing-gear theme).
  - Joint register gains J-WING-SPAR-CLAMP (#4-40 SHCS + inserts, M1). Bay A parts now survive an STL round trip.
  - SPAR-20-8 closed as superseded in all rollups.
  - S6 exit reworded 2026-12-13; SPAR-25-6/SPAR-02 closed against D5 2026-12-14 (Brief O); OSE #23 SAE note; blocked: SPAR-20-ALLOW, SPAR-20-AERO (Brief O).
- **Nacelle hardware-swap optimization 2026-12-12 (adversarial, `tools/nacelle_hw_mass_harness.py`).**
  - No safe cut. Rejected: 6704 bearings (89 % of C0 before the 6804 upsize), thinner ring magnet (already thinned; flux margin unproven), thinner ESC covers (at the 0.059 in floor), aluminum studs (57 A feed, galvanic), lighter flaps (already under the wall row). Blocked: cartridge sleeve pocketing (no load case).
  - SAE-truth correction kept: +1.74 g per nacelle (986.4 g); pivot residual -0.17 mm; T/W 1.4225.
  - Standalone roll-up "residual +23.6 mm" was a frame artifact (hull-frame pod into a local-Z roll-up); the harness un-bakes first.
  - Owner flags: flaps 2.5 mm under the 0.110 in load-bearing row; BOM STUD-M3-BRASS text still M3.
- **Nozzle flaps 0.115 in, pivot re-converged 2026-12-13 (owner).** Flaps 0.115 in (2.921 mm) PA CF
  printed flat (load study section 8). PIVOT_Z_64_F1 106.3 -> 106.65 mm; every 64 mm part
  re-rendered and re-baked; residual +0.014 mm both sides. Gates: datum drift PASS, nacelle deps
  PASS, BOM mesh sync PASS, assembly static (no overlaps), tilt sweep clear at 29 angles, wires OK,
  both sides. AUW 14.69 lbm (6,664 g), T/W 1.42. Nozzle life 100,000 strokes per nozzle, set as an
  OWNER SPECIFICATION (not a standard); Brief N decided N1 (bronze plate) the same day (next
  bullet).
- **Brief N1 built, screwed (owner 2026-12-13).** 1/16 in C51000 bronze cam-slot wear plate on the
  unison ring (+0.31 oz / 8.7 g per nozzle); 3 x #0-80 SHCS from the inboard face into tapped
  bronze, 2 x 1/16 in dowels. PIVOT_Z_64_F1 106.65 -> 107.25 mm; all 64 mm parts re-baked; residual
  +0.027 mm both sides. Gates: datum drift, nacelle deps, BOM mesh sync, joint register, 80 tests,
  static (no overlaps), sweep clear at 29 angles, wires OK. AUW 14.73 lbm (6,682 g), T/W 1.419
  (displays 1.42).
- Re-render/re-bake both wings (S1b OML), SPAR-02, SPAR-20-8, SPAR-20-9, SPAR-20-AERO,
  SPAR-20-TSCALE, SPAR-25-5/6, WA-R3/WA-R17 split-collar part, WA-R18 mass/CG/T-W.
- Exit (reworded 2026-12-13, owner request): wings watertight; the M1 hull-integral spar clamp (Brief M
  §8.5) is in the hull mesh with BOM rows SCREW-440-SHCS-SPAR and INSERT-440-BRASS-SPAR and joint
  J-WING-SPAR-CLAMP; SPAR-02 and SPAR-25-6 closed against decision D5 (Brief O, O-1); the spar has a
  cited CF allowable (SPAR-20-ALLOW) and section aero data (SPAR-20-AERO), or the owner moves those two
  to a later theme; ledger T/W recomputed and recorded. −10.
  - **Was:** "wings watertight; split collar has a mesh + BOM row; ledger T/W recomputed and recorded."
    The separate split collar was replaced by M1 (`PRINT-SPAR-COLLAR` quantity 0).
  - **2026-12-14:** the owner set a 0.9 tandem factor (NAC-64-TANDEM-FACTOR): ledger hover_twin_2200 AUW 14.84 lbm (6,732 g), T/W 1.27; heaviest_4000_payload 1.23 (floor 1.2). The T/W 1.419 above is superseded. SPAR-20-AERO: XFOIL section polars done (`docs/WING_SECTION_XFOIL_2026-12-14.md`); whether they meet Brief O-3 or a RANS run is owed is an owner question.
- Est. 1 / 2 / 3.

### Theme H — Hull and cargo (`airframe/fuselage-mid`, `fuselage-joints`, `airframe/`)

**S7 — Winch, as decided.** Needs OD-2 and OD-15. *Changed 2026-11-16 (Theme C): there is no internal cargo; the winch stays on the cargo floor at its present station, with the fairlead under the tilt pivot and a hook recess in the belly. OD-2 narrows to the spool arrangement that suits a belly fairlead. Run S7 after S44.*
- Implement the chosen option; six Rev C STLs in `generate_cargo_mounts.py`; pedestal stations;
  containment checks (spec §3.10) on the assembly; refresh `cargo_layout_fit.py` to the one-piece hull.
- Exit (reworded by the owner, 2026-12-28): `winch_packaging_fit.py`, `cargo_duct_layout_fit.py` and
  `cargo_bay_mounts_check.py` exit 0; BOM NOT COVERED −6. −8. The last two replace `cargo_layout_fit.py`, which checks a
  retired layout.
- **Current status (2026-12-28): CLOSED.** Exit met on this day's runs: the winch and both layout checks exit 0, all nine
  winch prints exist, and no winch part is in BOM NOT COVERED. `cargo_duct_layout_fit.py` passes as PROVISIONAL.
  `cargo_bay_mounts_check.py` still lists the tilt bracket against the gear as open; that belongs to S12 (TILT-GEAR).
  Not part of this exit, but needed before slung flight: WINCH-CLUTCH-TEST.
  Handoff: `docs/handoffs/2026-12-28-S9-theme-h-close-out.md`.
- Est. 1 / 2 / 3.

**S8 — Cargo doors.** *Retired in part 2026-11-16 (Theme C): the doors are fused into the hull skin in S48, with one belly service hatch. Close the door actuation, latch and door gateway items with that reason. HULL-LEAK-04 becomes the hatch gasket in S52.* Original scope: U1 re-fit, DOOR-LATCH-1..6, DOOR-SEAM-1, SERVO-PLACE, SG90 bell-crank boss,
HULL-LEAK-04, PRINT-GW-DOOR-TRAY hardware.
- Exit (rewritten 2026-11-16): every door actuation, latch, seam, door servo, door gateway and door build-guide item is
  marked superseded by TEDF-10 with the reason recorded in its owning WBS file (owner direction: the belly service
  panel with captive quarter-turn fasteners replaces them). S8 only verifies that no door item is left open. The fused
  doors and the panel are built in S48 and the panel gasket in S52; no door swing check remains. −8.
- **Current status (2026-12-26, re-checked 2026-12-28): CLOSED.** Every door item in the WBS files is closed with its reason, and the
  Operator's Manual, build guide, cards and READMEs no longer tell the crew to fit, open or latch doors. Moved on, not
  done here: panel fastener selection (HATCH-FAST-1), panel gasket (HULL-LEAK-04, S52), door meshes and the build card
  picture (S48), renaming the door gateway and gasket BOM rows (TEDF-14), release servo (OQ10, owner). Blocks: none.
- Est. 1 / 1 / 2.

**S9 — Bay A forward and cargo-bay furniture.** *Changed 2026-11-16 (Theme C): GPS-ANT placement is a G1 trade, the bow under the bridge window against its alternatives (S44, S46, S48); the cargo bay furniture follows the cargo duct layout of S44; the Bay A fan is not built.* BAYA-FWD-05..11, NODE-SADDLE, OBS-CARGO, HARN-CLIP/BHD,
GPS-ANT, TC-BOARD, ENC-DAUGHTER, 20D VERIFY, NAV-LEAD-FUSE (nav-light lead from the spar exit to its driver; added 2026-12-19, owner).
- Exit: each part placed in the hull frame with 0 in³ (0 mm³) clash in `assembly_integrity_check.py`; BOM NOT
  COVERED −1 (node saddle). −12.
- **Current status (2027-01-02): DONE except cuts that wait on gate G1.** Owner, 2027-01-02: "48 is part of 9"; the S48
  hull recut is done for every cut that is settled. Owner to say whether S9 closes with the rest carried in TEDF-10. Placement is met. Owner, 2027-01-02: "Hold the camera, laser, and other
  avionics for synchronized resolution with theme a." The exit names `assembly_integrity_check.py`, but that tool looks
  for leaks in the hull and loads none of the S9 parts. `tools/s9_placement_check.py` replaces it: 79 parts placed
  together against the recut hull, 0 unexplained overlaps after three fixes (Cargo Observer foot, belly
  panel edge, Bay A drawer): PASS. The node saddle is off BOM NOT COVERED.
    - *Closed:* BAYA-FWD-05, -06, -07, HARN-CLIP, NAV-LEAD-FUSE, BHD-03, BHD-09, BHD-10.
    - *Held for Theme A (S18, `avionics/WBS.md` HULL-SYNC):* Cargo Observer camera and laser (OBS-CARGO), nacelle angle
      sensor board (ENC-DAUGHTER), TACCO antenna leads (BAYA-FWD-11), GPS boards (GPS-SEAT); and, since 2026-12-28, the
      tilt controller board (TILT-CTL-BOARD) and wing gateway (WING-GW). Each needs a hull fit check when it is settled.
    - *Done in the recut (S48, `tools/recut_forward_hull.py`):* GPS seats, encoder slot, roof hatches, belly panel opening, HULL-JOIN-Y260.
    - *Cannot be done yet:* louvres, bow inlets, ballast pocket, screen and window seats, Observer orifices (S48, gate G1, OD-22);
      gear openings (Theme G); PACK-LOAD hands-on gates, before the flight hull is printed.
    - *Open, on parts or tests:* PACK-SPACER-FIT, BAYA-FWD-08 (nose weights), -09, -10 (seal), 20D VERIFY (shaft thrust).
    - *Waits on S12:* TILT-GEAR, because the gear is on hold.
    - Handoff: `docs/handoffs/2026-12-28-S9-theme-h-close-out.md`. Blocks: S10. The held items block the Theme A close, and so Theme G.
- Est. 1 / 2 / 2.

- **Open item 2026-12-28 (OBS-CARGO, Cargo Observer board):** Rev U4 routes to 20 unconnected
  items, 0 copper DRC errors, on the rectangular 50 × 58 mm (1.97 × 2.28 in) outline. The top tab
  approved the same day was withdrawn (PR #387); the plateau behind it was a router defect, see
  `docs/solutions/logic-errors/router-plateau-was-a-via-gate-defect-not-board-area.md`. S9's exit
  gate is not met by this work (held for Theme A since 2027-01-02). Handoff: `docs/handoffs/2026-12-28-S9-cargo-observer-routing.md`.

- **Open item 2026-12-12 (owner: hull and cargo theme; get it right with rigor, and watch mass
  creep). The landing-gear bay generator (`tools/generate_lg_bays.py`) fails at HEAD and at the
  session-start commit `70354e9`, so this predates the Theme N work.** Measured findings:
  1. **Fore bays:** a 5.9 mm³ (5 × 5 × 1 mm) flange chip, cut off by a keep-out, counts as a second
     body. A 10 mm³ speck threshold clears it (fore bays then PASS, bearing FoS 4.14).
  2. **Aft bays, upper bolt:** the driver keep-out meets the current port wing root (979 mm³ at
     nominal) and clears only after 35 mm of slide (limit 30).
     - **Slid 34 mm:** peak bolt tension 646 N (145 lbf); bearing FoS 3.48 against the 4.0 gate,
       on the owner's 2,310 N cap (wall + 5 mm boss + 4 mm backing plate).
     - **Wing treated as removable:** the driver path clears, but the bolt hardware (plate, washer
       and nut under the skin) overlaps the installed wing root by 697 mm³.
     - **Option not adopted (mass):** a thicker backing plate (6 mm gives about FoS 4.1, ESTIMATE
       from the 3 / 4 mm caps).
  3. **Published bays are unchanged:** their 0.134 in (3.4 mm) bolt holes pass the SAE #4-40 bolt
     (0.112 in).
  Tracked with LG-AFT-BOLT-01 below and WBS LG-02.
**S10 — Middle/rear bays.** *Changed 2026-11-16 (Theme C): COOL-01 is superseded by S42–S54; the Flight Engineer box moves forward into the cargo duct (S44), so its room mount is re-scoped there.* FE room PDB mount, Simon bay, CF skid channels, COOL-01, HULL-FUSE-02,
light mounts, `flight_engineer_{battery,pdb}_tray.scad`, battery boss pattern +
swap hatch (emi-hardening items), retire or regenerate the legacy `head_shell24`/`cargo_sect_shell24`
STL items now that the one-piece hulls supersede them (close with a reason).
- S47 (aft hull provisions, TEDF-09) is part of this sprint (owner, 2027-01-02). Its cuts wait on gate G1 (OD-22).
- **2027-01-02 status: OPEN on S47 only.** Simon bay redrawn in line with the air (`tools/stern_node_fit.py` PASS); its floor rails are
  cut with S47. Closed as superseded: FE room PDB mount, CF skid channels, both FE trays, battery bosses, swap hatch, legacy shell STLs.
  HULL-FUSE-02 assessed. Light mounts held for Theme A (HULL-SYNC): no lamp is chosen.
- Exit: middle/rear hull merged with the new features, watertight, mass within the plan G1–G3 gates
  or a recorded owner waiver. −15.
- Est. 1 / 2 / 3.

**S11 — Airframe record hygiene and placeholders.** FreeCAD catalog run, hull-frame placements for
VERIFY parts, `validate_stls.py` audit, placeholders ↔ BOM, rear skid SCAD, MA-1/MA-7, deprecate legacy
shell SCADs, fuselage-joints items (Book tray mount, door-servo pads, inner neck guidance).
- Exit: `validate_stls.py` 0 failures on live STLs; every PRINT-* row maps to an STL. −18.
- Est. 1 / 1 / 2.

**Theme H addition 2026-12-20 (owner) — hull FDM skin and density, mass reduction.** Re-shell the whole
fuselage to the FDM-U2 skin: 0.060 in PA12-CF20 with 0.50 in of 2 lbm/ft³ pour foam behind it,
except where a written justification (load path, service path, cooling or wiring channel, clearance)
says otherwise. Price every printed part at the PA12-CF density of `tools/fdm_materials.py`
(REF-MAT-019, 1.08 g/cm³) instead of the retired SLS DuraForm PA CF 1.11 g/cm³ in the ledger.
Part of the mass reduction plan (payload T/W at the 1.2 floor). WBS HULL-FDM-SKIN.
- Exit: hull meshes re-shelled and baked; every exception listed with its reason; ledger and BOM on
  the FDM density; AUW and T/W re-reported against the 1.2 floor.

### Theme G — Landing gear (`airframe/landing-gear/WBS.md`)

**On hold (owner, 2026-12-28).** Theme G starts after Themes H, A and C are complete, "so there's a
reasonable weight to design to". Until then no gear part is changed. The findings it starts from are in
`airframe/landing-gear/WBS.md` LG-THEME-G. Theme A now includes finishing the tilt controller and wing gateway boards
(S18), so Theme G waits for those too.

**What moves (change management, §9).**
- **S12** runs after S11, S21, S41 and S54, no longer beside Themes H and A.
- **Hull cuts for the gear** leave Theme C: the aft gear tab, notch and moved opening, the wider fore
  collars and the corner radius were due in the S47 and S48 hull recuts. S12 now makes them, with a
  second export of the hulls. S47 and S48 keep the rest of their scope.
- **LG-AFT-BOLT-01** moves from S10 to S12; LG-BAYGEN-01 and LG-02 also stay in S12.
- **S50 to S53** (airflow, coupled analysis, mass, control) run with the gear as drawn today. S12 re-runs the
  weight, balance and hover trim checks after the gear changes.
- **S27** (prices) and **S28 to S33** cannot finish until S12 closes, because they need the final gear parts.
  Block P1 shall not buy gear wire (LG-15) before then.

**S12 — Gear design close.** Needs Themes H, A and C complete, then OD-5, OD-7.
- LG-THEME-G, LG-H7, LG-AFT-BOLT-01, LG-BAYGEN-01, LG-02, LG-13, LG-27, LG-29, LG-30, LG-REMASS, LG-18, LG-19, PROTO-LG-1, remaining-parts list,
  assembly + exploded views; fix `test_gear_tool_regression_at_13_lbm`.
- Exit: gear tools PASS at the ledger AUW when Themes H, A and C close; pytest failures → 0. −12.
- Est. 1 / 2 / 3.

### Theme A — Avionics fab-ready (`avionics/*`, `avionics/kicad/Observer/observer`)

Measured by `tools/validate_kicad.py` counts per board.

- **S13 — Pilot DRC.** Clear 109 `clearance`, 96 `hole_clearance`, 44 `track_width`, the keepout; I2C1
  pull-ups; U-GPIO/C-GPIO and ESC-PWM placement. Exit: those four counts = 0. −7. Est. 1/2/3.
- **S14 — Pilot route + Gerbers.** 212 unconnected, ISOW §13.1 re-floorplan, SBUS/UART DIP, 1553
  connector, §14 connector table. Exit: unconnected 0, DRC 0, ERC 0, Gerbers generated. −8. Est. 2/3/4.
- **S15 — TACCO/XO.** Placement/DRC/routing/Gerbers, DTS drift, pinmux verification, 1553B→C docs
  sweep. Exit: DRC 0, ERC 0, Gerbers. −6. Est. 1/2/3.
- **S16 — Commo Rev T** (needs OD-10). Top-level schematic U1, coupling, layout, stub length, Gerbers,
  §15.235 pre-compliance checklist doc. Exit: DRC 0, ERC 0, Gerbers; checklist in `docs/`. −10. Est. 2/3/4.
- **S17 — Flight Engineer.** Last DRC, routing, Gerbers, dangling NCs, rev-S1 FE item, DRC
  accepted-violations record. Exit: DRC 0 (or documented accepted list), Gerbers. −5. Est. 1/1/2.
- **S18 — Gateway + trust module** (needs OD-11). Also HULL-SYNC (owner 2027-01-02): settle the avionics held from S9 together with their hull fits. MSPM0G351x errata/TRM, pinmux constants, support
  parts, PA0/PA1 pull-up, PA18 pull-down, thermal vias, lanes 3–4, gateway re-route, GW-DOOR-1, -2 and -6
  (now the GW-RCS board; GW-DOOR-3, -5 and -7 superseded 2026-11-16), SLB9672 ERC/DRC re-run. Exit: DRC 0, ERC 0 on
  the gateway; −13. Est. 2/2/3.
  - *Added 2026-12-28 (owner):* WING-GW, relayout of the nacelle angle gateway as a narrow board for the
    wing (`avionics/WBS.md`). Do not order the old gateway gerbers (GW-CAN-5V).
  - *Added 2026-12-28 (owner: "direct the finishing of the two new pcbs to theme A"):* finish the wing gateway
    (WING-GW, routed) and the nacelle tilt controller (TILT-CTL-BOARD, routed, in the Open-Secure-ESC repo). Added exit:
    both reviewed by a qualified person, part origins checked, Gerbers generated. Nothing is ordered before the review.
- **S19 — Observer PCB + mechanical.** sch↔pcb parity, 305 unrouted, Gerbers, mechanical integration
  items against the one-piece hulls, power-feed and laser unification docs. Exit: DRC 0, ERC 0, parity
  0, Gerbers. −15. Est. 2/3/4.
- **S20 — EMI and wiring specs.** Bus wiring specs (CAN FD, RS-485, 1553C, Ethernet ring, UART, I²C,
  DSHOT, PWM), Faraday enclosures, antenna-mount verification, magnetometer and Hall siting, U8. Exit:
  one spec section per bus in `avionics/emi-hardening/WBS.md`, each citing a catalogued REF-ID. −20.
  Est. 1/2/3.
- **S21 — Avionics close-out** (needs OD-6, OD-12). U1–U9 of plan 2026-08-25-001, BAYA-FWD-T2..T4,
  B1..B3, PCB mass roll-up into `airframe/README.md`, branch reconciliation. Exit: avionics `TODO.md`
  A-items 0. −20. Est. 2/2/3.

- *Changed 2026-11-16 (Theme C): the stern stack sits in the tail EDF's intake stream. NFP-THERM (S40) uses that airflow and gates S45. NFP-TEDF-2 asks which node commands the tail EDF and the RCS valves, now flight-critical in hover. NFP-TEDF-3 removes or repurposes the cooling-fan drive output.*
- **S34–S41 — NoNFO-Pilot-PB2 stern stack** (added 2026-11-14, owner decision 2026-11-12; needs OD-18,
  OD-19, OD-20, OD-21). The stern (Simon) stack becomes one merged Pilot + TACCO board on one PB2-I; three full
  stacks stay. Eight sprints, each with its own exit, in
  `docs/plans/2026-11-14-001-feat-nonfo-pilot-pb2-stern-stack-plan.md`: S34 ledgers and fit/mass gates,
  S35 parts and footprints, S36 schematic (ERC 0), S37 isolation cells, S38 placement, S39 routing
  (DRC 0, unconnected 0), S40 fab outputs, S41 airframe integration record. They may run any time from
  S13 on. Exit: ERC 0, DRC 0, parity 0, Gerbers; stern stack below the 107 g pair it replaces, mass minimised; `avionics/WBS.md`
  §1.11 items closed. −20. Est. 9/14/22. S15 (TACCO) and S13/S14 (Pilot) still build the three full
  stacks' boards; their Simon copies are not built.

### Theme C — Tail EDF cooling, ramp intake and RCS (`airframe/fuselage-mid/WBS.md` §1.1.1.4.0)

Added 2026-11-16 on the owner's direction (PR #291): the tail EDF cooling design of
`docs/plans/2026-11-15-002-feat-ramp-intake-edf-cooling-plan.md` is the path forward. That plan holds the requirements, the decisions and the unit
detail; each sprint below names its WBS items and plan units.

**Impact assessment (change management, §9).**
- **Scope added:** 19 WBS items (TEDF-01..17, OSESC-TAIL-1..2) and 5 stern stack and avionics items
  (NFP-TEDF-1..5). 13 sprints, S42–S54.
- **Scope retired:** COOL-01; the cargo door actuation work of S8; the Delta fan and its vent
  geometry (BAYA-FWD-T4 changes to bow inlets only); of the 43 deferred Phase 11 items, 14 (neck
  scoops, frame, plenum, bleed taps) were closed as superseded on 2026-11-16 and the other 29 are rewritten
  by TEDF-01, because the tail EDF and RCS are no longer deferred.
- **Sprints changed:** S7, S8, S9, S10 and S34–S41, as noted in each.
- **Decisions changed:** OD-2 and OD-15 narrow; OD-6 is overtaken; OD-22 and OD-23 are new.
- **Risk added:** the tail EDF is flight-critical in hover. See `docs/plans/2026-11-15-002-feat-ramp-intake-edf-cooling-plan.md`, Risks.

**Model tier.** Each sprint is marked **[STD]** or **[ADV]**. A standard model can run an STD sprint
from the plan unit and its patterns. An ADV sprint needs an advanced model: it derives or validates a
physics model, diagnoses CFD, makes a cross-domain trade, or writes an owner brief. Any sprint
escalates to ADV when one of its gates fails twice. A mixed sprint names its ADV step.

**QA at every close-out.** The §4 ritual, plus the plan's Verification Contract gates for the units
in the sprint, plus the `openscad` skill's visual check on any new geometry. Every analysis result
carries the engineering-review notice of the skill that produced it.

- **S42 — Record, reference repair and ledger gaps. [STD]** TEDF-01. Plan U1. Rewrite the `deferred/` Phase 11
  items for the first build; repair `REF-HT-001` and the brass citation; `requirements-dev.txt`; close the ledger
  gaps (nose pods, pitot parts, Bay A drawer, cell BOM row, one pitch inertia).
  Exit: every REF-ID in the thermal tool resolves; `gen_todo_from_wbs.py --check` and `auw_ledger.py --check`
  exit 0. −1. Est. 1/2/3.
- **S43 — Flow and trim tools. [ADV]** TEDF-03, TEDF-04. Plan U3, U4. Promote the session's
  installed-thrust, RCS and hover-trim models to tested tools, with the independent monitor and trim schedule, the
  degraded-mode time history and the louvre-loss bound. Exit: both tools pass against independent references
  (momentum theory, the maker's figures, a hand moment balance); agreement with the plan's figures is a
  regression note; their tests pass; each has one limits list. −2. Est. 2/3/4.
- **S44 — Layout gates. [STD; TEDF-05 is ADV]** TEDF-05, TEDF-06. Plan U5, U6.
  Rear cone and cargo duct, with the pre-G1 bench fixtures and the aft balance allowance. Exit: the two fit tools exit 0;
  `middle_layout_fit.py` still PASS; the fixtures export. −2. Est. 2/3/4.
- **S45 — Thermal refresh, head layout and PACE tool. [STD; NFP-TEDF-5 is ADV]** TEDF-02, TEDF-07, NFP-TEDF-5. Plan U2, U7.
  Needs S43; the stern stack step needs NFP-THERM (S40), and every other node proceeds without it. Exit: the node tool
  runs on the merged hull with the EDF flow input and reports the minimum cooling throttle; the head layout compares
  the GNSS placements; `tools/pace_balance.py` scores six roles; tests pass. −3. Est. 2/2/3.
  *(Swapped with S46 on 2026-11-16, owner direction, so that G1 sees thermal figures.)*
- **S46 — Gate G1 brief. [ADV]** TEDF-08, NFP-TEDF-2. Plan U8. Needs S43, S44, S45 and the owner's
  pre-G1 bench run (a QX 64 mm unit behind the printed coupons, with a stall sweep and the RCS jet coupon). The
  bench-data recalibration and re-runs are a separate session from the brief. Exit: brief and
  figures in the repo, every figure viewed; OD-22 put to the owner. −2. Est. 2/3/4.
- **S47 — Aft hull provisions. [STD]** Part of S10 (owner, 2027-01-02). TEDF-09. Plan U9. Needs OD-22. Exit: aft hull tarball
  rebuilt; `validate_stls.py`, `check_hull_tarballs.py --check`, `check_datum_drift.py` exit 0;
  previews viewed. −1. Est. 1/2/3.
- **S48 — Forward hull provisions. [STD]** Part of S9 (owner, 2027-01-02). TEDF-10. Plan U10. Needs OD-22. Build the louvre panel to the
  design measured on the pre-G1 coupon, and the belly panel with captive-fastener receptacles. Exit: forward hull tarball rebuilt and the same three checks exit
  0; `cargo_duct_layout_fit.py` and `head_layout_fit.py` PASS against it. −1. Est. 2/3/4.
  **2027-01-02: settled cuts DONE, all five checks pass on `head_cargo_shell24_2mm_recut`; the gate G1 cuts
  (louvres, bow inlets, ballast pocket, screen and window seats, Observer orifices) stay open under TEDF-10.**
- **S49 — Separate parts and the fifth controller. [STD]** TEDF-11, OSESC-TAIL-1. Plan U11. Needs
  OD-22. OSESC-TAIL-1 here is the mount, cooling path and lead run; its bench qualification stays a P3 hardware
  item. Exit: every part exports manifold in the R2 frame; previews viewed; BOM rows added. −2.
  Est. 1/2/3.
- **S50 — CFD case. [ADV]** TEDF-12. Plan U12. Needs S47–S49. Exit: cases converge; ramp plus bow
  flow equals EDF flow within the stated imbalance; one finer-mesh comparison stated. −1.
  Est. 2/3/5.
- **S51 — Coupled analysis. [ADV]** TEDF-13. Plan U13. Needs S50 and S45. Each flow-guide iteration (at most
  three) is its own session. Exit: `docs/FUSELAGE_COOLING_ANALYSIS.md` with every result, margin and PROVISIONAL
  mark, the nose-down touchdown case included; sent for qualified engineering review. −1. Est. 1/3/5.
- **S52 — Mass, CG, bench balance and seal. [STD]** TEDF-14, TEDF-15. Plan U14, U15. Exit:
  `auw_ledger.py --check` and `check_bom_mesh_sync.py` exit 0; hover CG inside the OD-22 window, or
  OD-23 put to the owner; `assembly_integrity_check.py` exit 0 on the built hulls. −2. Est. 1/2/2.
- **S53 — Control figures. [ADV]** TEDF-17. Plan U17. Needs S52 (gate G2 passed). Calculate the RCS mixer
  matrix and the nacelle tilt and trim PID gains with gain and phase margins, from the as-built geometry, as
  figures; no firmware. Exit: `tools/tilt_trim_control_figures.py` tests pass; `docs/TAIL_EDF_CONTROL_FIGURES.md`
  carries every figure with its margin and PROVISIONAL mark, sent for qualified engineering review. −1. Est. 1/2/3.
- **S54 — Specifications, build guide and closeout. [STD; OSESC-TAIL-2 is ADV]** TEDF-16,
  OSESC-TAIL-2. Plan U16. Needs S53. Exit: winch, gateway, power distribution and tilt specifications updated;
  `docs/TAIL_EDF_FAULT_COMPENSATION_SPEC.md` written; the PACE assignment recorded; bench balance step, belly
  panel procedure and the rotor-start and Bay A hatch WARNING in the build guide and Operator's Manual; the three
  sync checks exit 0. −2. Est. 1/2/3.

**Order.** S42, S43 and S44 may start now. S45 follows S43. S46 follows S44, S45 and the owner's bench run. S47–S49 wait
for OD-22. S50–S54 follow in order.

**Cross-repo.** The tail EDF uses a fifth Open-Secure-ESC controller. Its firmware changes belong to
`Stab-Rabbit-coding/Open-Secure-ESC`; this repo carries the specification items (OSESC-TAIL-1..2)
and the mount.

### Theme F — Firmware (`avionics/firmware`, Observer firmware, `gcs/`)

Each item lands with host-side unit tests; bench verification becomes a P item.

- **S22 — Phase-5 set.** IMU/baro fusion, GNSS parse, tilt PWM, ESC governor (BDSHOT), CAN FD
  heartbeat. Exit: unit tests pass in CI; clang-format clean. −5. Est. 1/2/3.
- **S23 — Buses and security.** 1553C BC/RT, RS-485 messaging, Ethernet RSTP, TPM HMAC, signed log,
  node election, MAVLink routing. Exit: tests pass; message formats documented. −8. Est. 2/3/4.
- **S24 — Autonomy and payload.** ToF manager, OA integration, waypoint mission, GPS cross-check,
  winch state machine, nacelle tilt command scheme. Exit: tests pass, including a simulated OA halt. −7.
  Est. 2/2/3.
- **S25 — Observer + GCS software.** MSPM0 control drivers, AM62A pipeline config scaffolding,
  `skipper_comms.c`, Skipper host spec, gimbal STL + wind-torque check. Exit: tests pass; gimbal
  STL watertight. −12. Est. 2/2/3.
  Observer camera/ToF/laser firmware and drivers (OBS-FW-00..07, added 2026-12-28) are planned in
  `2026-12-28-001-feat-observer-camera-tof-laser-firmware-plan.md`; adds Est. 9/13/17 sessions.

### Theme D — Docs, BOM, compliance (`docs/WBS.md`, root §0.x)

- **S26 — Standards and citations.** §0.5 audit, §0.8 allowables, §0.12 SLS refs, §0.13 joint-torque
  section verification, ISO 53 / ISO 8752 clauses, 4130 finish spec. Exit: every touched citation has
  a validated URL + exact section in `REFERENCES.md`, or is marked "requires verification" with an
  open item; no section number is guessed. −12. Est. 1/2/3.
- **S27 — BOM complete** (needs OD-13). Price every row from a quote or a dated vendor page;
  EDF-DATA-01; bom JSON ↔ CSV sync. Exit: 0 rows at 0.00; `check_bom_mesh_sync.py` NOT COVERED =
  tooling only. −4. Est. 1/1/2.
- **S28 — Operator's Manual + compliance packets** (needs OD-14 for close). FAA Part 107/48 checklists,
  FCC §15.235 packet, nav-light compliance, OSHW self-cert draft, PDF render, `gen_todo --check` in
  pre-commit. Exit: `sync_operators_manual.py --check` PASS; v1.0 tagged after owner review. −12.
  Est. 1/2/2.

### Theme B — Build guide (`graphical-build-guide/*`)

- **S29 — Reconcile Phases 0–4 to Rev U.** Close or supersede (with reason) every step written for the
  FDM/four-section hull or the 50 mm nacelle (quoting the old text, e.g. "nacelle bore caliper 55.0–56.0 mm", "4 mm CF pivot
  rod … MF104ZZ", the bevel/crown-pinion nozzle train). Rewrite them for SLS one-piece hulls, the 64 mm
  nacelle, trunnion + servo nozzle. BG-SEQ-1..6, BG-PLAN-1/2. Exit: no open step names a retired part
  (grep the retired list = 0 hits). −30 (supersessions). Est. 1/2/3.
- **S30 — Overview SVGs (Phase A 1–10) + pipeline.** Rebuild the silhouette pipeline, fix the four
  malformed SVGs. Exit: 10 overviews regenerated, all parse as XML. −13. Est. 1/2/2.
- **S31 — Cards Phase C + D (20).** Exit: 20 cards regenerated from the current meshes. −20. Est. 2/2/3.
- **S32 — Cards Phase E–F + flight-phase cards; re-audit REVN Phases 4–11.** Exit: every card
  regenerated; flight-phase test cards reconcile with the first-flight blockers and decisions D1–D5. −12. Est. 1/2/3.

### S33 — L1 design-complete audit
- Run every gate in `ci.yml`, the full pytest suite, `validate_stls.py`, `validate_kicad.py` on all
  boards, `wbs_burndown.py`. Recommend a Rev V pin per `AGENTS.md` §8 if the owner wants a letter at L1.
- Exit: the L1 row of §1 holds, item by item. Est. 1/1/2.

**Agent-sprint total:** 34 sprints (S0–S33) — optimistic 43, most likely **63**, pessimistic 93 sessions
(PERT expected ≈ 65 sessions; sum of the per-sprint estimates above). Planned burndown through S33: at
least 345 items closed or superseded (sum of the −n targets). S34–S41 (added 2026-11-14) add 9 / **14** / 22
sessions and at least 20 closures: 42 sprints, 52 / **77** / 115 sessions. S42–S54 (added 2026-11-16, Theme C; re-estimated the same day after the document review) add 19 / **32** / 46 sessions and at least 21 closures: 55 sprints, 71 / **109** / 161 sessions. The remainder are P items, closed in §7,
plus the deferred Phase 11 items that TEDF-01 does not bring into the first build.

## 7. Physical build blocks (owner-executed; agent record sprint after each)

| Block | Content | Entry gate | Record sprint (agent) closes |
|---|---|---|---|
| P1 | Procurement, SLS quotes/orders, coupons (ASTM D3039/D695 CF plate, LG-11 CF-PETG, LG-15/16 wire), PMMA discs | L1 BOM priced (S27) | coupon data into the allowables DB; LG items |
| P2 | Print + Phases 0–4 build | P1 parts in hand | `graphical-build-guide/TODO.md` Phases 0–4 (≈ 85 items) with measurements |
| P3 | Bench: servo drive (U8), SPT5425LV winch, ESC thermal, AK7455 off-axis, 49 MHz isolation, Hall/ferrous spar, elastic + drop tests | P2 subassemblies | bench items across nacelle, LG, avionics, EMI |
| P4 | Phase 5 first flight | P3 PASS, Operator's Manual v1.0, Part 107/48 done | `flight-phases` Phase 5 (61) |
| P5 | Phases 6–8 | P4 | Phases 6–8 (55) |
| P6 | Phases 9–10, OM-5 flight values | P5 | Phases 9–10 (23); Operator's Manual flight values |

## 8. Risks

| Risk | Impact | Mitigation |
| --- | --- | --- |
| Owner decisions arrive late | Sprints idle | The queue (§5) shows the need-by sprint; theme order lets the agent take any ready sprint |
| A design fix re-opens closed work (as the 64 mm hollowing did to WA-R10 and the bay) | Hidden regressions | Every sprint re-runs the assembly and layout tools that touch its parts, on both sides; findings go into the owning WBS the same day |
| Token cap hit mid-render | Lost sprint | Heavy renders in the background at sprint start; scope at 70 % |
| Weekly allowance runs out mid-sprint (usually Monday) | Sprint left without a handoff | Lean-tier close-out before the allowance runs low; handoff first-read list; resume the next Saturday |
| Unverified citations (NASA-STD-8739.4A, MMPDS, ISO clauses) | Wrong limits survive review | S26 verifies or marks "requires verification"; no section numbers guessed |
| P items depend on vendors | Calendar slip | P1 starts as soon as S27 lands; it does not wait for B-theme sprints |
| `ce-*` skills missing | Ritual drift | Equivalents in §4 until installed; same artefacts |

## 9. Tracking

- Burndown: `python3 tools/wbs_burndown.py --baseline docs/plans/2026-11-07-001-burndown-baseline.json`
  at every close-out; record `closed+`, `d_open` and the new findings in the sprint's PR description.
- Dashboard (project-overseer): count checkboxes per file; status markers `[x]` done, `[~]` in
  progress, `[!]` reopened, `[ ]` ready, `[X]` blocked by an OD.
- This plan is updated only by an owner-approved change (impact assessment first, per project-overseer
  change management).
