"""Tests for tools/gen_ga_drawings.py view geometry and dimension formatting.

License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
AI note: Written by Claude (Anthropic, Claude Opus 5.5), 2026-12-19 (issue #334).
"""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import gen_ga_drawings as ga  # noqa: E402


def test_principal_views_are_third_angle():
    """Port profile has the bow on the left; neighbours share their adjacent edge."""
    right = {n: ga.view_basis(v)[0] for n, v in ga.ORTHO.items()}
    assert np.allclose(right["PORT"], (0, 1, 0))      # aft to the right, bow left
    assert np.allclose(right["FRONT"], (1, 0, 0))     # port edge faces the PORT view
    assert np.allclose(right["REAR"], (-1, 0, 0))     # port edge on its left, next to PORT
    assert np.allclose(right["STBD"], (0, -1, 0))     # aft edge on its left, next to REAR
    assert np.allclose(right["TOP"], (0, 1, 0))
    assert np.allclose(right["BOTTOM"], (0, 1, 0))


def test_iso_views_are_true_isometric():
    """Eight views, each 35.26 deg above or below the horizon."""
    views = ga.iso_views()
    assert len(views) == 8
    for view in views.values():
        _, _, look = ga.view_basis(view)
        assert abs(abs(np.degrees(np.arcsin(look[2]))) - ga.ISO_TILT) < 1e-6


def test_dual_dimension_format():
    """Inches first, millimeters in brackets."""
    assert ga.fmt(25.4) == "1.00 [25.4]"


def test_scale_choice():
    """Largest standard scale that fits."""
    assert ga.choose_scale(254.0, 254.0, 5.0, 5.0) == 1 / 2
    assert ga.scale_label(1 / 4) == "1:4"
