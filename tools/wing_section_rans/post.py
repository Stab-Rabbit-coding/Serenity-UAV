#!/usr/bin/env python3
"""post.py -- lift, drag, pitching moment, wall shear and y+ for a wing-section RANS case.

The Ubuntu OpenFOAM v1912 build aborts every function object with an IOstream error in its digest
(hash) stream
(docs/solutions/runtime-errors/openfoam-v1912-ubuntu-build-and-steady-rans-pitfalls.md), so
mkcase.py writes `functions { }` and this script integrates the forces itself from the written
ASCII fields, using numpy only:

  pressure force on the airfoil   F_p = sum p_owner * S_f        (kinematic p; S_f points out of
                                                                  the fluid, into the airfoil)
  viscous force                   F_v = sum tau_w * |S_f|,   tau_w = (nu + nut_f) * U_t / d
  y+ of the wall-adjacent cell    y+  = d * sqrt(|tau_w|) / nu

with p_owner the wall cell's pressure (the wall condition is zeroGradient), U_t the wall cell's
velocity tangent to the face, d the cell-centre-to-face normal distance and nut_f the wall value
written by nutLowReWallFunction.  This is the near-wall-cell method used by
tools/od17_junction_cfd/post.py.  Coefficients use q = U^2 / 2 (kinematic, rho = 1), reference
area chord x extrusion depth, and the moment about the quarter chord, positive nose-up.

Steady RANS can wander between iterations, so every kept write at or after --from is evaluated
and the mean and standard deviation are reported.  Read a coefficient difference as real only
when it is several standard deviations wide.

Usage:
  python3 tools/wing_section_rans/post.py CASE [CASE ...] [--from ITER]
  e.g. python3 tools/wing_section_rans/post.py /tmp/rans/s1223_re2e5_a4 --from 3000
Writes CASE/post.json and prints one line per case; exits 1 if a case has no written iteration.
Dependencies: Python 3.10+, numpy.  Fields shall be written in ASCII (mkcase.py does).

Author: Claude (Claude Opus 5.5, Anthropic) under the direction of Stab-Rabbit-coding, 2026-12-14,
per AGENTS.md AI attribution.  License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import numpy as np

KT_PER_MPS = 1.0 / 0.514444      # 1 kt = 1852 m / 3600 s
LBF_PER_N = 1.0 / 4.4482216      # NIST SP 811 App. B: 1 lbf = 4.448 222 N
FT_PER_M = 1.0 / 0.3048
PSF_PER_PA = 0.0208854           # 1 psf = 47.880 26 Pa


def _strip_header(text: str) -> str:
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    text = re.sub(r"//[^\n]*", "", text)
    return re.sub(r"FoamFile\s*\{.*?\}", "", text, count=1, flags=re.S)


def _list_body(path: Path) -> str:
    """Text after the 'N (' that opens a polyMesh list."""
    s = _strip_header(path.read_text())
    m = re.search(r"(\d+)\s*\(", s)
    if not m:
        sys.exit(f"{path}: no list found (binary format is not supported; keep writeFormat ascii)")
    return s[m.end():]


def read_points(path: Path) -> np.ndarray:
    s = _list_body(path)
    return np.array(VEC_RE.findall(s), dtype=float)


def read_faces(path: Path) -> list[list[int]]:
    return [list(map(int, f.split())) for f in re.findall(r"\d+\s*\(([^()]*)\)", _list_body(path))]


def read_labels(path: Path) -> np.ndarray:
    return np.array(_list_body(path).split(")")[0].split(), dtype=int)


def read_boundary(path: Path) -> dict:
    s = _strip_header(path.read_text())
    out = {}
    for name, body in re.findall(r"(\w+)\s*\{([^{}]*)\}", s):
        nf = re.search(r"nFaces\s+(\d+);", body)
        sf = re.search(r"startFace\s+(\d+);", body)
        if nf and sf:
            out[name] = (int(sf.group(1)), int(nf.group(1)))
    return out


VEC_RE = re.compile(r"\(\s*([^\s()]+)\s+([^\s()]+)\s+([^\s()]+)\s*\)")


def _parse_values(text: str, vec: bool, n: int | None = None):
    if vec:
        arr = np.array(VEC_RE.findall(text), dtype=float)
    else:
        arr = np.array(text.split(")")[0].split(), dtype=float)
    return arr if n is None else arr[:n]


def read_internal(path: Path, vec: bool) -> np.ndarray:
    s = _strip_header(path.read_text())
    m = re.search(r"internalField\s+nonuniform\s+List<\w+>\s*(\d+)\s*\(", s)
    if not m:
        sys.exit(f"{path}: internalField is not a nonuniform list")
    return _parse_values(s[m.end():], vec, int(m.group(1)))


def read_patch_value(path: Path, patch: str, nfaces: int) -> np.ndarray:
    """Scalar 'value' of one patch, uniform or nonuniform; zero when the patch writes none."""
    s = _strip_header(path.read_text())
    m = re.search(patch + r"\s*\{(.*?)\n\s*\}", s, flags=re.S)
    if not m:
        return np.zeros(nfaces)
    body = m.group(1)
    u = re.search(r"value\s+uniform\s+(\S+);", body)
    if u:
        return np.full(nfaces, float(u.group(1)))
    nu = re.search(r"value\s+nonuniform\s+List<scalar>\s*(\d+)\s*\(", body)
    if nu:
        return _parse_values(body[nu.end():], False, int(nu.group(1)))
    return np.zeros(nfaces)


def wall_geometry(case: Path):
    pm = case / "constant/polyMesh"
    pts = read_points(pm / "points")
    faces = read_faces(pm / "faces")
    owner = read_labels(pm / "owner")
    neigh = read_labels(pm / "neighbour")
    start, n = read_boundary(pm / "boundary")["airfoil"]
    # cell centres as vertex means (the wall cells are extruded quads: exact for those)
    ncell = int(max(owner.max(), neigh.max())) + 1
    csum = np.zeros((ncell, 3))
    cnt = np.zeros(ncell)
    vsets: list[set] = [set() for _ in range(ncell)]
    for fi, f in enumerate(faces):
        for cell in ((owner[fi], neigh[fi]) if fi < len(neigh) else (owner[fi],)):
            vsets[cell].update(f)
    wall_cells = owner[start:start + n]
    for c in set(wall_cells.tolist()):
        v = np.array(sorted(vsets[c]))
        csum[c] = pts[v].sum(axis=0)
        cnt[c] = len(v)
    sf = np.zeros((n, 3))
    cf = np.zeros((n, 3))
    for i in range(n):
        p = pts[faces[start + i]]
        cf[i] = p.mean(axis=0)
        # polygon area vector (Newell); OpenFOAM orders boundary faces to point out of the domain
        sf[i] = 0.5 * np.cross(p, np.roll(p, -1, axis=0)).sum(axis=0)
    cc = csum[wall_cells] / cnt[wall_cells, None]
    return wall_cells, sf, cf, cc, n


def evaluate(case: Path, t: str, geo, info: dict) -> dict:
    wall_cells, sf, cf, cc, n = geo
    p = read_internal(case / t / "p", False)[wall_cells]
    u = read_internal(case / t / "U", True)[wall_cells]
    nut_f = read_patch_value(case / t / "nut", "airfoil", n)
    area = np.linalg.norm(sf, axis=1)
    nrm = sf / area[:, None]                       # out of the fluid, into the airfoil
    d = np.abs(np.einsum("ij,ij->i", cc - cf, nrm))
    ut = u - np.einsum("ij,ij->i", u, nrm)[:, None] * nrm
    tau = (info["nu"] + nut_f)[:, None] * ut / np.maximum(d, 1e-12)[:, None]
    fp = (p[:, None] * sf).sum(axis=0)
    fv = (tau * area[:, None]).sum(axis=0)
    ftot = fp + fv
    r = cf - np.array(info["cofr_m"])
    mz = np.cross(r, p[:, None] * sf + tau * area[:, None])[:, 2].sum()
    q = 0.5 * info["U_mps"] ** 2
    aref = info["chord_m"] * info["span_m"]
    ld, dd = np.array(info["lift_dir"]), np.array(info["drag_dir"])
    yplus = d * np.sqrt(np.linalg.norm(tau, axis=1)) / info["nu"]
    return dict(Cl=float(ftot @ ld / (q * aref)), Cd=float(ftot @ dd / (q * aref)),
                Cd_pressure=float(fp @ dd / (q * aref)), Cd_viscous=float(fv @ dd / (q * aref)),
                # nose-up positive: a nose-up couple about +z is negative (LE up, TE down)
                Cm_c4=float(-mz / (q * aref * info["chord_m"])),
                yplus_median=float(np.median(yplus)), yplus_p95=float(np.percentile(yplus, 95)),
                yplus_max=float(yplus.max()),
                tau_max_pa=float(1.225 * np.linalg.norm(tau, axis=1).max()))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0],
                                 epilog=__doc__.split("Usage:")[1],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cases", type=Path, nargs="+")
    ap.add_argument("--from", dest="start", type=float, default=0.0,
                    help="first iteration to average (default: every kept write)")
    a = ap.parse_args()
    rc = 0
    for case in a.cases:
        info = json.loads((case / "case.json").read_text())
        times = sorted((d.name for d in case.iterdir()
                        if d.is_dir() and re.fullmatch(r"\d+(\.\d+)?", d.name) and float(d.name) > 0
                        and float(d.name) >= a.start), key=float)
        if not times:
            print(f"{case}: no written iterations at or after {a.start:g}; run simpleFoam first")
            rc = 1
            continue
        geo = wall_geometry(case)
        snaps = {t: evaluate(case, t, geo, info) for t in times}
        keys = next(iter(snaps.values())).keys()
        stats = {k: dict(mean=float(np.mean([s[k] for s in snaps.values()])),
                         sd=float(np.std([s[k] for s in snaps.values()]))) for k in keys}
        q_pa = 0.5 * 1.225 * info["U_mps"] ** 2     # ISA sea-level air, as NU in mkcase.py
        lift_lbf_ft = stats["Cl"]["mean"] * q_pa * info["chord_m"] * LBF_PER_N / FT_PER_M
        out = dict(case=info, iterations=[float(t) for t in times], stats=stats,
                   per_iteration=snaps,
                   lift_per_span_lbf_per_ft=lift_lbf_ft, q_psf=q_pa * PSF_PER_PA)
        (case / "post.json").write_text(json.dumps(out, indent=2) + "\n")
        s = stats
        print(f"{case}: {info['section']} Re {info['re']:.3g} alpha {info['alpha_deg']:g} deg "
              f"{info['model']} at {info['U_mps'] * KT_PER_MPS:.1f} kt, "
              f"iterations {times[0]}-{times[-1]} "
              f"({len(times)} writes): Cl {s['Cl']['mean']:.4f} (sd {s['Cl']['sd']:.4f}), "
              f"Cd {s['Cd']['mean']:.5f} (sd {s['Cd']['sd']:.5f}; "
              f"pressure {s['Cd_pressure']['mean']:.5f}, "
              f"viscous {s['Cd_viscous']['mean']:.5f}), Cm c/4 {s['Cm_c4']['mean']:.4f}, "
              f"y+ median/95%/max {s['yplus_median']['mean']:.2f}/{s['yplus_p95']['mean']:.2f}/"
              f"{s['yplus_max']['mean']:.2f}; lift {lift_lbf_ft:.3f} lbf/ft of span at q "
              f"{q_pa * PSF_PER_PA:.2f} psf")
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
