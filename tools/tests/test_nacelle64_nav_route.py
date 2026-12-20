"""Unit tests for tools/nacelle64_nav_route.py (route geometry; no meshes or OpenSCAD needed).

Author: Claude Opus 5.5 (Anthropic) for S. Griffing, 2026-12-19.
License: MIT — see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""

import sys
import tempfile
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import nacelle64_nav_route as nv  # noqa: E402


def test_route_bend_radius_meets_three_bores():
    rb, _ = nv.min_bend(nv.pod_side_path())
    assert rb >= nv.R_MIN


def test_route_ends_at_the_emitter_on_the_nav_groove():
    end = nv.pod_side_path()[-1]
    assert np.allclose(end, [-nv.NAV_GROOVE_R, 0.0, nv.NAV_LIGHT_Z], atol=1e-6)


def test_lune_fits_between_feeds_and_spar_wall():
    assert nv.lune_gap_to_feeds_mm() > 0.0
    assert nv.wall_gap_mm() > 0.0


def test_spar_side_twists_with_the_pod_and_stays_wing_fixed_far_end():
    p0, p90 = nv.spar_side_path(0.0, x_fuse=200.0), nv.spar_side_path(90.0, x_fuse=200.0)
    assert np.allclose(p0[0], p90[0])                       # wing-fixed end does not move
    # pod end at X0 + 6 is the tilt-0 point turned by rot_x(-90) about the axis: -Y -> +Z offset
    assert np.allclose(p90[-1], [nv.X0 + 6.0, 0.0, nv.PZ - nv.LUNE_Y], atol=1e-6)


def test_negative_control_centre_void_route_would_fail_the_lune_check(monkeypatch):
    monkeypatch.setattr(nv, "LUNE_Y", -2.0)     # inside the feed group: must not pass
    assert nv.lune_gap_to_feeds_mm() < 0.0


def test_generated_scad_is_current():
    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "p.scad"
        nv.write_scad(nv.pod_side_path(), out)
        assert out.read_text() == nv.PATH_SCAD.read_text(), \
            "regenerate: tools/nacelle64_nav_route.py --write-scad"
