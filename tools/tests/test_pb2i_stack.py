# License: MIT — see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""PB2-I stack heights follow the measured source, and the gate catches a drifted layout."""
import copy
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pb2i_stack as p  # noqa: E402


def test_heights():
    d = p.load()
    assert abs(p.pb2_side(d) - 12.81) < 1e-9
    assert abs(p.stack("TACCO", d) - 21.05) < 1e-9
    assert abs(p.stack("Pilot", d) - 24.06) < 1e-9


def test_gate_passes_and_can_fail():
    d, c = p.load(), p.load(p.NONFO)
    assert all(ok for _, ok in p.checks(d, c))
    low = copy.deepcopy(c)
    low["stack"]["pb2_max_height"] = 8.0
    assert not all(ok for _, ok in p.checks(d, low))
