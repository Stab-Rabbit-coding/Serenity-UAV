"""Tests for tools/servo_cover_bosses.py (zone pick) and tools/brief_l_lug_wall.py (hole rays).

Added 2026-12-12 (S5 close-out review: these tools had no tests).  Render-backed parts (scan, wall
on a real pod) stay in the tools' own runs.

Author: Claude (Claude Opus 5.5, Anthropic) under the direction of Stab-Rabbit-coding.
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import brief_l_lug_wall as lw  # noqa: E402
import servo_cover_bosses as cb  # noqa: E402


def _grid(margin_fn):
    azs = np.arange(250.0, 310.1, 5.0)
    zs = np.arange(120.0, 160.1, 2.0)
    A, Z = np.meshgrid(azs, zs, indexing="ij")
    m = margin_fn(A, Z)
    return {"azs": azs, "zs": zs, "margin": m, "boss": m, "web": m, "edge": m,
            "r_in": np.full(A.shape, 40.0)}


def test_zones_pick_the_best_cell_in_each_zone():
    # margin peaks at az 300, z 158: the aft-upper zone must find exactly that cell.
    s = _grid(lambda A, Z: 2.0 - 0.01 * np.hypot(A - 300, Z - 158))
    z = cb.zones(s, (250.0, 310.0), (120.0, 160.0))
    assert set(z) == {"aft-lower", "aft-upper", "side-lower", "side-upper"}
    assert z["aft-upper"]["az"] == pytest.approx(300.0)
    assert z["aft-upper"]["z"] == pytest.approx(158.0)
    assert z["aft-upper"]["feasible_cells"] > 0


def test_zone_with_no_finite_margin_reports_null_not_infinity():
    s = _grid(lambda A, Z: np.where(A < 280, np.nan, 1.0))
    z = cb.zones(s, (250.0, 310.0), (120.0, 160.0))
    assert z["side-lower"]["margin_mm"] is None
    json.dumps(z)                       # strict JSON: no Infinity / NaN in the report


def test_hole_rays_are_symmetric_and_point_toward_the_case():
    rays = lw.hole_rays(depths=np.array([1.0, 2.0]))
    (n0, o0, u0), (n1, o1, u1) = rays
    assert (n0, n1) == ("fwd", "aft")
    # the two holes are 2 x HOLE_DZ apart along Z and each ray points toward the other
    assert o1[0, 2] - o0[0, 2] == pytest.approx(2 * lw.HOLE_DZ)
    assert u0[2] == 1.0 and u1[2] == -1.0
    # deeper samples sit further below the lug underside, at the same radius about the shaft
    r = [math.hypot(*p[:2]) for p in o0]
    assert r[0] != pytest.approx(r[1])
