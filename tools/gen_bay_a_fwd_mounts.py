#!/usr/bin/env python3
"""gen_bay_a_fwd_mounts.py -- Bay A forward node mounts and the canonical
bridge-roof access hatch, as installed-position R2 STLs (plan 2026-11-01-001
U3, R2; KTD2, KTD7).

Every station comes from tools/head_layout_fit.py (single source).  Parts:

  bay_a_cn1_drawer.stl   BONDED.  Floor under CN1 (Z 203..206, Y 60..128),
                         clipped to the hull's inner skin so its edges bond to
                         the skin; side walls X +-(19.5..21.9) up to the FC1
                         shelf (Z 228.5); forward stop wall with a lip that
                         holds the carrier's nose down; nut bosses for the two
                         carrier screws and the four shelf screws.
  bay_a_cn1_carrier.stl  REMOVABLE.  2 mm plate under the bare CN1 boards.
                         Boards screw to it on the bench.  It slides forward
                         under the drawer lip and two #2-56 screws hold its
                         aft tab, reached from above through the hatch.
  bay_a_fc1_shelf.stl    REMOVABLE.  2 mm plate under the bare FC1 boards
                         (Z 228.5..230.5, Y 88..146), 4 x #2-56 into nuts in
                         the drawer bosses.  It lifts out with the boards on it.
  bay_a_hatch_cover.stl  REMOVABLE.  The canonical bridge-roof panel cut from
                         the merged hull (spikes and all), 6 x #2-56
                         clearance holes, with a flat seat for the gasket.
  bay_a_hatch_flange.stl BONDED.  Frame under the edge of the cut, all the
                         way round: outside the cut it bonds to the skin,
                         inside it is a ledge for the soft gasket.  Six insert
                         bosses inside the gasket are hard stops for the
                         cover, so they set the squeeze.  Beside the
                         Observer's aft corners there is no room for a ledge:
                         there the gasket stands on edge in the seam.
  head_cargo_shell24_2mm_merged_hatch.stl  the merged hull with the hatch
                         opening cut (the published merged hull is NOT
                         modified in place; owner rule: rebuild from source).

SERVICE PATH (R2):
  1. Remove the 6 hatch screws and lift the cover straight up (opening
     Y 60..137, X +-27).
  2. FC1: unplug, remove the 4 shelf screws, raise the FC1 shelf with its
     boards about 0.4 in, tilt its nose up 36 degrees, and draw it up and
     forward.
  3. CN1: unplug, remove the 2 carrier screws, slide the carrier aft 26 mm
     (clear of the Observer, which ends at Y 86), tilt its nose up while
     moving it 10 mm further aft, and lift it out on end.
  Reverse to install.  The Observer stays in place throughout.
  tools/bay_a_way_out.py checks both motions on the real parts.

Boards: bare PB2-I plus cape, 55 x 35 mm, four cape corner holes 3 mm in (the
same stack as cargo_node_hanger.scad).  The PB2-I has no mounting holes and
covers the cape's, so the cape's outer face (F.Cu) goes toward the plate and
the PB2-I plugs on last, away from it.  Heights follow the owner's caliper
readings of 2026-12-27.  The 2x18 strips leave 1.64 mm beside each hole, so
only a #0-80 socket head fits there; the nut sits in the plate.  Windows clear
TACCO's Ethernet transformer and power connector, and Pilot's J-PWM.
Two lacing ties hold the PB2-I to the plate (WBS NODE-PB2-TIE): over the PB2-I,
down past both long edges, under a lug in the plate edge, and back over.
The capes need 1.8 mm corner holes (owner, 2026-12-27; WBS NODE-CAPE-HOLES).

Retention load: limit 79.4 g in every direction (the head-cell rail's case,
docs/BATTERY_MOUNT.md §8), FOS 3.0 -> 3 x 0.058 kg x 79.4 x g0 = 135.5 N per
node.  Every joint is a screw into a nut or plain bearing on plastic, so no
insert or snap allowable is needed; --statics checks each one.

Material: printable composite first (owner material order); FDM PA12-CF20
[REF-MAT-019].  Print the plates flat and the drawer on its floor.

Run:
    /usr/bin/python3 tools/gen_bay_a_fwd_mounts.py            # write STLs
    /usr/bin/python3 tools/gen_bay_a_fwd_mounts.py --statics  # loads only

Use /usr/bin/python3: the repository .venv hides trimesh and manifold3d.

Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP
AI note: Written by Claude (model: Claude Opus 5.5, Anthropic) under the
author's direction, 2026-11-01, per `AGENTS.md` §3 AI attribution.
License: CERN-OHL-W-2.0 — see LICENSES/CERN-OHL-W 2.0 (SPDX-License-Identifier: CERN-OHL-W-2.0)
"""

import argparse
import os
import sys

