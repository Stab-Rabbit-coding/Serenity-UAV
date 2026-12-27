#!/usr/bin/env python3
"""generate_pack_hatch.py -- roof hatch for the flight packs, and its bonded frame (hull frame, mm).

Owner, 2026-12-27 (Brief H5, option X1): the packs go in through a roof hatch one pack wide, port
side.  The hatch is cut from the canonical roof itself, so the outer surface does not change.

Hatch:   the roof skin inside the seam, two ears to starboard for the quarter turns, and three
         tongues under the port sill.  Off: turn both studs, raise the starboard edge, pull it to
         starboard.  It carries no pack load and no hull load; nothing mounts on it.
Frame:   two rails, starboard and port, printed on their own and bonded under the roof along the
         opening; the starboard one has two pads for Camloc 5R2 receptacles [REF-STD-BOLT-003].
         Forward sill = the arming socket's aft wall (tools/generate_arming_plug.py); aft sill = the
         top bar of the battery tray.
Method:  the frame is the space within FRAME_DEEP of the inside skin and FRAME_WIDE of the seam,
         less the packs' way out, the tray, the socket and the avionics trunk, on a 0.5 mm grid,
         then cut to the true hull surface.
Gauge:   --section writes the hull itself, Y 146 to 302, cut open (12 MB, not kept in the repo).
         Print it, bond in the tray, the rails and the socket, and try real packs with their
         leads; the same print is then the load test piece.
NOT done: rain seal, bond coupon, receptacle height and stud grip (sheet gives no mass; the depth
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

OUT = b.ROOT / "airframe/stls/fuselage/head"
SOCKET = b.ROOT / "airframe/stls/fuselage/arming_plug_socket.stl"
TRAY = OUT / "twin_pack_tray.stl"
SEAM = (-3.5, 38.0, 170.0, 296.0)       # X0 X1 Y0 Y1
SEAM_Z = 212.0                          # nothing below this is cut
NECK_Y, NECK_Z = 195.0, 224.0           # forward of here the seam stays above the neck
SEAM_GAP = 0.8                          # hatch to hull, all round
LIFT = (-0.8, 35.2, 171.7, 292.0)       # the packs' way out, between the ledges
FRAME_DEEP, FRAME_WIDE = 5.0, 9.0
EAR_Y, EAR_X, EAR_W = (198.0, 254.0), -10.5, 15.0      # quarter turn stations
EAR_X0 = -18.0
CORNER_R = 2.0                          # seam corners
PAD_T = 4.0                             # frame thickness under a receptacle
STUD_HOLE = 5.5                         # 0.216 in, within the sheet's 0.205 to 0.239 in
REC_HOLE = 7.9                          # 0.311 in, within the sheet's 0.305 to 0.315 in
TONGUE_Y, TONGUE_W, TONGUE_T = (212.0, 243.0, 274.0), 14.0, 1.8
TONGUE_X = (33.0, 42.0)                 # root under the hatch, tip under the port sill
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
    return cut(m, [bx(-60, 60, 100, NECK_Y - grow, 200, NECK_Z - grow)])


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


def build(hull, socket, tray):
    mat, ins = grids(hull)
    gx, gy, gz = np.meshgrid(GX, GY, GZ, indexing="ij", sparse=True)
    x0, x1, y0, y1 = SEAM
    plan = shapely.contains_xy(seam_plan(), *np.meshgrid(GX, GY, indexing="ij"))
    in_seam = plan[:, :, None] & (gz > np.where(gy < NECK_Y, NECK_Z, SEAM_Z))
    d_skin = nd.distance_transform_edt(~mat) * H
    d_seam = nd.distance_transform_edt(~(mat & in_seam)) * H
    lx0, lx1, ly0, ly1 = LIFT
    g = 0.5                                                     # to tray and trunk
    keep = (((gx > lx0) & (gx < lx1) & (gy > ly0) & (gy < ly1))
            | ((abs(gx) < 36.75 + g) & (gy > 168 - g) & (gy < 296 + g) & (gz < 213.5 + g))
            | ((gx > 38) & (gx < 49) & (gz > 192.5) & (gz < 201.5))
            # no ledge under the steep forward port corner: it would stop the hatch sliding off
            | ((gx > 16) & (gx < x1 + 0.6) & (gy < 186) & (gz > NECK_Z - 0.6)))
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
    frame = cut(union([ring] + pads), [hull, tray, socket, slot] + holes)
    # two rails: the forward port corner has no room for a ledge, and aft the tray fills the space
    frame = sorted((q for q in frame.split() if q.volume > 500.0), key=lambda q: q.center_mass[0])
    lid_skin = biggest(both(hull, seam_prism(-SEAM_GAP / 2)))
    # outside the seam the tongue stays under the sill; inside it runs into the hatch skin
    lid = union([lid_skin, cut(tongue, [both(hull, bx(x1 - SEAM_GAP, 80, 140, 310, 190, 280))])])
    for y in EAR_Y:
        outer, _, n = skin_at(hull, EAR_X, y)
        lid = cut(lid, [put(cylinder(STUD_HOLE, -8, 8), local(n, outer))])
    return biggest(lid), frame, rec


def lift_off(lid, fixed):
    """Search for a way to take the hatch off by sliding, lifting and turning about the port seam,
    checking the real meshes at every step (0.5 mm, 1 degree).
    Returns the final tilt in degrees (or None) and the largest overlap on the way, mm3."""
    cost = {}

    def overlap(n):
        if n not in cost:
            m = lid.copy()
            m.apply_transform(trimesh.transformations.rotation_matrix(
                np.radians(n[2]), [0, 1, 0], [SEAM[1], 0, 217.0]))
            m.apply_translation([n[0] * 0.5, 0, n[1] * 0.5])
            cost[n] = sum(both(m, o).volume for o in fixed)
        return cost[n]
    seen, todo = {(0, 0, 0)}, [(0.0, 0.0, (0, 0, 0))]
    for _ in range(150):
        if not todo:
            break
        worst, _, at = heapq.heappop(todo)
        if at[0] <= -12 or at[1] >= 14:                         # tongues are out of their slots
            return at[2], worst
        for d in ((-1, 0, 0), (0, 1, 0), (0, 0, 1), (0, -1, 0), (0, 0, -1), (-1, 1, 0),
                  (-1, 0, 1), (0, -1, 1), (-1, -1, 1)):
            n = (at[0] + d[0], at[1] + d[1], at[2] + d[2])
            if n not in seen and 0 <= n[2] <= 45:
                seen.add(n)
                heapq.heappush(todo, (max(worst, overlap(n)), n[0] - 0.2 * n[1] - 0.1 * n[2], n))
    return None, float("inf")


def main() -> int:
    par = argparse.ArgumentParser()
    par.add_argument("--check", action="store_true", help="do not write the STLs")
    par.add_argument("--section", help="also write the fit gauge / test section to this STL")
    args = par.parse_args()
    hull = trimesh.load(b.HULL)
    near = bx(-70, 70, 140, 315, 190, 275)
    roof = both(hull, near)
    socket, tray = trimesh.load(SOCKET), trimesh.load(TRAY)
    lid, rails, rec = build(roof, socket, tray)
    ok = True

    def line(good, text):
        nonlocal ok
        ok &= bool(good)
        print(f"{'PASS' if good else 'FAIL'}  {text}")
    rho = rho_g_mm3()
    opened = cut(roof, [seam_prism(SEAM_GAP / 2),
                        bx(-ap.HX, ap.HX, ap.YC - ap.HY, ap.YC + ap.HY, 212, 280)])
    removed = both(roof, seam_prism(SEAM_GAP / 2)).volume * rho
    line(len(rails) == 2, f"{len(rails)} frame rails")
    frame = trimesh.util.concatenate(rails)
    for n, m in (("pack_hatch", lid), ("pack_hatch_rail_stbd", rails[0]),
                 ("pack_hatch_rail_port", rails[-1])):
        line(m.is_volume and m.body_count == 1,
             f"{n}: one closed body, {m.volume * rho:.1f} g, CG Y {m.center_mass[1]:.0f}")
        if not args.check:
            save(m, OUT / f"{n}.stl")
    bay = biggest(cut(both(hull, bx(-120, 120, 146, 302, 160, 275)),
                      [seam_prism(SEAM_GAP / 2),
                       bx(-ap.HX, ap.HX, ap.YC - ap.HY, ap.YC + ap.HY, 212, 280)]))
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
    way = bx(0.2, 0.2 + b.PACK_W, 172.5, 172.5 + b.PACK_L, 173, 275)
    hits = {n: both(way, m).volume for n, m in
            (("frame", frame), ("socket", socket), ("tray", tray), ("hull as cut", opened))}
    line(max(hits.values()) < 1.0, "port pack lifts straight out: "
         + ", ".join(f"{n} {v:.0f} mm3" for n, v in hits.items()))
    tilt, rub = lift_off(lid, [opened, frame, tray])
    line(tilt is not None and rub < 5.0, f"hatch comes off its tongues: way out "
         f"{'found' if tilt is not None else 'NOT found'}, largest overlap {rub:.1f} mm3")
    for y, room in rec:
        line(room >= 5.0, f"quarter turn at Y {y:.0f}: {room:.1f} mm ({room / b.IN:.2f} in) under "
                          f"the pad; receptacle depth REQUIRES VERIFICATION")
    print(f"      roof cut away {removed:.1f} g; two receptacles {2 * REC_G:.1f} g; net change "
          f"{(lid.volume + frame.volume) * rho - removed + 2 * REC_G:+.1f} g without studs or seal")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
