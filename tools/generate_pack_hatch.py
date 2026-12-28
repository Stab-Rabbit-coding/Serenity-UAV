#!/usr/bin/env python3
"""generate_pack_hatch.py -- roof hatch for the flight packs, and its bonded frame (hull frame, mm).

Owner, 2026-12-27 (Brief H5, option X1): the packs go in through a roof hatch one pack wide, port
side.  The hatch is cut from the canonical roof itself, so the outer surface does not change.

Hatch:   the roof skin inside the seam, two ears to starboard for the quarter turns, and three
         tongues under the port sill.  Off: turn both studs, raise the starboard edge, pull it to
         starboard.  It carries no pack load and no hull load; nothing mounts on it.
Frame:   two rails, starboard and port, and an aft bar, printed on their own and bonded under the
         roof along the opening; the starboard rail has two pads for Camloc 5R2 receptacles
         [REF-STD-BOLT-003].  The rails meet on the arming socket's aft wall and are bonded to it
         (tools/generate_arming_plug.py).  Rails first, then the battery tray, then the aft bar:
         no other order goes together (tools/pack_bay_way_in.py).  The aft ledge is thin where it
         crosses the tray: it is bonded down to it, TRAY_GAP being the bond line.
Seal:    owner, 2026-12-27: hidden soft gasket.  A strip of soft closed-cell silicone, 1/16 x 3/32
         in [REF-MAT-021], bonded on a ledge that runs unbroken round the opening, inside the ears
         so that the stud holes are outside it.  The hatch edge has a 1.8 mm rim over the ledge;
         rim and ledge follow one smooth surface, the squeezed gasket apart.  The ears seat on the
         receptacle pads and set the squeeze.  Bow and squeeze: tools/hatch_seal_fe.py.
Method:  the frame is the space within FRAME_DEEP of the inside skin and FRAME_WIDE of the seam,
         less the packs' way out, the tray, the socket and the avionics trunk, on a 0.5 mm grid,
         then cut to the true hull surface.
Gauge:   --section writes the hull itself, Y 146 to 302, cut open (12 MB, not kept in the repo).
         Print it, bond in the tray, the rails and the socket, and try real packs with their
         leads; the same print is then the load test piece.
NOT done: water test, bond coupon, receptacle height and stud grip (sheet gives no mass; the depth
         requires verification), load test.  The hull itself is cut only at S48.

Usage:   python3 tools/generate_pack_hatch.py [--check] [--section FILE]   (1 min; exit 1 on a FAIL)
Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP
AI note: Written by Claude Opus 5.6 (Anthropic) under the author's direction, 2026-12-27.
         ENGINEERING REVIEW REQUIRED.
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""
from __future__ import annotations

import argparse
import heapq
import math
import sys

import manifold3d
import numpy as np
import shapely
import trimesh
from scipy import ndimage as nd
from skimage import measure

import brief_h5_pack_access as b
import generate_arming_plug as ap
from belly_panel_fastener_fit import REC_G, REC_L, REC_W
from fdm_materials import rho_g_mm3
from hatch_seal import hslab

OUT = b.ROOT / "airframe/stls/fuselage/head"
SOCKET = b.ROOT / "airframe/stls/fuselage/arming_plug_socket.stl"
TRAY = OUT / "twin_pack_tray.stl"
SEAM = (-3.5, 38.0, 170.0, 296.0)       # X0 X1 Y0 Y1
SEAM_Z = 208.0                          # nothing below this is cut
NECK_Z = 220.3                          # lowest gasket seat at the neck, where the roof is thick
SEAM_GAP = 0.8                          # hatch to hull, all round
LIFT = (-0.3, 35.2, 173.2, 292.0)       # the packs' way out, between the ledges
PACK_X0, PACK_Y0 = 0.2, 174.0           # pack on its way out; stowed it may sit 1.5 mm further fwd
RIM = 1.8                               # doubler under the hatch edge; the tongues grow out of it
RIB = (0.3, 8.0, 230.0, 291.5)          # rib over the pack: the flat aft end bows without it
RIB_D, RIB_Z = 5.0, 212.0               # depth where there is room; never below this (pack 210.25)
RIM_W = 5.0                             # from the hatch edge
RIM_END = (281.0, 285.0)                # the rim fades out here: the roof comes down on the tray
RIM_END_S = 6.0                        # and this much sooner to starboard, where the tray is higher
GASKET_T, GASKET_W = 25.4 / 16, 25.4 * 3 / 32          # strip of soft closed-cell silicone
GAP_S, GAP_P = 1.1, 0.8                 # squeezed height at the studs / at the tongues, which give
GAP_FWD = 0.1                           # more at the steep forward port corner, for the way off
GAP_AFT = 0.3                           # less at the aft starboard corner, 40 mm from the last stud
SPLIT_X = 17.0                          # butt joint of the two rails, forward end
SPLIT_Y = 296.2                         # and of both to the aft bar, just behind the tray
TRAY_IN = [(0, 0, 0), (0, -1.0, -1.0), (2, -1.6, -1.6), (8, -2.0, -1.9), (15, -2.6, -2.3),
           (36, -2.6, -2.3), (46, -2.6, -3.6), (60, -3.4, -8.7)]  # tray, out: aft, up mm, nose down
TRAY_PIVOT = (0.0, 232.0, 191.0)
TRAY_GAP = 0.3                          # room left round it (tools/pack_bay_way_in.py)
LEDGE_T = 3.0                           # ledge under the gasket (thinner where it lies on the tray)
FRAME_DEEP, FRAME_WIDE = 6.0, 9.0
EAR_Y, EAR_X, EAR_W = (198.0, 254.0), -10.5, 15.0      # quarter turn stations
EAR_X0 = -18.0
CORNER_R = 2.0                          # seam corners
PAD_T = 4.0                             # frame thickness under a receptacle
STUD_HOLE = 5.5                         # 0.216 in, within the sheet's 0.205 to 0.239 in
REC_HOLE = 7.9                          # 0.311 in, within the sheet's 0.305 to 0.315 in
TONGUE_Y, TONGUE_W, TONGUE_T = (212.0, 243.0, 274.0), 14.0, 1.8
TONGUE_X = (33.0, 40.2)                 # root under the hatch, tip under the port sill
FIT = 0.3
H = 0.5                                 # grid
GX, GY, GZ = np.arange(-30, 56, H), np.arange(148, 308, H), np.arange(196, 266, H)


def bx(x0, x1, y0, y1, z0, z1):
    return trimesh.creation.box(bounds=[[x0, y0, z0], [x1, y1, z1]])


def union(p):
    return trimesh.boolean.union(p, engine="manifold")


def cut(a, p):
    return trimesh.boolean.difference([a, *p], engine="manifold")


def save(m, path):
    """Write an STL with facets that matter less than 0.01 mm merged."""
    q = manifold3d.Manifold(manifold3d.Mesh(m.vertices.astype("f4"), m.faces.astype("u4")))
    q = q.simplify(0.01).to_mesh()
    trimesh.Trimesh(q.vert_properties[:, :3], q.tri_verts).export(path)


def both(*p):
    return trimesh.boolean.intersection(list(p), engine="manifold")


def biggest(m):
    return max(m.split(only_watertight=False), key=lambda q: abs(q.volume))


def grids(hull):
    """Hull material and the space under the roof, on the grid."""
    gx, gz = np.meshgrid(GX, GZ, indexing="ij")
    mat = np.zeros((len(GX), len(GY), len(GZ)), bool)
    for j, y in enumerate(GY):
        mat[:, j] = shapely.contains_xy(b.section(hull, y + 0.013), gx, gz)
    return mat, np.logical_or.accumulate(mat[:, :, ::-1], 2)[:, :, ::-1] & ~mat


def solid(field, keep_one=False):
    """Smooth closed mesh of field > 0.  Values are distances in mm, clipped by the caller."""
    f = nd.gaussian_filter(np.pad(np.clip(field, -2, 2), 1, constant_values=-2.0), 0.6)
    v, t, _, _ = measure.marching_cubes(f, 0.0137)
    m = trimesh.Trimesh(v * H + [GX[0] - H, GY[0] - H, GZ[0] - H], t[:, ::-1])
    if m.volume < 0:
        m.invert()
    return trimesh.boolean.union([biggest(m) if m.body_count > 1 and keep_one else m],
                                 engine="manifold", check_volume=False)


def dist(mask):
    """Signed distance to the edge of a mask, mm, positive inside."""
    return (nd.distance_transform_edt(mask) - nd.distance_transform_edt(~mask)) * H


def seam_plan(grow=0.0):
    """Seam from above: the opening and its two ears, corners rounded."""
    x0, x1, y0, y1 = SEAM
    p = shapely.union_all([shapely.box(x0, y0, x1, y1)]
                          + [shapely.box(EAR_X0, y - EAR_W / 2, x0 + 5, y + EAR_W / 2)
                             for y in EAR_Y])
    return p.buffer(CORNER_R).buffer(-2 * CORNER_R).buffer(CORNER_R + grow)


def seam_prism(grow=0.0):
    m = trimesh.creation.extrude_polygon(seam_plan(grow), 280.0 - SEAM_Z + grow)
    m.apply_translation([0, 0, SEAM_Z - grow])
    return m


def cutter(s):
    """What the opening takes out: down to the ledge inside the seal, right through at the ears."""
    ears = bx(-60, SEAM[0] - SEAM_GAP / 2 + 0.01, 100, 310, 200, 290)
    return both(seam_prism(SEAM_GAP / 2), union([s["above"], ears]))


def skin_at(hull, x, y):
    """Outer point, inner point and outward normal of the roof at (x, y)."""
    pt, _, tri = hull.ray.intersects_location([[x + 0.003, y + 0.007, 300.0]], [[0, 0, -1.0]])
    k = np.argsort(-pt[:, 2])[:2]
    near = hull.ray.intersects_location(
        [[x + dx, y + dy, 300.0] for dx in (-4, 4) for dy in (-4, 4)], [[0, 0, -1.0]] * 4)
    top = [near[0][near[1] == i][:, 2].max() for i in range(4)]
    sx = (top[2] + top[3] - top[0] - top[1]) / 16
    sy = (top[1] + top[3] - top[0] - top[2]) / 16
    n = np.array([-sx, -sy, 1.0])
    return pt[k[0]], pt[k[1]], n / np.linalg.norm(n)


def local(n, at):
    """Pose with Z along the roof normal and Y as near aft as it can be."""
    u = np.cross([0, 1.0, 0], n)
    u /= np.linalg.norm(u)
    t = np.eye(4)
    t[:3, 0], t[:3, 1], t[:3, 2], t[:3, 3] = u, np.cross(n, u), n, at
    return t


def put(m, pose):
    m.apply_transform(pose)
    return m


def cylinder(d, z0, z1):
    c = trimesh.creation.cylinder(radius=d / 2, height=z1 - z0, sections=48)
    c.apply_translation([0, 0, (z0 + z1) / 2])
    return c


def gap(x, y):
    """Squeezed height of the gasket as drawn, before the hatch bows (hatch_seal_fe.py)."""
    f = np.clip((x - SEAM[0]) / (SEAM[1] - SEAM[0]), 0, 1)
    return (GAP_S + (GAP_P - GAP_S) * f + GAP_FWD * f * np.clip((190 - y) / 8, 0, 1)
            - GAP_AFT * (1 - f) * np.clip((y - EAR_Y[1]) / (SEAM[3] - EAR_Y[1]), 0, 1))


def seal(hull):
    """The gasket's seat: rim under the hatch, ledge, and the space between them.

    One smooth surface, the underside of the rim, sets both; the ledge is the squeezed gasket lower.
    The seat runs inside the ears, so the stud holes are outside the seal."""
    x0, x1, y0, y1 = SEAM
    e = SEAM_GAP / 2
    xs = np.arange(x0 - 1.0, x1 + 1.01, 0.5)
    ys = np.arange(y0 - 1.0, y1 + 1.01, 0.5)
    lx = np.unique(np.round(np.r_[xs, x0 - e, x0 + e, x1 - e, x1 + e, LIFT[0], LIFT[1]], 3))
    ly = np.unique(np.round(np.r_[ys, y0 - 0.1, y0 + e, y1 - e, y1 + e, LIFT[2], LIFT[3]], 3))
    gx, gy = np.meshgrid(lx, ly, indexing="ij")
    o = np.stack([gx.ravel() + 0.003, gy.ravel() + 0.007, np.full(gx.size, 300.0)], 1)
    loc, ray, _ = hull.ray.intersects_location(o, np.tile([0, 0, -1.0], (gx.size, 1)))
    under = np.full(gx.size, np.nan)
    for k in np.argsort(-loc[:, 2]):                            # second hit = inside face
        a = ray[k]
        under[a] = -1e9 if np.isnan(under[a]) else (loc[k, 2] if under[a] == -1e9 else under[a])
    under = under.reshape(gx.shape)
    outer = np.full(gx.size, -1e9)
    np.maximum.at(outer, ray, loc[:, 2])
    outer = outer.reshape(gx.shape)
    # the published roof has a groove at Y 264 to 267 that leaves 0.1 mm of skin (HULL-JOIN-Y260)
    groove = (gy > 255) & (gy < 275)
    thin = nd.binary_dilation(groove & (outer - under < 1.8), iterations=2)
    under = np.where(groove, np.minimum(under, outer - 2.0), under)
    smooth = np.minimum(nd.gaussian_filter(under, 1.5), under)
    dx, dy = np.gradient(nd.gaussian_filter(under, 3.0), lx, ly)
    nz = 1.0 / np.sqrt(1 + dx ** 2 + dy ** 2)
    f = np.clip((gx - x0) / (x1 - x0), 0, 1)                    # 0 at the studs, 1 at the tongues
    fade = np.clip((RIM_END[1] - RIM_END_S * (1 - f) - gy) / (RIM_END[1] - RIM_END[0]), 0, 1)
    rim = fade * (smooth - RIM / nz) + (1 - fade) * under
    rim = np.maximum(rim, np.where(gy < 200, NECK_Z, 0.0))
    ledge = rim - gap(gx, gy) / nz
    cx, cy = np.meshgrid((lx[1:] + lx[:-1]) / 2, (ly[1:] + ly[:-1]) / 2, indexing="ij")

    def inside(a, b_, c, d):
        return (cx > a) & (cx < b_) & (cy > c) & (cy < d)
    lid = inside(x0 + e, x1 - e, y0 + e, y1 - e)
    land = lid & ~inside(*LIFT)
    band = lid & ~inside(x0 + e + RIM_W, x1 - e - RIM_W, y0 + e + RIM_W, y1 - e - RIM_W)
    seat = inside(x0 - e, x1 + e, y0 - 0.1, y1 + e) & ~inside(*LIFT)
    hole = inside(x0 - e, x1 + e, y0 - 0.1, y1 + e)
    part = {"patch": hslab(lx, ly, lid & thin[1:, 1:], outer - 0.02, under),
            "rim": hslab(lx, ly, band & (cy < RIM_END[1]), np.maximum(under, rim) + 0.6, rim),
            "rib": hslab(lx, ly, inside(*RIB) | inside(RIB[0], 34.7, 284.0, RIB[3]), under + 0.6,
                         np.minimum(np.maximum(smooth - RIB_D, RIB_Z), under - 0.2)),
            "ledge": hslab(lx, ly, seat, ledge, ledge - LEDGE_T / nz),
            "above": hslab(lx, ly, hole, ledge + 60, ledge),
            "below": hslab(lx, ly, lid, rim, rim - 40),
            "gasket": hslab(lx, ly, land, rim, ledge)}
    return part


def stations(path, step):
    """The stations of a path, no more than `step` (mm or degrees) apart."""
    for a, b2 in zip(path, path[1:]):
        a3, b3 = np.array(a, float), np.array(b2, float)
        yield from np.linspace(a3, b3, int(np.ceil(abs(b3 - a3).max() / step)), endpoint=False)
    yield np.array(path[-1], float)


def tray_swept(tray):
    """The tray over the last 2.4 in (60 mm) of its way in, grown by TRAY_GAP: rails go first."""
    out = []
    for aft, up, deg in stations(TRAY_IN, 1.0):
        at = trimesh.transformations.rotation_matrix(math.radians(deg), [1, 0, 0], TRAY_PIVOT)
        at[:3, 3] += [0, aft, up]
        for d in ((0, 0, 0), *(np.eye(3)[[0, 0, 2, 2]] * [[1], [-1], [1], [-1]])):
            m = tray.copy()
            m.apply_translation(np.array(d) * TRAY_GAP)
            m.apply_transform(at)
            out.append(m)
    return union(out)


def build(hull, socket, tray):
    mat, ins = grids(hull)
    gx, gy, gz = np.meshgrid(GX, GY, GZ, indexing="ij", sparse=True)
    x0, x1, y0, y1 = SEAM
    plan = shapely.contains_xy(seam_plan(), *np.meshgrid(GX, GY, indexing="ij"))
    in_seam = plan[:, :, None] & (gz > SEAM_Z)
    d_skin = nd.distance_transform_edt(~mat) * H
    d_seam = nd.distance_transform_edt(~(mat & in_seam)) * H
    lx0, lx1, ly0, ly1 = LIFT
    g = 0.5                                                     # to tray and trunk
    keep = (((gx > lx0) & (gx < lx1) & (gy > ly0) & (gy < ly1))
            | ((abs(gx) < 37.15 + g) & (gy > 168 - g) & (gy < 296 + g) & (gz < 213.9 + g))
            | ((gx > 38) & (gx < 49) & (gz > 192.5) & (gz < 201.5)))
    room = (ins | mat) & ~keep & (gz > 200) & (gy < 305) & (gy > ap.YC + ap.HY + ap.WALL + FIT)
    f = np.minimum.reduce([FRAME_DEEP - d_skin, FRAME_WIDE - d_seam, dist(room)])
    ring = solid(np.where(mat, np.minimum(np.minimum(1.0, FRAME_WIDE - d_seam), dist(room)), f))
    # fastener pads, square to the skin
    pads, holes, rec = [], [], []
    for y in EAR_Y:
        _, inner, n = skin_at(hull, EAR_X, y)
        pose = local(n, inner)
        pads.append(put(bx(-REC_W / 2 - 3, REC_W / 2 + 3, -REC_L / 2 - 2, REC_L / 2 + 2,
                           -PAD_T, 1.5), pose))
        holes += [put(cylinder(REC_HOLE, -PAD_T - 5, 1.0), pose)]
        for s in (-1, 1):
            r = cylinder(2.5, -PAD_T - 5, 1.0)                  # rivets 0.750 in apart
            r.apply_translation([0, s * 0.375 * b.IN, 0])
            holes.append(put(r, pose))
        rec.append((y, float((inner - n * PAD_T)[2] - 213.9)))
    # tongues: a layer under the skin, rooted in the hatch, sliding under the port sill
    tz = np.zeros_like(mat)
    for y in TONGUE_Y:
        tz |= (gx > TONGUE_X[0]) & (gx < TONGUE_X[1]) & (abs(gy - y) < TONGUE_W / 2) & (gz > 206)
    layer = np.minimum.reduce([TONGUE_T + FIT - d_skin, dist(tz & (ins | mat)),
                              np.where(gx > x1 - 1.5, np.where(mat, -1.0, d_skin - FIT), 2.0)])
    tongue = solid(layer)
    slot = solid(np.minimum(TONGUE_T + 3 * FIT - d_skin, dist(nd.binary_dilation(
        tz, iterations=int(round(2 * FIT / H))) & (ins | mat))))
    s = seal(hull)
    frame = cut(union([cut(union([ring] + pads), [s["above"]]), s["ledge"]]),
                [hull, tray, socket, slot] + holes)
    # Two rails go in through the opening before the tray, and the aft bar after it: with the tray
    # in, neither rail can pass between it and the roof.  Butt joints on the socket and the bar.
    swept = tray_swept(tray)
    frame = [biggest(cut(both(frame, bx(*a, 100, SPLIT_Y - 0.1, 100, 300)), [swept]))
             for a in ((-80, SPLIT_X), (SPLIT_X, 80))] + [
        biggest(both(frame, bx(-80, 80, SPLIT_Y, 320, 100, 300)))]
    lid_skin = biggest(cut(both(hull, seam_prism(-SEAM_GAP / 2)), [s["below"]]))
    # outside the seam the tongue stays under the sill; inside it runs into the hatch skin
    tongue = cut(tongue, [both(hull, bx(x1 - SEAM_GAP, 80, 140, 310, 190, 280)), s["below"]])
    lid = union([lid_skin, both(s["rim"], seam_prism(-SEAM_GAP / 2)), s["rib"], s["patch"], tongue])
    for y in EAR_Y:
        outer, _, n = skin_at(hull, EAR_X, y)
        lid = cut(lid, [put(cylinder(STUD_HOLE, -8, 8), local(n, outer))])
    return biggest(lid), frame, rec, s


def seat_gaps(gasket, lid, fixed):
    """Stations, 1 mm apart along the gasket, where the hatch or the ledge does not touch it."""
    x0, x1, y0, y1 = SEAM
    mx, my = (x0 + 0.4 + LIFT[0]) / 2, (y0 + 0.4 + LIFT[2]) / 2
    px, py = (x1 - 0.4 + LIFT[1]) / 2, (y1 - 0.4 + LIFT[3]) / 2
    at = np.array([(x, y) for y in np.arange(my, py, 1.0) for x in (mx, px)]
                  + [(x, y) for x in np.arange(mx, px, 1.0) for y in (my, py)]) + [0.003, 0.007]
    o = np.column_stack([at, np.full(len(at), 300.0)])

    def z(m):
        loc, ray, _ = m.ray.intersects_location(o, np.tile([0, 0, -1.0], (len(o), 1)))
        return [np.sort(loc[ray == i][:, 2]) for i in range(len(o))]
    g, up, low = z(gasket), z(lid), z(trimesh.util.concatenate(fixed))
    bad = []
    for i, (gi, u, w) in enumerate(zip(g, up, low)):
        if len(gi) < 2 or np.min(np.abs(u - gi[-1]), initial=9) > 0.15 \
                or np.min(np.abs(w - gi[0]), initial=9) > 0.15:
            bad.append(tuple(at[i]))
    return bad, len(at)


def lift_off(lid, fixed):
    """Search for a way to take the hatch off by sliding, lifting and turning about the port seam.
    Steps 0.25 mm and 0.5 degree; the hatch sits up to 0.3 mm aft in its gap once it is tilted.
    Searched on the port side, where the tongues are, then checked with the whole parts.
    Returns the final tilt in degrees (or None) and the largest overlap on the way, mm3."""
    def pose(m, n):
        m = m.copy()
        m.apply_transform(trimesh.transformations.rotation_matrix(
            np.radians(n[2] / 2), [0, 1, 0], [SEAM[1], 0, 217.0]))
        m.apply_translation([n[0] / 4, min(0.3, 0.05 * n[2]), n[1] / 4])
        return m
    half = bx(24, 80, 140, 320, 150, 300)
    lid_p = both(lid, half)
    fixed_p = [q for q in (both(o, half) for o in fixed) if q.volume > 0]      # stbd rail: none
    start = (0, 0, 0)
    seen, todo, at, worst = {start: None}, [(0.0, 0.0, start)], None, 0.0
    for _ in range(600):
        if not todo:
            return None, float("inf")
        worst, _, at = heapq.heappop(todo)
        if at[0] <= -24 or at[1] >= 28:                         # tongues are out of their slots
            break
        for d in ((-1, 0, 0), (0, 1, 0), (0, 0, 1), (0, -1, 0), (0, 0, -1), (-1, 1, 0),
                  (-1, 0, 1), (0, -1, 1), (-1, -1, 1)):
            n = (at[0] + d[0], at[1] + d[1], at[2] + d[2])
            if n not in seen and 0 <= n[2] <= 90:
                seen[n] = at
                m = pose(lid_p, n)
                rub = max(worst, sum(both(m, o).volume for o in fixed_p))
                heapq.heappush(todo, (rub, n[0] - 0.2 * n[1] - 0.1 * n[2], n))
    else:
        return None, float("inf")
    tilt = at[2] / 2
    while at is not None:
        m = pose(lid, at)
        worst = max(worst, sum(both(m, o).volume for o in fixed))
        at = seen[at]
    return tilt, worst


def main() -> int:
    par = argparse.ArgumentParser()
    par.add_argument("--check", action="store_true", help="do not write the STLs")
    par.add_argument("--section", help="also write the fit gauge / test section to this STL")
    args = par.parse_args()
    hull = trimesh.load(b.HULL)
    near = bx(-70, 70, 140, 315, 190, 275)
    roof = both(hull, near)
    socket, tray = trimesh.load(SOCKET), trimesh.load(TRAY)
    lid, rails, rec, s = build(roof, socket, tray)
    ok = True

    def line(good, text):
        nonlocal ok
        ok &= bool(good)
        print(f"{'PASS' if good else 'FAIL'}  {text}")
    rho = rho_g_mm3()
    opened = cut(roof, [cutter(s), bx(-ap.HX, ap.HX, ap.YC - ap.HY, ap.YC + ap.HY, 212, 280)])
    removed = (roof.volume - cut(roof, [cutter(s)]).volume) * rho
    line(len(rails) == 3, f"{len(rails)} frame parts")
    frame = trimesh.util.concatenate(rails)
    for n, m in (("pack_hatch", lid), ("pack_hatch_rail_stbd", rails[0]),
                 ("pack_hatch_rail_port", rails[1]), ("pack_hatch_bar_aft", rails[2])):
        line(m.is_volume and m.body_count == 1,
             f"{n}: one closed body, {m.volume * rho:.1f} g, CG Y {m.center_mass[1]:.0f}")
        if not args.check:
            save(m, OUT / f"{n}.stl")
    bay = biggest(cut(both(hull, bx(-120, 120, 146, 302, 160, 275)),
                      [cutter(s), bx(-ap.HX, ap.HX, ap.YC - ap.HY, ap.YC + ap.HY, 212, 280)]))
    size = " x ".join(f"{v / b.IN:.1f}" for v in bay.extents)
    line(bay.is_volume, f"fit gauge and test section: {size} in, {bay.volume * rho:.0f} g")
    if args.section:
        save(bay, args.section)
    for n, m in (("hull as cut", opened), ("tray", tray), ("arming socket", socket)):
        for q, p in (("hatch", lid), ("frame", frame)):
            v = both(m, p).volume
            line(v < 2.0, f"{q} clear of the {n}: {v:.1f} mm3")
    v = both(lid, frame).volume
    line(v < 2.0, f"hatch clear of the frame: {v:.1f} mm3")
    way = bx(PACK_X0, PACK_X0 + b.PACK_W, PACK_Y0, PACK_Y0 + b.PACK_L, 173, 275)
    hits = {n: both(way, m).volume for n, m in
            (("frame", frame), ("socket", socket), ("tray", tray), ("hull as cut", opened))}
    v = both(lid, bx(-0.5, 36, 172, 292, 171, 210.25)).volume
    line(v < 1.0, f"hatch clear of the stowed pack: {v:.1f} mm3")
    short, total = seat_gaps(s["gasket"], lid, [opened, *rails, tray])
    line(not short, f"gasket seat unbroken: {total - len(short)} of {total} stations squeezed "
                    "as drawn")
    line(max(hits.values()) < 1.0, "port pack lifts straight out: "
         + ", ".join(f"{n} {v:.0f} mm3" for n, v in hits.items()))
    tilt, rub = lift_off(lid, [opened, *rails, tray])
    line(tilt is not None and rub < 5.0, f"hatch comes off its tongues: way out "
         f"{'found' if tilt is not None else 'NOT found'}, largest overlap {rub:.1f} mm3")
    for sta, room in rec:
        line(room >= 5.0, f"quarter turn at Y {sta:.0f}: {room:.1f} mm ({room / b.IN:.2f} in) "
                          f"under the pad; receptacle depth REQUIRES VERIFICATION")
    print(f"      roof cut away {removed:.1f} g; two receptacles {2 * REC_G:.1f} g; net change "
          f"{(lid.volume + frame.volume) * rho - removed + 2 * REC_G:+.1f} g without studs or seal")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
