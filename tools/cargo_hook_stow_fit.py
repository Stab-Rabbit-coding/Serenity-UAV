#!/usr/bin/env python3
# License: MIT — see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""Belly pocket that holds the empty cargo hook flat (owner request, 2026-12-27): shape and gate.

The crew lays the empty hook in the pocket by hand: apex ring first, under a lip at the forward end,
then the claws up past two printed snap fingers.  The pocket lies starboard, clear of the locking
socket, so the socket that holds a carried load is untouched; only a line-width groove joins them.

HULL FRAME, mm (X port, Y aft, Z up).  Heights inside this file are above the belly's outside face.
The belly panel and fairlead generators own the printed part.  They import `solids()`.

    python3 tools/cargo_hook_stow_fit.py                # gate, exit 1 on FAIL
    python3 tools/cargo_hook_stow_fit.py --write DIR    # meshes: tub, cutter, stowed hook
    python3 tools/cargo_hook_stow_fit.py --figure       # draw docs/figures/cargo_hook_stowed.png
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
from shapely.affinity import rotate, translate
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cargo_hook_fit as hook  # noqa: E402
import hull_datums as hd  # noqa: E402
from fdm_materials import design  # noqa: E402

IN, LBF = 25.4, 4.44822
FIGURE = Path(__file__).resolve().parents[1] / "docs/figures/cargo_hook_stowed.png"
TH = hook.TH_CLOSED
APEX = hook.apex_z(TH)

# Stowed pose: hook plane parallel to the skin, apex forward, pivot here
PIVOT = (-21.6, 369.1)
LINE = (0.0, 339.4)                # line and socket axis
BELLY_Z = hd.BELLY_Z               # outside face, hull frame
SKIN = 2.0

# Heights above the outside face
LIP_T = 1.2                        # lip under the apex ring
HOOK_Z = 1.5                       # underside of the stowed hook
ROOF_Z = HOOK_Z + hook.STACK + 0.4
WALL = 1.6                         # walls and roof, 0.063 in
CLR = 0.5                          # hook to wall, in plan
LIP_REACH = 4.0                    # lip overlap, aft of the ring's forward edge

# Snap fingers, hook frame (port one; the other mirrors it)
F_ROOT, F_TIP = -3.7, -14.0        # stations below the pivot
F_T, F_GAP, F_AIR = 0.9, 0.4, 0.6  # thickness, gap to the arm, gap to the roof
F_BACK = 1.0                       # room behind the finger tip, none at its root
NUB = 1.0                          # nub height; the bite under the arm is NUB - F_GAP
NUB_W = 3.0

# Fingertip recess at the claw end: a fingertip goes in aft of the claws and curls over them
TIP_W, TIP_AFT, TIP_OVER, TIP_UP = 16.0, 5.5, 6.0, 4.0
GROOVE_W, GROOVE_H = 1.6, 1.6      # line groove
SOCK_MOUTH, SOCK_OUT = 11.32, 13.4  # socket mouth radius, and its wall's outside radius

# Keep-outs in plan, from the Theme H thread and the Observer mount
SCREWS = ((-13.0, -10.9), (13.0, -10.9), (-5.0, 16.4))      # fairlead tabs, from the line
TAB_R = 4.5
PANEL_X, PANEL_Y = 39.5, (306.0, 416.0)                     # inside the 8 mm land
REC_X, REC_Y = 31.8, ((298.0, 328.0), (341.0, 371.0))       # wide land at starboard receptacles
END_WIDE_Y = 408.3
OBSERVER = unary_union([box(-5, 372, 15, 421.5), Point(-7.5, 413).buffer(3.5),
                        box(-7.5, 409.5, -4, 416.5)])
WINCH_LOW_Z = hd.WINCH_AXLE_Z - 15.0  # lowest moving winch part over the panel (ratchet ring)


def outline() -> Any:
    """Hook silhouette, closed, with the slits between the plates filled."""
    arm, link = hook.arm_outline(), hook.link_at(TH)
    return unary_union([hook.place(arm, TH), hook.place(arm, TH, True), link,
                        hook.link_at(TH, True)]).buffer(6).buffer(-6)


def edge(z: float) -> float:
    """Half width of the hook at a station."""
    return float(outline().intersection(box(-40, z - 0.05, 40, z + 0.05)).bounds[2])


