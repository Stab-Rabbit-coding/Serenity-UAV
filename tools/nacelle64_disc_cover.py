#!/usr/bin/env python3
"""nacelle64_disc_cover.py -- generate the 64 mm nacelle disconnect-pocket cover (both sides).

WHY THIS EXISTS
---------------
The disconnect pocket (nacelle_pod_64mm_tandem.scad esc_disconnect_bay(), lengthened forward to
Z 28 for the Q6 ETFE jumpers) is open on the pylon face.  The 2026-12-27 ray cast found that no
part covers it at any tilt from 0 to 90 deg: the wing, tip fairing and pinion start at local
Z 76.55 and X 52.8.  The pocket's four #6-32 studs carry the 6S feeds bare.  The owner chose on
2026-12-27 ("apply all three") to close it with a printed 0.060 in cover.

The canonical skin over the pocket is not flat.  It dips to 0.07 in (1.8 mm) above the pocket
floor at the outboard aft studs, so the stud stack (two ring lugs, a small-pattern nut and two
threads of stud) stands up to about 0.2 in proud of the mould line there.  A flush plate cannot
close it.  The cover is therefore a shell DISC_COVER_T thick whose inner face is the larger of
  * the pod's mould line before cutting (the box less nac_air_side()), so it restores the
    mould line where the skin clears the studs, and
  * a hump over each stud: stack top + DISC_COVER_CLR over the nut's corner circle, falling at
    DISC_COVER_RAMP outside it, so the flanks fair back into the skin.
Over the landing band (DISC_COVER_BAND past the mouth) the inner face lies on the skin, so the
cover's edge stands DISC_COVER_T proud: a 0.060 in step, the same kind of quantified deviation as
the ESC cover button heads (ESC_CBORE_DEPTH).  Two #2-56 screws go through tabs into heat-set
inserts in the pod's disc_cover_bosses().

Every number comes from the pod SCAD (echoed), so the cover follows the pod.

OUTPUT (both written in the nacelle-local frame; run tools/bake_hull_frame.py DiscCover64_Port
DiscCover64_Stbd afterwards to place the first two in the hull frame):
  airframe/stls/nacelles/nacelle_disc_cover_64mm_{stbd,port}.stl        installed position
  airframe/stls/nacelles/nacelle_disc_cover_64mm_{stbd,port}_print.stl  inner face down, Z >= 0
The port cover is the X-mirror of the starboard one, as the port pod is (prep_nacelle_64_bake.py).

Usage:   /usr/bin/python3 tools/nacelle64_disc_cover.py [--out-dir DIR] [--json OUT]
Exit:    0 when the cover is one watertight body and every check passes, 1 otherwise.
Requires: openscad on PATH, numpy, trimesh, scikit-image.

Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP (GitHub Stab-Rabbit-coding) -- owner decision
         2026-12-27.
AI note: Tool by Claude (Claude Opus 5.5, Anthropic), 2026-12-27, per AGENTS.md sec. 3.
         Geometric; ENGINEERING REVIEW REQUIRED (lug thickness and cover clearance ASSUMED).
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""

from __future__ import annotations

import argparse
import ast
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import trimesh
from skimage import measure

REPO = Path(__file__).resolve().parents[1]
POD_SCAD = REPO / "airframe" / "openscad" / "nacelles" / "nacelle_pod_64mm_tandem.scad"
OUT_DIR = REPO / "airframe" / "stls" / "nacelles"
RHO_G_MM3 = 1.08e-3     # FDM PA12-CF, REF-MAT-019 (tools/fdm_materials.py PA12_CF)
WING_X_MIN = 52.8       # [mm] nearest wing-fixed part, local X (2026-12-27 ray cast)
STEP = 0.5              # [mm] plan (Y, Z) sample grid
STEP_X = 0.15           # [mm] through-thickness sample step (keeps the 1.524 mm wall exact)
TAB_R = 4.5             # [mm] screw tab radius round each insert site
INCH = 25.4

KEYS = ("fwd_z", "disc_z", "disc_h", "disc_w", "fillet", "face_x", "disc_d", "pitch", "n_studs",
        "t", "band", "clr", "lug_t", "nut_h", "nut_af", "stud_proud", "ramp", "screw_d",
        "boss_od", "pylon_side")


def scad_params() -> tuple[dict, list]:
    """Echo the cover numbers and the skin over the pocket from the pod SCAD."""
    with tempfile.TemporaryDirectory() as td:
        echo = Path(td) / "p.scad"
        echo.write_text(
            f"P64_NO_RENDER = true;\ninclude <{POD_SCAD}>\n"
            "echo(DISC = [ESC_DISC_FWD_Z, ESC_DISC_Z, ESC_DISC_H, ESC_DISC_W, ESC_DISC_FILLET,"
            " NACELLE_FACE_X_PYLON, ESC_DISC_D, ESC_STUD_PITCH, ESC_STUD_N, DISC_COVER_T,"
            " DISC_COVER_BAND, DISC_COVER_CLR, DISC_LUG_T, DISC_NUT_H, DISC_NUT_AF,"
            " DISC_STUD_PROUD, DISC_COVER_RAMP, fs_clear(FS_2_56), DISC_BOSS_OD, PYLON_SIDE]);\n"
            "echo(BOSS = DISC_COVER_BOSS);\n")
        out = Path(td) / "p.echo"
        subprocess.run(["openscad", "-o", str(out), str(echo)], check=True,
                       capture_output=True, timeout=600)
        txt = out.read_text()
    md = re.search(r"DISC = (\[.*?\])\n", txt)
    mb = re.search(r"BOSS = (\[\[.*?\]\])\n", txt)
    if md is None or mb is None:
        raise SystemExit("the pod SCAD did not echo the cover parameters")
    vals = ast.literal_eval(md.group(1))
    boss = ast.literal_eval(mb.group(1))
    return dict(zip(KEYS, vals)), boss


def skin_mesh(box: tuple[float, float, float, float, float, float]) -> trimesh.Trimesh:
    """The pod's mould line before any cut, inside a box: the box less nac_air_side() (the
    canonical shell plus the Zone A fills that stand proud of it, less the boss shave), so the
    cover's band lands on the surface the pod really has."""
    x0, x1, y0, y1, z0, z1 = box
    with tempfile.TemporaryDirectory() as td:
        sc = Path(td) / "s.scad"
        sc.write_text(f"P64_NO_RENDER = true;\ninclude <{POD_SCAD}>\n"
                      f"difference() {{ translate([{x0}, {y0}, {z0}]) "
                      f"cube([{x1 - x0}, {y1 - y0}, {z1 - z0}]); nac_air_side(); }}\n")
        st = Path(td) / "s.stl"
        subprocess.run(["openscad", "--backend=manifold", "-o", str(st), str(sc)], check=True,
                       capture_output=True, timeout=900)
        mesh = trimesh.load(st, force="mesh")
        assert isinstance(mesh, trimesh.Trimesh)
        return mesh


