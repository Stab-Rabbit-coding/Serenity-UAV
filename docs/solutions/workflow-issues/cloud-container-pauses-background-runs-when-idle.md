---
title: Cloud session container pauses background solver runs while the agent is idle
date: 2026-12-15
category: workflow-issues
applies_when: Running a long background job (CFD, FEA, a long build) from a Claude Code cloud session and ending the turn to wait for it.
tags: [openfoam, cloud-session, background-jobs]
---

## Problem

A `nohup simpleFoam &` run was left to finish while the agent ended its turn
and set a check-in for 40 minutes later. At the check-in the solver had
advanced only about 50 iterations, and the container clock still read the
time of the last turn (`uptime` about 1 min). The container is suspended
between turns, so background work does not advance while the session is idle.

## Fix

Keep the turn open with a blocking wait of up to 10 minutes per call, for
example `timeout 590 bash -c 'while pgrep simpleFoam >/dev/null; do sleep 30; done'`.
Then print a one-line progress summary. Each wait costs only a few tokens. A
12-case, 3,000-iteration RANS sweep took about 12 waits.

## Check next time

Before scheduling a check-in for a long background job, compare `date` and
`uptime` across two turns. If the clock did not advance, use blocking waits
instead of check-ins.
