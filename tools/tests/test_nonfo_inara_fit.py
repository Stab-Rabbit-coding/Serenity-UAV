# License: MIT — see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""Tests for tools/nonfo_inara_fit.py (Inara node: hull fit and shelf strength)."""
import sys
from pathlib import Path

import pytest
import trimesh

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import nonfo_inara_fit as nif  # noqa: E402


def test_section_modulus_of_a_plain_bar():
    bar = trimesh.creation.box(extents=[10.0, 50.0, 3.0])
    assert nif.section_modulus(bar, 1.0) == pytest.approx(10.0 * 3.0 ** 2 / 6.0)


def test_published_shelf_and_board_pass():
    assert nif.main() == 0


def test_a_thin_shelf_fails():
    shelf = trimesh.load(nif.SHELF, force="mesh")
    zc = shelf.bounds[1][2]
    shelf.vertices[:, 2] = zc + (shelf.vertices[:, 2] - zc) * 0.5
    assert max(s for _, s in nif.strength(shelf, 86.0)) > nif.ALLOW


def test_a_straight_slide_aft_hits_the_power_module():
    shelf = trimesh.load(nif.SHELF, force="mesh")
    empty = nif.clf.to_man(nif.clf.box(200, 201, 200, 201, 0, 1))
    worst, _ = nif.way_out(shelf, empty, path=((0, 0, 0), (30, 0, 0)))
    assert worst > 1.0


def test_the_way_out_clears_the_cradle_tray_and_power_module():
    shelf = trimesh.load(nif.SHELF, force="mesh")
    empty = nif.clf.to_man(nif.clf.box(200, 201, 200, 201, 0, 1))
    worst, pose = nif.way_out(shelf, empty)
    assert worst < 1.0, pose
