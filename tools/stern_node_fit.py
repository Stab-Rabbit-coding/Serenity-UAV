#!/usr/bin/env python3
"""stern_node_fit.py -- Simon's node in the aft neck, in line with the air (hull frame, mm).

Simon's one NoNFO-Pilot-PB2 board stands on edge on stern_node_carrier.scad, which slides forward
off two pairs of floor rails.  The rails belong to the aft hull and are cut in at S47.

Fit:       board envelope (zone contract) and carrier against the recut forward hull, the aft hull
           with the rails, the splice collar, the S9 parts and the Flight Engineer modules.
Air:       free area at each neck station, with the board in line and as the older layout had it
           (across the air, nonfo_simon_fit.py), against the owner's 12.4 in2 floor.
Way out:   belly panel group off; carrier and board slide forward, then drop through the opening.
Strength:  load as docs/BAY_A_FWD_LAYOUT.md section 3 (79.4 g in every direction, factor 3.0),
           scaled to this node.  Uprights are cantilevers with section moduli from the mesh, no
           help from the board.  Rail lips, rail walls and the lock ear are hand beams.
NOT covered: cables and their plugs, heat, vibration, print quality, the board under its own PB2-I.

Usage:   python3 tools/stern_node_fit.py [--export] [--fig]      (about 30 s; exit 1 on a FAIL)
Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP
AI note: Written by Claude Opus 5.6 (Anthropic) under the author's direction, 2027-01-02.
         ENGINEERING REVIEW REQUIRED.
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path
from typing import Any

import numpy as np
import trimesh
from manifold3d import Manifold
from shapely.geometry import Point, Polygon, box as rect

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cargo_duct_layout_fit as cdl  # noqa: E402
import nonfo_inara_fit as inara  # noqa: E402
import nonfo_simon_fit as nonfo  # noqa: E402
import s9_placement_check as s9  # noqa: E402
from cargo_layout_fit import box, to_man  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SCAD = ROOT / "airframe/openscad/fuselage/cargo/stern_node_carrier.scad"
FUSELAGE = ROOT / "airframe/stls/fuselage"
OUT = {p: FUSELAGE / "cargo" / f"stern_node_{p}.stl" for p in ("carrier", "rails")}
AFT = FUSELAGE / "middle_rear_shell24_2mm_merged.stl"
FIG = ROOT / "docs/figures/stern_node_carrier.png"
# stern_node_carrier.scad
BY0, BZ0, PCB_X = 429.0, 108.4, -3.1                     # board corner; its bottom face
FOOT_TOP, FOOT_W, LIP, LIP_T, WALL = 107.4, 34.2, 2.2, 2.4, 3.0
RAIL_L, EAR_T, EAR_W, LOCK_Z = 14.0, 3.6, 12.0, 101.8
GAP, TOUCH = 2.0, 0.5
SLIDE, DROP, STEP = 97.0, 100.0, 3.0                    # mm forward, then down
FE = {"Flight Engineer power": (-27, 28, 310, 367, 168, 213),    # cargo_duct_layout_fit.py
      "Flight Engineer logic": (-9, 9, 370, 410, 171, 231)}
RHO = 1.08e-3                                            # g/mm3, PA12-CF [REF-MAT-019]
HULL_MPA = 43.0                                          # build axis, as tools/belly_land_fe.py
PANEL = ("winch", "Observer", "fairlead", "belly panel")
NECK = range(446, 525, 4)


def export() -> None:
    """Carrier as a print part; rails trimmed to the neck floor."""
    for part, path in OUT.items():
        subprocess.run(["openscad", "-o", str(path), "-D", f'PART="{part}"', str(SCAD)],
                       check=True, capture_output=True)
    above = (to_man(trimesh.load(OUT["rails"])) - aft_hull()).decompose()
    keep = Manifold()
    for m in above:
        if m.bounding_box()[5] > FOOT_TOP - 3.0:         # the piece under the skin is dropped
            keep += m
    mesh = keep.to_mesh()
    trimesh.Trimesh(mesh.vert_properties[:, :3], mesh.tri_verts).export(OUT["rails"])


def aft_hull() -> Manifold:
    """The published aft hull."""
    return to_man(trimesh.load(AFT))


def board(c: dict) -> Manifold:
    """Board with its PB2-I and hold-down, as one envelope, less the space at the screw posts."""
    w, h = c["outline"]["w"], c["outline"]["h"]
    low = PCB_X - c["stack"]["carrier_bottom_max"]
    out = to_man(box(low, low + nonfo.stack_height(c), BY0, BY0 + w, BZ0, BZ0 + h))
    for y, z in c["holes"]["xy"]:
        post = Manifold.cylinder(1.01, 3.55, 3.55, 32).rotate([0, 90, 0])
        out -= post.translate([low - 0.01, BY0 + y, BZ0 + z])
    return out


def air(y: float, aft: trimesh.Trimesh, blocks: list) -> float:
    """Free area (mm2) of the neck passage at a station, less the (x0, x1, z0, z1) blocks."""
    m = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, -1, 0, y], [0, 0, 0, 1]], float)
    plane = aft.section([0, 1, 0], [0, y, 0]).to_2D(to_2D=m)[0]
    holes = [Polygon(r) for p in plane.polygons_full for r in p.interiors]
    free: Any = min((q for q in holes if q.contains(Point(0, -160))), key=lambda q: q.area)
    for x0, x1, z0, z1 in blocks:
        free = free.difference(rect(x0, -z1, x1, -z0))
    return free.area


def outline(parts: list[Manifold], y: float) -> list:
    """Bounding blocks of each part where it crosses a station."""
    out = []
    for m in parts:
        cut = m ^ to_man(box(-99, 99, y - 1, y + 1, 60, 250))
        for p in cut.decompose():
            b = p.bounding_box()
            out.append((b[0], b[3], b[2], b[5]))
    return out


def strength(carrier: trimesh.Trimesh, grams: float) -> list[tuple[str, float, float]]:
    """(name, stress, allowable), MPa, at the factored load."""
    load = grams * 1e-3 * 9.80665 * inara.G_ULT
    c = nonfo.load_contract()
    mid = BZ0 + c["outline"]["h"] / 2
    arm = mid - FOOT_TOP
    zs = np.linspace(FOOT_TOP + 0.3, mid, 20)
    worst = 0.0
    for z in zs:
        worst = max(worst, load * (mid - z) / modulus_about_y(carrier, z))
    couple = load * (arm + 2.4) / (FOOT_W - LIP)         # N on the rail lips of one side
    lip = couple * LIP / 2 / (2 * RAIL_L * LIP_T ** 2 / 6)
    wall = (load / 2) * 12.0 / (2 * RAIL_L * WALL ** 2 / 6)
    ear = load * (FOOT_TOP - 1.2 - LOCK_Z) / ((EAR_W - 3.3) * EAR_T ** 2 / 6)
    return [("uprights, side load", worst, inara.ALLOW), ("rail lips, side load", lip, HULL_MPA),
            ("rail walls, side load", wall, HULL_MPA), ("lock ear, forward load", ear, inara.ALLOW)]


def modulus_about_y(mesh: trimesh.Trimesh, z: float) -> float:
    """Section modulus (mm3) at height z for side load (bending in X)."""
    plane, to3d = mesh.section([0, 0, 1], [0, 0, z]).to_2D()
    area = first = second = 0.0
    xs = []
    for poly in plane.polygons_full:
        for ring, outer in [(poly.exterior, True), *((r, False) for r in poly.interiors)]:
            uv = np.asarray(ring.coords)
            p = np.c_[uv, np.zeros(len(uv)), np.ones(len(uv))] @ to3d.T
            x, y = p[:, 0], p[:, 1]
            xs.append(x)
            k = y[:-1] * x[1:] - y[1:] * x[:-1]
            s = 1.0 if (k.sum() > 0) == outer else -1.0
            area += s * k.sum() / 2
            first += s * (k * (x[:-1] + x[1:])).sum() / 6
            second += s * (k * (x[:-1] ** 2 + x[:-1] * x[1:] + x[1:] ** 2)).sum() / 12
    c, x = first / area, np.concatenate(xs)
    return (second - area * c ** 2) / max(x.max() - c, c - x.min())


def figure(stack: Manifold, carrier: Manifold, rails: Manifold, old: tuple) -> None:
    """End view of both layouts in the neck, and a side view with the way out."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle
    shell = trimesh.load(AFT)
    fig, ax = plt.subplots(1, 3, figsize=(15, 5.4), width_ratios=[1, 1, 1.7])
    m = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, -1, 0, 492], [0, 0, 0, 1]], float)
    now = outline([stack], 470)[0]
    for a, title, b in ((ax[0], "Before: board across the air", (old[0], old[1], old[4], old[5])),
                        (ax[1], "Now: board on edge, in line", now)):
        for p in shell.section([0, 1, 0], [0, 492, 0]).to_2D(to_2D=m)[0].polygons_full:
            for r in (p.exterior, *p.interiors):
                xy = np.array(r.coords) / 25.4
                a.plot(xy[:, 0], -xy[:, 1], color="#444", lw=1)
        a.add_patch(Rectangle((b[0] / 25.4, b[2] / 25.4), (b[1] - b[0]) / 25.4,
                              (b[3] - b[2]) / 25.4, color="#d9480f"))
        a.set(title=title, aspect="equal", xlabel="in, starboard (-) to port (+)")
    ax[0].set_ylabel("in, hull Z")
    for part, color, name in ((rails, "#444", "floor rails (hull)"),
                              (stack, "#d9480f", "board and PB2-I"),
                              (carrier, "#1971c2", "carrier")):
        mesh = part.to_mesh()
        v = mesh.vert_properties[:, 1:3] / 25.4
        ax[2].tripcolor(v[:, 0], v[:, 1], mesh.tri_verts, facecolors=np.zeros(len(mesh.tri_verts)),
                        cmap=matplotlib.colors.ListedColormap([color]))
        ax[2].plot([], [], color=color, lw=6, label=name)
    b = np.array(stack.bounding_box()) / 25.4
    ax[2].axvline(430 / 25.4, color="#888", ls="--", lw=1)
    ax[2].text(430 / 25.4 - 0.05, 7.05, "belly opening ends", ha="right", color="#666")
    fwd = b[1] - SLIDE / 25.4
    ax[2].add_patch(Rectangle((fwd, b[2]), b[4] - b[1], b[5] - b[2], fill=False, ls=":",
                              ec="#d9480f"))
    ax[2].annotate("", (fwd + 1.7, 5.3), (b[1], 5.3), arrowprops={"arrowstyle": "->", "lw": 2})
    ax[2].annotate("", (fwd + 1.7, 3.3), (fwd + 1.7, 5.3), arrowprops={"arrowstyle": "->", "lw": 2})
    ax[2].set(title="From port: one screw out, forward 3.8 in, then down", aspect="equal",
              xlabel="in aft of the bow datum", xlim=(12.6, 21.5), ylim=(3.2, 7.3))
    ax[2].legend(loc="upper right", fontsize=8)
    fig.suptitle("Simon's node in the aft neck (S10). ENGINEERING REVIEW REQUIRED")
    fig.tight_layout()
    fig.savefig(FIG, dpi=100)


