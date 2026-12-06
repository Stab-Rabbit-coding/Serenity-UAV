#!/usr/bin/env python3
"""brief_l_lug_wall.py -- Brief L: the wall between each CM07 lug hole and the servo case pocket.

For each option this renders the starboard F1 pod (scratch copy; the repo is never touched) with
the option's SCAD overrides and measures, on the mesh:
  * the wall from each lug hole to the case pocket: rays from the hole axis toward the case centre
    (axial, the pocket end face is a Z plane in the servo frame), wall = second hit - first hit, at
    eight depths down the hole;
  * pedestal volume / mass (pod with minus without pedestals) and loose bodies;
  * the servo-cut to ESC-cut web (brief_j_measure.py's method): the insert bore is a cut.
The wall expected from the geometry is 2.0 (hole past the case end, REF-ACT-006) - end clearance -
hole radius; the mesh value cross-checks it.

Usage:  python tools/brief_l_lug_wall.py [--only L0,L1,L2] [--scratch DIR] [--json OUT]

Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP (GitHub Stab-Rabbit-coding) -- owner direction.
AI note: Tool by Claude (Claude Opus 5.5, Anthropic), 2026-12-06, per AGENTS.md sec. 3.
         Measurement on a mesh; ENGINEERING REVIEW REQUIRED before any result is applied.
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""

from __future__ import annotations

import argparse
import json
import math
import re
import tempfile
from pathlib import Path

import numpy as np
import trimesh

import brief_j_measure as bm

PARAMS = bm.NAC / "nozzle_servo_f1b_params.scad"
OPTIONS = {
    "L0": {"NSV_LUG_END_CLR": "0.6", "NSV_M2_INSERT": "[1.6,4.0]"},   # as drawn
    "L1": {"NSV_LUG_END_CLR": "0", "NSV_M2_INSERT": "[1.6,4.0]"},     # case-backed pilot
    "L2": {"NSV_LUG_END_CLR": "0", "NSV_M2_INSERT": "[3.2,4.0]"},     # case-backed heat-set insert
    # M1.6 thread-former (pilot dia 1.3, ESTIMATE), pilot shifted 0.1 outboard, 0.3 slip clearance
    "L3": {"NSV_LUG_END_CLR": "0.3", "NSV_M2_INSERT": "[1.3,4.0]", "NSV_LUG_PILOT_SHIFT": "0.1"},
}
L_BODY, H_BODY, LUG = 20.5, 19.0, (28.5, 1.2, 13.4)   # REF-ACT-006 (nozzle_servo_f1b_params.scad)
HOLE_DZ, HOLE_PAST_END, STUB = 24.5 / 2, 2.0, 4.99


def _param(name: str) -> list[float]:
    m = re.search(name + r"\s*=\s*\[([^\]]*)\]", PARAMS.read_text())
    if m is None:
        raise ValueError(name)
    return [float(x) for x in m.group(1).split(",")]


SHIFT = 0.0  # set per option from NSV_LUG_PILOT_SHIFT


def hole_rays(depths=np.linspace(0.75, 3.75, 7)):
    """Ray origins on each hole axis and the unit direction toward the case centre (world).

    Depths start below the lug clearance (NSV_CLR 0.6 under the lug is the lug slot, not wall)."""
    shaft = _param("NF1_SHAFT")
    az = float(re.search(r"NF1_SHAFT_AZ\s*=\s*([\d.]+)", PARAMS.read_text()).group(1))
    r0 = math.hypot(shaft[0], shaft[1])
    zc = shaft[2] - (L_BODY - STUB) + L_BODY / 2
    y0 = -(1.5 + H_BODY) + LUG[2] - LUG[1]          # lug underside
    c, s = math.cos(math.radians(az)), math.sin(math.radians(az))
    out = []
    for i, dz in enumerate((-HOLE_DZ, HOLE_DZ)):
        zh = zc + dz + math.copysign(SHIFT, dz)
        o = np.array([[r0 * c - (y0 - d) * s, r0 * s + (y0 - d) * c, zh] for d in depths])
        out.append(("fwd" if i == 0 else "aft", o, np.array([0, 0, -math.copysign(1, dz)])))
    return out


def wall(mesh: trimesh.Trimesh) -> dict[str, float]:
    res = {}
    for name, o, u in hole_rays():
        w = []
        for p in o:
            loc, _, _ = mesh.ray.intersects_location([p], [u])
            t = np.sort((loc - p) @ u)
            t = t[t > 1e-6]
            w.append(float(t[1] - t[0]) if len(t) >= 2 else float("nan"))
        res[name] = round(min(w), 3)
    return res


def measure(tag: str, work: Path) -> dict:
    global SHIFT
    o = OPTIONS[tag]
    SHIFT = float(o.get("NSV_LUG_PILOT_SHIFT", 0))
    nac = bm.stage(PARAMS, work)
    extra = [x for k, v in o.items() for x in ("-D", f"{k}={v}")]
    pod = bm._render(nac / "nacelle_pod_64mm_tandem.scad", work / f"pod_{tag}.stl", extra)
    pod0 = bm._render(nac / "nacelle_pod_64mm_tandem.scad", work / f"pod0_{tag}.stl",
                      extra + ["-D", "NSV_PEDESTALS=[0,0]"])
    cuts = bm._render(bm._scad(work, "cuts", "nsv_pod_cuts();"), work / f"cuts_{tag}.stl", extra)
    bay = bm._render(bm._scad(work, "bay", "esc_bay_cut();"), work / "bay.stl")
    oml = bm._render(bm._scad(work, "oml", "nsv_outer();"), work / "oml.stl")
    pts, _ = trimesh.sample.sample_surface_even(cuts, 60000)
    pts = pts[np.concatenate([oml.contains(c) for c in np.array_split(pts, 30)])]
    pq = trimesh.proximity.ProximityQuery(bay)
    gap = -np.concatenate([pq.signed_distance(c) for c in np.array_split(pts, 30)])
    bodies = [c for c in trimesh.graph.split(pod, only_watertight=False) if abs(c.volume) > 1.0]
    main = max(bodies, key=lambda c: c.volume)
    end_clr, hole_d = float(o["NSV_LUG_END_CLR"]), float(o["NSV_M2_INSERT"][1:].split(",")[0])
    return {
        "tag": tag, "overrides": o,
        "wall_expected_mm": round(HOLE_PAST_END + SHIFT - end_clr - hole_d / 2, 3),
        "wall_mesh_mm": wall(pod),
        "pedestal_g": round((pod.volume - pod0.volume) * bm.RHO, 3),
        "esc_web_mm": round(float(gap.min()), 3),
        "loose_bodies_mm3": [round(float(c.volume), 1) for c in bodies if c is not main],
        "main_watertight": bool(main.is_watertight),
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--only", default=",".join(OPTIONS))
    ap.add_argument("--scratch", type=Path)
    ap.add_argument("--json", type=Path)
    a = ap.parse_args(argv)
    work = a.scratch or Path(tempfile.mkdtemp(prefix="brief_l_"))
    work.mkdir(parents=True, exist_ok=True)
    out = [measure(t, work) for t in a.only.split(",")]
    print(json.dumps(out, indent=1))
    if a.json:
        a.json.write_text(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
