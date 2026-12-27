#!/usr/bin/env python3
"""twin_pack_tray_strength.py -- crash-load check of the open-mesh twin battery tray.

Owner 2026-12-27: "make the battery tray a mesh instead of solid."  The tray
(airframe/openscad/fuselage/twin_pack_tray.scad) is a box whose windows leave hoops in planes of
constant Y.  Load: both packs and sleds at 79.4 g down, up or sideways (plan 2026-10-26-001 R7,
FOS 3.0), and forward on the stop plate.

Method: a 2-D elastic frame of one hoop pitch, with the load spread along the loaded side.  The
frame is held at its two upper corners only, where the side walls meet the skin; the skin bond
further down the walls is ignored (conservative).  Solid-wall stress is divided by the hoop
fraction MESH_WIN / MESH_PITCH leaves where a window can lie, i.e. more than MESH_EDGE from a
corner.  The stop plate is a simply supported strip across the tray height, M = q h^2 / 8, which
ignores the help of its two side edges, divided by its solid fraction.
Allowable: flexural strength X-Y less its scatter, 160 - 30 = 130 MPa [REF-MAT-019].  That holds
only when the tray is printed standing on the stop plate, so the hoops lie in the layers.
Not covered: the aft gate and latch (open item, docs/BATTERY_TRIM_ENDURANCE_OPTIONS.md), fatigue.

Usage: python3 tools/twin_pack_tray_strength.py     (exit 1 if a margin is short)
Author: Claude (Claude Opus 5.6, Anthropic) under the direction of Stab-Rabbit-coding, 2026-12-27.
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fdm_materials import PA12_CF  # noqa: E402

SCAD = Path(__file__).resolve().parents[1] / "airframe/openscad/fuselage"
N_G, FOS = 79.4, 3.0
PACKS_G = 2 * 321.0 + 11.42          # two R-Line 6S 2200 packs and both sleds (ledger)
ALLOW = PA12_CF["flex_strength_mpa"] - 30.0
E_MPA = PA12_CF["flex_mod_mpa"]
N_EL = 40                            # elements per side


def scad(name: str) -> float:
    """One numeric parameter from the tray SCAD or its generated parameter file."""
    for f in ("twin_pack_tray.scad", "twin_pack_tray_params.scad"):
        m = re.search(rf"^{name}\s*=\s*([\d.]+)\s*;", (SCAD / f).read_text(encoding="utf-8"), re.M)
        if m:
            return float(m.group(1))
    raise KeyError(name)


def frame(b: float, h: float, t: float, side: int, force: tuple[float, float],
          gone=()) -> np.ndarray:
    """Peak fiber stress [MPa] of each element, solid wall; force [N/mm of Y] on one side.
    Elements in `gone` are cut out (left with a millionth of their stiffness)."""
    corner = [(0.0, 0.0), (b, 0.0), (b, h), (0.0, h), (0.0, 0.0)]
    pts = np.array([np.array(p) + (np.array(q) - np.array(p)) * k / N_EL
                    for p, q in zip(corner, corner[1:]) for k in range(N_EL)])
    n = len(pts)
    k_all, f_all, els = np.zeros((3 * n, 3 * n)), np.zeros(3 * n), []
    for i in range(n):
        j = (i + 1) % n
        d = pts[j] - pts[i]
        le = float(np.hypot(*d))
        c, s = d / le
        ea, ei = E_MPA * t / le, E_MPA * t ** 3 / 12 / le ** 3
        if i in gone:
            ea, ei = ea * 1e-6, ei * 1e-6
        k = np.zeros((6, 6))
        k[np.ix_([0, 3], [0, 3])] = ea * np.array([[1, -1], [-1, 1]])
        k[np.ix_([1, 2, 4, 5], [1, 2, 4, 5])] = ei * np.array(
            [[12, 6 * le, -12, 6 * le], [6 * le, 4 * le ** 2, -6 * le, 2 * le ** 2],
             [-12, -6 * le, 12, -6 * le], [6 * le, 2 * le ** 2, -6 * le, 4 * le ** 2]])
        rot = np.zeros((6, 6))
        rot[:3, :3] = rot[3:, 3:] = np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])
        dof = [3 * i, 3 * i + 1, 3 * i + 2, 3 * j, 3 * j + 1, 3 * j + 2]
        k_all[np.ix_(dof, dof)] += rot.T @ k @ rot
        els.append((k @ rot, dof))
    for m in range(N_EL + 1):
        w = (0.5 if m in (0, N_EL) else 1.0) / N_EL
        x = (side * N_EL + m) % n
        f_all[3 * x] += w * force[0]
        f_all[3 * x + 1] += w * force[1]
    held = {3 * x + a for x in (2 * N_EL, 3 * N_EL) for a in (0, 1)}
    free = [a for a in range(3 * n) if a not in held]
    u = np.zeros(3 * n)
    u[free] = np.linalg.solve(k_all[np.ix_(free, free)], f_all[free])
    out = []
    for kr, dof in els:
        q = kr @ u[dof]
        out.append(6 * max(abs(q[2]), abs(q[5])) / t ** 2 + abs(q[0]) / t)
    return np.array(out)


def main() -> int:
    """Print the least factor of safety per load case."""
    t, w, h = scad("RAIL_T"), scad("TRAY_W"), scad("TRAY_H")
    length = scad("TRAY_Y1") - scad("TRAY_Y0")
    edge, bar = scad("MESH_EDGE"), scad("STOP_BAR")
    solid = 1.0 - scad("MESH_WIN") / scad("MESH_PITCH")
    total = PACKS_G * 1e-3 * N_G * 9.80665
    b_c, h_c, q = w + t, h + t, total / length
    print(f"load {total:.0f} N ({total / 4.44822:.0f} lbf) at {N_G} g; "
          f"hoops {100 * solid:.0f} % solid; allowable {ALLOW:.0f} MPa at FOS {FOS}")
    ok = True
    cases = (("down", 0, (0.0, -q)), ("up", 2, (0.0, q)), ("sideways", 1, (q, 0.0)))
    for name, side, force in cases:
        s = frame(b_c, h_c, t, side, force)
        corner = mesh = 0.0
        for i, v in enumerate(s):
            span = b_c if (i // N_EL) % 2 == 0 else h_c
            x = (i % N_EL + 0.5) * span / N_EL
            if min(x, span - x) > edge + t / 2:
                mesh = max(mesh, v / solid)
            else:
                corner = max(corner, v)
        low = ALLOW / max(corner, mesh)
        ok &= low >= FOS
        print(f"  {name:9s} solid corner {corner:5.1f} MPa, mesh {mesh:5.1f} MPa, FOS {low:.2f}")
    t_s = scad("STOP_T")
    s_stop = 0.75 * total / (w * h) * h ** 2 / t_s ** 2 / (4 * bar / h)
    ok &= ALLOW / s_stop >= FOS
    print(f"  forward   stop plate {s_stop:5.1f} MPa, FOS {ALLOW / s_stop:.2f}")
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
