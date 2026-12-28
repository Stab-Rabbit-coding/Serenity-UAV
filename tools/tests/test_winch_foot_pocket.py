# License: MIT — see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""Starboard winch foot with the hook pocket: published mesh, neighbors, and the way out."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
CARGO = ROOT / "airframe/stls/fuselage/cargo"
sys.path[:0] = [str(ROOT / "tools"), str(CARGO)]
trimesh = pytest.importorskip("trimesh")
pytest.importorskip("manifold3d")
import cargo_hook_stow_fit as stow  # noqa: E402
import generate_cargo_mounts as gcm  # noqa: E402


@pytest.fixture(scope="module")
def foot():
    return trimesh.load(CARGO / "cargo_winch_pedestal_stbd.stl")


def overlap(a, b):
    return float(trimesh.boolean.intersection([a, b], engine="manifold").volume)


def test_published_mesh_is_current_and_one_body(foot):
    assert foot.is_watertight
    assert len(foot.split(only_watertight=False)) == 1
    assert foot.volume == pytest.approx(gcm.make_winch_pedestal_stbd().volume, rel=1e-4)


def test_flush_with_the_belly_outside(foot):
    assert foot.bounds[0][2] + gcm.AXLE_Z == pytest.approx(stow.BELLY_Z, abs=0.01)


def test_stowed_hook_fits(foot):
    place = gcm._T(0, -gcm.AXLE_Y, stow.BELLY_Z - gcm.AXLE_Z)
    for _, part in stow.stowed_hook():
        assert overlap(foot, gcm.moved(part, place)) < 0.05


def test_clear_of_the_fairlead(foot):
    fairlead = gcm.moved(trimesh.load(CARGO / "cargo_winch_fairlead.stl"),
                         gcm._T(0, -gcm.FAIRLEAD_DY, stow.BELLY_Z - gcm.AXLE_Z))
    assert overlap(foot, fairlead) < 0.01
    # negative control: 1 mm toward the fairlead shall be caught
    assert overlap(gcm.moved(foot, gcm._T(1.0, -1.0, 0)), fairlead) > 0.1
