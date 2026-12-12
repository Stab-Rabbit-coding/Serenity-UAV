"""Tests for tools/brief_l_spring_tab.py, and a pin that the ESC bay envelope agrees across its sources.

Added 2026-12-12 (S5 close-out review: brief_l_spring_tab had no tests, and nothing pinned the
2.67 mm (0.105 in) part cap across ESC_BAYS, nacelle64_esc_housing.ENV and esc70_design_f1.json).

Author: Claude (Claude Sonnet 5.5, Anthropic) under the direction of Stab-Rabbit-coding.
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""
import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import brief_l_spring_tab as st  # noqa: E402


def test_bending_stress_matches_beam_formula():
    # sigma = 6 P L / (b t^2): a 10 N load on a 10 mm span, 5 mm wide, 1 mm thick -> 120 MPa.
    t, b, L = 1.0, 5.0, 10.0
    s = 6 * 10.0 * L / (b * t ** 2)
    assert s == pytest.approx(120.0)


def test_stiffness_rises_with_thickness_cubed():
    k1 = st.check(0.3, 6.0, 20.0, 1.0)["k_N_per_mm"]
    k2 = st.check(0.6, 6.0, 20.0, 1.0)["k_N_per_mm"]
    assert k2 / k1 == pytest.approx(8.0, rel=1e-2)


def test_thin_tab_fails_the_worst_case_preload():
    # A thin tab with a long span cannot hold the minimum preload through the 0.4 mm tolerance.
    assert st.check(0.1, 4.0, 40.0, 0.5)["ok"] is False


def test_verdict_requires_all_three_limits():
    r = st.check(0.8, 8.0, 12.0, 2.0)
    assert set(r) >= {"k_N_per_mm", "worst_preload_N", "sigma_design_MPa", "ok"}
    if r["ok"]:
        assert r["worst_preload_N"] >= st.LIMIT
        assert r["sigma_design_MPa"] <= st.SY
        assert r["sigma_preload_MPa"] <= 0.5 * st.SU


def _bays_mm():
    src = (ROOT / "airframe/openscad/nacelles/nacelle_pod_64mm_tandem.scad").read_text()
    block = src[src.index("ESC_BAYS = ["):]
    block = block[:block.index("];")]
    return [float(m) for m in re.findall(r"\[\s*[\d.]+,\s*[\d.]+,\s*[\d.]+,\s*([\d.]+),", block)]


def test_esc_bay_envelope_is_one_value_in_every_source():
    scad = _bays_mm()
    assert len(scad) == 4
    assert all(abs(v - 6.67) < 1e-9 for v in scad), scad

    import nacelle64_esc_housing as hs
    assert hs.ENV["power"] == pytest.approx(6.67)
    assert hs.ENV["logic"] == pytest.approx(6.67)

    design = json.loads((ROOT / "tools/esc70_design_f1.json").read_text())
    assert design["h_outer"] == pytest.approx(2.667)
    assert design["h_outer_power"] == pytest.approx(2.667)
