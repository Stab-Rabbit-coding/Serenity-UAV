#!/usr/bin/env python3
"""test_s9_placement_check.py -- the S9 parts clear each other, and the check can fail.

Usage:  python3 -m pytest tools/tests/test_s9_placement_check.py -q     (about 30 s)

Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP
AI note: Written by Claude (model: Claude Opus 5.6, Anthropic) under the author's
         direction, 2027-01-02, per AGENTS.md section 3 AI attribution.
License: MIT (SPDX-License-Identifier: MIT)
"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
pytest.importorskip("manifold3d")
import s9_placement_check as s9  # noqa: E402


@pytest.fixture(scope="module")
def placed():
    return s9.parts()


def test_no_part_overlaps_another(placed):
    assert not any(m.is_empty() for m in placed.values())
    assert [o for o in s9.overlaps(placed) if not s9.excuse(o[1], o[2], o[0])] == []


def test_a_moved_part_is_caught(placed):
    """The Observer frame as it was before 2027-01-02: 2.5 mm into the winch's flange."""
    moved = {"winch_pedestal_stbd": placed["winch_pedestal_stbd"],
             "Observer frame": placed["Observer frame"].translate([-2.5, 0, 0])}
    hits = s9.overlaps(moved)
    assert hits and not s9.excuse(hits[0][1], hits[0][2], hits[0][0])


def test_hull_excuse_covers_only_the_named_parts():
    assert s9.excuse("hull", "belly panel", 4000.0)
    assert not s9.excuse("hull", "twin_pack_tray", 1.0)
    assert not s9.excuse("GPS lid port", "GPS board port", 8.0)
