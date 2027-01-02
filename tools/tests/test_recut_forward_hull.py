#!/usr/bin/env python3
"""test_recut_forward_hull.py -- the recut hull's belly panel and its land agree with each other.

Usage:  python3 -m pytest tools/tests/test_recut_forward_hull.py -q     (about 20 s)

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
trimesh = pytest.importorskip("trimesh")
import recut_forward_hull as recut  # noqa: E402


@pytest.fixture(scope="module")
def land():
    return recut.belly_add() - recut.belly_cut()


def test_panel_file_is_one_flush_solid():
    m = trimesh.load(recut.PANEL_OUT)
    assert m.is_watertight and m.body_count == 1
    assert m.bounds[0][2] == pytest.approx(recut.panel.OUT_Z, abs=0.01)


def test_panel_clears_the_land_and_every_screw_has_plastic(land):
    lid = recut.roof.to_man(trimesh.load(recut.PANEL_OUT))
    assert (lid ^ land).volume() < 0.01
    assert len(recut.screws()) == 9                     # as engraved and as in the BOM
    for s in recut.screws():
        ring = recut.rod(s.nut() / 2, 1.0, 48).translate([s.x, s.y, recut.LO + 0.2])
        bore = recut.rod(recut.fs(s.size).clear / 2, 1.0, 48).translate([s.x, s.y, recut.LO + 0.2])
        seat = ring - bore
        assert (seat ^ land).volume() > 0.97 * seat.volume()
        assert (bore ^ land).volume() < 0.05 * bore.volume()


def test_no_land_where_the_observer_swings_past(land):
    x0, y0, x1, y1 = recut.SWING.bounds
    swing = recut.box(x0, x1, y0, y1, recut.LO, recut.LO + recut.PAD_T)
    assert (swing ^ land).volume() < 0.01


def test_screw_count_matches_the_engraving():
    assert f"REMOVE {len(recut.screws())} SCREWS" in recut.MARK_SCAD.read_text(encoding="utf-8")
