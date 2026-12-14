"""Regression test: the float32 weld in bake_hull_frame (CI STL validation, PR #326).

A rendered part can carry distinct vertices closer than float32 resolves at hull-frame
coordinates; the binary write merged them and left a non-manifold mesh
(nacelle_esc_cover_64mm_stbd_b_power.stl).  This builds the same failure on a tetrahedron.

License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import bake_hull_frame as bake  # noqa: E402

# Tetrahedron at hull-frame magnitudes (float32 spacing ~1.5e-5 mm near 200 mm).
A = np.array([200.0, 300.0, 100.0])
B = A + [10.0, 0.0, 0.0]
C = A + [0.0, 10.0, 0.0]
D = A + [0.0, 0.0, 10.0]
P = A + (B - A) * 1e-10          # on edge AB, 1e-9 mm from A: distinct in float64 only


def _split_tetra():
    # Faces outward (counter-clockwise from outside); edge AB is split at P.
    return np.array([
        [A, C, P], [P, C, B],        # face A-C-B split
        [A, P, D], [P, B, D],        # face A-B-D split
        [A, D, C],
        [B, C, D],
    ])


def test_split_tetra_is_closed_in_float64():
    _, inv = np.unique(_split_tetra().reshape(-1, 3), axis=0, return_inverse=True)
    assert bake._edge_use(inv.reshape(-1, 3)) == {2: 9}


def test_weld_removes_float32_slivers_and_stays_closed():
    out = bake.weld_float32(_split_tetra(), "tetra")
    assert out.shape == (4, 3, 3)
    _, inv = np.unique(out.reshape(-1, 3).astype(np.float32), axis=0, return_inverse=True)
    assert bake._edge_use(inv.reshape(-1, 3)) == {2: 6}
    # No written coordinate moves: every output vertex is a float32 input vertex.
    src = {tuple(v) for v in _split_tetra().reshape(-1, 3).astype(np.float32)}
    assert {tuple(v) for v in out.reshape(-1, 3).astype(np.float32)} <= src


def _tetra(a, b, c, d):
    return [[a, c, b], [a, b, d], [a, d, c], [b, c, d]]


def test_weld_refuses_to_break_a_closed_mesh():
    # Two closed tetrahedra whose edges AB and A'B' coincide in float32 only: the weld would give
    # an edge used by four faces, so the bake shall raise instead of publishing it.
    a2, b2 = A + [1e-10, 0.0, 0.0], B + [1e-10, 0.0, 0.0]
    t = np.array(_tetra(A, B, C, D) + _tetra(a2, b2, A - [0.0, 10.0, 0.0], A - [0.0, 0.0, 10.0]))
    _, inv = np.unique(t.reshape(-1, 3), axis=0, return_inverse=True)
    assert bake._edge_use(inv.reshape(-1, 3)) == {2: 12}
    with pytest.raises(RuntimeError, match="non-manifold"):
        bake.weld_float32(t, "two tetra")
