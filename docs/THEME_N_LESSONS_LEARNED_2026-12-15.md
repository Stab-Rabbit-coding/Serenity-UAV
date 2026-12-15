# Theme N Lessons Learned: Nacelle Mechanical Close (in progress), S1 to S7 (2026-12-15)

License: CC BY-SA 4.0 — see LICENSES/CC-BY-SA-4.0 (SPDX-License-Identifier: CC-BY-SA-4.0)

**Scope.** Theme N of the Rev U completion plan
(`docs/plans/2026-11-07-001-feat-rev-u-completion-execution-plan.md` §6, "Theme N"), from S0
and S1 on 2026-11-07 (the owner approved the plan on 2026-11-08) to the S7 wing-section RANS close
merged in PR #329 on 2026-12-15. The recap covers the theme as a whole: results, sprint and
session turnover, model and token use, and which agent skills helped.

**Requested by** the owner, 2026-12-15. Drafted by Claude (Anthropic, Claude Opus 5.5).

**Status.** Retrospective record, not a design document. Theme N is **not closed**: the S6 exit
still waits on SPAR-20-ALLOW (procurement) and SPAR-20-AERO (owner decision on RANS
verification). S7 is the RANS work that feeds SPAR-20-AERO, one of those two blockers, so the
S7 close did not close S6. "S7" here is the handoff label for the RANS sprint, which no plan
section covers; plan §6 S7 is the winch sprint. The companion learning is
`docs/solutions/workflow-issues/a-sprint-is-not-a-session-hand-over-through-one-status-block.md`.

**Sources and method.** Every figure below cites a file, a PR, or a command run at `main`
`4981bbd`. Commit counts come from `git log` over `main`, `refs/pull/326/head` and
`refs/pull/328/head` since 2026-11-07. "Theme N commits" means commits that touched
`airframe/wings-nacelles/` or `tools/wing_section_rans/`. Model attribution comes from each
commit's `Co-Authored-By` trailer. **No token telemetry exists in the repository or the
project**, so token findings are inferred from file sizes and from what the sessions recorded;
they are labeled ESTIMATE.

## 1. Results at a glance

| Measure | Start (2026-11-07) | Now (2026-12-15) | Source |
| --- | --- | --- | --- |
| `airframe/wings-nacelles/WBS.md` open / closed | 32 / 123 | 20 / 257 | `tools/wbs_burndown.py`; baseline JSON |
| All subsystem WBS files, open / closed | 712 / 556 | 702 / 754 | same |
| Theme N closure target (sum of S1 to S6 -n) | 29 closures | 29 closed by identity (`closed+`); 147 new items opened, 94 of them closed; net open -12 | plan §6 exit lines (-2, -3, -4, -3, -7, -10); -n counts `closed+` (plan §6 notation); baseline regenerated at `a7bdbc9` (2026-12-15) |
| Owner decision briefs written | 0 | 16 (A to P) | `docs/THEME_N_DECISION_BRIEFS.md`; Brief M in `docs/SPAR_COLLAR_DECISION_BRIEF.md` |
| Sprint handoffs | 0 | 8 | `docs/handoffs/`, `docs/plans/2026-11-11-001-sprint-2-handoff.md` |
| Heaviest configuration AUW | not in scope | 15.34 lbm (6,958 g); T/W 1.23 against a 1.2 floor | `tools/auw_ledger.py` at `4981bbd` |

**Reading the burndown.** By the plan's own measure (`closed+`, items open at the baseline and
checked now, matched by ID), the nacelle WBS closed exactly the 29 items the S1 to S6 exits
required. The checked-box count rose by 134 because Theme N opened 147 new items and closed 94 of
them inside the theme, so the open count fell by only 12. The plan's close-out step 5 (§4) ("new
findings ... are listed in the PR, never held back") held; the scope estimate did not. At `4981bbd`
`wbs_burndown.py --baseline` refused the baseline file (no `items` key, after `closed+` became
by-identity in the 2026-12-14 sweep); the baseline is now regenerated from the plan commit
`a7bdbc9`, and its totals match the original (712 open, 556 closed).

