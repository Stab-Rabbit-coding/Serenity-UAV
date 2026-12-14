#!/usr/bin/env python3
"""nacelle64_voxel_walls.py -- thin-wall screen of the 64 mm pod by voxel morphology (WBS 2884).

The ray method could not settle "< 2.0 mm walls made by another cut" (rays graze window edges).
Here each candidate zone is cropped from the published pod (un-baked to nacelle-local), voxelised
at 0.1 mm and filled; a morphological opening with a ball of radius t/2 keeps every voxel that a
ball of diameter t can reach; the rest is thinner than t.  Reported per cluster: volume, location
and 2 x the largest inscribed radius in it (its local thickness).

LIMITS: the opening also shaves convex 90 deg corners (window rims), so small rim clusters can be
corner artifacts; clusters on the crop azimuths are crop artifacts.  A screen, not a release
check: the service bureau's DFM remains the release check.

Usage: python3 tools/nacelle64_voxel_walls.py [stbd|port]
Author: Claude (Anthropic, Claude Opus 5.5) for S. Griffing, 2026-12-14.
License: MIT (SPDX-License-Identifier: MIT)
"""

import sys

import manifold3d as m3
import numpy as np
import trimesh
from scipy import ndimage

sys.path.insert(0, "tools")
from nacelle_hw_mass_harness import unbake  # noqa: E402

side = sys.argv[1] if len(sys.argv) > 1 else "stbd"
pod = unbake(
    trimesh.load_mesh(f"airframe/stls/nacelles/nacelle_{side}_64mm.stl", force="mesh"),
    f"Nacelle64_{side.capitalize()}",
)
M = m3.Manifold(m3.Mesh(pod.vertices.astype(np.float32), pod.faces.astype(np.uint32)))


def az_box(az0, az1, z0, z1, r0=28, r1=60):
    n = 24
    a = np.radians(np.linspace(az0, az1, n))
    pts = [[0, 0]] + [[r1 * np.cos(t), r1 * np.sin(t)] for t in a]
    poly = m3.CrossSection([pts]).extrude(z1 - z0).translate([0, 0, z0])
    ring = m3.Manifold.cylinder(z1 - z0 + 2, r0, r0, 96).translate([0, 0, z0 - 1])
    return poly - ring


H = 0.1


def thin_report(name, az0, az1, z0, z1):
    cut = M ^ az_box(az0, az1, z0, z1)
    mm = cut.to_mesh()
    t = trimesh.Trimesh(np.asarray(mm.vert_properties)[:, :3], np.asarray(mm.tri_verts))
    if t.volume <= 0:
        print(name, "empty")
        return
    v = t.voxelized(H).fill()
    g = v.matrix
    edt = ndimage.distance_transform_edt(g) * H
    out = []
    for tmin in (2.0, 0.8):
        r = tmin / 2
        core = edt > r
        # opening: dilate core by a ball of radius r (in voxels)
        k = int(np.ceil(r / H))
        zz, yy, xx = np.ogrid[-k:k + 1, -k:k + 1, -k:k + 1]
        ball = (xx**2 + yy**2 + zz**2) <= (r / H) ** 2
        opened = ndimage.binary_dilation(core, structure=ball) & g
        thin = g & ~opened
        # drop voxels within 0.3 mm of the crop's Z end planes (crop artifacts)
        thin[..., :int(0.3 / H)] = False
        thin[..., -int(0.3 / H):] = False
        lab, nl = ndimage.label(thin)
        sizes = ndimage.sum(thin, lab, range(1, nl + 1)) * H**3
        big = [(s, i + 1) for i, s in enumerate(sizes) if s >= 0.05]
        locs = []
        for s, i in sorted(big, reverse=True)[:4]:
            idx = np.argwhere(lab == i).mean(0)
            c = v.indices_to_points(idx[None])[0]
            az = np.degrees(np.arctan2(c[1], c[0])) % 360
            locs.append(f"{s:.2f}mm3@(az {az:.0f}, r {np.hypot(c[0], c[1]):.1f}, "
                        f"Z {c[2]:.1f}, min {2 * edt[lab == i].max():.2f}mm)")
        out.append(f"<{tmin}mm: {len(big)} regions " + "; ".join(locs))
    print(name, "|", " || ".join(out))


zones = [
    ("ESC A logic window edges", 247, 307, 64, 86),
    ("ESC B power signal edge", 35, 55, 82, 115),
    ("outboard over nav channel", 170, 190, 104, 122),
    ("inboard over OD-17", 345, 382, 68, 100),
]
for z in zones:
    thin_report(*z)
