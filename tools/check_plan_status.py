#!/usr/bin/env python3
"""check_plan_status.py -- each plan sprint carries one current-status line; older ones are history.

Rule (root AGENTS.md §10, docs/SPRINT_GOVERNANCE.md; Theme N lessons learned, action A1):
inside a sprint section of any ``docs/plans/*.md`` plan, at most one dated status bullet may stand
outside a ``**History**`` bullet, and it shall be the ``**Current status (YYYY-MM-DD): ...**``
bullet.  A session that closes or resumes a sprint replaces that bullet and moves the old text,
indented, under ``- **History** (newest first):``.

A sprint section starts at a line such as ``**S5 — Nozzle servo drive.**`` or
``### S33 — L1 audit`` and ends at the next sprint marker or the next ``##``/``###`` heading.
A dated status bullet is any list item that opens with a bold ``Status``, ``Current status`` or
``Open`` label followed by a date, for example ``- **Status 2026-12-05 (sprint close): ...**``.

Usage:
    python3 tools/check_plan_status.py                 # every plan in docs/plans/
    python3 tools/check_plan_status.py PLAN.md ...     # named plans
    python3 tools/check_plan_status.py --help
Exit 0 when every sprint section passes, 1 when any fails (each failure is listed).

Dependencies: Python 3.10+ standard library only.

Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP
AI note: Written by Claude (Anthropic, Claude Opus 5.5) under the author's direction, 2026-12-15.
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLANS = ROOT / "docs" / "plans"

SPRINT = re.compile(r"^(?:#{2,4}\s+|\*\*)(S\d+(?:\.\d+)?)\s+[—-]")
HEADING = re.compile(r"^#{2,3}\s+")
STATUS = re.compile(
    r"^(\s*)- (?:\[[ xX]\] )?\*\*(Current status|Status|Open(?=,))[^*\n]*?\d{4}-\d{2}-\d{2}"
)
HISTORY = re.compile(r"^(\s*)- \*\*History\*\*")


@dataclass
class Failure:
    path: Path
    sprint: str
    line: int
    reason: str

    def __str__(self) -> str:
        try:
            rel = self.path.relative_to(ROOT)
        except ValueError:
            rel = self.path
        return f"{rel}:{self.line}: {self.sprint}: {self.reason}"


def check_text(text: str, path: Path) -> list[Failure]:
    """Return every sprint section in ``text`` that breaks the one-current-status rule."""
    failures: list[Failure] = []
    sprint: str | None = None
    start = 0
    found: list[tuple[int, str]] = []
    history_indent: int | None = None

    def close() -> None:
        if sprint is None:
            return
        if len(found) > 1:
            lines = ", ".join(str(n) for n, _ in found)
            failures.append(Failure(path, sprint, start,
                                    f"{len(found)} dated status bullets outside History "
                                    f"(lines {lines}); keep one Current status, move the rest"))
        elif found and found[0][1] != "Current status":
            failures.append(Failure(path, sprint, found[0][0],
                                    f"status bullet is labelled '{found[0][1]}'; "
                                    "use '**Current status (YYYY-MM-DD): ...**'"))

    for n, line in enumerate(text.splitlines(), start=1):
        marker = SPRINT.match(line)
        if marker or HEADING.match(line):
            close()
            sprint = marker.group(1) if marker else None
            start, found, history_indent = n, [], None
            continue
        if sprint is None:
            continue
        hist = HISTORY.match(line)
        if hist:
            history_indent = len(hist.group(1))
            continue
        indent = len(line) - len(line.lstrip(" "))
        if history_indent is not None and line.strip() and indent <= history_indent:
            history_indent = None       # left the History block
        if history_indent is not None:
            continue
        status = STATUS.match(line)
        if status:
            found.append((n, status.group(2)))
    close()
    return failures


def check_files(paths: list[Path]) -> list[Failure]:
    out: list[Failure] = []
    for path in paths:
        out.extend(check_text(path.read_text(encoding="utf-8"), path))
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0], epilog=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("plans", nargs="*", type=Path, help="plan files (default: docs/plans/*.md)")
    args = ap.parse_args(argv)
    paths = args.plans or sorted(PLANS.glob("*.md"))
    failures = check_files(paths)
    for failure in failures:
        print(f"FAIL  {failure}")
    if failures:
        print(f"{len(failures)} sprint section(s) need one Current status line "
              "(docs/SPRINT_GOVERNANCE.md)")
        return 1
    print(f"ok    {len(paths)} plan(s): every sprint section has at most one current status")
    return 0


if __name__ == "__main__":
    sys.exit(main())
