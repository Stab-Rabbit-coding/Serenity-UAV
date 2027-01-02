#!/usr/bin/env python3
"""Where can a flat GPS antenna sit in the dorsal roof without standing proud of the skin?

WBS GPS-SEAT.  Hull frame, mm: X port, Y aft, Z dorsal.  The roof height comes from the
published head and cargo hull mesh; the round recess already in that mesh is bridged from the
skin around it (an ESTIMATE there).  A seat passes when every point of the board edge and of its
tall part is at or below the skin, and FLOOR_MIN of plastic is left above the node hanger feet.

Chosen (owner, 2026-12-29): u-blox SAM-M10Q [REF-SENSOR-077], receiver and patch antenna in one
part, on a 1 in carrier board (size and thickness ASSUMED, no board exists).  Kept for comparison:
Taoglas CGGBP254.07.0100A on its own board [REF-SENSOR-076].
It also tries the CAN-FD electronics (envelope ASSUMED) between the two aft nodes.

Author: Steve Griffing, PE(CSE), CISSP-ISSEP, CPP
AI note: Written by Claude Opus 5.6 (Anthropic) under the author's direction, 2026-12-29.
License: CERN-OHL-W-2.0 (SPDX-License-Identifier: CERN-OHL-W-2.0)
"""
from __future__ import annotations

import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

STATION = (34.85, 397.7)           # merge_cargo_interior.T5_GPS_STATIONS, port cup
FOOT_TOP = 225.9                   # cargo_node_hanger.scad ZC
FEET = ((379.0, 392.0), (403.5, 424.0))  # hanger foot Y; the cable drops between
FOOT_X = (20.5, 45.5)
FLOOR_MIN = 2.0                    # plastic over the feet
GAP = 1.5                          # under the board: solder, leads, screw heads ASSUMED
# name: (board half width, tall part half width, board top and tall part top over the seat); the
# half widths carry 0.1 mm of play
PARTS = {
    "SAM-M10Q, 1 in board": (25.4 / 2 + 0.1, 16.0 / 2 + 0.1, GAP + 0.8, GAP + 0.8 + 6.8),
    "bought 1 in patch": (35.2 / 2 + 0.1, 25.3 / 2 + 0.1, GAP + 1.2, GAP + 1.2 + 4.2 + 0.5),
}
RECEIVER = (8.0, 34.0, 24.0)       # receiver envelope X, Y, Z, ASSUMED: no board exists
RECEIVER_AT = (2.0, 381.0, 199.0)  # low corner, port; starboard is the mirror image
CLEAR = 1.0


def roof():
    """Interpolator of the skin height over the port half of the roof."""
    from scipy.interpolate import RegularGridInterpolator, griddata
    import winch_packaging_fit as wp
    xs, ys = np.arange(0.0, 62.0), np.arange(360.0, 432.0)
    x, y = np.meshgrid(xs, ys, indexing="ij")
    rays = np.c_[x.ravel(), y.ravel(), np.full(x.size, 300.0)]
    hit, idx, _ = wp.load_hull().ray.intersects_location(
        rays, np.tile([0.0, 0.0, -1.0], (len(rays), 1)))
    z = np.full(len(rays), -1.0)
    np.maximum.at(z, idx, hit[:, 2])
    z = z.reshape(x.shape)
    r = np.hypot(x - STATION[0], y - STATION[1])
    bad = (z < 150.0) | ((r < 21.0) & (np.abs(z - 229.1) < 0.15)) | (r < 4.0)
    bad |= ((np.abs(x - STATION[0]) < 14.5) & (np.abs(y - STATION[1]) < 14.5) & (z < 230.5)
            & (x < 48.0))
    z[bad] = griddata((x[~bad], y[~bad]), z[~bad], (x[bad], y[bad]))
    return RegularGridInterpolator((xs, ys), z)


def seat_z(skin, cx: float, cy: float, part) -> float:
    """Highest flat seat at (cx, cy) with the part flush or below the skin."""
    half, tall, edge, top = part
    a = np.linspace(-half, half, 13)
    gx, gy = (g.ravel() for g in np.meshgrid(a, a))
    in_patch = (np.abs(gx) <= tall) & (np.abs(gy) <= tall)
    return float((skin(np.c_[cx + gx, cy + gy]) - np.where(in_patch, top, edge)).min())


def over_foot(cx: float, cy: float, half: float) -> bool:
    return (cx + half > FOOT_X[0] and cx - half < FOOT_X[1]
            and any(cy + half > y0 and cy - half < y1 for y0, y1 in FEET))


def best_seat(skin, part):
    """(distance from the old cup, X, Y, seat Z) of the nearest seat that passes, or None."""
    half, ok = part[0], []
    for cx in np.arange(half + 1.0, 37.0):         # 1 mm to the centerline
        for cy in np.arange(378.0, 401.0):
            z = seat_z(skin, cx, cy, part)
            if z - FLOOR_MIN >= FOOT_TOP or not over_foot(cx, cy, half):
                ok.append((float(np.hypot(cx - STATION[0], cy - STATION[1])), cx, cy, z))
    return min(ok) if ok else None


def receiver_clear() -> list[str]:
    """What the two receiver boxes touch, grown by CLEAR; an empty list is a pass."""
    import cargo_duct_layout_fit as clf
    bad = []
    for sgn in (1, -1):
        (x, y, z), (dx, dy, dz) = RECEIVER_AT, RECEIVER
        x0, x1 = sorted((sgn * x, sgn * (x + dx)))
        q = clf.Box("receiver", x0 - CLEAR, x1 + CLEAR, y - CLEAR, y + dy + CLEAR,
                    z - CLEAR, z + dz + CLEAR, "try", False)
        bad += [b.name for b in clf.kept_boxes() if clf.overlap(q, b) > 0.0]
        mask = clf.box_mask(q)
        for s in np.arange(q.y0, q.y1, 6.0):
            air = clf.cavity(float(s))[0]
            if air is None or (mask & ~air).any():
                bad.append(f"hull at Y {s:.0f}")
    return bad


def main() -> int:
    skin, ok = roof(), True
    for name, part in PARTS.items():
        z = seat_z(skin, *STATION, part)
        print(f"{name}: at the drawn cup the seat must drop to Z {z:.1f}; feet top {FOOT_TOP}: "
              f"{'fits' if z - FLOOR_MIN >= FOOT_TOP else 'does not fit flush'}")
        b = best_seat(skin, part)
        ok &= b is not None
        if b:
            print(f"   nearest flush seat X +/-{b[1]:.1f}, Y {b[2]:.0f}, Z {b[3]:.1f}, "
                  f"{b[0]:.1f} mm ({b[0] / 25.4:.2f} in) from the cup")
    bad = receiver_clear()
    ok &= not bad
    print("receiver between the aft nodes: " + ("clear" if not bad else ", ".join(bad)))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