**Engineering results that stand.** S1 cleared the assembly clashes on 2026-11-07. S2 drew and
proved the 4 x 10 AWG route, and found the OD-17 skin breach. S5 made F1 the default nozzle
layout and met all seven rewritten exit criteria on 2026-12-12. S6 delivered the M1 spar clamp,
Briefs N, O and P, and the 0.9 tandem thrust factor. S7 got the 2-D RANS tools to run end to end.

## 2. What went well

1. **Decision briefs turned findings into owner decisions quickly.** Sixteen briefs (A to P) carried
   options, pictures, numbers and a recommendation. Most were decided within a day (Brief N was
   written and decided on 2026-12-13; Briefs O and P on 2026-12-14). The `decision-brief`
   skill gained an adversarial-review stage on 2026-11-23 (SecureControllers commit `87f5e34`);
   Brief I was the first brief it held, and `aeb27fc` closed the process gaps Brief I exposed.
2. **Measured exit gates.** Every sprint exit was a command with a pass value
   (`nacelle64_assembly_check.py`, `nacelle_mass_cg_64.py`, `check_datum_drift.py`). S5's
   close lists seven exits, each with its evidence.
3. **The learnings store compounded.** Theme N added solution docs that later sprints used, for
   example `docs/solutions/runtime-errors/gmsh-boundary-layer-thickness-ignores-nblayers.md`
   (S7) and `docs/solutions/logic-errors/move-a-derate-to-the-source-then-delete-every-downstream-copy.md`
   (S6).
