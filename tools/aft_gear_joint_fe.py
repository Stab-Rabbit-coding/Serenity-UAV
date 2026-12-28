#!/usr/bin/env python3
"""Voxel stress check of the aft gear joint tab (TILT-GEAR, port side).

Model: the forward hull's 2 mm wall with its fairing and the tab of
aft_gear_joint.py, opened for the bay and bored for the four bolts, on a cubic
grid of 8-node bricks. The hull is held on its cut faces (Y HOLD_Y, the
inboard cut and the top cut). The bonded splice collar and the middle
hull hold the forward hull's end round (--free-end leaves them out); they stand
one voxel clear of the tab, so they carry none of its load directly. The
gear-box skin and the bay's own stiffness are left out, so the hull-wall row is
worse than the real hull and is for comparison only.

Load, hard landing, 1,148 N (258 lbf) per leg, 4 ft drop: the leg pries the bay
outboard at the top. Each upper bolt pulls BOLT_PULL outboard at its washer;
the lower edge of the flange pushes back with the same total; every bolt
carries BOLT_SHEAR upward. Linear, isotropic, in-plane PA12-CF modulus.

Stress is von Mises at element centers. A pass needs FOS 4 on the 80 MPa
in-plane strength [REF-MAT-019] at the 99.5th percentile of the tab; the peak
voxel is printed too. Strength ACROSS the print layers is not known, so this
does not clear a print direction.

Run:  python3 tools/aft_gear_joint_fe.py [--h 1.5] [--tab-t MM] [--edge MM]

AI attribution: written by Claude (Claude Opus 5.6, Anthropic) under the
direction of Stab-Rabbit-coding.
License: MIT (SPDX-License-Identifier: MIT) -- see tools/LICENSE.
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Callable

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spl
import trimesh
from manifold3d import Manifold, OpType
from PIL import Image, ImageDraw
from scipy import ndimage

import aft_gear_joint as agj
import gear_box_hull_merge as gbm
import merge_cargo_interior as mci

LO, HI = np.array([4.0, 375.0, 78.0]), np.array([96.0, 460.0, 185.0])
HOLD_Y = 378.0
E_AL, AL_YIELD = 68900.0, 276.0   # MPa, 6061-T6: yield [REF-MAT-007]; modulus ASSUMED
OLD_HIP_Y = 405.66         # mm, before 2026-12-28
OLD_BOLTS = [(-17.66, -36.0), (17.54, -37.5), (-21.11, 8.5), (22.0, 25.0)]
BOLTS = [(-17.66, -36.0), (17.5, -43.0), (-21.11, 8.5), (21.11, 8.5)]
E_MOD, NU = 5000.0, 0.35   # MPa; the stress does not depend on E in a linear model


def raster(m: Manifold, h: float) -> np.ndarray:
    """Solid voxels [x, y, z] whose centers lie inside m."""
    n = np.round((HI - LO) / h).astype(int)
    out = np.zeros(n, bool)
    for k in range(n[2]):
        acc = np.zeros((n[1], n[0]), bool)
        for c in m.slice(LO[2] + (k + 0.5) * h).to_polygons():
            if len(c) < 3:
                continue
            im = Image.new("1", (int(n[0]) * 4, int(n[1]) * 4))
            ImageDraw.Draw(im).polygon(
                [tuple(p) for p in (np.asarray(c) - LO[:2]) / h * 4], fill=1)
            acc ^= np.asarray(im)[2::4, 2::4]
        out[:, :, k] = acc.T
    return out


def brick(h: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Stiffness, center strain matrix and elasticity of a cubic 8-node brick."""
    s = np.array([[i, j, k] for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)])
    d = np.zeros((6, 6))
    lam = E_MOD * NU / ((1 + NU) * (1 - 2 * NU))
    mu = E_MOD / (2 * (1 + NU))
    d[:3, :3] = lam
    d[np.arange(3), np.arange(3)] += 2 * mu
    d[np.arange(3, 6), np.arange(3, 6)] = mu

    def bmat(p: np.ndarray) -> np.ndarray:
        g = np.empty((8, 3))
        for a in range(3):
            o = [i for i in range(3) if i != a]
            g[:, a] = s[:, a] * (1 + s[:, o[0]] * p[o[0]]) * (1 + s[:, o[1]] * p[o[1]]) / 4 / h
        b = np.zeros((6, 24))
        for i in range(8):
            x, y, z = g[i]
            b[:, 3 * i:3 * i + 3] = [[x, 0, 0], [0, y, 0], [0, 0, z],
                                     [y, x, 0], [0, z, y], [z, 0, x]]
        return b
    q = 1 / np.sqrt(3)
    ke = sum(bmat(p * q).T @ d @ bmat(p * q) for p in s) * (h / 2) ** 3
    # selective treatment of the thin wall is not needed: h is under the wall
    return ke, bmat(np.zeros(3)), d


