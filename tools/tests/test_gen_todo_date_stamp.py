"""Unit tests for the TODO.md date stamp in tools/gen_todo_from_wbs.py (action A7).

A re-run on a later UTC date with no open-item change must not count as drift; a real
content change must still refresh the stamp.

Author: Claude Opus 5.5 (Anthropic) for S. Griffing, 2026-12-15.
License: MIT — see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import gen_todo_from_wbs as gt  # noqa: E402

WBS = """# Sub
## 1 Section
- [ ] first open item
- [x] closed item
"""

PREAMBLE = "# Sub — TODO\n\n**Last updated:** {date} (generated)\n\n---\n"


def _pair(tmp_path: Path, wbs_text: str) -> tuple[Path, Path]:
    wbs = tmp_path / "WBS.md"
    todo = tmp_path / "TODO.md"
    wbs.write_text(wbs_text, encoding="utf-8")
    todo.write_text(PREAMBLE.format(date="2026-12-14"), encoding="utf-8")
    todo.write_text(gt.render_todo(wbs, todo, "2026-12-14"), encoding="utf-8")
    return wbs, todo


def test_new_date_without_content_change_is_not_drift(tmp_path):
    wbs, todo = _pair(tmp_path, WBS)
    old = todo.read_text(encoding="utf-8")
    assert gt.regenerate(wbs, todo, "2026-12-15") == old
    assert gt.main([str(wbs), "--check"]) == 0


def test_content_change_refreshes_the_stamp(tmp_path):
    wbs, todo = _pair(tmp_path, WBS)
    wbs.write_text(WBS + "- [ ] second open item\n", encoding="utf-8")
    new = gt.regenerate(wbs, todo, "2026-12-15")
    assert "**Last updated:** 2026-12-15" in new
    assert "second open item" in new


def test_existing_stamp_reads_the_date(tmp_path):
    assert gt.existing_stamp(PREAMBLE.format(date="2026-12-14")) == "2026-12-14"
    assert gt.existing_stamp("# no stamp\n\n---\n") is None
