"""generate_roof_rebuild.py: canonical outside, inside the roof edge, ribs where hangers bolt."""
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
g = pytest.importorskip("generate_roof_rebuild")


def test_fit_passes_and_a_seat_past_the_roof_edge_fails(monkeypatch):
    assert all(ok for _, _, ok in g.fit())
    monkeypatch.setattr(g, "SEAT", (39.5, 362.0))
    assert not g.fit()[0][2]


def test_lid_outer_face_is_the_canonical_skin():
    lid = g.to_mesh(g.lid())
    o, u, v, n = g.frame()
    q = o + np.array([[0, 0], [8, 9], [-8, -9], [10, -12]]) @ np.array([u, v])
    hit, idx, _ = lid.ray.intersects_location(np.c_[q[:, :2], np.full(len(q), 300.0)],
                                              np.tile([0.0, 0.0, -1.0], (len(q), 1)))
    top = np.array([hit[idx == i, 2].max() for i in range(len(q))])
    assert np.allclose(top, g.skin()(q[:, :2]), atol=0.05)


def test_ribs_stay_inside_the_skin_and_meet_the_hangers():
    rib = g.rib_add() - g.rib_cut()
    assert (rib - g.body()).volume() < 1.0
    assert abs(rib.bounding_box()[2] - g.RIB_Z) < 0.01
    scad = (g.ROOT / "airframe/openscad/fuselage/cargo/cargo_node_hanger.scad").read_text("utf-8")
    assert f"SX = [{g.SCREW_X[0]}, {g.SCREW_X[1]}]" in scad
    assert f"SY = [{g.SCREW_Y[0]}, {g.SCREW_Y[1]}]" in scad


def test_board_and_module_miss_lid_rim_and_opening_walls():
    board, module = g.board()
    for part in (g.lid() - g.prism(40, 40, g.board_top() - 9, g.board_top() + 0.01), g.seat_add()):
        assert (board ^ part).volume() < 0.01
        assert (module ^ part).volume() < 0.01
