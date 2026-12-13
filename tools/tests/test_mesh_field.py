"""Tests for tools/mesh_field.py and the drive tool's web sampling.

Added 2026-12-05 (code review: no tests for the drive gates).

Author: Claude (Claude Opus 5.5, Anthropic) under the direction of Stab-Rabbit-coding.
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""
import sys
from pathlib import Path

import numpy as np
import pytest
import trimesh

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mesh_field import CAP, MeshField  # noqa: E402


def _exact(mesh, p):
    return -trimesh.proximity.signed_distance(mesh, p)  # trimesh is positive inside


def _l_prism():
    """An L-shaped prism: one concave edge (no boolean backend needed)."""
    v2 = np.array([[0, 0], [8, 0], [8, 3], [3, 3], [3, 6], [0, 6]], float) - [4, 3]
    tri = np.array([[0, 1, 2], [0, 2, 3], [0, 3, 4], [0, 4, 5]])
    return trimesh.creation.extrude_triangulation(v2, tri, height=4.0)


@pytest.mark.parametrize("shape", ["box", "L"])
def test_signed_distance_matches_exact(shape):
    m = trimesh.creation.box([10, 6, 4]) if shape == "box" else _l_prism()
    assert m.is_watertight
    f = MeshField(m, max_edge=0.25)
    lo, hi = m.bounds[0] - 3, m.bounds[1] + 3
    p = np.random.default_rng(0).uniform(lo, hi, (2000, 3))
    ex, d = np.clip(_exact(m, p), -CAP, CAP), f(p)  # the field reads +/-CAP beyond CAP
    wrong = np.sign(d) != np.sign(ex)
    assert not np.any(wrong & (np.abs(ex) > 0.05))
    assert np.max(np.abs(d - ex)) <= f.err_mm  # exact unless the nearest face is not a candidate


def test_convex_edge_sign():
    """Past a convex edge the nearest centroid can face away; the sign must still be outside."""
    f = MeshField(trimesh.creation.box([2, 2, 2]), max_edge=0.25)
    p = np.array([[1.5, 1.2, 0.0], [1.05, 3.0, 0.3], [0.9, 0.9, 0.0]])
    d = f(p)
    assert d[0] > 0 and d[1] > 0 and d[2] < 0


def test_crop_keeps_large_faces():
    """A face crossing the crop box with no vertex inside must survive the crop."""
    m = trimesh.creation.box([40, 40, 2])
    f = MeshField(m, box=[[-1, -1, 0], [1, 1, 3]], max_edge=0.25)
    assert f(np.array([[0.0, 0.0, 2.0]]))[0] == pytest.approx(1.0, abs=f.err_mm)


def test_box_surface_pitch_and_extent():
    import nozzle64_f1_drive as d

    p = d._box_surface([0, 0, 0], [3, 2, 1], h=0.5)
    assert p.min(0) == pytest.approx([0, 0, 0]) and p.max(0) == pytest.approx([3, 2, 1])
    # every face sampled: each point lies on a face
    on = np.isclose(p, 0).any(1) | np.isclose(p, [3, 2, 1]).any(1)
    assert on.all()
    # pitch: the largest gap along x on the z = 0 face is <= h
    xs = np.unique(np.round(p[np.isclose(p[:, 2], 0)][:, 0], 6))
    assert np.max(np.diff(xs)) <= 0.5 + 1e-9