4. **Reviews found real defects.** The S6 code review found a double thrust derate in the
   envelope tool (S6 handoff, "Thrust"). The MASS-01 review (PR #328) found a WBS mass line that
   carried a gram figure 41 minutes older than the ledger.
5. **Handoffs used one schema** (`ce-handoff/v1`) with a summary, open findings and budgets.
   The S7 handoff's three-item "Next sprint first read" list is the best example.
6. **Brainstorming stopped needless work.** The 2026-12-14 wing-incidence brainstorm concluded
   "no change" and wrote no plan (S7 handoff).

## 3. What went poorly

1. **Sprints ran over many sessions.** The plan sized a sprint as one 5-hour session with 7
   points of scope (§4). S5 ran 2026-11-28 to 2026-12-12 with three handoffs. S2's status was
   still being amended on 2026-11-29 and re-checked on 2026-12-12. S6's exit is still open.
2. **Owner gates stalled sprints.** The S5 exit rewrite waited from the 2026-12-05 close to the
   owner's 2026-12-11 approval. The plan's rule 1 says a sprint whose decision is not in "does
   not start"; once started, there was no rule for a mid-sprint gate.
3. **PRs grew too large to review.** #281 was split into #283 to #286; #321 (104 commits) was
   closed and split into #322 to #324; #326 reached 67 commits and 138 files before the owner
   asked for a merge. PR #327 records the "keep PRs small" learning and is still open.
4. **Parallel sessions collided.** On 2026-12-14 to 2026-12-15, a project thread and the
   owner's own session both worked the RANS fault. One wrote `forces.py`, another `post.py`
   (the owner removed `forces.py`, `391ef8d`). Two solver work-arounds were pushed and reverted
   (`49fd22f`, `3e2310f`) because they hid a mesh fault.
5. **Plan status text accreted.** Each session appended a dated `Status` bullet. The S5 section
   now has four, out of order. The 2026-11-07 note that the `ce-*` skills are "not installed in
   this environment" is still in §4, although the S5 to S7 closes used them.
6. **Mass grew while T/W fell.** Heaviest-configuration AUW is 15.34 lbm (6,958 g), 2.34 lbm (1.06 kg) over
   the 13.0 lbm (5.90 kg) WEIGHT-13LB target (root `WBS.md`). MASS-01 ("nothing is exempt") was set only on
   2026-12-14, at the end of the theme, and its review is retroactive (PR #328).
7. **Mechanical CI churn.** 32 of 291 commits in the window (11 %) were lint, regeneration or
   date-stamp fixes. One recurring cause: the generated `TODO.md` date stamp fails CI after UTC
   midnight until `tools/gen_todo_from_wbs.py` is re-run (`9482b90`).

## 4. Turnover between sprints and sessions

### 4.1 Findings

| # | Finding | Evidence | Effect |
| --- | --- | --- | --- |
| T1 | "One sprint = one session" did not hold | Plan §4; eight handoffs for S2 to S7 | Each resume re-read the same large context |
| T2 | Current status is hard to find | Four dated S5 status bullets, out of order | Risk of trusting a superseded line |
| T3 | Superseded handoffs are marked only in the plan | Plan status: "the 2026-11-11 handoff ... is superseded" | The first file a resuming session opens can be stale |
| T4 | Context read at resume is large | Root `AGENTS.md` 19 KB; plan 55 KB; nacelle WBS 324 KB (4,038 lines); briefs 2,183 lines | ESTIMATE: well over 100k tokens if read whole |
| T5 | The nacelle WBS passed the split guide | `AGENTS.md` §10: split "past ~500 lines"; the file has 4,038 | Every Theme N item search pays for the whole theme |
| T6 | Handoff to a "child session" by session ID | S6 handoff `summary` names `session_0174NeiBAqautAL7jABX1rAy` | Opaque to any later reader; the session cannot be opened from the repo |
| T7 | Two writers on one branch | `claude/wing-section-rans`, 2026-12-14 to 2026-12-15 | Duplicate tool, two reverts |
| T8 | Uploaded project-file copies lag `main` | Project memory: uploads stop at S53; `main` has S54 and OD-24/25 | A session reading uploads works from old state |
| T9 | Background runs stall in an idle container | `docs/solutions/workflow-issues/cloud-container-pauses-background-runs-when-idle.md` | Long renders and solver runs lost time |

### 4.2 Recommendations

1. **One `Current status` block per sprint, replaced at each close.** Older status lines move
   to a dated history list below it (companion learning, Guidance 2).
2. **Each new handoff names what it supersedes** in a `supersedes:` frontmatter list, so no
   earlier record is edited. This adds a field to the `ce-handoff/v1` schema, so it is a skill
   change (A3).
3. **The first-read list is the resume contract.** Three to five items, each a file plus a
   section or WBS ID. The resuming session reads those and greps the rest.
4. **Split `airframe/wings-nacelles/WBS.md`** by the federation rule (for example nacelle,
   nozzle, spar and wing, done-archive), so a Theme N resume reads only its open items. This
   needs `docs/WBS_FEDERATION.md`, `gen_todo_from_wbs.py` (its `PAIRS` list),
   `tools/wbs_burndown.py`, the per-file baseline `docs/plans/2026-11-07-001-burndown-baseline.json`
   and the plan's burndown step to follow the split, or the Theme N burndown comparison breaks.
   It is an owner decision because it moves the record.
5. **Hand work to a named branch and file set, not a session ID.** A second session gets its
   own branch; the handoff names which files each branch owns.
6. **Merge on green, one PR per work item** (PR #327). Rebase the theme branch from `main`
   after each squash merge.
7. **Mid-sprint owner gates:** when a sprint hits one, close the sprint early with an honest
   carry-over (plan §4 rule 3) and take the next ready sprint, rather than keeping it open.
8. **Long runs keep the turn open** with blocking waits (S7 handoff, step 3), per the
   container learning (T9).
9. **Fix the date-stamp CI failure in the tool.** CI's `gen_todo_from_wbs.py --check` regenerates
   with the current UTC date, so any run after UTC midnight fails whatever the push order.
   Proposed default: `--check` ignores the date line, or the generated file drops it (A7).

## 5. Model utilization and token management

### 5.1 What the commit record shows

Theme N commits (98 commits that touched the nacelle WBS area or the RANS tools), by
`Co-Authored-By` trailer:

| ISO week | Dates | Opus 5.5 | Sonnet 5.5 | Other or none |
| --- | --- | --- | --- | --- |
| 2026-W46 | Nov 9 to 15 | 5 | 2 | 0 |
| 2026-W47 | Nov 16 to 22 | 15 | 0 | 0 |
| 2026-W48 | Nov 23 to 29 | 17 | 0 | 1 |
| 2026-W49 | Nov 30 to Dec 6 | 4 | 1 | 1 |
| 2026-W50 | Dec 7 to 13 | 5 | 1 | 0 |
| 2026-W51 | Dec 14 to 15 | 39 | 0 | 7 |
| **Total** | | **85 (87 %)** | **4 (4 %)** | **9 (9 %)** |

Repository-wide in the same window (291 commits, all themes): Opus 192, Sonnet 26, Fable 22,
one Copilot, and 50 without a model name (47 with no trailer, 3 naming only "Claude").
Fable 5.2 commits appear only outside Theme N.
Squash merges (#322 to #324, #326) keep only the merge commit on `main`, so the pre-squash
attribution comes from `refs/pull/326/head`.

**Limits.** A commit trailer shows which model wrote the commit, not how many tokens a session
used, how much reading preceded it, or which model ran subagents. Eight distinct
`Claude-Session` trailers appear on Theme N commits, but many commits carry none, so this is a
lower bound on the session count.

### 5.2 Findings

| # | Finding | Evidence |
| --- | --- | --- |
| M1 | Opus did nearly all Theme N work, including mechanical steps | 85 of 98 commits; 32 lint, regeneration and date-stamp commits repo-wide |
| M2 | Activity was bursty, not steady | 42 Theme N commits on 2026-12-14 alone; 1 on 2026-12-12 |
| M3 | Sonnet and Haiku appear where work was delegated | The 2026-12-05 I318 docs reconciliation: "Execution and review by Claude Sonnet 5.5 with Claude Haiku and Sonnet review subagents" |
| M4 | The close-out ritual is expensive to load | ESTIMATE, from `SKILL.md` sizes alone: `sprint-close` 8.7 KB, `ce-doc-review` 27 KB, `ce-compound-refresh` 25 KB, `ce-code-review` 56 KB, `ce-compound` 74 KB, `ce-handoff` 14 KB, `ce-commit-push-pr` 24 KB: about 230 KB, roughly 55k to 60k tokens at about 4 bytes per token, before reference files and reviewer subagents |
| M5 | Reviews were cut down to save tokens, and said so | "reduced roster with no cross-model pass" (S6 handoff); "cross-model peer not run" (2026-11-23); "no cross-model peer" (2026-12-05); S7 ran the close-out steps inline at the owner's request |
| M6 | `sprint-close` leaves "narrowest scope" undefined for inline and reduced-roster runs | The skill says "Never skip a step to save tokens. Use its narrowest scope"; S7 ran every step inline at the owner's request, and the S5 and S6 closes cut the reviewer roster, each by its own judgment |

### 5.3 Recommendations

1. **Match the model to the step.** Keep Opus for design decisions, briefs, adversarial review
   and debugging. Send mechanical steps (index and TODO regeneration, lint fixes, burndown, PR
   body updates) to Sonnet or Haiku subagents. The `research` skill already carries a model-cost
   policy for mechanical research; extend the same rule to close-out chores.
2. **Define `sprint-close`'s lean tier.** Add a paragraph that says what "narrowest scope" may
   cut (inline steps, reviewer roster, cross-model pass), which mechanical steps run on a
   Sonnet or Haiku subagent, and that the handoff records the tier used. Use the full tier at
   theme close and before any merge to `main`. This resolves M6 by rule instead of by
   exception.
3. **Record usage at each close.** Add one handoff line: model, session count for the sprint,
   and (if the client shows it) the share of the usage window used. That gives the next recap
   real numbers instead of commit proxies.
4. **Front-load heavy runs** (renders, solvers) at session start, as plan §8 already says, and
   keep the turn open while they run (T9).
5. **Cut the resume read set** (T4, T5): first-read lists, the WBS split, and grep-by-ID.

## 6. Skills: what helped and what did not

Evidence is how often each skill's output appears in Theme N records (plans, handoffs, solution
docs, commit messages) and what those records say about it. "Low evidence" means the record does
not show the skill being used, not that it is poor.

| Skill | Verdict | Evidence |
| --- | --- | --- |
| `decision-brief` (local, SecureControllers) | **Helped most** | 16 briefs; owner decisions usually same-day; 7 revisions to the skill during the theme |
| `sprint-close` (local) | **Helped**; too heavy for the token budget | Every close from S5 on follows its six steps; 8 revisions (standoff audit, plan review, dependency scrub); conflict M6 |
| `project-overseer` | **Helped at the start**; weak at status upkeep | Built the plan and its governed mode (plan line 14); status then drifted into dated bullets (T2); the dashboard needed a separate build script (`/mnt/project-files/pm/build_pm_data.py`) |
| `ce-handoff` | **Helped** | Eight handoffs in one schema; resume via `/ce-handoff resume` (2026-12-07 handoff) |
| `ce-compound` | **Helped** | One solution doc per close, used by later sprints |
| `ce-doc-review` | **Helped**, at reduced depth | 12 fixes at the S6 close; often a reduced reviewer set |
| `ce-code-review` | **Helped**, at reduced depth | Found the double derate (S6); cross-model pass usually skipped |
| `ce-plan` | **Helped for sub-plans**; costly | The S5 sub-plan (`2026-11-16-001`, `ce-unified-plan/v1`) ran as S5.0 to S5.6; its `SKILL.md` alone is 109 KB |
| `ce-brainstorm` | **Helped when used**; little used in Theme N | Wing-incidence brainstorm avoided a plan (S7); nine plans repo-wide give it as their `product_contract_source` |
| `ce-setup` | **Low evidence** | Mentioned only in the plan's 2026-11-07 "not installed" note |
| `compounded` | **Low evidence** | One mention in the plan (§4, step 3) |
| `openfoam-cfd` | **Did not prevent the S7 faults** | The v1912 function-object abort and the gmsh boundary-layer default were found by diagnosis, then written as solution docs |

**Skill availability.** The `ce-*` skills were added to SecureControllers on 2026-09-15, but on
2026-11-07 they were "not installed in this environment" (plan §4). The library existed; it was
not indexed into the session. That is the gap the project instruction "index the skills in
SecureControllers so they can be called in any repo" closes. On 2026-12-15, 42 skills are
installed in `~/.claude/skills`, 31 of them `ce-*`.

## 7. Actions

| # | Action | Owner | Type |
| --- | --- | --- | --- |
| A1 | Adopt the one-`Current status`-block rule for plan sprint sections (companion learning) | Agent, on owner approval | Process |
| A2 | Rewrite the Theme N sprint sections of the plan into current-status plus history; delete the stale "not installed" note | Agent, on owner approval with an impact assessment (plan §9, "Tracking") | Plan edit |
| A3 | Add a `supersedes:` field to `ce-handoff/v1` handoffs | Agent, on owner approval | Skill edit: SecureControllers PR, manifest regeneration, then refresh the installed copy in `~/.claude/skills` |
| A4 | Define `sprint-close`'s lean tier, including which mechanical steps run on a Sonnet or Haiku subagent, and add a usage line to its handoff | Agent, on owner approval | Skill edit: as A3 |
| A5 | Decide whether to split `airframe/wings-nacelles/WBS.md` | Owner | Decision |
| A6 | Review and merge PR #327 (keep PRs small) | Owner | Review |
| A7 | Approve the date-stamp fix: `--check` ignores the date line (proposed default), or drop the stamp | Owner | Decision |

**Status, 2026-12-15 (later the same day).** The owner approved A5 and asked that A1 to A7 be enforced for future themes. Each action is now carried by a rule and, where a tool can check it, a gate:

- A1: plan §4 rule 6 and `docs/SPRINT_GOVERNANCE.md` §2; gate `tools/check_plan_status.py` (pre-commit and CI).
- A2: Theme N sprint sections S2, S4, S5 and S6 rewritten as one current-status line plus a verbatim history; the "not installed" note replaced by the sprint-close tier table in plan §4.
- A3 and A4: SecureControllers PR #26 (`ce-handoff` `supersedes:`, first-read list and usage line; `sprint-close` lean and full tiers with model routing). Plan §4 and `docs/SPRINT_GOVERNANCE.md` §§1, 3 and 4 carry the weekly window (reset Saturday, usually spent by Monday).
- A5: `airframe/wings-nacelles/WBS.md` split into four files (785, 1,187, 1,580 and 543 lines; open and closed totals unchanged); gate `tools/check_wbs_size.py` (cap 1,600 lines).
- A6: the PR #327 learning is carried on this branch; gate `tools/check_pr_size.py` (CI job `pr-size`, 20 commits or 40 non-generated files, `size-exception` label to override).
- A7: done in the tool rather than in `--check`: `tools/gen_todo_from_wbs.py` keeps the old date when nothing else changed.

## 8. Open and unverified

- Token figures are ESTIMATES from file sizes; no session usage data was available.
- Session counts are lower bounds from commit trailers and handoffs.
- The skill verdicts rest on what the records say; sessions that used a skill without recording
  it are not counted.
