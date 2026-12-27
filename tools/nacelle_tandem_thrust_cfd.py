#!/usr/bin/env python3
"""nacelle_tandem_thrust_cfd.py -- hover thrust of the 64 mm tandem nacelle (OpenFOAM + fan match).

Question: how much static thrust do two QF2822-2300KV fans in series deliver in the built duct,
as a fraction of twice the maker's single-fan figure?  The mass ledger ASSUMES 0.9
(tools/auw_ledger.py TANDEM_FACTOR, WBS NAC-64-TANDEM-FACTOR).

METHOD
------
1. OpenFOAM (simpleFoam, k-omega SST, wall functions, 5 deg axisymmetric wedge, open still-air far
   field) gives each duct its SYSTEM curve.  A fan is an actuator disc: a uniform pressure jump at
   the rotor plane.  With the jump fixed, thrust is proportional to total jump and mass flow to its
   square root (the Reynolds number effect is measured, --scale), so one run per geometry gives
       thrust = kT * dp        mdot = km * sqrt(dp)
   Geometries: the maker's own shroud (one fan) and the pod with the iris at several exit radii.
2. The motor comes from the maker's six full-throttle rows, 11.1-24 V [REF-EDF-003]: with
   n = KV (V - I R), thrust proportional to n^2 and shaft power to n^3, the fit gives R and I0.
3. The fan is calibrated on the maker's shroud at the 24 V row: the CFD gives mdot and the pressure
   rise, the motor gives shaft power and speed.  Euler work with an axial inlet and a fixed blade
   exit flow angle, dh = U (U - c Vx), then gives c, and pressure / work gives the efficiency.
4. The tandem point is where two such fans, each on its own motor at the same voltage, meet the
   pod's system curve.

LIMITS: no blades are resolved.  The off-design slope rests on step 3 (constant exit angle, constant
efficiency, no residual swirl into fan 2, uniform disc loading); --report prints how the answer
moves when each is changed.  Incompressible (exit Mach about 0.3).  The maker's table is
not independently verified and its shroud is modelled from the outline drawing.  This is a screening
result.  Only a thrust stand settles the factor.

Usage (4 cores; --h 0.8 takes about 2 min, 0.566 about 6 min; 0.4 with --iterations 2400 longer):
    python3 tools/nacelle_tandem_thrust_cfd.py --workdir DIR --h 0.566 --run --report

Needs OpenFOAM v1912 and `pip install gmsh`.
Author: Claude (Claude Opus 5.6, Anthropic) under the direction of Stab-Rabbit-coding, 2026-12-27.
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""
from __future__ import annotations

import argparse
import json
import math
import re
import shutil
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nacelle_intake_cfd as ic  # noqa: E402  (foam(), header(), write())

RHO, NU, G0 = 1.225, 1.5e-5, 9.80665
WEDGE = math.radians(5.0)
EPS = 0.3            # [mm] radius of the slip cylinder that stands in for the axis
R_BORE = 32.0        # [mm] P64_BORE_R
R_CAN = 13.9         # [mm] QF2822 can, dia 27.80 [REF-EDF-003 8-4.jpg]
R_HUB = 12.5         # [mm] QX rotor hub (tools/nacelle_hub_transition_cfd.py)
# Flap hinge and trailing edge: nacelle_64_scale.scad F1 (hinge Z 175.25), flap 46.6 mm;
# exit radii 24.01 closed / 33.43 open are measured (docs/NOZZLE_64MM_LOAD_STUDY.md section 3).
HINGE_Z, FLAP_L, FLAP_T = 175.25, 46.6, 2.92
EXITS = {"pod_open": 33.43, "pod_r30": 30.0, "pod_r27": 27.0, "pod_closed": 24.01}
CASES = ["stock", *EXITS]
DP_REF = {"stock": 4500.0, "pod": 5000.0}     # [Pa] total jump imposed in the CFD

# Maker's full-throttle rows [REF-EDF-003, 64_2822-2300KV_00.png]: volts, amps, grams.
MAKER = np.array([(11.1, 15.0, 590.0), (14.8, 25.0, 1000.0), (18.5, 37.0, 1500.0),
                  (21.0, 47.0, 1900.0), (22.2, 50.0, 2070.0), (24.0, 57.0, 2370.0)])
KV = 2300.0


def ellipse(x0: float, r0: float, x1: float, r1: float, vertical_at_start: bool, n: int = 14
            ) -> list[tuple[float, float]]:
    """Quarter ellipse from (x0, r0) to (x1, r1), excluding the start point."""
    t = np.linspace(0, math.pi / 2, n + 1)[1:]
    if vertical_at_start:
        return [(x0 + (x1 - x0) * (1 - math.cos(a)), r0 + (r1 - r0) * math.sin(a)) for a in t]
    return [(x0 + (x1 - x0) * math.sin(a), r0 + (r1 - r0) * (1 - math.cos(a))) for a in t]


def geometry(case: str) -> dict[str, Any]:
    """Wall outlines [mm] and fan planes: 'hub' runs along the axis, 'duct' is a closed loop."""
    if case == "stock":
        # Outline drawing: lip dia 77, shroud 45 long, dia 66.4 aft, can dia 28 to Z 92, shaft end.
        # The lip roll (6.5 x 9 mm) and the spinner are read off the drawing: VERIFY.
        hub = [(-3.0, EPS), *ellipse(-3.0, EPS, 9.0, R_HUB, True), (30.0, R_HUB), (34.0, R_CAN),
               (87.0, R_CAN), (92.0, 9.0), (92.0, EPS)]
        duct = [(0.0, 38.5), *ellipse(0.0, 38.5, 9.0, R_BORE, True), (45.0, R_BORE),
                (45.0, 33.2), (12.0, 33.6), (5.0, 34.6), (2.0, 37.0), (2.0, 38.5)]
        return {"hub": hub, "duct": duct, "fans": [20.0], "x_exit": 45.0, "r_exit": R_BORE}
    r_e = EXITS[case]
    x_e = HINGE_Z + math.sqrt(FLAP_L ** 2 - (r_e - R_BORE) ** 2)
    hub = [(22.5, EPS), *ellipse(22.5, EPS, 32.5, R_HUB, True), (41.2, R_HUB), (45.2, R_CAN),
           (103.2, R_CAN), (103.2, R_HUB), (114.9, R_HUB), (118.9, R_CAN),
           (171.9, R_CAN), (176.9, 9.0), (176.9, EPS)]
    lip_out = ellipse(0.0, 40.0, 1.5625, 42.5, True, 6)
    duct = [(0.0, 40.0), *ellipse(0.0, 40.0, 16.0, R_BORE, True), (HINGE_Z, R_BORE), (x_e, r_e),
            (x_e, r_e + FLAP_T), (HINGE_Z, 41.0), (150.0, 45.0), (44.0, 45.0), *lip_out[::-1]]
    return {"hub": hub, "duct": duct, "fans": [36.0, 109.5], "x_exit": x_e, "r_exit": r_e}


def rev(ids: list[int]) -> list[int]:
    """Reversed copy."""
    return ids[::-1]


def mesh(case: str, path: Path, h: float) -> None:
    """2-D quad-dominant gmsh mesh revolved one 5 deg layer; h = wall cell size [mm]."""
    import gmsh  # type: ignore[import-untyped]  # noqa: PLC0415  (only --run needs it)

    g = geometry(case)
    gmsh.initialize(interruptible=False)
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.option.setNumber("Mesh.MshFileVersion", 2.2)
    geo = gmsh.model.geo

    def pt(x: float, r: float) -> int:
        return int(geo.addPoint(x, r, 0.0))

    hub, duct = [pt(*p) for p in g["hub"]], [pt(*p) for p in g["duct"]]

    def r_at(x: float, line: list[tuple[float, float]]) -> float:
        for (xa, ra), (xb, rb) in zip(line, line[1:]):
            if xa <= x <= xb and xb > xa:
                return ra + (rb - ra) * (x - xa) / (xb - xa)
        raise ValueError(x)

    # Two planes cross the annulus and cut the air into an outer region and a duct core between
    # them, so each disc is a real shared face.  The stock unit has one fan: its second plane, 6 mm
    # aft, is left passive.
    planes = g["fans"] if len(g["fans"]) == 2 else [g["fans"][0], g["fans"][0] + 6.0]
    i_in = max(i for i, p in enumerate(g["duct"]) if p[1] == R_BORE and p[0] < planes[0]) + 1
    at_h = [pt(x, r_at(x, g["hub"])) for x in planes]
    at_d = [pt(x, R_BORE) for x in planes]
    disc = [geo.addLine(a, b) for a, b in zip(at_h, at_d)]
    cut = [max(i for i, p in enumerate(g["hub"]) if p[0] < x) + 1 for x in planes]

    def chain(ids: list[int]) -> list[int]:
        return [geo.addLine(a, b) for a, b in zip(ids, ids[1:])]

    x0, x1, r1 = -600.0, 1000.0, 600.0
    far = [pt(x0, EPS), pt(x0, r1), pt(x1, r1), pt(x1, EPS)]
    ax_up, ax_dn = geo.addLine(far[0], hub[0]), geo.addLine(hub[-1], far[3])
    hub_a = chain([*hub[:cut[0]], at_h[0]])
    hub_m = chain([at_h[0], *hub[cut[0]:cut[1]], at_h[1]])
    hub_b = chain([at_h[1], *hub[cut[1]:]])
    # duct: from plane 1 forward round the lip, down the outside, into the exit, up to plane 2
    duct_o = chain([at_d[0], *rev(duct[:i_in]), *rev(duct[i_in:]), at_d[1]])
    duct_m = chain(at_d)
    far_l = chain([far[3], far[2], far[1], far[0]])
    outer = [ax_up, *hub_a, disc[0], *duct_o, -disc[1], *hub_b, ax_dn, *far_l]
    core = [*hub_m, disc[1], -duct_m[0], -disc[0]]
    surf = [geo.addPlaneSurface([geo.addCurveLoop(c)]) for c in (outer, core)]
    geo.synchronize()
    hub_l, duct_l = [*hub_a, *hub_m, *hub_b], [*duct_o, *duct_m]
    fans = disc
    fld = gmsh.model.mesh.field
    walls = fld.add("Distance")
    fld.setNumbers(walls, "CurvesList", [*hub_l, *duct_l, *fans])
    fld.setNumber(walls, "Sampling", 400)
    near = fld.add("MathEval")
    fld.setString(near, "F", f"{h} + 0.13*F{walls}")
    jet = fld.add("Cylinder")       # core and shear layer of the jet
    for k, v in (("Radius", 45.0), ("VIn", 4 * h), ("VOut", 60.0), ("XCenter", 200.0),
                 ("XAxis", 200.0), ("YAxis", 0.0), ("ZAxis", 0.0)):
        fld.setNumber(jet, k, v)
    jet2 = fld.add("Cylinder")
    for k, v in (("Radius", 130.0), ("VIn", 14 * h), ("VOut", 60.0), ("XCenter", 600.0),
                 ("XAxis", 500.0), ("YAxis", 0.0), ("ZAxis", 0.0)):
        fld.setNumber(jet2, k, v)
    low = fld.add("Min")
    fld.setNumbers(low, "FieldsList", [near, jet, jet2])
    fld.setAsBackgroundMesh(low)
    for k in ("MeshSizeExtendFromBoundary", "MeshSizeFromPoints", "MeshSizeFromCurvature"):
        gmsh.option.setNumber(f"Mesh.{k}", 0)
    gmsh.option.setNumber("Mesh.MeshSizeMax", 60.0)
    gmsh.option.setNumber("Mesh.Algorithm", 6)
    geo.rotate([(2, t) for t in surf], 0, 0, 0, 1, 0, 0, -WEDGE / 2)
    front, vol, lat = [], [], {}
    for t, loop in zip(surf, (outer, core)):
        out = geo.revolve([(2, t)], 0, 0, 0, 1, 0, 0, WEDGE, [1], recombine=True)
        front.append(out[0][1])
        vol.append(out[1][1])
        lat.update({abs(c): o[1] for c, o in zip(loop, out[2:])})
    geo.synchronize()
    grp = {"back": surf, "front": front, "axis": [lat[ax_up], lat[ax_dn]],
           "hubWall": [lat[c] for c in hub_l], "ductWall": [lat[c] for c in duct_l],
           "farfield": [lat[c] for c in far_l]}
    for i in range(len(g["fans"])):
        grp[f"fan{i + 1}"] = [lat[disc[i]]]
    for name, tags in grp.items():
        gmsh.model.addPhysicalGroup(2, tags, name=name)
    gmsh.model.addPhysicalGroup(3, vol, name="air")
    gmsh.model.mesh.generate(3)
    path.parent.mkdir(parents=True, exist_ok=True)
    gmsh.write(str(path))
    gmsh.finalize()


def write_case(case: Path, name: str, n_iter: int) -> None:
    """Every dictionary of one case.  The jump is written later by set_jump()."""
    n = len(geometry(name)["fans"])
    k0, w0 = 0.5, 200.0
    walls = '"(hubWall|ductWall)"'
    fields: dict[str, tuple[str, str, str, str, str, str]] = {
        "U": ("volVectorField", "[0 1 -1 0 0 0 0]", "uniform (0 0 0)",
              "type pressureInletOutletVelocity; value uniform (0 0 0);", "type noSlip;", ""),
        "p": ("volScalarField", "[0 2 -2 0 0 0 0]", "uniform 0",
              "type totalPressure; p0 uniform 0; value uniform 0;", "type zeroGradient;", "jump"),
        "k": ("volScalarField", "[0 2 -2 0 0 0 0]", f"uniform {k0}",
              f"type inletOutlet; inletValue uniform {k0}; value uniform {k0};",
              f"type kqRWallFunction; value uniform {k0};", ""),
        "omega": ("volScalarField", "[0 0 -1 0 0 0 0]", f"uniform {w0}",
                  f"type inletOutlet; inletValue uniform {w0}; value uniform {w0};",
                  f"type omegaWallFunction; value uniform {w0};", ""),
        "nut": ("volScalarField", "[0 2 -1 0 0 0 0]", "uniform 0",
                "type calculated; value uniform 0;", "type nutkWallFunction; value uniform 0;", ""),
    }
    for f, (cls, dims, init, far, wall, special) in fields.items():
        disc = "type cyclic;"
        if special:
            disc = "type fixedJump; patchType cyclic; jump uniform JUMP; value uniform 0;"
        ic.write(case / "0.orig" / f, ic.header(cls, f, "0") + f"dimensions {dims};\n"
                 f"internalField {init};\nboundaryField\n{{\n  farfield {{ {far} }}\n"
                 f"  {walls} {{ {wall} }}\n  axis {{ type slip; }}\n"
                 '  "(back|front)" { type wedge; }\n' + "".join(
                     f"  disc{i + 1}{x} {{ {disc.replace('JUMP', f'JUMP{i + 1}')} }}\n"
                     for i in range(n) for x in "ms") + "}\n")
    ic.write(case / "constant/transportProperties", ic.header("dictionary", "transportProperties")
             + f"transportModel Newtonian;\nnu [0 2 -1 0 0 0 0] {NU};\n")
    ic.write(case / "constant/turbulenceProperties", ic.header("dictionary", "turbulenceProperties")
             + "simulationType RAS;\nRAS { RASModel kOmegaSST; turbulence on; printCoeffs off; }\n")
    ic.write(case / "system/controlDict", ic.header("dictionary", "controlDict")
             + f"application simpleFoam;\nstartFrom startTime;\nstartTime 0;\nstopAt endTime;\n"
             f"endTime {n_iter};\ndeltaT 1;\nwriteControl timeStep;\nwriteInterval {n_iter // 4};\n"
             "writeFormat ascii;\nwritePrecision 9;\nrunTimeModifiable false;\nfunctions { }\n")
    ic.write(case / "system/fvSchemes", ic.header("dictionary", "fvSchemes") + """