def finger_plan(side: int) -> tuple[Any, Any, Any]:
    """(finger, room to leave around it, nub) in the hook frame."""
    top, tip = edge(F_TIP + 6.0), edge(F_TIP)
    m = (tip - top) / 6.0

    def line(z: float) -> float:
        return tip + m * (F_TIP - z) + F_GAP
    z0, z1 = F_ROOT, F_TIP - NUB_W / 2
    fing = Polygon([(line(z0), z0), (line(z1), z1), (line(z1) + F_T, z1), (line(z0) + F_T, z0)])
    room = Polygon([(line(z0), z0), (line(z1) - 1, z1 - 0.8), (line(z1) + F_T + F_BACK, z1 - 0.8),
                    (line(z0) + F_T + 0.1, z0)])
    a, b = F_TIP + NUB_W / 2, F_TIP - NUB_W / 2
    nub = Polygon([(line(a), a), (line(a) - NUB, a), (line(b) - NUB, b), (line(b), b)])
    if side < 0:
        fing, room, nub = (Polygon([(-x, z) for x, z in g.exterior.coords])
                           for g in (fing, room, nub))
    return fing, room, nub


def well() -> Any:
    """Plan of the pocket, hook frame."""
    body = outline().buffer(CLR)
    return unary_union([body, *(finger_plan(s)[1] for s in (-1, 1)), tip_plan()]).buffer(
        0.5).buffer(-0.5)


def tip_plan() -> Any:
    low = outline().bounds[1]
    return box(-TIP_W / 2, low - TIP_AFT, TIP_W / 2, low + TIP_OVER)


def to_hull(g: Any) -> Any:
    """Hook frame to hull plan: half a turn puts the apex forward."""
    return translate(rotate(g, 180, origin=(0, 0)), *PIVOT)


def apex_hull() -> tuple[float, float]:
    p = to_hull(Point(0, APEX))
    return float(p.x), float(p.y)


def groove() -> Any:
    """Line groove in plan, socket mouth to apex pin."""
    ap = np.array(apex_hull())
    d = ap - np.array(LINE)
    start = np.array(LINE) + d / np.hypot(*d) * (SOCK_MOUTH - 0.5)
    return LineString([start, ap]).buffer(GROOVE_W / 2)


def lip_plan(bond: float) -> Any:
    """Lip under the ring.  Its slot opens aft, so the line drops in as the ring slides home."""
    slot = to_hull(box(-GROOVE_W / 2, APEX - 5.0, GROOVE_W / 2, APEX))
    return to_hull(box(-10, APEX + hook.RING - LIP_REACH, 10, APEX + 10)).intersection(
        to_hull(well()).buffer(bond)).difference(unary_union([groove(), slot]))


def solids() -> dict[str, Any]:
    """{"cutter": air to remove, "tub": printed body, both hull frame}.  Fuse the tub to the panel
    or fairlead flange, then subtract the cutter; `fingers` and `lip` go back in last."""
    import trimesh

    def ex(g: Any, z0: float, z1: float) -> Any:
        parts = [hook.extrude(p, z0, z1 - z0) for p in getattr(g, "geoms", [g])]
        return trimesh.boolean.union(parts) if len(parts) > 1 else parts[0]

    def union(*m: Any) -> Any:
        return trimesh.boolean.union(list(m))

    w, tip, grv = to_hull(well()), to_hull(tip_plan()), groove()
    air = union(ex(w, -1.0, ROOF_Z), ex(tip, -1.0, ROOF_Z + TIP_UP),
                ex(grv, -1.0, GROOVE_H),
                ex(grv.intersection(w.buffer(WALL + 0.5)), -1.0, HOOK_Z + hook.STACK / 2 + 0.8))
    shell = union(ex(w.buffer(WALL), 0.0, ROOF_Z + WALL), ex(tip.buffer(WALL), 0.0,
                                                             ROOF_Z + TIP_UP + WALL),
                  ex(grv.buffer(WALL).difference(Point(LINE).buffer(SOCK_OUT - 0.5)), 0.0,
                     GROOVE_H + WALL))
    keep = [ex(lip_plan(0.3), 0.0, LIP_T)]
    for s in (-1, 1):
        fing, _, nub = finger_plan(s)
        root = box(-14, F_ROOT - 0.3, 14, F_ROOT + 2.0).intersection(
            fing.buffer(2.6)).intersection(well().buffer(WALL / 2)).difference(
                outline().buffer(CLR - 0.1))
        keep += [ex(to_hull(fing.buffer(0.05)), 0.0, ROOF_Z - F_AIR),
                 ex(to_hull(root), 0.0, ROOF_Z)]
        keep.append(_nub(to_hull(nub), to_hull(fing)))
    tub = union(trimesh.boolean.difference([shell, air]), *keep)
    return {"tub": tub, "cutter": trimesh.boolean.difference([air, union(*keep)])}


