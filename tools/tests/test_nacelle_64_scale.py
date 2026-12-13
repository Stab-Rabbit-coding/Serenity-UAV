"""Regression tests for tools/nacelle_64_scale.py (S5 F0/F1 nozzle layout switch, 2026-11-29).

Author: Claude (Claude Opus 5.5, Anthropic) under the direction of Stab-Rabbit-coding.
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import nacelle_64_scale as n  # noqa: E402


def _fresh(monkeypatch, layout=None):
    n.values.cache_clear()
    if layout is None:
        monkeypatch.delenv("P64_NOZ_LAYOUT", raising=False)
    else:
        monkeypatch.setenv("P64_NOZ_LAYOUT", layout)
    return n.values()


def test_default_layout_is_f1(monkeypatch):
    """S5 flip (2026-12-06): F1 is the default; F0 stays selectable."""
    v = _fresh(monkeypatch)
    assert v["P64_NOZ_LAYOUT"] == "F1"
    assert v["P64_Z_NOZ"] == pytest.approx(160.25)
    assert v["P64_Z_NOZ_F0"] == pytest.approx(166.25 * v["P64_A"])
    assert v["PIVOT_Z_64"] == pytest.approx(v["PIVOT_Z_64_F1"])


def test_f0_override(monkeypatch):
    v = _fresh(monkeypatch, "F0")
    assert v["P64_Z_NOZ"] == pytest.approx(166.25 * v["P64_A"])
    assert v["P64_Z_NOZ_F0"] == pytest.approx(v["P64_Z_NOZ"])
    assert v["PIVOT_Z_64"] == pytest.approx(v["PIVOT_Z_64_F0"])
    n.values.cache_clear()


def test_bad_layout_rejected(monkeypatch):
    with pytest.raises(ValueError):
        _fresh(monkeypatch, "F2")
    n.values.cache_clear()


def test_ternary_translation():
    assert n._py('A == "F1" ? 1 : 2') == '(1) if (A == "F1") else (2)'
    assert n._py("1.5 * K") == "1.5 * K"


def test_ternary_strings_and_nesting():
    """Code review P2-3: '?' / ':' inside strings, and nested ternaries."""
    assert eval(n._py('"a:b" == "a:b" ? 1 : 2')) == 1
    assert eval(n._py('"x?" == "y" ? 1 : 2')) == 2
    assert eval(n._py('1 > 2 ? 10 : 2 > 1 ? 20 : 30')) == 20
    assert eval(n._py('1 < 2 ? (3 > 4 ? 5 : 6) : 7')) == 6
    assert eval(n._py('(1) + (2 > 1 ? 3 : 4)')) == 4


def test_get_is_numeric_and_layout_is_string(monkeypatch):
    _fresh(monkeypatch)
    assert isinstance(n.get("P64_Z_NOZ"), float)
    assert n.layout() == "F1"
    with pytest.raises(TypeError):
        n.get("P64_NOZ_LAYOUT")
    n.values.cache_clear()
