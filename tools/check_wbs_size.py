#!/usr/bin/env python3
"""check_wbs_size.py -- no federation WBS.md file grows past its line cap; split it first.

Rule (root AGENTS.md §10, docs/WBS_FEDERATION.md; Theme N lessons learned, action A5): a WBS.md
in the federation (tools/gen_todo_from_wbs.py PAIRS) shall stay at or under CAP lines.  A file
over the cap is split by section into child folders, each with its own WBS.md/TODO.md pair, and
the parent keeps a split index (see airframe/wings-nacelles/WBS.md).  The ~500-line target in
docs/WBS_FEDERATION.md is when to plan a split; CAP is the hard stop.

Files that were already over the cap on 2026-12-15 are listed in GRANDFATHERED with a ceiling
(their length that day plus GRACE lines).  They may shrink but not pass the ceiling: split them
before adding more.

Usage:
    python3 tools/check_wbs_size.py            # every federation WBS.md
    python3 tools/check_wbs_size.py --help
Exit 0 when every file is within its limit, 1 otherwise.

Dependencies: Python 3.10+ standard library only.

Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP
AI note: Written by Claude (Anthropic, Claude Opus 5.5) under the author's direction, 2026-12-15.
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gen_todo_from_wbs import PAIRS  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
CAP = 1600
GRACE = 100
#: Over the cap on 2026-12-15: ceiling = that day's length + GRACE.  Shrink only.
GRANDFATHERED: dict[str, int] = {
    "avionics/WBS.md": 2232 + GRACE,
    "airframe/fuselage-mid/WBS.md": 1737 + GRACE,
}


def limit_for(rel: str) -> int:
    return GRANDFATHERED.get(rel, CAP)


def check(repo: Path = ROOT, pairs: tuple[str, ...] = PAIRS) -> list[str]:
    """Return one message per file over its limit."""
    out: list[str] = []
    for rel in pairs:
        path = repo / rel
        if not path.exists():
            continue
        n = len(path.read_text(encoding="utf-8").splitlines())
        lim = limit_for(rel)
        if n > lim:
            out.append(f"{rel}: {n} lines > limit {lim}; split it by section into child "
                       "WBS.md/TODO.md pairs with a split index (docs/WBS_FEDERATION.md)")
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0], epilog=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.parse_args(argv)
    failures = check()
    for msg in failures:
        print(f"FAIL  {msg}")
    if failures:
        return 1
    print(f"ok    every federation WBS.md is within its line limit (cap {CAP})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
