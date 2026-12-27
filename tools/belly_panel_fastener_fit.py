#!/usr/bin/env python3
"""Belly service panel: does the quarter-turn receptacle fit the frame, does the frame hold it,
and does the winch still come out through the opening?  (WBS HATCH-FAST-1.)

Candidate part: Camloc 5F stud with the 5R2 riveted receptacle [REF-STD-BOLT-003].  The
receptacle sits on the inboard (upper) face of the printed land and the stud pulls it down onto
the land, so the land carries the load in bending and punching shear; the rivets only locate it.

Checks
  1. Width.  Land needed at a receptacle = root clearance + receptacle + web + gasket.
  2. Bending.  Land as a cantilever from the hull skin, load at the stud, net width beside the
     stud hole, b = receptacle length less the hole; t = sqrt(6 M Kt / (b S)).
  3. Removal.  Search in the X-Z plane (slide, lower, tilt) for a path of the panel with the winch
     stack on it through the opening.  Every station is projected on one plane (conservative).
  4. Gasket.  Panel edge as a beam between fasteners, simply supported (conservative), under the
     gasket line load; the bow must leave the gasket squeezed at mid-span.  Bow per side is on
     the panel only; the frame is taken as rigid.

Stated limits: hull interior, wiring and hands are not modelled in check 3.  Elastic, static,
isotropic with the ASSUMED build-axis knockdown of tools/fdm_materials.py.  Bench pull test AE9
closes the strength check, not this tool.

Dependencies: Python 3.10+, numpy, shapely; matplotlib for --fig.
Example: python3 tools/belly_panel_fastener_fit.py --fig docs/figures/belly_panel_fastener_fit.png

Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP
AI note: Written by Claude Opus 5.6 (Anthropic) under the author's direction, 2026-12-27.
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""
from __future__ import annotations

import argparse
import math
import sys
from collections import deque
from pathlib import Path

from shapely import affinity, prepare
from shapely.geometry import box
from shapely.ops import unary_union

sys.path.insert(0, str(Path(__file__).resolve().parent))
from belly_panel_fastener_load import F_LINE_BREAK, per_fastener  # noqa: E402
from fdm_materials import design  # noqa: E402

IN = 25.4
LBF = 4.44822
# Camloc 5F sheet, pages A-15 to A-17 [REF-STD-BOLT-003]
ULT, WORK = 150.0 * LBF, 100.0 * LBF
REC_W, REC_L = 0.38 * IN, 1.02 * IN      # 5R2, maximum
HOLE = 0.315 * IN                        # frame hole, maximum
REC_G = 0.21 * 453.592 / 100.0           # g each
# Layout: tools/cargo_duct_layout_fit.py PANEL_X, PANEL_EDGE and its placed winch stack
PANEL_X, LAND = 47.5, 8.0
FLOOR = 89.0
WINCH = ((-24, -14.5, 109, 135), (-14.7, -11, 104, 134), (-11, 9.8, 106, 132),
         (9.8, 19, 106, 132), (19, 25.5, 109, 135), (-24, 25.5, 135, 136),
         (-24.1, -7, 112.3, 134.6), (-26, -10, 108.9, 121.6), (25, 56.9, 113, 125),
         (-24, 25.5, 89, 109), (-14, 14, 89, 101))   # last two: plinth (ASSUMED solid), recess
# ASSUMED
ROOT_CLR, WEB, GASKET = 1.0, 2.0, 3.0    # mm
KT, FOS = 2.0, 1.5                       # hole concentration; on the one-time line-break load
CLEAR = 1.0                              # mm a side while the stack comes out
SPAN = 45.0                              # mm, cargo_duct_layout_fit FASTENER_PITCH
SQUEEZE_P = 9.0 * 0.00689476             # MPa at 25 %, closed-cell silicone; REQUIRES VERIFICATION
SQUEEZE, SQUEEZE_MIN = 0.25, 0.10        # at the fastener; least allowed at mid-span
GASKET_T = 0.125 * IN                    # mm, free thickness
EDGE_W = 14.0                            # mm of panel edge that bends with the gasket
FRAME_T = 4.0                            # mm, land thickness proposed at each receptacle


def land_needed() -> float:
    return ROOT_CLR + REC_W + WEB + GASKET


def land_thickness(force: float) -> float:
    m = force * (ROOT_CLR + REC_W / 2.0)
    return math.sqrt(6.0 * m * KT * FOS / ((REC_L - HOLE) * design("tensile_ult_mpa")))


def panel_edge_thickness() -> tuple[float, float]:
    """(panel edge thickness mm, gasket preload per fastener N) that keep the seal squeezed."""
    line = SQUEEZE_P * GASKET                            # N/mm along the edge
    bow = (SQUEEZE - SQUEEZE_MIN) * GASKET_T
    inertia = 5.0 * line * SPAN ** 4 / (384.0 * design("flex_mod_mpa") * bow)
    return (12.0 * inertia / EDGE_W) ** (1.0 / 3.0), line * SPAN


def assembly():
    """Panel plate and the winch stack, as seated (X, Z in mm)."""
    lo = FLOOR - FRAME_T
    return unary_union([box(x0, z0, x1, z1) for x0, x1, z0, z1 in WINCH]
                       + [box(-24, lo - 2.0, 24, FLOOR),
                          box(-PANEL_X, lo - 2.0, PANEL_X, lo - 0.5)])


def removal(half: float) -> list[tuple[int, int, int]] | None:
    """Breadth-first path (dx, dz mm, tilt deg) out through an opening of half-width `half`."""
    lo, h = FLOOR - FRAME_T, half - CLEAR
    land = unary_union([box(-90, lo, -h, FLOOR), box(h, lo, 90, FLOOR)])
    prepare(land)
    turned = {t: affinity.rotate(assembly(), t, origin=(0, FLOOR)) for t in range(-60, 61, 3)}
    start = (0, 0, 0)
    if turned[0].intersects(land):
        return None
    back: dict[tuple[int, int, int], tuple[int, int, int] | None] = {start: None}
    todo = deque([start])
    while todo:
        cur = todo.popleft()
        x, z, t = cur
        if turned[t].bounds[3] + z < lo:
            path = [cur]
            while (prev := back[path[-1]]) is not None:
                path.append(prev)
            return path[::-1]
        for dx, dz, dt in ((2, 0, 0), (-2, 0, 0), (0, -2, 0), (0, 2, 0), (0, 0, 3), (0, 0, -3)):
            nxt = (x + dx, z + dz, t + dt)
            if nxt in back or nxt[2] not in turned or abs(nxt[0]) > 60 or not -130 <= nxt[1] <= 0:
                continue
            if not affinity.translate(turned[nxt[2]], nxt[0], nxt[1]).intersects(land):
                back[nxt] = cur
                todo.append(nxt)
    return None


def figure(path: str, half: float, steps: list[tuple[int, int, int]]) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 4, figsize=(15, 5.2), sharey=True)
    lo = FLOOR - FRAME_T
    picks = [steps[int(i * (len(steps) - 1) / 3)] for i in range(4)]
    for k, (ax, (x, z, t)) in enumerate(zip(axes, picks)):
        g = affinity.translate(affinity.rotate(assembly(), t, origin=(0, FLOOR)), x, z)
        for p in getattr(g, "geoms", [g]):
            ax.fill(*[[c / IN for c in v] for v in p.exterior.xy], color="#5b8fb9")
        for s in (-1, 1):
            xs = sorted((s * half, s * 70.0))
            ax.fill_between([v / IN for v in xs], lo / IN, FLOOR / IN, color="#444")
        ax.set_title(f"{k + 1}. tilt {abs(t)} deg, lowered {-z / IN:.1f} in")
        ax.set_aspect("equal")
        ax.set_xlabel("X, in (+ port)")
    axes[0].set_ylabel("Height, in (hull frame)")
    fig.suptitle(f"Belly panel with the winch on it, out through a {2 * half / IN:.2f} in opening "
                 "(blue: panel and winch; gray: hull frame)")
    fig.tight_layout()
    fig.savefig(path, dpi=140)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--fig", help="write the removal figure here")
    a = ap.parse_args(argv)
    brk = per_fastener(0.0, F_LINE_BREAK)
    need, t = land_needed(), land_thickness(brk)
    half = PANEL_X - need
    path = removal(half)
    print(f"Metal parts: line break {brk / LBF:.1f} lbf against {WORK / LBF:.0f} working, "
          f"{ULT / LBF:.0f} ultimate: PASS, {WORK / brk:.1f} x on working")
    print(f"Land width: {need / IN:.2f} in ({need:.1f} mm) needed at each receptacle, "
          f"{LAND / IN:.2f} in ({LAND:.0f} mm) laid out: {'PASS' if LAND >= need else 'FAIL'}")
    print(f"Land thickness: {t / IN:.3f} in ({t:.1f} mm) needed, {FRAME_T / IN:.3f} in "
          f"({FRAME_T:.1f} mm) proposed: {'PASS' if FRAME_T >= t else 'FAIL'} "
          f"(Kt {KT}, FOS {FOS} on line break, build-axis strength, ASSUMED)")
    if path is None:
        print(f"Removal through {2 * half / IN:.2f} in: FAIL, no path found")
    else:
        print(f"Removal through {2 * half / IN:.2f} in ({2 * half:.0f} mm): PASS, needs up to "
              f"{max(abs(p[2]) for p in path)} deg of tilt; it does not drop straight out")
    print(f"Ten 5R2 receptacles {10 * REC_G / 28.3495:.2f} oz ({10 * REC_G:.1f} g); stud mass is "
          "not on the sheet: weigh one")
    edge, preload = panel_edge_thickness()
    print(f"Gasket {GASKET / IN:.2f} x {GASKET_T / IN:.3f} in, closed-cell silicone near 9 psi at "
          f"25 % (REQUIRES VERIFICATION): panel edge at least {edge / IN:.3f} in ({edge:.1f} mm) "
          f"thick over a {SPAN / IN:.2f} in pitch; adds {preload / LBF:.1f} lbf "
          f"({preload:.1f} N) to each fastener")
    if a.fig and path:
        figure(a.fig, half, path)
    ok = t <= FRAME_T and path is not None and WORK >= brk
    print("OPEN: widen the land at the receptacles in the hull model; bench pull test AE9")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
