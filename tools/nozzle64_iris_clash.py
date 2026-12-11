"""Flap vs unison ring / throat / neighbour-flap interference over the nozzle stroke.

S5 F1 check (2026-12-06).  Usage: ``nozzle64_iris_clash.py <dir> <F0|F1>``, where <dir> holds
nz_<L>_{ring,flap,flap_seal,throat}.stl rendered from nacelle_nozzle_iris_64mm.scad with
-D P64_NOZ_LAYOUT and -D NZ_PART.  Poses: ring rotated -23.75 deg x f (ear psi 292.5 -> 268.75);
flap angle solved from the cam (pin radius linear in f; TAB_X / TAB_Z as the SCAD echoes them).

Author: Claude (Claude Opus 5.5, Anthropic) under the direction of Stab-Rabbit-coding, per
AGENTS.md AI attribution.  License: CERN-OHL-W-2.0 (SPDX-License-Identifier: CERN-OHL-W-2.0)
"""
import math
import sys

import manifold3d as m3
import numpy as np
import trimesh

W, L = sys.argv[1], sys.argv[2]
TAB = {"F0": (3.18528, 7.16272), "F1": (2.75938, 7.06192)}[L]
RH, HZ, RC, TH = 34.5, 15.0, 36.0, 23.75
RO = {"F0": 38.0, "F1": 37.5}[L]


def man(f):
    t = trimesh.load(f)
    return m3.Manifold(m3.Mesh(t.vertices.astype(np.float32), t.faces.astype(np.uint32)))


ring, throat = man(f"{W}/nz_{L}_ring.stl"), man(f"{W}/nz_{L}_throat.stl")
fl = [man(f"{W}/nz_{L}_flap.stl"), man(f"{W}/nz_{L}_flap_seal.stl")]


def phi_of(f):
    target = RC + f * (RO - RC)

    def g(p):
        return RH + TAB[0] * math.cos(math.radians(p)) - TAB[1] * math.sin(math.radians(p)) - target
    lo, hi = -30.0, 40.0
    for _ in range(80):
        mid = (lo + hi) / 2
        if g(lo) * g(mid) <= 0:
            hi = mid
        else:
            lo = mid
    return (lo + hi) / 2


for f in np.linspace(0, 1, 9):
    phi = phi_of(f)
    r = ring.rotate([0, 0, -TH * f])   # ear psi 292.5 -> 268.75
    vr = vt = vf = 0.0
    flaps = []
    for i in range(8):
        x = fl[i % 2].rotate([0, -phi, 0]).translate([RH, 0, HZ]).rotate([0, 0, i * 45])
        flaps.append(x)
        vr += (x ^ r).volume()
        vt += (x ^ throat).volume()
    for i in range(8):   # neighbour flaps
        vf += (flaps[i] ^ flaps[(i + 1) % 8]).volume()
    print(f"{L} f {f:.3f} phi {phi:6.2f}  flap^ring {vr:7.3f}  flap^throat {vt:7.3f}  "
          f"flap^flap {vf:7.3f} mm3")
