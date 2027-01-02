#!/usr/bin/env python3
"""belly_land_fe.py -- does the hull's land hold a belly panel screw when the winch line breaks?

One screw of each kind (side, forward end, aft end) of `recut_forward_hull.py`, pulled straight
down on its nut seat with the line-break load of `belly_panel_fastener_load.py` x 1.5.  A piece of
the recut hull around the screw becomes 0.5 mm (0.02 in) bricks (the brick of brief_h5_fe.py:
linear, static, isotropic, build-axis knockdown ASSUMED), held where the piece is cut from the
hull.  Judged on the 99.5th percentile within 0.8 in (20 mm) of the screw; the top 0.5 % sits at
the brick corners under the nut.  The hand check in recut_forward_hull.py seat_stress() covers the
side ribs on their own.
Limits:  the cut faces are held rigid; one screw takes its full share; no creep, no fatigue.
         A pull test on a printed corner closes this, not the tool.

Needs:   manifold3d, pypardiso, shapely; the recut hull unpacked (airframe/stls/fuselage).
Usage:   python3 tools/belly_land_fe.py           (about 40 s; exit 1 on a FAIL)
Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP
AI note: Written by Claude Opus 5.6 (Anthropic) under the author's direction, 2027-01-02.
         ENGINEERING REVIEW REQUIRED.
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import scipy.sparse as sp
import shapely
import trimesh

sys.path.insert(0, str(Path(__file__).resolve().parent))
import brief_h5_fe as fe  # noqa: E402
import recut_forward_hull as recut  # noqa: E402
from brief_h5_pack_access import section  # noqa: E402
from roof_rebuild_strength import LIMIT, PSI  # noqa: E402

panel = recut.panel
STEP, REACH, TOP = 0.5, 32.0, 104.0            # brick, half width of the piece, its top (mm)
SEAT_Z = recut.LO + recut.PAD_T - recut.NUT_DEEP
SEATS = {"side": recut.screws()[1], "forward end": recut.screws()[5], "aft port": recut.screws()[7],
         "aft stbd": recut.screws()[8]}


def pull(hull, screw: recut.Screw, force: float) -> tuple[float, float, float, list[float]]:
    """(p99.5 MPa, max MPa, sag mm, where the max is) for `force` N down on one nut seat."""
    from pypardiso import PyPardisoSolver
    h, x0, y0 = STEP / 2, screw.x, screw.y
    y1 = min(y0 + REACH, 434.5)
    piece = recut.roof.to_mesh(hull ^ recut.box(x0 - REACH - 2, x0 + REACH + 2, y0 - REACH - 2,
                                                y1 + 2, 70, TOP + 2))
    x = np.arange(x0 - REACH, x0 + REACH, STEP) + h
    y = np.arange(y0 - REACH, y1, STEP) + h
    z = np.arange(panel.OUT_Z, TOP, STEP) + h
    gx: np.ndarray
    gz: np.ndarray
    gx, gz = np.meshgrid(x, z, indexing="ij")
    v: np.ndarray = np.zeros((len(x), len(y), len(z)), bool)
    for j, at_y in enumerate(y):
        if piece.section([0, 1, 0], [0, at_y + 0.013, 0]) is not None:
            v[:, j] = shapely.contains_xy(section(piece, at_y + 0.013), gx, gz)
    v = fe.largest(v)
    fe.DX = fe.DY = fe.DZ = STEP
    ke, sb = fe.brick()
    e = np.array(np.nonzero(v)).T
    cor = np.array([(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)])
    shape = tuple(len(a) + 1 for a in (x, y, z))
    raw = np.ravel_multi_index(tuple((e[:, None] + cor).transpose(2, 0, 1)), shape)
    used, con = np.unique(raw, return_inverse=True)
    con, n = con.reshape(raw.shape), len(used)
    p = np.array(np.unravel_index(used, shape)).T * STEP + [x[0] - h, y[0] - h, z[0] - h]
    dof = (con[:, :, None] * 3 + np.arange(3)).reshape(len(con), 24)
    kk = sp.coo_matrix((np.tile(ke.ravel(), len(con)),
                        (np.repeat(dof, 24, 1).ravel(), np.tile(dof, 24).ravel())),
                       shape=(3 * n, 3 * n)).tocsr()
    lo, hi = p.min(0), p.max(0)
    held = ((p[:, 0] <= lo[0]) | (p[:, 0] >= hi[0]) | (p[:, 1] <= lo[1]) | (p[:, 2] >= hi[2])
            | ((p[:, 1] >= hi[1]) & (y1 < 434.5)))             # the hull's own aft edge is free
    free = np.nonzero(np.repeat(~held, 3))[0]
    near = np.hypot(p[:, 0] - x0, p[:, 1] - y0)
    level = p[:, 2][np.argmin(np.abs(p[:, 2] - SEAT_Z))]
    on = (near < screw.nut() / 2) & (np.abs(p[:, 2] - level) < 0.1)
    f = np.zeros((n, 3))
    f[on, 2] = -force / on.sum()
    solver = PyPardisoSolver(mtype=2)
    u = np.zeros(3 * n)
    u[free] = solver.solve(sp.triu(kk[free][:, free], format="csr"), f.ravel()[free])
    solver.free_memory(everything=True)
    s = u[dof] @ sb.T
    vm = np.sqrt(0.5 * ((s[:, 0] - s[:, 1]) ** 2 + (s[:, 1] - s[:, 2]) ** 2
                        + (s[:, 2] - s[:, 0]) ** 2) + 3 * (s[:, 3:] ** 2).sum(1))
    here = np.hypot(x[e[:, 0]] - x0, y[e[:, 1]] - y0) < 20
    i = int(np.argmax(np.where(here, vm, 0)))
    return (float(np.percentile(vm[here], 99.5)), float(vm[i]), float(-u[2::3][on].mean()),
            [float(x[e[i, 0]]), float(y[e[i, 1]]), float(z[e[i, 2]])])


def main() -> int:
    """Print one line per kind of screw."""
    force = panel.per_fastener(0.0, panel.F_LINE_BREAK) * panel.FOS
    print(f"pull per screw {force / 4.44822:.1f} lbf ({force:.0f} N): line break x {panel.FOS}")
    hull, bad = recut.roof.to_man(trimesh.load_mesh(recut.OUT)), 0
    for name, screw in SEATS.items():
        p995, top, sag, at = pull(hull, screw, force)
        bad += p995 > LIMIT
        print(f"  {'PASS' if p995 <= LIMIT else 'FAIL'}  {name:12s} {p995 * PSI:6,.0f} psi "
              f"({p995:.1f} MPa) of {LIMIT * PSI:,.0f} ({LIMIT:.0f}); worst brick {top:.0f} MPa at "
              f"{at}; sags {sag / 25.4:.4f} in ({sag:.2f} mm)", flush=True)
    print("belly_land_fe:", "FAIL" if bad else "PASS")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