def _nub(nub: Any, fing: Any) -> Any:
    """Nub with 45 deg faces above and below: full height at Z 0.2, gone at Z 1.2 and up."""
    import trimesh
    c = np.asarray(nub.exterior.coords)[:-1]
    near = sorted(c, key=lambda p: fing.distance(Point(p)))
    base, tip = near[:2], near[2:]
    if math.dist(base[0], tip[0]) > math.dist(base[0], tip[1]):
        tip = tip[::-1]
    inset = [np.array(b) + (np.array(b) - np.array(t)) * 0.3 for b, t in zip(base, tip)]
    pts = [(*p, z) for p in base + inset for z in (0.0, 1.2)] + [(*t, 0.2) for t in tip]
    pts += [(*(np.array(b) + 0.8 * (np.array(t) - np.array(b))), 0.0) for b, t in zip(base, tip)]
    return trimesh.convex.convex_hull(np.array(pts))


def stowed_hook() -> list[tuple[Any, Any]]:
    """(color, mesh) list of the hook in the pocket, hull plan, heights above the outside face."""
    # hook parts: X open, Y stack, Z up  ->  X, -Y ... laid flat with the apex forward
    m = np.array([[-1.0, 0, 0, PIVOT[0]], [0, 0, -1.0, PIVOT[1]],
                  [0, -1.0, 0, HOOK_Z + hook.STACK / 2], [0, 0, 0, 1.0]])
    out = []
    for _, color, mesh in hook.assembly(TH):
        mesh.apply_transform(m)
        out.append((color, mesh))
    return out


def swing() -> tuple[float, float]:
    """(largest tilt that seats the ring under the lip, claw drop there, mm).  Side view: a bar
    HOOK thick in the slot between lip and roof, turned about the lip's edge, sliding home."""
    t, room = hook.STACK, ROOF_Z - LIP_T
    best = 0.0
    for a in np.arange(0.0, 40.0, 0.1):
        r = math.radians(a)
        if t * math.cos(r) + (LIP_REACH + CLR) * math.sin(r) <= room + 1e-9:
            best = float(a)
    length = APEX + hook.RING - outline().bounds[1]
    return best, (length - LIP_REACH) * math.sin(math.radians(best))


def finger_loads() -> dict[str, float]:
    e, sig = design("flex_mod_mpa", z_loaded=False), design("flex_strength_mpa", z_loaded=False)
    length = math.hypot(F_ROOT - F_TIP, edge(F_TIP) - edge(F_TIP + 6.0)
                        + (edge(F_TIP) - edge(F_TIP + 6.0)) * (F_ROOT - F_TIP - 6.0) / 6.0)
    b, bite = ROOF_Z - F_AIR, NUB - F_GAP
    push = 3 * e * (b * F_T ** 3 / 12) / length ** 3 * bite
    stress = 1.5 * e * F_T * bite / length ** 2

    def pull(mu: float) -> float:
        return 2 * push * (1 + mu) / (1 - mu)      # 45 deg face
    weight = hook.masses()["total"] * 1e-3 * hook.G
    lip_at = APEX + hook.RING - LIP_REACH / 2
    share = lip_at / (lip_at - F_TIP)              # of the weight, center of mass near the pivot
    return {"stress": stress, "allow": sig, "hold_lo": pull(0.10), "hold_hi": pull(0.40),
            "g": pull(0.10) / (weight * share), "bite": bite}


def footprint() -> Any:
    """Outside of the tub in plan, hull frame (the line groove not counted)."""
    return unary_union([to_hull(well()).buffer(WALL), to_hull(tip_plan()).buffer(WALL)])


