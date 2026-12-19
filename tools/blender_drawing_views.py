"""blender_drawing_views.py -- render orthographic line-art views of STL parts for drawings.

Run by tools/gen_ga_drawings.py, never by hand:

    blender -b -P tools/blender_drawing_views.py -- JOB.json

JOB.json (written by gen_ga_drawings.py) holds:
    parts      list of STL paths, all in the aircraft datum frame R2 (identity placement)
    decimate   target triangle count per part; larger parts get a Decimate (collapse) modifier
    views      list of {name, right, up, dir, center, width_mm, height_mm, px_per_mm, out,
               show (optional: indices into parts to render; default all)}
               right/up/dir are unit vectors in aircraft axes (X port, Y aft, Z up);
               the camera looks along dir; center is the view centre in aircraft mm.

Each view is an orthographic Cycles render (1 sample, flat white emission material, white
world) with Freestyle silhouette, border and crease lines in black, so the PNG is a hidden-line
drawing.  Image width covers exactly width_mm of the model plane (sensor fit HORIZONTAL), so
gen_ga_drawings.py can place it and dimension it to scale.

Dependencies: Blender 4.0 or later (Cycles, Freestyle); no display needed.

Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP (Stab-Rabbit-coding)
AI note: Written by Claude (Anthropic, Claude Opus 5.5) under the author's direction, 2026-12-19
         (issue #334, dimensioned drawings).
License: CERN-OHL-W 2.0 -- see LICENSES/CERN-OHL-W 2.0 (SPDX-License-Identifier: CERN-OHL-W-2.0)
"""

import json
import sys

import bpy  # type: ignore[import-not-found]  # pylint: disable=import-error
from mathutils import Matrix, Vector  # type: ignore[import-not-found]  # noqa: E501  # pylint: disable=import-error


def load_job():
    """Return the job dict from the JSON path after the '--' separator."""
    argv = sys.argv[sys.argv.index("--") + 1:]
    with open(argv[0], encoding="utf-8") as fh:
        return json.load(fh)


def import_stl(path):
    """Import one STL and return its object (Blender 4.x importer, legacy fallback)."""
    before = set(bpy.data.objects)
    try:
        bpy.ops.wm.stl_import(filepath=path)
    except (AttributeError, RuntimeError):
        bpy.ops.import_mesh.stl(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    return new[0]


def setup_scene(job):
    """Empty scene, flat white material on every part, white world, Freestyle lines."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    mat = bpy.data.materials.new("flat_white")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    nodes.clear()
    emit = nodes.new("ShaderNodeEmission")
    emit.inputs["Color"].default_value = (1.0, 1.0, 1.0, 1.0)
    emit.inputs["Strength"].default_value = 1.0
    out = nodes.new("ShaderNodeOutputMaterial")
    mat.node_tree.links.new(emit.outputs["Emission"], out.inputs["Surface"])

    objects = []
    for path in job["parts"]:
        obj = import_stl(path)
        objects.append(obj)
        obj.data.materials.clear()
        obj.data.materials.append(mat)
        tris = len(obj.data.polygons)
        if tris > job["decimate"]:
            mod = obj.modifiers.new("dec", "DECIMATE")
            mod.ratio = job["decimate"] / tris
            # Apply at once so the full-resolution mesh is freed before the next import.
            depsgraph = bpy.context.evaluated_depsgraph_get()
            small = bpy.data.meshes.new_from_object(obj.evaluated_get(depsgraph))
            full = obj.data
            obj.modifiers.clear()
            obj.data = small
            bpy.data.meshes.remove(full)
        print(f"[drawing-views] {obj.name}: {tris} -> {len(obj.data.polygons)} faces", flush=True)

    world = bpy.data.worlds.new("w")
    world.color = (1.0, 1.0, 1.0)
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (1, 1, 1, 1)
    scene.world = world

    scene.render.engine = "CYCLES"
    scene.cycles.samples = 1
    scene.cycles.device = "CPU"
    scene.view_settings.view_transform = "Standard"
    scene.render.use_freestyle = True
    scene.render.line_thickness_mode = "ABSOLUTE"
    settings = scene.view_layers[0].freestyle_settings
    settings.crease_angle = job.get("crease_deg", 135.0) * 3.141592653589793 / 180.0
    lineset = settings.linesets.new("lines") if not settings.linesets else settings.linesets[0]
    lineset.linestyle = bpy.data.linestyles.new("ink")
    lineset.linestyle.thickness = job.get("line_px", 1.5)
    lineset.linestyle.color = (0.0, 0.0, 0.0)
    lineset.select_by_visibility = True
    lineset.visibility = "VISIBLE"
    lineset.select_silhouette = True
    lineset.select_border = True
    lineset.select_crease = True
    return scene, objects


def render_view(scene, view, objects):
    """Place an orthographic camera for one view and write its PNG."""
    show = set(view.get("show", range(len(objects))))
    for i, obj in enumerate(objects):
        obj.hide_render = i not in show
    right = Vector(view["right"])
    up = Vector(view["up"])
    look = Vector(view["dir"])
    center = Vector(view["center"])
    cam_data = bpy.data.cameras.new(view["name"])
    cam_data.type = "ORTHO"
    cam_data.sensor_fit = "HORIZONTAL"
    cam_data.ortho_scale = view["width_mm"]
    cam_data.clip_start = 1.0
    cam_data.clip_end = 100000.0
    cam = bpy.data.objects.new(view["name"], cam_data)
    scene.collection.objects.link(cam)
    # Camera local axes: X = right, Y = up, -Z = viewing direction.
    basis = Matrix((right, up, -look)).transposed()
    cam.matrix_world = Matrix.Translation(center - look * 5000.0) @ basis.to_4x4()
    scene.camera = cam
    scene.render.resolution_x = max(16, round(view["width_mm"] * view["px_per_mm"]))
    scene.render.resolution_y = max(16, round(view["height_mm"] * view["px_per_mm"]))
    scene.render.resolution_percentage = 100
    scene.render.filepath = view["out"]
    bpy.ops.render.render(write_still=True)
    print(f"[drawing-views] wrote {view['out']}", flush=True)


def main():
    """Render every view in the job."""
    job = load_job()
    scene, objects = setup_scene(job)
    for view in job["views"]:
        render_view(scene, view, objects)


if __name__ == "__main__":
    main()
