#!/usr/bin/env python3
"""The one re-cut of the forward hull (sprint S48, WBS TEDF-10): every settled change, in one pass.

Hull frame, mm: X port, Y aft, Z dorsal.  Reads the Bay A hatch hull and writes the flight hull:
 1. roof canonical, GPS openings and node-hanger ribs (`generate_roof_rebuild.py`, GPS-SEAT);
 2. pack hatch and arming plug openings (`generate_pack_hatch.py`, PACK-LOAD);
 3. belly: the old door gap closed with flush skin, the belly panel opening, and the land the
    panel seals against, with a trapped #4-40 locknut at each of the nine screws (HATCH-FAST-1);
 4. encoder lead bores and slots (`merge_cargo_interior.encoder_slot`, BHD-04);
 5. the gaps at Y 250 to 275 that left the head hanging on the roof shell alone (HULL-JOIN-Y260).

Held, because they wait on gate G1 (OD-22) and its bench run: ramp louvres, bow inlets, ballast
pocket, screen frame seat.  Held for Theme G: the fore and aft gear openings.

Needs:   manifold3d, scipy, scikit-image, openscad; the hulls unpacked (airframe/stls/fuselage).
Usage:   python3 tools/recut_forward_hull.py [--out STL]     (about 1 min)
Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP
AI note: Written by Claude Opus 5.6 (Anthropic) under the author's direction, 2027-01-02.
         ENGINEERING REVIEW REQUIRED.
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""
from __future__ import annotations

import argparse
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import NamedTuple

import numpy as np
import shapely
import trimesh
from manifold3d import Manifold
from scipy import ndimage as nd

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "airframe" / "blender-scripts"),
                str(ROOT / "airframe/stls/fuselage/cargo")]
import belly_panel_fastener_fit as panel  # noqa: E402
import cargo_hook_stow_fit as stow  # noqa: E402
import gen_bay_a_fwd_mounts as bay_a  # noqa: E402
import generate_cargo_mounts as winch  # noqa: E402
import generate_roof_rebuild as roof  # noqa: E402
import merge_cargo_interior as mci  # noqa: E402
import pack_bay_way_in as pack_bay  # noqa: E402
from fasteners_sae import fs  # noqa: E402

OUT = ROOT / "airframe/stls/fuselage/head_cargo_shell24_2mm_recut.stl"
PANEL_OUT = ROOT / "airframe/stls/fuselage/cargo/cargo_belly_panel.stl"
box, both = roof.box, roof.both
# --- belly panel land -------------------------------------------------------------------------
HALF, (Y0, Y1) = panel.PANEL_X, panel.OPEN_Y          # the opening
SKIN, WEB, LAND_T = 2.0, 1.6, 1.6                      # 0.063 in: thinnest allowed is 0.060 in
LAND, PAD_T = 5.5, panel.FRAME_T                       # land width; its thickness at a screw
LO = panel.LAND_LO                                     # underside of the land
NUT_AC = fs("4-40").nut_af / np.cos(np.pi / 6) + 0.3
SCREW_IN = panel.ROOT_CLR + NUT_AC / 2.0 + 1.0         # screw center, in from the panel edge
PAD = SCREW_IN + NUT_AC / 2.0 + panel.WEB + panel.GASKET    # width of the frame at a screw
PAD_HALF, NUT_DEEP = 7.0, 2.4                          # along the edge; nut pocket, open above
WALL_X, SIDE_Y = 57.0, (301.0, 414.5)                  # old door gap between panel and gear housing
# Screws on the end lands.  The aft one leaves the Observer its 2 mm gap all round.
FWD_X, AFT_X = (-24.0, 0.0, 24.0), 26.0
# The Cargo Observer stands to Y 422, so the aft land runs behind it, in a tab where the canonical
# belly is still flat (it curves up outboard of X 36 there).
TAB_X, TAB_Y = 32.0, 430.0
STEP_OUT = (-38.0, Y1 - 1, -TAB_X + 1, 426.5)          # room for the seal beside SWING
HOLE = shapely.union_all([shapely.box(-HALF, Y0, HALF, Y1), shapely.box(*STEP_OUT),
                          shapely.box(-TAB_X, Y1 - 1, TAB_X, TAB_Y)])
# One screw stands where the Observer swings past as the panel tips out: a smaller #2-56, far enough
# aft that its land stops short of the Observer (Y 422).
TIP_SCREW, TIP_IN = (-24.0, 426.3), 422.8              # center; inboard edge of its land
SWING = shapely.box(-34.4, 410.0, -5.0, TIP_IN)        # no land here
# --- belly panel ------------------------------------------------------------------------------
GAP, HEAD_R = 0.5, {"4-40": 2.9, "2-56": 2.2}            # edge gap; 82 deg flat head radius
BAND_OFF = ((-37.6, -33.0, 371.0, 408.5), (-12.0, 22.0, 371.5, 422.5))     # X, X, Y, Y
MARK_SCAD = ROOT / "airframe/openscad/fuselage/cargo/cargo_belly_panel_mark.scad"
MARK = 0.4                                             # mm, as DEPTH in that file
RIB_T, RIB_L = 1.6, 7.0                                # ribs beside each screw; length, fwd end
AFT_RIB = (433.0, 84.0)  # aft ribs: last Y, lowest Z (belly curves up)
# --- the gaps ------------------------------------------------------------------------------
VOID = 1.0                                             # mm3, closed voids up to this are filled
GAP_ZONE, GAP_H, GAP_R = ((28.0, 72.0), (248.0, 276.0), (122.0, 176.0)), 0.5, 2.0


def rod(r: float, h: float, sides: int) -> Manifold:
    """Cylinder (or hexagon) from Z 0 up."""
    return roof.to_man(trimesh.creation.cylinder(r, h, sections=sides)).translate([0, 0, h / 2])


def plate(shape, z0: float, z1: float) -> Manifold:
    """A plan shape as a slab from z0 to z1."""
    out = Manifold()
    for g in getattr(shape, "geoms", [shape]):
        m = trimesh.creation.extrude_polygon(g, z1 - z0)
        out += roof.to_man(m).translate([0, 0, z0])
    return out


class Screw(NamedTuple):
    """One belly panel screw: center, outward direction, size, and its land's reach inboard."""
    x: float
    y: float
    way: tuple[int, int]
    size: str = "4-40"
    inboard: float = PAD - SCREW_IN

    def nut(self) -> float:
        """Across the corners of the nut pocket."""
        return fs(self.size).nut_af / np.cos(np.pi / 6) + 0.3


