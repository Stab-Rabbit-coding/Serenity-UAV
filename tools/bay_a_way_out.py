#!/usr/bin/env python3
"""bay_a_way_out.py -- do both Bay A nodes come out through the roof hatch, past the Observer?

Each node moves on its own plate with its boards on.  The motion is a list of stations:
aft (mm), up (mm), nose up (degrees), about a point on the centerline.  It is checked at every
1 mm or degree against the cut hull, the hatch frame, the CN1 drawer and the Observer envelope.
FC1 is also checked against CN1, which stays in while FC1 comes out.  CN1 comes out second.
Unplugged leads are not modeled.

Usage:   python3 tools/bay_a_way_out.py      (12 s; exit 1 if a node touches anything)
Inputs:  published STLs (unpack the merged hatch hull first), tools/gen_bay_a_fwd_mounts.py
Units:   mm, hull frame.

Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP
AI note: Written by Claude (model: Claude Opus 5.6, Anthropic) under the author's
         direction, 2026-12-28, per AGENTS.md section 3 AI attribution.
License: MIT (SPDX-License-Identifier: MIT)
"""
import os
import sys

import numpy as np
import trimesh

import gen_bay_a_fwd_mounts as g
import head_layout_fit as h
from cargo_layout_fit import box, to_man

FC1 = ((117.0, 238.0), [(0, 0, 0), (-4, 6, 0), (-4, 8, 3), (-4, 10, 12), (-2, 10, 12), (0, 10, 15),
                        (0, 12, 24), (0.5, 14, 33), (0, 15, 36), (-2, 17, 36), (-8, 22, 36),
                        (-10, 24, 39), (-30, 44, 39), (-30, 90, 39)])
CN1 = ((95.0, 215.0), [(0, 0, 0), (26, 0, 0), (28, 3, 6), (36, 3, 15), (36, 6, 30), (24, 14, 33),
                       (22, 16, 39), (22, 18, 45), (21, 20, 48), (22, 21, 51), (20, 25, 55),
                       (10, 38, 70), (4, 44, 75), (2.5, 47, 78), (2.5, 48, 84),
                       (0.5, 52, 87), (0.5, 110, 87)])
TOUCH = 0.5  # mm3 of overlap allowed: mesh noise


def load(name):
    return to_man(trimesh.load(os.path.join(g.OUT_DIR, name + ".stl")))


def boards(y0, z_plate, post):
    """Bare stack as a block from just under the cape to the USB-C shell."""
    z = z_plate + post
    return to_man(box(-g.BW / 2, g.BW / 2, y0, y0 + g.BL, z - 1.0, z + g.STACK))


def worst(unit, fixed, move, step=1.0):
    """Largest overlap along the motion, and the station where it happens."""
    (py, pz), at = move
    out = (0.0, at[0])
    for a, b in zip(at, at[1:]):
        a3, b3 = np.array(a, float), np.array(b, float)
        for t in np.linspace(0, 1, int(np.ceil(abs(b3 - a3).max() / step)) + 1):
            y, z, deg = a3 + t * (b3 - a3)
            u = unit.translate([0, -py, -pz]).rotate([-deg, 0, 0]).translate([0, py + y, pz + z])
            v = (u ^ fixed).volume()
            if v > out[0]:
                out = (v, tuple(round(float(c), 1) for c in (y, z, deg)))
    return out


def check():
    """[(node, worst overlap mm3, station)] for both nodes."""
    around = to_man(box(-60, 60, 40, 190, 203, 300))
    fixed = (to_man(trimesh.load(g.HULL_OUT)) ^ around) + load("bay_a_hatch_flange")
    fixed = fixed + load("bay_a_cn1_drawer") + to_man(h.observer_board())
    lift = [0, 0, 0.05]  # resting faces touch: start a hair above them
    cn1 = load("bay_a_cn1_carrier") + boards(g.CN1_BY0, h.CN1F_Z0 + g.CAR_T, g.SO)
    fc1 = load("bay_a_fc1_shelf") + boards(g.FC1_BY0, g.SHELF_Z0 + g.SHELF_T, g.SO_FC1)
    return [("FC1", *worst(fc1.translate(lift), fixed + cn1, FC1)),
            ("CN1", *worst(cn1.translate(lift), fixed, CN1))]


def main() -> int:
    bad = 0
    for name, v, at in check():
        ok = v < TOUCH
        bad += not ok
        print(f"{'PASS' if ok else 'FAIL'}  {name} comes out through the hatch: "
              f"worst overlap {v:.2f} mm3 at aft, up, nose-up {at}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
