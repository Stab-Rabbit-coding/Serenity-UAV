#!/usr/bin/env python3
"""brief_j_measure.py -- measure a Brief J option on the real F1 pod render.

For one F1-B design (an `nozzle_servo_f1b_params.scad`-format file) and a pedestal selection, this
renders, in a scratch copy of airframe/openscad/nacelles (the repo copy is never touched):
  * the starboard pod under P64_NOZ_LAYOUT="F1" with the pedestals on, and with them off;
  * the servo drive cut set nsv_pod_cuts(), the ESC bay cut esc_bay_cut(), and the outer mould line
    nsv_outer() (canonical shell + resized dorsal shroud);
and reports
  * the minimum wall from the servo cuts to the ESC bay cut, sampled only where the servo-cut
    surface lies INSIDE the outer mould line (points in open air outside the skin are not
    walls).  This replaces the r < 46 mm mask of the first draft (adversarial review finding 3,
    2026-11-29);
  * the pedestal volume and mass (pod with minus without), at SLS PA CF 1.08 g/cm3 (the repo's
    mass-tool density);
  * loose bodies (anything not connected to the main pod) and whether the main body is watertight.

Usage:  /usr/bin/python3 tools/brief_j_measure.py PARAMS.scad --pedestals 1,1 --tag J1a
            [--scratch DIR] [--json OUT.json] [--side -1]

Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP (GitHub Stab-Rabbit-coding) -- owner direction.
AI note: Tool by Claude (Claude Opus 5.5, Anthropic), 2026-11-29, per AGENTS.md sec. 3.
         Measurement on a mesh; ENGINEERING REVIEW REQUIRED before any result is applied.
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

import numpy as np
import trimesh

REPO = Path(__file__).resolve().parents[1]
NAC = REPO / "airframe" / "openscad" / "nacelles"
RHO = 1.08e-3  # g/mm3, SLS PA CF
WEB_REQUIRED = 2.0 + 2 * 0.3  # mm
RENDER = ["-D", "SWIRL_DIR=1", "-D", "PYLON_SIDE=1", "-D", "NACELLE_SIDE=1",
          "-D", 'P64_NOZ_LAYOUT="F1"']


SKIN_TOL = 0.5  # mm outside the OML still counted as a web sample (P2-5)


def set_side(side: int) -> None:
    """Render the starboard (+1) or port (-1) pod.  ESC A's skin rebate picks a different measured
    skin grid on each side, so the port web is measured, not assumed to mirror (Brief J cycle 3)."""
    for k in ("SWIRL_DIR", "PYLON_SIDE", "NACELLE_SIDE"):  # pod header: port is -1 for all three
        RENDER[RENDER.index(next(x for x in RENDER if x.startswith(k)))] = f"{k}={side}"


def _scad(work: Path, name: str, body: str) -> Path:
    p = work / f"{name}.scad"
    p.write_text("P64_NO_RENDER = 1;\n"
                 f"include <{work / 'nac' / 'nacelle_pod_64mm_tandem.scad'}>\n"
                 "$nsv_side = PYLON_SIDE;\n" + body + "\n")
    return p


def _render(src: Path, out: Path, extra=()) -> trimesh.Trimesh:
    subprocess.run(["openscad", "--backend=manifold", "-o", str(out), str(src), *RENDER, *extra],
                   check=True, capture_output=True, cwd=src.parent)
    return trimesh.load_mesh(out)


def stage(params: Path, work: Path) -> Path:
    """Copy airframe/openscad/nacelles into work/nac with `params` as the F1-B parameters."""
    nac = work / "nac"
    if nac.exists():
        shutil.rmtree(nac)
    shutil.copytree(NAC, nac)
    for f in nac.glob("*.scad"):  # relative mesh imports -> absolute, so the copy renders alike
        t = f.read_text()
        t2 = re.sub(r'"(\.\./)+stls/', f'"{REPO / "airframe" / "stls"}/', t)
        if t2 != t:
            f.write_text(t2)
    shutil.copy(params, nac / "nozzle_servo_f1b_params.scad")
    return nac


def measure(params: Path, pedestals: str, work: Path) -> dict:
    nac = stage(params, work)
    ped = ["-D", f"NSV_PEDESTALS=[{pedestals}]"]
    pod_p = _render(nac / "nacelle_pod_64mm_tandem.scad", work / "pod_p.stl", ped)
    pod_n = _render(nac / "nacelle_pod_64mm_tandem.scad", work / "pod_n.stl",
                    ["-D", "NSV_PEDESTALS=[0,0]"])
    cuts = _render(_scad(work, "cuts", "nsv_pod_cuts();"), work / "cuts.stl", ped)
    bay = _render(_scad(work, "bay", "esc_bay_cut();"), work / "bay.stl")
    oml = _render(_scad(work, "oml", "nsv_outer();"), work / "oml.stl")
    pts, _ = trimesh.sample.sample_surface_even(cuts, 60000)
    # chunked: whole-array containment / proximity queries exhausted the session memory
    # Keep samples inside the OML or within SKIN_TOL outside it (code review P2-5, 2026-12-06): a
    # strict contains() dropped samples on the skin edge, where a web can be thinnest.
    oq = trimesh.proximity.ProximityQuery(oml)
    sd = np.concatenate([oq.signed_distance(c) for c in np.array_split(pts, 30)])
    pts = pts[sd >= -SKIN_TOL]   # trimesh: positive inside, negative outside
    if len(pts) == 0:
        raise ValueError("no servo-cut samples inside the OML: check the render and the side")
    pq = trimesh.proximity.ProximityQuery(bay)
    gap = -np.concatenate([pq.signed_distance(c) for c in np.array_split(pts, 30)])
    k = int(np.argmin(gap))
    bodies = [c for c in trimesh.graph.split(pod_p, only_watertight=False) if abs(c.volume) > 1.0]
    main = max(bodies, key=lambda c: c.volume)
    p = pts[k]
    return {
        "pedestals": pedestals,
        "wall_to_esc_bay_mm": float(gap[k]),
        "wall_at": {"r": float(np.hypot(p[0], p[1])),
                    "az": float(np.degrees(np.arctan2(p[1], p[0])) % 360), "z": float(p[2])},
        "samples_inside_oml": len(pts),
        "pedestal_mm3": float(pod_p.volume - pod_n.volume),
        "pedestal_g": float((pod_p.volume - pod_n.volume) * RHO),
        "loose_bodies_mm3": [round(float(c.volume), 1) for c in bodies
                             if c is not main and c.volume > 0],
        "main_watertight": bool(main.is_watertight),
        # Brief K / standoff audit: every servo-cut to ESC-cut web >= 2.0 mm land (AGENTS.md sec. 7,
        # convention) + 2 x 0.3 mm SLS tolerance
        "web_required_mm": WEB_REQUIRED,
        "web_pass": bool(gap[k] >= WEB_REQUIRED),
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("params", type=Path)
    ap.add_argument("--pedestals", default="1,1")
    ap.add_argument("--tag", default="")
    ap.add_argument("--scratch", type=Path)
    ap.add_argument("--json", type=Path)
    ap.add_argument("--side", type=int, choices=(1, -1), default=1,
                    help="+1 starboard (default), -1 port")
    a = ap.parse_args(argv)
    set_side(a.side)
    work = a.scratch or Path(tempfile.mkdtemp(prefix="brief_j_"))
    work.mkdir(parents=True, exist_ok=True)
    r = {"tag": a.tag, "params": str(a.params), "side": a.side,
         **measure(a.params.resolve(), a.pedestals, work)}
    print(json.dumps(r, indent=1))
    if a.json:
        a.json.write_text(json.dumps(r, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
