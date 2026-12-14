---
title: "Keep PRs small: one PR per work item or owner decision, merged as soon as CI is green"
date: 2026-12-14
category: workflow-issues
module: "git workflow — long-lived theme branches (Theme-N-S2-S6) shared by parent and child agent sessions"
problem_type: workflow_issue
component: development_workflow
severity: high
applies_when:
  - "a theme branch has an open PR and more work items are about to be pushed onto it"
  - "a parent session and a child session both push to the same branch"
  - "a PR passes about 20 commits or about 40 files, not counting baked or regenerated outputs"
  - "a second owner decision or WBS item is about to land on a PR that already carries one"
related_components:
  - .githooks
  - docs/handoffs
tags: [pull-request, pr-size, branching, squash-merge, parallel-sessions, baked-outputs]
---

# Keep PRs small: one PR per work item or owner decision

## Context

On 2026-12-14 the owner had to step in and ask for the Theme N PR to be merged "so it doesn't get too
big". PR #326 (branch `Theme-N-S2-S6`) had grown to 67 commits, 138 files and about +743,000 /
−160,000 lines before it was squash-merged. The same branch had already produced PR #321, which had
to be split after the fact into PRs #322, #323 and #324 for the same reason.

Three things made it grow:

- **Two sessions on one branch.** The parent session and a child session both pushed every work item
  (sweep groups, briefs, trunnion redesign, flight envelope, WBS edits) onto the one long-lived
  branch, so the open PR collected unrelated changes.
- **Generated outputs inflate the diff.** Baked STLs, regenerated cards, ledgers and indexes add
  hundreds of thousands of lines per re-bake, so line count stops meaning anything and reviewers lose
  track of the source change.
- **No size trigger.** Nothing in the workflow said when to stop and merge, so the PR stayed open
  until someone noticed its size.

## Guidance

- **One PR per work item.** A work item is one WBS item, one owner decision, or one brief with its
  implementation. Open the PR as soon as the first commit is pushed, and merge it as soon as CI is
  green and the item is closed.
- **Size triggers mean stop and merge, or split.** Any one of these is enough:
  - more than about 20 commits;
  - more than about 40 files, not counting baked or regenerated outputs;
  - a second owner decision or WBS item on the same PR.
- **Never let parallel sessions stack unrelated work on one PR branch.** Give each session its own
  short-lived branch from main, or hand off ownership of the branch explicitly. Pushing a second
  stream of work onto another session's open PR is the failure.
- **Baked and generated outputs ride with the source change that produced them,** in the same PR, so
  every PR is self-consistent and its gates (`auw_ledger --check`, `check_bom_mesh_sync`, STL
  validation) pass on its own.
- **After a merge, restart the branch from main.** Squash-merge when CI is green, then reset the
  branch to the new main. A force-with-lease push is safe when the branch holds only merged history:
  confirm the branch tree is identical to main first (`git diff <old-head> origin/main` empty). The
  next PR then starts empty.

## Why This Matters

- A huge PR cannot be reviewed. The owner cannot see which change an owner decision produced, and a
  regression hides among unrelated re-bakes.
- Splitting after the fact (#321 → #322–#324) costs a session of rework, and the split PRs still
  arrive at once.
- A long-open branch collects rebase conflicts on generated files (`docs/OPERATORS_MANUAL.md`,
  `PROJECT_INDEX.md`, `current-specification/auw_ledger.json`), each needing a regenerate-and-continue
  cycle on every push.

## When to Apply

- Before pushing: check the open PR's commit and file count. If a trigger has fired, merge or split
  first, or open a new branch for the next item.
- When a parent session hands work to a child session: agree which branch each one pushes to.
- When the owner approves a decision: that decision's implementation is its own PR.

## Examples

Before (2026-12-14): one branch, `Theme-N-S2-S6`, carried two sprints of sweep items, three decision
briefs, the trunnion I-C + R-E redesign with re-bakes, the flight-envelope regeneration and the
MASS-02 record. The result was PR #326, 67 commits and 138 files, merged only on the owner's request.

After: PR #326 squash-merged on green CI, then the branch was reset to main and force-pushed with
lease. Following this guidance, the queued work (the MASS-01 retroactive review, the 2-D wing-section
RANS study, the hardware fixes and the exploded diagrams) becomes one PR per item:

```bash
# after a PR merges (only merged history on the branch)
git fetch origin main <branch>
git diff <old-head> origin/main --stat     # must be empty before resetting
git checkout -B <branch> origin/main
git push --force-with-lease=<branch>:<old-head> -u origin <branch>
```