def rrect_sdf(y, z, half_w, z0, z1, r):
    """Signed distance to the pocket mouth (rounded rectangle), negative inside."""
    cy, cz = 0.0, 0.5 * (z0 + z1)
    qy = np.abs(y - cy) - (half_w - r)
    qz = np.abs(z - cz) - (0.5 * (z1 - z0) - r)
    out = np.hypot(np.maximum(qy, 0), np.maximum(qz, 0))
    return out + np.minimum(np.maximum(qy, qz), 0) - r


def build(p: dict, boss: list) -> tuple[trimesh.Trimesh, dict]:
    z0, z1 = p["fwd_z"], p["disc_z"] + p["disc_h"] / 2
    hw = p["disc_w"] / 2
    floor_x = p["face_x"] - p["disc_d"]
    studs = [((i - (p["n_studs"] - 1) / 2) * p["pitch"], p["disc_z"]) for i in range(p["n_studs"])]
    top = floor_x + 2 * p["lug_t"] + p["nut_h"] + p["stud_proud"]       # stack top, local X
    r_nut = p["nut_af"] / (2 * np.cos(np.radians(30)))                  # nut corner circle
    ys = np.arange(-hw - p["band"] - 8, hw + p["band"] + 8 + STEP, STEP)
    zs = np.arange(z0 - p["band"] - 6, z1 + p["band"] + 6 + STEP, STEP)
    Y, Z = np.meshgrid(ys, zs, indexing="ij")
    sk = skin_mesh((floor_x - 6, floor_x + 25, ys[0] - 1, ys[-1] + 1, zs[0] - 1, zs[-1] + 1))
    o = np.c_[np.full(Y.size, floor_x + 24), Y.ravel(), Z.ravel()]
    loc, ir, _ = sk.ray.intersects_location(o, np.tile([-1.0, 0, 0], (len(o), 1)),
                                            multiple_hits=False)
    oml = np.full(Y.size, np.nan)
    oml[ir] = loc[:, 0]
    oml = oml.reshape(Y.shape)
    d_st = np.min([np.hypot(Y - sy, Z - sz) for sy, sz in studs], axis=0)
    cap = top + p["clr"] - p["ramp"] * np.maximum(0.0, d_st - (r_nut + p["clr"]))
    d_mouth = rrect_sdf(Y, Z, hw, z0, z1, p["fillet"])
    # over the band the hump fairs down to the skin, so the edge is a 0.060 in step, not a wall
    w = np.clip(1.0 - np.maximum(d_mouth, 0.0) / p["band"], 0.0, 1.0)
    hi = oml + (np.fmax(oml, cap) - oml) * w       # inner face
    ho = hi + p["t"]                               # outer face
    d_tab = np.min([np.hypot(Y - b[0], Z - b[1]) for b in boss], axis=0) - TAB_R
    d_hole = np.min([np.hypot(Y - b[0], Z - b[1]) for b in boss], axis=0) - p["screw_d"] / 2
    plan = np.maximum(np.minimum(d_mouth - p["band"], d_tab), -d_hole)   # <= 0 inside the outline
    if np.isnan(oml[plan <= 0]).any():
        raise SystemExit("skin ray missed inside the cover outline: widen the skin box")
    xs = np.arange(np.nanmin(hi[plan <= 0]) - 1.0, np.nanmax(ho[plan <= 0]) + 1.0, STEP_X)
    H, O, PL = (np.nan_to_num(a, nan=-1e3)[:, :, None] for a in (hi, ho, plan))
    X = xs[None, None, :]
    f = np.minimum(np.minimum(X - H, O - X), -PL)  # > 0 inside the cover
    f = np.pad(f, 1, constant_values=-1.0)
    v, fc, _, _ = measure.marching_cubes(f, 1e-4, spacing=(STEP, STEP, STEP_X))
    v -= np.array([STEP, STEP, STEP_X])
    verts = np.c_[xs[0] + v[:, 2], ys[0] + v[:, 0], zs[0] + v[:, 1]]
    m = trimesh.Trimesh(verts, fc, process=True)
    m.update_faces(m.nondegenerate_faces())
    m.remove_unreferenced_vertices()
    m.merge_vertices()
    if m.volume < 0:
        m.invert()
    inside = plan <= 0
    proud = (ho - oml)[inside & (d_mouth > 0)]     # over the band: the edge step
    hump = (ho - oml)[inside & (d_mouth <= 0)]     # over the mouth
    rep = {
        "stack_top_x_mm": round(top, 2), "nut_corner_r_mm": round(r_nut, 2),
        "inner_face_over_studs_x_mm": round(float(top + p["clr"]), 2),
        "volume_mm3": round(float(m.volume), 1), "mass_g": round(float(m.volume) * RHO_G_MM3, 2),
        "cg_local_mm": [round(float(c), 2) for c in m.center_mass],
        "x_max_mm": round(float(m.bounds[1][0]), 2), "wing_x_min_mm": WING_X_MIN,
        "edge_step_in": round(float(np.nanmax(proud[np.abs(d_mouth[inside & (d_mouth > 0)]
                                                    - p["band"]) < STEP])) / INCH, 3),
        "max_above_skin_in": round(float(np.nanmax(hump)) / INCH, 3),
        "x_max_skin_mm": round(float(np.nanmax(oml[inside])), 2),
        "watertight": bool(m.is_watertight), "bodies": len(m.split(only_watertight=False)),
    }
    rep["ok"] = bool(rep["watertight"] and rep["bodies"] == 1 and rep["x_max_mm"] < WING_X_MIN)
    return m, rep


