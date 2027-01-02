"""gps_seat_fit.py: tilted antennas see more sky in a bank, and the receiver check can fail."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import gps_seat_fit as g  # noqa: E402


def test_tilted_pair_sees_more_sky_in_a_bank():
    flat, edge = g.sky(0.0, 30.0), g.sky(28.5, 30.0)
    assert edge[2] > flat[2] + 0.08
    assert edge[0] < flat[0]                     # the price: the low side antenna alone sees less
    assert np.isclose(g.sky(0.0, 0.0)[2], 1.0)


def test_receiver_check_finds_the_node_beside_it(monkeypatch):
    import cargo_duct_layout_fit as clf
    monkeypatch.setattr(clf, "cavity", lambda y: (np.ones((clf.NX, clf.NZ), bool), 0))
    assert g.receiver_clear() == []
    monkeypatch.setattr(g, "RECEIVER_AT", (12.0, 381.0, 199.0))
    assert "node N4 FC3" in g.receiver_clear()
