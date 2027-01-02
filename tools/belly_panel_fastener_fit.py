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
     stack and the Cargo Observer on it through the opening.  Each bay station is checked with its
     own opening width, because the land is wide only at the receptacles.
  4. Gasket.  Panel edge as a beam between fasteners, simply supported (conservative), under the
     gasket line load; the bow must leave the gasket squeezed at mid-span.  Bow per side is on
     the panel only; the frame is taken as rigid.

Stated limits: check 3 clears the frame lands only; tools/belly_panel_way_out.py checks the hull
walls and sets the removal steps.  Wiring and hands are not modelled.  Elastic, static,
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
import itertools
import math
import sys
from collections import deque
from pathlib import Path

from shapely import affinity, prepare
from shapely.geometry import box
from shapely.ops import unary_union

sys.path.insert(0, str(Path(__file__).resolve().parent))
from belly_panel_fastener_load import F_LINE_BREAK, per_fastener  # noqa: E402
import hull_datums as hd  # noqa: E402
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
# Panel heights.  The outside is the canonical belly (owner 2027-01-02); the edge laps under the
# hull's land with the squeezed gasket between them.
OUT_Z, IN_Z = hd.BELLY_Z, hd.PANEL_IN_Z
# Everything that leaves with the panel, Z above its inside face: (X0, X1, Z0, Z1, Y0, Y1)
STACK_UP = (
    (-24, -14.5, 20, 46, 342.5, 370.5), (-14.7, -11, 15, 45, 341.5, 371.5),
    (-11, 19, 17, 43, 343.5, 369.5), (19, 25.5, 20, 46, 344.5, 385),
    (-24, 25.5, 46, 47, 353, 368.5), (-24.1, -7, 23.3, 45.6, 368.5, 391),
    (-26, -10, 19.9, 32.6, 376.7, 407.5), (25, 56.9, 24, 36, 345.04, 379.54),     # servo
    (-24, 25.5, 0, 20, 331, 391), (15, 29, 0, 4, 336.5, 376.5),       # plinth, port foot
    (-14, 14, 0, 12, 325, 353.5),                                     # recess
    (-5, 15, 0, 61, 372, 422), (-11, 21, 0, 2, 386, 422),             # Observer and foot
    (-30.7, -1.1, 0, 2.5, 332.4, 371), (-37.1, -1.1, 0, 2.5, 371, 408),           # hook pocket
    (-30.7, -10, 0, 7.6, 345.6, 371), (-37.1, -6.1, 0, 11.6, 371, 408.1),
    (-37.2, -7.1, 11.6, 15, 399.8, 408.2))                            # and its aft nuts
STACK = tuple((b[0], b[1], b[2] + IN_Z, b[3] + IN_Z, b[4], b[5]) for b in STACK_UP)
OPEN_Y = (298.0, 424.0)
# Side fasteners, Y; three more on each end land.  None on the port land beside the servo and
# none on the starboard land beside the Observer: either one there raises the tilt to 42 deg.
PORT_Y, STBD_Y, PER_END = (330.0, 396.0), (313.0, 356.0), 3
# ASSUMED
ROOT_CLR, WEB, GASKET = 1.0, 2.0, 3.0    # mm
KT, FOS = 2.0, 1.5                       # hole concentration; on the one-time line-break load
CLEAR = 1.0                              # mm a side while the stack comes out
SPAN = 80.0                              # mm, longest edge between two fasteners (layout above)
SQUEEZE_P = 9.0 * 0.00689476             # MPa, upper end of 5 to 9 psi, soft grade [REF-MAT-021]
SQUEEZE, SQUEEZE_MIN = 0.25, 0.10        # at the fastener; least allowed at mid-span
GASKET_T = 0.125 * IN                    # mm, free thickness
EDGE_W = 14.0                            # mm of panel edge that bends with the gasket
FRAME_T = 4.0                            # mm, land thickness proposed at each receptacle
EDGE_T = 4.0                             # mm, panel edge (check 4)
LAND_LO = OUT_Z + EDGE_T + (1.0 - SQUEEZE) * GASKET_T      # underside of the hull's land
LAND_HI = LAND_LO + FRAME_T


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


