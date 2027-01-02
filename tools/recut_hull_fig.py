#!/usr/bin/env python3
"""recut_hull_fig.py -- pictures of the recut forward hull (sprint S48, WBS TEDF-10).

Shaded from the real meshes: the belly with its panel out and in, the head and cargo roof with the
covers out, and a section through one belly panel screw.

Usage:   python3 tools/recut_hull_fig.py   (docs/figures/recut_forward_hull.png, about 30 s)
Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP
AI note: Written by Claude Opus 5.6 (Anthropic) under the author's direction, 2027-01-02.
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""
from __future__ import annotations

import matplotlib
import numpy as np
import trimesh

import recut_forward_hull as recut

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

IN = 25.4
OUT = recut.ROOT / "docs/figures/recut_forward_hull.png"


def shade(mesh: trimesh.Trimesh, y0: float, y1: float, up: int, step: float = 0.5):
    """Plan view from above (up = 1) or below (up = -1), starboard on the left in both."""
    x: np.ndarray
    y: np.ndarray
    x, y = np.meshgrid(np.arange(-82, 82, step), np.arange(y0, y1, step))
    o = np.c_[x.ravel() + 0.01, y.ravel() + 0.01, np.full(x.size, 130.0 + up * 190.0)]
    hit, idx, _ = mesh.ray.intersects_location(o, np.tile([0, 0, -float(up)], (len(o), 1)),
                                               multiple_hits=False)
    z = np.full(x.size, np.nan)
    z[idx] = up * hit[:, 2]
    gy, gx = np.gradient(z.reshape(x.shape), step)
    n = np.dstack([-gx, -gy, np.ones_like(gx)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    return np.clip(n @ np.array([0.45, -0.45, 0.77]), 0, 1)


def main() -> None:
    hull, lid = trimesh.load_mesh(recut.OUT), trimesh.load_mesh(recut.PANEL_OUT)
    both = trimesh.util.concatenate([hull, lid])
    fig, ax = plt.subplots(2, 2, figsize=(14, 14))
    for a, m, y0, y1, up, t in (
            (ax[0, 0], hull, 285.0, 434.0, -1, "Belly from below, panel out (starboard at left)"),
            (ax[0, 1], both, 285.0, 434.0, -1, "Belly from below, panel in, steps engraved"),
            (ax[1, 0], hull, 40.0, 434.0, 1, "Roof from above, covers out")):
        a.imshow(shade(m, y0, y1, up), cmap="gray", vmin=0, vmax=1,
                 extent=[-82 / IN, 82 / IN, y1 / IN, y0 / IN])
        a.set_title(t)
        a.set_xlabel("in, starboard (-) to port (+)")
        a.set_ylabel("in aft of the bow datum")
    s, a = recut.screws()[1], ax[1, 1]
    for m, color, label in ((hull, "#495057", "hull"), (lid, "#d9480f", "belly panel")):
        cut = m.section(plane_origin=[0, s.y, 0], plane_normal=[0, 1, 0])
        frame = np.array([[1.0, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, s.y], [0, 0, 0, 1]])
        flat, _ = cut.to_2D(to_2D=frame)
        a.fill([], [], fc=color, label=label)
        for p in flat.polygons_full:
            a.fill(*(np.array(p.exterior.coords).T / IN), fc=color, ec=color, lw=0.5)
            for h in p.interiors:
                a.fill(*(np.array(h.coords).T / IN), fc="white", ec=color, lw=0.5)
    a.axvline(s.x / IN, color="#1c7ed6", ls="--", lw=1, label="#4-40 screw, nut in the pocket")
    a.set_xlim(1.1, 2.4)
    a.set_ylim(3.0, 4.0)
    a.set_aspect("equal")
    a.legend(loc="upper left", frameon=False)
    a.set_title(f"Section at a port screw, {s.y / IN:.2f} in aft; the gap holds the gasket")
    a.set_xlabel("in to port of the centerline")
    a.set_ylabel("in, hull Z")
    fig.suptitle("Recut forward hull, WBS TEDF-10 (S48). ENGINEERING REVIEW REQUIRED")
    fig.tight_layout()
    fig.savefig(OUT, dpi=100)


if __name__ == "__main__":
    main()
