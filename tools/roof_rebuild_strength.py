#!/usr/bin/env python3
"""roof_rebuild_strength.py -- is the rebuilt dorsal roof as strong as the one it replaces?

Voxel finite element check (the bricks of `brief_h5_fe.py`), published hull against
`generate_roof_rebuild.rebuild()`.  The GPS lids count as holes: they carry nothing.
 node  the roof from gutter to gutter, 1 mm bricks, held along its two sides.  The port aft node
       pulls with 30.5 lbf (135.5 N, which holds FOS 3.0; WBS NODE-SADDLE) athwartships, fore and
       aft, and down, at the middle of its boards.  Free body: the hanger, rigid; four screws share
       the force, and the moment about their center goes into screw pairs (statically indeterminate,
       solved as a rigid bolt group).
 hull  the whole hull section, Y 300 to 434 mm, 1 x 2 x 1 mm bricks, aft end held, the crash load
       of 79.4 g x 1.5 on everything forward of it: down, side, nose-on.  The wing roots would take
       part of it; that is not counted, which is conservative.
 joint the head section, Y 147 to 313 mm, same bricks and loads, of the recut hull with its hatch
       frame, no seam closed by hand (WBS HULL-JOIN-Y260).  Nose-on is reported, not judged: every
       hull so far is over the limit there, and the crushing of the bow is not counted (Brief H5).
Stress is von Mises at brick centers, against the 43 MPa build-axis strength.  Single-brick peaks
are unreliable, so the 99.5 % value near the change decides, and the two hulls are compared.
Isotropic, linear, static; no buckling, no fatigue, no layer-by-layer strength.

Needs:   pip install pypardiso manifold3d.
Usage:   python3 tools/roof_rebuild_strength.py node|hull|joint [old|new|recut ...]
Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP
AI note: Written by Claude Opus 5.6 (Anthropic) under the author's direction, 2027-01-02.
         ENGINEERING REVIEW REQUIRED.
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""
from __future__ import annotations

import json
import sys

import numpy as np
import scipy.sparse as sp
import shapely
import trimesh

import brief_h5_fe as fe
import brief_h5_pack_access as b
import generate_roof_rebuild as roof
import winch_packaging_fit as wp
from fdm_materials import design

LOAD = 135.5                              # N, FOS 3.0 in it (WBS NODE-SADDLE)
NODE_CG = np.array([18.4, 401.5, 192.0])  # middle of the node's boards (cargo_node_hanger.scad)
LIMIT = design("tensile_ult_mpa")
PSI = 145.038


def mesh(which: str) -> trimesh.Trimesh:
    if which == "recut":
        return wp.load_hull(wp.RECUT)
    h = wp.load_hull()
    return roof.rebuild(h) if which == "new" else h


def fill(m: trimesh.Trimesh, x, y, z) -> np.ndarray:
    gx: np.ndarray
    gz: np.ndarray
    gx, gz = np.meshgrid(x, z, indexing="ij")
    v: np.ndarray = np.zeros((len(x), len(y), len(z)), bool)
    for j, s in enumerate(y):
        v[:, j] = shapely.contains_xy(b.section(m, s + 0.013), gx, gz)
    return fe.largest(v)


def screw_forces(force: np.ndarray, z_foot: float) -> dict[tuple[float, float], np.ndarray]:
    """Force on each of the four foot screws, hull side, from a force at the node center."""
    at = [np.array([x, y, z_foot]) for y in roof.SCREW_Y for x in roof.SCREW_X]
    c = np.mean(at, 0)
    a = np.zeros((6, 6))
    for p in at:
        r = p - c
        s = np.array([[0, -r[2], r[1]], [r[2], 0, -r[0]], [-r[1], r[0], 0]])
        a += np.vstack([np.eye(3), s]) @ np.hstack([np.eye(3), -s])
    sol = np.linalg.lstsq(a, np.r_[force, np.cross(NODE_CG - c, force)], rcond=None)[0]
    return {(p[0], p[1]): sol[:3] + np.cross(sol[3:], p - c) for p in at}


def node(which: str) -> dict[str, dict]:
    from pypardiso import PyPardisoSolver
    x, y, z = np.arange(-74.5, 75), np.arange(334.5, 434), np.arange(205.5, 246)
    v = fill(mesh(which), x, y, z)
    fe.DX = fe.DY = fe.DZ = 1.0
    ke, sb = fe.brick()
    ei, ej, ek = np.nonzero(v)
    ny, nz = len(y) + 1, len(z) + 1
    cor = np.array([(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)])
    raw = ((ei[:, None] + cor[:, 0]) * ny + ej[:, None] + cor[:, 1]) * nz + ek[:, None] + cor[:, 2]
    used, con = np.unique(raw, return_inverse=True)
    con = con.reshape(raw.shape)
    n = len(used)
    p = np.c_[x[0] - 0.5 + used // (ny * nz), y[0] - 0.5 + used // nz % ny, z[0] - 0.5 + used % nz]
    dof = (con[:, :, None] * 3 + np.arange(3)).reshape(len(con), 24)
    kk = sp.coo_matrix((np.tile(ke.ravel(), len(con)),
                        (np.repeat(dof, 24, 1).ravel(), np.tile(dof, 24).ravel())),
                       shape=(3 * n, 3 * n)).tocsr()
    free = np.nonzero(np.repeat(p[:, 2] > 205.5, 3))[0]
    kk = kk[free][:, free]
    upper = sp.triu(kk, format="csr")
    direct = PyPardisoSolver(mtype=2)
    direct.factorize(upper)
    near = (x[ei] > 12) & (x[ei] < 56) & (y[ej] > 345) & (z[ek] > 215)
    out = {}
    for case, way in (("athwartships", (1, 0, 0)), ("fore and aft", (0, 1, 0)),
                      ("down", (0, 0, -1))):
        f = np.zeros((n, 3))
        for (sx, sy), q in screw_forces(LOAD * np.array(way, float), roof.RIB_Z).items():
            on = (np.hypot(p[:, 0] - sx, p[:, 1] - sy) < 4.1) & (np.abs(p[:, 2] - roof.RIB_Z) < 0.1)
            f[on] += q / on.sum()
        u = np.zeros(3 * n)
        u[free] = direct.solve(upper, f.ravel()[free])
        s = u[dof] @ sb.T
        vm = np.sqrt(0.5 * ((s[:, 0] - s[:, 1]) ** 2 + (s[:, 1] - s[:, 2]) ** 2
                            + (s[:, 2] - s[:, 0]) ** 2) + 3 * (s[:, 3:] ** 2).sum(1))
        i = np.argmax(np.where(near, vm, 0))
        out[case] = {"p995": float(np.percentile(vm[near], 99.5)), "max": float(vm[i]),
                     "at": [float(x[ei[i]]), float(y[ej[i]]), float(z[ek[i]])],
                     "move": float(np.linalg.norm(u.reshape(-1, 3), axis=1).max())}
    direct.free_memory(everything=True)
    return out


def hull(which: str) -> dict[str, dict]:
    fe.Y = np.arange(300.0, 434.0, 2.0)
    fe.X, fe.Z = np.arange(-99.5, 100), np.arange(79.5, 285)
    v = fill(mesh(which), fe.X, fe.Y, fe.Z)
    led = json.loads(b.LEDGER.read_text(encoding="utf-8"))
    from scipy import ndimage as nd
    v = fe.largest(v & (nd.convolve(v.astype(np.int8), np.ones((3, 1, 3), np.int8)) > 3))
    # 300 of 435 mm of the hull print is forward of the section
    return fe.solve(v, led, shell=(300 / 435, 150.0), packs_seated=False,
                    look=(342.0, 428.0, 215.0))


def joint(which: str) -> dict[str, dict]:
    """The head section of brief_h5_fe.py on the cut hull with its hatch frame bonded in and no
    seam closed by hand, so a gap left at Y 260 would show (WBS HULL-JOIN-Y260)."""
    from scipy import ndimage as nd
    import generate_pack_hatch as gh
    v = fill(mesh(which), fe.X, fe.Y, fe.Z)
    frame = [trimesh.load_mesh(gh.OUT / f"pack_hatch_{n}.stl")
             for n in ("rail_stbd", "rail_port", "bar_aft")] + [trimesh.load_mesh(gh.SOCKET)]
    v |= np.logical_or.reduce([fe.bricks(m) for m in frame])
    v = nd.binary_closing(np.pad(v, 2), np.ones((3, 1, 3), bool))[2:-2, 2:-2, 2:-2]  # bond lines
    v = fe.largest(v)
    v = fe.largest(v & (nd.convolve(v.astype(np.int8), np.ones((3, 1, 3), np.int8)) > 3))
    return fe.solve(v, json.loads(b.LEDGER.read_text(encoding="utf-8")))


def main(argv: list[str]) -> int:
    what, bad = argv[0], 0
    for which in argv[1:] or ["old", "new"]:
        print(f"{what}, {which} roof", flush=True)
        for case, r in {"node": node, "hull": hull, "joint": joint}[what](which).items():
            if not isinstance(r, dict):
                continue
            ok = r["p995"] <= LIMIT
            crush = (what, case) == ("joint", "nose_on")           # reported, not judged
            bad += not ok and which != "old" and not crush
            word = "PASS" if ok else "OVER" if crush else "FAIL"
            print(f"  {word}  {case:13s} {r['p995'] * PSI:6,.0f} psi "
                  f"({r['p995']:.1f} MPa) of {LIMIT * PSI:,.0f} ({LIMIT:.0f}); worst brick "
                  f"{r['max']:.0f} MPa at {[round(q) for q in r['at']]}"
                  + (f"; moves {r['move'] / 25.4:.3f} in ({r['move']:.2f} mm)" if "move" in r
                     else ""), flush=True)
    print("roof_rebuild_strength:", "FAIL" if bad else "PASS")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