def print_pose(m: trimesh.Trimesh) -> trimesh.Trimesh:
    """Inner face down: local +X (outward) becomes +Z, part resting on Z = 0."""
    q = m.copy()
    q.apply_transform(np.array([[0, 1, 0, 0], [0, 0, 1, 0], [1, 0, 0, 0], [0, 0, 0, 1.0]]))
    q.apply_translation([0, 0, -q.bounds[0][2]])
    return q


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out-dir", type=Path, default=OUT_DIR)
    ap.add_argument("--json", type=Path)
    a = ap.parse_args()
    p, boss = scad_params()
    m, rep = build(p, boss)
    port = m.copy()
    port.apply_transform(np.diag([-1.0, 1, 1, 1]))   # trimesh re-winds a mirror
    a.out_dir.mkdir(parents=True, exist_ok=True)
    for side, mm in (("stbd", m), ("port", port)):
        mm.export(a.out_dir / f"nacelle_disc_cover_64mm_{side}.stl")
        print_pose(mm).export(a.out_dir / f"nacelle_disc_cover_64mm_{side}_print.stl")
    print(f"stud stack top X {rep['stack_top_x_mm']} mm; cover inner face over the studs X "
          f"{rep['inner_face_over_studs_x_mm']} mm")
    print(f"cover {rep['volume_mm3']} mm3 = {rep['mass_g']} g ({rep['mass_g'] / 28.3495:.3f} oz) "
          f"at 1.08 g/cc; CG local {rep['cg_local_mm']}")
    print(f"edge step {rep['edge_step_in']} in; over the mouth the cover rises up to "
          f"{rep['max_above_skin_in']} in above the local skin (it fills the side valleys); X max "
          f"{rep['x_max_mm']} mm (skin X max {rep['x_max_skin_mm']} mm) vs wing {WING_X_MIN} mm")
    print(f"watertight {rep['watertight']}, bodies {rep['bodies']} -> "
          f"{'OK' if rep['ok'] else 'FAIL'}")
    if a.json:
        a.json.write_text(json.dumps(rep, indent=1))
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
