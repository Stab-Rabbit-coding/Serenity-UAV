#!/usr/bin/env python3
"""belly_panel_way_out.py -- can the belly panel, with the winch and Cargo Observer on it, come out
past the REAL hull walls?  (hull frame: X port, Z up, mm; WBS HATCH-FAST-1.)

tools/belly_panel_fastener_fit.py finds a path past the frame lands only and says so.  The hull's
port wall leans in just above the land (X 52 to 58, Z 89 to 102, Y 346 to 382) and the winch servo
overhangs it, so the panel cannot drop straight: lowering and tipping go together.  This tool
repeats the search with the wall sections of the recut hull at every bay station, then moves the
real panel, winch and Observer parts along the path and measures any overlap with that hull.

Model:    STACK boxes and panel plate of belly_panel_fastener_fit.py; moves in the X-Z plane in
          1 mm and 1 deg steps, taken singly or together; 0.5 mm (0.02 in) kept to
          the wall, 1 mm (0.04 in) to the lands.
          The search widens the lands to the layout's figure; the solid check uses the cut ones.
NOT covered: leads, hands, fore-and-aft pitch, parts other than the hull (checked once against the
          assembly's tilt drive, node hangers and hatches on 2027-01-02: none touched).

Usage:    python3 tools/belly_panel_way_out.py [--least] [--fig PNG]     (exit 1 if there is no way)
AI note:  Written by Claude Opus 5.6 (Anthropic) under the author's direction, 2027-01-02.
          ENGINEERING REVIEW REQUIRED: try it on the printed hull and panel.
License:  MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""
from __future__ import annotations

import argparse
import itertools
import sys
import warnings
from collections import deque
from pathlib import Path
from typing import Any

import numpy as np
from shapely import affinity, prepare
from shapely.geometry import box
from shapely.ops import unary_union

sys.path.insert(0, str(Path(__file__).resolve().parent))
import belly_panel_fastener_fit as panel  # noqa: E402
import winch_packaging_fit as winch  # noqa: E402

IN = 25.4
WALL_CLR, CAP, CAP_STEP = 0.5, 30, 3            # mm, deg, deg: least tilt found 2027-01-02
RUB = 0.05                                     # mm3, mesh noise
MOVES = [m for m in itertools.product((0, 1, -1), (-1, 0, 1), (1, 0, -1)) if any(m)]
# Two bosses of the published hull stand on the belly skin inside the opening (X +-30, Y 417, top
# Z 94.2).  The Observer would hit the starboard one.  S48 cuts the skin they stand on.
OLD_BOSS = (35.0, 94.5)                        # half width, top Z
LAND_Z = panel.LAND_LO                         # underside of the lands
Pose = tuple[int, int, int]                    # dx mm to port, dz mm, tilt deg (starboard down)


def walls(y0: float, y1: float, hull) -> Any:
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", DeprecationWarning)
        ys = np.linspace(y0 + 0.1, y1 - 0.1, max(2, int((y1 - y0) / 1.5) + 1))
        return unary_union(list(winch.wall_polygons(hull, ys).values())).buffer(0)


def stations(hull=None, stack=None) -> list[tuple[Any, ...]]:
    """(Y0, Y1, moving section, fixed section) along the bay; the lands narrow at receptacles."""
    import trimesh
    hull = hull if hull is not None else winch.load_hull(winch.RECUT)
    hull = trimesh.boolean.intersection(
        [hull, trimesh.creation.box(bounds=[[-100, 295, 60], [100, 426, 165]])])
    stack = panel.STACK if stack is None else stack
    reach = panel.REC_L / 2 + panel.WEB
    wide, slim = panel.PANEL_X - panel.LAND, panel.PANEL_X - panel.land_needed()
    cuts = {*panel.OPEN_Y, *(v for b in stack for v in b[4:])}
    cuts |= {y + d for y in (*panel.PORT_Y, *panel.STBD_Y) for d in (-reach, reach)}
    out: list[tuple[Any, ...]] = []
    for y0, y1 in itertools.pairwise(sorted(cuts)):
        mid = (y0 + y1) / 2
        here = [b for b in stack if b[4] < mid < b[5]]
        if not here or not panel.OPEN_Y[0] < mid < panel.OPEN_Y[1] or y1 - y0 < 0.3:
            continue
        s, p = (slim if any(abs(mid - y) < reach for y in ys) else wide
                for ys in (panel.STBD_Y, panel.PORT_Y))
        edge = panel.PANEL_X + 1.1
        wall = walls(y0, y1, hull).difference(unary_union(
            [box(-s, 0, p, panel.LAND_HI + 0.3), box(-edge, 0, edge, LAND_Z),
             box(-OLD_BOSS[0], 0, OLD_BOSS[0], OLD_BOSS[1])]))
        # the strip of flush skin and land root that S48 adds between the panel and the walls
        skirt = [box(a, panel.OUT_Z, b, LAND_Z) for a, b in ((-60, -edge), (edge, 60))]
        fixed = unary_union([*skirt, wall.buffer(WALL_CLR).difference(box(-edge, 0, edge, LAND_Z)),
                             box(-90, LAND_Z, panel.CLEAR - s, panel.LAND_HI),
                             box(p - panel.CLEAR, LAND_Z, 90, panel.LAND_HI)])
        moving = unary_union([box(x0, z0, x1, z1) for x0, x1, z0, z1, *_ in here] + panel.plate())
        out.append((y0, y1, moving, fixed))
    return out


def turned(section, tilt: int):
    return affinity.rotate(section, tilt, origin=(0, panel.IN_Z))


def way_out(secs: list[tuple], cap: int = CAP) -> list[Pose] | None:
    """Shortest path, by step count, with no tilt over `cap`; None if the panel is stuck."""
    items = []
    for _, _, moving, fixed in secs:
        prepare(fixed)
        items.append(({t: turned(moving, t) for t in range(cap + 1)}, fixed))

    def free(p: Pose) -> bool:
        return not any(affinity.translate(m[p[2]], p[0], p[1]).intersects(f) for m, f in items)

    start = (0, 0, 0)
    if not free(start):
        return None
    back: dict[Pose, Pose | None] = {start: None}
    shut: set[Pose] = set()
    todo = deque([start])
    while todo:
        cur = todo.popleft()
        if all(m[cur[2]].bounds[3] + cur[1] < LAND_Z for m, _ in items):
            path = [cur]
            while (prev := back[path[-1]]) is not None:
                path.append(prev)
            return path[::-1]
        for d in MOVES:
            nxt = (cur[0] + d[0], cur[1] + d[1], cur[2] + d[2])
            if nxt in back or nxt in shut or not 0 <= nxt[2] <= cap:
                continue
            if abs(nxt[0]) > 40 or not -115 <= nxt[1] <= 0:
                continue
            if free(nxt):
                back[nxt] = cur
                todo.append(nxt)
            else:
                shut.add(nxt)
    return None


def rubs(hull, way: list[Pose]) -> list[tuple[str, Pose, float]]:
    """(part, pose, mm3) wherever a part that leaves with the panel cuts into the hull."""
    import recut_forward_hull as recut
    import s9_placement_check as s9
    solid = s9.to_man(hull) ^ recut.box(-100, 100, 290, 436, 40, 175)
    placed = s9.parts()
    out = []
    for name in placed:
        if not name.startswith(("winch", "fairlead", "belly panel", "Observer")):
            continue
        part = placed[name].translate([0, 0, -panel.IN_Z])
        for p in way:
            at = part.rotate([0, -p[2], 0]).translate([p[0], 0, p[1] + panel.IN_Z])
            if (v := (at ^ solid).volume()) > RUB:
                out.append((name, p, v))
    return out


def figure(path: str, secs: list[tuple], way: list[Pose]) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    at = next(s for s in secs if s[0] <= 360 <= s[1])
    picks = [0, *(next(i for i, p in enumerate(way) if p[2] >= t) for t in (8, 20, CAP)),
             next(i for i, p in enumerate(way) if p[1] <= -55)]
    fig, axes = plt.subplots(1, len(picks), figsize=(16, 4.6), sharey=True)
    for ax, i in zip(axes, picks):
        dx, dz, t = way[i]
        for geom, color in ((at[3], "0.45"), (affinity.translate(turned(at[2], t), dx, dz),
                                              "tab:blue")):
            for g in getattr(geom, "geoms", [geom]):
                ax.fill(*(np.array(g.exterior.coords) / IN).T, color=color, alpha=0.75, lw=0)
        ax.set_title(f"down {-dz / IN:.1f} in, port {dx / IN:.1f} in, tip {t}\N{DEGREE SIGN}",
                     fontsize=10)
        ax.set_aspect("equal")
        ax.set_xlim(-3, 3.6)
        ax.set_ylim(-0.6, 5.6)
        ax.set_xlabel("starboard   X, in   port")
    axes[0].set_ylabel("Z, in")
    fig.suptitle("Belly panel way out past the real hull walls (gray), bay station Y 14.2 in "
                 "(360 mm), looking aft", fontsize=11)
    fig.tight_layout()
    fig.savefig(path, dpi=130)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    ap.add_argument("--least", action="store_true", help="prove the next smaller tilt is stuck")
    ap.add_argument("--fig", metavar="PNG")
    a = ap.parse_args(argv)
    import trimesh

    import recut_forward_hull as recut
    hull = trimesh.load(recut.OUT)
    secs = stations(hull)
    way = way_out(secs)
    if way is None:
        print(f"Way out past the hull walls: FAIL, stuck at any tilt up to {CAP} deg")
        return 1
    full = next(p for p in way if p[2] == max(q[2] for q in way))
    slide = max(p[0] for p in way)
    print(f"Way out past the hull walls: PASS. Tip the starboard edge down while lowering, to "
          f"{full[2]} deg at {-full[1] / IN:.1f} in ({-full[1]} mm) down, sliding {slide / IN:.1f} "
          f"in ({slide} mm) to port; then lower it out")
    if hits := rubs(hull, way):
        for name, p, v in hits[:10]:
            print(f"FAIL  {name} cuts {v:.1f} mm3 into the hull at {p}")
        return 1
    print("The drawn panel, winch and Observer follow that path clear of the recut hull: PASS")
    if a.least:
        less = way_out(secs, CAP - CAP_STEP)
        print(f"At {CAP - CAP_STEP} deg: " + ("also comes out, lower CAP" if less else "stuck"))
        if less:
            return 1
    if a.fig:
        figure(a.fig, secs, way)
    return 0


if __name__ == "__main__":
    sys.exit(main())
