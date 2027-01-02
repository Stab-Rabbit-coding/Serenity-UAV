#!/usr/bin/env python3
"""The dorsal roof back to its canonical shape, with the GPS pair at its port and starboard edges.

WBS GPS-SEAT.  Owner, 2027-01-02: the antennas go outboard, inside the roof edges; the large round
pockets go and the roof is rebuilt canonical, light and strong, not just filled in.

Hull frame, mm: X port, Y aft, Z dorsal.  The published hull is changed in place:
 1. both round antenna cups and the two bosses of the retired roof winch are cut out, and the
    canonical 2 mm shell goes back in (`merge_cargo_interior.BLENDER_SRC`);
 2. one opening a side, square to the roof slope.  A lid 1 mm thick closes it; its outer face is the
    canonical skin itself.  The lid sits on a ledge fore and aft, over a light stiffening rim;
 3. two ribs a side carry the aft node hangers that used to bolt to the cup floors.  The hangers do
    not change: the same #2-56 screws now go up from inside into nuts in the ribs, so nothing
    pierces the skin.
The lid carries the GPS board on four posts.  It is printed WITHOUT carbon fiber: carbon in front of
an antenna costs signal.

Import `rebuild(hull)` at S48 (the one hull re-cut); `merge_cargo_interior.py` takes the same
solids from here.

Needs:   manifold3d, scipy.
Usage:   python3 tools/generate_roof_rebuild.py [--hull OUT.stl]   (writes the lid; checks the fit)
Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP
AI note: Written by Claude Opus 5.6 (Anthropic) under the author's direction, 2027-01-02.
         ENGINEERING REVIEW REQUIRED.
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""
from __future__ import annotations

import argparse
import functools
import sys
from pathlib import Path

import numpy as np
import trimesh
from manifold3d import CrossSection, Manifold, Mesh

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "airframe" / "blender-scripts")]
LID_STL = ROOT / "airframe/stls/fuselage/cargo/cargo_gps_lid.stl"

# --- what goes -------------------------------------------------------------------------------
OLD_CUP = ((35.0, 397.7), 24.5)          # |X|, Y; takes the O40 boss and its four ring screws
OLD_PEDESTAL = (33.0, 47.0, 350.0, 364.0)        # |X|, Y; roof bosses of the retired twin winch
ZONE_Z = (205.0, 250.0)
# --- the GPS opening --------------------------------------------------------------------------
SEAT = (37.5, 362.0)                     # center |X|, Y
ROOF_EDGE_X = 50.0                       # the roof meets the gutter here, measured on the shell
BOARD, BOARD_T = 25.4, 0.8               # ASSUMED, no board exists (WBS GPS-SEAT)
MODULE, MODULE_H = 16.0, 6.8             # maximum [REF-SENSOR-077 section 6]
OPEN_HALF = 13.0                         # opening half size, both ways
LID_T, LEDGE, LID_GAP = 1.0, 1.6, 0.15
RIM_W, RIM_UNDER = 1.8, 1.5              # rim width past the ledge, depth under the skin
TOP_GAP = 0.3                            # module to lid
SKIN = 2.0
POST, PIN_D = 3.0, 1.4                   # lid posts on the board corners, and their pins
# --- the hanger ribs: screws of cargo_node_hanger.scad ------------------------------------------
SCREW_X, SCREW_Y = (24.5, 41.5), (388.0, 407.5)
RIB_Z = 226.0                            # foot top is Z 225.9
BOSS_D, RIB_T = 8.0, 2.0
RIB_X = (22.0, 50.0)                     # the rib runs out along the skin past the outboard screw
NUT_FLOOR, NUT_H, NUT_W = 1.6, 1.9, 4.9  # #2-56 nut: 3/16 in across flats, 1/16 in thick, plus play
SCREW_D = 2.6


def to_man(m: trimesh.Trimesh) -> Manifold:
    m = m.copy()
    m.merge_vertices()
    out = Manifold(Mesh(np.asarray(m.vertices, np.float32), np.asarray(m.faces, np.uint32)))
    if out.volume() <= 0:
        raise RuntimeError(f"mesh is not a closed solid: {out.status()}")
    return out


def to_mesh(m: Manifold) -> trimesh.Trimesh:
    g = m.to_mesh()
    out = trimesh.Trimesh(np.asarray(g.vert_properties)[:, :3], np.asarray(g.tri_verts))
    if not out.is_watertight:
        raise RuntimeError("the result is not a closed solid")
    return out


def box(x0, x1, y0, y1, z0, z1) -> Manifold:
    return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def cyl(x, y, z0, z1, r) -> Manifold:
    return Manifold.cylinder(z1 - z0, r, r, 48).translate([x, y, z0])


def both(port: Manifold) -> Manifold:
    return port + port.mirror([1, 0, 0])


@functools.cache
def canonical() -> trimesh.Trimesh:
    """The canonical 2 mm cargo shell before any feature, in the hull frame."""
    import merge_cargo_interior as mci
    return mci.bake(trimesh.load_mesh(mci.BLENDER_SRC, process=True))


@functools.cache
def skin_grid(step: float = 0.5):
    """Height of the canonical skin over the port half of the roof: x, y, z."""
    xs, ys = np.arange(10.0, 58.0 + step, step), np.arange(338.0, 430.0 + step, step)
    x, y = np.meshgrid(xs, ys, indexing="ij")
    rays = np.c_[x.ravel(), y.ravel(), np.full(x.size, 300.0)]
    hit, idx, _ = canonical().ray.intersects_location(
        rays, np.tile([0.0, 0.0, -1.0], (len(rays), 1)))
    z = np.full(len(rays), -1.0)
    np.maximum.at(z, idx, hit[:, 2])
    if z.min() < 150.0:
        raise RuntimeError("hole in the canonical roof")
    return xs, ys, z.reshape(x.shape)


def skin():
    from scipy.interpolate import RegularGridInterpolator
    xs, ys, z = skin_grid()
    return RegularGridInterpolator((xs, ys), z)


def frame(at=None, half=(OPEN_HALF, OPEN_HALF + LEDGE)):
    """Least-squares plane of the skin over the lid: origin, and axes u (outboard), v, n (out)."""
    at = at or SEAT
    a = np.linspace(-1, 1, 15)
    gx, gy = (g.ravel() for g in np.meshgrid(a, a))
    px, py = at[0] + gx * half[0] * 0.85, at[1] + gy * half[1]
    c = np.linalg.lstsq(np.c_[px, py, np.ones(len(px))], skin()(np.c_[px, py]), rcond=None)[0]
    n = np.array([-c[0], -c[1], 1.0])
    n /= np.linalg.norm(n)
    u = np.array([1.0, 0.0, c[0]])
    u /= np.linalg.norm(u)
    return np.array([at[0], at[1], c @ [*at, 1.0]]), u, np.cross(n, u), n


def grid_on(o, u, v, n, hu, hv, off):
    a = np.linspace(-1, 1, 15)
    gu, gv = (g.ravel() for g in np.meshgrid(a, a))
    return o + gu[:, None] * hu * u + gv[:, None] * hv * v + off * n


def board_top() -> float:
    """Height of the board's top face on the seat normal, from the frame origin."""
    o, u, v, n = frame()
    q = grid_on(o, u, v, n, MODULE / 2, MODULE / 2, 0.0)
    drop = float(((skin()(q[:, :2]) - q[:, 2]) * n[2]).min())
    return drop - LID_T - TOP_GAP - MODULE_H


