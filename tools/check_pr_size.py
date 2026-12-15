#!/usr/bin/env python3
"""check_pr_size.py -- a pull request stays one work item: about 20 commits and 40 source files.

Rule (docs/solutions/workflow-issues/keep-prs-small-one-pr-per-work-item.md and
docs/SPRINT_GOVERNANCE.md; Theme N lessons learned, action A6): one PR per work item or owner
decision, merged as soon as CI is green.  A PR that passes MAX_COMMITS commits or MAX_FILES
changed files, not counting generated or baked outputs, shall be merged or split.  The owner can
allow an exception by adding the PR label ``size-exception``.

Usage:
    python3 tools/check_pr_size.py --base origin/main --head HEAD --commits 7
    python3 tools/check_pr_size.py --base origin/main --commits 7 --labels size-exception
    python3 tools/check_pr_size.py --help
Exit 0 when within the limits (or excepted), 1 when over.

Dependencies: Python 3.10+ standard library and git on PATH.

Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP
AI note: Written by Claude (Anthropic, Claude Opus 5.5) under the author's direction, 2026-12-15.
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""

from __future__ import annotations

import argparse
import fnmatch
import subprocess
import sys

MAX_COMMITS = 20
MAX_FILES = 40
EXCEPTION_LABEL = "size-exception"

#: Generated or baked outputs: they ride with their source change and do not count.
GENERATED = (
    "PROJECT_INDEX.md",
    "ARCHIVE_INDEX.md",
    "tools/index_tags.json",
    "TODO.md",
    "*/TODO.md",
    "docs/OPERATORS_MANUAL.md",
    "current-specification/auw_ledger.json",
    "*.stl",
    "*.STL",
    "*.tar.gz",
    "*.tar.xz",
    "*.png",
    "*.svg",
    "*.gbr",
    "*.drl",
)


def is_generated(path: str) -> bool:
    return any(fnmatch.fnmatch(path, pat) for pat in GENERATED)


def changed_files(base: str, head: str) -> list[str]:
    out = subprocess.run(["git", "diff", "--name-only", f"{base}...{head}"],
                         check=True, capture_output=True, text=True).stdout
    return [line for line in out.splitlines() if line.strip()]


def evaluate(files: list[str], commits: int, labels: list[str]) -> tuple[bool, list[str]]:
    """Return (ok, messages) for a PR's changed files, commit count and labels."""
    source = [f for f in files if not is_generated(f)]
    msgs = [f"{commits} commits (limit {MAX_COMMITS}); {len(source)} source files "
            f"(limit {MAX_FILES}; {len(files) - len(source)} generated not counted)"]
    over = commits > MAX_COMMITS or len(source) > MAX_FILES
    if over and EXCEPTION_LABEL in labels:
        msgs.append(f"over the limit, allowed by the '{EXCEPTION_LABEL}' label")
        return True, msgs
    if over:
        msgs.append("over the limit: merge what is done, or split into one PR per work item "
                    f"(owner may add the '{EXCEPTION_LABEL}' label)")
    return not over, msgs


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0], epilog=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base", required=True, help="base ref, e.g. origin/main")
    ap.add_argument("--head", default="HEAD", help="head ref (default HEAD)")
    ap.add_argument("--commits", type=int, required=True, help="commits in the PR")
    ap.add_argument("--labels", default="", help="comma-separated PR labels")
    args = ap.parse_args(argv)
    labels = [x.strip() for x in args.labels.split(",") if x.strip()]
    ok, msgs = evaluate(changed_files(args.base, args.head), args.commits, labels)
    for msg in msgs:
        print(("ok    " if ok else "FAIL  ") + msg)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