def screws() -> list[Screw]:
    """The nine screws."""
    x, e = HALF - SCREW_IN, SCREW_IN
    return ([Screw(x, y, (1, 0)) for y in panel.PORT_Y]
            + [Screw(-x, y, (-1, 0)) for y in panel.STBD_Y]
            + [Screw(x, Y0 + e, (0, -1)) for x in FWD_X]
            + [Screw(AFT_X, TAB_Y - e, (0, 1)),
               Screw(*TIP_SCREW, (0, 1), "2-56", TIP_SCREW[1] - TIP_IN)])


def pad(s: Screw) -> Manifold:
    """Thicker land at one screw, and two ribs from it to the hull."""
    dx, dy = s.way
    edge = SCREW_IN if dy <= 0 else TAB_Y - s.y             # screw to the edge of the opening
    reach = WALL_X - abs(s.x) if dx else edge + RIB_L if dy < 0 else AFT_RIB[0] - s.y
    foot = AFT_RIB[1] if dy > 0 else panel.OUT_Z
    m = Manifold()
    for lo, hi, z0, w0, w1 in ((-s.inboard, edge + WEB, LO, -PAD_HALF, PAD_HALF),
                               (edge, reach, foot, -PAD_HALF, RIB_T - PAD_HALF),
                               (edge, reach, foot, PAD_HALF - RIB_T, PAD_HALF)):
        u = sorted((dx * lo + dy * lo, dx * hi + dy * hi))
        m += (box(s.x + u[0], s.x + u[1], s.y + w0, s.y + w1, z0, LO + PAD_T) if dx
              else box(s.x + w0, s.x + w1, s.y + u[0], s.y + u[1], z0, LO + PAD_T))
    return m


