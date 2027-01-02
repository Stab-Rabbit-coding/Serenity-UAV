#!/usr/bin/env python3
"""winch_foot_strength.py -- belly panel and starboard winch foot with the hook pocket (hull frame).

The hook pocket (owner, 2026-12-27) replaces the solid foot of the starboard winch pedestal and
cuts the belly panel.  Elastic brick model of the panel, the foot and the port foot's bearing area.

Model:   panel 95 x 126 mm, 2.0 mm thick with a 4.0 mm band 14 mm wide around the edge, drawn FLAT
         (the real one is curved, so stiffer), held only at its ten screws.  The foot is taken as
         bonded to the panel: line pull presses its flange onto the panel.  The fairlead and the
         port pedestal's stiffness are left out.
Loads:   line   a one-time line break, 67.4 lbf (300 N, spec 4.1),
                shared by the two bearings by their distance from the drum, x 1.5
         crash  the winch's mass at 79.4 g aft or to starboard, half on each bearing, x 1.5
Limit:   build-axis flexural strength halved [REF-MAT-019], on the 99.5th percentile brick.
NOT covered: contact and pull-out at the screws, fatigue, vibration, print quality, the port foot.

Usage:   python3 tools/winch_foot_strength.py [--before old_pedestal.stl]   (exit 1 on FAIL)
AI note: Written by Claude Opus 5.6 (Anthropic) under the author's direction, 2026-12-27.
         ENGINEERING REVIEW REQUIRED.
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""
from __future__ import annotations

import argparse
import os
import sys

import numpy as np
import scipy.sparse as sp
import shapely
import trimesh

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "airframe", "stls", "fuselage", "cargo")]
import belly_panel_fastener_load as bpl  # noqa: E402
import brief_h5_fe as fe  # noqa: E402
import generate_cargo_mounts as gcm  # noqa: E402
import hull_datums as hd  # noqa: E402
from fdm_materials import design  # noqa: E402

DX, DY, DZ = 0.8, 0.8, 0.5
X = np.arange(-47.5 + DX / 2, 47.5, DX)
Y = np.arange(298.0 + DY / 2, 424.0, DY)
Z0, ZI, ZA = hd.BELLY_Z, hd.PANEL_IN_Z, hd.WINCH_AXLE_Z
Z = np.arange(Z0 + DZ / 2, ZA + 17.0, DZ)
PSI = 145.038
F_LINE, FS = bpl.F_LINE_BREAK, 1.5
CRASH_G, WINCH_G = 79.4, 150.0       # winch, servo, line and hook; ESTIMATE from the ledger rows
SEAT_S, SEAT_P = -19.0, 22.0         # bearing stations, X
SCREWS = [(43.5, 330.0), (43.5, 396.0), (-43.5, 313.0), (-43.5, 356.0),
          *((x, y) for x in (-32.0, 0.0, 32.0) for y in (302.0, 420.0))]
EDGE_T, EDGE_W = 4.0, 14.0


def bricks(mesh: trimesh.Trimesh) -> np.ndarray:
    gx, gy = np.meshgrid(X, Y, indexing="ij")
    v = np.zeros((len(X), len(Y), len(Z)), bool)
    for k, z in enumerate(Z):
        cut = mesh.section([0, 0, 1], [0, 0, z + 0.007])
        if cut is None:
            continue
        area = shapely.Polygon()
        loops = [shapely.Polygon(e[:, :2]).buffer(0) for e in cut.discrete if len(e) > 3]
        for loop in sorted(loops, key=lambda p: -p.area):
            area = area.symmetric_difference(loop)
        v[:, :, k] = shapely.contains_xy(area, gx, gy)
    return v


def panel(cutter: trimesh.Trimesh | None) -> np.ndarray:
    v = np.zeros((len(X), len(Y), len(Z)), bool)
    v[:, :, Z < ZI] = True
    edge = (np.abs(X)[:, None] > 47.5 - EDGE_W) | ((Y < 298 + EDGE_W) | (Y > 424 - EDGE_W))[None]
    v[:, :, Z < Z0 + EDGE_T] |= edge[:, :, None]
    gx, gy = np.meshgrid(X, Y, indexing="ij")
    v[np.hypot(gx, gy - 339.4) < 13.8] = False            # fairlead
    return v if cutter is None else v & ~bricks(cutter)


def solve(foot: trimesh.Trimesh, cutter: trimesh.Trimesh | None) -> dict[str, dict]:
    from pypardiso import PyPardisoSolver
    f_v = bricks(foot)
    # the sealant gap is closed in the skin only where the flange bridges it; nothing is added there
    v = fe.largest(f_v | panel(cutter))
    fe.DX, fe.DY, fe.DZ = DX, DY, DZ
    ke, sb = fe.brick()
    ei, ej, ek = np.nonzero(v)
    ny, nz = len(Y) + 1, len(Z) + 1
    corner = np.array([(a, b, c) for a in (0, 1) for b in (0, 1) for c in (0, 1)])
    raw = (((ei[:, None] + corner[:, 0]) * ny + ej[:, None] + corner[:, 1]) * nz
           + ek[:, None] + corner[:, 2])
    used, conn = np.unique(raw, return_inverse=True)
    conn = conn.reshape(raw.shape)
    n = len(used)
    p = np.c_[-47.5 + used // (ny * nz) * DX, 298.0 + used // nz % ny * DY, Z0 + used % nz * DZ]
    dof = (conn[:, :, None] * 3 + np.arange(3)).reshape(len(conn), 24)
    kk = sp.coo_matrix((np.tile(ke.ravel(), len(conn)),
                        (np.repeat(dof, 24, 1).ravel(), np.tile(dof, 24).ravel())),
                       shape=(3 * n, 3 * n)).tocsr()
    held = np.zeros(n, bool)
    for x, y in SCREWS:
        held |= np.hypot(p[:, 0] - x, p[:, 1] - y) < 2.4
    free = np.nonzero(np.repeat(~held, 3))[0]
    kk = kk[free][:, free]
    direct = PyPardisoSolver(mtype=2)
    upper = sp.triu(kk, format="csr")
    direct.factorize(upper)

    r = np.hypot(p[:, 1] - 356.5, p[:, 2] - ZA)
    seat = (p[:, 0] < -14.0) & (p[:, 0] > -24.5) & (r > 5.5) & (r < 9.5)
    port = (np.abs(p[:, 0] - 22.0) < 7.0) & (np.abs(p[:, 1] - 356.5) < 20.0) & (p[:, 2] == ZI)
    share = SEAT_P / (SEAT_P - SEAT_S)
    crash = 0.5 * WINCH_G * 1e-3 * 9.80665 * CRASH_G * FS
    cx, cy = X[ei], Y[ej]
    away = np.ones(len(ei), bool)            # stress at a rigid screw is an artifact of the model
    for x, y in SCREWS:
        away &= np.hypot(cx - x, cy - y) > 6.0
    out = {}
    for case, force, both in (("line", (0, 0, -F_LINE * FS), True),
                              ("crash aft", (0, crash, 0), False),
                              ("crash starboard", (-crash, 0, 0), False)):
        f = np.zeros((n, 3))
        f[seat] += np.array(force) * (share if both else 1.0) / seat.sum()
        if both:
            f[port] += np.array(force) * (1 - share) / port.sum()
        u = np.zeros(3 * n)
        u[free] = direct.solve(upper, f.ravel()[free])
        s = u[dof] @ sb.T
        vm = np.sqrt(0.5 * ((s[:, 0] - s[:, 1]) ** 2 + (s[:, 1] - s[:, 2]) ** 2
                            + (s[:, 2] - s[:, 0]) ** 2) + 3 * (s[:, 3:] ** 2).sum(1))
        i = np.argmax(np.where(away, vm, 0))
        out[case] = {"p995": float(np.percentile(vm[away], 99.5)), "max": float(vm[i]),
                     "at": (float(cx[i]), float(cy[i]), float(Z[ek[i]])),
                     "move": float(np.linalg.norm(u.reshape(-1, 3), axis=1).max())}
    direct.free_memory(everything=True)
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    ap.add_argument("--before", help="earlier pedestal STL (axle frame), for comparison only")
    a = ap.parse_args()
    place = gcm._T(0, gcm.AXLE_Y, gcm.AXLE_Z)
    lim = design("flex_strength_mpa") / 2
    runs = [("with the hook pocket", gcm.moved(gcm.make_winch_pedestal_stbd(), place),
             gcm.stow_panel_cutter())]
    if a.before:
        runs.append(("solid foot, no pocket", gcm.moved(trimesh.load(a.before), place), None))
    bad = 0
    for i, (name, foot, cutter) in enumerate(runs):
        print(name)
        for case, r in solve(foot, cutter).items():
            ok = r["p995"] <= lim
            bad += (not ok) and i == 0
            print(f"  {'PASS' if ok else 'FAIL'}  {case:16s} {r['p995'] * PSI:6,.0f} psi "
                  f"({r['p995']:.1f} MPa), limit {lim * PSI:,.0f} psi ({lim:.0f} MPa); worst "
                  f"brick {r['max']:.0f} MPa at X {r['at'][0]:.0f}, Y {r['at'][1]:.0f}, "
                  f"Z {r['at'][2]:.0f}; "
                  f"moves {r['move'] / 25.4:.3f} in ({r['move']:.2f} mm)")
    print("winch_foot_strength:", "FAIL" if bad else "PASS")
    return int(bad > 0)


if __name__ == "__main__":
    sys.exit(main())
