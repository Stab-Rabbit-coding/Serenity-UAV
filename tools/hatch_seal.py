#!/usr/bin/env python3
"""hatch_seal.py -- shared geometry for the hidden gaskets under the two roof hatches (mm).

Owner, 2026-12-27: hidden soft gasket.  Both hatches use the same strip, 1/16 x 3/32 in soft
closed-cell silicone [REF-MAT-021].  Imported by generate_pack_hatch.py and gen_bay_a_fwd_mounts.py.

Usage:   library only
Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP
AI note: Written by Claude Opus 5.6 (Anthropic) under the author's direction, 2026-12-27.
         ENGINEERING REVIEW REQUIRED.
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""
from __future__ import annotations

import numpy as np
import trimesh


def hslab(xs, ys, cells, top, bot):
    """Closed mesh between two height fields given at the grid nodes, over the marked cells."""
    n = len(ys)
    i, j = np.nonzero(cells)
    q = np.stack([i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1], 1)
    gx, gy = np.meshgrid(xs, ys, indexing="ij")
    m = gx.size
    v = np.vstack([np.stack([gx, gy, z], 2).reshape(-1, 3) for z in (top, bot)])
    t = np.vstack([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
    e = np.vstack([q[:, [a, (a + 1) % 4]] for a in range(4)])
    own = {tuple(k) for k in e}
    e = np.array([k for k in map(tuple, e) if k[::-1] not in own])
    side = np.vstack([np.stack([e[:, 1], e[:, 0], e[:, 0] + m], 1),
                      np.stack([e[:, 1], e[:, 0] + m, e[:, 1] + m], 1)])
    s = trimesh.Trimesh(v, np.vstack([t, t[:, ::-1] + m, side]))
    s.remove_unreferenced_vertices()
    return s


def roof_faces(hull, xs, ys):
    """Height of the outer and the inner face of the roof at every grid node."""
    gx, gy = np.meshgrid(xs, ys, indexing="ij")
    o = np.stack([gx.ravel() + 0.003, gy.ravel() + 0.007, np.full(gx.size, 400.0)], 1)
    loc, ray, _ = hull.ray.intersects_location(o, np.tile([0, 0, -1.0], (gx.size, 1)))
    outer, under = np.full(gx.size, -1e9), np.full(gx.size, -1e9)
    order = np.lexsort((-loc[:, 2], ray))
    ray, z = ray[order], loc[order, 2]
    first = np.flatnonzero(np.r_[True, ray[1:] != ray[:-1]])
    outer[ray[first]] = z[first]
    second = first + 1
    second = second[(second < len(ray)) & (ray[np.minimum(second, len(ray) - 1)] == ray[first])]
    under[ray[second]] = z[second]
    return outer.reshape(gx.shape), under.reshape(gx.shape)


def ramp(z, xs, ys, steepest):
    """The highest surface under z that is nowhere steeper than this along X and Y."""
    z = z.copy()
    for axis, at in ((0, xs), (1, ys)):
        w = np.moveaxis(z, axis, 0)
        d = np.diff(at) * steepest[axis]
        for i in range(1, len(at)):
            w[i] = np.minimum(w[i], w[i - 1] + d[i - 1])
        for i in range(len(at) - 2, -1, -1):
            w[i] = np.minimum(w[i], w[i + 1] + d[i])
    return z
