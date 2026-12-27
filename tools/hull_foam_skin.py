#!/usr/bin/env python3
"""hull_foam_skin.py -- how thick must pour foam be behind a 0.060 in PA12-CF fuselage skin to
match today's 0.079 in (2.0 mm) wall, and what does it weigh?  (Brief H2, WBS HULL-FDM-SKIN)

Model: an axisymmetric finite-element disc (9-node Lagrange elements) of skin plus
bonded layers, simply supported at the rim at skin mid-depth, pressed on the OUTSIDE by 10 lbf over
a 0.25 in radius.  Unlike a plate formula it includes shear in the foam.  The foam's inner face is
free, as it is in the hull's air duct.  Check: the bare 2.0 mm disc is within 7 % of the plate
formula at a 1 in radius and 2 % at 2 in.
"Enough stiffness" = no more deflection than today's wall on the same disc; also solved for the
0.040 in (1.0 mm) handling limit ASSUMED in tools/sls_min_wall.py.

Inputs
  Skin: tools/fdm_materials.py (SUNLU PA12-CF, REF-MAT-019): 1.08 g/cm3 (0.0390 lbm/in3); flexural
    modulus 5,800 MPa and strength 160 MPa, x 0.5 when the print direction is not controlled
    (ASSUMED).  Poisson 0.35 ASSUMED.
  Foam: Grizzly Gold 2 lb HFO pour foam (REF-MAT-020): flexural modulus 690 psi, tensile modulus
    770 psi, shear modulus 362 psi, flexural strength 32 psi, shear 31 psi, 2.3 lb/ft3 free rise.
    The project's own FOAM-PU-2LB kit has no data sheet; this one stands in for it.
  Glass face (option X4): one ply 1 oz/yd2 cloth in epoxy, 0.045 mm, 12 GPa, 68 g/m2 -- ESTIMATE.
  Areas, savings and moments: docs/figures/brief_h2_fit.json (tools/hull_foam_fit.py), which counts
    only skin where the foam fits.
Curved panels: panel() solves a square, simply supported, singly curved (Donnell shallow shell)
panel by Navier series, with foam shear to first order.  Curvature adds membrane stiffness that
foam cannot replace, so it changes the ranking.  Linear; edges ASSUMED.
Not modeled: double curvature, large deflection, foam creep, bond failure, fatigue, heat.

Run:  python3 tools/hull_foam_skin.py [--json OUT.json]  (about 30 s; figure: tools/brief_h2_fig.py)

Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP
AI note: Written by Claude (Anthropic, Claude Opus 5.6) under the author's direction, 2026-12-27.
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""

import argparse
import json
import math
import os
import sys

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as sl

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fdm_materials as fm  # noqa: E402

PSI = 0.00689476                       # MPa
LBF = 4.44822
P, R0 = 10 * LBF, 6.35                 # handling press, ASSUMED (tools/sls_min_wall.py)
NU_S, NU_F = 0.35, 0.30                # ASSUMED
E_XY, S_XY, KZ = 5800.0, 160.0, 0.5    # REF-MAT-019; KZ ASSUMED
E_F, G_F = 690 * PSI, 362 * PSI        # REF-MAT-020 (the lower of its two moduli)
ST_F, SS_F = 32 * PSI, 31 * PSI         # flexural strength (foam in bending)
RHO_F = {"2.0": 32.04e-6, "2.3": 36.84e-6}      # g/mm3 at 2.0 and 2.3 lb/ft3
T_NOW, T_NEW = 2.0, 1.524
W_LIMIT = 1.0                          # mm, tools/sls_min_wall.py handling deflection limit
GLASS = (0.045, 12000.0, 0.2, None, 1)          # ESTIMATE
GLASS_G_CM2 = 68e-4
FIT = os.path.join(HERE, "..", "docs", "figures", "brief_h2_fit.json")
AUW_G, TW = 7090.43, 1.203312                    # heaviest payload case, auw_ledger.json


def lagrange(x):
    return (np.array([x * (x - 1) / 2, 1 - x * x, x * (x + 1) / 2]),
            np.array([x - 0.5, -2 * x, x + 0.5]))


def disc(a: float, layers, nr: int = 60) -> dict:
    """Deflection (mm) and peak stresses of a pressed disc.  layers: (t, E, nu, G or None, n)."""
    zs, mats = [0.0], []
    for t, e, nu, g, n in layers:
        zs += list(zs[-1] + t * np.arange(1, n + 1) / n)
        mats += [(e, nu, g)] * n
    n1 = 12
    rs = np.r_[np.linspace(0, R0, n1 + 1),
               R0 + (a - R0) * np.linspace(0, 1, nr - n1 + 1)[1:] ** 1.3]
    n_r, n_z = 2 * len(rs) - 1, 2 * len(zs) - 1
    root = math.sqrt(0.6)
    gauss = [(-root, 5 / 9), (0.0, 8 / 9), (root, 5 / 9)]
    rows, cols, vals, store = [], [], [], []
    for je, (e, nu, g) in enumerate(mats):
        c = e / ((1 + nu) * (1 - 2 * nu))
        d = c * np.array([[1 - nu, nu, nu, 0], [nu, 1 - nu, nu, 0], [nu, nu, 1 - nu, 0],
                          [0, 0, 0, (1 - 2 * nu) / 2]])
        if g:
            d[3, 3] = g
        hz = (zs[je + 1] - zs[je]) / 2
        for ie in range(len(rs) - 1):
            hr = (rs[ie + 1] - rs[ie]) / 2
            nod = [(2 * je + q) * n_r + 2 * ie + p for q in range(3) for p in range(3)]
            dof = np.array([[2 * n, 2 * n + 1] for n in nod]).ravel()
            k = np.zeros((18, 18))
            for x, wx in gauss:
                nx, dx = lagrange(x)
                r = rs[ie] + hr * (1 + x)
                for y, wy in gauss:
                    ny, dy = lagrange(y)
                    b = np.zeros((4, 18))
                    b[0, ::2] = b[3, 1::2] = np.outer(ny, dx).ravel() / hr
                    b[1, 1::2] = b[3, ::2] = np.outer(dy, nx).ravel() / hz
                    b[2, ::2] = np.outer(ny, nx).ravel() / r
                    k += b.T @ d @ b * wx * wy * hr * hz * 2 * math.pi * r
                    store.append((je, r, d @ b, dof))
            rows.append(np.repeat(dof, 18))
            cols.append(np.tile(dof, 18))
            vals.append(k.ravel())
    size = 2 * n_r * n_z
    f = np.zeros(size)
    for ie in range(n1):
        hr = (rs[ie + 1] - rs[ie]) / 2
        for x, wx in gauss:
            nx, _ = lagrange(x)
            r = rs[ie] + hr * (1 + x)
            for p in range(3):
                f[2 * (2 * ie + p) + 1] += 2 * P / R0 ** 2 * nx[p] * r * wx * hr
    kk = sp.csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))),
                       shape=(size, size))
    fixed = [2 * j * n_r for j in range(n_z)] + [2 * (layers[0][4] * n_r + n_r - 1) + 1]
    free = np.setdiff1d(np.arange(size), fixed)
    u = np.zeros(size)
    u[free] = sl.spsolve(kk[free][:, free], f[free])
    out = {"w": float(u[1]), "skin": 0.0, "foam_t": 0.0, "foam_s": 0.0}
    last = layers[0][4]
    foam = range(last, last + (layers[1][4] if len(layers) > 1 else 0))
    for je, r, db, dof in store:
        if r > 0.85 * a:
            continue                         # the knife-edge support is not in the real hull
        s = db @ u[dof]
        if je < last:
            out["skin"] = max(out["skin"], abs(s[0]), abs(s[2]))
        elif je in foam:
            out["foam_t"] = max(out["foam_t"], s[0], s[2])
            out["foam_s"] = max(out["foam_s"], abs(s[3]))
    return out


def build(t: float, h: float, kz: float, kf: float = 1.0, glass: bool = False):
    lay: list[tuple] = [(t, E_XY * kz, NU_S, None, 3)]
    if h:
        lay.append((h, E_F * kf, NU_F, G_F * kf, 6))
    if glass:
        lay.append(GLASS)
    return lay


def panel(a: float, radius: float, t: float, h: float, terms: int = 121) -> float:
    """Center deflection (mm) of a square singly curved panel, side a, under the same press."""
    e1, e2 = E_XY * KZ / (1 - NU_S ** 2), E_F / (1 - NU_F ** 2)
    zbar = (e1 * t * t / 2 + e2 * h * (t + h / 2)) / (e1 * t + e2 * h)
    own = e1 * t ** 3 / 12
    both = own + e1 * t * (zbar - t / 2) ** 2 + e2 * (h ** 3 / 12 + h * (t + h / 2 - zbar) ** 2)
    m = np.arange(1, terms, 2)
    al, be = np.meshgrid(m * math.pi / a, m * math.pi / a, indexing="ij")
    c = R0 * math.sqrt(math.pi) / 2                       # square patch of the same area
    sign = np.outer((-1.0) ** ((m - 1) // 2), (-1.0) ** ((m - 1) // 2))
    q = 4 * P / (a * a) * sign * np.sin(al * c) * np.sin(be * c) / (al * be * c * c)
    k2 = al ** 2 + be ** 2
    rest = both - own
    bend = own * k2 ** 2 + (rest * k2 ** 2 / (1 + rest * k2 / (G_F * h)) if h else 0.0)
    membrane = (E_XY * KZ * t + E_F * h) / radius ** 2 * al ** 4 / k2 ** 2
    return float((q * sign / (bend + membrane)).sum())


def needed(a: float, kz: float, kf: float, target: float | None = None) -> float:
    """Foam thickness at which the 0.060 in skin deflects no more than target (today's wall)."""
    target = target or disc(a, build(T_NOW, 0, kz))["w"]
    lo, hi = 2.0, 40.0
    for _ in range(12):
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if disc(a, build(T_NEW, mid, kz, kf))["w"] <= target else (mid, hi)
    return hi if hi < 39.9 else math.inf


def mass(case: dict, h: float, rho: str, glass: bool = False) -> float:
    """Net grams against today (negative = lighter)."""
    row = case[f"{h:g}"]
    return row[f"net_g_{rho}"] + (row["foam_cm2"] * GLASS_G_CM2 if glass else 0.0)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--json")
    args = ap.parse_args()
    assert abs(fm.rho_g_mm3() - 1.08e-3) < 1e-9
    with open(FIT, encoding="utf-8") as fh:
        fit = json.load(fh)["mass"]
    out: dict = {"needed_mm": {}, "options": {}, "sweep": {}, "curved": {}}
    print("foam thickness needed to match today's 0.079 in wall under a 10 lbf press")
    for a in (25.4, 50.8):
        for kz, kzn in ((KZ, "print direction not controlled"), (1.0, "bending in print plane")):
            for kf in (1.0, 0.75, 0.5):
                h = needed(a, kz, kf)
                out["needed_mm"][f"{2 * a / 25.4:.0f}in_kz{kz}_kf{kf}"] = h if h < 99 else None
                print(f"  {2 * a / 25.4:.0f} in panel, {kzn}, foam at {kf:.0%} of data sheet "
                      f"stiffness: {h / 25.4:.2f} in ({h:.1f} mm)")
    for a in (25.4, 50.8):
        for kf in (1.0, 0.75, 0.5):
            h = needed(a, KZ, kf, W_LIMIT)
            out["needed_mm"][f"{2 * a / 25.4:.0f}in_limit_kf{kf}"] = h
            print(f"  {2 * a / 25.4:.0f} in panel, 0.040 in limit, foam at {kf:.0%}: "
                  f"{h / 25.4:.2f} in ({h:.1f} mm)")
    print("square, singly curved panel, center deflection, in: X1 / X5 / X2 / X3")
    for a in (50.8, 101.6):
        for radius in (64.0, 150.0, 300.0, 1e9):
            curve = [panel(a, radius, t, h) for t, h in
                     ((T_NOW, 0.0), (T_NEW, 0.0), (T_NEW, 11.43), (T_NEW, 12.7))]
            out["curved"][f"{a / 25.4:.0f}in_R{radius:.0f}"] = curve
            print(f"  {a / 25.4:.0f} in, radius {radius / 25.4:,.1f} in: "
                  + " / ".join(f"{w / 25.4:.3f}" for w in curve))
    opts = {"X1": (T_NOW, 0.0, False), "X2": (T_NEW, 11.43, False),
            "X3": (T_NEW, 12.7, False), "X4": (T_NEW, 6.35, True), "bare": (T_NEW, 0.0, False)}
    for name, (t, h, gl) in opts.items():
        row: dict = {"t": t, "h": h, "glass": gl}
        for a in (25.4, 50.8):
            r = disc(a, build(t, h, KZ, 1.0, gl))
            r["fs_skin"] = S_XY * KZ / r["skin"]
            r["fs_foam_t"] = ST_F / r["foam_t"] if r["foam_t"] else None
            r["fs_foam_s"] = SS_F / r["foam_s"] if r["foam_s"] else None
            row[f"{2 * a / 25.4:.0f}in"] = r
        if name not in ("X1", "bare"):
            for cn, case in fit.items():
                for rho in RHO_F:
                    net = mass(case, h, rho, gl)
                    row[f"net_g_{cn}_{rho}"] = net
                    row[f"tw_{cn}_{rho}"] = AUW_G * TW / (AUW_G + net)
        out["options"][name] = row
        print(name, json.dumps(row, default=float))
    for kf in (1.0, 0.5):
        out["sweep"][str(kf)] = [
            [h, disc(50.8, build(T_NEW, h, KZ, kf))["w"], disc(25.4, build(T_NEW, h, KZ, kf))["w"]]
            for h in (3.2, 6.35, 9.5, 12.7, 16.0, 19.0, 25.4)]
    if args.json:
        with open(args.json, "w", encoding="utf-8") as fh:
            json.dump(out, fh, indent=1, sort_keys=True)
            fh.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