@functools.cache
def body() -> Manifold:
    """Everything under the canonical port skin, down to Z 200."""
    xs, ys, z = skin_grid()
    nx, ny = z.shape
    x, y = np.meshgrid(xs, ys, indexing="ij")
    top = np.c_[x.ravel(), y.ravel(), z.ravel()]
    vert = np.vstack([top, np.c_[top[:, :2], np.full(len(top), 200.0)]])
    i = np.arange(nx * ny).reshape(nx, ny)
    a, b, c, d = i[:-1, :-1].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel(), i[:-1, 1:].ravel()
    f = [np.c_[a, b, c], np.c_[a, c, d]]
    f += [g[:, ::-1] + nx * ny for g in f[:2]]
    for e in (i[:, 0], i[-1, :], i[::-1, -1], i[0, ::-1]):
        p, q = e[:-1], e[1:]
        f += [np.c_[p, p + nx * ny, q], np.c_[q, p + nx * ny, q + nx * ny]]
    m = Manifold(Mesh(vert.astype(np.float32), np.vstack(f).astype(np.uint32)))
    if m.volume() <= 0:
        raise RuntimeError(f"skin body: {m.status()}")
    return m


def layer(d0: float, d1: float) -> Manifold:
    """What lies between d0 and d1 under the skin at the seat, measured along the seat normal."""
    n = frame()[3]
    return body().translate(list(-d0 * n)) - body().translate(list(-d1 * n))


def prism(hu, hv, w0=-30.0, w1=30.0, at=(0.0, 0.0)) -> Manifold:
    o, u, v, n = frame()
    m = Manifold.cube([2 * hu, 2 * hv, w1 - w0]).translate([at[0] - hu, at[1] - hv, w0])
    return m.transform(np.c_[u, v, n, o])


def old_zone() -> Manifold:
    (x, y), r = OLD_CUP
    px0, px1, py0, py1 = OLD_PEDESTAL
    return both(cyl(x, y, *ZONE_Z, r) + box(px0, px1, py0, py1, *ZONE_Z))


def seat_add() -> Manifold:
    """The rim under the opening (port)."""
    ring = (prism(OPEN_HALF + RIM_W, OPEN_HALF + LEDGE + RIM_W) - prism(OPEN_HALF, OPEN_HALF))
    return ring ^ layer(SKIN - 0.4, SKIN + RIM_UNDER)


def seat_cut() -> Manifold:
    """The opening and the lid's recess (port)."""
    return prism(OPEN_HALF, OPEN_HALF) + (prism(OPEN_HALF, OPEN_HALF + LEDGE) ^ layer(-1.0, LID_T))


