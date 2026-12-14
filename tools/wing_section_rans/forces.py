#!/usr/bin/env python3
"""forces.py -- section Cl, Cd, Cm and wall y+ from a finished mkcase.py run (ascii fields).

Why this exists: in the Debian OpenFOAM v1912 package used here, every function object
(forceCoeffs, wallShearStress, yPlus, even residuals) aborts at start-up with
an IOstream error in its digest (hash) stream (operator<<(Ostream&, const word&)), in the
solver and in postProcess alike.  The solver itself runs.  So the wall integrals are done here
from the written mesh and fields:

  pressure  p_face = p of the owner cell (the airfoil patch is zeroGradient for p);
  shear     tau = nu * U_t / d, U_t the owner-cell velocity tangent to the face, d the
            face-to-cell-centroid normal distance (linear sub-layer; valid while y+ <~ 1,
            which this tool checks and reports; nut is 0 at the wall).

Coefficients use the case's own free stream (read from 0/U), chord from mkcase.SECTIONS,
moment about the quarter chord, nose-up positive.  Kinematic (rho = 1) like simpleFoam.

Usage: python3 tools/wing_section_rans/forces.py CASE SECTION [--time T]

Author: Claude (Claude Opus 5.5, Anthropic) under the direction of Stab-Rabbit-coding, 2026-12-14,
per AGENTS.md AI attribution.  License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mkcase import NU, SECTIONS  # noqa: E402


def _body(path: Path) -> str:
    s = path.read_text()
    return s[s.index("}", s.index("FoamFile")) + 1:]


def read_list(path: Path, key: str | None = None) -> list[str]:
    """Return the entries of an ascii OpenFOAM list (whole file, or after `key`)."""
    s = _body(path)
    if key:
        s = s[s.index(key):]
        if "nonuniform" not in s.split(";", 1)[0]:
            raise ValueError(f"{path}: {key} is uniform")
    m = re.search(r"(\d+)\s*\(", s)
    if m is None:
        raise ValueError(f"{path}: no ascii list found")
    n = int(m.group(1))
    i = m.end()
    out: list[str] = []
    depth, start = 0, i
    while len(out) < n:
        ch = s[i]
        if ch == "(":
            if depth == 0:
                start = i
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth == 0:
                out.append(s[start:i + 1])
        elif depth == 0 and not ch.isspace():
            j = i
            while not s[j].isspace() and s[j] != ")":
                j += 1
            out.append(s[i:j])
            i = j - 1
        i += 1
    return out


def vec(e: str) -> list[float]:
    return [float(x) for x in e.strip("()").split()]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("case", type=Path)
    ap.add_argument("section", choices=sorted(SECTIONS))
    ap.add_argument("--time", help="time directory (default latest)")
    a = ap.parse_args()
    pm = a.case / "constant/polyMesh"
    times = sorted((d for d in a.case.iterdir() if re.fullmatch(r"[0-9.e+-]+", d.name)
                    and d.name != "0"), key=lambda d: float(d.name))
    td = a.case / a.time if a.time else times[-1]

    pts = np.array([vec(e) for e in read_list(pm / "points")])
    faces = [[int(x) for x in e[e.index("(") + 1:-1].split()] for e in read_list(pm / "faces")]
    owner = np.array([int(x) for x in read_list(pm / "owner")])
    b = _body(pm / "boundary")
    m = re.search(r"airfoil\s*\{[^}]*nFaces\s+(\d+);[^}]*startFace\s+(\d+);", b)
    if m is None:
        sys.exit(f"{pm / 'boundary'}: no airfoil patch")
    nf, sf0 = int(m.group(1)), int(m.group(2))

    # owner-cell centroids for the wall cells: mean of the cell's face centres (area-weighted)
    wall_cells = set(owner[sf0:sf0 + nf].tolist())
    nb_path = pm / "neighbour"
    neigh = np.array([int(x) for x in read_list(nb_path)])
    acc: dict[int, list] = {c: [np.zeros(3), 0.0] for c in wall_cells}

    def fgeom(fi: int):
        p = pts[faces[fi]]
        c0 = p.mean(axis=0)
        sv = np.zeros(3)
        for k in range(len(p)):
            sv += np.cross(p[k] - c0, p[(k + 1) % len(p)] - c0)
        return c0, 0.5 * sv

    for fi in range(len(faces)):
        cs = [owner[fi]] + ([neigh[fi]] if fi < len(neigh) else [])
        hit = [c for c in cs if c in acc]
        if not hit:
            continue
        fc, sv = fgeom(fi)
        ar = float(np.linalg.norm(sv))
        for c in hit:
            acc[c][0] += fc * ar
            acc[c][1] += ar
    cc = {c: v[0] / v[1] for c, v in acc.items()}

    p_int = np.array([float(x) for x in read_list(td / "p", "internalField")])
    u_int = np.array([vec(e) for e in read_list(td / "U", "internalField")])
    m0 = re.search(r"internalField\s+uniform\s+(\([^)]*\))", _body(a.case / "0/U"))
    if m0 is None:
        sys.exit(f"{a.case / '0/U'}: internalField is not uniform")
    u0 = vec(m0.group(1))
    uinf = math.hypot(u0[0], u0[1])
    alpha = math.atan2(u0[1], u0[0])
    chord = SECTIONS[a.section][1]
    span = float(pts[:, 2].max() - pts[:, 2].min())

    fp = np.zeros(3)
    fv = np.zeros(3)
    mz = 0.0
    yplus = []
    ref = np.array([0.25 * chord, 0.0, 0.0])
    for fi in range(sf0, sf0 + nf):
        c = int(owner[fi])
        fc, sv = fgeom(fi)               # sv points out of the fluid cell, into the airfoil
        ar = float(np.linalg.norm(sv))
        n = sv / ar
        d = abs(float(np.dot(fc - cc[c], n)))
        ut = u_int[c] - np.dot(u_int[c], n) * n
        tau = NU * ut / d                # kinematic wall shear, along the flow
        df = p_int[c] * sv + tau * ar    # force on the airfoil
        if n[2] == 0 or abs(n[2]) < 1e-9:
            fp += p_int[c] * sv
            fv += tau * ar
            r = fc - ref
            mz += r[0] * df[1] - r[1] * df[0]
            yplus.append(math.sqrt(float(np.linalg.norm(tau))) * d / NU)
    q = 0.5 * uinf ** 2 * chord * span
    ft = fp + fv
    ld = np.array([-math.sin(alpha), math.cos(alpha), 0.0])
    dd = np.array([math.cos(alpha), math.sin(alpha), 0.0])
    res = dict(section=a.section, time=td.name, alpha=round(math.degrees(alpha), 4),
               Re=round(uinf * chord / NU), Cl=float(ft @ ld / q), Cd=float(ft @ dd / q),
               Cd_pressure=float(fp @ dd / q), Cd_friction=float(fv @ dd / q),
               Cm_c4=float(mz / (q * chord)), yplus_max=max(yplus),
               yplus_mean=float(np.mean(yplus)))
    print(json.dumps(res))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
