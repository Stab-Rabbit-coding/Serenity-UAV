#!/usr/bin/env python3
"""nacelle_vane_cfd.py -- loss and turning of one blade row in the 64 mm nacelle (OpenFOAM).

One periodic passage, structured hexahedra, simpleFoam, k-omega SST, wall functions,
incompressible.  A row is a dict (see ROW).  Vanes stand still; a row with rpm turns (rotating
frame, 0.3 mm tip gap), which is used only for a STAND-IN for the purchased 12-blade rotor, whose
real blade shape has not been measured.  Swirl is free vortex: r * V_theta is constant.  Angles
are quoted at the mean radius 22.95 mm, positive with the rotor's rotation.

Loss = drop of mass-averaged total pressure / (0.5 rho Vx^2), Vx = axial speed in the row's annulus,
with the friction of the hub and bore walls included (run a "bare" row to take it out).

Needs OpenFOAM v1912.  Used by tools/nacelle_thrust_opt.py.
    python3 tools/nacelle_vane_cfd.py --workdir DIR '{"n": 7, "t": 2.0, "chord": 18, "a_in": 12}'
Author: Claude (Claude Opus 5.6, Anthropic) under the direction of Stab-Rabbit-coding, 2027-01-02.
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import sys
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nacelle_intake_cfd as ic  # noqa: E402

RHO, NU = 1.225, 1.5e-5
R_BORE, R_MEAN = 32.0, 22.95                  # [mm]
ROW: dict[str, Any] = {
    "n": 11, "chord": 18.0, "r0": 14.3, "r1": R_BORE, "t": 2.0, "vx": 120.8,
    "a_in": 12.0, "a_out": 0.0,                # air angle in, metal angle out [deg at R_MEAN]
    "inc": 0.0,                                # metal inlet minus air inlet [deg]
    "over": 0.0,                               # extra exit turn, constant along the span [deg]
    "xt": 0.35, "xe": 0.0, "te": 0.4, "p": 1.0,   # thickest xt to xe, tail [mm], camber power
    "square": False, "bare": False, "rpm": 0.0, "pitch": 0.0,
    "design": {}}                              # a rotor keeps the metal angles of THIS duty
SIZE = {"up": 14, "blade": 36, "down": 16, "pitch": 24, "span": 24, "gap": 4}
MID = {"up": 18, "blade": 46, "down": 20, "pitch": 30, "span": 32, "gap": 5}


def metal(row: dict[str, Any], r: float) -> tuple[float, float]:
    """Slopes d(r theta)/dz of the camber line at inlet and exit, in the row's own frame."""
    row = {**row, **row["design"]}
    u = row["rpm"] * math.pi / 30 * r / 1000
    vx, a = row["vx"], math.radians
    t_in = math.tan(a(row["a_in"] + row["inc"])) * R_MEAN / r - u / vx
    t_out = math.tan(a(row["a_out"])) * R_MEAN / r - u / vx
    sign = math.copysign(1.0, row["a_in"] - row["a_out"])
    if u:                                      # rotor: pitch turns the whole blade, over the exit
        return (math.tan(math.atan(t_in) + a(row["pitch"])),
                math.tan(math.atan(t_out) + a(row["pitch"] + row["over"])))
    return t_in, math.tan(math.atan(t_out) - sign * a(row["over"]))


def camber(row: dict[str, Any], r: float, x: np.ndarray) -> np.ndarray:
    """Angle [rad] of the camber line at x = z / chord; zero at mid chord."""
    m1, m2 = metal(row, r)
    p = row["p"]

    def y(s: Any) -> Any:
        return m1 * s + (m2 - m1) * s ** (p + 1) / (p + 1)
    return np.asarray((y(x) - y(0.5)) * row["chord"] / r)


def half_t(row: dict[str, Any], r: float, x: np.ndarray) -> np.ndarray:
    """Half thickness as an angle [rad]: elliptic nose, cubic tail to a blunt end."""
    m1, m2 = metal(row, r)
    slope = m1 + (m2 - m1) * x ** row["p"]
    xt, t, te = row["xt"], row["t"], min(row["te"], row["t"])
    if row["square"]:
        y = np.full_like(x, t / 2)
    else:
        nose = np.sqrt(np.clip(1 - (1 - np.minimum(x, xt) / xt) ** 2, 0, 1)) * t / 2
        xe = max(xt, row["xe"])
        s = np.clip((x - xe) / (1 - xe), 0, 1)
        y = np.where(x < xt, nose, te / 2 + (t - te) / 2 * (1 - 1.5 * s ** 2 + 0.5 * s ** 3))
    y = np.where((x <= 0) | (x >= 1), 0.0, y)
    return np.asarray(y * np.sqrt(1 + slope ** 2) / r)


