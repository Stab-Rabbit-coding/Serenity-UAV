#!/usr/bin/env python3
"""nozzle64_cfd/post.py -- flap wall pressure from a solved case vs the 1-D model.

Reads the latest time's p (kinematic, Pa/rho) on the 'flap' patch and the face centres
(postProcess -func writeCellCentres), converts to Pa, integrates the per-flap hinge moment and
resultant (axisymmetric, /8), and compares with the 1-D Delta-p = q_e [1 - (A_e/A)^2].
Usage: python3 post.py CASE_DIR   (prints JSON).  License: MIT.
"""
import json
import math
import os
import re
import sys

import numpy as np

case = sys.argv[1]
RHO = 1.225
cj = json.load(open(os.path.join(case, "case.json")))
t = max((d for d in os.listdir(case) if re.fullmatch(r"[0-9.]+", d) and d != "0"), key=float)


def patch_field(name, vec=False):
    txt = open(os.path.join(case, t, name)).read()
    blk = txt[txt.index("flap"):]
    m = re.search(r"value\s+nonuniform\s+List<(\w+)>\s*\n?(\d+)\s*\(", blk)
    n = int(m.group(2))
    body = blk[m.end():]
    if vec:
        vals = re.findall(r"\(([-\d.eE+]+) ([-\d.eE+]+) ([-\d.eE+]+)\)", body)[:n]
        return np.array([[float(a) for a in v] for v in vals])
    return np.array([float(v) for v in body.split(")")[0].split()[:n]])


C = None
pm = os.path.join(case, "constant/polyMesh")


def _list(path):
    txt = open(path).read()
    i = txt.index("(", txt.index("\n", txt.index("}")))
    return txt, i


def _grab(pattern, text):
    """First capture group of pattern in text; a miss means the case files are malformed."""
    m = re.search(pattern, text)
    if m is None:
        raise SystemExit(f"post.py: pattern {pattern!r} not found in the case files")
    return m.group(1)


bnd = open(os.path.join(pm, "boundary")).read()
fb = bnd[bnd.index("flap"):]
nF = int(_grab(r"nFaces\s+(\d+)", fb))
s0 = int(_grab(r"startFace\s+(\d+)", fb))
pt = open(os.path.join(pm, "points")).read()
NUM = r"([-\d.eE+]+)"
pts = np.array([[float(a) for a in v] for v in re.findall(rf"\({NUM} {NUM} {NUM}\)", pt)])
ft = open(os.path.join(pm, "faces")).read()
faces = re.findall(r"\d+\(([\d ]+)\)", ft)
C = np.array([pts[[int(k) for k in faces[s0 + j].split()]].mean(axis=0) for j in range(nF)])
ow = open(os.path.join(pm, "owner")).read()
ow = ow[ow.index("(", ow.index("\n", ow.rindex("}"))) + 1:]
owner = np.array(ow.split(")")[0].split(), dtype=int)
pt_txt = open(os.path.join(case, t, "p")).read()
pi = pt_txt[pt_txt.index("internalField"):]
n_c = int(_grab(r"List<scalar>\s*\n?(\d+)", pi))
pv = np.array(pi[pi.index("(") + 1:].split(")")[0].split()[:n_c], dtype=float)
p = pv[owner[s0:s0 + nF]] * RHO   # wall-adjacent cell pressure (zeroGradient wall)
x = C[:, 0]
r = np.hypot(C[:, 1], C[:, 2])
o = np.argsort(x)
x, r, p = x[o], r[o], p[o]
s = np.concatenate([[0.0], np.cumsum(np.hypot(np.diff(x), np.diff(r)))])
s += math.hypot(x[0] - cj["x1"], r[0] - cj["rh"])
ds = np.gradient(s)
f = p * 2 * math.pi * r * ds
F, M = f.sum() / 8, (f * s).sum() / 8
a_e = math.pi * cj["re"] ** 2
dp1 = cj["q_e"] * (1 - (a_e / (math.pi * r ** 2)) ** 2)
f1 = dp1 * 2 * math.pi * r * ds
out = {"time": t, "F_flap_N": F, "M_flap_Nmm": M * 1000, "s_cp_mm": (f * s).sum() / f.sum() * 1000,
       "F_1D_N": f1.sum() / 8, "M_1D_Nmm": (f1 * s).sum() / 8 * 1000,
       "p_hinge_Pa": float(p[0]), "p_1D_hinge_Pa": float(dp1[0]), "p_max_Pa": float(p.max()),
       "s_mm": [round(float(v) * 1000, 4) for v in s],
       "r_mm": [round(float(v) * 1000, 4) for v in r],
       "p_cfd_Pa": [round(float(v), 2) for v in p], "p_1d_Pa": [round(float(v), 2) for v in dp1],
       "profile": [[round(float(a) * 1000, 2), round(float(b), 1), round(float(c), 1)]
                   for a, b, c in zip(s[::6], p[::6], dp1[::6])]}
print(json.dumps(out))
