#!/usr/bin/env python3
"""mkcase.py -- 2-D RANS case for a wing section (Brief O, O-3; WBS SPAR-20-AERO).

Builds an OpenFOAM v1912 simpleFoam case for one section at one Reynolds number and one angle of
attack.  The mesh is made once per (section, level) by gmsh and re-used for every angle: the
free stream is rotated by alpha, the airfoil is not.

Mesh: hybrid 2-D, structured boundary layer (first cell FIRST_H, so y+ about 1 at these Re) over
the airfoil, triangles out to a circular far field at FAR_R chords, extruded one cell in z
(front/back 'empty').  `level` scales every surface size by 1/level (GCI: levels 0.7, 1.0, 1.4).

Boundary-layer thickness: gmsh's BoundaryLayer field takes its total thickness from "Thickness"
(gmsh 4.15.2 option text: "Maximal thickness of the boundary layer", default 0.01 model units)
and uses "NbLayers" only with "BetaLaw" ("Number of Layers in the Beta Law").  Left at the
default, the layer grew to 0.39 in (0.01 m), 0.078c, instead of the intended FIRST_H geometric
stack, and its outer edge met the trailing-edge fan in a row of sliver cells (non-orthogonality
up to 77 deg); simpleFoam diverged there near iteration 200 with LM and with SST alike.  The
thickness is therefore set explicitly (BL_THICK below).  Diagnosis, 2026-12-14:
docs/solutions/runtime-errors/gmsh-boundary-layer-thickness-ignores-nblayers.md.

Function objects: none.  Every function object (forceCoeffs, wallShearStress, yPlus, and the
-postProcess route) aborts with an IOstream error in its digest (hash) stream in the Ubuntu OpenFOAM v1912 build
(docs/solutions/runtime-errors/openfoam-v1912-ubuntu-build-and-steady-rans-pitfalls.md), so
lift, drag, moment, wall shear and y+ come from post.py, which reads the written fields.

Models: 'LM' = kOmegaSSTLM (Langtry-Menter gamma-ReTheta transition, the transition-aware option
this build provides), 'SST' = fully turbulent kOmegaSST for comparison.  Inflow turbulence
TU_PCT and eddy-viscosity ratio NUT_RATIO are ASSUMED (wind-tunnel-like low turbulence); the LM
result is sensitive to them, so they are stated with every result.

Sections come from tools/wing_airfoil_integrity.py scaled_pts() (the SCAD's thickness-about-camber
scaling of the S1223 table), as in the XFOIL study (docs/WING_SECTION_XFOIL_2026-12-14.md).

Usage (OpenFOAM environment sourced; run.sh does that, then solves and post-processes):
  python3 tools/wing_section_rans/mkcase.py SECTION RE ALPHA OUTDIR [--level L] [--model LM|SST]
    SECTION: s1223 | root | tip
  e.g. python3 tools/wing_section_rans/mkcase.py s1223 2e5 4 /tmp/rans/s1223_re2e5_a4
Dependencies: Python 3.10+, numpy, gmsh Python API (pip `gmsh`; 4.15.2 tested), OpenFOAM v1912
(Ubuntu `openfoam` package: gmshToFoam, simpleFoam).

Author: Claude (Claude Opus 5.5, Anthropic) under the direction of Stab-Rabbit-coding, 2026-12-14,
per AGENTS.md AI attribution.  License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""

from __future__ import annotations

import argparse
import json
import math
import os
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import wing_airfoil_integrity as wai  # noqa: E402

SECTIONS = {"s1223": (1.00, 0.129), "root": (1.46, 0.129), "tip": (2.20, 0.093)}  # t_scale, chord m
NU = 1.4607e-5          # m^2/s, ISA sea level (mu 1.7894e-5 / rho 1.225)
FIRST_H = 1.0e-5        # m, first cell height (y+ about 1 at Re 1-5e5)
BL_RATIO, BL_N = 1.12, 36
BL_THICK = FIRST_H * (BL_RATIO ** BL_N - 1) / (BL_RATIO - 1)   # m, geometric sum: 0.19 in (4.84 mm)
FAR_R = 25.0            # chords
TU_PCT, NUT_RATIO = 0.2, 5.0   # ASSUMED free-stream turbulence
WRITE_EVERY, KEEP_WRITES = 100, 10   # post.py averages the kept writes (steady RANS wanders)


def section_xy(name: str):
    """Upper and lower surfaces, both LE -> TE, unit chord, from the SCAD table points.

    They share the LE point (the upper table's first point) and the closed TE (1, 0).
    """
    up, lo, _ = wai.load_tables()
    pts = wai.scaled_pts(up, lo, SECTIONS[name][0])
    nu = len(up)
    upper = np.array(pts[:nu])
    lower = np.array(pts[nu:])[::-1]            # now LE -> TE
    lower = np.vstack([upper[:1], lower[:-1], upper[-1:]])   # shared LE and TE points
    return upper, lower


def mesh(name: str, level: float, out: Path) -> Path:
    import gmsh
    c = SECTIONS[name][1]
    up, lo = section_xy(name)
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.model.add(name)
    g = gmsh.model.geo
    ds = 0.004 * c / level
    le = g.addPoint(up[0, 0] * c, up[0, 1] * c, 0, ds * 0.3)
    te = g.addPoint(c, 0, 0, ds * 0.5)
    pu = [le] + [g.addPoint(x * c, y * c, 0, ds) for x, y in up[1:-1]] + [te]
    pl = [le] + [g.addPoint(x * c, y * c, 0, ds) for x, y in lo[1:-1]] + [te]
    su = g.addSpline(pu)
    sl = g.addSpline(pl)
    curves = [su]
    te_u = te
    loop_air = g.addCurveLoop([su, -sl])
    R = FAR_R * c
    ctr = g.addPoint(0.25 * c, 0, 0)
    f = [g.addPoint(0.25 * c + R * math.cos(a), R * math.sin(a), 0, 2.0 * c / level)
         for a in (0, math.pi / 2, math.pi, 3 * math.pi / 2)]
    arcs = [g.addCircleArc(f[i], ctr, f[(i + 1) % 4]) for i in range(4)]
    loop_far = g.addCurveLoop(arcs)
    surf = g.addPlaneSurface([loop_far, loop_air])
    g.synchronize()
    n_up = int(220 * level)
    gmsh.model.mesh.setTransfiniteCurve(su, n_up, "Bump", 0.12)
    gmsh.model.mesh.setTransfiniteCurve(sl, n_up, "Bump", 0.12)
    bl = gmsh.model.mesh.field.add("BoundaryLayer")
    gmsh.model.mesh.field.setNumbers(bl, "CurvesList", curves + [sl])
    gmsh.model.mesh.field.setNumber(bl, "Size", FIRST_H)
    gmsh.model.mesh.field.setNumber(bl, "Ratio", BL_RATIO)
    # NbLayers is read only with BetaLaw; Thickness sets the stack (see module docstring).
    # Stack scaled with chord (same thickness/chord as the 0.129 m sections): the full 4.84 mm
    # stack on the 0.093 m tip chord makes gmsh fail with "Edge not recovered" (2026-12-15).
    gmsh.model.mesh.field.setNumber(bl, "Thickness", BL_THICK * min(1.0, c / 0.129))
    gmsh.model.mesh.field.setNumber(bl, "Quads", 1)
    gmsh.model.mesh.field.setNumbers(bl, "FanPointsList", [te_u])
    gmsh.model.mesh.field.setAsBoundaryLayer(bl)
    # wake refinement box
    box = gmsh.model.mesh.field.add("Box")
    for k, v in (("VIn", 0.015 * c / level), ("VOut", 2.0 * c), ("XMin", -0.1 * c),
                 ("XMax", 3.0 * c), ("YMin", -0.6 * c), ("YMax", 0.6 * c), ("Thickness", 1.0 * c)):
        gmsh.model.mesh.field.setNumber(box, k, v)
    gmsh.model.mesh.field.setAsBackgroundMesh(box)
    gmsh.option.setNumber("Mesh.MeshSizeExtendFromBoundary", 1)
    ext = gmsh.model.geo.extrude([(2, surf)], 0, 0, 0.01 * c, numElements=[1], recombine=True)
    g.synchronize()
    # physical groups: extrude returns [top, volume, lateral surfaces...] in curve order
    vol = [e for e in ext if e[0] == 3][0][1]
    top = ext[0][1]
    lat = [e[1] for e in ext if e[0] == 2][1:]
    n_far = 4
    far_s = lat[:n_far]
    air_s = lat[n_far:]
    gmsh.model.addPhysicalGroup(2, far_s, name="farfield")
    gmsh.model.addPhysicalGroup(2, air_s, name="airfoil")
    gmsh.model.addPhysicalGroup(2, [surf, top], name="frontAndBack")
    gmsh.model.addPhysicalGroup(3, [vol], name="fluid")
    gmsh.model.mesh.generate(3)
    gmsh.option.setNumber("Mesh.MshFileVersion", 2.2)
    out.mkdir(parents=True, exist_ok=True)
    mf = out / "mesh.msh"
    gmsh.write(str(mf))
    gmsh.finalize()
    return mf


def w(case: Path, rel: str, cls: str, obj: str, body: str) -> None:
    p = case / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    loc = rel.split("/")[0]
    p.write_text("FoamFile { version 2.0; format ascii; class %s; location \"%s\"; object %s; }\n%s\n"
                 % (cls, loc, obj, body))


def write_case(case: Path, name: str, re: float, alpha: float, model: str, iters: int) -> dict:
    c = SECTIONS[name][1]
    U = re * NU / c
    a = math.radians(alpha)
    ux, uy = U * math.cos(a), U * math.sin(a)
    k = 1.5 * (TU_PCT / 100 * U) ** 2
    om = k / (NUT_RATIO * NU)
    tu = TU_PCT
    rt = (1173.51 - 589.428 * tu + 0.2196 / tu ** 2) if tu <= 1.3 else 331.5 * (tu - 0.5658) ** -0.671
    lm = model == "LM"
    w(case, "constant/transportProperties", "dictionary", "transportProperties",
      f"transportModel Newtonian; nu {NU};")
    w(case, "constant/turbulenceProperties", "dictionary", "turbulenceProperties",
      f"simulationType RAS; RAS {{ RASModel {'kOmegaSSTLM' if lm else 'kOmegaSST'}; "
      "turbulence on; printCoeffs on; }")
    bnd_far = "farfield { type freestream; freestreamValue uniform %s; }"
    fields = {
        "U": ("volVectorField", "[0 1 -1 0 0 0 0]", f"({ux} {uy} 0)",
              f"farfield {{ type freestreamVelocity; freestreamValue uniform ({ux} {uy} 0); }}",
              "airfoil { type noSlip; }"),
        "p": ("volScalarField", "[0 2 -2 0 0 0 0]", "0",
              "farfield { type freestreamPressure; freestreamValue uniform 0; }",
              "airfoil { type zeroGradient; }"),
        "k": ("volScalarField", "[0 2 -2 0 0 0 0]", f"{k}", bnd_far % k,
              "airfoil { type fixedValue; value uniform 1e-14; }"),
        "omega": ("volScalarField", "[0 0 -1 0 0 0 0]", f"{om}", bnd_far % om,
                  "airfoil { type omegaWallFunction; value uniform 1e5; }"),
        "nut": ("volScalarField", "[0 2 -1 0 0 0 0]", "0", "farfield { type calculated; value uniform 0; }",
                "airfoil { type nutLowReWallFunction; value uniform 0; }"),
    }
    if lm:
        fields["ReThetat"] = ("volScalarField", "[0 0 0 0 0 0 0]", f"{rt}", bnd_far % rt,
                              "airfoil { type zeroGradient; }")
        fields["gammaInt"] = ("volScalarField", "[0 0 0 0 0 0 0]", "1", bnd_far % 1,
                              "airfoil { type zeroGradient; }")
    for fn, (cls, dim, internal, far, wall) in fields.items():
        w(case, f"0/{fn}", cls, fn, f"dimensions {dim}; internalField uniform {internal};\n"
          f"boundaryField {{ {far} {wall} frontAndBack {{ type empty; }} }}")
    turb = "ReThetat gammaInt " if lm else ""
    w(case, "system/fvSchemes", "dictionary", "fvSchemes", """
ddtSchemes { default steadyState; }
gradSchemes { default Gauss linear; grad(U) cellLimited Gauss linear 1; }
divSchemes { default none; div(phi,U) bounded Gauss linearUpwind grad(U);
  div(phi,k) bounded Gauss upwind; div(phi,omega) bounded Gauss upwind;
  div(phi,ReThetat) bounded Gauss upwind; div(phi,gammaInt) bounded Gauss upwind;
  div((nuEff*dev2(T(grad(U))))) Gauss linear; }
laplacianSchemes { default Gauss linear limited 0.5; }
interpolationSchemes { default linear; }
snGradSchemes { default limited 0.5; }
wallDist { method meshWave; }""")
    w(case, "system/fvSolution", "dictionary", "fvSolution", f"""
solvers {{ p {{ solver GAMG; smoother GaussSeidel; tolerance 1e-8; relTol 0.05; }}
  "(U|k|omega|ReThetat|gammaInt)" {{ solver smoothSolver; smoother symGaussSeidel; tolerance 1e-9;
  relTol 0.1; }} }}
SIMPLE {{ nNonOrthogonalCorrectors 1; consistent yes;
  residualControl {{ p 1e-6; U 1e-7; "(k|omega|{turb.strip().replace(' ', '|') or 'k'})" 1e-6; }} }}
relaxationFactors {{ equations {{ U 0.7; ".*" 0.6; }} fields {{ p 0.5; }} }}""")
    lift = [-math.sin(a), math.cos(a), 0.0]
    drag = [math.cos(a), math.sin(a), 0.0]
    w(case, "system/controlDict", "dictionary", "controlDict", f"""
application simpleFoam; startFrom latestTime; startTime 0; stopAt endTime; endTime {iters};
deltaT 1; writeControl timeStep; writeInterval {WRITE_EVERY}; purgeWrite {KEEP_WRITES};
writeFormat ascii; writePrecision 8; timeFormat general; runTimeModifiable true;
functions {{ }}""")
    info = dict(section=name, re=re, alpha_deg=alpha, model=model, chord_m=c, span_m=0.01 * c,
                U_mps=U, nu=NU, k=k, omega=om, ReThetat=rt, lift_dir=lift, drag_dir=drag,
                cofr_m=[0.25 * c, 0.0, 0.0], tu_pct=TU_PCT, nut_ratio=NUT_RATIO)
    (case / "case.json").write_text(json.dumps(info, indent=2) + "\n")
    return info


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0],
                                 epilog=__doc__.split("Usage")[1],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("section", choices=sorted(SECTIONS))
    ap.add_argument("re", type=float)
    ap.add_argument("alpha", type=float)
    ap.add_argument("outdir", type=Path)
    ap.add_argument("--level", type=float, default=1.0)
    ap.add_argument("--model", choices=("LM", "SST"), default="LM")
    ap.add_argument("--iters", type=int, default=4000)
    ap.add_argument("--meshdir", type=Path, help="cache for the polyMesh of (section, level)")
    a = ap.parse_args()
    if not os.environ.get("WM_PROJECT_DIR"):
        sys.exit("OpenFOAM environment not set: source /usr/share/openfoam/etc/bashrc first, "
                 "or use tools/wing_section_rans/run.sh")
    case = a.outdir
    case.mkdir(parents=True, exist_ok=True)
    cache = (a.meshdir or case.parent / "_mesh") / f"{a.section}_L{a.level:g}"
    env = os.environ.copy()
    if not (cache / "constant/polyMesh/boundary").exists():
        cache.mkdir(parents=True, exist_ok=True)
        mf = mesh(a.section, a.level, cache)
        (cache / "system").mkdir(exist_ok=True)
        w(cache, "system/controlDict", "dictionary", "controlDict",
          "application simpleFoam; startTime 0; endTime 1; deltaT 1; writeControl timeStep; "
          "writeInterval 1;")
        subprocess.run(["gmshToFoam", str(mf), "-case", str(cache)], check=True, env=env,
                       stdout=subprocess.DEVNULL)
        b = (cache / "constant/polyMesh/boundary").read_text()
        b = b.replace("type            patch;\n        physicalType    airfoil", "type wall;")
        import re as _re
        b = _re.sub(r"(frontAndBack\s*\{\s*type\s+)\w+", r"\1empty", b)
        b = _re.sub(r"(airfoil\s*\{\s*type\s+)\w+", r"\1wall", b)
        (cache / "constant/polyMesh/boundary").write_text(b)
    shutil.copytree(cache / "constant/polyMesh", case / "constant/polyMesh", dirs_exist_ok=True)
    info = write_case(case, a.section, a.re, a.alpha, a.model, a.iters)
    print(f"{case}: U {info['U_mps'] / 0.514444:.2f} kt ({info['U_mps']:.3f} m/s), "
          f"k {info['k']:.3e}, omega {info['omega']:.3g}, "
          f"ReThetat {info['ReThetat']:.0f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