import numpy as np
import trimesh
from scipy import ndimage as nd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import head_layout_fit as h  # noqa: E402  single source of stations
import cargo_layout_fit as clf  # noqa: E402  pouch size
from cargo_layout_fit import box, cyl, to_man  # noqa: E402
from fasteners_sae import fs as _fs  # noqa: E402
import hatch_seal  # noqa: E402

REPO = h.REPO
OUT_DIR = os.path.join(REPO, "airframe", "stls", "fuselage", "head")
HULL_OUT = os.path.join(REPO, "airframe", "stls", "fuselage",
                        "head_cargo_shell24_2mm_merged_hatch.stl")
SERVICE_PATH = """SERVICE PATH (R2):
  1. Remove the 6 hatch screws and lift the cover straight up (opening
     Y 60..137, X +-27).
  2. FC1: unplug, remove the 4 shelf screws, raise the FC1 shelf with its
     boards about 0.4 in, tilt its nose up 36 degrees, and draw it up and
     forward.
  3. CN1: unplug, remove the 2 carrier screws, slide the carrier aft 26 mm
     (clear of the Observer, which ends at Y 86), tilt its nose up while
     moving it 10 mm further aft, and lift it out on end.
  Reverse to install.  The Observer stays in place throughout.
  tools/bay_a_way_out.py checks both motions on the real parts."""
# (also quoted in the module docstring; this constant is the source)

G0 = 9.80665
LIMIT_G, FOS = 79.4, 3.0
NODE_KG = 0.058  # PB2-I 13 g + cape (TACCO 40 / Pilot 31) + 5 g for screws, heavier case

# Drawer / shelf geometry (mm)
FLOOR_T, SHELF_T = 3.0, 2.0
WALL_X0, WALL_X1 = 19.5, 21.9  # 1 mm off the pouch side (X 18.5), 2.4 mm wall
CN1_TOP = h.CN1F_Z0 + clf.NODE_T  # 228
SHELF_Z0 = CN1_TOP + 0.5  # 228.5
DRAWER_Y1 = h.FC1F_Y0 + clf.NODE_L  # the FC1 shelf's aft end
STOP_T = 2.0
BL, BW, HOLE_IN = 55.0, 35.0, 3.0  # board Y, X, hole inset
PB2_H = 9.0  # PB2-I socket face to USB-C shell, owner's calipers 2026-12-27
STACK = 1.6 + 3.81 + PB2_H  # cape PCB, TSM-DV strip body [Samtec F-226], PB2-I; above the posts
SO, SO_FC1 = 5.0, 7.5  # post height at CN1 and FC1
SO_D, SO_D1 = 6.0, 4.4  # post diameter at the plate and at the cape (nearest pad 2.57 mm off)
# Tie stations along the board, symmetric; neither cape has a long-edge connector there.  At each,
# two TIE_W slots at the board edge leave a TIE_W lug between them, grooved below for the tie.
TIE_X, TIE_W, TIE_GROOVE = (5.3, 49.7), 1.8, 0.6
PB2_KG = 0.013  # the pins hold it only by friction, so ties around both boards take its load
# Tall parts on the capes' outer faces: board X range, board Y range (KiCad, from the outline
# corner), height.  Places from TACCO.kicad_pcb and Pilot.kicad_pcb; heights from the makers'
# drawings, read in the avionics thread 2026-12-27 (Wurth 749010012A, Molex SD-105313-100,
# Samtec F-226).  The drawn PWR-IN footprint may be shallower than the real body: verify.
XFMR = (41.4, 53.6, 14.9, 26.1, 5.65)  # TACCO T-RMII2 with its leads
PWR_CN1 = (26.2, 37.4, 7.3, 13.3, 6.64)  # TACCO PWR-IN
PWR_FC1 = (0.6, 6.6, 12.6, 23.8, 6.64)  # Pilot PWR-IN
JPWM = (7.6, 28.0, 2.6, 7.7, 9.65)  # Pilot J-PWM, no plug fitted
CAR_T, CAR_X = 2.0, 19.25  # CN1 carrier thickness, half-width (0.25 mm off each wall)
CN1_BY0 = 64.0  # CN1 board forward edge, clear of the lip
FC1_BY0 = h.FC1F_Y0 + 1.5
LIP_Y1, LIP_T, LIP_SLIP = 63.7, 1.5, 0.25  # drawer lip over the carrier's nose
TAB_Y1, TAB_X, TAB_Y = 127.0, 14.0, 123.5  # carrier aft tab end; its screws
FLOOR_Y1 = 128.0
SH_X, SH_Y = 21.5, (h.FC1F_Y0 + 4.0, 125.0)  # shelf screws, clear of the hatch frame above
SH_W = 23.8  # shelf half-width: 0.4 mm inside the frame, so that the shelf lifts out
BOSS_X0 = 18.6  # inner face of the shelf-screw bosses, 1.1 mm off CN1's boards
WALL_Y1 = SH_Y[1] + 5.0  # drawer walls end behind the aft shelf screws
FLOOR_WIN = (17.5, 78.0, 114.0)  # floor window: half-width, Y range
# SAE fit 2026-12-12 (owner): #2-56 replaces M2.5 (clearance 0.096 in, insert bore
# 0.128 in: McMaster 94459A240, 0.157 in long, hole 0.129 in max, read on the product page
# 2026-12-26 for the winch keeper).  Only the hatch frame uses inserts.  Names kept for callers.
M25_CLEAR, M25_INSERT, BOSS_D = _fs("2-56").clear, 0.128 * 25.4, 7.0
NUT_D, NUT_H = _fs("2-56").nut_af / np.cos(np.pi / 6) + 0.3, 1.9
B_CLEAR = _fs("0-80").clear  # board screws, #0-80 socket head
B_NUT_D, B_NUT_H = _fs("0-80").nut_af / np.cos(np.pi / 6) + 0.3, 1.6