def rib_add() -> Manifold:
    """Two ribs with two bosses each (port), up to 1 mm inside the skin."""
    m = Manifold()
    for y in SCREW_Y:
        for x in SCREW_X:
            m += cyl(x, y, RIB_Z, 246.0, BOSS_D / 2)
        m += box(*RIB_X, y - RIB_T / 2, y + RIB_T / 2, RIB_Z, 246.0)
    return m ^ body().translate([0, 0, -1.0])


def rib_cut() -> Manifold:
    """Screw holes and nut slots (port); the slots open into the gap between the two hangers."""
    m = Manifold()
    r = NUT_W / np.sqrt(3)
    hexa = CrossSection.circle(r, 6)             # corners along X, flats across Y
    for y, s in zip(SCREW_Y, (1, -1)):
        for x in SCREW_X:
            m += cyl(x, y, RIB_Z - 1, RIB_Z + NUT_FLOOR + NUT_H + 1.2, SCREW_D / 2)
            z0 = RIB_Z + NUT_FLOOR
            nut = Manifold.extrude(hexa, NUT_H).rotate([0, 0, 30])
            nut += Manifold.cube([NUT_W, 10.0, NUT_H]).translate([-NUT_W / 2, 0, 0]) \
                if s > 0 else Manifold.cube([NUT_W, 10.0, NUT_H]).translate([-NUT_W / 2, -10.0, 0])
            m += nut.translate([x, y, z0])
    return m


def rebuild(hull: trimesh.Trimesh) -> trimesh.Trimesh:
    z = old_zone()
    h = (to_man(hull) - z) + (to_man(canonical()) ^ z)
    h = (h + both(seat_add() + rib_add())) - both(seat_cut() + rib_cut())
    # 1 micron: merges the coincident points the published mesh has in the wing sockets
    return to_mesh(max(h.decompose(), key=lambda p: p.volume()).simplify(0.001))


def lid() -> Manifold:
    """The port lid in place: canonical outer face, four posts with pins for the board."""
    g = LID_GAP
    m = prism(OPEN_HALF - g, OPEN_HALF + LEDGE - g) ^ layer(0.0, LID_T)
    top, c = board_top(), BOARD / 2 - POST / 2
    for a in (-c, c):
        for b in (-c, c):
            m += prism(POST / 2, POST / 2, top, 6.0, (a, b)) ^ body().translate(
                list(-(LID_T - 0.3) * frame()[3]))
            m += prism(PIN_D / 2, PIN_D / 2, top - BOARD_T - 0.4, top + 0.5, (a, b))
    return m


def board() -> tuple[Manifold, Manifold]:
    """Board and module envelopes in place (port)."""
    t = board_top()
    return (prism(BOARD / 2, BOARD / 2, t - BOARD_T, t),
            prism(MODULE / 2, MODULE / 2, t, t + MODULE_H))


def fit() -> list[tuple[str, float, bool]]:
    o, u, v, n = frame()
    edge = float(grid_on(o, u, v, n, OPEN_HALF, OPEN_HALF + LEDGE, 0.0)[:, 0].max())
    q = grid_on(o, u, v, n, BOARD / 2, BOARD / 2, board_top())
    under = float(((skin()(q[:, :2]) - q[:, 2]) * n[2]).min()) - LID_T
    low = float((q - n * (BOARD_T + 1.5))[:, 2].min())
    aft = float(grid_on(o, u, v, n, 0, OPEN_HALF + LEDGE + RIM_W, 0.0)[:, 1].max())
    return [("lid edge inside the roof edge", ROOF_EDGE_X - edge, edge < ROOF_EDGE_X),
            ("board top under the lid", under, under > 0.5),
            ("solder side over the tilt bracket, top Z 213", low - 213.0, low - 213.0 > 2.0),
            ("rim forward of the hanger foot, Y 379", 379.0 - aft, aft < 378.5)]


def main() -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    ap.add_argument("--hull", help="also write the rebuilt published hull here")
    a = ap.parse_args()
    n = frame()[3]
    print(f"seat X +/-{SEAT[0]}, Y {SEAT[1]}, tilted {np.degrees(np.arccos(n[2])):.1f} deg out")
    ok = True
    for name, v, good in fit():
        ok &= good
        print(f"  {'PASS' if good else 'FAIL'}  {name}: {v / 25.4:.3f} in ({v:.2f} mm)")
    for o in ("seat_add", "seat_cut", "rib_add", "rib_cut", "lid"):
        print(f"  {o}: {globals()[o]().volume():.0f} mm3")
    to_mesh(lid()).export(LID_STL)
    if a.hull:
        import winch_packaging_fit as wp
        h0 = wp.load_hull()
        h1 = rebuild(h0)
        h1.export(a.hull)
        print(f"  hull {h0.volume:.0f} -> {h1.volume:.0f} mm3; closed solid: {h1.is_watertight}")
    print("generate_roof_rebuild:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
