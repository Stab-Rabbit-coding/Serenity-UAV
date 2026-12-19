#!/usr/bin/env python3
"""nacelle64_od17_skin_check.py -- printed skin between each OD-17 feed channel and outside air.

WHY THIS EXISTS
---------------
NAC-64-OD17-BREACH (airframe/wings-nacelles/nacelle-64/WBS.md): the four 10 AWG feed channels
(`od17_wire_channels()`, dia 6.5 mm) run just under the pod's inboard skin from the disconnect bay
to the bend chamber.  The X3 decision (owner, 2026-11-28) and the 0.060 in skin rule (owner,
2026-12-12) set a floor of 0.060 in (1.524 mm) on that skin.  The earlier measurement
(tools/brief_od17_breach_fig.py) read the skin RADIALLY on no-channel renders; Brief I C2-5 left a
minimum-distance re-check pending.  This tool is that re-check, on the finished pod with its
channels, foam cavity and service cuts.

METHOD
  1. Path points come from the pod SCAD itself (`od17_pts(w)` for each w in OD17_OFFS, echoed by
     OpenSCAD), so the check follows the SCAD.
  2. Samples every 0.5 mm along each wire.  Samples inside the bend chamber (X > 36.8 and within
     21.3 + 3.25 mm of the spar axis) or within one channel radius of the disconnect bay
     (Z < 68.09 + 3.25) are dropped: those are open service spaces by design.
  3. From each sample, 800 rays (Fibonacci sphere), kept only where they run across the channel
     (|ray . tangent| < 0.3).  A ray counts as reaching outside air when it has exactly two
     surface crossings: its own channel wall (3.0-3.7 mm out; the channel is a $fn 12 hull) and
     then nothing beyond the second crossing.  The wall is the distance between the two.
  4. A crossing that lands within 3.6 mm of another wire's path is the web into the next channel,
     not skin, and is skipped (the ray then runs on through that channel to its open end).
  5. Rays that cross nothing escape along the channel cluster into the disconnect bay; they are
     counted and reported, not failed.
  Faceting: the result is a ray sample, not an exact minimum distance; at 800 rays the angular
  step is about 7 deg, which at a 1.6 mm wall misses at most ~0.01 mm (ESTIMATE).

Usage:  /usr/bin/python3 tools/nacelle64_od17_skin_check.py --pod POD_LOCAL.stl [--json OUT]
        POD_LOCAL.stl: nacelle_pod_64mm_tandem.scad rendered with POD_AUTORENDER=true (nacelle-
        local frame, starboard).  The port pod is the exact mirror (prep_nacelle_64_bake.py), so one
        side measures both.
Exit:   0 if every wire's minimum skin >= 0.060 in, 1 otherwise.
Requires: openscad on PATH, numpy, trimesh.

Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP (GitHub Stab-Rabbit-coding) -- owner direction.
AI note: Tool by Claude (Claude Opus 5.5, Anthropic), 2026-12-19, per AGENTS.md sec. 3.
         Analytical; ENGINEERING REVIEW REQUIRED before any result is applied.
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""

from __future__ import annotations

import argparse
import ast
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import trimesh

REPO = Path(__file__).resolve().parents[1]
POD_SCAD = REPO / "airframe" / "openscad" / "nacelles" / "nacelle_pod_64mm_tandem.scad"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nacelle_64_scale as ns  # noqa: E402  single-source pivot

PIVOT_Z = ns.pivot_z()
BAY_Z1 = 68.09          # [mm] disconnect-bay aft edge (brief_od17_breach_fig.py BAY_Z1)
CHAMBER_X, CHAMBER_R = 36.8, 21.3   # [mm] bend chamber (brief_od17_breach_fig.py)
CH_R = 3.25             # [mm] OD17_CH_D / 2
FLOOR_MM = 0.060 * 25.4  # [mm] 0.060 in skin floor (owner 2026-12-12)
N_RAYS = 800


def od17_paths() -> list[np.ndarray]:
    """Echo od17_pts(w) for each OD17_OFFS entry from the pod SCAD."""
    with tempfile.TemporaryDirectory() as td:
        scad = Path(td) / "pts.scad"
        scad.write_text(f"P64_NO_RENDER = true;\ninclude <{POD_SCAD}>\n"
                        "for (w = OD17_OFFS) echo(PTS = od17_pts(w));\n")
        out = Path(td) / "pts.echo"
        subprocess.run(["openscad", "-o", str(out), str(scad)], check=True,
                       capture_output=True, timeout=600)
        txt = out.read_text()
    return [np.array(ast.literal_eval(m)) for m in re.findall(r"PTS = (\[\[.*?\]\])\n", txt)]


def samples(p: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Points every 0.5 mm along a path and their unit tangents, service spaces dropped."""
    pts, tan = [], []
    for a, b in zip(p[:-1], p[1:]):
        seg = b - a
        n = max(1, int(np.linalg.norm(seg) / 0.5))
        for t in np.arange(n) / n:
            pts.append(a + seg * t)
            tan.append(seg / np.linalg.norm(seg))
    s, t = np.array(pts), np.array(tan)
    keep = (s[:, 2] >= BAY_Z1 + CH_R) & ~(
        (s[:, 0] > CHAMBER_X) & (np.hypot(s[:, 1], s[:, 2] - PIVOT_Z) < CHAMBER_R + CH_R))
    return s[keep], t[keep]


