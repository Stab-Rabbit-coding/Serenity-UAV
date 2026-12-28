#!/usr/bin/env python3
"""Voxel stress check of the fore landing-gear mount (LG-H7, port side).

Same solver, loads and limits as aft_gear_joint_fe.py. The part is the PUBLISHED
merged hull, gear box included, with the fore corner rebuilt to today's bay: the
stale opening is filled with 2 mm wall and an LG_SEAT_D collar, then recut for
the bay and the four bolts of lg_bay_corner_params.py. (The published opening
was cut around the wrong fore legs; it is recut at S48.)

The backing plate (4 mm by owner choice 2026-10-10, 5 mm proposed 2026-12-28) is
modeled in PA12-CF, joined to the collar over its whole face. The old design is
--edge 0 --plate-t 4. --export writes the plates, trimmed clear of their neighbors. Real clamping
falls between that and --no-plate.

Run:  python3 tools/fore_gear_mount_fe.py [--h 2.0] [--collar MM] [--edge MM] [--plate-t MM]
          [--no-plate] [--no-box] [--export]

AI attribution: written by Claude (Claude Opus 5.6, Anthropic) under the
direction of Stab-Rabbit-coding.
License: MIT (SPDX-License-Identifier: MIT) -- see tools/LICENSE.
"""

from __future__ import annotations

import argparse
import glob
import os
import sys

import numpy as np
import trimesh
from manifold3d import Manifold, OpType

import aft_gear_joint as agj
import aft_gear_joint_fe as fe
import lg_bay_corner_params as params
import merge_cargo_interior as mci

LABEL = "fore-port"
HULL = os.path.join(agj.REPO, "airframe", "stls", "fuselage", "head_cargo_shell24_2mm_merged.stl")
fe.LO, fe.HI = np.array([0.0, 222.0, 66.0]), np.array([112.0, 352.0, 190.0])
WALL_T = 2.0             # mm
PLATE_CLR = 0.5          # mm, plate to its neighbors


def export(plate: Manifold) -> int:
    """Trim the port plate clear of its neighbors and write it and its mirror."""
    for path in ("chin_node_shelf.stl", "wing_root_flange_port.stl"):
        hit = glob.glob(os.path.join(agj.REPO, "airframe", "stls", "**", path), recursive=True)
        if not hit:
            sys.exit(f"{path} not found")
        plate -= agj.grow(mci.to_man(trimesh.load(hit[0])), PLATE_CLR)
    body = max(plate.decompose(), key=lambda m: m.volume())
    agj.write_pair(agj.tri(body), "fore_gear_backing_plate_port.stl",
                   "fore_gear_backing_plate_stbd.stl", 0)
    print(f"backing plate {body.volume() / 1e3:.2f} cm3 each, trimmed "
          f"{(plate.volume() - body.volume()):.0f} mm3 of loose pieces")
    return 0


