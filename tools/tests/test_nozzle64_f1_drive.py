"""Regression tests for the F1-B nozzle drive tools (code review test gaps, S5 2026-12-06).

Covers tools/nozzle64_f1_drive.py (solver and geometry gates that need no render),
tools/nozzle64_f1b_search.py (lug station) and tools/servo_thermal_standoff.py (thermal path).
The render-backed gates (OML, ESC webs) run in CI through the tools themselves.

Author: Claude (Claude Opus 5.5, Anthropic) under the direction of Stab-Rabbit-coding, per
AGENTS.md AI attribution.  License: MIT (SPDX-License-Identifier: MIT)
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import nozzle64_f1_drive as f  # noqa: E402
import nozzle64_f1b_search as s  # noqa: E402
import servo_thermal_standoff as th  # noqa: E402


@pytest.fixture(scope="module")
def k():
    return f.solve(f.DESIGN)


def test_solver_is_monotonic_and_away_from_dead_centre(k):
    assert k["monotonic"]
    for key in ("dc_out", "dc_in", "dc_horn"):
        assert np.min(k[key]) >= 20.0, key       # the tool's >= 20 deg dead-centre gate


def test_servo_sweep_within_cm07_travel(k):
    assert k["servo_sweep_deg"] <= 115.0       # the design limit the horn length holds


def test_push_only_and_link_lengths_constant(k):
    assert np.all(np.sum(k["ur"] * k["TC"], 1) > 0)
    rod = np.linalg.norm(k["O"] - k["B"], axis=1)
    link = np.linalg.norm(k["I"] - k["H"], axis=1)
    assert np.ptp(rod) < 1e-6 and np.ptp(link) < 1e-6


def test_moving_parts_clear_the_case_and_bosses(k):
    """Every moving group clears the CM07 case + lugs and the floor pedestals (CLR 0.6 included)."""
    d = f.DESIGN
    c = np.repeat(k["C"][None], f.N, 0)
    del c  # the bellcrank is checked as the printed 3 mm plate (plate_points), 2026-12-07
    groups = [(f.plate_points(k), 0.6),
              (f.seg(k["O"], k["B"] - 1.8 * k["ur"], 10), 1.6), (k["O"], 2.9), (k["I"], 2.9)]
    for p, clr in groups:
        assert not np.any(f.in_box(p, k["S0"], d["servo_az_deg"], clr))
        assert not np.any(f.in_lugs(p, k["S0"], d["servo_az_deg"], clr))
        assert not np.any(f.in_bosses(p, k["S0"], d["servo_az_deg"], clr, ext_on=False))


def test_servo_corners_are_sixteen_points_outside_floor(k):
    pts = f.servo_corners(k["S0"], f.DESIGN["servo_az_deg"])
    assert pts.shape == (16, 3)
    assert np.min(np.hypot(pts[:, 0], pts[:, 1])) >= f.FLOOR - 1e-6


def test_lug_forward_end_meets_k1_limit():
    assert s.lug_fwd_z(f.DESIGN) >= 116.6 - 1e-6   # Brief K: forward lug at or aft of Z 116.6


def test_thermal_wall_monotonic():
    """Thicker PA CF wall -> hotter case; a pad lowers it (Brief D, NAC-64-SERVO-THERMAL)."""
    t_thin = th.case_temp(0.45, 1.0e-3, 40.0, th.H_HOVER_OUT)
    t_thick = th.case_temp(0.45, 3.0e-3, 40.0, th.H_HOVER_OUT)
    assert t_thick > t_thin
    assert th.case_temp(0.45, 1.0e-3, 40.0, th.H_HOVER_OUT, pad=True) < t_thin