def fib_dirs(n: int) -> np.ndarray:
    """n near-uniform unit vectors."""
    i = np.arange(n) + 0.5
    phi = np.arccos(1 - 2 * i / n)
    th = np.pi * (1 + 5 ** 0.5) * i
    return np.c_[np.cos(th) * np.sin(phi), np.sin(th) * np.sin(phi), np.cos(phi)]


def check(pod: trimesh.Trimesh, paths: list[np.ndarray]) -> list[dict]:
    """Minimum skin to outside air for each wire."""
    dirs = fib_dirs(N_RAYS)
    dense = [np.vstack([a + (b - a) * t for a, b in zip(q[:-1], q[1:])
                        for t in np.linspace(0, 1, 12)]) for q in paths]
    res: list[dict] = []
    for wi, p in enumerate(paths):
        S, T = samples(p)
        best: tuple[float, list, list] = (np.inf, [], [])
        escaped = 0
        for s, tg in zip(S, T):
            J = np.where(np.abs(dirs @ tg) < 0.3)[0]
            loc, ir, _ = pod.ray.intersects_location(
                np.repeat([s], len(J), 0), dirs[J], multiple_hits=True)
            for k, j in enumerate(J):
                hit = loc[ir == k]
                if len(hit) == 0:
                    escaped += 1
                    continue
                t = np.sort(np.linalg.norm(hit - s, axis=1))
                t = t[np.r_[True, np.diff(t) > 1e-3]]
                if len(t) != 2 or not 3.0 < t[0] < 3.7:
                    continue
                ex = s + dirs[j] * t[1]
                if any(np.min(np.linalg.norm(Q - ex, axis=1)) < 3.6 for Q in dense):
                    continue
                if t[1] - t[0] < best[0]:
                    best = (float(t[1] - t[0]), s.round(2).tolist(), dirs[j].round(2).tolist())
        res.append({"wire": wi, "samples": len(S), "rays_escaping_to_bay": escaped,
                    "min_skin_mm": round(best[0], 3), "min_skin_in": round(best[0] / 25.4, 4),
                    "at_local_mm": best[1], "ray_dir": best[2],
                    "ok": bool(best[0] >= FLOOR_MM)})
    return res


def main(argv: list[str] | None = None) -> int:
    """CLI entry point."""
    ap = argparse.ArgumentParser(
        description=__doc__.split("\n")[0],
        epilog="example: /usr/bin/python3 tools/nacelle64_od17_skin_check.py "
               "--pod /tmp/pod_stbd.stl --json /tmp/od17_skin.json")
    ap.add_argument("--pod", type=Path, required=True, help="nacelle-local starboard pod STL")
    ap.add_argument("--json", type=Path)
    a = ap.parse_args(argv)
    pod = trimesh.load_mesh(a.pod, force="mesh")
    res = check(pod, od17_paths())
    for r in res:
        print(f"wire {r['wire']}: min skin {r['min_skin_in']:.3f} in ({r['min_skin_mm']:.2f} mm) "
              f"at {r['at_local_mm']}  {'OK' if r['ok'] else 'UNDER 0.060 in'}")
    if a.json:
        a.json.write_text(json.dumps(res, indent=1) + "\n")
    ok = all(r["ok"] for r in res)
    print("OD17 SKIN OK" if ok else "OD17 SKIN UNDER FLOOR")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
