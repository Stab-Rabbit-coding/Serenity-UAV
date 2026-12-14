#!/usr/bin/env python3
"""nozzle64_cfd/mkcase.py -- axisymmetric (5 deg wedge) simpleFoam case of the 64 mm iris nozzle.

Purpose: the flap inner-face pressure distribution, to check the one-dimensional Delta-p of
tools/nozzle64_flap_loads.py that sizes the flaps (docs/NOZZLE_64MM_LOAD_STUDY.md section 7/8).
Geometry: the wetted inner radius r(z) MEASURED by nozzle64_flap_loads.flap_profile() (rendered
from nacelle_nozzle_iris_64mm.scad); the 2.52 in (64 mm) bore upstream; flap 2.5 mm thick; a still
ambient plenum downstream.  Inlet: uniform velocity set so the exit carries the 1-D design
dynamic pressure q_e (const_thrust bound).  Incompressible, k-omega SST, wall functions.
Limits: axisymmetric (the 8 discrete flaps, seal-flap steps and hinge lobes are smoothed), steady
RANS (no blade-pass unsteadiness), exit Mach ~0.47 treated incompressible.

Usage: python3 mkcase.py PROFILE_JSON OUT_DIR closed|open Q_E_PA [REFINE] [END_TIME]
  REFINE (default 1) scales the cell count in both directions (1 -> 16,480 cells, 2 -> 65,920,
  the 2026-12-13 'refined' mesh); END_TIME (default 3000) is the SIMPLE iteration limit.
  The grid-convergence study (2026-12-13, load study section 8) runs REFINE 2, 2.828, 4.
Author: Claude (Anthropic) under the direction of Stab-Rabbit-coding, 2026-12-13.
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""
import json
import math
import os
import shutil
import sys

prof_path, out, which, q_e = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])
REFINE = float(sys.argv[5]) if len(sys.argv) > 5 else 1.0
END_TIME = int(sys.argv[6]) if len(sys.argv) > 6 else 3000
P = json.load(open(prof_path))[which]
z = [v / 1000 for v in P["z"]]
r = [v / 1000 for v in P["r"]]
RHO, NU = 1.225, 1.46e-5
x0, x1, xe = -0.040, z[0], z[-1]
x3 = xe + 0.30
rb, rh, re = 0.032, r[0], r[-1]
rt, R = re + 0.0025, 0.20
ve = math.sqrt(2 * q_e / RHO)
u_in = ve * (re / rb) ** 2
k_in = 1.5 * (0.05 * u_in) ** 2
om_in = math.sqrt(k_in) / (0.09 ** 0.25 * 0.07 * 2 * rb)
a = math.radians(2.5)
case = os.path.join(out, which)
shutil.rmtree(case, ignore_errors=True)
for d in ("0", "constant", "system"):
    os.makedirs(os.path.join(case, d))
H = "FoamFile { version 2.0; format ascii; class %s; object %s; }\n"


def w(path, obj, body, cls="dictionary"):
    open(os.path.join(case, path), "w").write(H % (cls, obj) + body)


# vertex list: (x, y) pairs -> front/back wedge points
pts2 = [(x0, 0), (x1, 0), (xe, 0), (x3, 0),
        (x0, rb), (x1, rh), (xe, re), (x3, re),
        (xe, rt), (x3, rt), (xe, R), (x3, R)]
V = []
for (x, y) in pts2:
    V.append((x, y * math.cos(a), -y * math.sin(a)))
for (x, y) in pts2:
    V.append((x, y * math.cos(a), y * math.sin(a)))
n = len(pts2)
vs = "\n".join(f"  ({p[0]:.10f} {p[1]:.10f} {p[2]:.10f})" for p in V)


def hexb(a0, a1, b1, b0):
    return f"{a0} {a1} {b1} {b0} {a0 + n} {a1 + n} {b1 + n} {b0 + n}"


NR, NB1, NB2, NJ, NT, NO = (max(1, round(n * REFINE)) for n in (40, 40, 90, 120, 4, 50))
blocks = f"""
  hex ({hexb(0, 1, 5, 4)}) ({NB1} {NR} 1) simpleGrading (1 0.25 1)
  hex ({hexb(1, 2, 6, 5)}) ({NB2} {NR} 1) simpleGrading (1 0.25 1)
  hex ({hexb(2, 3, 7, 6)}) ({NJ} {NR} 1) simpleGrading (8 0.25 1)
  hex ({hexb(6, 7, 9, 8)}) ({NJ} {NT} 1) simpleGrading (8 1 1)
  hex ({hexb(8, 9, 11, 10)}) ({NJ} {NO} 1) simpleGrading (8 20 1)