def solve(part: Manifold, seat: Manifold, ring_m: Manifold, frame: tuple,
          bolts: list[tuple[float, float]], h: float, hold: Callable,
          e_ring: float = E_AL) -> dict:
    """Load the seat of one leg corner and return von Mises stress per brick."""
    solid = raster(part, h)
    lab, nl = ndimage.label(solid)
    size = ndimage.sum(solid, lab, range(1, nl + 1))
    solid = lab == 1 + int(np.argmax(size))
    ijk = np.argwhere(solid)
    n1 = np.array(solid.shape) + 1
    off = np.array([[i, j, k] for i in (0, 1) for j in (0, 1) for k in (0, 1)])
    nid = np.ravel_multi_index((ijk[:, None, :] + off[None]).reshape(-1, 3).T, n1)
    used, inv = np.unique(nid, return_inverse=True)
    conn = inv.reshape(-1, 8)
    xyz = LO + np.array(np.unravel_index(used, n1)).T * h
    dof = (conn[:, :, None] * 3 + np.arange(3)).reshape(len(conn), 24)
    inseat = raster(seat, h)[tuple(ijk.T)]
    inring = np.zeros(len(ijk), bool) if ring_m.is_empty() else raster(ring_m, h)[tuple(ijk.T)]
    inseat &= ~inring
    stiff = np.where(inring, e_ring / E_MOD, 1.0)
    ke, b0, d = brick(h)
    nd = 3 * len(used)
    k = sp.csr_matrix(((stiff[:, None] * ke.ravel()[None]).ravel(),
                       (np.repeat(dof, 24, 1).ravel(), np.tile(dof, (1, 24)).ravel())),
                      shape=(nd, nd))
    f = np.zeros((len(used), 3))
    org, ex, ey, ez = frame
    rel = xyz - org
    uu, vv, ww = rel @ ey, rel @ ez, rel @ ex
    on = np.unique(conn[inseat | inring])
    is_seat = np.zeros(len(used), bool)
    is_seat[on] = True
    for (u, v), up in zip(bolts, [v > 0 for _u, v in bolts]):
        r = np.hypot(uu - u, vv - v)
        ring = is_seat & (r < 4.2 + h / 2)
        ring &= ww < ww[ring].min() + 0.35 * np.ptp(ww[ring])   # inboard, washer side
        f[ring] += (agj.BOLT_SHEAR * ez + (agj.BOLT_PULL * ex if up else 0)) / ring.sum()
    lower = is_seat & (vv < mci.BAY_PLATE_ZB0 + 12.0)
    lower &= ww > np.median(ww[lower])
    f[lower] -= 2 * agj.BOLT_PULL * ex / lower.sum()
    held = hold(xyz)
    free = np.flatnonzero(np.repeat(~held, 3))
    kf, ff = k[free][:, free], f.ravel()[free]
    pre = sp.diags(1.0 / kf.diagonal())
    sol, info = spl.cg(kf, ff, rtol=1e-5, maxiter=6000, M=pre)
    disp = np.zeros(nd)
    disp[free] = sol
    s = (d @ b0 @ disp[dof].T).T * stiff[:, None]
    vm = np.sqrt(0.5 * ((s[:, 0] - s[:, 1])**2 + (s[:, 1] - s[:, 2])**2
                        + (s[:, 2] - s[:, 0])**2) + 3 * (s[:, 3:]**2).sum(1))
    cen = LO + (ijk + 0.5) * h
    return {"vm": vm, "cen": cen, "seat": inseat, "ring": inring, "disp": disp, "info": info,
            "n": len(ijk)}


