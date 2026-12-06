#!/usr/bin/env python3
"""mesh_field.py -- fast signed distance from points to a closed mesh, for search loops.

trimesh's exact signed_distance costs milliseconds per point, too slow for a differential-
evolution search that asks for thousands of points per candidate.  This builds, once, a k-d tree
over the face centroids of the mesh subdivided to edges <= MAX_EDGE, takes the K_SIGN faces with
the nearest centroids, measures the exact point-to-triangle distance to each, and signs it by the
outward normal of the exactly-nearest face(s) (the nearest CENTROID alone gets the sign wrong just
past a convex edge).  Zero-volume sheets (OpenSCAD's manifold backend leaves some on coplanar
cuts) are dropped first: a sheet has normals both ways and would flip signs.

Accuracy: exact whenever the true nearest face is among the K_SIGN candidates; otherwise it can
over-read by up to about the centroid spacing, bounded here as err_mm = MAX_EDGE / 2.
`tools/tests/test_mesh_field.py` checks distance and sign against trimesh's exact signed distance.
Callers gating a wall subtract `err_mm` to stay conservative.

Distances are capped at +/-CAP (6 mm): every gate here is a few mm, and an uncapped k-d search
from a far point visits most of the tree.

Sign convention: POSITIVE OUTSIDE the mesh (a clearance), negative inside (a clash).  This is the
opposite of trimesh.proximity.signed_distance.

Needs:  numpy, scipy, trimesh.  Library module (no command line).

Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP (GitHub Stab-Rabbit-coding) -- owner direction.
AI note: Tool by Claude (Claude Opus 5.5, Anthropic), 2026-12-05, per AGENTS.md sec. 3.
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""

from __future__ import annotations

import numpy as np
import trimesh
from scipy.spatial import cKDTree

MAX_EDGE = 0.15  # mm
K_SIGN = 16  # candidate faces per point (nearest centroids)
CAP = 6.0  # mm: beyond this the distance reads +/-CAP (sign by containment)


def closest_on_triangles(tri: np.ndarray, p: np.ndarray) -> np.ndarray:
    """Closest point on each triangle tri[n, 3, 3] to p[n, 3] (Ericson, Real-Time Collision
    Detection, 2005, sec. 5.1.5, region tests), vectorised."""
    a, b, c = tri[:, 0], tri[:, 1], tri[:, 2]
    ab, ac, ap = b - a, c - a, p - a
    dot = lambda x, y: np.einsum("ij,ij->i", x, y)  # noqa: E731
    d1, d2 = dot(ab, ap), dot(ac, ap)
    bp, cp_ = p - b, p - c
    d3, d4 = dot(ab, bp), dot(ac, bp)
    d5, d6 = dot(ab, cp_), dot(ac, cp_)
    va, vb, vc = d3 * d6 - d5 * d4, d5 * d2 - d1 * d6, d1 * d4 - d3 * d2
    with np.errstate(divide="ignore", invalid="ignore"):
        den = va + vb + vc
        v, w = vb / den, vc / den
        out = a + ab * v[:, None] + ac * w[:, None]  # face interior
        # edge BC
        wbc = (d4 - d3) / ((d4 - d3) + (d5 - d6))
        m = (va <= 0) & (d4 - d3 >= 0) & (d5 - d6 >= 0)
        out[m] = (b + (c - b) * wbc[:, None])[m]
        # edge AC
        wac = d2 / (d2 - d6)
        m = (vb <= 0) & (d2 >= 0) & (d6 <= 0)
        out[m] = (a + ac * wac[:, None])[m]
        # edge AB
        vab = d1 / (d1 - d3)
        m = (vc <= 0) & (d1 >= 0) & (d3 <= 0)
        out[m] = (a + ab * vab[:, None])[m]
    # vertices last (they win over the edge tests above)
    m = (d6 >= 0) & (d5 <= d6)
    out[m] = c[m]
    m = (d3 >= 0) & (d4 <= d3)
    out[m] = b[m]
    m = (d1 <= 0) & (d2 <= 0)
    out[m] = a[m]
    return out


class MeshField:
    """Signed distance (positive outside) to `mesh`, cropped to `box` [[x0,y0,z0],[x1,y1,z1]]."""

    def __init__(self, mesh: trimesh.Trimesh, box=None, max_edge: float = MAX_EDGE):
        parts = [c for c in trimesh.graph.split(mesh, only_watertight=False)
                 if abs(c.volume) > 1e-3]
        m: trimesh.Trimesh = (trimesh.util.concatenate(parts)  # type: ignore[assignment]
                              if parts else mesh)
        self.whole = m if m.is_watertight else None  # before the crop: signs far points
        if box is not None:
            lo, hi = np.asarray(box[0], float), np.asarray(box[1], float)
            # keep every face whose bounding box meets the crop box, so a large face crossing it
            # with no vertex inside is not lost
            tv = m.triangles
            keep = np.all((tv.min(axis=1) <= hi) & (tv.max(axis=1) >= lo), axis=1)
            if not np.any(keep):
                raise ValueError("no faces in the crop box")
            m = trimesh.Trimesh(m.vertices, m.faces[keep], process=False)
        v, f = trimesh.remesh.subdivide_to_size(m.vertices, m.faces, max_edge=max_edge)
        sm = trimesh.Trimesh(v, f, process=False)
        self.tris = sm.triangles
        self.centres = sm.triangles_center
        self.normals = sm.face_normals
        self.tree = cKDTree(self.centres)
        self.err_mm = max_edge / 2

    def __call__(self, pts: np.ndarray, chunk: int = 20000) -> np.ndarray:
        pts = np.asarray(pts, float).reshape(-1, 3)
        out = np.empty(len(pts))
        for s in range(0, len(pts), chunk):
            out[s:s + chunk] = self._eval(pts[s:s + chunk])
        return out

    def _eval(self, pts: np.ndarray) -> np.ndarray:
        n = len(pts)
        q, i = self.tree.query(pts, k=K_SIGN, distance_upper_bound=CAP + self.err_mm)
        far = ~np.isfinite(q[:, 0])
        out = np.empty(n)
        if np.any(far):  # nothing within CAP: report the cap, signed by containment
            if self.whole is None:
                raise ValueError("points beyond CAP need a watertight mesh to sign")
            out[far] = np.where(self.whole.contains(pts[far]), -CAP, CAP)
        near = ~far
        if not np.any(near):
            return out
        pn, i = pts[near], i[near]
        i = np.where(i >= len(self.tris), i[:, :1], i)  # pad missing neighbours with the nearest
        m = len(pn)
        cp = closest_on_triangles(self.tris[i.ravel()], np.repeat(pn, K_SIGN, 0))
        d = np.linalg.norm((np.repeat(pn, K_SIGN, 0) - cp).reshape(m, K_SIGN, 3), axis=2)
        dmin = d.min(1)
        # Sign: among the candidates whose exact closest point is (to 1e-6 mm) the nearest, take the
        # most decisive plane test.  Past a convex edge both adjacent faces share the edge point and
        # both say outside; inside a concave edge both say inside; a face interior is unambiguous.
        s = np.einsum("ikj,ikj->ik", pn[:, None, :] - self.centres[i], self.normals[i])
        s = np.where(d <= dmin[:, None] + 1e-6, s, 0.0)
        pick = s[np.arange(m), np.argmax(np.abs(s), axis=1)]
        out[near] = np.minimum(np.where(pick >= 0, dmin, -dmin), CAP)
        return out
