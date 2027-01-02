#!/usr/bin/env python3
"""GPS fit: the pair at the roof edges, what sky they see, and their CAN-FD boards below.

WBS GPS-SEAT.  Hull frame, mm: X port, Y aft, Z dorsal.  The seats are drawn by
`generate_roof_rebuild.py` (owner, 2027-01-02: outboard to the port and starboard roof edges, not
past them); this tool checks them and compares the sky they see with the flat seats they replace.
u-blox SAM-M10Q [REF-SENSOR-077], receiver and patch antenna in one part, on a 1 in carrier board
(size and thickness ASSUMED, no board exists).

Sky: the share of the sky at least SKY_MASK above the horizon that lies at least PATCH_MASK above
the antenna's own plane.  The airframe is left out: on the 3D model the nacelles, wings and hull
hide 3.5 % of an edge antenna's half sphere (checked 2027-01-02).
It also tries the CAN-FD electronics (envelope ASSUMED) between the two aft nodes.

Author: Steve Griffing, PE(CSE), CISSP-ISSEP, CPP
AI note: Written by Claude Opus 5.6 (Anthropic) under the author's direction, 2026-12-29;
         roof edge seats 2027-01-02.
License: CERN-OHL-W-2.0 (SPDX-License-Identifier: CERN-OHL-W-2.0)
"""
from __future__ import annotations

import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

SKY_MASK, PATCH_MASK = 10.0, 5.0   # deg, ASSUMED
RECEIVER = (8.0, 34.0, 24.0)       # receiver envelope X, Y, Z, ASSUMED: no board exists
RECEIVER_AT = (2.0, 381.0, 199.0)  # low corner, port; starboard is the mirror image
CLEAR = 1.0


def sky(tilt: float, bank: float, n: int = 4000) -> tuple[float, float, float]:
    """Share of the sky seen by the low side antenna, the high side one, and the two together.

    tilt: outboard tilt of each antenna, deg.  bank: port side down, deg.
    """
    k = np.arange(n) + 0.5
    z, ph = 1 - 2 * k / n, np.pi * (1 + 5 ** 0.5) * k
    d = np.c_[np.cos(ph) * np.sqrt(1 - z * z), np.sin(ph) * np.sqrt(1 - z * z), z]
    b, t = np.radians(bank), np.radians(tilt)
    d = d[d @ np.array([-np.sin(b), 0.0, np.cos(b)]) > np.sin(np.radians(SKY_MASK))]
    low, high = (d @ np.array([s * np.sin(t), 0.0, np.cos(t)]) > np.sin(np.radians(PATCH_MASK))
                 for s in (1, -1))
    return float(low.mean()), float(high.mean()), float((low | high).mean())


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
    import generate_roof_rebuild as roof
    tilt = float(np.degrees(np.arccos(roof.frame()[3][2])))
    print(f"seats X +/-{roof.SEAT[0]}, Y {roof.SEAT[1]}, tilted {tilt:.1f} deg outboard")
    ok = True
    for name, v, good in roof.fit():
        ok &= good
        print(f"  {'PASS' if good else 'FAIL'}  {name}: {v / 25.4:.3f} in ({v:.2f} mm)")
    print("  sky seen (low side, high side, either)  edge seats            flat seats")
    for bank in (0, 15, 30, 45):
        row = ["  ".join(f"{q * 100:3.0f} %" for q in sky(t, bank)) for t in (tilt, 0.0)]
        print(f"    bank {bank:2d} deg                          {row[0]}   {row[1]}")
        ok &= sky(tilt, bank)[2] >= sky(0.0, bank)[2] - 0.001
    bad = receiver_clear()
    ok &= not bad
    print("receiver between the aft nodes: " + ("clear" if not bad else ", ".join(bad)))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