def main() -> int:
    """Build the voxels, solve, report the tab's stress."""
    ap = argparse.ArgumentParser(description=__doc__.split("\n", maxsplit=1)[0])
    ap.add_argument("--h", type=float, default=1.5, help="voxel edge, mm")
    ap.add_argument("--tab-t", type=float, default=agj.TAB_T)
    ap.add_argument("--edge", type=float, default=agj.TAB_EDGE)
    ap.add_argument("--baseline", action="store_true",
                    help="the mount as it was: hip Y 405.66, 8 mm collar, no fairing")
    ap.add_argument("--free-end", action="store_true",
                    help="leave out the splice collar and the middle hull")
    ap.add_argument("--ring", type=float, default=0.0,
                    help="6061-T6 backing ring thickness under the pad, mm (0 = none)")
    a = ap.parse_args()
    if a.baseline:
        a.tab_t, a.edge = mci.LG_SEAT_D, 0.0
        mci.LG_CORNERS = [(r[0], r[1], OLD_HIP_Y if r[5] == "aft" else r[2], *r[3:])
                          for r in mci.LG_CORNERS]
    agj.TAB_T, agj.TAB_EDGE, h = a.tab_t, a.edge, a.h
    org, ex, ey, ez = mci.lg_bay_frame(agj.LABEL)
    env_f = agj.forward_envelope()
    env = env_f ^ agj.slab(300.0, agj.FWD_END_Y) if a.baseline else agj.envelope(env_f)
    bolts = OLD_BOLTS if a.baseline else BOLTS
    pts = [org + ey * u + ez * v for u, v in bolts]
    collar = agj.neighbors()
    wall = (env_f - gbm.placed("cargo_sect_shell24_2mm_repaired__inner.stl", "Cargo_Shell")) \
        ^ agj.slab(300.0, agj.FWD_END_Y)
    t0, clr = mci.BAY_PLATE_T, mci.LG_FIT_CLR
    cut = mci.lg_skin_layer(
        env, org, ex, ey, ez, mci.BAY_PLATE_WB + 2 * clr, mci.BAY_PLATE_W + 2 * clr,
        mci.BAY_PLATE_ZB0 - clr, mci.BAY_PLATE_ZB0 + mci.BAY_PLATE_L + clr, -1.0, t0)
    seat = agj.tab(env, full=True)
    pad = Manifold.batch_boolean(
        [mci.to_man(mci.axis_cylinder(p, ex, -40.0, 40.0, mci.LG_M3_D / 2)) for p in pts],
        OpType.Add)
    seat = seat - pad - collar
    ring_m = agj.backing_ring(env, a.ring) - pad - collar if a.ring else Manifold()
    part = (wall - cut - pad) + seat + ring_m
    if not a.free_end:
        # bonded splice collar and middle hull, one voxel clear of the tab
        aft = agj.grow(seat ^ agj.slab(agj.FWD_END_Y - h, 480.0), 1.01 * h)
        sheath = mci.to_man(trimesh.load(agj.SPLICE)) + \
            (agj.middle_wall() ^ agj.slab(430.0, 480.0))
        part += (sheath ^ agj.slab(420.0, 480.0)) - cut - aft - pad
    r = solve(part, seat, ring_m, (org, ex, ey, ez), bolts, h, lambda q: (
        q[:, 1] < HOLD_Y) | (q[:, 1] > HI[1] - h / 2) | (
        q[:, 0] < LO[0] + h) | (q[:, 2] > HI[2] - h))
    vm, cen, inseat, inring, disp, info = (r[q] for q in (
        "vm", "cen", "seat", "ring", "disp", "info"))
    print(f"voxel {h} mm, {r['n']} bricks, solver {'ok' if info == 0 else info}, "
          f"tab {a.tab_t} mm, edge {a.edge} mm, pad {seat.volume() / 1e3:.1f} cm3")
    ok = info == 0
    for name, sel in (("tab, joint aft (Y > 433)", inseat & (cen[:, 1] > 433.0)),
                      ("seat, forward part", inseat & (cen[:, 1] <= 433.0)),
                      ("backing ring", inring),
                      ("hull wall", ~inseat & ~inring & (cen[:, 1] > HOLD_Y + 10))):
        if not sel.any():
            continue
        p, i = np.percentile(vm[sel], 99.5), np.argmax(np.where(sel, vm, 0))
        allow = AL_YIELD if name == "backing ring" else agj.TAB_ALLOW
        ok &= name == "hull wall" or allow / p >= 4.0
        print(f"  {name:26s} 99.5% {p:5.1f} MPa (FOS {allow / p:4.1f}), "
              f"peak {vm[i]:5.1f} at {np.round(cen[i], 0)}")
    print(f"  largest movement {np.abs(disp).max():.2f} mm at E {E_MOD:.0f} MPa (ASSUMED)")
    print("RESULT:", "PASS" if ok else "FAIL")
    return 0 if ok else 2


if __name__ == "__main__":
    sys.exit(main())
