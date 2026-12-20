#!/usr/bin/env python3
"""nacelle64_esc_feed_exact.py -- exact-mesh cross-check of the Brief Q jumper routes.

WHY THIS EXISTS
---------------
tools/nacelle64_esc_feed_options.py finds routes on a 0.5 mm (0.020 in) voxel grid, so its
margins are good to about one voxel.  Brief Q's options differ by less than that, so this tool
re-measures each routed centreline against the rendered service-path MESHES (exact point-to-
triangle distance), every 0.25 mm along the wire: skin to the outer surface, dam to the other
service paths, duct wall, spacing to the OD-17 feeds, trunnion dam, and wire-to-wire spacing.
A negative margin is a real shortfall on that path (another path might do better: the
corridor tool's path is taut, so it hugs its limiting corners).

Exemptions (same as the corridor tool): points inside the disconnect pocket (the jumper starts
there); the ESC bays within 8.05 mm (CH + DAM + 3.0) of the path's end (the wire enters its
bay); points inside the pocket are not checked (lugs on their studs);
the trunnion dam where the route leaves the bend chamber (Q5).

Usage:   /usr/bin/python3 tools/nacelle64_esc_feed_exact.py --paths NPZ --cache VOX_NPZ
             [--meshes DIR] [--od MM] [--json OUT]
Example: /usr/bin/python3 tools/nacelle64_esc_feed_exact.py --paths /tmp/q.npz \\
             --cache /tmp/vox2.npz --meshes /tmp/mesh --od 5.5 --json /tmp/exact.json
Needs:   numpy, scipy, trimesh, rtree, manifold3d; OpenSCAD (manifold backend) if --meshes is
         empty.

Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP (GitHub Stab-Rabbit-coding) -- owner request
         2026-12-20 ("do a full decision brief taking everything into consideration").
AI note: Tool by Claude (Claude Opus 5.5, Anthropic), 2026-12-20, per AGENTS.md sec. 3.
         Geometric; ENGINEERING REVIEW REQUIRED.
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nacelle64_esc_feed_options as fo  # noqa: E402

GROUPS = ("air", "bays", "servo", "rest", "cover", "escenv", "od17", "trun", "disc", "lune", "gal")
SVC = ("bays", "servo", "rest", "cover", "escenv", "lune")   # galleries: power may use them


def meshes(out: Path) -> dict:
    import trimesh  # noqa: PLC0415
    out.mkdir(parents=True, exist_ok=True)
    if not (out / "lune.stl").exists():
        (out / "lune.scad").write_text(f"P64_NO_RENDER = 1;\ninclude <{fo.ll.POD_SCAD}>\n"
                                       "lune_lead_channels();\n")
        subprocess.run(["openscad", "--backend=manifold", "-o", str(out / "lune.stl"),
                        str(out / "lune.scad")], check=True, stdout=subprocess.DEVNULL,
                       stderr=subprocess.DEVNULL)
    if not (out / "air.stl").exists():
        import nacelle64_esc_housing as hg  # noqa: PLC0415
        ll = fo.ll
        procs = []
        jobs = {g: f"P64_NO_RENDER = 1;\ninclude <{ll.POD_SCAD}>\n{b}\n"
                for g, b in ll.GROUPS.items()}
        cov = ll.SCAD_DIR / "nacelle_esc_cover_64mm.scad"
        jobs["cover"] = f"include <{cov}>\nRENDER_BAY = 1;\n"
        for g, txt in jobs.items():
            (out / f"{g}.scad").write_text(txt)
            procs.append(subprocess.Popen(["openscad", "--backend=manifold", "-o",
                                           str(out / f"{g}.stl"), str(out / f"{g}.scad")],
                                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
        mm = hg.board(hg.G1_BAYS["A"][1], hg.ENV["logic"]).to_mesh()
        trimesh.Trimesh(np.asarray(mm.vert_properties)[:, :3],
                        np.asarray(mm.tri_verts)).export(out / "escenv.stl")
        for pr in procs:
            if pr.wait(timeout=3000) != 0:
                raise RuntimeError("openscad failed")
    return {g: trimesh.load_mesh(out / f"{g}.stl") for g in GROUPS}


def resample(p: np.ndarray, step: float = 0.25):
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    t = np.arange(0, s[-1], step)
    return np.c_[[np.interp(t, s, p[:, k]) for k in range(3)]].T, s[-1] - t


def main(argv: list[str] | None = None) -> int:
    import trimesh  # noqa: PLC0415
    from scipy.spatial import cKDTree  # noqa: PLC0415
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--paths", type=Path, required=True)
    ap.add_argument("--cache", type=Path, required=True)
    ap.add_argument("--meshes", type=Path, default=Path("/tmp/briefq_mesh"))
    ap.add_argument("--od", type=float, default=fo.WIRE, help="jumper wire OD envelope (mm)")
    ap.add_argument("--json", type=Path, default=None)
    a = ap.parse_args(argv)
    M = meshes(a.meshes)
    disc = np.load(a.cache)["disc"]
    ch = a.od / 2 + 0.5

    def dist(g, q):
        return trimesh.proximity.closest_point(M[g], q)[1]

    def in_disc(q):
        i = np.clip(np.floor((q - fo.ORIGIN) / fo.PITCH).astype(int), 0, np.array(disc.shape) - 1)
        return disc[tuple(i.T)]
    P = dict(np.load(a.paths))
    res: dict[str, Any] = {}
    Q: dict[str, np.ndarray] = {}
    for k in sorted(P):
        q, to_end = resample(P[k])
        q = q[~in_disc(q)]
        to_end = to_end[-len(q):] if len(q) else to_end
        far = to_end > ch + fo.DAM + 3.0
        m = {"skin": dist("air", q) - ch - fo.SKIN,
             "duct": np.hypot(q[:, 0], q[:, 1]) - ch - fo.DUCT_R}
        m["dam"] = np.min([dist(g, q) for g in SVC if g != "bays"]
                          + [np.where(far, dist("bays", q), 99.0)], axis=0) - ch - fo.DAM
        if not k.startswith("Q5"):          # Q5 wires ARE the feeds; Q5 leaves the chamber
            m["od17"] = dist("od17", q) - ((fo.WIRE + a.od) / 2 - fo.CH)
            m["trun"] = dist("trun", q) - ch - fo.DAM
        out = {}
        for n, v in m.items():
            i = int(np.argmin(v))
            az = float(np.degrees(np.arctan2(q[i, 1], q[i, 0])) % 360)
            out[n] = {"min_mm": round(float(v[i]), 2),
                      "short_len_mm": round(float((v < 0).sum()) * 0.25, 1),
                      "at_az_z": [round(az), round(float(q[i, 2]), 1)]}
        res[k] = out
        Q[k] = q
    sp = {}
    for i, k1 in enumerate(sorted(Q)):
        for k2 in sorted(Q)[i + 1:]:
            if k1.rsplit("_ESC", 1)[0] == k2.rsplit("_ESC", 1)[0] and len(Q[k1]) and len(Q[k2]):
                sp[f"{k1} | {k2}"] = round(float(cKDTree(Q[k2]).query(Q[k1])[0].min() - a.od), 2)
    res["wire_spacing_margin_mm"] = sp
    txt = json.dumps(res, indent=1)
    print(txt)
    if a.json:
        a.json.write_text(txt + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
