"""Regression tests for hull-frame placement of nacelle-local source meshes.

License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import bake_hull_frame as bake  # noqa: E402


def test_stage2_cartridge_station_is_baked_into_hull_frame():
    name = "EDF2Cartridge64_Port"
    source = np.zeros((1, 3, 3))

    actual = bake.transform_triangles(
        source, bake.COMPONENTS[name][1], bake.LOCAL_TRANSFORMS[name]
    )

    px, py, pz, *_ = bake.COMPONENTS[name][1]
    expected = np.tile((px, py + bake._STAGE2_Z, pz), (1, 3, 1))
    np.testing.assert_allclose(actual, expected, atol=1e-9)


def test_port_bellcrank_uses_mirrored_center_and_rotation():
    name = "NozzleServoBellcrank64_Port"
    source = np.zeros((1, 3, 3))
    local_rotation, local_center = bake.LOCAL_TRANSFORMS[name]

    actual = bake.transform_triangles(
        source, bake.COMPONENTS[name][1], bake.LOCAL_TRANSFORMS[name]
    )

    px, py, pz, qx, qy, qz, qw = bake.COMPONENTS[name][1]
    hull_center = bake.quat_to_matrix(qx, qy, qz, qw) @ local_center
    expected = np.tile((px + hull_center[0], py + hull_center[1],
                        pz + hull_center[2]), (1, 3, 1))
    np.testing.assert_allclose(actual, expected, atol=1e-9)
    assert local_center[0] == -bake._BELLCRANK_CENTER[0]
    assert not np.allclose(local_rotation, bake._rot_z(bake._BELLCRANK_PHI))