ddtSchemes { default steadyState; }
gradSchemes { default Gauss linear; grad(U) cellLimited Gauss linear 1; }
divSchemes { default none; div(phi,U) bounded Gauss linearUpwind grad(U);
    div(phi,k) bounded Gauss upwind; div(phi,omega) bounded Gauss upwind;
    div((nuEff*dev2(T(grad(U))))) Gauss linear; }
laplacianSchemes { default Gauss linear limited 0.5; }
interpolationSchemes { default linear; }
snGradSchemes { default limited 0.5; }
wallDist { method meshWave; }
""")
    ic.write(case / "system/fvSolution", ic.header("dictionary", "fvSolution") + """
solvers { p { solver GAMG; tolerance 1e-8; relTol 0.02; smoother GaussSeidel; }
    "(U|k|omega)" { solver smoothSolver; smoother symGaussSeidel; tolerance 1e-9; relTol 0.1; } }
SIMPLE { nNonOrthogonalCorrectors 1; consistent yes; }
relaxationFactors { equations { U 0.8; ".*" 0.7; } fields { p 0.7; } }
""")
    baf = "\n".join(
        f"  fan{i + 1} {{ type faceZone; zoneName fan{i + 1}; patches {{\n"
        f"    master {{ name disc{i + 1}m; type cyclic; neighbourPatch disc{i + 1}s; }}\n"
        f"    slave {{ name disc{i + 1}s; type cyclic; neighbourPatch disc{i + 1}m; }} }} }}"
        for i in range(n))
    ic.write(case / "system/createBafflesDict", ic.header("dictionary", "createBafflesDict")
             + f"internalFacesOnly true;\nbaffles\n{{\n{baf}\n}}\n")


def set_jump(case: Path, name: str, scale: float) -> None:
    """Total jump = DP_REF x scale, split evenly over the fans, rising aft at every disc.

    fixedJump raises the slave side over the master side.  gmshToFoam picks each face zone's
    orientation, so the sign is taken from the master patch normal (+x: master is upstream).
    """
    n = len(geometry(name)["fans"])
    jump = DP_REF["stock" if name == "stock" else "pod"] * scale / RHO / n
    msh = Mesh(case)
    txt = (case / "0.orig/p").read_text()
    for i in range(n):
        sign = math.copysign(1.0, float(msh.area(f"disc{i + 1}m")[:, 0].sum()))
        txt = txt.replace(f"JUMP{i + 1}", f"{sign * jump:.6g}")
    (case / "0.orig/p").write_text(txt)


def run_case(work: Path, name: str, scale: float, tag: str, n_iter: int) -> str:
    """Mesh, set up and solve one case; returns a one-line status."""
    case = work / f"{name}{tag}"
    shutil.rmtree(case, ignore_errors=True)
    write_case(case, name, n_iter)
    boundary = case / "constant/polyMesh/boundary"
    log = ic.foam(f"gmshToFoam ../{name}{tag}.msh && "
                  "transformPoints -scale '(0.001 0.001 0.001)'", case)
    if not boundary.exists():
        return f"{name}: gmshToFoam failed\n{log.stdout[-800:]}{log.stderr[-800:]}"
    txt = boundary.read_text()
    for p, t in (("back", "wedge"), ("front", "wedge"), ("hubWall", "wall"), ("ductWall", "wall")):
        txt = re.sub(rf"(\b{p}\s*\{{\s*type\s+)patch", rf"\g<1>{t}", txt)
    boundary.write_text(re.sub(r"\n\s*physicalType\s+\w+;", "", txt))
    ic.foam("createBaffles -overwrite > log.baf 2>&1; checkMesh > log.mesh 2>&1", case)
    set_jump(case, name, scale)
    log = ic.foam("rm -rf 0; cp -r 0.orig 0; simpleFoam > log.run 2>&1; tail -3 log.run", case)
    chk = (case / "log.mesh").read_text()
    m = re.search(r"cells:\s+(\d+)", chk)
    state = "mesh OK" if "Mesh OK" in chk else "checkMesh COMPLAINS"
    return (f"{name}{tag}: {m.group(1) if m else '?'} cells, {state}; {log.stdout.strip()[-60:]}")


# ── Post-processing (numpy only: every v1912 function object aborts in this build) ───────────

def _numbers(txt: str) -> np.ndarray:
    return np.array([float(v) for v in re.findall(r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?", txt)])


def _patch(path: Path, patch: str, width: int, n: int) -> np.ndarray:
    """Boundary 'value' of one patch as (n, width)."""
    txt = path.read_text()
    txt = txt[txt.index("boundaryField"):]
    m = re.search(rf"\n\s*{patch}\s*\{{(.*?)\n\s*\}}", txt, re.S)
    if m is None:
        raise RuntimeError(f"{path}: no patch {patch}")
    body = m.group(1)
    v = re.search(r"\bvalue\s+nonuniform List<\w+>\s*\d+\s*\((.*)\)\s*;", body, re.S)
    if v:
        return _numbers(v.group(1)).reshape(n, width)
    u = re.search(r"\bvalue\s+uniform\s+([^;]+);", body)
    if u is None:
        raise RuntimeError(f"{path}: {patch} has no value")
    return np.tile(_numbers(u.group(1)), (n, 1))


class Mesh:
    """Face area vectors and patch table of an ASCII polyMesh."""

    def __init__(self, case: Path) -> None:
        d = case / "constant/polyMesh"
        pts = re.findall(r"\n\(([^()]+)\)", (d / "points").read_text())
        self.pts = np.array([[float(v) for v in p.split()] for p in pts])
        faces = re.findall(r"\n\d+\(([\d ]+)\)", (d / "faces").read_text())
        self.faces = [[int(v) for v in f.split()] for f in faces]
        self.owner = np.array(re.findall(r"\n(\d+)(?=\n)", (d / "owner").read_text())[1:], int)
        self.patch = {
            m[0]: (int(m[2]), int(m[1])) for m in re.findall(
                r"(\w+)\s*\{[^}]*?nFaces\s+(\d+);\s*startFace\s+(\d+);",
                (d / "boundary").read_text())}

    def area(self, patch: str) -> np.ndarray:
        s, n = self.patch[patch]
        out = np.zeros((n, 3))
        for i, f in enumerate(self.faces[s:s + n]):
            p = self.pts[f]
            for j in range(1, len(f) - 1):
                out[i] += 0.5 * np.cross(p[j] - p[0], p[j + 1] - p[0])
        return out


def _wall_p(path: Path, msh: Mesh, patch: str) -> np.ndarray:
    """Wall pressure: p is zeroGradient there, so the owner cell value."""
    txt = path.read_text()
    m = re.search(r"internalField\s+nonuniform List<scalar>\s*\d+\s*\((.*?)\)", txt, re.S)
    if m is None:
        raise RuntimeError(f"{path}: no internal field")
    s, n = msh.patch[patch]
    return np.array(m.group(1).split(), float)[msh.owner[s:s + n]]


def post(case: Path, name: str) -> dict[str, float]:
    """Thrust [N], mass flow [kg/s] and their drift over the last quarter, scaled to 360 deg."""
    msh = Mesh(case)
    times = sorted((d for d in case.iterdir() if d.name.isdigit() and d.name != "0"),
                   key=lambda d: int(d.name))
    full = 360.0 / math.degrees(WEDGE)
    # A 5 deg wedge with flat sides holds sin(5)/5 of the true sector area.
    full *= WEDGE / math.sin(WEDGE)
    n_fan = len(geometry(name)["fans"])
    hist = []
    for t in times[-2:]:
        sf, n = msh.area("farfield"), msh.patch["farfield"][1]
        u, p = _patch(t / "U", "farfield", 3, n), _patch(t / "p", "farfield", 1, n)
        phi = _patch(t / "phi", "farfield", 1, n)
        # Force on the air inside the box = momentum out + pressure on the box.
        thrust = RHO * float((u[:, 0] * phi[:, 0] + p[:, 0] * sf[:, 0]).sum()) * full
        press = 0.0
        for w in ("hubWall", "ductWall"):
            press += RHO * float((_wall_p(t / "p", msh, w) * msh.area(w)[:, 0]).sum()) * full
        n1 = msh.patch["disc1m"][1]
        mdot = RHO * abs(float(_patch(t / "phi", "disc1m", 1, n1).sum())) * full
        a_f = float(np.abs(msh.area("disc1m")[:, 0]).sum()) * full
        jump = 0.0
        for i in range(n_fan):
            k = msh.patch[f"disc{i + 1}m"][1]
            jump += RHO * abs(float((_patch(t / "p", f"disc{i + 1}m", 1, k)
                                     - _patch(t / "p", f"disc{i + 1}s", 1, k)).mean()))
        # Without wall friction: air is pushed by the disc and by wall pressure.
        hist.append((thrust, mdot, jump, a_f, jump * a_f - press))
    now, was = hist[-1], hist[-2]
    return {"thrust_N": now[0], "mdot": now[1], "dp_Pa": now[2], "disc_area_m2": now[3],
            "thrust_disc_plus_wall_pressure_N": now[4],
            "drift_thrust": now[0] / was[0] - 1.0, "drift_mdot": now[1] / was[1] - 1.0}


# ── Motor and fan match ─────────────────────────────────────────────────────────────────────

def fit_motor() -> tuple[float, float, float]:
    """(R ohm, I0 A, worst fit error) from the maker's six full-throttle rows."""
    v, i, t = MAKER.T

    def solve(resid: Any, lo: float, hi: float) -> float:
        xs = np.linspace(lo, hi, 4001)
        return float(xs[int(np.argmin([np.ptp(np.log(resid(x))) for x in xs]))])

    r = solve(lambda x: (v - i * x) / np.sqrt(t), 0.0, 0.15)
    i0 = solve(lambda x: (v - i * r) * (i - x) / t ** 1.5, 0.0, 10.0)
    err = max(float(np.ptp(np.log((v - i * r) / np.sqrt(t)))),
              float(np.ptp(np.log((v - i * r) * (i - i0) / t ** 1.5))))
    return r, i0, err


