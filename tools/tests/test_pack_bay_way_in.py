#!/usr/bin/env python3
"""test_pack_bay_way_in.py -- the battery tray and the pack hatch frame can be fitted, in order.

Usage:  python3 -m pytest tools/tests/test_pack_bay_way_in.py -q     (about 40 s)

Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP
AI note: Written by Claude (model: Claude Opus 5.6, Anthropic) under the author's
         direction, 2026-12-28, per AGENTS.md section 3 AI attribution.
License: MIT (SPDX-License-Identifier: MIT)
"""
import sys
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))
pytest.importorskip("manifold3d")
import gen_bay_a_fwd_mounts as g  # noqa: E402
import generate_pack_hatch as p  # noqa: E402
import pack_bay_way_in as w  # noqa: E402

if not Path(g.HULL_OUT).exists():
    pytest.skip("unpack the merged hatch hull first", allow_module_level=True)


@pytest.fixture(scope="module")
def order():
    return w.steps()


@pytest.fixture(scope="module")
def hull():
    return w.to_man(w.trimesh.load(g.HULL_OUT))


def test_tray_seats_without_touching_the_skin(order, hull):
    assert (order[3][1] ^ hull).volume() < w.TOUCH


def test_tray_goes_in_past_the_rails(order, hull):
    _, tray, before, _, pivot = order[3]
    fixed = hull
    for part in before[2:]:                                  # socket and both rails
        fixed = fixed + part
    path = [(0, a, z, d, 0, 0) for a, z, d in p.TRAY_IN[:5]]          # the tight part
    assert w.worst(tray, fixed, path, pivot)[0] < w.TOUCH


def test_tray_would_not_pass_a_rail_joined_to_the_aft_bar(order):
    """Why the frame is three pieces: with the bar in place the tray has no way."""
    _, tray, _, _, pivot = order[3]
    path = [(0, a, z, d, 0, 0) for a, z, d in p.TRAY_IN]
    assert w.worst(tray, order[4][1], path, pivot)[0] > 100 * w.TOUCH


def test_every_path_ends_outside(order):
    assert all(w.is_out(part, path, pivot) for _, part, _, path, pivot in order)