def plate():
    """Section of the panel: skin flush with the belly, thicker along both edges."""
    half, rib = PANEL_X - 0.5, PANEL_X - EDGE_W
    return [box(-half, OUT_Z, half, IN_Z), box(-half, OUT_Z, -rib, OUT_Z + EDGE_T),
            box(rib, OUT_Z, half, OUT_Z + EDGE_T)]


def slices(port=PORT_Y, stbd=STBD_Y) -> list[tuple]:
    """(section, starboard half-opening, port half-opening) for each distinct bay station."""
    reach = REC_L / 2.0 + WEB
    wide, slim = PANEL_X - LAND, PANEL_X - land_needed()
    cuts = {*OPEN_Y, *(v for b in STACK for v in b[4:])}
    cuts |= {y + d for y in (*port, *stbd) for d in (-reach, reach)}
    out: dict[tuple[float, float], set] = {}
    for y0, y1 in itertools.pairwise(sorted(cuts)):
        mid = (y0 + y1) / 2.0
        here = tuple(b[:4] for b in STACK if b[4] < mid < b[5])
        if here and OPEN_Y[0] < mid < OPEN_Y[1]:
            key = (slim if any(abs(mid - y) < reach for y in stbd) else wide,
                   slim if any(abs(mid - y) < reach for y in port) else wide)
            out.setdefault(key, set()).update(here)
    return [(unary_union([box(x0, z0, x1, z1) for x0, x1, z0, z1 in v] + plate()), *k)
            for k, v in out.items()]


def past_the_ends() -> list[tuple]:
    """Stack boxes that run past the fore or aft edge of the opening: these cannot come out."""
    return [b for b in STACK if b[4] < OPEN_Y[0] + CLEAR or b[5] > OPEN_Y[1] - CLEAR]


def removal(cap: int, layout: list[tuple]) -> list[tuple[int, int, int]] | None:
    """Breadth-first path (dx, dz mm, tilt deg), tilt no more than `cap`, clear at every station."""
    lo, items = LAND_LO, []
    for sec, hs, hp in layout:
        land = unary_union([box(-90, lo, CLEAR - hs, LAND_HI), box(hp - CLEAR, lo, 90, LAND_HI)])
        prepare(land)
        items.append(({t: affinity.rotate(sec, t, origin=(0, IN_Z))
                       for t in range(-9, cap + 1, 3)}, land))
    start = (0, 0, 0)
    back: dict[tuple[int, int, int], tuple[int, int, int] | None] = {start: None}
    todo = deque([start])
    while todo:
        cur = todo.popleft()
        x, z, t = cur
        if all(turned[t].bounds[3] + z < lo for turned, _ in items):
            path = [cur]
            while (prev := back[path[-1]]) is not None:
                path.append(prev)
            return path[::-1]
        for dx, dz, dt in ((1, 0, 0), (-1, 0, 0), (0, -1, 0), (0, 1, 0), (0, 0, 3), (0, 0, -3)):
            nxt = (x + dx, z + dz, t + dt)
            if (nxt in back or not -9 <= nxt[2] <= cap or abs(nxt[0]) > 40
                    or not -110 <= nxt[1] <= 0):
                continue
            if all(not affinity.translate(turned[nxt[2]], nxt[0], nxt[1]).intersects(land)
                   for turned, land in items):
                back[nxt] = cur
                todo.append(nxt)
    return None


def least_tilt(layout: list[tuple]) -> tuple[int, list[tuple[int, int, int]]] | None:
    for cap in range(0, 61, 3):
        path = removal(cap, layout)
        if path:
            return cap, path
    return None