R_RMS = math.sqrt((R_BORE ** 2 + R_HUB ** 2) / 2) / 1000.0
A_DISC = math.pi * (R_BORE ** 2 - R_HUB ** 2) * 1e-6


def calibrate(k: dict[str, dict[str, float]], kv: float = KV, eta_mult: float = 1.0
              ) -> dict[str, float]:
    """Fan constants from the maker's 24 V row and the shroud's system curve."""
    r, i0, _ = fit_motor()
    v, i, grams = MAKER[-1]
    dp = grams * G0 / 1000.0 / k["stock"]["kT"]
    mdot = k["stock"]["km"] * math.sqrt(dp)
    u = 2 * math.pi * kv * (v - i * r) / 60.0 * R_RMS
    shaft = (v - i * r) * (i - i0) * eta_mult
    dh, vx = shaft / mdot, mdot / RHO / A_DISC
    return {"R": r, "I0": i0, "kv": kv, "U": u, "shaft_W": shaft, "mdot": mdot, "dp": dp,
            "phi": vx / u, "psi": dh / u ** 2, "c": (u - dh / u) / vx, "eta": dp / RHO / dh,
            "a": 1.0, "loss": 1.0 - eta_mult}


def match(sys_c: dict[str, float], fan: dict[str, float], volts: float, n_fans: int = 2,
          swirl: float = 0.0) -> dict[str, float]:
    """Operating point of n fans in series, one motor each at the same voltage.

    swirl = fraction of fan 1's exit swirl that survives its stator into fan 2 (co-rotating).
    """
    def stage(vx: float, v_pre: float) -> tuple[float, float, float, float]:
        lo, hi = 0.0, volts / fan["R"]
        mdot = RHO * A_DISC * vx
        for _ in range(60):                       # current at which motor torque = fan torque
            i = 0.5 * (lo + hi)
            u = 2 * math.pi * fan["kv"] * (volts - i * fan["R"]) / 60.0 * R_RMS
            dh = u * (fan["a"] * u - fan["c"] * vx - v_pre)
            p_mot = (volts - i * fan["R"]) * (i - fan["I0"]) * (1.0 - fan["loss"])
            lo, hi = (i, hi) if p_mot < mdot * dh else (lo, i)
        return fan["eta"] * RHO * dh, i, u, dh / u

    a, b = 1.0, 400.0
    for _ in range(60):                           # flow at which fan pressure = duct demand
        vx = 0.5 * (a + b)
        dp, pre, amps, us = 0.0, 0.0, [], []
        for _k in range(n_fans):
            d, i, u, vt = stage(vx, pre)
            dp, pre = dp + d, swirl * vt
            amps.append(i)
            us.append(u)
        need = (RHO * A_DISC * vx / sys_c["km"]) ** 2
        a, b = (vx, b) if dp > need else (a, vx)
    return {"thrust_N": sys_c["kT"] * dp, "dp": dp, "vx": vx, "phi": vx / us[0],
            "amps": sum(amps) / n_fans, "amps_max": max(amps), "rpm": us[0] / R_RMS * 30 / math.pi,
            "tip_mach_rel": math.hypot(vx, us[0] * R_BORE / 1000 / R_RMS) / 340.3}


