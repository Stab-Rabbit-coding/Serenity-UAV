# License: MIT — see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""Belly pocket for the stowed cargo hook: the gate passes, and its checks can fail."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
pytest.importorskip("trimesh")
pytest.importorskip("manifold3d")
import cargo_hook_stow_fit as stow  # noqa: E402


def results(solids):
    return {n: (v <= lim if op == "<=" else v >= lim) for n, v, op, lim in stow.checks(solids)}


def test_gate_passes():
    assert all(results(stow.solids()).values())


def test_tub_is_one_closed_body():
    tub = stow.solids()["tub"]
    assert tub.is_watertight
    assert len(tub.split(only_watertight=False)) == 1


def test_hook_moved_into_the_wall_fails(monkeypatch):
    solids = stow.solids()
    monkeypatch.setattr(stow, "PIVOT", (stow.PIVOT[0] - 1.5, stow.PIVOT[1]))
    assert not results(solids)["stowed hook overlaps the tub, mm3"]


def test_shallow_pocket_lets_the_hook_show(monkeypatch):
    monkeypatch.setattr(stow, "HOOK_Z", -0.5)
    assert not results(stow.solids())["hook below the skin, mm"]
