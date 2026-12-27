#!/usr/bin/env python3
"""nonfo_inara_fit.py -- fit and shelf strength of Inara's merged Pilot-NoNFO node (hull frame, mm).

Inara's Pilot and TACCO capes become one NoNFO-Pilot-PB2 board on one PB2-I (owner, 2026-12-27).
The board lies flat in the chin on chin_node_shelf.scad, under the twin pack tray.  Stations are in
tools/cargo_layout_fit.py (NF_*); the outline and height come from the zone contract.

Fit:       board stack, cable zone and holder against the merged head and cargo hull, the pack tray
           and the Flight Engineer power module.
Way out:   the board with its tail bar and toes, moved along EXIT_PATH from home to below the belly
           opening, past the hull, cradle, tray, power module and tilt drives.  Cables, harness and
           anything not drawn are NOT in the check; the belly panel, winch and Observer are off.
Strength:  shelf only.  Load as docs/BAY_A_FWD_LAYOUT.md section 3 (79.4 g, factor 3.0 included),
           scaled to this node's mass.  The board carries the load to its four holds as a simple
           beam; the cradle overhangs forward and aft of the hull bosses as cantilevers (section
           moduli from the mesh).  Plate, tail bar, tongue and lip are hand beams.
           Stress runs in the print layers, so the X-Y tensile strength
           86 MPa less its 6 MPa scatter applies [REF-MAT-019].
NOT covered: the board under its own PB2-I, vibration, inserts, hull bosses, print quality, cooling.

Usage:   python3 tools/nonfo_inara_fit.py        (about 20 s; exit 1 on a FAIL)
Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP
AI note: Written by Claude Opus 5.6 (Anthropic) under the author's direction, 2026-12-27.
         ENGINEERING REVIEW REQUIRED.
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""
from __future__ import annotations

import os
import sys

import numpy as np
import trimesh

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cargo_layout_fit as clf  # noqa: E402
import nonfo_simon_fit as nonfo  # noqa: E402

CARGO = os.path.join(clf.REPO, "airframe", "stls", "fuselage", "cargo")
SHELF = os.path.join(CARGO, "chin_node_shelf.stl")
TAIL = os.path.join(CARGO, "chin_node_tail_bar.stl")
TOE = os.path.join(CARGO, "chin_node_toe.stl")
GAP = 2.0          # static gap, cargo_layout_fit nodes
SHELF_GAP = 0.3    # shelf over the chin floor: a fixed plate on four bosses
TRAY_Z0 = 170.5 - 2.4  # underside: twin_head_pack_fit TRAY_ZC - TRAY_H / 2, less the floor (RAIL_T)
FE_POWER_Y0 = 318.0  # cargo_duct_layout_fit Flight Engineer power module, forward face
G_ULT = 3.0 * 79.4  # factor 3.0 on the 79.4 g limit load (docs/BAY_A_FWD_LAYOUT.md section 3)
ALLOW = 86.0 - 6.0  # MPa [REF-MAT-019], X-Y
BOSS_Y = sorted({y for _, y in clf.SHELF_BOSS})
MPA_PSI = 145.04
OPENING = (-39.5, 39.5, 296.0, 424.0)  # belly opening, cargo_duct_layout_fit panel_field()
# chin_node_shelf.scad values used by the hand beams
ARM_XC, PLATE_L, TAIL_X, TAIL_W, TAIL_T = 31.7, 39.2, 33.2, 8.0, 3.6
TOE_W, TONGUE_L, TONGUE_T = 8.2, 1.9, 1.1
# (aft mm, up mm, aft end down deg) about the aft bottom edge of the toe posts (grid search)
EXIT_PATH = ((0, 0, 0), (2.1, 0, 0), (2.1, 0, 5), (11.1, 0, 5), (20.1, 0, 6), (29.1, -0.25, 7),
             (38.1, -0.5, 8.5), (40.1, -0.75, 8.5),
             (47.6, -3.75, 5.5), (50.6, -3.75, 4.5), (70.1, -24.75, -0.5), (70.1, -45.75, -0.5),
             (75.1, -45.75, -0.5), (75.1, -145.0, -0.5))
EXIT_STEP = 1.5     # mm between the poses checked


def section_modulus(mesh: trimesh.Trimesh, y: float) -> float:
    """Smallest section modulus (mm3) for bending about X at station y."""
    sec = mesh.section(plane_origin=[0, y, 0], plane_normal=[0, 1, 0])
    plane, to3d = sec.to_2D()
    area = first = second = 0.0
    zs = []
    for poly in plane.polygons_full:
        for sign, ring in [(1.0, poly.exterior), *((-1.0, r) for r in poly.interiors)]:
            uv = np.asarray(ring.coords)
            p = np.c_[uv, np.zeros(len(uv)), np.ones(len(uv))] @ to3d.T
            x, z = p[:, 0], p[:, 2]
            zs.append(z)
            c = x[:-1] * z[1:] - x[1:] * z[:-1]       # Green's theorem, ring by ring
            a = c.sum() / 2.0
            k = sign if a > 0 else -sign
            area += k * a
            first += k * (c * (z[:-1] + z[1:])).sum() / 6.0
            second += k * (c * (z[:-1] ** 2 + z[:-1] * z[1:] + z[1:] ** 2)).sum() / 12.0
    zc = first / area
    z = np.concatenate(zs)
    return (second - area * zc ** 2) / max(z.max() - zc, zc - z.min())


def strength(mesh: trimesh.Trimesh, mass_g: float) -> list[tuple[str, float]]:
    """(overhang name, highest bending stress in MPa) at the factored load."""
    load = mass_g * 1e-3 * 9.80665 * G_ULT
    ys = sorted(y for _, y in clf.NF_HOLES)
    fwd, aft = ys[0], ys[-1]
    cg = 0.5 * (clf.NF_Y0 + clf.NF_Y1)
    share = (cg - fwd) / (aft - fwd)
    out = []
    for name, force, hole, root in (("forward overhang", load * (1 - share), fwd, BOSS_Y[0]),
                                    ("aft overhang", load * share, aft, BOSS_Y[-1])):
        lo, hi = sorted((hole, root))
        s = max(force * abs(y - hole) / section_modulus(mesh, y)
                for y in np.linspace(lo + 0.3, hi - 0.3, 25))
        out.append((name, s))
    return out


def hand_beams(mass_g: float) -> list[tuple[str, float]]:
    """(name, bending stress MPa) for the parts the mesh cantilevers do not cover."""
    load = mass_g * 1e-3 * 9.80665 * G_ULT
    side = load / 2                                       # one side arm
    corner = load / 4
    # all on the inboard boss, plate at its thin aft thickness
    plate = side * (ARM_XC - 20.0) / (PLATE_L * 2.0 ** 2 / 6)
    post = abs(clf.NF_HOLES[2][0])
    tail = corner * (TAIL_X - post) / ((TAIL_W - 3.3) * TAIL_T ** 2 / 6)
    tongue = corner * TONGUE_L / 2 / (TOE_W * TONGUE_T ** 2 / 6)
    return [("cradle plate", plate), ("tail bar", tail), ("tongue and lip", tongue)]


def moving_parts():
    """Board envelope with its tail bar and both toes, one solid at home."""
    import manifold3d as m3
    toe = clf.to_man(trimesh.load(TOE, force="mesh"))
    hw = clf.NF_W / 2
    low = clf.to_man(clf.box(-hw, hw, clf.NF_Y0, clf.NF_Y1, clf.NF_Z0, clf.NF_BOARD_Z + 0.01))
    for x, y in clf.NF_HOLES:                             # zone contract hole keep-out
        low -= m3.Manifold.cylinder(3, 3.55, 3.55, 32).translate((x, y, clf.NF_Z0 - 1))
    high = clf.to_man(clf.box(-hw, hw, clf.NF_Y0, clf.NF_Y1, clf.NF_BOARD_Z, clf.NF_Z1))
    tail = clf.to_man(trimesh.load(TAIL, force="mesh"))
    return high + low + tail + toe + toe.mirror((1, 0, 0))


def way_out(shelf: trimesh.Trimesh, hull, path=EXIT_PATH) -> tuple[float, tuple]:
    """(largest overlap mm3, pose) over the whole path."""
    import cargo_duct_layout_fit as cd
    x0, x1, y0, y1 = OPENING
    near = clf.to_man(clf.box(-90, 90, 220, 430, 60, 215))
    world = (hull ^ near) - clf.to_man(clf.box(x0, x1, y0, y1, 60, 95))
    world += clf.to_man(shelf)
    for b in cd.kept_boxes():                             # tilt drives and aft nodes
        if "N1" not in b.name and "chin" not in b.name:
            world += clf.to_man(clf.box(b.x0, b.x1, b.y0, b.y1, b.z0, b.z1))
    world += clf.to_man(clf.box(-34.75, 34.75, 163, 283, TRAY_Z0, TRAY_Z0 + 43.4))
    world += clf.to_man(clf.box(-27.5, 27.5, FE_POWER_Y0, FE_POWER_Y0 + 57, 163, 208))
    py = clf.NF_HOLES[0][1] + 3.5
    pz = float(trimesh.load(TOE, force="mesh").bounds[0][2])
    body = moving_parts().translate((0, -py, -pz))
    worst: tuple[float, tuple] = (0.0, path[0])
    for a, b in zip(path, path[1:]):
        span = np.abs(np.subtract(b, a)) * (1, 1, 1.5)    # 1 deg moves the far end about 1.5 mm
        for t in np.linspace(0, 1, int(np.ceil(span.max() / EXIT_STEP)) + 1):
            dy, dz, deg = np.add(a, t * np.subtract(b, a))
            v = (body.rotate((-deg, 0, 0)).translate((0, py + dy, pz + dz)) ^ world).volume()
            if v > worst[0]:
                worst = (v, tuple(round(float(q), 1) for q in (dy, dz, deg)))
    return worst


def fit(shelf: trimesh.Trimesh) -> list[tuple[str, bool, str]]:
    import winch_packaging_fit as wpf
    hull = clf.to_man(clf.shell_after_merge(wpf.load_hull())) ^ clf.to_man(
        clf.box(-90, 90, 200, 440, 60, 215))
    lay = clf.layout_t5()
    rows = []
    for name in ("node N1 Inara NoNFO (chin)", "node N1 cable zone"):
        near = (clf.to_man(clf.dilate(lay[name]["solid"], GAP)) ^ hull).volume()
        rows.append((f"{name}: hull inside the {GAP:g} mm gap", near < 1.0, f"{near:.1f} mm3"))
    m = clf.to_man(shelf)
    hit = (m ^ hull).volume()
    near = (m.translate([0, 0, -SHELF_GAP]) ^ hull).volume()
    rows.append((f"chin shelf: hull inside {SHELF_GAP:g} mm below", hit < 1.0 and near < 1.0,
                 f"{near:.1f} mm3"))
    board = clf.to_man(clf.box(-clf.NF_W / 2, clf.NF_W / 2, clf.NF_Y0, clf.NF_Y1,
                               clf.NF_BOARD_Z + 0.01, clf.NF_Z1))
    v = (m ^ board).volume()
    rows.append(("chin shelf against the board", v < 1.0, f"{v:.1f} mm3"))
    v = (moving_parts() ^ m).volume()
    rows.append(("board, tail bar and toes against the cradle", v < 1.0, f"{v:.1f} mm3"))
    out, pose = way_out(shelf, hull)
    rows.append(("way out through the belly, power module in place", out < 1.0,
                 f"{out:.1f} mm3" + (f" at {pose}" if out >= 1.0 else "")))
    up, aft = TRAY_Z0 - clf.NF_Z1, FE_POWER_Y0 - clf.NF_Y1
    rows.append(("gap to the pack tray above", up >= GAP, f"{up / 25.4:.3f} in ({up:.2f} mm)"))
    rows.append(("gap to the Flight Engineer power module", aft >= GAP,
                 f"{aft / 25.4:.3f} in ({aft:.2f} mm)"))
    return rows


def main() -> int:
    shelf = trimesh.load(SHELF, force="mesh")
    c = nonfo.load_contract()
    mass = nonfo.stack_mass(c) - c["mass_g"]["pouch"]["g"]
    bad = 0
    for name, ok, val in fit(shelf):
        bad += not ok
        print(f"  {'ok  ' if ok else 'FAIL'} {name}: {val}")
    print(f"  shelf load: {mass:.1f} g ({mass / 28.3495:.1f} oz) node at {G_ULT:.0f} g, "
          f"factor 3.0 included")
    for name, s in strength(shelf, mass) + hand_beams(mass):
        ok = s <= ALLOW
        bad += not ok
        print(f"  {'ok  ' if ok else 'FAIL'} {name}: {s * MPA_PSI:,.0f} psi ({s:.0f} MPa), "
              f"allowable {ALLOW * MPA_PSI:,.0f} psi ({ALLOW:.0f} MPa)")
    print(f"RESULT: {'PASS' if not bad else 'FAIL'}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