def _mesh(m, min_body_mm3=1.0):
    """Manifold -> trimesh that stays a closed solid after an STL round trip.

    An STL reload welds vertices by position, which can pinch sub-0.1 mm boolean features
    into non-manifold edges; collapse them with manifold3d's simplify() until it survives.
    """
    for tol in (0.0, 0.02, 0.05, 0.1):
        tm = _mesh_once(m.simplify(tol) if tol else m, min_body_mm3)
        rt = trimesh.Trimesh(tm.vertices.astype(np.float32), tm.faces, process=True)
        if tm.is_watertight and rt.is_watertight:
            return tm
    return tm


def _mesh_once(m, min_body_mm3=1.0):
    """Manifold -> trimesh, welded, with boolean slivers (< min_body_mm3) dropped."""
    # Slivers are dropped by manifold3d's own decomposition and the result is welded with its
    # merge map, not a positional merge_vertices(), which can fuse a sliver onto the body and
    # break watertightness (0.080 in hull rebuild, 2026-12-12).
    from manifold3d import Manifold as _M, OpType
    keep = [c for c in m.decompose() if c.volume() >= min_body_mm3]
    m = _M.batch_boolean(keep, OpType.Add) if len(keep) > 1 else keep[0]
    mm = m.to_mesh64()
    faces = np.asarray(mm.tri_verts, dtype=np.int64)
    frm = np.asarray(mm.merge_from_vert, dtype=np.int64)
    if len(frm):
        remap = np.arange(len(mm.vert_properties))
        remap[frm] = np.asarray(mm.merge_to_vert, dtype=np.int64)
        faces = remap[faces]
    tm = trimesh.Trimesh(np.asarray(mm.vert_properties)[:, :3], faces, process=False)
    tm.remove_unreferenced_vertices()
    return tm


def inner_half_width(hull, y, z):
    """First skin hit from the centreline going +X (the hull is port/stbd
    symmetric to 0.5 mm, gated separately)."""
    loc, _, _ = hull.ray.intersects_location([[0.0, y, z]], [[1.0, 0.0, 0.0]])
    return float(loc[:, 0].min()) if len(loc) else np.nan


def skin_clipped_plate(hull, y0, y1, z0, z1, step=2.0, bite=0.0):
    """Plate between y0..y1 whose outline follows the inner skin: the half-width
    at each station is the NARROWER of the skin at the plate's top and bottom
    faces, plus `bite` (0 = touching for a bonded edge, negative = clearance)."""
    ys = np.arange(y0, y1 + 1e-6, step)
    if ys[-1] < y1:
        ys = np.append(ys, y1)
    w = np.array([min(inner_half_width(hull, y, z0 + 0.05), inner_half_width(hull, y, z1 - 0.05))
                  for y in ys]) + bite
    if np.isnan(w).any():
        raise ValueError(f"no skin found for plate Y {y0}..{y1} Z {z0}..{z1}")
    pts = [(-wi, yi) for yi, wi in zip(ys, w)] + [(wi, yi) for yi, wi in zip(ys[::-1], w[::-1])]
    poly = trimesh.path.polygons.Polygon(pts)
    m = trimesh.creation.extrude_polygon(poly, z1 - z0)
    m.apply_translation([0.0, 0.0, z0])
    return m


def hexagon(x, y, z0, z1, d=NUT_D):
    """Nut pocket with two flats across Y, so a nut slides in along X."""
    c = trimesh.creation.cylinder(radius=d / 2, height=z1 - z0, sections=6)
    c.apply_translation([x, y, 0.5 * (z0 + z1)])
    return to_man(c)


def board_holes(y0):
    return [(sx * (BW / 2 - HOLE_IN), y) for sx in (1, -1)
            for y in (y0 + HOLE_IN, y0 + BL - HOLE_IN)]


