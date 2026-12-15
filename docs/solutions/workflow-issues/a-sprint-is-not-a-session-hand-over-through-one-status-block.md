---
title: "A sprint is not a session: hand over through one current-status block, not dated plan bullets"
date: 2026-12-15
category: workflow-issues
module: "docs/plans/ sprint sections; docs/handoffs/; WBS.md federation"
problem_type: workflow_issue
component: development_workflow
severity: high
applies_when:
  - "a sprint in a docs/plans/ plan runs over more than one agent session"
  - "a session closes out and writes a handoff, or a new session resumes a sprint"
  - "a plan sprint section has more than one dated Status bullet"
  - "two agent sessions push to the same branch or the same tool directory"
related_components:
  - docs/plans/2026-11-07-001-feat-rev-u-completion-execution-plan.md
  - docs/handoffs/
  - airframe/wings-nacelles/WBS.md
  - docs/THEME_N_LESSONS_LEARNED_2026-12-15.md
tags: [sprint, handoff, turnover, session, plan-status, token-cost, theme-n]
---

## Context

The Rev U plan sized every sprint as "one session under the 5-hour token cap", 7 points of
planned scope (`docs/plans/2026-11-07-001-feat-rev-u-completion-execution-plan.md` §4). Theme N
did not run that way. S5 ran from 2026-11-28 to 2026-12-12 and wrote three handoffs
(2026-11-28, 2026-12-05, 2026-12-07); S6 wrote two (2026-12-13, 2026-12-14) and its exit is
still open. Each session that resumed a sprint appended a new dated `Status` bullet to the plan
instead of replacing the old one.

By the Theme N close, the S5 section of the plan held four dated status blocks out of
chronological order (2026-12-05 "S5 open", 2026-12-12 "S5 COMPLETE", 2026-12-07 "exit stays
open", 2026-11-16 "Indexed"). A resuming session had to read past the stale 2026-12-05 "S5 open" bullet
to learn that S5 was closed, in a section of about 80 lines. The same pattern hit the handoffs: the plan's status line says the 2026-11-11
handoff "is superseded, and the S2 status lines below are the current source", so the
handoff a session would read first was the wrong one.

The cost is paid in tokens on every resume. The Theme N read set is large: root `AGENTS.md`
19 KB, the plan 55 KB, `airframe/wings-nacelles/WBS.md` 324 KB (4,038 lines, against the
federation's ~500-line split guide in `AGENTS.md` §10), and `docs/THEME_N_DECISION_BRIEFS.md`
2,183 lines.

Parallel sessions made it worse. On 2026-12-14 the owner's original session and a project
thread both pushed to the wing-section RANS work: one added `forces.py` while another wrote
`post.py` for the same job (the owner removed `forces.py`), and two solver work-arounds were
pushed and then reverted because they hid a mesh fault. Long-lived branches also grew PRs too
large to review: #281 was split into #283 to #286, and #321 into #322 to #324.

## Guidance

1. **Size a sprint in sessions, and say so.** Keep the three-point estimate (the plan already
   gives Est. in sessions). Treat "one sprint = one session" as a target, not an assumption.
   When a sprint passes its most-likely estimate, record a re-plan line rather than silently
   continuing.
2. **Keep one `Current status` block per sprint, and replace it.** Move each superseded status
   bullet into the sprint's dated history list, below the current block. The first lines under
   a sprint heading answer three questions: open or closed, what blocks the exit, and which
   handoff is the current one.
3. **Make the handoff's first-read list the resume contract.** The S7 handoff
   (`docs/handoffs/2026-12-15-S7-wing-section-rans.md`, "Next sprint first read") is the model:
   three items, each a file and a section. A new session reads those and the owning WBS item,
   and greps the rest.
4. **Name superseded handoffs in the new handoff**, not only in the plan: a `supersedes:` list
   in its frontmatter, so no earlier record is edited (a proposed addition to the
   `ce-handoff/v1` schema).
5. **One session owns one branch and one tool directory at a time.** When a second session is
   needed, give it its own branch and a disjoint file set, and name the owner of each file in the
   handoff. Merge on green, one PR per work item (see the pending learning in PR #327).
6. **Read large records by section, not whole.** Grep the WBS item ID, then read that block.
   Split a WBS past the federation guide.

## Why This Matters

Every resume pays for the stale text it must read past. Theme N's sprints ran over many
sessions (eight handoffs between 2026-11-11 and 2026-12-15), so that cost was paid many times.
A wrong first read is worse than a slow one: a session that trusts a superseded status line can
redo or undo finished work. The reverted RANS work-arounds and the duplicate force integrator
were both turnover failures, not engineering failures.

## When to Apply

- At every sprint close and every resume of a multi-session sprint.
- Whenever a plan sprint section gains its second dated `Status` bullet.
- Before starting a second agent session on work that already has an open branch.

## Examples

Before (plan S5 section, abridged, as written by successive sessions):

```text
- Status 2026-12-05 (sprint close): S5 open. ...
- [x] Status 2026-12-12: S5 COMPLETE. ...
- Status 2026-12-07 (sprint close): S5 build work done; the exit stays open ...
- Indexed 2026-11-16 (owner): ...
```

After:

```text
**Current status (2026-12-12): CLOSED.** Every exit criterion verified (evidence list below).
Current handoff: docs/handoffs/2026-12-07-S5-f1-flip-esc-cap-brief-m.md. Blocks: none.

History (newest first):
- 2026-12-07: build work done; exit owner-gated ...
- 2026-12-05: S5 open ...
- 2026-11-16: sub-plan indexed ...
```

The theme-wide recap that produced this learning is
`docs/THEME_N_LESSONS_LEARNED_2026-12-15.md`.
