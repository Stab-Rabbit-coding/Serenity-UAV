"""Unit tests for tools/check_plan_status.py (synthetic plans; action A1).

Author: Claude Opus 5.5 (Anthropic) for S. Griffing, 2026-12-15.
License: MIT — see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import check_plan_status as cps  # noqa: E402

P = Path("plan.md")

GOOD = """## 6. Sprints

**S5 — Nozzle drive.** Needs OD-8.

- **Current status (2026-12-12): CLOSED.** Handoff: x.md. Blocks: none.
- **History** (newest first):
    - **Status 2026-12-07 (sprint close):** build done.
    - **Status 2026-12-05 (sprint close):** S5 open.
- Exit: all seven criteria.

**S6 — Wings.** Needs OD-9.

- Exit: wings watertight.
"""

BAD_TWO = """**S5 — Nozzle drive.** Needs OD-8.

- **Status 2026-12-05 (sprint close): S5 open.**
- [x] **Status 2026-12-12: S5 COMPLETE.**
"""

BAD_LABEL = """### S33 — L1 audit

- **Status 2026-12-01:** started.
"""

NESTED_OPEN = """**S6 — Wings.** Needs OD-9.

- **Current status (2026-12-15): OPEN.** Blocks: SPAR-20-ALLOW.
- Exit: wings.
  - **Open, 2026-12-13 sprint close (`x.md`).** old.
"""


def test_good_plan_passes():
    assert cps.check_text(GOOD, P) == []


def test_two_status_bullets_fail():
    fails = cps.check_text(BAD_TWO, P)
    assert len(fails) == 1 and "2 dated status bullets" in fails[0].reason


def test_single_old_style_status_fails_on_label():
    fails = cps.check_text(BAD_LABEL, P)
    assert len(fails) == 1 and fails[0].sprint == "S33" and "Current status" in fails[0].reason


def test_nested_open_bullet_outside_history_counts():
    fails = cps.check_text(NESTED_OPEN, P)
    assert len(fails) == 1 and "2 dated status bullets" in fails[0].reason


def test_text_outside_any_sprint_is_ignored():
    text = "## Goal\n\n- **Status 2026-11-08:** approved.\n- **Status 2026-11-16:** C added.\n"
    assert cps.check_text(text, P) == []


def test_main_exit_codes(tmp_path):
    good = tmp_path / "good.md"
    bad = tmp_path / "bad.md"
    good.write_text(GOOD, encoding="utf-8")
    bad.write_text(BAD_TWO, encoding="utf-8")
    assert cps.main([str(good)]) == 0
    assert cps.main([str(bad)]) == 1