def cluster(n: int, beta: float) -> np.ndarray:
    """n cells on 0..1, small at both ends."""
    s = np.linspace(-1, 1, n + 1)
    return 0.5 * (1 + np.tanh(beta * s) / math.tanh(beta))


def mesh(row: dict[str, Any], case: Path, size: dict[str, int]) -> np.ndarray:
    """Write the passage as a polyMesh (one structured block); return its points [m]."""
    c = row["chord"]
    up = -12.0 * (1 - np.linspace(0, 1, size["up"] + 1) ** 0.7)[:-1]
    dn = c + 14.0 * (np.linspace(0, 1, size["down"] + 1) ** 1.4)[1:]
    z = np.concatenate([up, c * cluster(size["blade"], 1.5), dn])
    le, te = len(up), len(up) + size["blade"]
    r_tip = R_BORE - 0.3 if row["rpm"] else R_BORE
    r = row["r0"] + (r_tip - row["r0"]) * cluster(size["span"], 1.7)
    if row["rpm"]:
        r = np.concatenate([r, np.linspace(r_tip, R_BORE, size["gap"] + 1)[1:]])
    k_tip, s = size["span"], cluster(size["pitch"], 1.9)
    pts = np.zeros((len(z), len(s), len(r), 3))
    for k, rr in enumerate(r):
        ra, x = min(rr, r_tip), np.clip(z / c, 0, 1)
        th = camber(row, ra, x) * ra / rr
        m1, m2 = metal(row, rr)
        th = th - m1 * 6.0 * (1 - np.exp(np.where(z < 0, z, 0.0) / 6.0)) / rr
        th = th + m2 * 8.0 * (1 - np.exp(-np.where(z > c, z - c, 0.0) / 8.0)) / rr
        ht = half_t(row, rr, x) if k <= k_tip and not row["bare"] else np.zeros(len(z))
        lo, hi = th + ht, th + 2 * math.pi / row["n"] - ht
        ang = lo[:, None] + (hi - lo)[:, None] * s[None, :]
        pts[:, :, k, 0], pts[:, :, k, 1] = rr * np.cos(ang), rr * np.sin(ang)
        pts[:, :, k, 2] = z[:, None]
    write_poly(case, pts / 1000.0, le, te, k_tip if row["rpm"] else len(r) - 1, bool(row["rpm"]),
               not row["bare"])
    return pts / 1000.0


