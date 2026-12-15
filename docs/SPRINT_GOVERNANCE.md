# Sprint, Handoff and PR Governance

License: CC BY-SA 4.0 — see LICENSES/CC-BY-SA-4.0 (SPDX-License-Identifier: CC-BY-SA-4.0)

**Author:** Steve Griffing, PE(CSE), CISSP-ISSEP, CPP (owner). Drafted by Claude (Anthropic,
Claude Opus 5.5) under the owner's direction, 2026-12-15.

**Status.** In force from 2026-12-15 for every theme, owner-approved ("Implement A1-A7 so that
they will be enforced for future themes. Approve A5."). The rules come from the Theme N lessons
learned, `docs/THEME_N_LESSONS_LEARNED_2026-12-15.md` §7, actions A1 to A7. Root `AGENTS.md` §10
points here; this file is the one home for these rules.

## 1. Weekly window

Agent work happens from Saturday, when the weekly token allowance resets, until it runs out,
usually Monday (owner, 2026-12-15).

- Plan each week's sprints to fit that window (plan §4 "Weekly window").
- Put heavy runs (renders, solvers) and owner-decision briefs early in the window, so the owner
  can decide before the allowance runs out.
- Close out at least the lean tier (§4 below) before the allowance runs low. A sprint still open
  at the end of the window closes early with honest carry-over and resumes the next Saturday from
  its handoff's first-read list.

## 2. One current status per sprint (A1, A2)

Each sprint section of a `docs/plans/` plan shall carry at most one dated status bullet outside
its history, and that bullet shall be the current status:

```markdown
**S5 — Nozzle servo drive implementation.** Needs OD-8.

- **Current status (2026-12-12): CLOSED.** All seven exit criteria verified. Last handoff:
  `docs/handoffs/2026-12-07-S5-f1-flip-esc-cap-brief-m.md`. Blocks: none.
- **History** (newest first):
    - **Status 2026-12-07 (sprint close):** ...
    - **Status 2026-12-05 (sprint close):** ...
```

- The current status answers three questions first: open or closed, what blocks the exit, and
  which handoff is current.
- A session that closes or resumes a sprint **replaces** the current-status bullet and moves the
  old text, unchanged and indented, to the top of the History list.
- When a sprint passes its most-likely estimate, add a one-line re-plan to the current status.
- **Gate:** `tools/check_plan_status.py` (pre-commit hook and CI) fails a sprint section with more
  than one dated `Status`, `Open,` or `Current status` bullet outside History, or with a single
  one that is not labelled `Current status`.

## 3. Handoffs (A3)

Handoffs live in `docs/handoffs/` and use the `ce-handoff/v1` frontmatter, plus these fields:

- `supersedes:` a list of the earlier handoff paths this one replaces. Earlier handoffs are never
  edited; a reader follows the newest file.
- A **Next sprint first read** section: three to five items, each a file plus a section or WBS
  item ID. The resuming session reads those and greps the rest.
- A **Usage** line: the tier run at close-out (lean or full), the model or models used, and the
  sessions the sprint has taken so far. This is the record the next recap measures.
- Hand work to a named branch and file set, never only to a session ID.

The `sprint-close` and `ce-handoff` skills (SecureControllers `.claude/skills/`) write these
fields.

## 4. Close-out tiers and model routing (A4)

`sprint-close` runs its six steps in one of two tiers. Never skip a step; choose the tier.

| Tier | When | What changes |
| --- | --- | --- |
| **Lean** (default inside the weekly window) | Every sprint close and every end-of-window stop | Each step runs inline at its narrowest scope: the doc review covers the plan and changed docs only; code review runs correctness plus project standards; no cross-model pass |
| **Full** | Theme close, and before a merge that closes a theme or an owner gate | Every reviewer persona the skills select, including the cross-model pass |

Model routing for both tiers:

- Design decisions, briefs, adversarial review and debugging: the session model (Opus).
- Mechanical steps: a Sonnet or Haiku subagent. These are index and TODO regeneration
  (`precommit_index.py`, `gen_todo_from_wbs.py`), lint fixes, the burndown run, the
  Operator's Manual sync, and PR body updates.

## 5. WBS size (A5)

- Plan a split when a federation `WBS.md` passes about 500 lines (`docs/WBS_FEDERATION.md`).
- **Gate:** `tools/check_wbs_size.py` (hook and CI) fails any federation `WBS.md` over 1,600
  lines. `avionics/WBS.md` and `airframe/fuselage-mid/WBS.md`, already over on 2026-12-15, are
  held to their length that day plus 100 lines, and may only shrink.
- Split by section into child folders, each with its own `WBS.md`/`TODO.md` pair. Keep a split
  index in the parent `WBS.md` that maps sections and item IDs to files. Move item IDs and text
  unchanged. Add the new pairs to `PAIRS` in `tools/gen_todo_from_wbs.py`. `wbs_burndown.py`
  matches items by ID, so `closed+` survives the move. The 2026-12-15 split of
  `airframe/wings-nacelles/WBS.md` is the worked example.

## 6. One PR per work item (A6)

- One PR per WBS item, owner decision, or brief with its implementation. Open it at the first
  push; merge it when CI is green
  (`docs/solutions/workflow-issues/keep-prs-small-one-pr-per-work-item.md`).
- **Gate:** the CI job "PR size (one work item)" runs `tools/check_pr_size.py`. It fails a PR over
  20 commits or 40 source files; generated and baked outputs are not counted. The owner may allow
  an exception with the PR label `size-exception`, then re-run the job.
- Two sessions never push to one branch; each gets its own branch and file set.

## 7. Generated TODO date stamp (A7)

`tools/gen_todo_from_wbs.py` changes a `TODO.md` "Last updated" stamp only when that file's
open-item content changes. A re-run on a later UTC date is no longer drift, so CI's `--check`
does not fail after midnight UTC. Tested in `tools/tests/test_gen_todo_date_stamp.py`.

## 8. Theme close and README refresh (owner, 2026-12-15)

- Every theme closes through the `theme-close` skill (SecureControllers
  `.claude/skills/theme-close/SKILL.md`), run after the last sprint's `sprint-close`. Its steps are
  the Theme N close-out tasks and checks: exit gates, burndown (`closed+` by identity against each
  `-n` target), the full CI check suite and `pytest`, specification roll-up, README refresh,
  lessons-learned recap (`docs/THEME_<X>_LESSONS_LEARNED_<date>.md`), `ce-doc-review`,
  `ce-code-review`, `ce-compound`, plan status, one handoff and the PR.
- **README rule.** At each theme close, the root `README.md` and every `README.md` in a directory
  the theme touched (and its parents) are brought up to date: status and specifications from the
  plan, work records and `current-specification/`, cited; images regenerated from current renders.
  A theme that ends blocked still refreshes its READMEs and names the blockers.
- A theme is closed only when the owner says so; until then the recap is titled "(in progress)".