def checks(s: dict[str, Any]) -> list[tuple[str, float, str, float]]:
    import trimesh
    steel = trimesh.boolean.union([m for _, m in stowed_hook()])
    foot = footprint()
    fair = unary_union([Point(LINE).buffer(SOCK_OUT)] + [LineString(
        [LINE, (LINE[0] + x, LINE[1] + y)]).buffer(TAB_R) for x, y in SCREWS])
    recs = unary_union([box(-60, a, -REC_X, b) for a, b in REC_Y])
    b = foot.bounds
    f = finger_loads()
    drop = swing()[1]
    ap = Point(apex_hull())
    return [
        ("stowed hook overlaps the tub, mm3",
         float(trimesh.boolean.intersection([steel, s["tub"]]).volume), "<=", 0.01),
        ("hook below the skin, mm", max(0.0, -float(steel.bounds[0][2])), "<=", 0.0),
        ("pocket wall to the socket wall and screw tabs, mm", foot.distance(fair), ">=", 1.0),
        ("groove width against the hook stack, mm", GROOVE_W, "<=", hook.STACK / 2),
        ("starboard land left, mm", b[0] + PANEL_X, ">=", 0.0),
        ("aft land left at the end screws, mm", END_WIDE_Y - b[3], ">=", 0.0),
        ("clear of the wide land at the starboard screws, mm", foot.distance(recs), ">=", 0.5),
        ("clear of the Cargo Observer foot and board, mm", foot.distance(OBSERVER), ">=", 1.0),
        ("under the lowest winch part, mm",
         WINCH_LOW_Z - BELLY_Z - (ROOF_Z + TIP_UP + WALL), ">=", 2.0),
        ("claw drop with the ring under the lip, mm", drop, ">=", ROOF_Z),
        ("snap finger stress, MPa", f["stress"], "<=", f["allow"] / 2),
        ("snap holds the hook at friction 0.10, g", f["g"], ">=", 20.0),
        ("crew pull to free the claws at friction 0.40, N", f["hold_hi"], "<=", 5.0 * LBF),
        ("free line, socket mouth to apex, mm", ap.distance(Point(LINE)) - SOCK_MOUTH, ">=", 3.0),
    ]