"""
poly = " ".join(f"({zz:.10f} {rr * math.cos(a):.10f} {-rr * math.sin(a):.10f})" for zz, rr in zip(z[1:-1], r[1:-1]))
polyb = " ".join(f"({zz:.10f} {rr * math.cos(a):.10f} {rr * math.sin(a):.10f})" for zz, rr in zip(z[1:-1], r[1:-1]))
w("system/blockMeshDict", "blockMeshDict", f"""convertToMeters 1;
vertices (
{vs}
);
blocks ({blocks});
edges ( polyLine 5 6 ({poly}) polyLine {5 + n} {6 + n} ({polyb}) );
boundary (
  inlet   {{ type patch; faces (({0} {4} {4 + n} {0 + n})); }}
  duct    {{ type wall;  faces (({4} {5} {5 + n} {4 + n})); }}
  flap    {{ type wall;  faces (({5} {6} {6 + n} {5 + n})); }}
  te      {{ type wall;  faces (({6} {8} {8 + n} {6 + n})); }}
  ambient {{ type patch; faces (({8} {10} {10 + n} {8 + n}) ({10} {11} {11 + n} {10 + n})); }}
  outlet  {{ type patch; faces (({3} {7} {7 + n} {3 + n}) ({7} {9} {9 + n} {7 + n}) ({9} {11} {11 + n} {9 + n})); }}
  front   {{ type wedge; faces (({0} {1} {5} {4}) ({1} {2} {6} {5}) ({2} {3} {7} {6}) ({6} {7} {9} {8}) ({8} {9} {11} {10})); }}
  back    {{ type wedge; faces (({0 + n} {4 + n} {5 + n} {1 + n}) ({1 + n} {5 + n} {6 + n} {2 + n}) ({2 + n} {6 + n} {7 + n} {3 + n}) ({6 + n} {8 + n} {9 + n} {7 + n}) ({8 + n} {10 + n} {11 + n} {9 + n})); }}
  axis    {{ type empty; faces (); }}
);
mergePatchPairs ();
""")
walls = "duct|flap|te"
w("0/U", "U", f"""dimensions [0 1 -1 0 0 0 0]; internalField uniform (0 0 0);
boundaryField {{
  inlet {{ type fixedValue; value uniform ({u_in:.4f} 0 0); }}
  "({walls})" {{ type noSlip; }}
  ambient {{ type pressureInletOutletVelocity; value uniform (0 0 0); }}
  outlet {{ type inletOutlet; inletValue uniform (0 0 0); value uniform (0 0 0); }}
  "(front|back)" {{ type wedge; }}
  axis {{ type empty; }}
}}
""", "volVectorField")
w("0/p", "p", f"""dimensions [0 2 -2 0 0 0 0]; internalField uniform 0;
boundaryField {{
  inlet {{ type zeroGradient; }}
  "({walls})" {{ type zeroGradient; }}
  ambient {{ type totalPressure; p0 uniform 0; value uniform 0; }}
  outlet {{ type fixedValue; value uniform 0; }}
  "(front|back)" {{ type wedge; }}
  axis {{ type empty; }}
}}
""", "volScalarField")
for fld, dim, val, wf in (("k", "[0 2 -2 0 0 0 0]", k_in, "kqRWallFunction"),
                          ("omega", "[0 0 -1 0 0 0 0]", om_in, "omegaWallFunction")):
    w(f"0/{fld}", fld, f"""dimensions {dim}; internalField uniform {val:.6g};
boundaryField {{
  inlet {{ type fixedValue; value uniform {val:.6g}; }}
  "({walls})" {{ type {wf}; value uniform {val:.6g}; }}
  "(ambient|outlet)" {{ type inletOutlet; inletValue uniform {val * 1e-3:.6g}; value uniform {val:.6g}; }}
  "(front|back)" {{ type wedge; }}
  axis {{ type empty; }}
}}
""", "volScalarField")
w("0/nut", "nut", f"""dimensions [0 2 -1 0 0 0 0]; internalField uniform 0;
boundaryField {{
  inlet {{ type calculated; value uniform 0; }}
  "({walls})" {{ type nutkWallFunction; value uniform 0; }}
  "(ambient|outlet)" {{ type calculated; value uniform 0; }}
  "(front|back)" {{ type wedge; }}
  axis {{ type empty; }}
}}
""", "volScalarField")
w("constant/transportProperties", "transportProperties", f"transportModel Newtonian; nu {NU};\n")
w("constant/turbulenceProperties", "turbulenceProperties", "simulationType RAS; RAS { RASModel kOmegaSST; turbulence on; printCoeffs off; }\n")
w("system/controlDict", "controlDict", """application simpleFoam; startFrom latestTime; startTime 0; stopAt endTime;
endTime %d; deltaT 1; writeControl timeStep; writeInterval 500; purgeWrite 1; writeFormat ascii;
writePrecision 8; timeFormat general; runTimeModifiable true;
""" % END_TIME)
w("system/fvSchemes", "fvSchemes", """ddtSchemes { default steadyState; }
gradSchemes { default cellLimited Gauss linear 1; }
divSchemes { default none; div(phi,U) bounded Gauss linearUpwind grad(U); div(phi,k) bounded Gauss upwind;
  div(phi,omega) bounded Gauss upwind; div((nuEff*dev2(T(grad(U))))) Gauss linear; }
laplacianSchemes { default Gauss linear limited 0.5; }
interpolationSchemes { default linear; }
snGradSchemes { default limited 0.5; }
wallDist { method meshWave; }
""")
w("system/fvSolution", "fvSolution", """solvers {
  p { solver GAMG; tolerance 1e-7; relTol 0.05; smoother GaussSeidel; }
  "(U|k|omega)" { solver smoothSolver; smoother symGaussSeidel; tolerance 1e-8; relTol 0.1; }
}
SIMPLE { nNonOrthogonalCorrectors 1; consistent yes; residualControl { p 1e-5; U 1e-6; "(k|omega)" 1e-6; } }
relaxationFactors { equations { U 0.7; ".*" 0.7; } fields { p 0.5; } }
""")
json.dump({"refine": REFINE, "cells": NR * (NB1 + NB2 + NJ) + NJ * (NT + NO), "u_in": u_in, "ve": ve, "q_e": q_e, "re": re, "rh": rh, "xe": xe, "x1": x1},
          open(os.path.join(case, "case.json"), "w"))
print(case, f"u_in {u_in:.2f} m/s  ve {ve:.1f} m/s  re {re * 1000:.2f} mm")