def tall_part(part, y0, z_board, forward):
    """Box of a tall part on a cape that lies outer face down, its face at z_board.

    forward: which end leads, "x0" (board X = 0) or "x55".  Outer face down, board X along +Y
    puts board Y along -X; turned end for end, board Y runs along +X.
    """
    a0, a1, b0, b1, tall = part
    if forward == "x0":
        return (BW / 2 - b1, BW / 2 - b0, y0 + a0, y0 + a1, z_board - tall, z_board)
    return (b0 - BW / 2, b1 - BW / 2, y0 + BL - a1, y0 + BL - a0, z_board - tall, z_board)


def with_tie_lugs(m, y0, z0, t):
    """Slots and lugs for the two PB2-I ties, both long edges of the board."""
    for c in TIE_X:
        for s in (1, -1):
            for yc, xa, xb, za, zb in ((c - TIE_W, 17.7, 19.3, -1.0, t + 1.0),
                                       (c + TIE_W, 17.7, 19.3, -1.0, t + 1.0),
                                       (c, 17.4, 18.8, -1.0, TIE_GROOVE)):
                x0, x1 = sorted((s * xa, s * xb))
                m = m - to_man(box(x0, x1, y0 + yc - TIE_W / 2 - 0.01, y0 + yc + TIE_W / 2 + 0.01,
                                   z0 + za, z0 + zb))
    return m


XFMR_BOX = tall_part(XFMR, CN1_BY0, h.CN1F_Z0 + CAR_T + SO, "x55")
PWR_CN1_BOX = tall_part(PWR_CN1, CN1_BY0, h.CN1F_Z0 + CAR_T + SO, "x55")
PWR_FC1_BOX = tall_part(PWR_FC1, FC1_BY0, SHELF_Z0 + SHELF_T + SO_FC1, "x0")
JPWM_BOX = tall_part(JPWM, FC1_BY0, SHELF_Z0 + SHELF_T + SO_FC1, "x0")


def with_posts(m, y0, z0, t, so):
    """Posts on a plate z0..z0+t; #0-80 nuts from below, socket heads on the cape's PB2-I face."""
    for x, y in board_holes(y0):
        # a pole of circles: the taper keeps the post off the cape's nearest pads
        top = z0 + t + so
        ring = [trimesh.creation.cylinder(radius=r, height=0.02, sections=48,
                                          transform=trimesh.transformations.translation_matrix(
                                              [x, y, z])) for r, z in
                ((SO_D / 2, z0 + t - 0.01), (SO_D1 / 2, top - 0.01))]
        m = m + to_man(trimesh.util.concatenate(ring).convex_hull)
        m = m - to_man(cyl("z", x, y, z0 - 0.1, z0 + t + so + 0.1, B_CLEAR / 2))
        m = m - hexagon(x, y, z0 - 0.1, z0 + B_NUT_H, B_NUT_D)
    return m


