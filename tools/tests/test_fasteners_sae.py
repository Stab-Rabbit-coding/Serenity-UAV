"""Tests for tools/fasteners_sae.py, the Python view of airframe/openscad/fasteners_sae.scad.

Added 2026-12-12 with the SAE conversion (AGENTS.md: all fasteners SAE).

Author: Claude (Claude Opus 5.5, Anthropic) under the direction of Stab-Rabbit-coding.
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from fasteners_sae import NEAREST, TABLE, fs  # noqa: E402

IN = 25.4


def test_verified_1_72_tap_drill_is_no_53():
    # American Fastener tap-drill chart (Brief L): No. 53 = 0.0595 in.
    assert fs("1-72").tap == pytest.approx(0.0595 * IN)


def test_major_diameters_follow_the_numbered_series():
    # ASME numbered sizes: major = 0.060 + 0.013 * N in.
    for n, size in ((0, "0-80"), (1, "1-72"), (2, "2-56"), (3, "3-48"), (4, "4-40"),
                    (6, "6-32"), (8, "8-32"), (10, "10-32")):
        assert fs(size).major == pytest.approx((0.060 + 0.013 * n) * IN, abs=1e-6), size
    assert fs("1/4-20").major == pytest.approx(0.250 * IN)


def test_owner_nearest_size_map():
    assert NEAREST == {"M1.6": "0-80", "M2": "2-56", "M2.5": "3-48", "M3": "4-40",
                       "M4": "8-32", "M5": "10-32", "M6": "1/4-20"}
    assert fs("M3") == fs("#4-40")


@pytest.mark.parametrize("size", sorted(TABLE))
def test_hole_ordering_is_physical(size):
    f = TABLE[size]
    assert f.tap < f.major < f.close <= f.clear     # tap under, clearance over the thread
    assert f.insert > f.major                      # an insert's bore takes its OD, not the thread
    assert f.shcs_d > f.clear and f.button_d > f.clear
    assert f.nut_af > f.major
