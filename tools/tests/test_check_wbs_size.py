"""Unit tests for tools/check_wbs_size.py (synthetic trees; action A5).

Author: Claude Opus 5.5 (Anthropic) for S. Griffing, 2026-12-15.
License: MIT — see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import check_wbs_size as cws  # noqa: E402


def _write(tmp_path: Path, rel: str, lines: int) -> None:
    path = tmp_path / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("x\n" * lines, encoding="utf-8")


def test_file_at_cap_passes_and_over_cap_fails(tmp_path):
    _write(tmp_path, "a/WBS.md", cws.CAP)
    _write(tmp_path, "b/WBS.md", cws.CAP + 1)
    msgs = cws.check(tmp_path, ("a/WBS.md", "b/WBS.md", "missing/WBS.md"))
    assert len(msgs) == 1 and msgs[0].startswith("b/WBS.md")


def test_grandfathered_file_uses_its_ceiling(tmp_path):
    rel = "avionics/WBS.md"
    ceiling = cws.GRANDFATHERED[rel]
    _write(tmp_path, rel, ceiling)
    assert cws.check(tmp_path, (rel,)) == []
    _write(tmp_path, rel, ceiling + 1)
    assert len(cws.check(tmp_path, (rel,))) == 1


def test_live_federation_passes():
    assert cws.check() == []