def cn1_drawer(hull):
    ny0 = h.CN1F_Y0
    floor = to_man(skin_clipped_plate(hull, ny0 - STOP_T, FLOOR_Y1, h.CN1F_Z0 - FLOOR_T, h.CN1F_Z0))
    m = floor
    for s in (1, -1):
        x0, x1 = sorted((s * WALL_X0, s * WALL_X1))
        m = m + to_man(box(x0, x1, ny0 - STOP_T, WALL_Y1, h.CN1F_Z0 - FLOOR_T, SHELF_Z0))
    m = m + to_man(box(-WALL_X1, WALL_X1, ny0 - STOP_T - 0.5, ny0 - 0.5, h.CN1F_Z0, CN1_TOP))
    # bow air passes the stop wall above the lip
    m = m - to_man(box(-16.0, 16.0, ny0 - 4.0, ny0, h.CN1F_Z0 + 7.0, CN1_TOP - 3.0))
    # lip over the carrier's nose, carried by the stop wall
    z = h.CN1F_Z0 + CAR_T + LIP_SLIP
    m = m + to_man(box(-WALL_X1, WALL_X1, ny0 - 0.51, LIP_Y1, z, z + LIP_T))
    fx, fy0, fy1 = FLOOR_WIN
    m = m - to_man(box(-fx, fx, fy0, fy1, h.CN1F_Z0 - FLOOR_T - 1, h.CN1F_Z0 + 0.1))
    for s in (1, -1):
        # carrier screw: nut pocket open below, filled before the drawer is bonded in
        m = m + to_man(cyl("z", s * TAB_X, TAB_Y, h.CN1F_Z0 - 4.6, h.CN1F_Z0, 4.5))
        m = m - to_man(cyl("z", s * TAB_X, TAB_Y, h.CN1F_Z0 - 5, h.CN1F_Z0 + 0.1, M25_CLEAR / 2))
        m = m - hexagon(s * TAB_X, TAB_Y, h.CN1F_Z0 - 4.7, h.CN1F_Z0 - 4.6 + NUT_H)
        # weight windows in the wings, ribs every 13 mm, 8 mm of edge left for the bond
        for y in np.arange(82.0, 119.0, 13.0):
            w = inner_half_width(hull, y, h.CN1F_Z0 - FLOOR_T + 0.05) - 8.0
            if w > WALL_X1 + 7.0:
                x0, x1 = sorted((s * (WALL_X1 + 3.0), s * w))
                m = m - to_man(box(x0, x1, y, y + 9.0, h.CN1F_Z0 - FLOOR_T - 1, h.CN1F_Z0 + 0.1))
        # wall windows let cooling air across CN1
        x0, x1 = sorted((s * (WALL_X0 - 1), s * (WALL_X1 + 1)))
        for y0, y1 in ((66.0, 84.0), (99.0, 122.0)):
            m = m - to_man(box(x0, x1, y0, y1, h.CN1F_Z0 + CAR_T + 0.5, SHELF_Z0 - 5.0))
        # shelf screw bosses: outside the wall, nut slid in from the outboard face
        for y in SH_Y:
            x0, x1 = sorted((s * BOSS_X0, s * (SH_X + 3.4)))
            m = m + to_man(box(x0, x1, y - 4.0, y + 4.0, SHELF_Z0 - 7.0, SHELF_Z0))
            gus = trimesh.Trimesh(vertices=[[s * WALL_X0, y + d, zz] for d in (-4.0, 4.0)
                                            for zz in (SHELF_Z0 - 15.0, SHELF_Z0 - 6.9)]
                                  + [[s * (SH_X + 3.4), y + d, SHELF_Z0 - 6.9]
                                     for d in (-4.0, 4.0)])
            m = m + to_man(gus.convex_hull)
            m = m - to_man(cyl("z", s * SH_X, y, SHELF_Z0 - 6.5, SHELF_Z0 + 0.1, M25_CLEAR / 2))
            m = m - hexagon(s * SH_X, y, SHELF_Z0 - 4.4, SHELF_Z0 - 4.4 + NUT_H)
            x0, x1 = sorted((s * SH_X, s * (SH_X + 5.0)))
            af = _fs("2-56").nut_af / 2 + 0.15
            m = m - to_man(box(x0, x1, y - af, y + af, SHELF_Z0 - 4.4, SHELF_Z0 - 4.4 + NUT_H))
    m = m - to_man(h.observer_board()).translate([0, 0.5, -0.5])     # 0.5 mm off the nose Observer
    return _mesh(m - to_man(hull))  # conform: forward of Y ~76 the floor seats ON the chin skin


def cn1_carrier():
    z0 = h.CN1F_Z0
    y0 = h.CN1F_Y0 - 0.25
    m = to_man(box(-CAR_X, CAR_X, y0, TAB_Y1, z0, z0 + CAR_T))
    m = m - to_man(box(-11.5, 10.0, XFMR_BOX[2] - 1.0, CN1_BY0 + BL - 8.0, z0 - 1, z0 + CAR_T + 1))
    m = with_tie_lugs(with_posts(m, CN1_BY0, z0, CAR_T, SO), CN1_BY0, z0, CAR_T)
    for s in (1, -1):
        m = m - to_man(cyl("z", s * TAB_X, TAB_Y, z0 - 1, z0 + CAR_T + 1, M25_CLEAR / 2))
    return _mesh(m)


def fc1_shelf(hull):
    y0, y1 = h.FC1F_Y0, DRAWER_Y1
    m = to_man(skin_clipped_plate(hull, y0, y1, SHELF_Z0, SHELF_Z0 + SHELF_T, bite=-2.5))
    m = m ^ to_man(box(-SH_W, SH_W, y0, y1, SHELF_Z0 - 1, SHELF_Z0 + SHELF_T + 1))
    m = m - to_man(box(-9.0, 9.0, y0 + 10.0, y1 - 12.0, SHELF_Z0 - 1, SHELF_Z0 + SHELF_T + 1))
    x0, x1, ya, yb = JPWM_BOX[:4]
    m = m - to_man(box(x0 - 0.8, x1 + 0.8, ya - 0.8, yb + 0.8, SHELF_Z0 - 1,
                       SHELF_Z0 + SHELF_T + 1))
    for s in (1, -1):  # wings only where the screws are
        for ya, yb in ((SH_Y[0] + 5.0, SH_Y[1] - 6.0), (SH_Y[1] + 5.0, y1 + 1.0)):
            x0, x1 = sorted((s * 19.0, s * (SH_W + 1)))
            m = m - to_man(box(x0, x1, ya, yb, SHELF_Z0 - 1, SHELF_Z0 + SHELF_T + 1))
        for y in SH_Y:
            m = m - to_man(cyl("z", s * SH_X, y, SHELF_Z0 - 1, SHELF_Z0 + SHELF_T + 1,
                               M25_CLEAR / 2))
    m = with_posts(m, FC1_BY0, SHELF_Z0, SHELF_T, SO_FC1)
    return _mesh(with_tie_lugs(m, FC1_BY0, SHELF_Z0, SHELF_T))


