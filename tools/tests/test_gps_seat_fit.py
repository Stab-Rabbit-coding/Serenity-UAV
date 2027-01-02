"""tools/gps_seat_fit.py: the seat height follows the roof, and the receiver check can fail."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import gps_seat_fit as g  # noqa: E402


def test_seat_on_a_flat_and_a_sloped_roof():
    part = g.PARTS["SAM-M10Q, 1 in board"]
    flat = g.seat_z(lambda p: np.full(len(p), 240.0), 20.0, 390.0, part)
    assert np.isclose(flat, 240.0 - part[3])
    # a slope makes the outboard edge govern, so the seat drops
    sloped = g.seat_z(lambda p: 240.0 - 0.5 * (p[:, 0] - 20.0), 20.0, 390.0, part)
    assert sloped < 240.0 - part[3]


def test_receiver_check_finds_the_node_beside_it(monkeypatch):
    import cargo_duct_layout_fit as clf
    monkeypatch.setattr(clf, "cavity", lambda y: (np.ones((clf.NX, clf.NZ), bool), 0))
    assert g.receiver_clear() == []
    monkeypatch.setattr(g, "RECEIVER_AT", (12.0, 381.0, 199.0))
    assert "node N4 FC3" in g.receiver_clear()