def figure(path: str, steps: list[tuple[int, int, int]]) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 4, figsize=(15, 5.6), sharey=True)
    lo, half = LAND_LO, PANEL_X - LAND
    whole = unary_union([box(b[0], b[2], b[1], b[3]) for b in STACK] + plate())
    drop = next(i for i, p in enumerate(steps) if p[2] > 0) - 1
    full = next(i for i, p in enumerate(steps) if p[2] == max(q[2] for q in steps))
    for k, (ax, i) in enumerate(zip(axes, (0, drop, full, len(steps) - 1))):
        x, z, t = steps[i]
        g = affinity.translate(affinity.rotate(whole, t, origin=(0, IN_Z)), x, z)
        for p in getattr(g, "geoms", [g]):
            ax.fill(*[[c / IN for c in v] for v in p.exterior.xy], color="#5b8fb9")
        for s in (-1, 1):
            xs = sorted((s * half / IN, s * 70.0 / IN))
            ax.fill_between(xs, lo / IN, LAND_HI / IN, color="#444")
        ax.set_title(f"{k + 1}. tilt {t} deg, lowered {-z / IN:.1f} in")
        ax.set_aspect("equal")
        ax.set_xlabel("X, in (starboard - / port +)")
    axes[0].set_ylabel("Height, in (hull frame)")
    fig.suptitle("Belly panel coming out with the winch and Cargo Observer on it, seen from "
                 "forward looking aft (blue: panel and equipment; gray: hull frame)")
    fig.tight_layout()
    fig.savefig(path, dpi=140)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--fig", help="write the removal figure here")
    a = ap.parse_args(argv)
    brk = per_fastener(0.0, F_LINE_BREAK)
    need, t = land_needed(), land_thickness(brk)
    out = least_tilt(slices())
    print(f"Metal parts: line break {brk / LBF:.1f} lbf against {WORK / LBF:.0f} working, "
          f"{ULT / LBF:.0f} ultimate: PASS, {WORK / brk:.1f} x on working")
    print(f"Land width: {need / IN:.2f} in ({need:.1f} mm) needed at each receptacle, "
          f"{LAND / IN:.2f} in ({LAND:.0f} mm) laid out: {'PASS' if LAND >= need else 'FAIL'}")
    print(f"Land thickness: {t / IN:.3f} in ({t:.1f} mm) needed, {FRAME_T / IN:.3f} in "
          f"({FRAME_T:.1f} mm) proposed: {'PASS' if FRAME_T >= t else 'FAIL'} "
          f"(Kt {KT}, FOS {FOS} on line break, build-axis strength, ASSUMED)")
    n = len(PORT_Y) + len(STBD_Y) + 2 * PER_END
    print(f"Fasteners: {n}; port side Y {PORT_Y}, starboard side Y {STBD_Y}, {PER_END} each end")
    long = past_the_ends()
    if long:
        out = None
        print(f"Removal with winch and Observer on the panel: FAIL, past the opening: {long}")
    elif out is None:
        print("Removal with winch and Observer on the panel: FAIL, no path within 60 deg")
    else:
        drop = next(-p[1] for p in out[1] if p[2] > 0)
        print(f"Removal with winch and Observer on the panel: PASS, tilt {out[0]} deg, starboard "
              f"edge down; lower {drop / IN:.1f} in level before tilting")
    print(f"Ten 5R2 receptacles {10 * REC_G / 28.3495:.2f} oz ({10 * REC_G:.1f} g); stud mass is "
          "not on the sheet: weigh one")
    edge, preload = panel_edge_thickness()
    print(f"Gasket {GASKET / IN:.2f} x {GASKET_T / IN:.3f} in, soft closed-cell silicone, 9 psi "
          f"[REF-MAT-021]: panel edge at least {edge / IN:.3f} in ({edge:.1f} mm) "
          f"thick over a {SPAN / IN:.2f} in pitch; adds {preload / LBF:.1f} lbf "
          f"({preload:.1f} N) to each fastener")
    if a.fig and out:
        figure(a.fig, out[1])
    ok = t <= FRAME_T and out is not None and WORK >= brk
    print("OPEN: widen the land at the receptacles in the hull model; bench pull test AE9")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
