# SPDX-License-Identifier: MIT
"""Tests for tools/fdm_materials.py (FDM-U1): values match TDS SL-TE-WI-108 A/1 [REF-MAT-019]."""
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import fdm_materials as fm  # noqa: E402


def test_tds_values_verbatim():
    m = fm.PA12_CF
    assert (m["rho_g_cc"], m["tensile_ult_mpa"], m["flex_strength_mpa"], m["flex_mod_mpa"]) == (
        1.08, 86.0, 160.0, 5800.0)
    assert m["tensile_mod_mpa"] is None


def test_density_and_knockdown():
    assert fm.rho_g_mm3() == pytest.approx(1.08e-3)
    assert fm.design("tensile_ult_mpa") == pytest.approx(43.0)
    assert fm.design("tensile_ult_mpa", z_loaded=False) == 86.0


def test_missing_tensile_modulus_falls_back_to_flexural():
    assert fm.design("tensile_mod_mpa", z_loaded=False) == 5800.0
