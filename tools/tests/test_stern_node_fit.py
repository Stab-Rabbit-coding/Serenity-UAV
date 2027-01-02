"""Simon's node in the aft neck: in line with the air, and its load path."""
import json
import re
import sys
from pathlib import Path

import trimesh

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cargo_duct_layout_fit as cdl  # noqa: E402
import nonfo_simon_fit as nonfo  # noqa: E402
import stern_node_fit as t  # noqa: E402


def test_board_is_not_an_air_dam():
    """Thinnest across the air, and the neck keeps the owner's floor at every station."""
    b = t.board(nonfo.load_contract()).bounding_box()
    dx, dy, dz = b[3] - b[0], b[4] - b[1], b[5] - b[2]
    assert dx < min(dy, dz)
    shell = trimesh.load(t.AFT)
    parts = [t.board(nonfo.load_contract()), *(t.to_man(trimesh.load(p)) for p in t.OUT.values())]
    assert min(t.air(y, shell, t.outline(parts, y)) for y in (450, 482, 506)) >= cdl.A_STREAM_MIN


def test_scad_holes_match_the_board_contract():
    holes = re.search(r"^HOLES = (.*);", t.SCAD.read_text(encoding="utf-8"), re.M)
    assert holes is not None
    assert json.loads(holes.group(1)) == nonfo.load_contract()["holes"]["xy"]


def test_strength_has_margin_and_scales_with_mass():
    mesh = trimesh.load(t.OUT["carrier"])
    one, two = t.strength(mesh, 50.0), t.strength(mesh, 100.0)
    assert all(abs(b[1] - 2 * a[1]) < 1e-6 for a, b in zip(one, two))
    c = nonfo.load_contract()
    grams = nonfo.stack_mass(c) - c["mass_g"]["pouch"]["g"]
    assert all(s <= allow for _, s, allow in t.strength(mesh, grams))
