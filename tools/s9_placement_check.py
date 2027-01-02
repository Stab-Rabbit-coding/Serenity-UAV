#!/usr/bin/env python3
"""S9 exit gate: every sprint S9 part in the hull frame at once, no overlap with its neighbors.

`assembly_integrity_check.py`, the tool the S9 exit named, looks for leaks in the hull and loads
none of the S9 parts.  Each S9 part has its own fit tool, but no tool placed them all together.
This one does: Bay A forward, pack bay, aft nodes, Observer frame, winch and belly panel, GPS seats
and the feed leads, pair by pair, and each against the hull as the S48 re-cut leaves it.

Hull frame, mm: X port, Y aft, Z dorsal.  Boards, packs and leads are envelopes.  Avionics
not drawn or not selected yet are listed as HELD: they are not checked until Theme A settles them.

Needs:   manifold3d; the forward hull unpacked (airframe/stls/fuselage, `make` in airframe/stls).
Usage:   python3 tools/s9_placement_check.py
Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP
AI note: Written by Claude Opus 5.6 (Anthropic) under the author's direction, 2027-01-02.
         ENGINEERING REVIEW REQUIRED.
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""
from __future__ import annotations

import sys
from itertools import combinations
from pathlib import Path

import numpy as np
import trimesh
from manifold3d import Manifold

ROOT = Path(__file__).resolve().parents[1]
FUSELAGE = ROOT / "airframe" / "stls" / "fuselage"
CARGO = FUSELAGE / "cargo"
sys.path[:0] = [str(ROOT / "tools"), str(CARGO)]
import bay_a_way_out as bay_a  # noqa: E402
import belly_panel_fastener_fit as panel  # noqa: E402
import cargo_bay_mounts_check as mounts  # noqa: E402
import cargo_hook_stow_fit as stow  # noqa: E402
import fuselage_feed_route as feed  # noqa: E402
import gen_bay_a_fwd_mounts as fwd  # noqa: E402
import generate_cargo_mounts as winch  # noqa: E402
import generate_roof_rebuild as roof  # noqa: E402
import head_layout_fit as head  # noqa: E402
import pack_bay_way_in as pack_bay  # noqa: E402
import twin_head_pack_fit as packs  # noqa: E402
from cargo_layout_fit import box, to_man  # noqa: E402

TOUCH = 0.5                  # mm3 allowed: parts that rest on each other, mesh noise
EDGE_RELIEF = (-37.6, -33.0, 371.0, 408.5)   # X, Y: 10 of the edge's 14 mm stay full thickness
BY_DESIGN = {                # pairs that share volume on purpose, and the most they may share, mm3
    ("GPS lid", "GPS board"): 7.0,       # the lid's four pins stand in the board's corner holes
}
AT_S48 = {                   # hull material the S48 re-cut removes; the WBS item that holds it
    "belly panel": "HATCH-FAST-1, panel opening and land",
    "Observer frame": "OBS-CARGO, old belly skin 0.03 mm proud and the old bosses",
    "encoder lead": "BHD-04, slot for the lead",
}
HELD = (                     # owner 2027-01-02: settled with Theme A, avionics/WBS.md HULL-SYNC
    "Cargo Observer camera: module chosen (mono IMX296), height with its lens not published",
    "Cargo Observer laser: optic mass and mounted length not published",
    "Nacelle angle sensor board: not drawn (ENC-DAUGHTER, Theme A)",
    "TACCO antenna leads: no route or length yet (BAYA-FWD-11)",
)


def solid(path: Path, mirror: bool = False, at=(0.0, 0.0, 0.0)) -> Manifold:
    """A printed part at its place in the hull frame."""
    m = to_man(trimesh.load(path)).translate(list(at))
    return m.mirror([1, 0, 0]) if mirror else m


def lead(points, radius: float) -> Manifold:
    """A wire run as a round tube."""
    out = Manifold()
    for a, b in zip(points[:-1:4], [*points[4::4], points[-1]]):
        if np.linalg.norm(np.subtract(b, a)) > 1e-6:
            out += to_man(trimesh.creation.cylinder(radius, segment=[a, b], sections=16))
    return out


def belly_panel() -> Manifold:
    """The belly panel (no print file yet): plate, thicker edges, hook pocket and hook mouth.

    The starboard edge is thin where the winch's hook-pocket flange lies on it.
    """
    y, half = (298.3, 423.7), panel.PANEL_X - 0.5
    plate = to_man(box(-half, half, *y, panel.OUT_Z, panel.IN_Z))
    for side in (-1, 1):
        x0, x1 = sorted((side * half, side * (panel.PANEL_X - panel.EDGE_W)))
        plate += to_man(box(x0, x1, *y, panel.OUT_Z, panel.OUT_Z + panel.EDGE_T))
    plate -= to_man(box(*EDGE_RELIEF, panel.IN_Z, panel.IN_Z + 9))
    mouth = Manifold.cylinder(20, winch._socket_outer(0.0) + 0.3).translate([*stow.LINE, 71])
    return plate - to_man(winch.stow_panel_cutter()) - mouth


def parts() -> dict[str, Manifold]:
    """Every placed S9 part and its direct neighbors."""
    out = {f"Bay A {n}": bay_a.load(f"bay_a_{n}")
           for n in ("cn1_drawer", "cn1_carrier", "fc1_shelf", "hatch_flange", "hatch_cover")}
    for n, y0, z in (("CN1", fwd.CN1_BY0, head.CN1F_Z0 + fwd.CAR_T + fwd.SO),
                     ("FC1", fwd.FC1_BY0, fwd.SHELF_Z0 + fwd.SHELF_T + fwd.SO_FC1)):
        out[f"{n} boards"] = to_man(box(-fwd.BW / 2, fwd.BW / 2, y0, y0 + fwd.BL, z, z + fwd.STACK))
    out["nose Observer board"] = to_man(head.observer_board())
    for n in ("twin_pack_tray", "pack_hatch", "pack_hatch_bar_aft", "pack_hatch_rail_port",
              "pack_hatch_rail_stbd"):
        out[n] = pack_bay.load(n)
    for n in ("arming_plug_cap", "arming_plug_socket"):
        out[n] = solid(FUSELAGE / f"{n}.stl")
    y0, t = packs.TRAY_Y0, packs.PACK_SPACER_T
    pack_z = (packs.TRAY_ZC - 19.25, packs.TRAY_ZC + 19.25)
    for x, side in ((packs.LANE_X, "port"), (-packs.LANE_X, "stbd")):
        out[f"battery pack {side}"] = to_man(box(x - 17, x + 17, y0 + t, y0 + t + 116, *pack_z))
        out[f"pack spacer {side}"] = to_man(box(x - 6.75, x + 6.75, y0, y0 + t, *pack_z))
    for n in ("shelf", "tail_bar", "toe"):
        out[f"chin {n}"] = solid(CARGO / f"chin_node_{n}.stl")
    gps_board, gps_module = roof.board()
    for side, flip in (("stbd", True), ("port", False)):
        for n in mounts.NODE:                       # drawn on the starboard side
            out[f"{n} {side}"] = solid(CARGO / f"{n}.stl", mirror=not flip)
        boards = to_man(mounts.block(mounts.BOARDS))
        lid = solid(CARGO / "cargo_gps_lid.stl")
        for n, m in (("node boards", boards), ("GPS lid", lid), ("GPS board", gps_board),
                     ("GPS module", gps_module)):
            out[f"{n} {side}"] = m.mirror([1, 0, 0]) if flip else m
    out["Observer frame"] = solid(CARGO / f"{mounts.OBS}.stl")
    out["Observer board"] = to_man(mounts.block(mounts.OBS_BOARD))
    axle = (0.0, winch.AXLE_Y, winch.AXLE_Z)
    for n in winch.WINCH_REV_S_PARTS:
        if "fairlead" in n:                         # drawn about the line, not the axle
            continue
        out[n[6:-4]] = solid(CARGO / n, at=axle)
    for n, m in winch.winch_hardware().items():
        out[f"winch {n}"] = to_man(m).translate(list(axle))
    out["fairlead"] = solid(CARGO / "cargo_winch_fairlead.stl", at=(*stow.LINE, stow.BELLY_Z))
    out["belly panel"] = belly_panel()
    for n in mounts.TILT[:2]:
        out[n] = solid(CARGO / f"{n}.stl")
    runs, center = feed.feeds()
    runs = {**runs, "nav lead": feed.nav(center), "encoder lead": feed.encoder()}
    for n, (pts, _) in runs.items():
        r = feed.ENC_OD if "enc" in n else feed.FEED_OD if "feed" in n else feed.NAV_OD
        for flip, side in ((False, "port"), (True, "stbd")):
            m = lead(pts, r / 2 - 0.05)
            out[f"{n} {side}"] = m.mirror([1, 0, 0]) if flip else m
    return out


def overlaps(placed: dict[str, Manifold]) -> list[tuple[float, str, str, tuple]]:
    """(volume mm3, part, part, where) for each pair that shares more than TOUCH."""
    size = {n: np.array(m.bounding_box()) for n, m in placed.items()}
    found = []
    for a, b in combinations(placed, 2):
        if np.any(size[a][:3] >= size[b][3:]) or np.any(size[b][:3] >= size[a][3:]):
            continue
        both = placed[a] ^ placed[b]
        if (v := both.volume()) > TOUCH:
            c = np.array(both.bounding_box())
            found.append((v, a, b, tuple(np.round((c[:3] + c[3:]) / 2, 1).tolist())))
    return sorted(found, reverse=True)


def hull() -> Manifold:
    """The forward hull with the roof rebuilt and the hatch and plug openings cut, as at S48."""
    return pack_bay.cut_hull(roof.rebuild(trimesh.load(fwd.HULL_OUT)))


def excuse(a: str, b: str, volume: float) -> str:
    """Why this overlap is expected, or an empty string."""
    for (p, q), most in BY_DESIGN.items():
        if a.startswith(p) and b.startswith(q) and volume <= most:
            return "by design"
    if a == "hull":
        return next((why for n, why in AT_S48.items() if b.startswith(n)), "")
    return ""


def main() -> int:
    """Print each overlap and each part that has no place yet."""
    placed = parts()
    bad = [f"{n}: mesh is empty" for n, m in placed.items() if m.is_empty()]
    for v, a, b, at in overlaps({"hull": hull(), **placed}):
        text = f"{a} x {b}: {v:.1f} mm3 ({v / 25.4 ** 3:.4f} in3) at {at}"
        if why := excuse(a, b, v):
            print(f"KNOWN  {text} [{why}]")
        else:
            bad.append(text)
    for t in bad:
        print(f"FAIL  {t}")
    for n in HELD:
        print(f"HELD FOR THEME A  {n}")
    print(f"{len(placed)} parts placed, {len(bad)} unexplained overlaps over {TOUCH} mm3, "
          f"{len(HELD)} held for Theme A: {'FAIL' if bad else 'PASS'}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
