#!/usr/bin/env python3
"""hull_foam_fit.py -- how deep can pour foam be behind the thinned fuselage skin, and what does
it take from the tail EDF's air duct?  (Brief H2, WBS HULL-FDM-SKIN)

Depth: from 30,000 points spread over the thinned inner face, one ray along the inward normal to
the first thing it meets: the hull itself, a head, cargo-bay or middle-section equipment envelope,
or the tail EDF shroud and thrust tube.  A 2.0 mm (0.08 in) gap is kept to equipment.
Mass: each option is charged only where its foam fits; skin without room keeps today's wall.  Two
foam areas: "patch" is the thinned skin alone, foam stopping at every relief line; "blanket" is what
a real pour covers: thinned patches of 25 cm2 or more, with the full-wall relief between them (gaps
up to 20 mm) foamed over.
Duct: at each cargo-bay station the foam is the air within the foam depth of the thinned face; the
stream area left is compared with the 8,000 mm2 floor of tools/cargo_duct_layout_fit.py.  The
middle neck (Y 440-528) is done the same way.  It has no set floor (the 3,090 mm2 scoop figure of
tools/middle_layout_fit.py was retired 2026-11-16), so it is read against the 64 mm rotor disc.
Tail exhaust: Y >= 620 (shroud exit, RCS passages) and every thinned face the rays cannot clear by
6 mm (0.25 in) is counted as "no foam".

Needs the trial pair from tools/hull_skin_thin.py for each hull and the JSON of
tools/cargo_duct_layout_fit.py --json.  The hatch opening is not modeled.

Run:
    /usr/bin/python3 tools/hull_foam_fit.py --fwd THIN.stl PATCH.npz --aft THIN.stl PATCH.npz \
        --duct DUCT.json --json docs/figures/brief_h2_fit.json

Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP
AI note: Written by Claude (Anthropic, Claude Opus 5.6) under the author's direction, 2026-12-27.
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""

import argparse
import json
import os
import sys

import numpy as np
import trimesh
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cargo_duct_layout_fit as cd  # noqa: E402
import fdm_materials as fm  # noqa: E402
import head_layout_fit as hl  # noqa: E402
import middle_layout_fit as ml  # noqa: E402

DEPTHS = (6.35, 9.5, 11.43, 12.7)
RHO_FOAM = {"2.0": 32.04e-6, "2.3": 36.84e-6}      # g/mm3; REF-MAT-020 free rise is 2.3 lb/ft3
# Moved to the cargo bay (TEDF-06, 2026-11-19), and a cut rather than a part:
MOVED = ("Kaylee", "hatch cut")
ROTOR = 3217.0                                     # mm2, disc of the 64 mm tail rotor
# Foam stays out of the throat behind the pouches (all depths) and, above 0.25 in, out of the first
# cargo-bay stations, where it would take the stream below 8,000 mm2.  The skin there stays full.
THROAT, BAY_ENTRY = (484.0, 512.0), (284.0, 300.0)
VOL_SAVED_G = 71.4              # hull_skin_thin.py, change in mesh volume; scales the area sum
CLOSE, MIN_PATCH, LINK = 10.0, 25.0, 3.0           # mm, cm2, mm (blanket)
GAP = 2.0
PASSAGE_Y = 620.0                         # rear of the shroud: RCS passages and thrust tube
SHROUD = (548.3, 627.0, 38.5, 165.25)     # Y0, Y1, outer radius (77 mm lip), Z, rear_cone tool
TUBE = (627.0, 650.0, 34.5, 165.25)


def equipment(boxes: list) -> trimesh.Trimesh:
    parts = []
    for layer in hl.layout():
        for item in layer.values():
            s = item.get("solid")
            if s is not None:
                parts.append(s if isinstance(s, trimesh.Trimesh) else hl._mesh(s))
    parts.append(trimesh.load(os.path.join(
        HERE, "..", "airframe", "stls", "fuselage", "head", "twin_pack_tray.stl")))
    for name, item in ml.layout_t6().items():
        if item.get("section") == "middle" and not name.startswith(MOVED):
            parts.append(item["solid"])
    for b in boxes:
        if b.kind != "recess":
            parts.append(trimesh.creation.box(
                bounds=[[b.x0, b.y0, b.z0], [b.x1, b.y1, b.z1]]))
    for y0, y1, r, z in (SHROUD, TUBE):
        c = trimesh.creation.cylinder(r, y1 - y0)
        c.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0]))
        c.apply_translation([0, (y0 + y1) / 2, z])
        parts.append(c)
    return trimesh.util.concatenate(
        [trimesh.Trimesh(p.vertices, p.faces, process=False) for p in parts])


def first_hit(mesh, p, n) -> np.ndarray:
    d = np.full(len(p), np.inf)
    loc, i, _ = mesh.ray.intersects_location(p + n * 0.05, n, multiple_hits=False)
    d[i] = np.linalg.norm(loc - p[i], axis=1)
    return d


def neck_row(void, foam_xz, eq, y: float) -> dict:
    """Open bore area at one neck station: the section's void less equipment and foam."""
    blocked = []
    sec = eq.section(plane_origin=[0, y, 0], plane_normal=[0, 1, 0])
    for loop in (sec.discrete if sec is not None else []):
        if len(loop) > 3:
            blocked.append(Polygon(np.asarray(loop)[:, [0, 2]]).buffer(0))
    free = void.difference(unary_union(blocked)) if blocked else void
    row = {"none": float(free.area)}
    for h in DEPTHS:
        foam = unary_union([Point(q).buffer(h, 8) for q in foam_xz]) if len(foam_xz) else Point()
        row[f"{h:g}"] = float(free.difference(foam).area)
    return row


