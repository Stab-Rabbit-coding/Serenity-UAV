#!/usr/bin/env python3
"""brief_h6_render.py -- render the Brief H6 antenna stations on the real hull meshes.

Run:  blender -b -noaudio -P tools/brief_h6_render.py -- OUT_DIR [VIEW ...]
Needs both hull tarballs unpacked in airframe/stls/fuselage (git-ignored):
head_cargo_shell24_2mm_merged.stl (Bay A hatch lid in place) and middle_rear_shell24_2mm_merged.stl.
Hull frame, mm: X port +, Y aft +, Z up. Writes OUT_DIR/*.png and OUT_DIR/views.json (camera data
used by brief_h6_antenna_fig.py to place labels). Antenna elements are drawn at the measured feature
stations; wire diameters are ASSUMED.
"""
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parent.parent
STL = ROOT / "airframe" / "stls" / "fuselage"
ARGS = sys.argv[sys.argv.index("--") + 1:]
OUT = Path(ARGS[0])
ONLY = ARGS[1:]                      # optional view names; default all

ORANGE, BLUE, PINK, TEAL, RED = (
    (0.95, 0.30, 0.02), (0.02, 0.18, 0.85), (0.80, 0.02, 0.45),
    (0.0, 0.42, 0.36), (0.75, 0.02, 0.02))

SPINE_X, SPINE_Z = 42.6, 249.8      # fifth spine pair, section centers (measured)
ROOT_Y, TIP_Y = 82.0, 105.0         # bulb start and canonical tip (measured)
SKID = [(49.0, 545, 97.9), (46.9, 560, 98.8), (46.8, 575, 99.9), (46.3, 590, 101.5),
        (45.7, 605, 103.9), (44.9, 620, 106.9), (42.2, 635, 109.9), (39.3, 650, 113.5),
        (36.3, 665, 117.8), (31.7, 680, 123.5)]    # port skid cavity centers (measured)
PIPE = [(5.3, 549, 94.0), (5.3, 577, 93.9), (5.3, 590, 97.7), (5.3, 603, 101.9),
        (5.3, 609, 103.8)]                          # port belly pipe centers (measured)
BAR = [(-50, 621, 98.0), (-36, 621, 95.6), (0, 621, 94.6), (36, 621, 95.6), (50, 621, 98.0)]
FORK = [(29.9, 13, 202), (30.4, 19, 202.6), (30.4, 19, 209.2), (30.6, 13, 209.6)]
# 49 MHz wire height (owner 2026-12-28 14:22Z, below the wings): along the flat side of the gear
# box, then up onto the hood over the aft leg
KNOTS = ((130, 186), (200, 170), (262, 150), (290, 108), (366, 108), (397, 137), (485, 135))
# along the gear box's hood over the moved aft leg, above the leg's swing, then over the hull
# joint (x, y at Z 137, read from the rebuilt box; the published hull still has the old one)
BRIDGE = ((93.0, 397), (93.0, 410), (94.0, 415), (92.0, 425), (86.0, 431), (83.0, 436), (78.0, 443))


