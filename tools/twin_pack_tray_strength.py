#!/usr/bin/env python3
"""twin_pack_tray_strength.py -- crash-load check of the open-mesh twin battery tray.

Owner 2026-12-27: "make the battery tray a mesh instead of solid."  The tray
(airframe/openscad/fuselage/twin_pack_tray.scad) is a box whose windows leave hoops in planes of
constant Y.  Owner 2026-12-27 (Brief H5, X1): the packs go in through a roof hatch one pack wide, so
the port half of the ceiling is cut away.  The starboard pack stays under its half ceiling; two
webbing straps hold the port pack to the floor and port wall; a fixed plate at each end stops the
floor swaying.  Load: both packs at 79.4 g down, up, sideways, forward and aft (plan
2026-10-26-001 R7, FOS 3.0).

Method: a 2-D elastic frame of one hoop pitch, with the load spread along the loaded side.  The
frame is held at its two upper corners only, where the side walls meet the skin; the skin bond
further down the walls is ignored (conservative).  Solid-wall stress is divided by the hoop
fraction MESH_WIN / MESH_PITCH leaves where a window can lie, i.e. more than MESH_EDGE from a
corner.  The end plates are strips spanning from the floor to a top bar, M = q h^2 / 8, and the top
bar spans the open port half, from the starboard ceiling's edge to the port wall.  With the end
plates in, the frame's two lower corners cannot move sideways:
the floor is a beam 120 mm long and 74 mm deep.
The bevels on the four front corners are taken as if they ran the whole length (conservative: the
end plate beside them carries part of that load).
Allowable: flexural strength X-Y less its scatter, 160 - 30 = 130 MPa [REF-MAT-019].  That holds
only when the tray is printed standing on the stop plate, so the hoops lie in the layers.
Not covered: the skin bond, strap and buckle (no part chosen), the packs' own cases, fatigue.

Usage: python3 tools/twin_pack_tray_strength.py     (exit 1 if a margin is short)
Author: Claude (Claude Opus 5.6, Anthropic) under the direction of Stab-Rabbit-coding, 2026-12-27.
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import numpy as np
import shapely

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fdm_materials import PA12_CF  # noqa: E402

SCAD = Path(__file__).resolve().parents[1] / "airframe/openscad/fuselage"
N_G, FOS = 79.4, 3.0
PACKS_G = 2 * 326.7                  # two R-Line 6S 2200 packs (ledger, CELL-6S-2200)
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


def scad_list(name: str) -> list[float]:
    """One list parameter from the tray SCAD."""
    m = re.search(rf"^{name}\s*=\s*\[([^\]]*)\]", (SCAD / "twin_pack_tray.scad").read_text(
        encoding="utf-8"), re.M)
    if not m:
        raise KeyError(name)
    return [float(v) for v in m.group(1).split(",")]


def beveled(t: float, name: str) -> float:
    """Stress at a front corner over that at a plain one: least thickness left between the bevel
    outside and the fillet inside, squared."""
    out, up = scad_list(name)[:2]
    fil, (pad, high) = scad("FILLET"), scad_list("WALL_PAD")
    inner = shapely.LineString([(-60, 0), (-fil, 0), (-pad, fil - pad), (-pad, high),
                                (0, high + 4 * pad), (0, 60)])
    outer = shapely.LineString([(-60, -t), (t - out, -t), (t, up - t), (t, 60)])
    return max(1.0, (t / inner.distance(outer)) ** 2)


def frame(b: float, h: float, t: float, side: int, force: tuple[float, float],
          gone=(), over: tuple[int, int] = (0, N_EL), floor_held: bool = False) -> np.ndarray:
    """Peak fiber stress [MPa] of each element, solid wall; force [N/mm of Y] on one side.
    Elements in `gone` are cut out (left with a millionth of their stiffness).  The force is spread
    over elements `over` of its side; `floor_held` stops the lower corners moving sideways."""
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
    lo, hi = over
    for m in range(lo, hi + 1):
        w = 1.0 if lo == hi else (0.5 if m in (lo, hi) else 1.0) / (hi - lo)
        x = (side * N_EL + m) % n
        f_all[3 * x] += w * force[0]
        f_all[3 * x + 1] += w * force[1]
    held = {3 * x + a for x in (2 * N_EL, 3 * N_EL) for a in (0, 1)}
    if floor_held:
        held |= {0, 3 * N_EL}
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
    port_open = range(2 * N_EL, 2 * N_EL + N_EL // 2)
    ok = True

    low_c, top_c = beveled(t, "BEVEL_LOW"), beveled(t, "BEVEL_TOP")
    print(f"front corner bevels: stress x {low_c:.2f} at the floor, x {top_c:.2f} at the ceiling")

    def report(name: str, s: np.ndarray, frac: float = solid) -> None:
        nonlocal ok
        corner = mesh = 0.0
        for i, v in enumerate(s):
            if i in port_open:
                continue
            span = b_c if (i // N_EL) % 2 == 0 else h_c
            x = (i % N_EL + 0.5) * span / N_EL
            if min(x, span - x) > edge + t / 2:
                mesh = max(mesh, v / frac)
            else:
                at_floor = i < N_EL or (x < span / 2) == (i // N_EL == 1)
                corner = max(corner, v * (low_c if at_floor else top_c))
        low = ALLOW / max(corner, mesh)
        ok &= low >= FOS
        print(f"  {name:22s} solid corner {corner:5.1f} MPa, mesh {mesh:5.1f} MPa, FOS {low:.2f}")
    half = N_EL // 2
    cut: dict = {"gone": port_open, "floor_held": True}
    report("down", frame(b_c, h_c, t, 0, (0.0, -q), **cut))
    report("to port", frame(b_c, h_c, t, 1, (q, 0.0), **cut))
    report("to starboard", frame(b_c, h_c, t, 3, (-q, 0.0), **cut))
    # one pack pushes its half ceiling up; the starboard wall and ceiling are more solid there
    frac_s = 1.0 - scad("MESH_WIN_S") / scad("MESH_PITCH")
    report("up, starboard pack", frame(b_c, h_c, t, 2, (0.0, q / 2), over=(half, N_EL), **cut),
           frac_s)
    # each strap: half its load at the port wall, half pulling up the floor's center pad
    leg = total / 2 / scad("N_STRAP") / 2
    pad = scad("PAD_L")
    s_pad = frame(b_c, h_c, t, 0, (0.0, leg / pad), over=(half, half), **cut)
    net = 1.0 - scad("SLOT_L") / pad
    ok &= ALLOW / (s_pad.max() / net) >= FOS
    print(f"  up, port pack straps   {leg:.0f} N ({leg / 4.44822:.0f} lbf) a leg, floor pad "
          f"{s_pad.max() / net:5.1f} MPa, FOS {ALLOW * net / s_pad.max():.2f}")
    t_s, top = scad("STOP_T"), scad("TOP_BAR")
    s_stop = 0.75 * total / (w * h) * h ** 2 / t_s ** 2 / (4 * bar / h)
    bay = w / 2 + scad_list("LEDGE_STEP")[1]                    # open port half + ledge step
    s_top = (total / 2 / w) * bay ** 2 / 8 / (top * t_s ** 2 / 6)
    ok &= ALLOW / max(s_stop, s_top) >= FOS
    print(f"  forward and aft        end plate {s_stop:5.1f} MPa, top bar {s_top:5.1f} MPa, "
          f"FOS {ALLOW / max(s_stop, s_top):.2f}")
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
