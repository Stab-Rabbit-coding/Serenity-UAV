#!/usr/bin/env python3
"""Pictures of the moved aft landing gear and its hull joint (TILT-GEAR).

Run:  blender -b -noaudio -P tools/aft_gear_joint_render.py -- STL_DIR OUT_DIR
STL_DIR holds fwd, mid, tab, bay, leg, wheel and bracket .stl in the hull
frame. The published hulls keep the old opening until the S48 recut, so the
caller cuts copies of them with the tab and the notch of aft_gear_joint.py.

AI attribution: written by Claude (Claude Opus 5.6, Anthropic) under the
direction of Stab-Rabbit-coding.
License: MIT (SPDX-License-Identifier: MIT) -- see tools/LICENSE.
"""
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

SRC, OUT = (Path(a) for a in sys.argv[sys.argv.index("--") + 1:][:2])
COLORS = {"fwd": (0.55, 0.56, 0.58), "mid": (0.40, 0.52, 0.66), "tab": (0.95, 0.30, 0.02),
          "bay": (0.80, 0.66, 0.30), "leg": (0.25, 0.26, 0.30), "wheel": (0.02, 0.18, 0.85),
          "bracket": (0.0, 0.42, 0.36)}
SHIFT_AFT = {"mid": 45.0}      # exploded view: middle hull drawn this far aft, mm


def load(name: str) -> "bpy.types.Object":
    """One STL as a colored object."""
    raw = np.fromfile(SRC / f"{name}.stl", offset=84, dtype=np.dtype(
        [("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]))["v"].reshape(-1, 3)
    me = bpy.data.meshes.new(name)
    me.from_pydata(raw.tolist(), [], np.arange(len(raw)).reshape(-1, 3).tolist())
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (
        *COLORS[name], 1)
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def main() -> None:
    """Render the assembled, exploded and inside views."""
    OUT.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    obs = {n: load(n) for n in COLORS}
    sc.world = bpy.data.worlds.new("w")
    sc.world.use_nodes = True
    bg = sc.world.node_tree.nodes["Background"].inputs
    bg[0].default_value, bg[1].default_value = (1, 1, 1, 1), 0.7
    sc.render.engine = "CYCLES"
    sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.max_bounces = 16, True, 3
    sc.view_settings.view_transform = "Standard"
    sun = bpy.data.objects.new("s", bpy.data.lights.new("s", "SUN"))
    sun.data.energy = 2.2
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
    cam.data.type, cam.data.clip_end = "ORTHO", 5000
    for ob in (sun, cam):
        sc.collection.objects.link(ob)
    sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = 1300, 900
    for name, at, frm, width, hide, exploded in (
            ("outside", (75, 415, 115), (1, 0.45, -0.1), 210, (), False),
            ("exploded", (75, 445, 125), (1, 0.75, 0.15), 230, ("leg", "bay"), True),
            ("inside", (45, 410, 130), (-1, 0.35, 0.25), 190, (), False)):
        z = Vector(frm).normalized()
        x = Vector((0, 0, 1)).cross(z).normalized()
        y = z.cross(x)
        m = Matrix((x, y, z)).transposed().to_4x4()
        m.translation = Vector(at) + z * 1500
        cam.matrix_world, cam.data.ortho_scale = m, width
        # the inside view starts at the centerline, inboard of nothing but the bay
        cam.data.clip_start = 1500 - 42 if name == "inside" else 0.1
        sun.rotation_euler = (z * 0.8 + y * 0.9 - x * 0.6).to_track_quat("Z", "Y").to_euler()
        for n, ob in obs.items():
            ob.hide_render = n in hide
            ob.location.y = SHIFT_AFT.get(n, 0.0) if exploded else 0.0
        sc.render.filepath = str(OUT / f"{name}.png")
        bpy.ops.render.render(write_still=True)


main()
