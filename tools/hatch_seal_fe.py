#!/usr/bin/env python3
"""hatch_seal_fe.py -- do the two roof hatches stay flat enough to squeeze their gaskets all round?

The gasket pushes the hatch up along its whole edge; two quarter turns and three tongues hold the
pack hatch down, six screws the Bay A hatch.  Each hatch as printed becomes 1 x 2 x 1 mm bricks
(the same
brick as brief_h5_fe.py: linear, static, isotropic).  The gasket is a bed of springs under the edge:
9 psi at 25 % squeeze, the upper end of the soft grade [REF-MAT-021], linear in between (ASSUMED),
so the bow is on the high side.  Ears held at the studs; the tongues first rise the 0.3 mm they
have under the sill.
Limits:  squeeze of 10 to 50 % everywhere: ASSUMED, no maker's leak data held.  No creep of the
         plastic, no 29 % compression set of the gasket [REF-MAT-021]; a water test settles both.

Needs:   pip install pypardiso.
Usage:   python3 tools/hatch_seal_fe.py [--fig]    (10 s; exit 1 on a FAIL;
         --fig redraws docs/figures/pack_hatch_seal.png)
Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP
AI note: Written by Claude Opus 5.6 (Anthropic) under the author's direction, 2026-12-27.
         ENGINEERING REVIEW REQUIRED.
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""
from __future__ import annotations

import sys

import numpy as np
import scipy.sparse as sp
import trimesh

import brief_h5_fe as f
import gen_bay_a_fwd_mounts as m
import generate_pack_hatch as g
from fdm_materials import design

GASKET_T, GASKET_W = g.GASKET_T, g.GASKET_W
PSI, LBF = 0.00689476, 4.44822
P25 = 9.0 * PSI                         # MPa at 25 % squeeze
K_STUD, K_TIP = 1e5, 1e4                # N/mm per node: stiff supports
SQUEEZE = (0.10, 0.50)
STUD_WORK = 100.0 * LBF                 # [REF-STD-BOLT-003]


def figure() -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import shapely
    roof = g.both(trimesh.load(g.b.HULL), g.bx(-70, 70, 140, 315, 190, 275))
    s = g.seal(roof)
    ap = g.ap
    parts = (("hull", "#b8bcc4", g.cut(roof, [g.cutter(s), g.bx(
                 -ap.HX, ap.HX, ap.YC - ap.HY, ap.YC + ap.HY, 212, 280)])),
             ("arming plug socket", "#7a5a9a", trimesh.load(g.SOCKET)),
             ("battery tray", "#c9b037", trimesh.load(g.TRAY)),
             ("rails", "#c0392b", trimesh.util.concatenate(
                 [trimesh.load(g.OUT / f"pack_hatch_{q}.stl")
                  for q in ("rail_stbd", "rail_port", "bar_aft")])),
             ("hatch", "#3b7dc4", trimesh.load(g.OUT / "pack_hatch.stl")),
             ("gasket seat", "#1e8449", s["gasket"]))
    fig, axs = plt.subplots(3, 1, figsize=(9, 12), constrained_layout=True)
    for ax, axis, at, lim, name in (
            (axs[0], 1, 243.0, (-22, 50, 208, 234), "Across, Y 9.57 in (243 mm), through a tongue"),
            (axs[1], 0, 10.0, (150, 200, 236, 262), "Fore and aft, X 0.39 in (10 mm), front edge"),
            (axs[2], 0, 10.0, (262, 306, 206, 226), "Fore and aft, X 0.39 in (10 mm), aft edge")):
        n = np.eye(3)[axis]
        for label, color, body in parts:
            sec = body.section(plane_origin=n * (at + 0.013), plane_normal=n)
            if sec is None:
                continue
            rings = [shapely.Polygon(np.delete(p, axis, 1)) for p in sec.discrete if len(p) > 3]
            area = shapely.Polygon()
            for r in sorted(rings, key=lambda r: -r.area):
                area = area.symmetric_difference(r.buffer(0))
            for j, q in enumerate(getattr(area, "geoms", [area])):
                if q.is_empty or q.geom_type != "Polygon":
                    continue
                for k, ring in enumerate([q.exterior, *q.interiors]):
                    ax.fill(*ring.xy, color="white" if k else color, lw=0,
                            label=label if j == k == 0 else None)
        ax.set(xlim=lim[:2], ylim=lim[2:], aspect="equal", title=name,
               xlabel="X, port + (mm)" if axis else "Y, aft + (mm)", ylabel="Z (mm)")
        ax.legend(loc="upper right", fontsize=8)
    fig.suptitle("Pack hatch gasket, as drawn. ENGINEERING REVIEW REQUIRED", fontsize=11)
    fig.savefig(g.b.ROOT / "docs/figures/pack_hatch_seal.png", dpi=130)


def bow(name, mesh, shift, box, clear, gap, area_len, holds, tips, tip_x, screw_n):
    """One hatch on its gasket.  shift puts it on the brick grid; box and clear bound the seat."""
    import pypardiso
    mesh = mesh.copy()
    mesh.apply_translation(shift)
    v = f.largest(f.bricks(mesh))
    ke, stress = f.brick()
    ny, nz = v.shape[1] + 1, v.shape[2] + 1
    c = np.argwhere(v)
    con = np.stack([((c[:, 0] + i) * ny + c[:, 1] + j) * nz + c[:, 2] + k
                    for i in (0, 1) for j in (0, 1) for k in (0, 1)], 1)
    u, inv = np.unique(con, return_inverse=True)
    con = inv.reshape(con.shape)
    x = f.X[0] - f.DX / 2 + f.DX * (u // (ny * nz)) - shift[0]
    y = f.Y[0] - f.DY / 2 + f.DY * (u // nz % ny) - shift[1]
    z = f.Z[0] - f.DZ / 2 + f.DZ * (u % nz) - shift[2]
    dof = (con[:, :, None] * 3 + np.arange(3)).reshape(len(con), 24)
    k = sp.coo_matrix((np.tile(ke.ravel(), len(con)),
                       (np.repeat(dof, 24, 1).ravel(), np.tile(dof, (1, 24)).ravel())),
                      shape=(3 * len(u), 3 * len(u))).tocsr()
    x0, x1, y0, y1 = box
    a, b, c0, d = clear
    land = (x >= x0) & (x <= x1) & (y >= y0) & (y <= y1) & ~((x > a) & (x < b) & (y > c0) & (y < d))
    low: dict[tuple[float, float], int] = {}
    for i in np.flatnonzero(land):
        q = low.get((x[i], y[i]))
        if q is None or z[i] < z[q]:
            low[(x[i], y[i])] = i
    n = np.array(list(low.values()))
    spring = P25 / 0.25 / GASKET_T * area_len * GASKET_W / len(n)
    drawn = gap(x[n], y[n])
    load, add = np.zeros(3 * len(u)), np.zeros(3 * len(u))
    load[3 * n + 2] = spring * (GASKET_T - drawn)
    add[3 * n + 2] = spring
    studs = [np.flatnonzero(np.hypot(x - hx, y - hy) < r) for hx, hy, r in holds]
    for s in studs:
        add[(3 * s[:, None] + np.arange(3)).ravel()] = K_STUD
    toes = [np.flatnonzero((x >= tip_x) & (abs(y - t) < g.TONGUE_W / 2)) for t in tips]
    for s in toes:
        add[3 * s + 2] += K_TIP
        load[3 * s + 2] += K_TIP * g.FIT
    w = pypardiso.spsolve((k + sp.diags(add)).tocsr(), load).reshape(-1, 3)
    sq = 1 - (drawn + w[n, 2]) / GASKET_T
    push = float((spring * GASKET_T * sq).sum())
    pull = [K_STUD * float(w[s, 2].clip(min=0).sum()) for s in studs]
    tip = [K_TIP * float((w[s, 2] - g.FIT).sum()) for s in toes]
    s6 = np.einsum("ij,ej->ei", stress, w.reshape(-1)[dof])
    vm = np.sqrt(0.5 * ((s6[:, 0] - s6[:, 1]) ** 2 + (s6[:, 1] - s6[:, 2]) ** 2
                        + (s6[:, 2] - s6[:, 0]) ** 2) + 3 * (s6[:, 3:] ** 2).sum(1))
    limit = design("tensile_ult_mpa") / 3
    ok = True

    def line(good, text):
        nonlocal ok
        ok &= bool(good)
        print(f"{'PASS' if good else 'FAIL'}  {name}: {text}")
    i, j = int(sq.argmin()), int(sq.argmax())
    line(sq[i] >= SQUEEZE[0] and sq[j] <= SQUEEZE[1],
         f"gasket squeeze {sq[i]:.0%} (X {x[n[i]]:.0f}, Y {y[n[i]]:.0f}) to {sq[j]:.0%} "
         f"(X {x[n[j]]:.0f}, Y {y[n[j]]:.0f})")
    line(max(pull) < screw_n, f"largest fastener load {max(pull) / LBF:.1f} lbf "
                              f"({max(pull):.0f} N) of {screw_n / LBF:.0f} lbf")
    top = float(np.percentile(vm, 99.5))
    line(top < limit, f"stress, 99.5 % of bricks: {top / PSI:.0f} psi ({top:.1f} MPa) of "
                      f"{limit / PSI:.0f} ({limit:.1f}), FOS 3")
    print(f"      gasket {area_len / 25.4:.1f} in long pushes {push / LBF:.1f} lbf ({push:.0f} N); "
          f"hatch rises at most {w[:, 2].max() / 25.4:.3f} in ({w[:, 2].max():.2f} mm)"
          + ("; tongues " + ", ".join(f"{t / LBF:.1f}" for t in tip) + " lbf" if tip else ""))
    return ok


def main() -> int:
    e = g.SEAM_GAP / 2
    box = (g.SEAM[0] + e, g.SEAM[1] - e, g.SEAM[2] + e, g.SEAM[3] - e)
    ok = bow("pack hatch", trimesh.load(g.OUT / "pack_hatch.stl"), (0, 0, 0), box, g.LIFT, g.gap,
             2 * (box[1] - box[0] + box[3] - box[2]), [(g.EAR_X, s, 4.5) for s in g.EAR_Y],
             g.TONGUE_Y, g.SEAM[1] + 1, STUD_WORK)
    x1, y0, y1 = m.h.HATCH_X - m.SEAM, m.h.HATCH_Y0 + m.SEAM, m.h.HATCH_Y1 - m.SEAM
    ok &= bow("Bay A hatch", trimesh.load(g.OUT / "bay_a_hatch_cover.stl"), (0, 90.0, -20.0),
              (-x1, x1, y0, y1), (-m.LEDGE_X, m.LEDGE_X, *m.LEDGE_Y),
              lambda x, y: np.full(len(x), m.GAP), 2 * (2 * x1 + y1 - y0),
              [(x, y, 2.5) for x, y in m.hatch_fastener_xy()], (), 0.0, m.SCREW_N)
    if "--fig" in sys.argv:
        figure()
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