def hatch_box():
    return box(-h.HATCH_X, h.HATCH_X, h.HATCH_Y0, h.HATCH_Y1, h.HATCH_CUT_Z0, 400.0)


SEAM = 0.4  # cover edge to the cut, all round
LEDGE_X, LEDGE_Y = 24.2, (62.8, 134.0)  # clear opening of the frame
FRAME_OUT = 6.0  # frame bonded under the fixed skin, beyond the cut
PAD_T, GAP = 0.3, 1.1  # skim under the cover edge that evens out the skin; squeezed gasket
FRAME_T, FRAME_MIN = 3.0, 1.0  # frame thickness; the least of it over the Observer
OBS_CLR = 0.5
COVER_SCREWS = ((21.0, 66.2), (21.0, 84.0), (21.0, 130.8))  # each side, inside the gasket
HBOSS_R, HBOSS_H = 3.1, 6.5
EDGE_Y, EDGE_GAP = (64.0, 79.0), 1.1  # here the gasket stands on edge in a wider seam
WEB_W = 3.1  # half-width of the web from boss to ledge


def hatch_fastener_xy():
    """The six cover screws, starboard and port."""
    return [(sx * x, y) for sx in (1, -1) for x, y in COVER_SCREWS]


def hatch_parts(hull):
    """Cover, bonded frame, cut hull and squeezed gasket.

    The frame touches the fixed skin outside the cut.  Inside it steps down to a ledge that runs
    unbroken round the opening; the gasket lies on the ledge and the cover squeezes it.  The six
    screw bosses stand inside the gasket and touch the cover, which sets the squeeze."""
    hm = to_man(hull)
    cut = to_man(hatch_box())
    x1, ya, yb = h.HATCH_X, h.HATCH_Y0, h.HATCH_Y1
    xe, (n0, n1) = x1 - EDGE_GAP, EDGE_Y
    notch = [to_man(box(*sorted((sx * xe, sx * 40.0)), n0, n1, h.HATCH_CUT_Z0 - 9.0, 401.0))
             for sx in (1, -1)]
    cover = hm ^ to_man(box(-x1 + SEAM, x1 - SEAM, ya + SEAM, yb - SEAM, h.HATCH_CUT_Z0, 400.0))
    hull_cut = hm - cut
    o = FRAME_OUT
    lx = np.unique(np.round(np.r_[np.arange(-x1 - o, x1 + o + 0.1, 0.5),
                                  [s * v for s in (1, -1) for v in (LEDGE_X, x1 - SEAM, xe)]], 3))
    ly = np.unique(np.round(np.r_[np.arange(ya - o, yb + o + 0.1, 0.5), LEDGE_Y, ya + SEAM,
                                  yb - SEAM], 3))
    outer, under = hatch_seal.roof_faces(hull, lx, ly)
    gx, gy = np.meshgrid(lx, ly, indexing="ij")
    cx, cy = np.meshgrid((lx[1:] + lx[:-1]) / 2, (ly[1:] + ly[:-1]) / 2, indexing="ij")

    def inside(x, y0, y1):
        return (abs(cx) < x) & (cy > y0) & (cy < y1)

    def slab(cells, top, bot):
        return to_man(hatch_seal.hslab(lx, ly, cells, top, bot))

    def low(z):  # least of a field over each cell's corners
        return np.minimum.reduce([z[1:, 1:], z[1:, :-1], z[:-1, 1:], z[:-1, :-1]])
    # the roof steps 12 mm at Y 103 to 109: the seat runs down it on a 45 degree ramp
    pad = hatch_seal.ramp(np.minimum(nd.gaussian_filter(under, 1.5), under) - PAD_T, lx, ly,
                          (1.5, 1.0))
    dx, dy = np.gradient(pad, lx, ly)
    slope = np.minimum(np.sqrt(1 + dx ** 2 + dy ** 2), 1.75)  # gaps are square to the seat
    ledge = pad - GAP * slope
    obs = observer_top(gx, gy) + OBS_CLR
    floor = np.maximum(ledge - FRAME_T * slope, obs)
    # thinner at the middle of the aft ledge, where FC1's boards swing past on the way out
    floor = np.where((abs(gx) < 18.6) & (gy > LEDGE_Y[1] - 1.0) & (gy < LEDGE_Y[1] + 1.1),
                     np.maximum(floor, ledge - 1.8), floor)
    opening = inside(x1, ya, yb)
    seat = opening & ~inside(LEDGE_X, *LEDGE_Y)
    band = seat & inside(x1 - SEAM, ya + SEAM, yb - SEAM)
    firm = seat & (low(ledge - floor) >= FRAME_MIN)
    near = inside(x1 + 1.5, ya - 1.5, yb + 1.5)
    floor_out = np.where(np.pad(near, ((0, 1), (0, 1)), mode="edge"), floor,
                         np.maximum(floor, under - 0.1 - FRAME_T))
    skin = ~opening & (low(under - 0.1 - floor_out) >= FRAME_MIN)
    frame = slab(firm, ledge, np.minimum(floor, ledge - 0.5)) + slab(
        skin, under - 0.1, np.minimum(floor_out, under - 0.6))
    for x, y in hatch_fastener_xy():
        disc = (np.hypot(cx - x, cy - y) < HBOSS_R) & (abs(cx) < LEDGE_X)
        web = (abs(cy - y) < WEB_W) & (cx * np.sign(x) > abs(x)) & (abs(cx) < x1)
        if y < LEDGE_Y[0] + 5.0:  # the forward pair also reach to the forward ledge
            web |= (abs(cx - x) < WEB_W) & (cy < y) & (cy > ya)
        web &= low(ledge - obs) >= FRAME_MIN
        frame = frame + slab(disc, under - 0.02, np.maximum(under - HBOSS_H, obs)) + slab(
            web, ledge, np.maximum(np.minimum(under - HBOSS_H + 1.0, ledge - 0.5), obs))
    frame = frame - hm - slab(seat, ledge + 20.0, ledge)
    cover = cover + slab(band, np.maximum(under, pad) + 0.6, pad) - slab(band, pad, pad - 20.0)
    gasket = slab(band & firm, pad, ledge)
    for q in notch:
        cover = cover - q
    # beside the Observer's aft corners there is no room for a ledge: the strip stands on edge in
    # the seam, on the cut face of the hull
    edge = (cy > n0) & (cy < n1) & (abs(cx) > xe) & (abs(cx) < x1)
    gasket = gasket - slab(edge, outer + 5.0, pad - 0.01) + slab(edge, outer - 0.3, under - 0.2)
    for x, y in hatch_fastener_xy():
        z = float(under[np.abs(lx - x).argmin(), np.abs(ly - y).argmin()])
        frame = frame - to_man(cyl("z", x, y, z - 5.5, z + 2.0, M25_INSERT / 2))
        cover = cover - to_man(cyl("z", x, y, z - 2.0, z + 8.0, M25_CLEAR / 2))
    # the roof folds back under itself at Y 95 to 104: take away what could not rise into place
    near_cut = hull_cut ^ to_man(box(-x1 - o - 1, x1 + o + 1, ya - o - 1, yb + o + 1, 225.0, 300.0))
    for up in np.arange(0.5, 26.0, 0.5):
        frame = frame - near_cut.translate([0, 0, up])
    frame = max(frame.decompose(), key=lambda q: q.volume())
    return _mesh(cover), _mesh(frame), _mesh(hull_cut), _mesh(gasket)


