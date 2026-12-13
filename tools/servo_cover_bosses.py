#!/usr/bin/env python3
"""servo_cover_bosses.py -- find floor-anchored screw-boss sites for the F1 servo cover.

WHY THIS EXISTS
---------------
Owner decision 2026-11-30: the F1 servo cover's forward edge is a tongue under a skin lip, and all
cover screws go aft or on the sides.  The 2026-12-01 rim scan found no site on the cover rim with a
full 2.0 mm wall round an M2 insert: the skin under the opening is cut or hollow.  So each screw
needs a BOSS: a radial column from the pocket floor up to the cover's inner face, like the lug
pedestals, placed clear of everything the drive cuts or sweeps.

METHOD
  * Renders, in a scratch copy (tools/brief_j_measure.stage; the repo copy is never touched), for
    one F1-B parameter file:
      - the KEEP-OUT: nsv_drive_cuts() (servo pocket, moving sweep at 2 x NSV_CLR, service wells,
        bellcrank well, pivot bore, lug envelope and pilots) plus the servo's and the lugs' radial
        lift-out paths (the servo is serviced through the opening);
      - ESC A's bay cut esc_bay_cut(), and the outer mould line nsv_outer();
      - the cover opening span (NSV_SPINE_Z / NSV_SPINE_AZ, echoed by OpenSCAD).
  * Candidate screw axes are radial, on a 0.5 deg x 0.5 mm grid over the opening.  A boss is a
    cylinder of radius RB = insert/2 + 2.0 mm wall (AGENTS.md sec. 7) from R_ANCHOR (in the pocket
    floor, bore wall r 34.7 to floor r 36.4) out to the cover's inner face (the OML scaled by
    1 - NSV_COVER_T / 48, as offset_skin_inner() does).
  * Gates, all on the render (distances from tools/mesh_field.py, less its error bound):
      - boss clear of the keep-out: min over the axis of (distance - RB) >= 0;
      - insert bore to ESC A's cut >= 2.6 mm (Brief K K1: 2.0 land + 2 x 0.3 SLS tolerance);
      - screw centre >= EDGE_MIN from every opening edge (Brief K: insert/2 + 2.0 = 3.6 mm), so the
        cover keeps material round its Ø2.4 clearance hole and the boss lies under the cover.
  * The margin reported is the smallest of the three, in mm.

Usage:  /usr/bin/python3 tools/servo_cover_bosses.py PARAMS.scad --tag J1a [--json OUT] [--fig OUT]
            [--region AZ0 AZ1 Z0 Z1]
Example: /usr/bin/python3 tools/servo_cover_bosses.py \
            docs/figures/brief_j/nozzle_servo_f1b_params_J1a.scad --tag J1a --region 238 315 112 160
Needs:  OpenSCAD (manifold backend), numpy, scipy, trimesh, matplotlib (--fig).  ~6 min.

Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP (GitHub Stab-Rabbit-coding) -- owner direction.
AI note: Tool by Claude (Claude Opus 5.5, Anthropic), 2026-12-05, per AGENTS.md sec. 3.
         Measurement on a mesh; ENGINEERING REVIEW REQUIRED before any result is applied.
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""

from __future__ import annotations

import argparse
import json
import math
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

import numpy as np
import trimesh

sys.path.insert(0, str(Path(__file__).resolve().parent))
import brief_j_measure as bjm  # noqa: E402
from mesh_field import MeshField  # noqa: E402

INSERT_D, INSERT_L = 3.2, 4.0  # M2 x 3 heat-set insert, repo convention (NSV cover screws)
WALL = 2.0  # AGENTS.md sec. 7 insert wall
RB = INSERT_D / 2 + WALL  # boss radius, 3.6 mm
EDGE_MIN = INSERT_D / 2 + WALL  # Brief K: screw centre to any cut edge
WEB_ESC = 2.0 + 2 * 0.3  # Brief K K1
COVER_T, R_REF = 1.6, 48.0  # NSV_COVER_T and offset_skin_inner()'s reference radius
R_ANCHOR = 35.5  # boss root, inside the floor (bore 34.7, floor 36.4)
BOX = [[-32.0, -58.0, 100.0], [30.0, -26.0, 170.0]]  # crop round the servo region, nacelle frame

KEEPOUT = """
module nsv_lift() { translate(20 * [cos(NV_SHAFT_AZ), sin(NV_SHAFT_AZ), 0]) children(); }
// 2026-12-06 (Brief L): the moving parts are nsv_sweep_tight() (each part hulled on its own), not
// nsv_drive_cuts()'s nsv_sweep() -- that hulls the whole mechanism per stroke step, a convex block
// that read the option A bosses at az 300 as -5.0 / -0.2 mm when they clear the moving parts by
// 2.4 mm.  The other drive cuts are listed explicitly.
union() {
    nsv_sweep_tight(2 * NSV_CLR + 1.45);
    nsv_servo_body(NSV_CLR);
    hull() { nsv_lug_envelope(NSV_CLR); nsv_lug_envelope(NSV_CLR, 8); }
    nsv_lug_inserts();
    translate(NV_C) rotate([0, 0, NV_C_AZ]) rotate([0, 90, 0])
        translate([0, 0, -1.5]) cylinder(r = max(NV_L_OUT, NV_L_IN) + 2.5, h = 12, $fn = 48);
    hull() { nsv_servo_body(NSV_CLR); nsv_lift() nsv_servo_body(NSV_CLR); }
    hull() { nsv_lug_envelope(NSV_CLR); nsv_lug_envelope(NSV_CLR, 20); }
}
nsv_echo_span();
"""


def _echo(log: str, name: str) -> list[float]:
    m = re.search(name + r" = \[([^\]]*)\]", log)
    if not m:
        raise RuntimeError(f"OpenSCAD did not echo {name}")
    return [float(x) for x in m.group(1).split(",")]


def render_set(params: Path, work: Path) -> dict:
    nac = bjm.stage(params, work)
    src = bjm._scad(work, "keepout", KEEPOUT)
    out = work / "keepout.stl"
    r = subprocess.run(["openscad", "--backend=manifold", "-o", str(out), str(src), *bjm.RENDER],
                       check=True, capture_output=True, text=True, cwd=src.parent)
    log = r.stdout + r.stderr
    return {
        "nac": nac,
        "keepout": trimesh.load_mesh(out),
        "bay": bjm._render(bjm._scad(work, "bay", "esc_bay_cut();"), work / "bay.stl"),
        "oml": bjm._render(bjm._scad(work, "oml", "nsv_outer();"), work / "oml.stl"),
        "span_z": _echo(log, "SPAN_Z"),
        "span_az": _echo(log, "SPAN_AZ"),
    }


def oml_r(oml: trimesh.Trimesh, az: np.ndarray, z: np.ndarray) -> np.ndarray:
    """Outer-mould-line radius on radial rays at (az, z), nacelle frame (outermost crossing).

    One plane section per distinct Z, then each ray against that section's segments (ray casting
    the 600k-face OML directly took minutes)."""
    r = np.full(len(az), np.nan)
    for zz in np.unique(z):
        seg = trimesh.intersections.mesh_plane(oml, [0, 0, 1], [0, 0, zz])
        if len(seg) == 0:
            continue
        p, q = seg[:, 0, :2], seg[:, 1, :2]
        for i in np.nonzero(z == zz)[0]:
            a = math.radians(az[i])
            u = np.array([math.cos(a), math.sin(a)])
            # solve s*u = p + t*(q - p), 0 <= t <= 1, s > 0
            e = q - p
            den = u[0] * e[:, 1] - u[1] * e[:, 0]
            ok = np.abs(den) > 1e-12
            s = np.where(ok, (p[:, 0] * e[:, 1] - p[:, 1] * e[:, 0]) / np.where(ok, den, 1), -1)
            tt = np.where(ok, (p[:, 0] * u[1] - p[:, 1] * u[0]) / np.where(ok, den, 1), -1)
            hit = ok & (s > 0) & (tt >= 0) & (tt <= 1)
            if np.any(hit):
                r[i] = s[hit].max()
    return r


def scan(rs: dict, d_az: float = 0.5, d_z: float = 0.5, region=None) -> dict:
    """Margins on a grid; `region` = (az0, az1, z0, z1) scans past the opening (edge rule then
    reads negative outside it: the opening would have to grow to take the boss)."""
    (z0, z1), (a0, a1) = rs["span_z"], rs["span_az"]
    g = region or (a0, a1, z0, z1)
    azs = np.arange(g[0], g[1] + 1e-9, d_az)
    zs = np.arange(g[2], g[3] + 1e-9, d_z)
    A, Z = np.meshgrid(azs, zs, indexing="ij")
    a, z = A.ravel(), Z.ravel()
    r_in = oml_r(rs["oml"], a, z) * (1 - COVER_T / R_REF)
    ko, esc = MeshField(rs["keepout"], BOX), MeshField(rs["bay"], BOX)
    err = max(ko.err_mm, esc.err_mm)
    # boss axis samples, R_ANCHOR .. r_in, 0.25 mm apart (fixed count, scaled per candidate)
    t = np.linspace(0, 1, 49)
    rr = R_ANCHOR + t[None, :] * (np.nan_to_num(r_in, nan=R_ANCHOR)[:, None] - R_ANCHOR)
    er = np.stack([np.cos(np.radians(a)), np.sin(np.radians(a))], 1)
    pts = np.concatenate([rr[..., None] * er[:, None, :],
                          np.broadcast_to(z[:, None, None], rr.shape + (1,))], 2)
    boss = ko(pts.reshape(-1, 3)).reshape(rr.shape).min(1) - RB - err
    # insert bore (Ø3.2 x 4 under the cover face) to ESC A's cut
    ti = np.linspace(0, 1, 9)
    ri = (r_in[:, None] - INSERT_L * (1 - ti[None, :]))
    pi = np.concatenate([np.nan_to_num(ri)[..., None] * er[:, None, :],
                         np.broadcast_to(z[:, None, None], ri.shape + (1,))], 2)
    web = esc(pi.reshape(-1, 3)).reshape(ri.shape).min(1) - INSERT_D / 2 - err - WEB_ESC
    rad = np.radians
    edge = np.minimum.reduce([r_in * rad(a - a0), r_in * rad(a1 - a), z - z0, z1 - z]) - EDGE_MIN
    margin = np.minimum.reduce([boss, web, edge])
    margin[np.isnan(r_in)] = np.nan
    return {"azs": azs, "zs": zs, "margin": margin.reshape(A.shape), "boss": boss.reshape(A.shape),
            "web": web.reshape(A.shape), "edge": edge.reshape(A.shape),
            "r_in": r_in.reshape(A.shape), "err_mm": err}


def zones(s: dict, span_az, span_z) -> dict:
    """Best site in each zone the owner allows: aft (last 12 mm), lower side, upper side."""
    (a0, a1), (_, z1) = span_az, span_z
    A, Z = np.meshgrid(s["azs"], s["zs"], indexing="ij")
    am = (a0 + a1) / 2
    masks = {
        "aft-lower": (Z >= z1 - 12) & (A < am),
        "aft-upper": (Z >= z1 - 12) & (A >= am),
        "side-lower": (Z < z1 - 12) & (A < am),
        "side-upper": (Z < z1 - 12) & (A >= am),
    }
    out = {}
    for k, m in masks.items():
        mg = np.where(m & np.isfinite(s["margin"]), s["margin"], -np.inf)
        i = np.unravel_index(int(np.argmax(mg)), mg.shape)
        out[k] = {"az": float(s["azs"][i[0]]), "z": float(s["zs"][i[1]]),
                  # JSON has no Infinity: a site with no finite margin is written as null
                  "margin_mm": (float(mg[i]) if np.isfinite(mg[i]) else None),
                  "boss_mm": float(s["boss"][i]),
                  "web_mm": float(s["web"][i]), "edge_mm": float(s["edge"][i]),
                  "r_cover_in": float(s["r_in"][i]),
                  "feasible_cells": int(np.sum(m & (s["margin"] >= 0)))}
    return out


def figure(s: dict, best: dict, tag: str, path: Path) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(7, 6))
    m = np.clip(s["margin"], -3, 3)
    pc = ax.pcolormesh(s["azs"], s["zs"], m.T, cmap="RdYlGn", vmin=-3, vmax=3, shading="nearest")
    ax.contour(s["azs"], s["zs"], s["margin"].T, levels=[0], colors="k", linewidths=0.8)
    for k, b in best.items():
        ax.plot(b["az"], b["z"], "ko", ms=4)
        mtxt = "n/a" if b["margin_mm"] is None else format(b["margin_mm"], "+.2f")
        ax.annotate(f"{k}\n{mtxt} mm", (b["az"], b["z"]), fontsize=7,
                    xytext=(4, 4), textcoords="offset points")
    fig.colorbar(pc, label="boss margin, mm (>= 0 feasible)")
    ax.set_xlabel("azimuth, deg (starboard frame; 270 = top)")
    ax.set_ylabel("Z, mm")
    ax.set_title(f"F1 servo cover boss sites -- {tag}\nboss Ø{2 * RB:.1f} mm, M2 insert "
                 f"Ø{INSERT_D} x {INSERT_L}; edge >= {EDGE_MIN} mm; ESC web >= {WEB_ESC} mm")
    fig.savefig(path, dpi=130, bbox_inches="tight")
    plt.close(fig)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("params", type=Path)
    ap.add_argument("--tag", default="")
    ap.add_argument("--scratch", type=Path)
    ap.add_argument("--json", type=Path)
    ap.add_argument("--fig", type=Path)
    ap.add_argument("--region", type=float, nargs=4, metavar=("AZ0", "AZ1", "Z0", "Z1"),
                    help="scan this az / Z window instead of the opening")
    a = ap.parse_args(argv)
    work = a.scratch or Path(tempfile.mkdtemp(prefix="cover_bosses_"))
    work.mkdir(parents=True, exist_ok=True)
    rs = render_set(a.params.resolve(), work)
    s = scan(rs, region=a.region)
    best = zones(s, rs["span_az"], rs["span_z"])
    res = {"tag": a.tag, "params": str(a.params), "span_z": rs["span_z"],
           "span_az": rs["span_az"], "boss_radius_mm": RB, "edge_min_mm": EDGE_MIN,
           "web_esc_mm": WEB_ESC, "field_err_mm": s["err_mm"],
           "feasible_cells": int(np.nansum(s["margin"] >= 0)),
           "cells": int(np.sum(np.isfinite(s["margin"]))), "best": best}
    print(json.dumps(res, indent=1))
    if a.json:
        a.json.write_text(json.dumps(res, indent=1))
    if a.fig:
        figure(s, best, a.tag, a.fig)
    arrays: dict[str, Any] = {k: v for k, v in s.items() if isinstance(v, np.ndarray)}
    np.savez(work / "scan.npz", **arrays)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