def write_poly(case: Path, pts: np.ndarray, le: int, te: int, k_tip: int, gap: bool,
               blades: bool = True) -> None:
    """Structured block to points / faces / owner / neighbour / boundary."""
    ni, nj, nk = pts.shape[:3]
    ci, cj, ck = ni - 1, nj - 1, nk - 1
    pid = np.arange(ni * nj * nk).reshape(ni, nj, nk)
    cid = np.arange(ci * cj * ck).reshape(ci, cj, ck)

    def quads(a: np.ndarray, b: np.ndarray, d: np.ndarray, e: np.ndarray) -> np.ndarray:
        return np.stack([a, b, d, e], axis=-1)
    # Faces normal to +i (z), +j (theta), +k (r).  (r, theta, z) is right-handed: r x theta = z.
    fi = quads(pid[:, :-1, :-1], pid[:, :-1, 1:], pid[:, 1:, 1:], pid[:, 1:, :-1])
    fj = quads(pid[:-1, :, :-1], pid[1:, :, :-1], pid[1:, :, 1:], pid[:-1, :, 1:])
    fk = quads(pid[:-1, :-1, :], pid[:-1, 1:, :], pid[1:, 1:, :], pid[1:, :-1, :])
    f = np.concatenate([fi[1:-1].reshape(-1, 4), fj[:, 1:-1].reshape(-1, 4),
                        fk[:, :, 1:-1].reshape(-1, 4)])
    own = np.concatenate([cid[:-1].ravel(), cid[:, :-1].ravel(), cid[:, :, :-1].ravel()])
    nei = np.concatenate([cid[1:].ravel(), cid[:, 1:].ravel(), cid[:, :, 1:].ravel()])
    order = np.lexsort((nei, own))
    faces, owner, patches = [f[order]], [own[order]], []
    start = len(own)

    def add(name: str, kind: str, q: np.ndarray, o: np.ndarray, extra: str = "") -> None:
        nonlocal start
        faces.append(q.reshape(-1, 4))
        owner.append(o.ravel())
        patches.append(f"    {name} {{ type {kind}; nFaces {o.size}; startFace {start}; {extra} }}")
        start += o.size
    rev = [0, 3, 2, 1]
    wall = np.zeros((ci, ck), bool)
    wall[le:te, :(k_tip + 1 if gap else ck)] = blades
    add("inlet", "patch", fi[0][..., rev], cid[0])
    add("outlet", "patch", fi[-1], cid[-1])
    add("hub", "wall", fk[:, :, 0][..., rev], cid[:, :, 0])
    add("shroud", "wall", fk[:, :, -1], cid[:, :, -1])
    add("blade", "wall", np.concatenate([fj[:, 0][wall][..., rev], fj[:, -1][wall]]),
        np.concatenate([cid[:, 0][wall], cid[:, -1][wall]]))
    cyc = ("transform rotational; rotationAxis (0 0 1); rotationCentre (0 0 0); "
           "matchTolerance 0.01; neighbourPatch ")
    add("side1", "cyclic", fj[:, 0][~wall][..., rev], cid[:, 0][~wall], cyc + "side2;")
    add("side2", "cyclic", fj[:, -1][~wall], cid[:, -1][~wall], cyc + "side1;")
    fa, ow = np.concatenate(faces), np.concatenate(owner)
    d = case / "constant/polyMesh"

    def body(rows: list[str]) -> str:
        return f"{len(rows)}\n(\n" + "\n".join(rows) + "\n)\n"
    ic.write(d / "points", ic.header("vectorField", "points")
             + body([f"({a:.9g} {b:.9g} {e:.9g})" for a, b, e in pts.reshape(-1, 3)]))
    ic.write(d / "faces", ic.header("faceList", "faces")
             + body([f"4({a} {b} {e} {g})" for a, b, e, g in fa]))
    ic.write(d / "owner", ic.header("labelList", "owner") + body([str(v) for v in ow]))
    ic.write(d / "neighbour", ic.header("labelList", "neighbour")
             + body([str(v) for v in nei[order]]))
    ic.write(d / "boundary", ic.header("polyBoundaryMesh", "boundary") + body(patches).replace(
        f"{len(patches)}\n(", f"{len(patches)}\n(", 1))


