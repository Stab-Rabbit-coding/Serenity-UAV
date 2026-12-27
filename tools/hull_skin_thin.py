#!/usr/bin/env python3
"""hull_skin_thin.py -- thin the plain fuselage skin from 0.079 in (2.0 mm) to 0.060 in
(1.524 mm) on the published merged hulls (WBS HULL-FDM-SKIN, owner skin rule 2026-12-19).

Method: only vertices on the INNER face of plain skin move, outward along the wall normal, by
(measured wall - 1.524 mm).  Every outer vertex stays where it is, so the canonical mold line
cannot change, and the face list is untouched, so the mesh keeps its topology.  A vertex moves
when all of these hold:
  * it is not on the outer face (under 35 % of 24 outward rays escape the ship);
  * the ray into the wall meets the outer face at 1.6 to 2.5 mm (plain skin, not a boss or rib);
  * it is outside every KEEP zone below.

KEEP zones hold the full wall, with the reason:
  * within 10 mm of a structural part bonded or bolted to the skin (splice collar, wing-root
    flanges, wings, tilt brackets, landing-gear bay plates): load introduction;
  * within 4 mm of any other hull-frame part: its seat would lose contact;
  * the ring Y 450-460 and 480-490, the skid tubes and the ring-frame pocket Y 590-600: the
    landing and crash load path, held at full section by docs/AFT_SKIN_THINNING_STUDY.md s.1.

The result is a skin that needs backing (tools/hull_skin_options.py).  Do not print it bare.

Run (needs embreex or pyembree for speed; writes to --out, not over the published files):
    /usr/bin/python3 tools/hull_skin_thin.py HULL.stl --out THIN.stl

Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP
AI note: Written by Claude (Anthropic, Claude Opus 5.6) under the author's direction, 2026-12-27.
License: CERN-OHL-W-2.0 -- see LICENSES/CERN-OHL-W 2.0 (SPDX-License-Identifier: CERN-OHL-W-2.0)
"""

import argparse
import gc
import os
import sys

import numpy as np
import trimesh
from scipy.spatial import cKDTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import auw_ledger as al  # noqa: E402
import fdm_materials as fm  # noqa: E402

STLS = os.path.join(HERE, "..", "airframe", "stls")
T_NEW = 1.524
T_LO, T_HI = 1.6, 2.5
N_RAYS, ESC_OUTER = 24, 0.35
STRUCTURAL = ("collar", "wing", "tilt_actuator_bracket", "landing-gear")
MARGIN_STRUCT, MARGIN_SEAT = 10.0, 4.0


def keep_boxes(p: np.ndarray) -> np.ndarray:
    ax, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
    ring = ((y > 450) & (y < 460)) | ((y > 480) & (y < 490)) | ((y > 590) & (y < 600))
    skid = (y > 478) & (y < 667) & (ax > 33) & (ax < 60) & (z < 114)
    return ring | skid


def parts() -> list[tuple[str, float]]:
    seen = {}
    for row in al.PRINTED:
        rel, place = row[1], row[3]
        if place == "hull" and "merged" not in rel:
            seen[rel] = MARGIN_STRUCT if any(s in rel for s in STRUCTURAL) else MARGIN_SEAT
    return sorted(seen.items())


def escape(ray, p: np.ndarray, n: np.ndarray) -> np.ndarray:
    rng = np.random.default_rng(0)
    out = np.zeros(len(p))
    for _ in range(N_RAYS):
        d = rng.normal(size=p.shape)
        d /= np.linalg.norm(d, axis=1)[:, None]
        d += n * 1.0001
        d /= np.linalg.norm(d, axis=1)[:, None]
        out += ~ray.intersects_any(p + n * 0.02, d)
    return out / N_RAYS


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("hull")
    ap.add_argument("--out", required=True)
    ap.add_argument("--patch", help="also save the per-vertex move")
    args = ap.parse_args()
    m = trimesh.load(args.hull)
    v, n = np.array(m.vertices), np.array(m.vertex_normals)
    vol0 = m.volume
    loc, idx, tri = m.ray.intersects_location(v - n * 0.02, -n, multiple_hits=False)
    t = np.full(len(v), np.inf)
    t[idx] = np.linalg.norm(loc - v[idx], axis=1)
    far = np.full(len(v), -1)
    far[idx] = tri
    cand = np.flatnonzero((t > T_LO) & (t < T_HI))
    cand = cand[escape(m.ray, v[cand], n[cand]) < ESC_OUTER]
    fc, fn = m.triangles_center[far[cand]], m.face_normals[far[cand]]
    cand = cand[escape(m.ray, fc, fn) >= ESC_OUTER]
    print(f"inner plain-skin vertices {len(cand)} of {len(v)}")
    keep = keep_boxes(v[cand])
    print(f"  ring, skid and pocket keep zones: {keep.sum()}")
    for rel, margin in parts():
        q = trimesh.load(os.path.join(STLS, rel), force="mesh")
        pts = trimesh.sample.sample_surface(q, max(2000, int(q.area)), seed=1)[0]
        near = cKDTree(pts).query(v[cand], distance_upper_bound=margin)[0] < margin
        if (near & ~keep).any():
            print(f"  {rel} (+{margin:.0f} mm): {(near & ~keep).sum()}")
        keep |= near
    mv = cand[~keep]
    # Plate-joint grooves in the outer face make the wall thinner beside a vertex than under it:
    # limit each move by the distance to the nearest outer-face point as well.
    sp, sf = trimesh.sample.sample_surface(m, 900000, seed=2)
    outer = escape(m.ray, sp, m.face_normals[sf]) >= ESC_OUTER
    t[mv] = np.minimum(t[mv], cKDTree(sp[outer]).query(v[mv])[0])
    shift = np.zeros(len(v))
    shift[mv] = np.clip(t[mv] - T_NEW, 0.0, None)
    faces, fn0, big = np.array(m.faces), np.array(m.face_normals), m.area_faces > 1e-6
    del m, loc, idx, tri                       # the ray tree is large; free it before the loop
    gc.collect()
    # A face at the edge of a boss can turn over when only some of its corners move: hold those
    # corners at the full wall until no face turns by more than about 75 degrees.
    for _ in range(40):
        q = v - n * shift[:, None]
        nn = np.cross(q[faces[:, 1]] - q[faces[:, 0]], q[faces[:, 2]] - q[faces[:, 0]])
        turned = (np.einsum("ij,ij->i", nn, fn0) < 0.25 * np.linalg.norm(nn, axis=1)) & big
        hold = np.unique(faces[turned])
        hold = hold[shift[hold] > 0]
        if not len(hold):
            break
        shift[hold] = 0.0
    out = trimesh.Trimesh(q, faces, process=False)
    print(f"moved {(shift > 0).sum()}; volume {vol0 / 1e3:.1f} -> {out.volume / 1e3:.1f} cm3 "
          f"({(out.volume - vol0) * fm.rho_g_mm3():+.1f} g); watertight {out.is_watertight}; "
          f"faces turned over {turned.sum()}")
    if args.patch:
        np.savez_compressed(args.patch, shift=shift.astype(np.float32),
                            normal=n.astype(np.float32))
    out.export(args.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