def observer_top(gx, gy):
    """Top of the Observer envelope within OBS_CLR sideways of each grid node; else far below."""
    top, body = np.full(gx.size, -1e9), h.observer_board()
    d = OBS_CLR + 0.25  # half a grid cell more: a face slopes between two nodes
    for sx in (-d, 0.0, d):
        for sy in (-d, 0.0, d):
            o = np.stack([gx.ravel() + sx, gy.ravel() + sy, np.full(gx.size, 400.0)], 1)
            loc, ray, _ = body.ray.intersects_location(o, np.tile([0, 0, -1.0], (gx.size, 1)))
            np.maximum.at(top, ray, loc[:, 2])
    return top.reshape(gx.shape)


ALLOW_XY = 86.0 - 6.0  # MPa, in the layers [REF-MAT-019]
ALLOW_Z = ALLOW_XY / 3.0  # MPa across the layers: ASSUMED, the sheet gives no Z strength
SCREW_N = 0.0037 * 85e3 * 4.44822  # #2-56 stress area in2 x 85 ksi proof ASSUMED (alloy or 18-8)


def statics():
    """Each load path of one node under the design load F, which already holds FOS 3.0."""
    f = FOS * NODE_KG * LIMIT_G * G0
    print(f"retention design load per node: {FOS} x {NODE_KG} kg x {LIMIT_G} g = {f:.1f} N "
          f"({f / 4.44822:.1f} lbf) in every direction, FOS {FOS} included")
    span = TAB_Y - LIP_Y1
    ya, yb = CN1_BY0 + HOLE_IN, CN1_BY0 + BL - HOLE_IN
    aft = f / 2 * ((ya - LIP_Y1) + (yb - LIP_Y1)) / span  # up case, screws; lip takes the rest
    rows = [
        ("CN1 lip, up: bending", (f - aft) * (LIP_Y1 - h.CN1F_Y0 + 0.5)
         / (2 * CAR_X * LIP_T ** 2 / 6), ALLOW_XY),
        ("CN1 carrier aft tab, up: bending", aft * (TAB_Y - yb)
         / ((2 * CAR_X - 2 * M25_CLEAR) * CAR_T ** 2 / 6), ALLOW_XY),
        ("CN1 aft: bearing of 2 screws in the tab", f / (2 * M25_CLEAR * CAR_T), ALLOW_XY),
    ]
    (sx, _), out = board_holes(FC1_BY0)[0], 0.0
    for by in (FC1_BY0 + HOLE_IN, FC1_BY0 + BL - HOLE_IN):  # corner load to the nearest screw
        arm = min(np.hypot(SH_X - abs(sx), by - y) for y in SH_Y)
        out = max(out, f / 4 * arm / (12.0 * SHELF_T ** 2 / 6))
    rows += [
        ("FC1 shelf, up: bending, board screw to shelf screw", out, ALLOW_XY),
        ("FC1 post, side: bending across the layers", f / 4 * SO_FC1
         / (np.pi * (SO_D ** 4 - B_CLEAR ** 4) / (32 * SO_D)), ALLOW_Z),
        ("#0-80 nut on its post: bearing", f / 4 / (np.pi / 4 * (
            _fs("0-80").nut_af ** 2 - B_CLEAR ** 2)), ALLOW_Z),
        ("FC1 shelf screws, side: bearing", f / (4 * M25_CLEAR * SHELF_T), ALLOW_XY),
        ("nut on its 2.5 mm shelf-boss roof: shear across", f / 4
         / (np.pi * _fs("2-56").nut_af * 2.5), ALLOW_Z),
    ]
    ok = True
    for name, s, a in rows:
        ok &= s <= a
        print(f"  {'PASS' if s <= a else 'FAIL'}  {name}: {s:.1f} MPa ({s * 145.04:,.0f} psi) of "
              f"{a:.0f} ({a * 145.04:,.0f} psi), {a / s:.1f} x over the FOS {FOS}")
    tie = FOS * PB2_KG * LIMIT_G * G0
    print(f"  NOTE  PB2-I pull off its pins: {tie:.0f} N ({tie / 4.448:.1f} lbf), "
          f"{tie / 8 / 4.448:.2f} lbf in each of the 8 legs of two ties (WBS NODE-PB2-TIE)")
    lug = tie / 4 * 1.6 / (TIE_W * (SHELF_T - TIE_GROOVE) ** 2 / 6)
    ok &= lug <= ALLOW_XY
    print(f"  {'PASS' if lug <= ALLOW_XY else 'FAIL'}  tie lug: bending: {lug:.1f} MPa "
          f"({lug * 145.04:,.0f} psi) of {ALLOW_XY:.0f}")
    t = max(aft / 2, f / 4)
    ok &= t <= SCREW_N
    print(f"  {'PASS' if t <= SCREW_N else 'FAIL'}  #2-56 screw tension {t:.0f} N ({t / 4.448:.0f} "
          f"lbf) of {SCREW_N:.0f} N ({SCREW_N / 4.448:.0f} lbf)")
    bond = 2 * f / (2 * (FLOOR_Y1 - h.CN1F_Y0) * FLOOR_T)
    print(f"  OPEN  drawer edge bond: both nodes need {bond:.2f} MPa ({bond * 145.04:.0f} psi) in "
          "shear; no adhesive data sheet for PA12-CF is held (bench coupon)")
    if not ok:
        raise SystemExit("statics FAILED")
    return f