def belly_add() -> Manifold:
    """Flush skin in the door gap, the web round the opening, and the land."""
    m = plate(HOLE.buffer(WEB, join_style="mitre").difference(HOLE), panel.OUT_Z, LO + LAND_T)
    m -= box(-HALF, HALF, TAB_Y, TAB_Y + 9, 0, panel.OUT_Z + 1)      # the belly curves up here
    land = HOLE.difference(HOLE.buffer(-LAND, join_style="mitre")).difference(SWING)
    m += plate(land, LO, LO + LAND_T)
    for side in (-1, 1):
        x0, x1 = sorted((side * HALF, side * WALL_X))
        m += box(x0, x1, *SIDE_Y, panel.OUT_Z, panel.OUT_Z + SKIN)
    for s in screws():
        m += pad(s)
    return m


def belly_cut() -> Manifold:
    """The opening under the land, the screw holes and the nut pockets."""
    m = plate(HOLE, 0, LO)
    for s in screws():
        m += rod(fs(s.size).clear / 2, 30, 24).translate([s.x, s.y, 75])
        m += rod(s.nut() / 2, NUT_DEEP + 5, 6).translate([s.x, s.y, LO + PAD_T - NUT_DEEP])
    return m


def old_belly() -> Manifold:
    """What the door era left inside the opening, up to where the panel's load must pass."""
    way = HOLE.buffer(-LAND, join_style="mitre").union(SWING)
    return (plate(way, 0, 94.5)
            + plate(HOLE, 0, LO + PAD_T - 0.2))


def belly_panel() -> Manifold:
    """The belly panel: 2 mm, a 4 mm band all round under the gasket, screws flush outside.

    The band is left off where the winch's hook-pocket flange and the Cargo Observer stand."""
    out = HOLE.buffer(-GAP, join_style="mitre")
    m = plate(out, panel.OUT_Z, panel.IN_Z)
    band = out.difference(HOLE.buffer(-panel.EDGE_W, join_style="mitre"))
    for x0, x1, y0, y1 in BAND_OFF:
        band = band.difference(shapely.box(x0, y0, x1, y1))
    m += plate(band, panel.OUT_Z, panel.OUT_Z + panel.EDGE_T)
    for s in screws():
        d, big = fs(s.size).clear, 2 * HEAD_R[s.size]
        m -= rod(d / 2, 30, 24).translate([s.x, s.y, 70])
        cone = Manifold.cylinder((big - d) / 2 / np.tan(np.radians(41)), big / 2, d / 2)
        m -= cone.translate([s.x, s.y, panel.OUT_Z - 0.01])
    mouth = rod(winch._socket_outer(0.0) + 0.3, 20, 96).translate([*stow.LINE, 71])
    return m - roof.to_man(winch.stow_panel_cutter()) - mouth - engraving()


def engraving() -> Manifold:
    """The removal steps, MARK deep in the outside face."""
    with tempfile.TemporaryDirectory() as d:
        out = Path(d) / "mark.stl"
        subprocess.run(["openscad", "-o", str(out), "-D", 'PART="cutter"', str(MARK_SCAD)],
                       check=True, capture_output=True)
        text = roof.to_man(trimesh.load_mesh(out))
    return text ^ box(-60, 60, 290, 440, 70, panel.OUT_Z + MARK)


def seat_stress() -> tuple[float, float]:
    """(MPa, allowed MPa) in the two ribs beside one side screw, for the line-break load x 1.5.

    Free body: pad and ribs, held at the gear housing wall; the screw pulls at its center.  The
    skin and web are not counted, which is conservative.  Statically determinate cantilever.
    """
    arm, depth = WALL_X - (HALF - SCREW_IN), LO + PAD_T - panel.OUT_Z
    moment = panel.per_fastener(0.0, panel.F_LINE_BREAK) * panel.FOS * arm
    return 6.0 * moment / (2 * RIB_T * depth ** 2), panel.design("tensile_ult_mpa")


def encoder() -> Manifold:
    """Blind bore and turn-down slot on both sides."""
    y, z, r = mci.WING_ENC_Y, mci.WING_ENC_Z, mci.WING_ENC_ENTRY_D / 2.0
    x0, x1 = mci.WING_ENC_INB_PORT, mci.WING_ENC_INB_PORT + mci.WING_ENC_SLOT_L
    bore = rod(r, x1 - x0, 48).rotate([0, 90, 0])
    return both(bore.translate([x0, y, z]) + roof.to_man(mci.encoder_slot(x0, 1.0)))


