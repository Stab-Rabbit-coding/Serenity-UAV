"""Unit tests for tools/check_pr_size.py (action A6).

Author: Claude Opus 5.5 (Anthropic) for S. Griffing, 2026-12-15.
License: MIT — see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import check_pr_size as cps  # noqa: E402


def test_generated_outputs_do_not_count():
    files = ["PROJECT_INDEX.md", "airframe/wings-nacelles/TODO.md", "airframe/stls/a.stl",
             "tools/x.py"]
    ok, msgs = cps.evaluate(files, 3, [])
    assert ok and "1 source files" in msgs[0]


def test_too_many_commits_fails_unless_labelled():
    ok, _ = cps.evaluate(["a.py"], cps.MAX_COMMITS + 1, [])
    assert not ok
    ok, msgs = cps.evaluate(["a.py"], cps.MAX_COMMITS + 1, [cps.EXCEPTION_LABEL])
    assert ok and "allowed" in msgs[-1]


def test_too_many_source_files_fails():
    files = [f"docs/f{i}.md" for i in range(cps.MAX_FILES + 1)]
    ok, _ = cps.evaluate(files, 1, [])
    assert not ok


def test_at_the_limits_passes():
    files = [f"docs/f{i}.md" for i in range(cps.MAX_FILES)]
    ok, _ = cps.evaluate(files, cps.MAX_COMMITS, [])
    assert ok