def blanket(m, shift, seed: int = 6):
    """Points and area share of a real pour, and the plastic thinned under it (see docstring)."""
    f = np.asarray(m.faces)
    n_pts = int(m.area / 4.0)                             # one point per 4 mm2
    p, fi = trimesh.sample.sample_surface(m, n_pts, seed=seed)
    da, nrm = m.area / n_pts, m.face_normals[fi]
    cut = shift[f].mean(1)[fi]
    thin = np.flatnonzero(cut > 0.05)
    pair = cKDTree(p[thin]).query_pairs(LINK, output_type="ndarray")
    n = len(thin)
    lab = connected_components(coo_matrix((np.ones(len(pair)), pair.T), (n, n)), False)[1]
    size = np.bincount(lab) * da / 100
    good = thin[size[lab] >= MIN_PATCH]
    d, j = cKDTree(p[good]).query(p)                      # same inner face, near a kept patch
    j = np.minimum(j, len(good) - 1)
    off = np.abs(np.einsum("ij,ij->i", p - p[good][j], nrm[good][j]))
    face = (np.einsum("ij,ij->i", nrm, nrm[good][j]) > 0.8) & (off < 3.0)
    ring = face & (d <= CLOSE)
    beyond = face & (d > CLOSE) & (d < 3 * CLOSE)         # inner skin the pour stops short of
    keep = ring.copy()
    if beyond.any():
        keep &= (cKDTree(p[beyond]).query(p)[0] > CLOSE) | (cut > 0.05)
    keep |= np.isin(np.arange(len(p)), good)
    k = np.flatnonzero(keep)
    print(f"  patches {len(size)}, of 25 cm2 or more {(size >= MIN_PATCH).sum()}")
    saved = np.where(np.isin(k, good), cut[k], 0.0) * da
    return p[k], nrm[k], np.full(len(k), da), saved


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--fwd", nargs=2, required=True)
    ap.add_argument("--aft", nargs=2, required=True)
    ap.add_argument("--duct", required=True)
    ap.add_argument("--json")
    args = ap.parse_args()
    with open(args.duct, encoding="utf-8") as fh:
        duct = json.load(fh)
    belly = (cd.floor_z(cd.line_x() - cd.FAIRLEAD_R, cd.line_x() + cd.FAIRLEAD_R,
                        cd.PIVOT_Y - 2.0, cd.PIVOT_Y + 2.0) - cd.GAP)
    boxes = (cd.kept_boxes() + cd.fixed_boxes(belly)[0]
             + [cd.Box(**b) for b in duct["moved"] if b["kind"] != "unplaced"])
    eq = equipment(boxes)
    pts, nrm, area, room = [], [], [], []
    pour: list = []
    for stl, npz in (args.fwd, args.aft):
        m, z = trimesh.load(stl), np.load(npz)
        f = np.asarray(m.faces)
        w = m.area_faces * z["shift"][f].mean(1) / 0.476   # area equivalent to full thinning
        sel = np.flatnonzero((z["shift"][f] > 0.05).all(1))
        rng = np.random.default_rng(4)
        pick = rng.choice(sel, 15000, p=w[sel] / w[sel].sum())
        p, n = m.triangles_center[pick], m.face_normals[pick]
        depth = np.minimum(first_hit(m, p, n), first_hit(eq, p, n) - GAP)
        pts.append(p)
        nrm.append(n)
        room.append(depth)
        area.append(np.full(len(p), w.sum() / 100 / len(p)))
        bp, bn, ba, bs = blanket(m, z["shift"])
        rb = np.minimum(first_hit(m, bp, bn), first_hit(eq, bp, bn) - GAP)
        pour.append((bp[:, 1], ba, bs, rb))
        del m
    p, a, r = np.concatenate(pts), np.concatenate(area), np.concatenate(room)
    out: dict = {"area_cm2": float(a.sum()), "zones": {}, "duct": {}, "neck": {}, "mass": {}}
    cases = {"patch": (p[:, 1], a * 100, a * 100 * 0.476, r),
             "blanket": tuple(np.concatenate(c) for c in zip(*pour))}
    for case, (y, da, sv, rm) in cases.items():
        sv = sv * VOL_SAVED_G / (float(a.sum()) * 47.6 * fm.rho_g_mm3())
        print(f"{case}: {da.sum() / 645.16:.0f} in2 ({da.sum() / 100:.0f} cm2), plastic saved "
              f"{sv.sum() * fm.rho_g_mm3():.1f} g if all of it is thinned")
        for h in DEPTHS:
            ok = (rm >= h) & ~((y > THROAT[0]) & (y < THROAT[1]))
            if h > 6.35:
                ok &= ~((y > BAY_ENTRY[0]) & (y < BAY_ENTRY[1]))
            row = {"foam_cm2": float(da[ok].sum() / 100),
                   "saved_g": float(sv[ok].sum() * fm.rho_g_mm3())}
            for rho, val in RHO_FOAM.items():
                dm = da * ok * h * val - sv * ok * fm.rho_g_mm3()
                row[f"net_g_{rho}"] = float(dm.sum())
                row[f"moment_gmm_{rho}"] = float((dm * (y - cd.PIVOT_Y)).sum())
            out["mass"].setdefault(case, {})[f"{h:g}"] = row
            print(f"  {h / 25.4:.3f} in: " + "  ".join(f"{k} {v:.1f}" for k, v in row.items()))
    zones = {"head Y 0-235": (0, 235), "cargo bay Y 235-436": (235, 436),
             "middle Y 436-530": (436, 530), "tail Y 530-620": (530, 620),
             "exhaust Y 620-690": (620, 700)}
    print(f"thinned skin {a.sum() / 6.4516:.0f} in2 ({a.sum():.0f} cm2); share with room for foam:")
    for name, (y0, y1) in zones.items():
        s = (p[:, 1] >= y0) & (p[:, 1] < y1)
        share = {f"{h:g}": float(a[s & (r >= h)].sum() / max(a[s].sum(), 1e-9)) for h in DEPTHS}
        out["zones"][name] = {"area_cm2": float(a[s].sum()), "share": share}
        print(f"  {name:20s} {a[s].sum():5.0f} cm2  " + "  ".join(
            f"{h / 25.4:.2f} in: {share[f'{h:g}']:.0%}" for h in DEPTHS))
    xi = cd.X0 + (np.arange(cd.NX) + 0.5) * cd.PITCH
    zi = cd.Z0 + (np.arange(cd.NZ) + 0.5) * cd.PITCH
    grid = np.stack(np.meshgrid(xi, zi, indexing="ij"), -1).reshape(-1, 2)
    for y in np.arange(288.0, 433.0, 8.0):
        air, _ = cd.cavity(float(y))
        occ = np.zeros_like(air)
        for b in boxes:
            if b.at_y(y) and b.kind not in ("recess", "corridor"):
                occ |= cd.box_mask(b)
        free = air & ~occ
        near = np.abs(p[:, 1] - y) < 3.0
        row = {"none": float(free.sum() * cd.PITCH ** 2)}
        d = (cKDTree(p[near][:, [0, 2]]).query(grid)[0] if near.sum() > 3
             else np.full(len(grid), 1e9)).reshape(free.shape)
        for h in DEPTHS:
            row[f"{h:g}"] = float((free & (d > h)).sum() * cd.PITCH ** 2)
        out["duct"][f"{y:g}"] = row
    print("cargo duct stream area, mm2 (floor 8,000): none / 0.25 / 0.375 / 0.45 / 0.50 in")
    for y, row in out["duct"].items():
        print(f"  Y {y}: " + " / ".join(f"{v:,.0f}" for v in row.values())
              + ("   BELOW FLOOR" if min(row.values()) < cd.A_STREAM_MIN else ""))
    aft = trimesh.load(args.aft[0])
    print(f"middle neck stream area, mm2 (rotor disc {ROTOR:,.0f}): same columns")
    for y in np.arange(440.0, 529.0, 8.0):
        void = ml.neck_void(aft, float(y))
        near = np.abs(p[:, 1] - y) < 3.0
        out["neck"][f"{y:g}"] = neck_row(void, p[near][:, [0, 2]], eq, float(y))
        print(f"  Y {y:g}: " + " / ".join(f"{v:,.0f}" for v in out["neck"][f"{y:g}"].values()))
    if args.json:
        with open(args.json, "w", encoding="utf-8") as fh:
            json.dump(out, fh, indent=1, sort_keys=True)
            fh.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
