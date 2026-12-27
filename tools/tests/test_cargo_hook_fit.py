# License: MIT — see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""Tests for tools/cargo_hook_fit.py (gravity cargo hook)."""
import sys
from pathlib import Path

import pytest
import trimesh

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cargo_hook_fit as h  # noqa: E402


def test_gate_passes(monkeypatch):
    monkeypatch.setattr(sys, "argv", ["cargo_hook_fit.py"])
    assert h.main() == 0


def test_tension_shuts_and_wider_is_stronger():
    # virtual work: more opening gives the line more leverage on the claws
    assert 0 < h.grip_force(25.0, 1.0) < h.grip_force(40.0, 1.0)


def test_high_friction_stops_the_knob_opening_the_claws(monkeypatch):
    monkeypatch.setattr(h, "MU", 1.2)
    assert h.opening_margin(h.TH_CLOSED) < 1.5


def test_a_flat_socket_does_not_lock(monkeypatch):
    monkeypatch.setattr(h, "SOCK_HALF", 80.0)
    assert h.lock_slip(h.theta_for(h.NECK_R)) > 0
    monkeypatch.setattr(h, "socket", lambda: {"r_mouth": 60.0})
    monkeypatch.setattr(h, "seat", lambda th: {"apex_z": 5.0})
    assert h.lock_slip(h.theta_for(h.NECK_R)) > h.KNOB_R - h.NECK_R


@pytest.mark.parametrize("name, poly", [("arm", h.arm_outline), ("link", h.link_outline),
                                        ("spacer", h.spacer_outline)])
def test_published_stl_matches_the_outline(name, poly):
    mesh = trimesh.load(h.STL_DIR / f"cargo_hook_{name}.stl")
    assert mesh.is_watertight
    assert mesh.volume == pytest.approx(poly().area * h.T, rel=1e-3)