def gap_fill(hull: Manifold) -> Manifold:
    """Bridges over the seams at Y 260: the closing of the hull by a 0.16 in (4 mm) ball."""
    from skimage.measure import marching_cubes
    (x0, x1), (y0, y1), (z0, z1) = GAP_ZONE
    ax = [np.arange(a, b, GAP_H) for a, b in GAP_ZONE]
    solid: np.ndarray = np.zeros([len(a) for a in ax], bool)
    gx: np.ndarray
    gz: np.ndarray
    gx, gz = np.meshgrid(ax[0], ax[2], indexing="ij")
    near = roof.to_mesh(hull ^ box(x0 - 2, x1 + 2, y0 - 2, y1 + 2, z0 - 2, z1 + 2))
    for j, y in enumerate(ax[1]):
        cut = near.section(plane_origin=[0, y + 0.013, 0], plane_normal=[0, 1, 0])
        if cut is not None:
            frame = np.array([[1.0, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, y + .013], [0, 0, 0, 1]])
            flat, _ = cut.to_2D(to_2D=frame)
            solid[:, j] = shapely.contains_xy(shapely.union_all(flat.polygons_full), gx, gz)
    far = nd.distance_transform_edt(~np.pad(solid, 8)) * GAP_H
    grown = far <= GAP_R
    shut = (nd.distance_transform_edt(grown) * GAP_H > GAP_R)[8:-8, 8:-8, 8:-8]
    lab, n = nd.label(shut & ~solid)
    size = np.bincount(lab.ravel())
    keep = np.isin(lab, [k for k in range(1, n + 1) if size[k] * GAP_H ** 3 > 2.0])
    keep = nd.binary_dilation(keep) & (shut | solid)           # bite into both walls
    v, f, *_ = marching_cubes(np.pad(nd.gaussian_filter(keep.astype(float), 0.5), 2), 0.4)
    m = roof.to_man(trimesh.Trimesh((v - 2) * GAP_H + [x0, y0, z0], f[:, ::-1]))
    return m if m.volume() > 0 else roof.to_man(
        trimesh.Trimesh((v - 2) * GAP_H + [x0, y0, z0], f))


def recut() -> Manifold:
    """The flight hull."""
    hull = roof.to_man(roof.rebuild(trimesh.load_mesh(bay_a.HULL_OUT)))
    hull = hull - roof.to_man(roof.to_mesh(pack_bay.roof_openings()))
    hull = (hull - old_belly()) + belly_add() - belly_cut() - encoder()
    hull = hull + gap_fill(hull)
    parts = sorted(hull.decompose(), key=lambda p: -p.volume())
    lost = [round(p.volume(), 1) for p in parts[1:]]
    print(f"loose pieces dropped, mm3: {lost}")
    return parts[0]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, default=OUT)
    a = ap.parse_args()
    before = trimesh.load_mesh(bay_a.HULL_OUT).volume
    shells = sorted(roof.to_mesh(recut()).split(only_watertight=False), key=lambda q: -q.volume)
    m = shells[0]                                   # the rest are voids the cuts closed off
    if any(abs(v.volume) > VOID for v in shells[1:]):
        print("NOT WRITING: a closed void is too large to fill")
        return 1
    lid = roof.to_mesh(belly_panel())
    print(f"belly panel {lid.volume * 1.08e-3:.1f} g ({lid.volume * 1.08e-3 / 28.35:.2f} oz), "
          f"closed {lid.is_watertight}, {lid.body_count} body")
    got, allowed = seat_stress()
    print(f"ribs beside a belly panel screw, line break x {panel.FOS}: {got:.0f} MPa "
          f"({got * 145.04:,.0f} psi) of {allowed:.0f}: {'PASS' if got <= allowed else 'FAIL'}")
    print(f"{before:.0f} -> {m.volume:.0f} mm3, {(m.volume - before) * 1.08e-3:+.1f} g "
          f"({(m.volume - before) * 1.08e-3 / 28.35:+.2f} oz); closed {m.is_watertight}, "
          f"{m.body_count} body, {len(m.faces)} faces")
    if not m.is_watertight or m.body_count != 1 or got > allowed:
        print("NOT WRITING")
        return 1
    m.export(a.out)
    lid.export(PANEL_OUT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