def draw(path: Path, s: dict[str, Any]) -> None:
    """Three views: from below, the same with the socket and neighbors, and the side section."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import trimesh
    tan, red, gray = "#d9c7a0", "#c0392b", "#8a94a0"
    steel = [m for _, m in stowed_hook()]
    fig, (a, b) = plt.subplots(1, 2, figsize=(13, 7.2), width_ratios=(1.25, 1))

    def fill(ax: Any, g: Any, **kw: Any) -> None:
        for p in getattr(g, "geoms", [g]):
            if p.geom_type == "Polygon":
                ax.fill(*(np.asarray(c) / IN for c in p.exterior.xy), **kw)

    fill(a, box(-PANEL_X - 8, 320, 30, 420), color=tan)
    fill(a, unary_union([to_hull(well()), to_hull(tip_plan()), groove()]), color="#6d6250")
    fill(a, Point(LINE).buffer(SOCK_MOUTH), color="#6d6250")
    fill(a, Point(LINE).buffer(hook.BORE_R), color="#2f2a22")
    fill(a, to_hull(outline()), color=red, ec="black", lw=0.8)
    for z in (0.0, APEX):
        fill(a, to_hull(Point(0, z).buffer(hook.PIN_D / 2)), color="black")
    ap = np.array(apex_hull())
    fill(a, lip_plan(0.0), color=tan, ec="black", lw=0.8)
    for side in (-1, 1):
        fing, _, nub = finger_plan(side)
        fill(a, to_hull(unary_union([fing, nub])), color="#2e6da4")
    a.plot(*np.c_[ap, LINE] / IN, color="#f4d03f", lw=2)
    for text, xy, at in (
            ("Lip over the ring", (ap[0] - 1, ap[1] - 1), (-44, 332)),
            ("Line in its groove", tuple((ap + LINE) / 2), (-24, 326)),
            ("Locking socket", (4, 347), (2, 362)),
            ("Snap finger, each side", (PIVOT[0] + 11, 381), (2, 377)),
            ("Fingertip recess", (PIVOT[0], 404), (-8, 413))):
        a.annotate(text, [v / IN for v in xy], [v / IN for v in at], fontsize=11,
                   arrowprops={"arrowstyle": "->"}, bbox={"fc": "white", "ec": "none", "pad": 1.5})
    a.set_aspect("equal")
    a.invert_yaxis()
    a.set_title("From below, forward at the top (starboard at left)")
    a.set_xlabel("X, in")
    a.set_ylabel("Y, in (aft is down)")

    x0 = PIVOT[0] - 7.0                 # through one claw

    def section(m: Any, x: float) -> list[Any]:
        cut = m.section([1, 0, 0], [x, 0, 0])
        if cut is None:
            return []
        loops = [Polygon(np.asarray(d)[:, 1:]) for d in cut.discrete if len(d) > 3]
        whole: Any = Polygon()
        for p in sorted(loops, key=lambda q: -q.area):
            whole = whole.symmetric_difference(p.buffer(0))
        return list(getattr(whole, "geoms", [whole]))

    skin = trimesh.creation.box(bounds=np.array([[-45.0, 330, 0], [25, 418, SKIN]]))
    panel = trimesh.boolean.union([trimesh.boolean.difference([skin, s["cutter"]]), s["tub"]])
    for x, off, title in ((PIVOT[0], 0.0, "Center of the hook"), (x0, -24.0, "Through one claw")):
        for p in section(panel, x):
            fill(b, translate(p, 0, off), color=tan, ec="black", lw=0.7)
        for m in steel:
            for p in section(m, x):
                fill(b, translate(p, 0, off), color=red, ec="black", lw=0.4)
        b.text(331 / IN, (off + 12.5) / IN, title, fontsize=11)
    b.text(331 / IN, -5.5 / IN, "outside air, below the belly", fontsize=10, color=gray)
    b.set_aspect("equal")
    b.set_title("Side sections, forward at left")
    b.set_xlabel("Y, in")
    b.set_ylabel("Height above the belly's outside face, in")
    b.set_yticks([0, 0.4])
    fig.suptitle("Empty cargo hook stowed flat in the belly panel", fontsize=14)
    fig.tight_layout()
    fig.savefig(path, dpi=150)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    ap.add_argument("--write", metavar="DIR", help="write reference meshes here")
    ap.add_argument("--figure", action="store_true", help=f"draw {FIGURE.name}")
    a = ap.parse_args(argv)
    s, f, foot, bad = solids(), finger_loads(), footprint(), 0
    tilt, drop = swing()
    for name, v, op, lim in checks(s):
        ok = v <= lim if op == "<=" else v >= lim
        bad += not ok
        print(f"{'PASS' if ok else 'FAIL'}  {name}: {v:.2f} ({op} {lim:.2f})")
    b = foot.bounds
    print(f"tub X {b[0]:.1f}..{b[2]:.1f}, Y {b[1]:.1f}..{b[3]:.1f}, top Z "
          f"{BELLY_Z + ROOF_Z + WALL:.1f}, fingertip recess top "
          f"{BELLY_Z + ROOF_Z + TIP_UP + WALL:.1f}")
    skin = foot.area * SKIN
    grams = (float(s["tub"].volume) - skin) * 1.08e-3
    print(f"ring goes in at up to {tilt:.0f} deg, claws {drop / IN:.2f} in low; snap holds "
          f"{f['hold_lo'] / LBF:.1f} to {f['hold_hi'] / LBF:.1f} lbf; adds about {grams:.1f} g")
    if a.write:
        import trimesh
        out = Path(a.write)
        out.mkdir(parents=True, exist_ok=True)
        meshes = {**s, "stowed_hook": trimesh.util.concatenate([m for _, m in stowed_hook()])}
        for n, m in meshes.items():
            m = m.copy()
            m.apply_translation((0, 0, BELLY_Z))
            m.export(out / f"hook_stow_{n}.stl")
    if a.figure:
        draw(FIGURE, s)
    print("cargo_hook_stow_fit:", "PASS" if not bad else f"FAIL ({bad})")
    return int(bad > 0)


if __name__ == "__main__":
    raise SystemExit(main())