def read_stl(name):
    raw = np.fromfile(STL / name, dtype=np.dtype(
        [("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]), offset=84)
    return raw["v"].copy()


def material(name, color, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = 0.55
    b.inputs["Alpha"].default_value = alpha
    return m


def tri_object(name, tri, mat, tag):
    me = bpy.data.meshes.new(name)
    n = len(tri)
    me.vertices.add(3 * n)
    me.vertices.foreach_set("co", tri.astype("f4").ravel())
    me.loops.add(3 * n)
    me.loops.foreach_set("vertex_index", np.arange(3 * n, dtype="i4"))
    me.polygons.add(n)
    me.polygons.foreach_set("loop_start", np.arange(0, 3 * n, 3, dtype="i4"))
    me.update(calc_edges=True)
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    ob["tag"] = tag
    bpy.context.scene.collection.objects.link(ob)
    return ob


def tube(points, radius, mat, tag):
    cu = bpy.data.curves.new("tube", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = radius
    cu.use_fill_caps = True
    sp = cu.splines.new("POLY")
    sp.points.add(len(points) - 1)
    for q, p in zip(sp.points, points):
        q.co = (*p, 1)
    cu.materials.append(mat)
    ob = bpy.data.objects.new("tube", cu)
    ob["tag"] = tag
    bpy.context.scene.collection.objects.link(ob)


def box(center, size, mat, tag):
    c, h = np.array(center, float), np.array(size, float) / 2
    p = [c + h * np.array(s) for s in ((-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1),
                                       (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1))]
    f = ((0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5),
         (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7))
    tri_object("box", np.array([[p[i] for i in t] for t in f]), mat, tag)


def near(c, points, radius):
    """Mask of centroids within radius of a polyline."""
    best = np.full(len(c), 1e9)
    for a, b in zip(np.array(points[:-1], float), np.array(points[1:], float)):
        d = b - a
        t = np.clip((c - a) @ d / (d @ d), 0, 1)
        best = np.minimum(best, np.linalg.norm(c - a - t[:, None] * d, axis=1))
    return best < radius


def windows(c):
    """Triangles (by centroid) of the features drawn see-through (an antenna is inside)."""
    out = np.zeros(len(c), bool)
    k = (c[:, 1] > 540) & (c[:, 0] > 20) & (c[:, 2] < 140)
    if k.any():
        out[k] = near(c[k], [(49.0, 538, 97.5)] + SKID + [(29.0, 692, 126.5)], 15.0)
    k = (c[:, 1] < 45) & (c[:, 0] > 20) & (c[:, 2] < 215)
    if k.any():
        out[k] |= near(c[k], [(25.3, 3, 196.8), (27.1, 41, 196.6)], 2.6)
        out[k] |= near(c[k], FORK, 2.6) | near(c[k], [(30.4, 20, 206), (31.0, 34, 205.6)], 3.2)
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    grey = material("hull", (0.55, 0.56, 0.58))
    tan = material("window", (0.93, 0.70, 0.25), 0.22)
    mats = {k: material(k, c) for k, c in dict(o=ORANGE, b=BLUE, p=PINK, t=TEAL, r=RED).items()}
    trees = []
    for name in ("head_cargo_shell24_2mm_merged.stl", "middle_rear_shell24_2mm_merged.stl"):
        tri = read_stl(name)
        w = windows(tri.mean(axis=1))
        tri_object(name, tri[~w], grey, "always")
        tri_object(name + "_solid", tri[w], grey, "nowin")
        tri_object(name + "_win", tri[w], tan, "win")
        trees.append(BVHTree.FromPolygons(tri.reshape(-1, 3).tolist(),
                                          np.arange(3 * len(tri)).reshape(-1, 3).tolist(),
                                          all_triangles=True))

    def cast(o, d):
        hits = [h for h in (t.ray_cast(Vector(o), Vector(d)) for t in trees) if h[0]]
        return min(hits, key=lambda h: h[3])[0] if hits else None

    for s in (1, -1):
        x = s * SPINE_X
        for tag, length in (("half", 41.0), ("full", 82.0)):
            line = [(x, 93, SPINE_Z), (x, ROOT_Y + length, SPINE_Z)]   # buried ahead of Y 93
            if s > 0:                          # Shepherd uses the port spine only
                tube(line, 1.25, mats["o"], tag)
                tube(line, 2.6, mats["o"], tag + "_fat")
        wire = []
        for y in list(range(130, 391, 3)) + list(range(449, 486, 3)):   # bridge the gear opening
            z = float(np.interp(y, [k[0] for k in KNOTS], [k[1] for k in KNOTS]))
            h = cast((s * 200, y, z), (-s, 0, 0))
            if h and 25 < abs(h.x) < 95:
                wire.append((h.x + s * 1.2, y, z))
        wire = sorted(wire + [(s * x, y, 137.0) for x, y in BRIDGE], key=lambda p: p[1])
        tube(wire, 1.0, mats["t"], "wire")
        print("49 MHz path, mm:", round(sum(math.dist(a, b) for a, b in zip(wire, wire[1:]))))
    for side in ("port", "stbd"):
        tri_object(side, read_stl(f"../wings/wing_{side}_s1223_revo.stl"),
                   material(side, (0.45, 0.55, 0.68)), "wing")
    tri_object("gear", read_stl("landing-gear/lg_r6_3_0in_hull_legs.stl"),
               material("gear", (0.35, 0.36, 0.40)), "gear")
    five = [(-x, y, z) for x, y, z in ((5.3, 565, 93.9), (5.3, 577, 93.9), (5.3, 592, 98.4))]
    for r, t in ((1.6, "el"), (3.0, "fat")):
        tube(SKID, r, mats["o"], t)
        tube(BAR, r, mats["o"], t)
        tube(PIPE, 2.6 if t == "el" else 3.0, mats["b"], t)
        tube(five, 2.6 if t == "el" else 3.0, mats["p"], t)
        tube([(25.5, 8, 196.7), (26.9, 39, 196.6)], r * 0.5, mats["b"], t)
        tube(FORK, r * 0.5, mats["p"], t)
    box((0, 474, 90.6), (28, 26, 1.6), mats["r"], "patch")

    wd = bpy.data.worlds.new("w")
    sc.world = wd
    wd.use_nodes = True
    wd.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1)
    wd.node_tree.nodes["Background"].inputs[1].default_value = 0.6
    sc.render.engine = "CYCLES"
    sc.cycles.samples = 12
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 3
    sc.cycles.transparent_max_bounces = 12
    sc.view_settings.view_transform = "Standard"
    sun = bpy.data.lights.new("s", "SUN")
    sun.energy = 2.4
    so = bpy.data.objects.new("s", sun)
    sc.collection.objects.link(so)
    cam = bpy.data.cameras.new("c")
    cam.type = "ORTHO"
    cam.clip_end = 5000
    co = bpy.data.objects.new("c", cam)
    sc.collection.objects.link(co)
    sc.camera = co

    up, fwd_up = (0, 0, 1), (0, -1, 0)
    fat = ["half_fat", "fat", "wire", "win"]
    views = {
        "ship_port": ((0, 345, 172), (1, 0, 0), up, 720, (1500, 500), fat),
        "ship_top": ((0, 345, 172), (0, 0, 1), (1, 0, 0), 720, (1500, 460), fat),
        "ship_stbd": ((0, 345, 172), (-1, 0, 0), up, 720, (1500, 500), fat),
        "ship_belly": ((0, 345, 100), (0, 0, -1), (-1, 0, 0), 720, (1500, 460), fat),
        "spine_now": ((22, 118, 255), (0.8, 0.75, 0.5), up, 150, (900, 640), ["nowin"]),
        "spine_half": ((22, 118, 255), (0.8, 0.75, 0.5), up, 150, (900, 640), ["win", "half"]),
        "spine_full": ((22, 118, 255), (0.8, 0.75, 0.5), up, 150, (900, 640), ["win", "full"]),
        "side_now": ((0, 100, 235), (1, 0, 0), up, 210, (900, 480), ["nowin"]),
        "side_half": ((0, 100, 235), (1, 0, 0), up, 210, (900, 480), ["win", "half"]),
        "side_full": ((0, 100, 235), (1, 0, 0), up, 210, (900, 480), ["win", "full"]),
        "nose_now": ((26, 28, 204), (1, -0.55, 0.12), up, 85, (900, 560), ["nowin"]),
        "nose_new": ((26, 28, 204), (1, -0.55, 0.12), up, 85, (900, 560), ["win", "el"]),
        "stern_now": ((0, 630, 140), (0.75, 1, -0.25), up, 210, (900, 640), ["nowin"]),
        "stern_new": ((0, 630, 140), (0.75, 1, -0.25), up, 210, (900, 640), ["win", "el"]),
        "tail_now": ((0, 590, 100), (0, 0, -1), (-1, 0, 0), 215, (1200, 720), ["nowin"]),
        "tail_new": ((0, 590, 100), (0, 0, -1), (-1, 0, 0), 215, (1200, 720), ["win", "el"]),
        "skid_port": ((44, 610, 108), (1, 0.1, -0.1), up, 180, (1200, 480), ["win", "el"]),
        "belly_patch": ((0, 490, 95), (0.3, 0.45, -1), fwd_up, 230, (900, 700),
                        ["nowin", "patch"]),
        "wire_side": ((0, 320, 150), (1, 0, 0), up, 480, (1400, 460),
                      ["nowin", "wire", "wing", "gear"]),
        "wire_front": ((20, 330, 145), (0.8, -0.8, -0.5), up, 330, (1400, 640),
                       ["nowin", "wire", "wing", "gear"]),
        "wire_port": ((0, 355, 160), (1, 0.45, -0.45), up, 520, (1400, 560),
                      ["nowin", "wire", "wing", "gear"]),
    }
    info = {}
    for name, (at, frm, upv, width, px, tags) in views.items():
        z = Vector(frm).normalized()
        x = Vector(upv).cross(z).normalized()
        y = z.cross(x)
        m = Matrix((x, y, z)).transposed().to_4x4()
        m.translation = Vector(at) + z * 1500
        co.matrix_world = m
        cam.ortho_scale = width
        sc.render.resolution_x, sc.render.resolution_y = px
        so.rotation_euler = (z * 0.8 + y * 0.9 - x * 0.6).to_track_quat("Z", "Y").to_euler()
        for ob in sc.collection.objects:
            if "tag" in ob:
                ob.hide_render = ob["tag"] != "always" and ob["tag"] not in tags
        if not ONLY or name in ONLY:
            sc.render.filepath = str(OUT / f"{name}.png")
            bpy.ops.render.render(write_still=True)
        info[name] = dict(at=list(at), x=list(x), y=list(y), w=width, px=px)
    (OUT / "views.json").write_text(json.dumps(info))


main()
