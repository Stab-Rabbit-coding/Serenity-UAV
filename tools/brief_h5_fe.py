#!/usr/bin/env python3
"""brief_h5_fe.py -- voxel finite element comparison of the forward hull with the roof cut.

Follow-up to the independent review of Brief H5.  Sections of the published hull mesh, Y 147 to
311 mm, become 1 x 2 x 1 mm bricks (8 nodes, incompatible bending modes, isotropic, linear,
static).  Aft face held.  On a stiff plate at the forward face act the inertia forces of everything
forward of it; the packs act where the tray walls meet the hull.
Cases, all 79.4 g x 1.5 (plan 2026-10-26-001 R7): down, side, nose-on.  Nose-on puts the inertia
of everything aft of Y 147 through the nose, the worst it can be: no crush of the bow is counted.
Configurations: closed; full = 3.0 in wide opening; full_frame; full_keyed (frame, and the hatch
joined to it at teeth); one_frame, one_keyed (opening one pack wide, port side);
drawn (generate_pack_hatch.py and generate_arming_plug.py parts; hatch and plug carry nothing).
A trailing "+" closes the gaps the published mesh has at Y 254 to 284: needed.
The arming plug well (Y 157 to 171) is part of every opening, no bar between: conservative.
Read-out: von Mises at brick centers, 95 %, 99.5 % and highest brick beside the opening, against
the 43 MPa build-axis value.  Brick steps make single-brick peaks unreliable: compare
configurations.  Checked on a plain tube against beam theory: 2.73 against 2.69 MPa at Y 163.
No buckling, no bond line, no crash dynamics, no mesh refinement.

Needs:   pip install pypardiso (sparse direct solver).
Usage:   python3 tools/brief_h5_fe.py CONFIG+ [...]   (30 s each; docs/figures/brief_h5_fe.json)
Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP
AI note: Written by Claude Opus 5.6 (Anthropic) under the author's direction, 2026-12-27.
         ENGINEERING REVIEW REQUIRED.
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""
from __future__ import annotations

import json
import sys
import time

import numpy as np
import scipy.sparse as sp
import shapely
import trimesh
from scipy import ndimage as nd

import brief_h5_pack_access as b
from fdm_materials import design, rho_g_mm3

OUT = b.OUT.with_name("brief_h5_fe.json")
DX, DY, DZ = 1.0, 2.0, 1.0
X = np.arange(-99.5, 100, DX)
Y = np.arange(147.0, 313.0, DY)
Z = np.arange(79.5, 270, DZ)
E_MOD, NU = design("flex_mod_mpa"), 0.35      # NU ASSUMED
N_ULT = 1.5 * 79.4 * b.G                      # N per gram
FRAME_DEEP, FRAME_WIDE = 5.0, 9.0
SEAM_Z = 212.0


def voxels(repaired: bool) -> np.ndarray:
    hull = trimesh.load(b.HULL)
    gx, gz = np.meshgrid(X, Z, indexing="ij")
    v = np.zeros((len(X), len(Y), len(Z)), bool)
    for j, y in enumerate(Y):
        v[:, j] = shapely.contains_xy(b.section(hull, y + 0.013), gx, gz)
    if repaired:
        # The published mesh has 1 to 3 mm gaps between the upper shell, the floor and the fore
        # gear housings at Y 254 to 284.  ASSUMED closed when the hull is re-cut (S48).
        ball = nd.distance_transform_edt(~np.pad([[[True]]], ((3, 3), (1, 1), (3, 3))),
                                         sampling=(DX, DY, DZ)) <= 3.0
        shut = nd.binary_closing(np.pad(v, 4), ball)[4:-4, 4:-4, 4:-4]
        zone = (Y > 250) & (Y < 300)
        v[:, zone] |= shut[:, zone]
    # bricks that touch along an edge only would act as hinges: close them in each section
    sq = np.ones((2, 1, 2), bool)
    return v | nd.binary_closing(v, sq) | nd.binary_closing(v, sq[:, :, ::-1])


def bricks(mesh: trimesh.Trimesh) -> np.ndarray:
    """The bricks whose centers lie inside a mesh."""
    gx, gz = np.meshgrid(X, Z, indexing="ij")
    v = np.zeros((len(X), len(Y), len(Z)), bool)
    for j, y in enumerate(Y):
        if mesh.bounds[0, 1] < y + 0.013 < mesh.bounds[1, 1]:
            v[:, j] = shapely.contains_xy(b.section(mesh, y + 0.013), gx, gz)
    return v


def largest(v: np.ndarray) -> np.ndarray:
    lab, _ = nd.label(v)
    return lab == np.bincount(lab.ravel())[1:].argmax() + 1


def configure(v0: np.ndarray, name: str) -> tuple[np.ndarray, float]:
    """The bricks of one configuration, and its frame mass in g."""
    if name == "closed":
        return largest(v0), 0.0
    gx, gy, gz = np.meshgrid(X, Y, Z, indexing="ij", sparse=True)
    if name == "drawn":
        import generate_arming_plug as ap
        import generate_pack_hatch as gh
        plug = trimesh.creation.box(bounds=[[-ap.HX, ap.YC - ap.HY, SEAM_Z],
                                            [ap.HX, ap.YC + ap.HY, 280.0]])
        hatch = bricks(gh.cutter(gh.seal(trimesh.load(b.HULL))))
        v = v0 & ~hatch & ~bricks(plug)
        add = [trimesh.load(gh.OUT / f"pack_hatch_{s}.stl")
               for s in ("rail_stbd", "rail_port", "bar_aft")]
        new = np.logical_or.reduce([bricks(m) for m in add + [trimesh.load(gh.SOCKET)]])
        # the bond line is thinner than a brick: rails touch the skin above them
        out = nd.binary_closing(np.pad(v | new, 2), np.ones((3, 1, 3), bool))[2:-2, 2:-2, 2:-2]
        out &= ~(hatch & ~new) & ~(bricks(plug) & ~new)
        return largest(out), float(sum(m.volume for m in add) * rho_g_mm3())
    x_lo, x_hi = (-38.0, 38.0) if name.startswith("full") else (-3.5, 38.0)
    seam = (gx > x_lo) & (gx < x_hi) & (gy > 171) & (gy < 296) & (gz > SEAM_Z)
    plug = (abs(gx) < 28) & (gy > 157) & (gy <= 171) & (gz > SEAM_Z)
    hole = seam | plug
    v = v0 & ~hole
    if not name.endswith(("frame", "keyed")):
        return largest(v), 0.0
    # frame: material within FRAME_DEEP under the skin and FRAME_WIDE of the cut edge, outside
    # the packs' way up, the plug well, the tray and the avionics trunk
    top = np.where(v0.any(2), Z[len(Z) - 1 - v0[:, :, ::-1].argmax(2)], -1.0)[:, :, None]
    lift_lo = -35.2 if name.startswith("full") else -0.8
    keep = (((gx > lift_lo) & (gx < 35.2) & (gy > 172) & (gy < 292.5)) | plug
            | ((abs(gx) < 37.5) & (gy > 168) & (gy < 292.5) & (gz < 214.5))
            | ((gx > 38) & (gx < 49) & (gz > 192.5) & (gz < 201.5)))
    dt = (DX, DY, DZ)
    under = nd.distance_transform_edt(~v0, sampling=dt) <= FRAME_DEEP
    near = nd.distance_transform_edt(~(v0 & hole), sampling=dt) <= FRAME_WIDE
    f = under & near & (gz < top) & (gz > 200) & ~keep & ~v0
    out = v | f
    if name.endswith("keyed"):
        # hatch skin back in, parted from hull and frame by a one-brick gap except at the teeth
        lid = v0 & seam
        edge = ((gx < x_lo + 1) | (gx > x_hi - 1) | (gy < 174) | (gy > 293))
        teeth = (np.mod(gy - 171, 20.0) < 8.0) & (gy > 175) & (gy < 292)
        gap = nd.binary_dilation(f) & ~teeth
        lid &= ~(edge & ~teeth) & ~(gap & lid)
        out |= lid
    return largest(out), float(f.sum() * DX * DY * DZ * rho_g_mm3())


def brick() -> tuple[np.ndarray, np.ndarray]:
    """Stiffness (24 x 24) with Wilson incompatible modes condensed, and center stress matrix."""
    c = E_MOD / ((1 + NU) * (1 - 2 * NU))
    d = np.zeros((6, 6))
    d[:3, :3] = c * NU
    d[range(3), range(3)] = c * (1 - NU)
    d[range(3, 6), range(3, 6)] = E_MOD / (2 * (1 + NU))
    s = np.array([[i, j, k] for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)], float)
    h = np.array([DX, DY, DZ]) / 2

    def bmat(p):
        g = np.array([[s[a, 0] * (1 + s[a, 1] * p[1]) * (1 + s[a, 2] * p[2]),
                       s[a, 1] * (1 + s[a, 0] * p[0]) * (1 + s[a, 2] * p[2]),
                       s[a, 2] * (1 + s[a, 0] * p[0]) * (1 + s[a, 1] * p[1])]
                      for a in range(8)]) / 8 / h
        m = np.vstack([g, np.diag(-2 * p / h)])
        o = np.zeros((6, 33))
        for a, (gx, gy, gz) in enumerate(m):
            o[:, 3 * a:3 * a + 3] = [[gx, 0, 0], [0, gy, 0], [0, 0, gz],
                                     [gy, gx, 0], [0, gz, gy], [gz, 0, gx]]
        return o
    k = np.zeros((33, 33))
    for p in s / np.sqrt(3):
        bb = bmat(p)
        k += bb.T @ d @ bb * np.prod(h)
    rec = np.linalg.solve(k[24:, 24:], k[24:, :24])
    return k[:24, :24] - k[:24, 24:] @ rec, d @ (bmat(np.zeros(3))[:, :24])


def solve(v: np.ndarray, led: dict, shell: tuple[float, float] = (0.22, 85.0),
          packs_seated: bool = True, look: tuple[float, float, float] = (160.0, 300.0, 195.0)
          ) -> dict:
    """shell: share of the hull print forward of the first section, and its Y.  packs_seated: the
    packs push on the tray seats; False when they are forward of the section.  look: Y from, Y to
    and Z from of the region that is read out."""
    v = v.copy()
    fill = nd.binary_fill_holes(v[:, 0])
    v[:, 0] |= fill                                         # stiff forward plate
    ei, ej, ek = np.nonzero(v)
    ny, nz = v.shape[1] + 1, v.shape[2] + 1

    def nid(i, j, k):
        return (i * ny + j) * nz + k
    con = np.stack([nid(ei + a, ej + c, ek + e) for a in (0, 1) for c in (0, 1) for e in (0, 1)], 1)
    used, con = np.unique(con, return_inverse=True)
    con = con.reshape(-1, 8)
    n = len(used)
    pos = np.c_[used // (ny * nz) * DX + X[0] - DX / 2,
                used // nz % ny * DY + Y[0] - DY / 2, used % nz * DZ + Z[0] - DZ / 2]
    ke, sb = brick()
    dof = (con[:, :, None] * 3 + np.arange(3)).reshape(-1, 24)
    stiff = np.where(ej == 0, 20.0, 1.0)
    kk = sp.coo_matrix(((ke[None] * stiff[:, None, None]).ravel(),
                        (np.repeat(dof, 24, 1).ravel(), np.tile(dof, (1, 24)).ravel())),
                       shape=(3 * n, 3 * n)).tocsr()
    free = np.repeat(pos[:, 1] < Y[-1] + DY / 2 - 0.1, 3)
    kk = kk[free][:, free]
    rows = led["rows_hover"]
    it = [(r["mass_g"], r["cg"]) for r in rows
          if not (packs_seated and r["ref"].startswith("BATT-6S"))
          and r["ref"] != "PRINT-HEAD-CARGO-ONEPIECE"]
    it.append((655.4 * shell[0], [0.0, shell[1], 212.0]))   # shell forward of Y 147, by length
    y_f = Y[0]
    fore = [(m, np.array(c)) for m, c in it if c[1] < y_f]
    m_f = sum(m for m, _ in fore)
    c_f = sum(m * c for m, c in fore) / m_f
    aft_m = led["configs"]["hover_twin_2200"]["mass_g"] - m_f
    aft_c = (np.array(led["configs"]["hover_twin_2200"]["cg"]) * (aft_m + m_f) - m_f * c_f) / aft_m
    plate = np.nonzero(pos[:, 1] < y_f + DY / 2 + 0.1)[0]
    # tray wall seats: hull bricks beside the tray
    seat = np.nonzero((pos[:, 1] > 172) & (pos[:, 1] < 292) & (abs(pos[:, 0]) > 34)
                      & (abs(pos[:, 0]) < 48) & (pos[:, 2] > 200) & (pos[:, 2] < 213))[0]
    p = pos[plate] - pos[plate].mean(0)

    def plate_load(force, at):
        """Nodal forces on the plate equal to a force acting at a point: f = a + w x p."""
        mom = np.cross(at - pos[plate].mean(0), force)
        a = np.zeros((6, 6))
        for q in p:
            s = np.array([[0, -q[2], q[1]], [q[2], 0, -q[0]], [-q[1], q[0], 0]])
            t = np.hstack([np.eye(3), -s])
            a += np.vstack([np.eye(3), s]) @ t
        sol = np.linalg.solve(a, np.r_[force, mom])
        return sol[:3] + np.cross(sol[3:], p)
    res: dict = {"bricks": int(v.sum()),
                 "mass_g": float(v[:, 1:].sum() * DX * DY * DZ * rho_g_mm3())}
    from pypardiso import PyPardisoSolver
    direct = PyPardisoSolver(mtype=2)                       # symmetric positive definite
    upper = sp.triu(kk, format="csr")
    t0 = time.time()
    direct.factorize(upper)
    print(f"{kk.shape[0]} unknowns, factorized in {time.time() - t0:.0f} s", flush=True)
    bay = (Y[ej] > look[0]) & (Y[ej] < look[1]) & (Z[ek] > look[2])
    for case, way in (("down", [0, 0, -1.0]), ("side", [1.0, 0, 0]),
                      ("nose_on", [0, 1.0, 0])):
        d_ = np.array(way)
        f = np.zeros((n, 3))
        if case == "nose_on":       # aft end held, nose pushed aft by the inertia behind it
            f[plate] += plate_load(N_ULT * aft_m * d_, aft_c)
        else:
            f[plate] += plate_load(N_ULT * m_f * d_, c_f)
            if packs_seated:
                f[seat] += N_ULT * b.PACKS_G * d_ / len(seat)
        u = np.zeros(3 * n)
        u[free] = direct.solve(upper, f.ravel()[free])
        resid = np.linalg.norm(kk @ u[free] - f.ravel()[free]) / np.linalg.norm(f)
        s = u[dof] @ sb.T
        vm = np.sqrt(0.5 * ((s[:, 0] - s[:, 1]) ** 2 + (s[:, 1] - s[:, 2]) ** 2
                            + (s[:, 2] - s[:, 0]) ** 2) + 3 * (s[:, 3:] ** 2).sum(1))
        w = np.argmax(np.where(bay, vm, 0))
        g = np.argmax(np.where(Y[ej] > 160, vm, 0))
        res[case] = {"p995": float(np.percentile(vm[bay], 99.5)), "max": float(vm[bay].max()),
                     "p95": float(np.percentile(vm[bay], 95)),
                     "p995_fwd": float(np.percentile(
                         vm[bay & (Y[ej] < np.mean(look[:2]) + 20)], 99.5)),
                     "p995_all": float(np.percentile(vm[Y[ej] > 160], 99.5)),
                     "worst_at": [float(X[ei[g]]), float(Y[ej[g]]), float(Z[ek[g]]), float(vm[g])],
                     "at": [float(X[ei[w]]), float(Y[ej[w]]), float(Z[ek[w]])],
                     "nose_move_mm": float(np.median(np.linalg.norm(u.reshape(-1, 3)[plate],
                                                                    axis=1))),
                     "residual": float(resid)}
        print(case, res[case], flush=True)
    return res


def main(argv: list[str]) -> int:
    led = json.loads(b.LEDGER.read_text(encoding="utf-8"))
    grids: dict = {}
    for label in argv:                      # a trailing "+" asks for the repaired hull
        name, repaired = label.rstrip("+"), label.endswith("+")
        if repaired not in grids:
            grids[repaired] = voxels(repaired)
        v0 = grids[repaired]
        v, frame_g = configure(v0, name)
        v = largest(v & (nd.convolve(v.astype(np.int8), np.ones((3, 1, 3), np.int8)) > 3))
        print(name, int(v.sum()), flush=True)
        r = solve(v, led) | {"frame_g": frame_g}
        old = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
        OUT.write_text(json.dumps(old | {label: r}, indent=1) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