def main() -> int:
    if "--export" in sys.argv:
        export()
    bad = 0

    def line(good: bool, text: str) -> None:
        nonlocal bad
        bad += not good
        print(f"  {'ok  ' if good else 'FAIL'} {text}")

    c = nonfo.load_contract()
    mesh = trimesh.load(OUT["carrier"])
    carrier, rails = to_man(mesh), to_man(trimesh.load(OUT["rails"]))
    stack, aft = board(c), aft_hull()
    line(mesh.is_watertight and mesh.body_count == 1, "carrier is one closed solid")
    joined = aft + rails
    line(len(joined.decompose()) == len(aft.decompose()), "rails join the aft hull as one body")
    placed = s9.parts()
    off = {n for n in placed if n.startswith(PANEL)}
    world = {"forward hull": s9.hull(), "aft hull and rails": joined,
             "splice collar": s9.solid(FUSELAGE / "cargo_middle_splice_collar.stl"),
             **{n: to_man(box(*b)) for n, b in FE.items()},
             **{n: m for n, m in placed.items() if n not in off}}
    grow = [stack.translate(t) for t in np.vstack([np.eye(3), -np.eye(3)]) * GAP]
    near = {n: max((g ^ m).volume() for g in grow) for n, m in world.items()}
    line(max(near.values()) < TOUCH, f"board clear of everything by {GAP:g} mm "
         f"({GAP / 25.4:.2f} in): {max(near.values()):.1f} mm3 at most")
    for n, m in (("board", stack), *world.items()):
        if (v := (carrier ^ m).volume()) > TOUCH:
            line(False, f"carrier x {n}: {v:.1f} mm3")
    worst, where = 0.0, ""
    moving = carrier + stack
    poses = [(-d, 0.0) for d in np.arange(0, SLIDE + STEP, STEP)]
    poses += [(poses[-1][0], -float(d)) for d in np.arange(0, DROP, STEP)]
    for dy, dz in poses:
        m = moving.translate((0, dy, dz))
        for n, w in world.items():
            if (v := (m ^ w).volume()) > worst:
                worst, where = v, f" on the {n} at {dy:.0f}, {dz:.0f} mm"
    line(worst < TOUCH, f"way out, {SLIDE / 25.4:.1f} in forward then down: {worst:.1f} mm3{where}")

    shell = trimesh.load(AFT)
    new = {y: air(y, shell, outline([stack, carrier, rails], y)) for y in NECK}
    _, old = nonfo.layout(c, True)
    across = {y: air(y, shell, [(old[0], old[1], old[4], old[5])]) for y in range(484, 501, 4)}
    y = min(new, key=new.__getitem__)
    line(new[y] >= cdl.A_STREAM_MIN, f"air at the tightest neck station Y {y}: "
         f"{new[y] / 645.16:.1f} in2 "
         f"({new[y]:.0f} mm2), floor {cdl.A_STREAM_MIN / 645.16:.1f} in2")
    print(f"       older layout, board across the air: {min(across.values()) / 645.16:.1f} in2 "
          f"({min(across.values()):.0f} mm2)")

    if "--fig" in sys.argv:
        figure(stack, carrier, rails, old)
    grams = nonfo.stack_mass(c) - c["mass_g"]["pouch"]["g"]
    for name, s, allow in strength(mesh, grams):
        line(s <= allow, f"{name}: {s * inara.MPA_PSI:,.0f} psi ({s:.0f} MPa) of "
             f"{allow * inara.MPA_PSI:,.0f} psi ({allow:.0f} MPa)")
    for n, m in (("carrier", carrier), ("rails", rails)):
        g = m.volume() * RHO
        print(f"       {n} {g:.1f} g ({g / 28.3495:.2f} oz), center Y {to_mesh_y(m):.1f}")
    print(f"RESULT: {'PASS' if not bad else 'FAIL'}")
    return 1 if bad else 0


def to_mesh_y(m: Manifold) -> float:
    """Station of the center of mass."""
    mesh = m.to_mesh()
    return float(trimesh.Trimesh(mesh.vert_properties[:, :3], mesh.tri_verts).center_mass[1])


if __name__ == "__main__":
    sys.exit(main())
