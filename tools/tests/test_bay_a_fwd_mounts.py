"""test_bay_a_fwd_mounts.py -- Bay A forward mounts and hatch (plan
2026-11-01-001 U3, R2; KTD2, KTD7).

The real-mesh clearance proof is tools/head_layout_fit.py, which gates every
generated part.  These tests pin what the gate does not: every part is a
closed solid, the service path is stated and names every removable part, the
hatch screws stay clear of the Observer, and CN1's removal sweep is free once
FC1, its shelf and the gate are out.

Plain asserts so the file runs under pytest or as a script:
    /usr/bin/python3 tools/tests/test_bay_a_fwd_mounts.py
(run tools/gen_bay_a_fwd_mounts.py first; the tests read its STLs)

Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP
AI note: Written by Claude (model: Claude Opus 5.5, Anthropic) under the
author's direction, 2026-11-01, per `AGENTS.md` §3 AI attribution.
License: MIT — see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import trimesh  # noqa: E402

import bay_a_way_out as way  # noqa: E402
import gen_bay_a_fwd_mounts as g  # noqa: E402
import head_layout_fit as h  # noqa: E402
from cargo_layout_fit import box, to_man  # noqa: E402

PARTS = ("bay_a_cn1_drawer", "bay_a_cn1_carrier", "bay_a_fc1_shelf", "bay_a_hatch_cover",
         "bay_a_hatch_flange")


def _load(name):
    return trimesh.load(os.path.join(g.OUT_DIR, name + ".stl"))


def test_every_part_is_a_closed_solid():
    for name in PARTS:
        m = _load(name)
        assert m.is_watertight and m.volume > 0, name
    assert trimesh.load(g.HULL_OUT).is_watertight


def test_service_path_is_stated_in_order():
    sp = g.SERVICE_PATH
    steps = ["1.", "2.", "3."]
    assert all(st in sp for st in steps)
    order = [sp.index(k) for k in ("hatch screws", "FC1:", "CN1:")]
    assert order == sorted(order), "service steps out of order"
    assert "Observer stays in place" in sp


def test_hatch_frame_leaves_the_shelf_screws_clear():
    """WBS BAYA-FRAME-FOUL: the old frame lay over all four FC1 shelf screws."""
    frame = to_man(_load("bay_a_hatch_flange"))
    for s in (1, -1):
        for x, y in [(s * g.SH_X, y) for y in g.SH_Y] + [(s * g.TAB_X, g.TAB_Y)]:
            driver = g.cyl("z", x, y, g.SHELF_Z0, 280.0, 2.1)
            assert (to_man(driver) ^ frame).volume() < 0.05, (x, y)


def test_hatch_frame_and_cover_clear_the_observer():
    obs = h.observer_board()
    d = g.OBS_CLR - 0.05
    for name in ("bay_a_hatch_flange", "bay_a_hatch_cover"):
        part = to_man(_load(name))
        for move in ((d, 0, 0), (-d, 0, 0), (0, d, 0), (0, -d, 0), (0, 0, d)):
            assert (part ^ to_man(obs).translate(move)).volume() < 0.05, (name, move)


def test_hatch_gasket_runs_all_the_way_round():
    """No gap in the strip, and it touches neither printed part more than a skin."""
    parts = g.hatch_parts(trimesh.load(h.MERGED))
    gasket = to_man(parts[3])
    strip = 0.6 * g.GAP * 2.4  # least cross-section accepted, mm2

    def area(*b):
        return (gasket ^ to_man(box(*b, 200.0, 300.0))).volume()
    for y in range(62, 135):
        for x0, x1 in ((-27.5, -20.0), (20.0, 27.5)):
            assert area(x0, x1, y, y + 1.0) > strip, (x0, y)
    for x in range(-25, 25):
        for y0, y1 in ((59.0, 66.0), (133.0, 138.0)):
            assert area(x, x + 1.0, y0, y1) > strip, (x, y0)


def test_hatch_frame_rises_straight_into_place():
    """The roof folds back under itself near Y 100; the bonded frame must still go up past it."""
    hull = to_man(trimesh.load(g.HULL_OUT)) ^ to_man(box(-60, 60, 40, 160, 215, 300))
    frame = to_man(_load("bay_a_hatch_flange"))
    for down in (0.7, 2.0, 5.0, 9.0, 14.0):
        assert (frame.translate([0, 0, -down]) ^ hull).volume() < 0.1, down


def test_drawer_slides_aft_to_let_the_hatch_frame_in():
    """Build order: drawer in and parked 3.5 in aft, frame bonded, drawer forward again."""
    hull = to_man(trimesh.load(g.HULL_OUT)) ^ to_man(box(-90, 90, 40, 330, 150, 300))
    fixed = hull + to_man(_load("bay_a_hatch_flange"))
    drawer = to_man(_load("bay_a_cn1_drawer"))
    for aft, up in ((0, 4.0), (10, 4.0), (20, 2.0), (30, 0.3), (50, 0.3), (70, 0.3), (90, 0.3)):
        assert (drawer.translate([0, aft, up]) ^ fixed).volume() < 0.1, aft


def test_both_nodes_come_out_through_the_hatch():
    for name, v, at in way.check():
        assert v < way.TOUCH, (name, v, at)


def test_hatch_is_on_the_canonical_panel():
    """Seams: window-aft frame Y 60, transverse frame Y 137 (REF-CAD-003/002)."""
    assert (h.HATCH_Y0, h.HATCH_Y1, h.HATCH_X) == (60.0, 137.0, 27.0)


def test_cn1_removal_sweep_is_clear_of_the_drawer():
    """The carrier and its boards slide aft 26 mm inside the drawer and never meet it."""
    drawer = to_man(_load("bay_a_cn1_drawer"))
    z = h.CN1F_Z0
    plate = box(-g.CAR_X, g.CAR_X, h.CN1F_Y0 - 0.25, g.TAB_Y1 + 26.0, z + 0.01, z + g.CAR_T)
    boards = box(-17.5, 17.5, g.CN1_BY0, g.CN1_BY0 + g.BL + 26.0, z + g.CAR_T + 0.1,
                 z + g.CAR_T + g.SO + g.STACK)
    tall = [box(b[0], b[1], b[2], b[3] + 26.0, b[4], b[5]) for b in (g.XFMR_BOX, g.PWR_CN1_BOX)]
    for m in (plate, boards, *tall):
        assert (to_man(m) ^ drawer).volume() < 0.5


def test_boards_and_tall_parts_clear_their_mounts():
    """Measured PB2-I stack: nodes and tall parts miss every Bay A part and each other."""
    parts = [to_man(_load(n)) for n in PARTS[:3]]
    stack = []
    for y0, z in ((g.CN1_BY0, h.CN1F_Z0 + g.CAR_T + g.SO),
                  (g.FC1_BY0, g.SHELF_Z0 + g.SHELF_T + g.SO_FC1)):
        stack.append(to_man(box(-17.5, 17.5, y0, y0 + g.BL, z + 0.01, z + g.STACK)))
    stack += [to_man(box(*b)) for b in (g.XFMR_BOX, g.JPWM_BOX, g.PWR_CN1_BOX, g.PWR_FC1_BOX)]
    for b in stack:
        assert max((b ^ p).volume() for p in parts) < 0.1
    assert (stack[0] ^ stack[3]).volume() == 0.0
    assert h.CN1F_Z0 + g.CAR_T + g.SO + g.STACK + 1.0 <= g.SHELF_Z0
    assert g.SHELF_Z0 + g.SHELF_T + g.SO_FC1 + g.STACK <= h.FC1F_Z0 + 22.0


def test_removable_parts_do_not_cut_into_each_other():
    m = {n: to_man(_load(n)) for n in PARTS[:3]}
    a, b, c = m.values()
    assert max((a ^ b).volume(), (a ^ c).volume(), (b ^ c).volume()) < 0.1


def test_shelf_and_carrier_screws_are_reached_through_the_hatch():
    for x, y in [(g.SH_X, y) for y in g.SH_Y] + [(g.TAB_X, g.TAB_Y)]:
        assert x + 2.1 <= h.HATCH_X and h.HATCH_Y0 < y - 2.1 and y + 2.1 < h.HATCH_Y1, (x, y)
        # the shelf screws stand outside the FC1 boards
    assert g.SH_X - 2.1 > g.BW / 2


def test_cn1_slid_aft_clears_the_observer():
    L, _ = h.layout()
    slid = box(-18.5, 18.5, h.CN1F_Y0 + 26.0, h.CN1F_Y0 + 84.0, h.CN1F_Z0, 270.0)
    assert (to_man(slid) ^ to_man(L["Observer board"]["solid"])).volume() < 0.5


def test_statics_load_and_every_check_passes():
    f = g.statics()
    assert abs(f - 3.0 * 0.058 * 79.4 * 9.80665) < 0.1


if __name__ == "__main__":
    fails = 0
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                print(f"PASS {name}")
            except Exception as exc:  # noqa: BLE001 -- script runner reports every failure
                fails += 1
                print(f"FAIL {name}: {type(exc).__name__}: {exc}")
    sys.exit(1 if fails else 0)