def write_case(case: Path, row: dict[str, Any], vx: float, swirl: float, its: int,
               pts: np.ndarray) -> None:
    """Boundary conditions and numerical settings.  No function objects: they fail in this build."""
    w = row["rpm"] * math.pi / 30
    k0, w0 = 1.5 * (0.02 * vx) ** 2, 0.02 * vx * 1.22 / 0.09 ** 0.25 / 0.0015
    wall_u = ("type rotatingWallVelocity; origin (0 0 0); axis (0 0 1); "
              f"omega {w}; value uniform (0 0 0);")
    inlet = f"type fixedValue; value uniform (0 0 {vx});"
    if swirl:                                  # free vortex, face by face (mesh order: theta, r)
        q = (pts[0, :-1, :-1] + pts[0, 1:, :-1] + pts[0, 1:, 1:] + pts[0, :-1, 1:]) / 4
        r2 = q[..., 0] ** 2 + q[..., 1] ** 2
        v = "\n".join(f"({-y * swirl / d:.6g} {x * swirl / d:.6g} {vx:.6g})" for x, y, d in
                      zip(q[..., 0].ravel(), q[..., 1].ravel(), r2.ravel()))
        inlet = f"type fixedValue; value nonuniform List<vector>\n{r2.size}\n(\n{v}\n);"
    f = {"U": ("volVectorField", "[0 1 -1 0 0 0 0]", f"uniform (0 0 {vx})", {
            "inlet": inlet,
            "outlet": "type inletOutlet; inletValue uniform (0 0 0); value uniform (0 0 0);",
            "hub|blade": wall_u, "shroud": "type noSlip;"}),
         "p": ("volScalarField", "[0 2 -2 0 0 0 0]", "uniform 0", {
             "inlet": "type zeroGradient;",
             "outlet": "type fixedMean; meanValue constant 0; value uniform 0;",
             "hub|blade|shroud": "type zeroGradient;"}),
         "k": ("volScalarField", "[0 2 -2 0 0 0 0]", f"uniform {k0}", {
             "inlet": f"type fixedValue; value uniform {k0};",
             "outlet": f"type inletOutlet; inletValue uniform {k0}; value uniform {k0};",
             "hub|blade|shroud": f"type kqRWallFunction; value uniform {k0};"}),
         "omega": ("volScalarField", "[0 0 -1 0 0 0 0]", f"uniform {w0}", {
             "inlet": f"type fixedValue; value uniform {w0};",
             "outlet": f"type inletOutlet; inletValue uniform {w0}; value uniform {w0};",
             "hub|blade|shroud": f"type omegaWallFunction; value uniform {w0};"}),
         "nut": ("volScalarField", "[0 2 -1 0 0 0 0]", "uniform 0", {
             "inlet|outlet": "type calculated; value uniform 0;",
             "hub|blade|shroud": "type nutUSpaldingWallFunction; value uniform 0;"})}
    for n, (cls, dims, internal, bcs) in f.items():
        rows = "\n".join(f'    "({p})" {{ {v} }}' for p, v in bcs.items())
        ic.write(case / "0" / n, ic.header(cls, n, "0") + f"dimensions {dims};\ninternalField "
                 f'{internal};\nboundaryField\n{{\n{rows}\n    "side.*" {{ type cyclic; }}\n}}\n')
    ic.write(case / "constant/transportProperties", ic.header("dictionary", "transportProperties")
             + f"transportModel Newtonian;\nnu [0 2 -1 0 0 0 0] {NU};\n")
    ic.write(case / "constant/turbulenceProperties", ic.header("dictionary", "turbulenceProperties")
             + "simulationType RAS;\nRAS { RASModel kOmegaSST; turbulence on; printCoeffs off; }\n")
    ic.write(case / "constant/MRFProperties", ic.header("dictionary", "MRFProperties") + (
        f"MRF1 {{ cellZone all; active yes; nonRotatingPatches (shroud inlet outlet side1 side2); "
        f"origin (0 0 0); axis (0 0 1); omega {w}; }}\n" if w else ""))
    ic.write(case / "system/topoSetDict", ic.header("dictionary", "topoSetDict") + """
actions ( { name all; type cellSet; action new; source boxToCell; box (-1 -1 -1) (1 1 1); }
          { name all; type cellZoneSet; action new; source setToCellZone; set all; } );
""")
    ic.write(case / "system/controlDict", ic.header("dictionary", "controlDict") + f"""
application simpleFoam; startFrom startTime; startTime 0; stopAt endTime; endTime {its}; deltaT 1;
writeControl timeStep; writeInterval {its // 5}; purgeWrite 2; writeFormat ascii;
writePrecision 8; runTimeModifiable false;
""")
    ic.write(case / "system/fvSchemes", ic.header("dictionary", "fvSchemes") + """
ddtSchemes { default steadyState; }
gradSchemes { default Gauss linear; grad(U) cellLimited Gauss linear 1; }
divSchemes { default none; div(phi,U) bounded Gauss linearUpwind grad(U);
    div(phi,k) bounded Gauss upwind; div(phi,omega) bounded Gauss upwind;
    div((nuEff*dev2(T(grad(U))))) Gauss linear; }
laplacianSchemes { default Gauss linear corrected; }
interpolationSchemes { default linear; }
snGradSchemes { default corrected; }
wallDist { method meshWave; }
""")
    ic.write(case / "system/fvSolution", ic.header("dictionary", "fvSolution") + """
solvers { p { solver GAMG; tolerance 1e-8; relTol 0.05; smoother GaussSeidel; }
    "(U|k|omega)" { solver smoothSolver; smoother GaussSeidel; tolerance 1e-9; relTol 0.1; } }
SIMPLE { nNonOrthogonalCorrectors 2; consistent yes; pRefCell 0; pRefValue 0; }
relaxationFactors { equations { U 0.7; ".*" 0.6; } fields { p 0.4; } }
""")


def field(path: Path) -> np.ndarray:
    """Internal values of an ascii field."""
    txt = path.read_text()
    a = txt.index("(", txt.index("nonuniform")) + 1
    body = txt[a:txt.index("\n)\n", a)]
    return np.array(body.replace("(", " ").replace(")", " ").split(), float)