def report(work: Path, tag: str) -> None:
    """Print the thrust, tandem factor, checks and sensitivities."""
    res = {n: json.loads((work / f"{n}{tag}.json").read_text()) for n in CASES}
    k = {n: {"kT": r["thrust_N"] / r["dp_Pa"], "km": r["mdot"] / math.sqrt(r["dp_Pa"])}
         for n, r in res.items()}
    rated = MAKER[-1][2] * G0 / 1000.0
    fan = calibrate(k)
    print(f"motor fit: R {fan['R']:.4f} ohm, I0 {fan['I0']:.2f} A, worst error "
          f"{100 * fit_motor()[2]:.1f} % over 11.1-24 V")
    print(f"fan at the maker's 24 V row: phi {fan['phi']:.3f}, psi {fan['psi']:.3f}, exit slope c "
          f"{fan['c']:.3f}, pressure efficiency {fan['eta']:.3f}, shaft {fan['shaft_W']:.0f} W")
    print("check, single fan at the other voltages (model / maker, gf):")
    for v, i, g in MAKER:
        m = match(k["stock"], fan, v, 1)
        gf = m["thrust_N"] / G0 * 1000
        print(f"  {v:4.1f} V  {gf:6.0f} / {g:5.0f}   {m['amps']:4.1f} / {i:4.1f} A")
    print("tandem nacelle at 24 V, full throttle on both fans:")
    for n in CASES[1:]:
        m = match(k[n], fan, 24.0)
        # Ceiling: both fans keep the air power they had on the maker's stand.
        air = 2 * fan["dp"] * fan["mdot"] / RHO
        top = k[n]["kT"] * (air * RHO / k[n]["km"]) ** (2 / 3) / 2 / rated
        one = match(k[n], fan, 24.0, 1)["thrust_N"]
        lbf = m["thrust_N"] / 4.44822
        print(f"  exit r {EXITS[n]:5.2f} mm: {m['thrust_N']:5.1f} N ({lbf:4.2f} lbf), "
              f"factor {m['thrust_N'] / 2 / rated:.3f} (ceiling {top:.3f}); "
              f"{m['rpm']:.0f} rpm, {m['amps']:.1f} A per fan, phi {m['phi']:.2f}, "
              f"one fan alone {one:.1f} N")
    print("  ceiling = both fans keep the air power of the maker's stand, whatever the blades do")
    print("sensitivity of the factor, open nozzle / best nozzle:")

    def show(label: str, f: dict[str, float], swirl: float = 0.0) -> None:
        got = [match(k[n], f, 24.0, 2, swirl)["thrust_N"] / 2 / rated for n in CASES[1:]]
        print(f"  {label:44s} {got[0]:.3f} / {max(got):.3f}")

    show("base", fan)
    for q in (0.8, 1.2):
        show(f"work falls with flow at {q:.1f} x the base slope",
             {**fan, "c": q * fan["c"], "a": 1.0 + (q - 1.0) * fan["c"] * fan["phi"]})
    show("motor speed 5 % lower at the same power", calibrate(k, KV * 0.95))
    show("motor speed 5 % higher at the same power", calibrate(k, KV * 1.05))
    show("10 % of shaft power is not flow work", calibrate(k, KV, 0.9))
    show("30 % of fan 1 swirl reaches fan 2", fan, 0.3)
    show("fan efficiency 5 points lower in the pod", {**fan, "eta": fan["eta"] - 0.05})


