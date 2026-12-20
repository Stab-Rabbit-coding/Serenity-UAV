#!/usr/bin/env python3
"""nacelle64_assembly_check.py -- assemble the 64 mm nacelle and check fit, tilt sweep and cable.

Everything is built in the NACELLE-LOCAL frame (duct axis +Z, intake at Z=0, tilt axis along X
through (Y=0, Z=PIVOT_Z), pylon face at +X).  That frame is the one nacelle_tilt_joint_context.scad
uses; the starboard hull parts map into it by
    x_l = x_h + (176.55 + SEAT)      y_l = -(z_h - SPAR_Z)      z_l = (y_h - SPAR_Y) + PIVOT_Z
(hull frame R2, X +port, Y +aft, Z up; SPAR_Y/SPAR_Z from tools/hull_datums.py).
The port nacelle is the X-mirror of the starboard one.

Checks:
  static   pairwise overlap volume of every part pair at tilt 0 (in^3, mm^3 in brackets;
           manifold3d booleans)
  sweep    the tilting group (pod, cartridge, nozzle, trunnion) against the fixed group (spar, wing,
           wing-tip pinion) over TILT_MIN..TILT_MAX; ring-gear-vs-pinion contact is
           tooth phase (a meshing pair overlaps at the pitch circle by design)
  cable    a voxel clearance search: can a bundle of BUNDLE_D (+ CLEARANCE) travel from the
           spar-bore exit to the ESC disconnect bay, and how long is that path

Inputs: meshes under airframe/stls (published), the freshly rendered pod (--pod,
default side) and the trunnion rendered from SCAD (--trunnion).  Both are renders of the live
flattened SCAD; the published pod STL is stale (NAC-64-REBAKE).

Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP
AI note: Written by Claude (Anthropic) under the author's direction, 2026-11-07.
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""

from __future__ import annotations

import argparse
import collections
import json
import sys
from pathlib import Path
from typing import Any

import manifold3d as m
import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parent.parent
STL = ROOT / "airframe" / "stls"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import hull_datums as hd  # noqa: E402
import nacelle_64_scale as ns  # noqa: E402

PIVOT_Z = ns.pivot_z()                           # single source nacelle_64_scale.scad PIVOT_Z_64
AXIS_SHIFT = ns.get("P64_AXIS_SHIFT_S")          # 9.61
JOINT_SHIFT = ns.get("P64_JOINT_SHIFT")          # 23.0, OD-17 option D (owner 2026-11-11)
TRUNNION_X0 = 28.2 + AXIS_SHIFT + JOINT_SHIFT    # spar tip == trunnion outboard face (60.81)
WING_TIP_FACE = 41.7 + AXIS_SHIFT + 7.0 + JOINT_SHIFT   # P64_STUB_EXTRA
PAD_PROUD = 2.0
SEAT = WING_TIP_FACE - PAD_PROUD                 # wing tip pad face, local X
WING_TIP_HULL_X = 176.55                         # |X| of the wing tip pad face in hull R2
CART_Z0 = 103.7                                  # stage-2 cartridge seats on the pod bore step
NOZ_Z0 = ns.get("P64_Z_NOZ")                     # nozzle ring pocket station (199.13)
TILT_MIN, TILT_MAX = -5.0, 135.0                 # deg, 0 = duct axis horizontal (aft)
# 4 x 10 AWG circumscribed (WING_ATTACH_INTERFACE 2.3)
BUNDLE_D = 13.28
CLEARANCE = 1.5                                  # radial, so the bundle can twist
SPAR_OD, SPAR_ID = 20.0, 16.3
BRG_OD, BRG_ID, BRG_W = 32.0, 20.0, 14.0         # 2 x 6804-ZZ [REF-BRG-002], one envelope
HULL_SHELLS = ("fuselage/head_shell24_2mm_repaired.stl",   # published in the hull frame
               "fuselage/cargo/cargo_sect_shell24_2mm_repaired.stl",
               "fuselage/middle_shell24_2mm_repaired.stl",
               "fuselage/rear_shell24_2mm_repaired.stl")
DISC_Z = 51.0 * ns.get("P64_A")                  # ESC disconnect bay centre Z
DISC_W, DISC_H, DISC_D = 30.0, 14.0, 6.0
FACE_X = 34.0 * ns.get("P64_K")                  # pylon face |X| (43.6)
BORE_R, DUCT_OUT_R = 32.0, 34.5                  # flow bore and duct-wall outer radius at the bay
BAY_INSERT_L, STUD_PITCH, STUD_N = 3.5, 7.5, 4   # ESC_DISC_INSERT_L (owner 2026-11-08), pod pitch
MIN_WALL = 2.0                                   # AGENTS.md section 7 minimum wall
BAY_FILLET, SKIN_CUT = 3.0, 6.0                  # ESC_DISC_FILLET, ESC_DISC_SKIN_CUT


MM_IN = 25.4


def inch(mm: float) -> str:
    """Length, imperial first (AGENTS.md section 5): 0.039 in (1.00 mm)."""
    return f"{mm / MM_IN:.3f} in ({mm:.2f} mm)"


def cu_in(mm3: float) -> str:
    """Volume, imperial first: 0.095 in3 (1,562 mm3)."""
    return f"{mm3 / MM_IN ** 3:.4f} in3 ({mm3:,.0f} mm3)"


def to_man(t: trimesh.Trimesh) -> m.Manifold:
    return m.Manifold(m.Mesh(vert_properties=np.asarray(t.vertices, dtype=np.float32),
                             tri_verts=np.asarray(t.faces, dtype=np.uint32)))


def fix_nonmanifold(x: trimesh.Trimesh) -> trimesh.Trimesh:
    """Split the few non-manifold edges where two shell sheets touch along a line (CGAL output)."""
    x = x.copy()
    x.merge_vertices()
    # the weld can collapse a sliver face to two distinct vertices; it has no area, drop it
    x.update_faces(x.nondegenerate_faces())
    x.remove_unreferenced_vertices()
    faces = x.faces.copy()
    verts = np.asarray(x.vertices)
    ed: dict = collections.defaultdict(list)
    for fi, f in enumerate(faces):
        for a, b in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0])):
            ed[(min(a, b), max(a, b))].append(fi)
    link: dict = collections.defaultdict(set)
    bad: set = set()
    for (a, b), fs in ed.items():
        if len(fs) <= 2:
            continue
        bad.update((a, b))
        ax = verts[b] - verts[a]
        ax /= np.linalg.norm(ax)
        u = np.cross(ax, [0.3, 0.5, 0.8])
        u /= np.linalg.norm(u)
        w = np.cross(ax, u)
        info = []
        for fi in fs:
            f = list(faces[fi])
            o = next(t for t in f if t not in (a, b))
            r = verts[o] - verts[a]
            i = f.index(a)
            info.append((float(np.arctan2(r @ w, r @ u)), fi, f[(i + 1) % 3] == b))
        info.sort()
        n = len(info)
        for off in (0, 1):
            if all(info[(off + 2 * k) % n][2] != info[(off + 2 * k + 1) % n][2]
                   for k in range(n // 2)):
                for k in range(n // 2):
                    p, q = info[(off + 2 * k) % n][1], info[(off + 2 * k + 1) % n][1]
                    link[p].add(q)
                    link[q].add(p)
                break
    vf: dict = collections.defaultdict(list)
    for fi, f in enumerate(faces):
        for v in f:
            if v in bad:
                vf[v].append(fi)
    new_v = list(verts)
    for v, fis in vf.items():
        par = {fi: fi for fi in fis}

        def find(a: int) -> int:
            while par[a] != a:
                par[a] = par[par[a]]
                a = par[a]
            return a

        for fi in fis:
            for w_ in faces[fi]:
                if w_ == v:
                    continue
                fs = ed[(min(v, w_), max(v, w_))]
                if len(fs) == 2:
                    for o in fs:
                        if o != fi and o in par:
                            par[find(fi)] = find(o)
            for o in link.get(fi, ()):
                if o in par:
                    par[find(fi)] = find(o)
        groups: dict = collections.defaultdict(list)
        for fi in fis:
            groups[find(fi)].append(fi)
        for k, g in enumerate(groups.values()):
            if k == 0:
                continue
            nid = len(new_v)
            new_v.append(verts[v])
            for fi in g:
                faces[fi][faces[fi] == v] = nid
    return trimesh.Trimesh(np.array(new_v), faces, process=False)


def xform(t: trimesh.Trimesh, mat: np.ndarray) -> trimesh.Trimesh:
    t = t.copy()
    t.apply_transform(mat)
    return t


def mat4(rows) -> np.ndarray:
    return np.array(rows, dtype=float)


def hull_to_local(side: str) -> np.ndarray:
    """Starboard hull R2 -> local (pylon +X).  Port is mirrored about X in hull first."""
    assert side == "stbd"
    return mat4([[1, 0, 0, WING_TIP_HULL_X + SEAT],
                 [0, 0, -1, hd.SPAR_Z],
                 [0, 1, 0, PIVOT_Z - hd.SPAR_Y],
                 [0, 0, 0, 1]])


def tube(x0: float, length: float, od: float, idia: float, z: float = PIVOT_Z) -> trimesh.Trimesh:
    outer = trimesh.creation.cylinder(radius=od / 2, height=length, sections=96)
    if idia > 0:
        inner = trimesh.creation.cylinder(radius=idia / 2, height=length + 2, sections=96)
        outer = to_trimesh(to_man(outer) - to_man(inner))
    outer = xform(outer, mat4([[0, 0, 1, x0 + length / 2],
                  [0, 1, 0, 0], [-1, 0, 0, z], [0, 0, 0, 1]]))
    return outer


def to_trimesh(mn: m.Manifold) -> trimesh.Trimesh:
    mm = mn.to_mesh()
    return trimesh.Trimesh(np.asarray(mm.vert_properties)[
                           :, :3], np.asarray(mm.tri_verts), process=False)


def tilt_matrix(deg: float) -> np.ndarray:
    """Tilting group at tilt `deg`: 0 = duct axis (+Z, exhaust) aft/horizontal, +90 = hover with the
    exhaust pointing DOWN (hull -Z, local +Y).  rot_x(+) lifts +Z toward -Y, so tilt is rot_x(-deg);
    the 2026-11-07 first version used rot_x(+deg) and swept the wrong way (WBS NAC-64-GEOM-04 had
    already recorded the '+theta sign corrected')."""
    return rot_x(-deg)


def rot_x(deg: float, z: float = PIVOT_Z) -> np.ndarray:
    c, s = np.cos(np.radians(deg)), np.sin(np.radians(deg))
    t1 = np.eye(4)
    t1[2, 3] = -z
    r = mat4([[1, 0, 0, 0], [0, c, -s, 0], [0, s, c, 0], [0, 0, 0, 1]])
    t2 = np.eye(4)
    t2[2, 3] = z
    return t2 @ r @ t1


def load_parts(pod_path: Path, trunnion_path: Path,
               side: str = "stbd") -> dict[str, trimesh.Trimesh]:
    """Parts in local frame for the starboard-geometry nacelle (pylon +X)."""
    h2l = hull_to_local("stbd")
    parts: dict[str, trimesh.Trimesh] = {}
    raw = trimesh.load(pod_path, force="mesh")
    parts["pod"] = fix_nonmanifold(raw)
    try:                    # NAC-64-ASM-POD-MANIFOLD: a manifold render (the re-shelled pod,
        to_man(parts["pod"])  # PR 338) is broken by the edge split; keep it as rendered then
    except Exception:  # noqa: BLE001  (manifold3d raises a bare ManifoldError)
        parts["pod"] = raw
    cart = trimesh.load(
        STL / "nacelles/edf_motor_mount_64mm_stage2_stbd_print.stl", force="mesh"
    )
    parts["cartridge"] = xform(cart, mat4(
        [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, CART_Z0], [0, 0, 0, 1]]))
    for nm in ("throat", "ring"):
        t = trimesh.load(STL / f"nacelles/nozzles/nacelle_nozzle_{nm}_64mm_stbd_print.stl",
                         force="mesh")
        parts[f"nozzle_{nm}"] = xform(
            t, mat4([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, NOZ_Z0], [0, 0, 0, 1]]))
    tr = trimesh.load(trunnion_path, force="mesh")
    parts["trunnion"] = xform(tr, mat4([[0, 0, 1, TRUNNION_X0], [0, -1, 0, 0], [1, 0, 0, PIVOT_Z],
                                        [0, 0, 0, 1]]))
    # QF2822 can: r 13.9 (dia 27.8), 58 mm body behind each motor plate (plate front Z 42.2 / 115.9,
    # 3 mm thick; REF-EDF-003 dimensions, all VERIFY on a physical unit)
    for nm, zf in (("motor1", 42.2), ("motor2", 115.9)):
        can = trimesh.creation.cylinder(radius=13.9, height=58.0, sections=64)
        parts[nm] = xform(can, mat4([[1, 0, 0, 0], [0, 1, 0, 0], [
                          0, 0, 1, zf + 3.0 + 29.0], [0, 0, 0, 1]]))
    parts["spar"] = tube(TRUNNION_X0, 130.0, SPAR_OD, SPAR_ID)
    # NAC-64-ASM-04 (2026-12-19): the 2 x 6804-ZZ pair (20 x 32 x 7, REF-BRG-002) as one envelope
    # on the spar stub, trunnion 0..14 mm (nacelle_trunnion_64mm.scad header: the O32 H7 seat).
    parts["brg6804"] = tube(TRUNNION_X0, BRG_W, BRG_OD, BRG_ID)
    wing = trimesh.load(STL / "wings/wing_stbd_s1223_revo.stl", force="mesh")
    parts["wing"] = xform(wing, h2l)
    pin = trimesh.load(STL / "wings/wing_tilt_pinion_stbd.stl", force="mesh")
    parts["pinion"] = xform(pin, h2l)
    # OD-17 option D: the wing-fixed aft fairing + rounded end plate
    # (tools/nacelle64_wing_fairing.py)
    fair = STL / "wings/wing_tip_fairing_stbd.stl"
    if fair.exists():
        parts["fairing"] = xform(trimesh.load(fair, force="mesh"), h2l)
    return parts


TILTING = ["pod", "cartridge", "motor1", "motor2", "nozzle_throat", "nozzle_ring", "trunnion",
           "brg6804"]
# NAC-64-ASM-04 (S5 2026-12-06): optional moving-mechanism parts (--extra NAME=STL, nacelle-local),
# e.g. the iris with the flaps closed and open and the servo drive preview; they tilt with the pod
# and join the sweep against the wing-fixed parts, but not the static matrix (they mesh by design).
EXTRA: dict[str, Path] = {}
FIXED = ("spar", "wing", "pinion", "fairing")


def overlap_matrix(man: dict[str, m.Manifold]) -> list[tuple[str, str, float]]:
    out = []
    names = list(man)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            v = (man[a] ^ man[b]).volume()
            out.append((a, b, float(v)))
    return out


def sweep(man: dict[str, m.Manifold], angles) -> list[dict]:
    rows = []
    for ang in angles:
        r = tilt_matrix(ang)
        tilt = {k: man[k].transform(np.asarray(r[:3, :4], dtype=float)) for k in TILTING}
        row = {"deg": float(ang)}
        for a in TILTING:
            for b in FIXED:
                v = float((tilt[a] ^ man[b]).volume())
                if v > 1.0:
                    row[f"{a}|{b}"] = round(v, 1)
        rows.append(row)
    return rows


def hull_gap(man: dict[str, m.Manifold]) -> dict:
    """NAC-64-ASM-04: lateral gap from the tilting group to the hull shells (stbd).  Tilt is a
    rotation about the local X axis (rot_x), so no tilt changes a part's local X: the smallest
    hull X minus the largest tilting-group X bounds the clearance at EVERY tilt angle."""
    h2l = hull_to_local("stbd")
    hull_x = min(float(trimesh.transform_points(
        trimesh.load(STL / p, force="mesh").vertices, h2l)[:, 0].min()) for p in HULL_SHELLS)
    part_x = {k: float(np.asarray(man[k].bounding_box()[3])) for k in TILTING if k in man}
    worst = max(part_x, key=lambda k: part_x[k])
    return {"hull_min_x_mm": round(hull_x, 2), "tilting_max_x_mm": round(part_x[worst], 2),
            "nearest_part": worst, "gap_mm": round(hull_x - part_x[worst], 2)}


def raster(man: m.Manifold, grid: dict, fill_holes: bool = False) -> np.ndarray:
    """Boolean occupancy [nx, ny, nz] of a manifold by Z slicing (even-odd fill of each slice)."""
    from PIL import Image, ImageDraw  # noqa: PLC0415

    pitch, x0, y0, z0 = grid["pitch"], grid["x0"], grid["y0"], grid["z0"]
    nx, ny, nz = grid["shape"]
    out = np.zeros((nx, ny, nz), dtype=bool)
    lo, hi = man.bounding_box()[2], man.bounding_box()[5]
    for k in range(nz):
        z = z0 + (k + 0.5) * pitch
        if z < lo or z > hi:
            continue
        polys = man.slice(z).to_polygons()
        if not polys:
            continue
        img = np.zeros((ny, nx), dtype=bool)          # PIL is (row=y, col=x)
        # envelope: convex hull of the slice (the shell skin is not a closed ring)
        if fill_holes:
            from scipy.spatial import ConvexHull  # noqa: PLC0415

            allp = np.vstack(polys)
            hv = allp[ConvexHull(allp).vertices]
            im = Image.new("1", (nx, ny), 0)
            ImageDraw.Draw(im).polygon([((px - x0) / pitch - 0.5, (py - y0) / pitch - 0.5)
                                        for px, py in hv], fill=1)
            img = np.asarray(im, dtype=bool)
        else:
            for poly in polys:
                im = Image.new("1", (nx, ny), 0)
                pts = [((px - x0) / pitch - 0.5, (py - y0) / pitch - 0.5) for px, py in poly]
                ImageDraw.Draw(im).polygon(pts, fill=1)
                img = img ^ np.asarray(im, dtype=bool)
        out[:, :, k] = img.T
    return out


def cable_route(man: dict[str, m.Manifold], pitch: float = 0.75) -> dict:
    """Clearance search for the bundle from the spar-bore mouth to the ESC disconnect bay."""
    from scipy import ndimage  # noqa: PLC0415
    from skimage.graph import MCP_Geometric  # noqa: PLC0415

    x0, x1, y0, y1, z0, z1 = -50.0, WING_TIP_FACE + 10.0, -56.0, 56.0, 0.0, 212.0
    shape = (int((x1 - x0) / pitch), int((y1 - y0) / pitch), int((z1 - z0) / pitch))
    grid = {"pitch": pitch, "x0": x0, "y0": y0, "z0": z0, "shape": shape}
    solid = np.zeros(shape, dtype=bool)
    for k in man:
        solid |= raster(man[k], grid)
    xs = x0 + (np.arange(shape[0]) + 0.5) * pitch
    ys = y0 + (np.arange(shape[1]) + 0.5) * pitch
    zs = z0 + (np.arange(shape[2]) + 0.5) * pitch
    X, Y, Z = np.meshgrid(xs, ys, zs, indexing="ij")
    # allowed region: the pod's outer envelope (outer rings of its slices), the gap slab between the
    # pylon face and the wing tip pad, and nothing else; the Ø64 flow bore is
    # air but not a cable route
    env = raster(man["pod"], grid, fill_holes=True)
    gap = (X >= FACE_X - 0.01) & (X <= SEAT) & (np.abs(Y) < 45.0) & (Z > 30.0) & (Z < 140.0)
    bore = np.hypot(X, Y) < 32.0
    out: dict = {"pitch": pitch}
    for label, allowed in (("pod interior only", env & ~bore),
                           ("pod interior + gap slab", (env | gap) & ~bore)):
        free = allowed & ~solid
        clr = ndimage.distance_transform_edt(free) * pitch
        # start: bore mouth, on the spar axis just inside the tube; end: bay centre
        si = (int((TRUNNION_X0 + 0.5 - x0) / pitch),
              int((0.0 - y0) / pitch), int((PIVOT_Z - z0) / pitch))
        ei = (int((FACE_X + 0.5 - x0) / pitch), int((0.0 - y0) / pitch), int((DISC_Z - z0) / pitch))
        ax_free = 0.0                       # free axial depth beyond the bore mouth
        while ax_free < 10.0 and not solid[int((TRUNNION_X0 - ax_free - 0.1 - x0) / pitch),
                                           int((0.0 - y0) / pitch), int((PIVOT_Z - z0) / pitch)]:
            ax_free += pitch
        routes: list = []
        res: dict = {"mouth_axial_free_mm": round(ax_free, 2),
                     "start_clearance": round(float(clr[si]), 2),
                     "end_clearance": round(float(clr[ei]), 2), "routes": routes}
        for r_req in (BUNDLE_D / 2, BUNDLE_D / 2 + CLEARANCE):
            cost = np.where(clr >= r_req, 1.0, np.inf)
            if not np.isfinite(cost[si]) or not np.isfinite(cost[ei]):
                res["routes"].append({"r_req": round(r_req, 2), "found": False,
                                      "why": "start or end clearance below requirement"})
                continue
            mcp = MCP_Geometric(cost, fully_connected=True)
            costs, _ = mcp.find_costs([si], [ei])
            c_end = costs[ei]
            if not np.isfinite(c_end):
                res["routes"].append({"r_req": round(r_req, 2), "found": False,
                                      "why": "no connected free path"})
                continue
            path = np.array(mcp.traceback(ei))
            pts = np.c_[xs[path[:, 0]], ys[path[:, 1]], zs[path[:, 2]]]
            res["routes"].append({"r_req": round(r_req, 2), "found": True,
                                  "length_mm": round(float(c_end) * pitch, 1),
                                  "min_clearance": round(float(clr[tuple(path.T)].min()), 2),
                                  "path": pts[::8].round(1).tolist()})
        # widest bundle the best-clearance connection could carry (bottleneck): bisect on r
        lo_r, hi_r = 0.0, min(float(clr[si]), float(clr[ei]))
        for _ in range(14):
            mid = 0.5 * (lo_r + hi_r)
            lab, _n = ndimage.label(clr >= mid)
            if lab[si] and lab[si] == lab[ei]:
                lo_r = mid
            else:
                hi_r = mid
        res["max_bundle_radius_that_connects"] = round(lo_r, 2)
        out[label] = res
    return out


def circumradius(p: np.ndarray, q: np.ndarray, r: np.ndarray) -> float:
    """Radius of the circle through three points (inf for collinear)."""
    a_, b_, c_ = np.linalg.norm(q - r), np.linalg.norm(p - r), np.linalg.norm(p - q)
    area2 = np.linalg.norm(np.cross(q - p, r - p))
    return float("inf") if area2 < 1e-9 else float(a_ * b_ * c_ / (2.0 * area2))


def wire_check(man: dict[str, m.Manifold]) -> dict:
    """OD-17 option D, as built: do the four 10 AWG wires run, clear of every part, from the spar
    bore to their own disconnect-bay studs, at a bend radius of at least 3 x wire OD?

    The wire paths are the ones the pod SCAD cuts as channels (od17_wire_channels) and
    nacelle64_optD_concept.pod_side_path() draws.  A wire is a capsule chain of the assumed 10 AWG
    OD (SPAR-20-WIREOD); the pod already has its channels, so any overlap with the pod is a defect.
    Also: the 4-wire bundle (circumscribed OD + radial clearance) must pass the spar mouth, and the
    pod-side wires, which tilt with the pod, must clear the wing-fixed parts over the whole sweep.
    """
    import nacelle64_optD_concept as d  # noqa: PLC0415  (lazy: the concept tool imports this one)

    out: dict = {"wire_od_mm": d.WIRE_D, "min_bend_required_mm": d.R_MIN, "wires": {}}
    wires: dict[str, m.Manifold] = {}
    solids = [k for k in man if k not in ("motor1", "motor2")]   # motor cans are inside the duct
    for off in d.OFFS:
        pts, rad, xe = d.pod_side_path(off, 0.0)
        name = d.NAMES[off]
        w = to_man(d.tube(pts, d.WIRE_D))
        wires[name] = w
        seg = np.diff(pts, axis=0)
        rr = [circumradius(pts[i - 1], pts[i], pts[i + 1]) for i in range(1, len(pts) - 1)]
        out["wires"][name] = {
            "bend_radius_mm": round(float(rad), 2),
            "min_polyline_radius_mm": round(float(min(rr)), 2),
            "leaves_bend_at_x_mm": round(float(xe), 2),
            "pod_side_length_mm": round(float(np.linalg.norm(seg, axis=1).sum()), 1),
            "overlap_mm3": {k: round(float((w ^ man[k]).volume()), 1) for k in solids
                            if (w ^ man[k]).volume() > 0.5},
            # wire edge to the duct wall (outer radius DUCT_OUT_R about the duct axis)
            # along the part
            # of the run that is below the bend chamber (Z < 95); the sleeve zone above is checked
            # by the overlap test against the cartridge
            "gap_to_duct_wall_mm": round(float(np.hypot(pts[pts[:, 2] < 95.0][:, 0],
                                                        pts[pts[:, 2] < 95.0][:, 1]).min()
                                               - d.WIRE_D / 2 - DUCT_OUT_R), 2),
        }
    names = list(wires)
    out["wire_overlap_mm3"] = {f"{names[i]}|{names[j]}": round(float(
        (wires[names[i]] ^ wires[names[j]]).volume()), 1)
        for i in range(4) for j in range(i + 1, 4)}
    out["wire_gap_mm"] = {f"{names[i]}|{names[j]}": round(float(
        wires[names[i]].min_gap(wires[names[j]], 5.0)), 2)
        for i in range(4) for j in range(i + 1, 4)}
    # bundle corridor: circumscribed bundle + radial twist clearance, straight along the spar axis,
    # from 24 mm into the bend chamber through the spar mouth and 20 mm into the spar bore
    r_b = BUNDLE_D / 2 + CLEARANCE
    cor = m.Manifold.cylinder(44.0, r_b, r_b, 96).rotate([0, 90, 0]).translate(
        [TRUNNION_X0 - 24.0, 0, PIVOT_Z])
    out["bundle_corridor_radius_mm"] = round(r_b, 2)
    out["bundle_corridor_overlap_mm3"] = {k: round(float((cor ^ man[k]).volume()), 1)
                                          for k in solids if (cor ^ man[k]).volume() > 0.5}
    # pod-side wires tilt with the pod: against the wing-fixed parts over the sweep
    worst = 0.0
    for t in np.arange(TILT_MIN, TILT_MAX + 0.1, 5.0):
        tm = np.asarray(tilt_matrix(t)[:3, :4], dtype=float)
        for w in wires.values():
            wt = w.transform(tm)
            worst = max(worst, sum(float((wt ^ man[k]).volume()) for k in FIXED if k in man))
    out["sweep_wire_vs_fixed_worst_mm3"] = round(worst, 1)
    out["nav"] = nav_check(man, wires)
    out["lune"] = lune_check(man, wires)
    return out


def nav_check(man: dict[str, m.Manifold], feeds: dict[str, m.Manifold]) -> dict:
    """NAC-64-NAV-CROSS option A (owner 2026-12-19): the nav-light lead through the spar-bore cable
    twist, in the dorsal wall lune of the feed group.  Route from nacelle64_nav_route.py (single
    source).  Checks: bend radius >= 3 x the bore; the lune section fit (feeds, spar wall); gap to
    each pod-side feed (both pod-fixed); gap to each feed in the bore over the tilt sweep (lead and
    feeds twist together); overlap with every part but the pod at tilt 0; the pod-side lead against
    the wing-fixed parts over the sweep.  Overlap with the pod is channel material not yet cut
    (0 since nav_lead_channel() was cut, 2026-12-19), reported, not failed; the dam / skin /
    service-path check is nacelle64_nav_route.py --pod-check.
    """
    import nacelle64_nav_route as nv  # noqa: PLC0415
    import nacelle64_optD_concept as d  # noqa: PLC0415

    pts = nv.pod_side_path()
    pod_pts = pts[pts[:, 0] < TRUNNION_X0 + 6.0]          # from where the pod-side feeds begin
    lead = to_man(d.tube(pod_pts, nv.LEAD_OD_MAX))
    rb, at = nv.min_bend(pts)
    solids = [k for k in man if k not in ("motor1", "motor2", "pod")]
    res: dict = {
        "lead_od_max_mm": nv.LEAD_OD_MAX, "lead_od_status": "UNVERIFIED (WIRE-28AWG-NAC)",
        "min_bend_radius_mm": round(rb, 2), "min_bend_required_mm": nv.R_MIN,
        "bend_ok": rb >= nv.R_MIN,
        "lune_gap_to_feeds_mm": round(nv.lune_gap_to_feeds_mm(), 2),
        "lune_gap_to_spar_wall_mm": round(nv.wall_gap_mm(), 2),
        "helix_slack_mm": round(nv.helix_slack_mm(), 2),
        "gap_to_pod_feeds_mm": {k: round(float(lead.min_gap(w, 10.0)), 2)
                                for k, w in feeds.items()},
        "overlap_mm3": {k: round(float((lead ^ man[k]).volume()), 1) for k in solids
                        if (lead ^ man[k]).volume() > 0.5},
        "pod_channel_to_cut_mm3": round(float((lead ^ man["pod"]).volume()), 1) if "pod" in man
        else None,
    }
    # in the bore: lead and feeds twisting together from the wing end to the pod end
    gmin = 99.0
    for t in np.arange(TILT_MIN, TILT_MAX + 0.1, 15.0):
        sp = nv.spar_side_path(t, x_fuse=TRUNNION_X0 + 80.0)
        axis = to_man(d.tube(sp[sp[:, 0] <= TRUNNION_X0 + 70.0 + 1e-6], nv.LEAD_OD_MAX))
        for off in d.OFFS:
            feed = to_man(d.tube(d.spar_side_path(off, 0.0, t), d.WIRE_D))
            gmin = min(gmin, float(axis.min_gap(feed, 5.0)))
    res["bore_gap_to_feeds_min_mm"] = round(gmin, 3)
    worst = 0.0
    for t in np.arange(TILT_MIN, TILT_MAX + 0.1, 5.0):
        lt = lead.transform(np.asarray(tilt_matrix(t)[:3, :4], dtype=float))
        worst = max(worst, sum(float((lt ^ man[k]).volume()) for k in FIXED if k in man))
    res["sweep_vs_fixed_worst_mm3"] = round(worst, 1)
    res["ok"] = bool(res["bend_ok"] and nv.lune_gap_to_feeds_mm() > 0 and nv.wall_gap_mm() > 0
                     and not res["overlap_mm3"]
                     and gmin >= 0.0 and min(res["gap_to_pod_feeds_mm"].values()) > 0.0
                     and worst < 0.5)
    return res


def lune_check(man: dict[str, m.Manifold], feeds: dict[str, m.Manifold]) -> dict:
    """NAC-64-SERVO-PAIR option A (owner 2026-12-20): servo data, servo power and ESC command
    leads, one per free wall lune of the spar-bore cable twist (ventral, fore, aft).  Pod-side
    paths from nacelle64_lune_leads.py (generated lune_leads_64mm_path.scad, single source).
    Checks, per lead, as nav_check: bend >= 3 x bore; gap to each pod-side feed and to the nav
    lead; overlap with every part but the pod at tilt 0; pod material on the route (0 = channel
    cut); in the bore, gap to the feeds and to the other lune leads over the tilt sweep; pod-side
    lead against the wing-fixed parts over the sweep.  The lune section fit is the nav lead's
    (the four lunes are alike).  Dam / skin / gallery checks: nacelle64_lune_leads.py.
    """
    import nacelle64_lune_leads as ll  # noqa: PLC0415
    import nacelle64_nav_route as nv  # noqa: PLC0415
    import nacelle64_optD_concept as d  # noqa: PLC0415

    paths, stub = ll.load_paths()
    nav = to_man(d.tube(nv.pod_side_path()[nv.pod_side_path()[:, 0] < TRUNNION_X0 + 6.0],
                        nv.LEAD_OD_MAX))
    solids = [k for k in man if k not in ("motor1", "motor2", "pod")]
    res: dict = {"lead_od_max_mm": ll.LEAD_OD_MAX, "min_bend_required_mm": ll.R_MIN,
                 "lune_gap_to_feeds_mm": round(nv.lune_gap_to_feeds_mm(), 2),
                 "lune_gap_to_spar_wall_mm": round(nv.wall_gap_mm(), 2), "leads": {}}
    leads: dict[str, m.Manifold] = {}
    ok = True
    for name, pts in paths.items():
        lead = to_man(d.tube(pts, ll.LEAD_OD_MAX))
        leads[name] = lead
        r: dict[str, Any] = {
            "lune": ll.LEADS[name][0], "min_bend_radius_mm": round(ll.min_bend_mm(pts), 2),
            "gap_to_pod_feeds_mm": {k: round(float(lead.min_gap(w, 10.0)), 2)
                                    for k, w in feeds.items()},
            "gap_to_nav_lead_mm": round(float(lead.min_gap(nav, 10.0)), 2),
            "overlap_mm3": {k: round(float((lead ^ man[k]).volume()), 1) for k in solids
                            if (lead ^ man[k]).volume() > 0.5},
            "pod_channel_to_cut_mm3": round(float((lead ^ man["pod"]).volume()), 1)
            if "pod" in man else None}
        worst = 0.0
        for t in np.arange(TILT_MIN, TILT_MAX + 0.1, 5.0):
            lt = lead.transform(np.asarray(tilt_matrix(t)[:3, :4], dtype=float))
            worst = max(worst, sum(float((lt ^ man[k]).volume()) for k in FIXED if k in man))
        r["sweep_vs_fixed_worst_mm3"] = round(worst, 1)
        r["ok"] = bool(r["min_bend_radius_mm"] >= ll.R_MIN and not r["overlap_mm3"]
                       and min(r["gap_to_pod_feeds_mm"].values()) > 0.0
                       and r["gap_to_nav_lead_mm"] > 0.0 and worst < 0.5
                       and (r["pod_channel_to_cut_mm3"] or 0.0) < 0.5)
        ok &= r["ok"]
        res["leads"][name] = r
    names = list(leads)
    res["lead_gap_mm"] = {f"{names[i]}|{names[j]}": round(float(
        leads[names[i]].min_gap(leads[names[j]], 10.0)), 2)
        for i in range(len(names)) for j in range(i + 1, len(names))}
    # the servo stub carries both servo leads; it must not break into a feed
    st = to_man(d.tube(stub, ll.SERVO_STUB_BORE))
    res["servo_stub_gap_to_pod_feeds_mm"] = round(min(float(st.min_gap(w, 10.0))
                                                      for w in feeds.values()), 2)
    # in the bore: every lune lead, the nav lead and the four feeds twist together
    gmin = 99.0
    for t in np.arange(TILT_MIN, TILT_MAX + 0.1, 15.0):
        tubes = [to_man(d.tube(ll.spar_side_path(dy, dz, t), ll.LEAD_OD_MAX))
                 for _, dy, dz in ll.LEADS.values()]
        tubes.append(to_man(d.tube(nv.spar_side_path(t, x_fuse=TRUNNION_X0 + 80.0),
                                   nv.LEAD_OD_MAX)))
        fd = [to_man(d.tube(d.spar_side_path(off, 0.0, t), d.WIRE_D)) for off in d.OFFS]
        for i, u in enumerate(tubes):
            for v in fd + tubes[i + 1:]:
                gmin = min(gmin, float(u.min_gap(v, 5.0)))
    res["bore_gap_min_mm"] = round(gmin, 3)
    res["ok"] = bool(ok and gmin >= 0.0 and min(res["lead_gap_mm"].values()) > 0.0
                     and res["servo_stub_gap_to_pod_feeds_mm"] > 0.0)
    return res


def bay_check(pod: m.Manifold) -> dict:
    """NAC-64-ASM-03: does the disconnect bay have a floor, an open mouth, and enough wall
    between each stud insert and the flow bore?  Pylon +X frame; volumes in mm3 (reported
    imperial first)."""
    floor_x = FACE_X - DISC_D

    def box(x0, x1, hy, hz):
        return m.Manifold.cube([x1 - x0, 2 * hy, 2 * hz]).translate([x0, -hy, DISC_Z - hz])

    fl = box(DUCT_OUT_R + 0.2, floor_x - 0.2, DISC_W / 2, DISC_H / 2)
    mouth = box(floor_x + 0.2, FACE_X + SKIN_CUT - 0.2, DISC_W / 2 - BAY_FILLET,
                DISC_H / 2 - BAY_FILLET)
    walls = [float(np.hypot(floor_x - BAY_INSERT_L, (i - (STUD_N - 1) / 2) * STUD_PITCH) - BORE_R)
             for i in range(STUD_N)]
    return {"floor_box_mm3": round(float(fl.volume()), 1),
            "floor_material_mm3": round(float((pod ^ fl).volume()), 1),
            "mouth_material_mm3": round(float((pod ^ mouth).volume()), 1),
            "insert_wall_to_bore_mm": [round(w, 2) for w in walls],
            "min_wall_ok": min(walls) >= MIN_WALL}


def pinion_pocket(man: dict[str, m.Manifold], step: float = 1.0) -> tuple[float, m.Manifold]:
    """Volume of pod material inside the volume the fixed wing pinion sweeps relative to the pod.

    In the pod frame the pinion orbits the tilt axis by -theta; the pod needs a pocket for the union
    of those positions over TILT_MIN..TILT_MAX.  (Ring-gear teeth are a mesh, not a clash.)
    """
    swept = None
    for ang in np.arange(TILT_MIN, TILT_MAX + 0.01, step):
        # pod-frame position of the pinion at tilt ang = rotate by -ang about the tilt axis
        r = tilt_matrix(-ang)       # the wing-fixed pinion as seen from the pod
        pos = man["pinion"].transform(np.asarray(r[:3, :4], dtype=float))
        swept = pos if swept is None else swept + pos
    return float((swept ^ man["pod"]).volume()), swept


def figures(man: dict[str, m.Manifold], swept: m.Manifold, outdir: Path) -> list[Path]:
    import matplotlib  # noqa: PLC0415

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt  # noqa: PLC0415

    outdir.mkdir(parents=True, exist_ok=True)
    cols = {"pod": "k", "cartridge": "tab:blue", "trunnion": "tab:red", "spar": "tab:green",
            "pinion": "m", "wing": "tab:cyan", "nozzle_throat": "tab:orange",
            "nozzle_ring": "tab:brown",
            "motor1": "0.5", "motor2": "0.5"}
    to_xz = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0]], float)     # slice plane Y = const
    to_yz = np.array([[0, 1, 0, 0], [0, 0, 1, 0], [1, 0, 0, 0]], float)     # slice plane X = const
    paths = []
    k_in = 1.0 / MM_IN             # plotted in inches; mm scales on the top and right edges
    fig, ax = plt.subplots(1, 3, figsize=(21, 9))
    for k, c in cols.items():
        for poly in man[k].transform(to_xz).slice(0.0).to_polygons():
            for a_ in ax[:2]:
                a_.plot(poly[:, 0] * k_in, poly[:, 1] * k_in, c, lw=0.8)
    ax[0].set(xlim=(-50 * k_in, 62 * k_in), ylim=(0, 215 * k_in),
              title="Y = 0 section (X + = pylon/wing side, Z along duct)")
    ax[1].set(xlim=(22 * k_in, 62 * k_in), ylim=(40 * k_in, 140 * k_in),
              title="Spar-bore mouth and ESC disconnect bay (Y = 0)")
    x_in = 45.0 * k_in
    for poly in swept.transform(to_yz).slice(45.0).to_polygons():
        ax[2].fill(poly[:, 0] * k_in, poly[:, 1] * k_in, color="m", alpha=0.35, lw=0)
    for poly in man["pod"].transform(to_yz).slice(45.0).to_polygons():
        ax[2].plot(poly[:, 0] * k_in, poly[:, 1] * k_in, "k", lw=0.8)
    ax[2].plot(0, PIVOT_Z * k_in, "r+", ms=14)
    ax[2].set(xlim=(-55 * k_in, 55 * k_in), ylim=(40 * k_in, 180 * k_in),
              title=f"X = {x_in:.2f} in (45 mm): pod wall (black) vs pinion sweep (magenta)")
    for a_ in ax:
        a_.set_aspect("equal")
        a_.grid(alpha=0.3)
        a_.set_xlabel("in (mm on the top edge)")
        a_.set_ylabel("in (mm on the right edge)")
        a_.secondary_xaxis("top", functions=(lambda v: v * MM_IN, lambda v: v / MM_IN))
        a_.secondary_yaxis("right", functions=(lambda v: v * MM_IN, lambda v: v / MM_IN))
    f = outdir / "nacelle64_sections.png"
    fig.savefig(f, dpi=75, bbox_inches="tight")
    plt.close(fig)
    paths.append(f)
    return paths


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--pod", type=Path, required=True)
    ap.add_argument("--trunnion", type=Path, required=True)
    ap.add_argument("--step", type=float, default=5.0)
    ap.add_argument("--json", type=Path)
    ap.add_argument("--figs", type=Path, help="write section figures to this directory")
    ap.add_argument("--extra", action="append",
                    help="NAME=STL: a nacelle-local moving part swept with the pod (ASM-04)")
    ap.add_argument("--stage", choices=("static", "sweep", "cable", "bay", "wires", "hull", "all"),
                    default="all")
    args = ap.parse_args(argv)

    parts = load_parts(args.pod, args.trunnion)
    man = {k: to_man(v) for k, v in parts.items()}
    for spec in args.extra or []:
        nm, path = spec.split("=", 1)
        t = trimesh.load(path, force="mesh")
        q = m.Mesh(vert_properties=np.asarray(t.vertices, dtype=np.float32),
                   tri_verts=np.asarray(t.faces, dtype=np.uint32))
        q.merge()                       # manifold3d welds the OpenSCAD export; no edge repair
        man[nm] = m.Manifold(q)
        TILTING.append(nm)
        EXTRA[nm] = Path(path)
    print("part status/volume, imperial first:")
    for k, v in man.items():
        print(f"  {k:14s} {v.status().name:10s} {cu_in(v.volume())}")
    res: dict = {"static": [], "sweep": []}
    if args.stage in ("static", "all"):
        print("\nstatic overlap at tilt 0 (> 0.00006 in3 (1 mm3)):")
        for a, b, v in overlap_matrix({k: v for k, v in man.items() if k not in EXTRA}):
            if v > 1.0:
                print(f"  {a:14s} x {b:14s} {cu_in(v)}")
                res["static"].append([a, b, round(v, 1)])
        print("\nnearest approach of non-overlapping pairs within 0.236 in (6 mm):")
        res["gap"] = []
        names = [n for n in man if n not in EXTRA]
        for i, a in enumerate(names):
            for b in names[i + 1:]:
                if (man[a] ^ man[b]).volume() > 1.0:
                    continue
                g = float(man[a].min_gap(man[b], 6.0))
                if g < 6.0:
                    print(f"  {a:14s} to {b:14s} {inch(g)}")
                    res["gap"].append([a, b, round(g, 2)])
    if args.stage in ("sweep", "all"):
        angles = np.arange(TILT_MIN, TILT_MAX + 0.1, args.step)
        print("\ntilt sweep, moving group vs fixed group (> 0.00006 in3 (1 mm3)):")
        res["sweep"] = sweep(man, angles)
        for row in res["sweep"]:
            hits = {k: v for k, v in row.items() if k != "deg"}
            line = ", ".join(f"{k}={cu_in(v)}" for k, v in hits.items()) or "clear"
            print(f"  {row['deg']:6.1f} deg  " + line)
    if args.stage in ("sweep", "all"):
        vol, swept = pinion_pocket(man)
        res["pinion_pocket_mm3"] = round(vol, 1)
        print(f"\npod material inside the volume the wing pinion sweeps over "
              f"{TILT_MIN:+.0f}..{TILT_MAX:+.0f} deg: {cu_in(vol)} "
              f"(pinion {cu_in(man['pinion'].volume())})")
        if args.figs:
            for f in figures(man, swept, args.figs):
                print("figure:", f)
    if args.stage in ("hull", "all"):
        res["hull"] = hull_gap(man)
        h = res["hull"]
        print(f"\nhull clearance at any tilt (tilt keeps local X): {inch(h['gap_mm'])} "
              f"({h['nearest_part']} to the hull shells)")
    if args.stage in ("bay", "all"):
        bay = bay_check(man["pod"])
        res["bay"] = bay
        fill = bay["floor_material_mm3"] / bay["floor_box_mm3"]
        print(f"\ndisconnect bay: floor {cu_in(bay['floor_material_mm3'])} of "
              f"{cu_in(bay['floor_box_mm3'])} ({fill:.0%} solid); mouth material "
              f"{cu_in(bay['mouth_material_mm3'])}")
        print("  insert wall to the flow bore per stud: "
              + ", ".join(inch(w) for w in bay["insert_wall_to_bore_mm"])
              + f"  (min {inch(MIN_WALL)}: {'OK' if bay['min_wall_ok'] else 'BELOW'})")
    if args.stage in ("cable", "all"):
        print(f"\ncable route (bundle {inch(BUNDLE_D)} + {inch(CLEARANCE)} radial):")
        res["cable"] = cable_route(man)
        for label, r in res["cable"].items():
            if label == "pitch":
                continue
            print(f"  [{label}] mouth axial free {inch(r['mouth_axial_free_mm'])}  "
                  f"start clr {inch(r['start_clearance'])}  end clr {inch(r['end_clearance'])}  "
                  f"max connecting bundle radius {inch(r['max_bundle_radius_that_connects'])}")
            for q in r["routes"]:
                req = f"bundle radius {inch(q['r_req'])}"
                if q["found"]:
                    print(f"      {req}: route {inch(q['length_mm'])} long, "
                          f"min clearance {inch(q['min_clearance'])}")
                else:
                    print(f"      {req}: NO ROUTE ({q['why']})")
    if args.stage in ("wires", "all"):
        res["wires"] = wire_check(man)
        w = res["wires"]
        print(f"\n4 x 10 AWG wire check (OD {inch(w['wire_od_mm'])} ASSUMED, SPAR-20-WIREOD; "
              f"minimum bend {inch(w['min_bend_required_mm'])} = 3 x OD):")
        for nm, r in w["wires"].items():
            bad = [] if r["min_polyline_radius_mm"] >= w["min_bend_required_mm"] else ["BEND"]
            if r["overlap_mm3"]:
                bad.append("OVERLAP")
            if r["gap_to_duct_wall_mm"] < 1.0:
                bad.append("DUCT WALL")
            print(f"  {nm:8s} bend R {inch(r['bend_radius_mm'])}, tightest point of the path "
                  f"{inch(r['min_polyline_radius_mm'])}, "
                  f"pod-side run {inch(r['pod_side_length_mm'])}, "
                  f"wire to duct wall {inch(r['gap_to_duct_wall_mm'])}"
                  f"{'  <-- ' + ' '.join(bad) if bad else '  OK'}")
            for k, v in r["overlap_mm3"].items():
                print(f"      overlaps {k}: {cu_in(v)}")
        print("  wire-to-wire gap: "
              + ", ".join(f"{k} {inch(v)}" for k, v in w["wire_gap_mm"].items()))
        print("  wire-to-wire overlap (insulation touches where the wires run as a bundle): "
              + ", ".join(f"{k} {cu_in(v)}" for k, v in w["wire_overlap_mm3"].items()))
        print(f"  bundle corridor, radius {inch(w['bundle_corridor_radius_mm'])}, mouth +/- bend "
              f"chamber: overlap {w['bundle_corridor_overlap_mm3'] or 'none'}")
        print(f"  pod-side wires vs wing-fixed parts over the sweep, worst: "
              f"{cu_in(w['sweep_wire_vs_fixed_worst_mm3'])}")
        n = w["nav"]
        print(f"\nnav-light lead, spar-bore cable twist (NAC-64-NAV-CROSS option A; lead OD "
              f"{inch(n['lead_od_max_mm'])} max, {n['lead_od_status']}):")
        print(f"  tightest bend {inch(n['min_bend_radius_mm'])} vs "
              f"{inch(n['min_bend_required_mm'])}"
              f" (3 x bore){'  OK' if n['bend_ok'] else '  <-- BEND'}")
        print(f"  bore lune: lead to feeds {inch(n['lune_gap_to_feeds_mm'])}, to the spar wall "
              f"{inch(n['lune_gap_to_spar_wall_mm'])}; over the sweep "
              f"{inch(n['bore_gap_to_feeds_min_mm'])}"
              f"; helix slack needed {inch(n['helix_slack_mm'])}")
        print("  lead to pod-side feeds: "
              + ", ".join(f"{k} {inch(v)}" for k, v in n["gap_to_pod_feeds_mm"].items()))
        cut = n["pod_channel_to_cut_mm3"]
        print(f"  overlap with parts other than the pod: {n['overlap_mm3'] or 'none'}; "
              f"pod material on the route (0 = channel cut): "
              f"{cu_in(cut) if cut is not None else 'pod not loaded'}")
        print(f"  pod-side lead vs wing-fixed parts over the sweep, worst: "
              f"{cu_in(n['sweep_vs_fixed_worst_mm3'])}   {'NAV OK' if n['ok'] else 'NAV FAIL'}")
        lu = w["lune"]
        print(f"\nservo + ESC command leads, free spar lunes (NAC-64-SERVO-PAIR option A; lead OD "
              f"{inch(lu['lead_od_max_mm'])} max, UNVERIFIED; bend >= "
              f"{inch(lu['min_bend_required_mm'])}):")
        for nm, r in lu["leads"].items():
            cut = r["pod_channel_to_cut_mm3"]
            print(f"  {nm:10s} {r['lune']:7s} lune: bend {inch(r['min_bend_radius_mm'])}, to feeds "
                  f"{inch(min(r['gap_to_pod_feeds_mm'].values()))}, to nav lead "
                  f"{inch(r['gap_to_nav_lead_mm'])}{'+' if r['gap_to_nav_lead_mm'] >= 10 else ''}, "
                  f"pod material "
                  f"{cu_in(cut) if cut is not None else 'pod not loaded'}, other parts "
                  f"{r['overlap_mm3'] or 'none'}, sweep {cu_in(r['sweep_vs_fixed_worst_mm3'])}"
                  f"{'  OK' if r['ok'] else '  <-- CHECK'}")
        print("  lead-to-lead gap: "
              + ", ".join(f"{k} {inch(v)}" for k, v in lu["lead_gap_mm"].items()))
        print(f"  servo stub to feeds {inch(lu['servo_stub_gap_to_pod_feeds_mm'])}; in the bore, "
              f"every lead and feed over the sweep {inch(lu['bore_gap_min_mm'])}   "
              f"{'LUNE OK' if lu['ok'] else 'LUNE FAIL'}")
    if args.json:
        args.json.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