def plane(case: Path, time: str, pts: np.ndarray, i: int) -> dict[str, float]:
    """Mass-weighted static + dynamic pressure and swirl on cell layer i."""
    ci, cj, ck = (n - 1 for n in pts.shape[:3])
    u = field(case / time / "U").reshape(ci, cj, ck, 3)[i]
    p = field(case / time / "p").reshape(ci, cj, ck)[i]
    i %= ci
    c = np.zeros_like(u) + sum(pts[i + a, b:cj + b, d:ck + d]
                               for a in (0, 1) for b in (0, 1) for d in (0, 1)) / 8
    e1, e2 = pts[i, 1:, 1:] - pts[i, :-1, :-1], pts[i, :-1, 1:] - pts[i, 1:, :-1]
    area = 0.5 * np.abs(e1[..., 0] * e2[..., 1] - e1[..., 1] * e2[..., 0])
    w = u[..., 2] * area
    rvt = c[..., 0] * u[..., 1] - c[..., 1] * u[..., 0]
    return {"pt": RHO * float((w * (p + (u ** 2).sum(-1) / 2)).sum() / w.sum()),
            "rvt": float((w * rvt).sum() / w.sum()), "m": RHO * float(w.sum())}


def shroud_torque(t: Path, pts: np.ndarray) -> float:
    """[N m] friction torque of the swirling flow on the fixed shroud, one passage."""
    ci, cj, ck = (n - 1 for n in pts.shape[:3])
    u = field(t / "U").reshape(ci, cj, ck, 3)[:, :, -1]
    txt = (t / "nut").read_text()
    txt = txt[txt.index("boundaryField"):]
    txt = txt[txt.index("shroud"):]
    a = txt.index("(", txt.index("nonuniform")) + 1
    nut = np.array(txt[a:txt.index(")", a)].split(), float).reshape(ci, cj)
    q = np.zeros((ci, cj, 3)) + sum(pts[i:ci + i, j:cj + j, -1] for i in (0, 1) for j in (0, 1)) / 4
    rad = np.hypot(q[..., 0], q[..., 1])
    y = (np.hypot(*np.moveaxis(pts[:-1, :-1, -1, :2] - pts[:-1, :-1, -2, :2], -1, 0))) / 2
    e1, e2 = pts[1:, 1:, -1] - pts[:-1, :-1, -1], pts[:-1, 1:, -1] - pts[1:, :-1, -1]
    area = 0.5 * np.linalg.norm(np.cross(e1, e2), axis=-1)
    vt = (q[..., 0] * u[..., 1] - q[..., 1] * u[..., 0]) / rad
    return float((RHO * (NU + nut) * vt / y * rad * area).sum())


def solve(case: Path, spec: dict[str, Any], size: dict[str, int] | None = None, its: int = 300
          ) -> dict[str, float]:
    """Mesh, run and reduce one row; spec overrides ROW."""
    row, size = {**ROW, **spec}, size or SIZE
    bad = set(row) - set(ROW)
    if bad:
        raise ValueError(f"unknown row keys {bad}")
    shutil.rmtree(case, ignore_errors=True)
    pts = mesh(row, case, size)
    swirl = math.tan(math.radians(row["a_in"])) * row["vx"] * R_MEAN / 1000
    write_case(case, row, row["vx"], swirl, its, pts)
    for cmd in ("topoSet", "simpleFoam"):
        r = ic.foam(f"{cmd} > log.{cmd} 2>&1", case)
        if r.returncode:
            log = (case / f"log.{cmd}").read_text()
            raise RuntimeError(f"{case}: {cmd} failed\n{log[-1500:]}")
    times = sorted((d.name for d in case.iterdir() if d.name.isdigit() and d.name != "0"), key=int)
    a, b = plane(case, times[-1], pts, 0), plane(case, times[-1], pts, -1)
    a0, b0 = plane(case, times[-2], pts, 0), plane(case, times[-2], pts, -1)
    q = 0.5 * RHO * row["vx"] ** 2
    dp, om = b["pt"] - a["pt"], row["rpm"] * math.pi / 30
    out = {"loss": -dp / q, "drift": (dp - b0["pt"] + a0["pt"]) / q,
           "a_out_air": math.degrees(math.atan(b["rvt"] / (R_MEAN / 1000) / row["vx"])),
           "dp_total": dp, "mdot": b["m"] * row["n"]}
    if om:
        work = (b["rvt"] - a["rvt"]) * om
        power = out["mdot"] * work + shroud_torque(case / times[-1], pts) * row["n"] * om
        out.update(work=work, power_W=power, eff=dp / RHO * out["mdot"] / power)
    return {k: float(v) for k, v in out.items()}


def main() -> int:
    """Command line."""
    ap = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    ap.add_argument("spec", help="JSON of row keys to change from ROW")
    ap.add_argument("--workdir", type=Path, required=True)
    ap.add_argument("--mid", action="store_true", help="finer mesh")
    ap.add_argument("--iterations", type=int, default=300)
    a = ap.parse_args()
    print(json.dumps(solve(a.workdir / "row", json.loads(a.spec), MID if a.mid else SIZE,
                           a.iterations)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