def main(argv: list[str] | None = None) -> int:
    """Command line."""
    ap = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    ap.add_argument("--workdir", type=Path, required=True)
    ap.add_argument("--run", action="store_true", help="mesh and solve")
    ap.add_argument("--report", action="store_true", help="match the fans and print the thrust")
    ap.add_argument("--h", type=float, default=0.4, help="wall cell size, mm")
    ap.add_argument("--scale", type=float, default=1.0, help="multiplies the imposed pressure jump")
    ap.add_argument("--iterations", type=int, default=1600)
    ap.add_argument("--only", help="comma-separated case names")
    a = ap.parse_args(argv)
    tag = f"_h{a.h:g}" + ("" if a.scale == 1.0 else f"_s{a.scale:g}")
    names = a.only.split(",") if a.only else CASES
    if a.run:
        for n in names:
            mesh(n, a.workdir / f"{n}{tag}.msh", a.h)
        with ThreadPoolExecutor(4) as ex:
            for line in ex.map(lambda n: run_case(a.workdir, n, a.scale, tag, a.iterations), names):
                print(line, flush=True)
        for n in names:
            r = post(a.workdir / f"{n}{tag}", n)
            (a.workdir / f"{n}{tag}.json").write_text(json.dumps(r, indent=1))
            print(n, {k_: round(v, 5) for k_, v in r.items()})
    if a.report:
        report(a.workdir, tag)
    return 0


if __name__ == "__main__":
    sys.exit(main())
