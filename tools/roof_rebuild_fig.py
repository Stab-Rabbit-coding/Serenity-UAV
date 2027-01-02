#!/usr/bin/env python3
"""roof_rebuild_fig.py -- picture of the dorsal roof before and after the rebuild (WBS GPS-SEAT).

Top views are shaded from the real meshes (published hull, and generate_roof_rebuild.rebuild() with
both lids on); the two sections are cut from the same meshes.

Usage:   python3 tools/roof_rebuild_fig.py   (docs/figures/roof_rebuild.png)
Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP
AI note: Written by Claude Opus 5.6 (Anthropic) under the author's direction, 2027-01-02.
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""
from __future__ import annotations

import matplotlib
import numpy as np
import trimesh

import generate_roof_rebuild as roof
import winch_packaging_fit as wp

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

IN = 25.4


def shade(mesh: trimesh.Trimesh, step: float = 0.4):
    xs, ys = np.arange(-66, 66, step), np.arange(338, 430, step)
    x, y = np.meshgrid(xs, ys)
    o = np.c_[x.ravel() + 0.01, y.ravel() + 0.01, np.full(x.size, 300.0)]
    hit, idx, _ = mesh.ray.intersects_location(o, np.tile([0, 0, -1.0], (len(o), 1)))
    z = np.full(x.size, 180.0)
    np.maximum.at(z, idx, hit[:, 2])
    gy, gx = np.gradient(z.reshape(x.shape), step)
    n = np.dstack([-gx, -gy, np.ones_like(gx)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    return np.clip(n @ np.array([0.45, -0.45, 0.77]), 0, 1)


def cut(ax, mesh, axis, at, color, label=None, mirror=False):
    o, n = np.zeros(3), np.zeros(3)
    o[axis], n[axis] = at, 1.0
    s = mesh.section(plane_origin=o, plane_normal=n)
    for e in (s.discrete if s is not None else []):
        a = e[:, 1 - axis] / IN
        ax.fill(-a if mirror else a, e[:, 2] / IN, fc=color, ec=color, lw=0.8, alpha=0.75,
                label=label)
        label = None


def main() -> None:
    old = wp.load_hull()
    new = roof.rebuild(old)
    lid = roof.to_mesh(roof.lid())
    both_lids = roof.to_mesh(roof.both(roof.lid()))
    board, module = (roof.to_mesh(m) for m in roof.board())
    fig, ax = plt.subplots(2, 2, figsize=(14, 11))
    ext = [-66 / IN, 66 / IN, 430 / IN, 338 / IN]
    for a, m, t in ((ax[0, 0], old, "Before: round pockets cut through the canonical roof"),
                    (ax[0, 1], trimesh.util.concatenate([new, both_lids]),
                     "After: canonical roof, GPS lids outlined")):
        a.imshow(shade(m), cmap="gray", vmin=0, vmax=1, extent=ext)
        a.set_title(t)
        a.set_xlabel("in, starboard (-) to port (+)")
        a.set_ylabel("in aft of the bow datum")
    o, u, v, _ = roof.frame()
    hu, hv = roof.OPEN_HALF, roof.OPEN_HALF + roof.LEDGE
    c = np.array([o + a * hu * u + b * hv * v
                  for a, b in ((1, 1), (1, -1), (-1, -1), (-1, 1), (1, 1))])
    for s in (1, -1):
        ax[0, 1].plot(s * c[:, 0] / IN, c[:, 1] / IN, color="#d9480f", lw=1.8)
        ax[0, 1].axvline(s * roof.ROOF_EDGE_X / IN, color="#1c7ed6", lw=1, ls="--")
    ax[0, 1].text(0, 429 / IN, "dashed: roof edge", color="#1c7ed6", ha="center", va="bottom")
    a = ax[1, 0]
    cut(a, new, 1, roof.SEAT[1], "#495057", "hull")
    cut(a, lid, 1, roof.SEAT[1], "#d9480f", "lid, no carbon fiber")
    cut(a, board, 1, roof.SEAT[1], "#2b8a3e", "GPS board (size assumed)")
    cut(a, module, 1, roof.SEAT[1], "#d8b365", "SAM-M10Q")
    a.set_title(f"Section at {roof.SEAT[1] / IN:.2f} in: port GPS, tilted with the roof")
    a = ax[1, 1]
    cut(a, new, 1, roof.SCREW_Y[0], "#495057", "hull and rib")
    f = roof.ROOT / "airframe/stls/fuselage/cargo/cargo_node_hanger_fwd.stl"
    cut(a, trimesh.load(f), 1, roof.SCREW_Y[0], "#7048e8", "node hanger", mirror=True)
    a.set_title(f"Section at {roof.SCREW_Y[0] / IN:.2f} in: light rib, screws from below")
    for a in ax[1]:
        a.set_xlim(0, 2.9)
        a.set_ylim(8.0, 9.8)
        a.set_aspect("equal")
        a.legend(loc="lower left", frameon=False)
        a.set_xlabel("in to port of the centerline")
        a.set_ylabel("in, hull Z")
    fig.suptitle("Dorsal roof rebuild, WBS GPS-SEAT. ENGINEERING REVIEW REQUIRED")
    fig.tight_layout()
    fig.savefig(roof.ROOT / "docs/figures/roof_rebuild.png", dpi=110)


if __name__ == "__main__":
    main()
