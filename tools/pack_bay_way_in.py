#!/usr/bin/env python3
"""pack_bay_way_in.py -- can the bonded parts of the battery bay be fitted, and in what order?

The forward hull prints in one piece.  Parts go in through its open aft end (Y 435), before it is
joined to the aft hull, or through the pack hatch opening once that is cut (S48).  Order:

  1. arming plug socket         from the aft end, after the Bay A frame and drawer
  2. pack hatch rail, port      through the hatch opening
  3. pack hatch rail, starboard through the hatch opening
  4. battery tray               from the aft end, nose up over the last 2.4 in (60 mm)
  5. pack hatch aft bar         from the aft end, behind the tray

Each part moves through a list of stations, from its place outward: port, aft, up (mm) and a
rotation vector (degrees) about its own center (the tray: about generate_pack_hatch.TRAY_PIVOT).  It
is checked every 1 mm or degree against the hull and every part already in.  A part bonded to the
skin starts a little off its seat; that last straight press is not checked.  Hands, clamps, glue and
wires are not modeled, nor the other cargo bay parts: do all this before they go in.

Usage:   python3 tools/pack_bay_way_in.py      (exit 1 if a part touches anything)
Inputs:  published STLs (unpack the merged hatch hull first), tools/generate_pack_hatch.py
Units:   mm, hull frame (X port, Y aft, Z up).

Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP
AI note: Written by Claude (model: Claude Opus 5.6, Anthropic) under the author's
         direction, 2026-12-28, per AGENTS.md section 3 AI attribution.
License: MIT (SPDX-License-Identifier: MIT)
"""
from __future__ import annotations

import sys

import numpy as np
import trimesh
from manifold3d import Manifold
from scipy.spatial.transform import Rotation

import gen_bay_a_fwd_mounts as g
import generate_arming_plug as ap
import generate_pack_hatch as p
from cargo_layout_fit import box, to_man

AFT_END = 435.0
TOUCH = 0.5  # mm3 of overlap allowed: mesh noise
SOCKET = [(0, 0, -0.3, 0, 0, 0), (2.2, 7.0, -27.7, 10.5, -14.7, 16.5),
          (1.6, 120.8, -71.8, -115.0, -119.3, 95.9), (11.0, 287.4, -62.6, -103.8, 26.4, 43.8)]
RAIL_PORT = [(-1.3, 0.1, -1.7, -0.2, -0.7, -0.5), (-7.1, 0.8, -0.3, -19.1, 18.2, -22.7),
             (-27.3, 4.7, 49.2, -51.6, 0.1, -8.7), (-23.5, 21.0, 91.8, -102.1, -23.3, -10.0)]
RAIL_STBD = [(0.1, 0.5, -2.1, -0.6, 0.3, -0.9), (2.1, 4.2, -10.7, 1.6, 1.9, -4.4),
             (-15.8, 3.3, -20.2, 5.3, -48.3, 39.6), (5.4, -6.6, -1.7, -7.3, -49.6, 61.7),
             (35.5, -22.0, 90.9, -61.9, -65.7, 48.5)]
BAR = [(0.1, 0.5, -2.1, -0.6, 0.3, -0.9), (0.2, 4.5, -3.0, 3.4, -0.3, -1.9),
       (1.8, 143.2, -12.9, 47.3, -7.0, -12.1)]
TRAY_AFT = [(65, -7, -7), (80, -8, -4), (100, -6, 0), (270, -6, 0)]
TRAY = [(0, a, z, d, 0, 0) for a, z, d in p.TRAY_IN + TRAY_AFT]


def load(name: str) -> Manifold:
    """A published part of the forward hull."""
    return to_man(trimesh.load(p.OUT / f"{name}.stl"))


def roof_openings() -> Manifold:
    """What the pack hatch and the arming plug take out of the roof."""
    seam = p.cutter(p.seal(p.both(trimesh.load(p.b.HULL), p.bx(-70, 70, 140, 315, 190, 275))))
    plug = box(-ap.HX, ap.HX, ap.YC - ap.HY, ap.YC + ap.HY, 212, 280)
    return to_man(seam) + to_man(plug)


def cut_hull(hull: trimesh.Trimesh | None = None) -> Manifold:
    """The forward hull with the pack hatch and arming plug openings cut, as at S48."""
    hull = hull or trimesh.load(g.HULL_OUT)
    near = to_man(box(-99, 99, 60, AFT_END + 1, 60, 300))      # nothing here goes forward of Y 60
    return (to_man(hull) ^ near) - roof_openings()


def worst(part: Manifold, fixed: Manifold, path, pivot=None) -> tuple[float, tuple]:
    """Largest overlap along the path, and the station where it happens."""
    b = np.array(part.bounding_box())
    c = np.array(pivot) if pivot else (b[:3] + b[3:]) / 2
    out = (0.0, tuple(path[0]))
    for s in p.stations(path, 1.0):
        turn = Rotation.from_rotvec(s[3:], degrees=True).as_matrix()
        v = (part.transform(np.column_stack([turn, c + s[:3] - turn @ c])) ^ fixed).volume()
        if v > out[0]:
            out = (v, tuple(round(float(q), 1) for q in s))
    return out


def steps() -> list[tuple]:
    """(name, part, parts already in, path, pivot) in build order."""
    nodes = [load("bay_a_hatch_flange"), load("bay_a_cn1_drawer")]
    socket = to_man(trimesh.load(p.SOCKET))
    port, stbd = load("pack_hatch_rail_port"), load("pack_hatch_rail_stbd")
    tray, bar = load("twin_pack_tray"), load("pack_hatch_bar_aft")
    return [("arming plug socket", socket, nodes, SOCKET, None),
            ("pack hatch rail, port", port, nodes + [socket], RAIL_PORT, None),
            ("pack hatch rail, starboard", stbd, nodes + [socket, port], RAIL_STBD, None),
            ("battery tray", tray, nodes + [socket, port, stbd], TRAY, p.TRAY_PIVOT),
            ("pack hatch aft bar", bar, nodes + [socket, port, stbd, tray], BAR, None)]


def is_out(part: Manifold, path, pivot=None) -> bool:
    """The path ends clear of the hull: past the aft end, or above the roof opening."""
    b = np.array(part.bounding_box())
    size = np.linalg.norm(b[3:] - b[:3]) / 2
    end = (b[:3] + b[3:]) / 2 + np.array(path[-1][:3])
    if pivot:                                                        # level when it comes out
        return bool(b[1] + path[-1][1] > AFT_END)
    return bool(end[1] + size > AFT_END or end[2] > 300)


def main() -> int:
    """Print one line per part, in build order."""
    hull, ok = cut_hull(), True
    for n, (name, part, before, path, pivot) in enumerate(steps(), 1):
        fixed = hull
        for q in before:
            fixed = fixed + q
        v, at = worst(part, fixed, path, pivot)
        good = v < TOUCH and is_out(part, path, pivot)
        ok &= good
        print(f"{'PASS' if good else 'FAIL'}  {n}. {name}: worst overlap {v:.1f} mm3 at {at}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