def write(tm, path):
    tm.export(path)
    print(f"wrote {os.path.relpath(path, REPO)}  watertight={tm.is_watertight}  "
          f"vol={tm.volume / 1000:.2f} cm3")
    return tm.is_watertight


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--statics", action="store_true")
    a = ap.parse_args()
    statics()
    if a.statics:
        return 0
    hull = trimesh.load(h.MERGED)
    cover, flange, hull_cut, _ = hatch_parts(hull)
    parts = [
        (cn1_drawer(hull), os.path.join(OUT_DIR, "bay_a_cn1_drawer.stl")),
        (cn1_carrier(), os.path.join(OUT_DIR, "bay_a_cn1_carrier.stl")),
        (fc1_shelf(hull), os.path.join(OUT_DIR, "bay_a_fc1_shelf.stl")),
        (cover, os.path.join(OUT_DIR, "bay_a_hatch_cover.stl")),
        (flange, os.path.join(OUT_DIR, "bay_a_hatch_flange.stl")),
        (hull_cut, HULL_OUT),
    ]
    # check every part BEFORE writing any: a failed run never leaves a mixed set
    bad = [os.path.basename(p) for tm, p in parts if not tm.is_watertight]
    if bad:
        print(f"NOT WRITING: non-watertight part(s): {bad}")
        return 1
    ok = all(write(tm, p) for tm, p in parts)
    print("SERVICE PATH:\n" + SERVICE_PATH)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