def main() -> int:
    """Rebuild the corner, solve, report."""
    ap = argparse.ArgumentParser(description=__doc__.split("\n", maxsplit=1)[0])
    ap.add_argument("--h", type=float, default=2.0, help="voxel edge, mm")
    ap.add_argument("--collar", type=float, default=mci.LG_SEAT_D, help="collar depth, mm")
    ap.add_argument("--edge", type=float, default=mci.LG_SEAT_EDGE["fore"],
                    help="collar and plate edge past the flange, mm")
    ap.add_argument("--plate-t", type=float, default=5.0, help="backing plate, mm")
    ap.add_argument("--no-plate", action="store_true", help="leave out the backing plate")
    ap.add_argument("--export", action="store_true", help="write the backing plate STLs")
    ap.add_argument("--no-box", action="store_true", help="shell only, no gear box")
    a = ap.parse_args()
    h, frame = a.h, mci.lg_bay_frame(LABEL)
    org, ex, ey, ez = frame
    src = trimesh.load(mci.BLENDER_SRC, process=False)
    src.merge_vertices()
    env = mci.to_man(mci.extract_envelope(mci.bake(src))) ^ agj.slab(200.0, 400.0)
    hull = trimesh.load(HULL)
    hull.merge_vertices()
    box = Manifold.cube(list(fe.HI - fe.LO + 8.0)).translate(list(fe.LO - 4.0))
    hull = mci.to_man(hull) ^ box
    if a.no_box:
        hull ^= env
    clr, t0 = mci.LG_FIT_CLR, mci.BAY_PLATE_T

    def layer(grow: float, d0: float, d1: float) -> Manifold:
        return mci.lg_skin_layer(env, org, ex, ey, ez, mci.BAY_PLATE_WB + 2 * grow,
                                 mci.BAY_PLATE_W + 2 * grow, mci.BAY_PLATE_ZB0 - grow,
                                 mci.BAY_PLATE_ZB0 + mci.BAY_PLATE_L + grow, d0, d1)

    hole = mci.lg_skin_layer(env, org, ex, ey, ez, mci.BAY_APER_W_BOT + 2 * clr,
                             mci.BAY_APER_W_TOP + 2 * clr, mci.BAY_APER_ZB0 - 30.0,
                             mci.BAY_APER_ZB0 + mci.BAY_APER_L + clr, -1.0, t0 + a.collar + 30.0)
    bolts = params.BOLTS[LABEL]
    bores = Manifold.batch_boolean([mci.to_man(mci.axis_cylinder(
        org + ey * u + ez * v, ex, -40.0, 40.0, mci.LG_M3_D / 2)) for u, v in bolts], OpType.Add)
    seat = layer(a.edge, t0, t0 + a.collar) - hole - bores
    d1 = t0 + a.collar
    plate = Manifold() if a.no_plate else layer(a.edge, d1, d1 + a.plate_t) - hole - bores
    if a.export:
        return export(plate)
    cut = layer(clr, -1.0, t0) + hole + bores
    part = (hull + layer(12.0, 0.0, WALL_T)) - cut + seat + plate
    r = fe.solve(part, seat, plate, frame, bolts, h, lambda q: (q[:, 1] < fe.LO[1] + h) | (
        q[:, 1] > fe.HI[1] - h) | (q[:, 0] < fe.LO[0] + h) | (q[:, 2] > fe.HI[2] - h),
        e_ring=fe.E_MOD)
    print(f"voxel {h} mm, {r['n']} bricks, solver {'ok' if r['info'] == 0 else r['info']}, "
          f"collar {a.collar} mm, edge {a.edge} mm, plate {0 if a.no_plate else a.plate_t} mm, box "
          f"{not a.no_box}; seat {seat.volume() / 1e3:.1f} cm3, plate {plate.volume() / 1e3:.1f}")
    ok = r["info"] == 0
    near = ((r["cen"] > fe.LO + 10.0) & (r["cen"] < fe.HI - 10.0)).all(1)   # not the held cut
    near &= (np.abs((r["cen"] - org) @ ey) < 45) & (np.abs((r["cen"] - org) @ ez + 9) < 60)
    for name, sel in (("collar", r["seat"]), ("backing plate", r["ring"]),
                      ("hull and gear box nearby", ~r["seat"] & ~r["ring"] & near)):
        if not sel.any():
            continue
        p, i = np.percentile(r["vm"][sel], 99.5), np.argmax(np.where(sel, r["vm"], 0))
        ok &= agj.TAB_ALLOW / p >= 4.0
        print(f"  {name:26s} 99.5% {p:5.1f} MPa (FOS {agj.TAB_ALLOW / p:4.1f}), "
              f"peak {r['vm'][i]:5.1f} at {np.round(r['cen'][i], 0)}")
    print(f"  largest movement {np.abs(r['disp']).max():.2f} mm at E {fe.E_MOD:.0f} (ASSUMED)")
    print("RESULT:", "PASS" if ok else "FAIL")
    return 0 if ok else 2


if __name__ == "__main__":
    sys.exit(main())
