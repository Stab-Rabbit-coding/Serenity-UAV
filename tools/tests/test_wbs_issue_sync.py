"""Tests for tools/wbs_issue_sync.py tag parsing."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import wbs_issue_sync as w  # noqa: E402


def test_open_and_done_items_parse():
    text = ("- [ ] **FOO-1** do a thing (GH #5)\n"
            "  - [x] BAR-2 done thing (GH #5) (GH #6)\n"
            "- [ ] no tag here\n"
            "prose (GH #9) is not an item\n")
    got = list(w.parse(text, "X/WBS.md"))
    assert got == [(5, False, "FOO-1", "X/WBS.md:1"),
                   (5, True, "BAR-2", "X/WBS.md:2"),
                   (6, True, "BAR-2", "X/WBS.md:2")]


def test_star_prefix_id():
    got = list(w.parse("- [ ] ★ OBSERVER-EDGE-DRC — x (GH #273)\n", "WBS.md"))
    assert got[0][2] == "OBSERVER-EDGE-DRC"
