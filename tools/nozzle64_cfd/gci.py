#!/usr/bin/env python3
"""nozzle64_cfd/gci.py -- three-mesh grid-convergence check of the flap hinge moment.

Reads three post.py JSON outputs (fine, medium, coarse) and their case.json cell counts and reports
the refinement ratios, the solution changes, the apparent order and a grid-convergence index by
the Richardson-extrapolation procedure in the form Roache introduced (fixed point iteration for the
order p with the sign of the change ratio, GCI_fine = 1.25 e_a / (r21^p - 1)).  When the changes
alternate in sign (oscillatory convergence) the apparent order and GCI are not reliable; the tool
then says so and reports the max-min spread of the three solutions as the discretization band.
Grid spacing h = (1 / N)^(1/2): the wedge is one cell thick, so the mesh is two-dimensional.

Reference: the GCI form follows Roache, P. J. (1994), "Perspective: a method for uniform reporting
of grid refinement studies", J. Fluids Eng. 116(3): 405-413 -- UNVERIFIED in this repository (not
fetched; asme.org unreachable from the session), so no equation number is cited.

Usage: python3 gci.py FINE_CASE MEDIUM_CASE COARSE_CASE [--json OUT]
  (each CASE is a solved case directory; post.py is run on it)
Author: Claude (Anthropic) under the direction of Stab-Rabbit-coding, 2026-12-14.
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""
import argparse
import json
import math
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def solve(case):
    out = subprocess.run([sys.executable, os.path.join(HERE, "post.py"), case],
                         check=True, capture_output=True, text=True).stdout
    d = json.loads(out)
    cj = json.load(open(os.path.join(case, "case.json")))
    return {"case": case, "cells": cj["cells"], "time": d["time"], "M_Nmm": d["M_flap_Nmm"],
            "F_N": d["F_flap_N"], "M_1D_Nmm": d["M_1D_Nmm"], "s_cp_mm": d["s_cp_mm"]}


def gci(n, phi):
    """n, phi: (fine, medium, coarse).  Returns the study dictionary."""
    r21, r32 = math.sqrt(n[0] / n[1]), math.sqrt(n[1] / n[2])
    e21, e32 = phi[1] - phi[0], phi[2] - phi[1]
    out = {"r21": r21, "r32": r32, "e21": e21, "e32": e32,
           "spread_pct": 100 * (max(phi) - min(phi)) / abs(phi[0])}
    if e21 == 0 or e32 == 0:
        out["note"] = "a zero change: grid-independent to the printed precision"
        return out
    s = math.copysign(1.0, e32 / e21)
    p = 1.0
    for _ in range(500):
        q = math.log((r21 ** p - s) / (r32 ** p - s))
        p = abs(math.log(abs(e32 / e21)) + q) / math.log(r21)
    e_a = abs(e21 / phi[0])
    out.update({"oscillatory": s < 0, "p": p,
                "phi_ext": (r21 ** p * phi[0] - phi[1]) / (r21 ** p - 1),
                "gci_fine_pct": 100 * 1.25 * e_a / (r21 ** p - 1)})
    if s < 0:
        out["note"] = ("oscillatory convergence: apparent order and GCI not reliable; "
                       "use the spread of the three solutions as the band")
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("cases", nargs=3)
    ap.add_argument("--json")
    a = ap.parse_args()
    sol = [solve(c) for c in a.cases]
    st = gci([x["cells"] for x in sol], [x["M_Nmm"] for x in sol])
    st["ratio_cfd_1d"] = [x["M_Nmm"] / x["M_1D_Nmm"] for x in sol]
    res = {"solutions": sol, "moment_study": st}
    print(json.dumps(res, indent=1))
    if a.json:
        json.dump(res, open(a.json, "w"), indent=1)


if __name__ == "__main__":
    main()
