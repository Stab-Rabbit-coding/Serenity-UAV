#!/usr/bin/env python3
"""cargo_bay_mounts_check.py -- fit and strength of the S9 cargo bay mounts (hull frame, mm).

Parts: the Cargo Observer frame on the belly panel (cargo_observer_mount.scad) and the slide-in
hangers of aft nodes N2 and N4 (cargo_node_hanger.scad).

Fit:       each part against the hull, its neighbours, and the placed cargo equipment.  The Observer
           frame stands on the panel, so the doors that the panel replaces are left out for it.
Strength:  node hangers only.  Load 30.5 lbf (135.5 N) per node in any direction, which already
           holds a factor of 3.0 (docs/BAY_A_FWD_LAYOUT.md section 3).  Each hanger is taken as a
           cantilever from the roof with half the load, split between the upper and lower board
           screws, and no help from the carrier (conservative).  Section moduli come from the mesh.
           Bending stress runs along Z, inside the print layers, so the X-Y tensile strength
           86 MPa less its 6 MPa scatter applies [REF-MAT-019].
NOT covered: vibration, screw and cup-floor bearing tests, print quality.

Usage:   python3 tools/cargo_bay_mounts_check.py        (about 1 min; exit 1 on a FAIL)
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
import cargo_duct_layout_fit as cdl  # noqa: E402

STL = os.path.join(os.path.dirname(HERE), "airframe", "stls", "fuselage", "cargo")
NODE = ("cargo_node_carrier", "cargo_node_hanger_fwd", "cargo_node_hanger_aft")
OBS = "cargo_observer_mount"
# Placed equipment, from tools/cargo_duct_layout_fit.py (run 2026-12-27): X0 X1 Y0 Y1 Z0 Z1
PLACED = {"Flight Engineer power": (-41, 4, 308, 378, 163, 208),
          "Flight Engineer logic": (9, 27, 318, 378, 179, 219),
          "tail speed controller": (-29, 4, 330, 374, 210, 225),
          "RCS gateway": (-3, 10.6, 380, 405.5, 183, 232),
          "brake guide (at the shaft bore)": (34.8, 50.2, 375.4, 392.5, 169.0, 195.1),
          "winch stack": (-24, 25.5, 331, 370.5, 89, 136),
          "winch servo": (25, 56.9, 348.3, 380.3, 113, 125),
          "winch pawl and solenoid": (-26, -10, 368.5, 407.5, 108.9, 134.6)}
BOARDS = (12.4, 28.4, 384.0, 419.0, 164.5, 219.5)   # N4 board stack; N2 is its mirror
OBS_BOARD = (3.0, 4.6, 372.0, 418.0, 97.0, 155.0)
LOAD = 135.5                                        # N per node, FOS 3.0 included
SCREW_Z = (167.5, 216.5)
ALLOW = 86.0 - 6.0                                  # MPa [REF-MAT-019], X-Y
RHO, IN = 1.08e-3, 25.4


def block(b: tuple) -> trimesh.Trimesh:
    return trimesh.creation.box(bounds=[[b[0], b[2], b[4]], [b[1], b[3], b[5]]])


def common(a: trimesh.Trimesh, b: trimesh.Trimesh) -> float:
    lo = np.maximum(a.bounds[0], b.bounds[0])
    if np.any(lo >= np.minimum(a.bounds[1], b.bounds[1])):
        return 0.0
    if a.is_volume and b.is_volume:
        return float(trimesh.boolean.intersection([a, b], engine="manifold").volume)
    pts = np.vstack([a.vertices, a.sample(4000, seed=1)])
    return a.volume * float(b.contains(pts).mean())   # open wall mesh: share of points inside


def port(m: trimesh.Trimesh) -> trimesh.Trimesh:
    out = m.copy()
    out.apply_transform(np.diag([-1.0, 1.0, 1.0, 1.0]))
    return out


def stress(m: trimesh.Trimesh) -> tuple[float, float, str]:
    """Highest bending stress (MPa), its Z, and the load direction."""
    worst = (0.0, 0.0, "")
    for z in np.arange(164.5, 225.0, 1.0):
        sec = m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
        if sec is None:
            continue
        flat, _ = sec.to_2D(to_2D=np.array([[1.0, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, -z],
                                            [0, 0, 0, 1]]))
        mom = sum(LOAD / 4.0 * max(z - s, 0.0) for s in SCREW_Z)
        polys = flat.polygons_full
        area = sum(p.area for p in polys)
        for k, way in ((0, "sideways"), (1, "fore and aft")):
            cen = sum(p.area * (p.centroid.x, p.centroid.y)[k] for p in polys) / area
            inert, reach = 0.0, 0.0
            for p in polys:
                for ring, sign in [(p.exterior, 1.0), *((r, -1.0) for r in p.interiors)]:
                    c = np.asarray(ring.coords)
                    c = c if ring.is_ccw else c[::-1]
                    u, v = c[:, k] - cen, c[:, 1 - k]
                    cross = u[:-1] * v[1:] - u[1:] * v[:-1]
                    total = float((cross * (u[:-1] ** 2 + u[:-1] * u[1:] + u[1:] ** 2)).sum())
                    inert += sign * abs(total) / 12.0
                    reach = max(reach, float(np.abs(u).max()))
            s = mom * reach / inert
            if s > worst[0]:
                worst = (s, float(z), way)
    return worst


def main() -> int:
    ok = True

    def line(good: bool, text: str) -> None:
        nonlocal ok
        ok &= good
        print(f"{'PASS' if good else 'FAIL'}  {text}")

    walls = [w if hasattr(w, "vertices") else w[-1] for w in cdl.wall_meshes()]
    doors = [i for i, w in enumerate(walls) if w.bounds[1][2] < 92.0]
    parts = {n: trimesh.load_mesh(os.path.join(STL, n + ".stl")) for n in (*NODE, OBS)}
    gear = {k: block(v) for k, v in PLACED.items()}
    gear["Observer board"] = block(OBS_BOARD)
    # The tilt drive, brake and controller boards at the shaft station of the hull bores.  The
    # published actuator meshes still sit 0.50 in (12.7 mm) forward of it (WBS TILT-STATION).
    for k in cdl.kept_boxes():
        if k.name.startswith(("worm", "tilt", "brake", "motor", "bracket", "drive")):
            gear[k.name] = block((k.x0, k.x1, k.y0, k.y1, k.z0, k.z1))
    items = [(f"N2 {n}", parts[n]) for n in NODE] + [(f"N4 {n}", port(parts[n])) for n in NODE]
    b4 = block(BOARDS)
    items += [("N4 boards", b4), ("N2 boards", port(b4)), ("Observer frame", parts[OBS])]
    for i, (n, m) in enumerate(items):
        if not m.is_volume:
            line(False, f"closed mesh: {n}")
            continue
        hits = [f"hull part {j} {v:.1f} mm3" for j, w in enumerate(walls)
                if not (n == "Observer frame" and j in doors) and (v := common(m, w)) > 0.1]
        hits += [f"{k} {v:.1f} mm3" for k, g in gear.items() if (v := common(m, g)) > 0.1]
        hits += [f"{k} {v:.1f} mm3" for k, g in items[i + 1:] if (v := common(m, g)) > 0.1]
        line(not hits, f"clear: {n}" + (": " + ", ".join(hits) if hits else ""))
    for n in NODE[1:]:
        s, z, way = stress(parts[n])
        line(s <= ALLOW, f"{n}: {s:.0f} MPa ({s * 145.04:,.0f} psi) {way} at Z {z:.0f}, allowable "
                         f"{ALLOW:.0f} MPa ({ALLOW * 145.04:,.0f} psi): {ALLOW / s:.1f} x on top "
                         "of the 3.0 in the load")
    lever = np.mean(SCREW_Z)
    pull = LOAD * (226.0 - lever) / (407.5 - 388.0) / 2.0
    print(f"      Foot screw pull, fore and aft case: {pull:.0f} N ({pull / 4.448:.0f} lbf) each")
    mass = {n: p.volume * RHO for n, p in parts.items()}
    node = sum(mass[n] for n in NODE)
    print(f"      Mass per node {node:.1f} g ({node / 28.35:.2f} oz); Observer frame "
          f"{mass[OBS]:.1f} g ({mass[OBS] / 28.35:.2f} oz), PA12-CF 1.08 g/cc [REF-MAT-019]")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
