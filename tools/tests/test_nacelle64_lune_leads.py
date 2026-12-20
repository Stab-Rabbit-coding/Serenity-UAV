"""Unit tests for tools/nacelle64_lune_leads.py (NAC-64-SERVO-PAIR option A).

Geometry of the generated lead paths only: no meshes or OpenSCAD needed.  The full planner
(voxel routing against the live pod SCAD) and the assembly check run outside pytest.

Author: Claude Opus 5.5 (Anthropic) for S. Griffing, 2026-12-20.
License: MIT — see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import nacelle64_lune_leads as ll  # noqa: E402


def test_three_leads_one_per_free_lune():
    leads, _ = ll.load_paths()
    assert set(leads) == set(ll.LEADS)
    lunes = {ll.LEADS[n][0] for n in leads}
    assert lunes == {"ventral", "fore", "aft"}        # dorsal lune is the nav lead's


def test_each_lead_starts_in_its_own_lune_at_the_spar_mouth():
    leads, _ = ll.load_paths()
    for name, pts in leads.items():
        _, dy, dz = ll.LEADS[name]
        start = pts[np.argmax(pts[:, 0])]               # outboard end, in the spar bore
        assert abs(start[1] - dy) < 0.3 and abs(start[2] - (ll.PZ + dz)) < 0.3, name


def test_bends_meet_three_bores():
    leads, _ = ll.load_paths()
    for name, pts in leads.items():
        assert ll.min_bend_mm(pts) >= ll.R_MIN, name


def test_leads_do_not_touch_each_other_in_the_pod():
    leads, _ = ll.load_paths()
    names = list(leads)
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            a, b = leads[names[i]], leads[names[j]]
            d = np.linalg.norm(a[:, None, :] - b[None, :, :], axis=2).min()
            assert d > ll.LEAD_OD_MAX, (names[i], names[j], d)


def test_negative_control_tight_corner_fails_the_bend_check():
    th = np.linspace(0.0, np.pi / 2, 60)
    arc = np.c_[3.0 * np.cos(th), 3.0 * np.sin(th), np.zeros_like(th)]   # R 3 mm < 7.2 mm
    assert ll.min_bend_mm(arc) < ll.R_MIN


def test_spar_side_twists_with_the_pod_and_stays_wing_fixed_far_end():
    _, dy, dz = ll.LEADS["SERVO-DATA"]
    p0, p90 = ll.spar_side_path(dy, dz, 0.0), ll.spar_side_path(dy, dz, 90.0)
    assert np.allclose(p0[0], p90[0])
    # pod end turned by rot_x(-90): +Y (ventral) offset -> -Z
    assert np.allclose(p90[-1], [ll.X0 + 6.0, 0.0, ll.PZ - dy], atol=1e-6)
