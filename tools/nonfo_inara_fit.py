#!/usr/bin/env python3
"""nonfo_inara_fit.py -- fit and shelf strength of Inara's merged Pilot-NoNFO node (hull frame, mm).

Inara's Pilot and TACCO capes become one NoNFO-Pilot-PB2 board on one PB2-I (owner, 2026-12-27).
The board lies flat in the chin on chin_node_shelf.scad, under the twin pack tray.  Stations are in
tools/cargo_layout_fit.py (NF_*); the outline and height come from the zone contract.

Fit:       board stack, cable zone and shelf against the merged head and cargo hull, the pack tray
           and the Flight Engineer power module.
Strength:  shelf only.  Load as docs/BAY_A_FWD_LAYOUT.md section 3 (79.4 g, factor 3.0 included),
           scaled to this node's mass.  The board carries the load to its four screws as a simple
           beam; the shelf overhangs forward and aft of the hull bosses as cantilevers.  Section
           moduli come from the mesh.  Stress runs in the print layers, so the X-Y tensile strength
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

SHELF = os.path.join(clf.REPO, "airframe", "stls", "fuselage", "cargo", "chin_node_shelf.stl")
GAP = 2.0          # static gap, cargo_layout_fit nodes
SHELF_GAP = 0.3    # shelf over the chin floor: a fixed plate on four bosses
TRAY_Z0 = 170.5    # twin_head_pack_fit: TRAY_ZC - TRAY_H / 2
FE_POWER_Y0 = 318.0  # cargo_duct_layout_fit Flight Engineer power module, forward face
G_ULT = 3.0 * 79.4  # factor 3.0 on the 79.4 g limit load (docs/BAY_A_FWD_LAYOUT.md section 3)
ALLOW = 86.0 - 6.0  # MPa [REF-MAT-019], X-Y
BOSS_Y = sorted({y for _, y in clf.SHELF_BOSS})
MPA_PSI = 145.04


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


def fit(shelf: trimesh.Trimesh) -> list[tuple[str, bool, str]]:
    import winch_packaging_fit as wpf
    hull = clf.to_man(clf.shell_after_merge(wpf.load_hull())) ^ clf.to_man(
        clf.box(-90, 90, 200, 335, 80, 200))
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
    for name, s in strength(shelf, mass):
        ok = s <= ALLOW
        bad += not ok
        print(f"  {'ok  ' if ok else 'FAIL'} {name}: {s * MPA_PSI:,.0f} psi ({s:.0f} MPa), allowable "
              f"{ALLOW * MPA_PSI:,.0f} psi ({ALLOW:.0f} MPa)")
    print(f"RESULT: {'PASS' if not bad else 'FAIL'}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
