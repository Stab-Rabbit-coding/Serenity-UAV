#!/usr/bin/env python3
"""Aft landing-gear mount across the forward / middle hull joint (TILT-GEAR).

The owner moved the aft leg 0.65 in (16.5 mm) aft on 2026-12-28 so that the
tilt wheel clears it and can be reached. The aft bay bolts then fall past the
end of the forward hull (Y 434.7 mm). This tool draws the joint that carries
them, port side:

* FAIRING: the forward hull's outer line at Y FAIR_Y0 is carried straight aft
  across the crease at the joint until it meets the middle hull's shoulder, so
  the bay flange lands on one smooth face.
* TAB: a pad TAB_T thick under the bay flange, one piece with the forward hull.
  All four bay bolts stay in one print, and the joint plane carries none of
  the leg load.
* NOTCH: the middle hull is cut clear of the tab, the bay, the swept leg and
  the bolt tool paths by NOTCH_CLR.

* BAY: the aft bays, rebuilt on that face with generate_lg_bays.build_corner().
  (The generator's own main() cannot run: see LG-BAYGEN-01.) The upper aft bolt
  starts at UPPER_AFT_V, not at its nominal height, to keep the driver scallop
  in the middle hull's shoulder small.

Outputs (airframe/stls/fuselage/landing-gear/): aft_gear_joint_{tab,notch}_{port,
stbd}.stl, the two aft bays and their _print files, and the aft rows of
lg_bay_corner_params.py. The hulls take the tab and the notch at the S48 recut.

Run:  python3 tools/aft_gear_joint.py [--check]
Exit: 0 when every check passes, 2 otherwise.

AI attribution: written by Claude (Claude Opus 5.6, Anthropic) under the
direction of Stab-Rabbit-coding.
License: MIT (SPDX-License-Identifier: MIT) -- see tools/LICENSE.
"""

from __future__ import annotations

import argparse
import os
import sys

import numpy as np
import trimesh
from manifold3d import Manifold, OpType

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
for _p in (HERE, os.path.join(REPO, "airframe", "blender-scripts")):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import gear_box_hull_merge as gbm  # noqa: E402
import generate_lg_bays as glb  # noqa: E402
import landing_gear_bay_function as lgbf  # noqa: E402
import merge_cargo_interior as mci  # noqa: E402

LABEL = "aft-port"
SPLICE = os.path.join(REPO, "airframe", "stls", "fuselage", "cargo_middle_splice_collar.stl")
FAIR_Y0, FAIR_Y1 = 431.0, 452.0   # mm: section carried aft, and how far
FWD_END_Y = 434.7                 # mm: end of the forward hull [measured on the mesh]
TAB_T = 11.0                      # mm (0.43 in) under the flange (aft_gear_joint_fe.py)
TAB_ROOT_Y = 418.0                # mm: the tab laps this far forward on the hull
TAB_END_Y = 447.0                 # mm: ends short of the shoulder
TAB_EDGE = 4.0                    # mm: tab stands this far outside the flange
NOTCH_CLR = 0.5                   # mm: tab or bay to middle hull
BOLT_PULL, BOLT_SHEAR = 675.0, 287.0  # N per bolt at 1,148 N per leg (4 ft drop)
TAB_ALLOW = 80.0                  # MPa in-plane, PA12-CF [REF-MAT-019]
UPPER_AFT_V = 8.5                 # mm, plate frame: start height of the upper aft bolt
COLLAR_CLR = 0.3                  # mm: tab and bay to the splice collar
BRACKET_CLR = 1.0                 # mm: tab to the tilt bracket
WHEEL_GAP = 3.0                   # mm: running gap to the tilt wheel
DRIVER_D = 8.0                    # mm: straight driver
OUT = os.path.join(REPO, "airframe", "stls", "fuselage", "landing-gear")


def tri(m: Manifold) -> trimesh.Trimesh:
    """Manifold to trimesh."""
    g = m.to_mesh()
    return trimesh.Trimesh(np.asarray(g.vert_properties)[:, :3],
                           np.asarray(g.tri_verts), process=False)


def slab(y0: float, y1: float) -> Manifold:
    """Port half-space block between two hull stations."""
    return Manifold.cube([200.0, y1 - y0, 400.0]).translate([0.0, y0, -50.0])


def middle_outer() -> Manifold:
    """Middle hull's closed outer skin, hull frame."""
    return gbm.placed("middle_shell24_2mm_repaired__outer.stl", "Middle_Shell")


def middle_wall() -> Manifold:
    """Middle hull's 2 mm shell, hull frame."""
    return middle_outer() - gbm.placed(
        "middle_shell24_2mm_repaired__inner.stl", "Middle_Shell")


def fairing(env_fwd: Manifold) -> Manifold:
    """The forward hull's section at FAIR_Y0, carried straight aft."""
    sec = (env_fwd ^ slab(FAIR_Y0 - 1.0, FAIR_Y0 + 1.0)).rotate([90.0, 0.0, 0.0])
    # rotate +90 about X: (x, y, z) -> (x, -z, y); the slice height is hull Y
    cs = sec.slice(FAIR_Y0)
    ext = Manifold.extrude(cs, FAIR_Y1 - FAIR_Y0)
    return ext.translate([0.0, 0.0, FAIR_Y0]).rotate([-90.0, 0.0, 0.0])


def shoulder(env_fwd: Manifold, fair: Manifold, mid: Manifold) -> Manifold:
    """The part of the middle hull that stands outboard of the faired face."""
    return (mid - fair - env_fwd) ^ slab(FAIR_Y0, 480.0) ^ \
        Manifold.cube([120.0, 100.0, 120.0]).translate([40.0, 420.0, 80.0])


def envelope(env_fwd: Manifold) -> Manifold:
    """Skin the aft bay seats on: forward hull plus the fairing."""
    return env_fwd + fairing(env_fwd)


def tab(env: Manifold, full: bool = False) -> Manifold:
    """Pad under the bay flange, aft end free, root lapped on the hull.

    full: the whole seat pad, forward part included.
    """
    org, ex, ey, ez = mci.lg_bay_frame(LABEL)
    t0 = mci.BAY_PLATE_T
    pad = mci.lg_skin_layer(env, org, ex, ey, ez,
                            mci.BAY_PLATE_WB + 2 * TAB_EDGE, mci.BAY_PLATE_W + 2 * TAB_EDGE,
                            mci.BAY_PLATE_ZB0 - TAB_EDGE,
                            mci.BAY_PLATE_ZB0 + mci.BAY_PLATE_L + TAB_EDGE, 0.0, t0 + TAB_T)
    # flange rebate and the opening for the bay liner
    rebate = mci.lg_skin_layer(env, org, ex, ey, ez,
                               mci.BAY_PLATE_WB + 2 * mci.LG_FIT_CLR,
                               mci.BAY_PLATE_W + 2 * mci.LG_FIT_CLR,
                               mci.BAY_PLATE_ZB0 - mci.LG_FIT_CLR,
                               mci.BAY_PLATE_ZB0 + mci.BAY_PLATE_L + mci.LG_FIT_CLR, -1.0, t0)
    hole = mci.lg_skin_layer(env, org, ex, ey, ez,
                             mci.BAY_APER_W_BOT + 2 * mci.LG_FIT_CLR,
                             mci.BAY_APER_W_TOP + 2 * mci.LG_FIT_CLR,
                             mci.BAY_APER_ZB0 - 30.0,
                             mci.BAY_APER_ZB0 + mci.BAY_APER_L + mci.LG_FIT_CLR,
                             -1.0, t0 + TAB_T + 30.0)
    return (pad - rebate - hole) ^ slab(300.0 if full else TAB_ROOT_Y, TAB_END_Y)


def backing_ring(env: Manifold, t: float) -> Manifold:
    """Metal ring t thick against the pad's inboard face, all four bolts in it."""
    org, ex, ey, ez = mci.lg_bay_frame(LABEL)
    d0 = mci.BAY_PLATE_T + TAB_T
    ring = mci.lg_skin_layer(env, org, ex, ey, ez, mci.BAY_PLATE_WB, mci.BAY_PLATE_W,
                             mci.BAY_PLATE_ZB0, mci.BAY_PLATE_ZB0 + mci.BAY_PLATE_L, d0, d0 + t)
    hole = mci.lg_skin_layer(env, org, ex, ey, ez, mci.BAY_APER_W_BOT + 2 * mci.LG_FIT_CLR,
                             mci.BAY_APER_W_TOP + 2 * mci.LG_FIT_CLR, mci.BAY_APER_ZB0 - 30.0,
                             mci.BAY_APER_ZB0 + mci.BAY_APER_L + mci.LG_FIT_CLR, -1.0, d0 + 30.0)
    return ring - hole


def tool_paths(bolts: list[tuple[float, float]], d: float) -> Manifold:
    """Straight cylinders on the bolt axes, 100 mm outboard of the skin."""
    org, ex, ey, ez = mci.lg_bay_frame(LABEL)
    return Manifold.batch_boolean(
        [mci.to_man(mci.axis_cylinder(org + ey * u + ez * v, ex, -5.0, 100.0, d / 2.0))
         for u, v in bolts], OpType.Add)


def grow(m: Manifold, d: float) -> Manifold:
    """7-point dilation (centre and +/- each axis)."""
    return Manifold.batch_boolean(
        [m] + [m.translate([s * d if a == i else 0.0 for i in range(3)])
               for a in range(3) for s in (-1, 1)], OpType.Add)


def neighbors() -> Manifold:
    """Splice collar and tilt bracket, grown by their gaps: cut from the tab."""
    bracket = os.path.join(REPO, "airframe", "stls", "fuselage", "cargo",
                           "tilt_actuator_bracket_port.stl")
    return grow(mci.to_man(trimesh.load(SPLICE)), COLLAR_CLR) + \
        grow(mci.to_man(trimesh.load(bracket)), BRACKET_CLR)


def forward_envelope() -> Manifold:
    """Forward hull's closed outer skin, hull frame, port half aft of Y 330 mm."""
    src = trimesh.load(mci.BLENDER_SRC, process=False)
    src.merge_vertices()
    return mci.to_man(mci.extract_envelope(mci.bake(src))) ^ slab(330.0, 480.0)


def build_bay(env: Manifold) -> dict:
    """The port aft bay on the faired skin, clear of the wing and tilt bracket."""
    stl = os.path.join(REPO, "airframe", "stls")
    keep = glb.dilate(Manifold.batch_boolean(
        [mci.to_man(trimesh.load(os.path.join(stl, p))) for p in (
            os.path.join("wings", "wing_port_s1223_revo.stl"),
            os.path.join("fuselage", "cargo", "tilt_actuator_bracket_port.stl"))],
        OpType.Add), glb.STATIC_GAP)
    nominal = mci.lg_nominal_bolts()
    u_aft = glb.aper_half(UPPER_AFT_V) + mci.BAY_FLANGE / 2.0
    start = [(u_aft, UPPER_AFT_V) if u > 0 and v > 0 else (u, v) for u, v in nominal]
    saved = mci.lg_nominal_bolts
    mci.lg_nominal_bolts = lambda: start
    try:
        return glb.build_corner(LABEL, lgbf.parse_corners(lgbf.SCAD)[LABEL], env, keep,
                                Manifold(), None)
    finally:
        mci.lg_nominal_bolts = saved


def write_pair(m: trimesh.Trimesh, port: str, stbd: str, flip: int) -> None:
    """Write a port part and its mirror (flip: axis 0 hull frame, 1 print frame)."""
    m.export(os.path.join(OUT, port))
    t = np.eye(4)
    t[flip, flip] = -1.0
    s = m.copy().apply_transform(t)
    if s.volume < 0:
        s.invert()
    for part, name in ((m, port), (s, stbd)):
        if not glb.mesh_passes_stl_gate(part):
            raise RuntimeError(f"{name}: not watertight")
    s.export(os.path.join(OUT, stbd))


def main() -> int:
    """Draw the tab and the notch and check them against their neighbors."""
    ap = argparse.ArgumentParser(description=__doc__.split("\n", maxsplit=1)[0])
    ap.add_argument("--check", action="store_true", help="write nothing")
    a = ap.parse_args()
    env_f = forward_envelope()
    env = envelope(env_f)
    built = build_bay(env)
    bolts, bay = built["bolts"], built["bay"]
    org, ex, ey, ez = mci.lg_bay_frame(LABEL)
    corner = lgbf.parse_corners(lgbf.SCAD)[LABEL]
    leg = lgbf.swept_leg(lgbf.render(lgbf.SCAD, "aft", "leg (thigh+shin+foot)",
                                     lgbf.FEATURES["leg (thigh+shin+foot)"][0]),
                         lgbf.corner_tf(corner))
    bores = Manifold.batch_boolean(
        [mci.to_man(mci.axis_cylinder(org + ey * u + ez * v, ex, -40.0, 40.0,
                                      mci.LG_M3_D / 2.0)) for u, v in bolts], OpType.Add)
    pad = tab(env) - bores
    trim = neighbors()
    pad, bay = pad - trim, bay - trim
    bodies = sorted(pad.decompose(), key=lambda m: -m.volume())
    pad = Manifold.batch_boolean([b for b in bodies if b.volume() > 20.0], OpType.Add)
    wall = middle_wall()
    paths = tool_paths(bolts, DRIVER_D)
    cutter = grow(Manifold.batch_boolean([pad, bay], OpType.Add), NOTCH_CLR) + \
        grow(leg, 1.0) + paths
    notch = cutter ^ (middle_outer() ^ slab(430.0, 480.0))
    after = wall - cutter
    fl = os.path.join(REPO, "airframe", "stls", "fuselage")
    near = {"splice collar": os.path.join(fl, "cargo_middle_splice_collar.stl"),
            "tilt bracket": os.path.join(fl, "cargo", "tilt_actuator_bracket_port.stl"),
            "tilt wheel": os.path.join(fl, "cargo", "tilt_actuator_wheel.stl"),
            "wing": os.path.join(REPO, "airframe", "stls", "wings",
                                 "wing_port_s1223_revo.stl")}
    rows = [("tab x bay", pad ^ bay), ("tab x swept leg", pad ^ leg),
            ("bay x swept leg", bay ^ leg), ("middle hull x tab", after ^ pad),
            ("middle hull x bay", after ^ bay), ("middle hull x leg", after ^ leg),
            ("middle hull x driver", after ^ paths)]
    for name, path in near.items():
        if os.path.exists(path):
            other = mci.to_man(trimesh.load(path))
            if name == "tilt wheel":
                other = grow(other, WHEEL_GAP)
                name = "wheel + running gap"
            rows += [(f"{name} x tab", other ^ pad), (f"{name} x bay", other ^ bay)]
        else:
            print(f"  not found: {os.path.relpath(path, REPO)}")
    bad = False
    for name, m in rows:
        v = m.volume()
        bad |= v > 1.0
        print(f"  {'OK  ' if v <= 1.0 else 'FAIL'} {name:26s} {v:9.1f} mm3")
    for u, v in bolts:
        p = org + ey * u + ez * v
        ring = mci.to_man(mci.axis_cylinder(p, ex, -30.0, 20.0, 4.2)) ^ pad
        print(f"  bolt u {u:+6.1f} v {v:+6.1f}: hull Y {p[1]:.1f}, Z {p[2]:.1f}, "
              f"pad under the washer {ring.volume():.0f} mm3")
    nb = [round(b.volume()) for b in notch.decompose()]
    print(f"  tab {pad.volume() / 1e3:.2f} cm3, bodies {len(pad.decompose())}; past the "
          f"joint {(pad ^ slab(FWD_END_Y, 480.0)).volume() / 1e3:.2f} cm3")
    print(f"  middle hull wall removed {(wall ^ cutter).volume() / 1e3:.2f} cm3; "
          f"loose pieces {[round(b.volume()) for b in after.decompose()][1:6]}; notch {nb[:5]}")
    grp = built["bolt_group"]
    print(f"  bay bodies {built['bodies']}, {bay.volume() / 1e3:.2f} cm3; bolt group {grp}")
    bad |= built["bodies"] != 1 or grp["fos_bearing"] < 4.0 or len(pad.decompose()) != 1
    if not a.check and not bad:
        for part, name in ((pad, "tab"), (notch, "notch")):
            write_pair(tri(part), f"aft_gear_joint_{name}_port.stl",
                       f"aft_gear_joint_{name}_stbd.stl", 0)
        base = "lg_r6_3_0in_bay_aft-"
        write_pair(tri(bay), base + "port.stl", base + "stbd.stl", 0)
        loc = tri(bay).apply_transform(np.linalg.inv(built["tf"]))
        write_pair(loc, base + "port_print.stl", base + "stbd_print.stl", 1)
        glb.write_params([{"label": lab, "bolts": [(float(u), float(v)) for u, v in bolts]}
                          for lab in ("aft-port", "aft-stbd")])
    print("RESULT:", "FAIL" if bad else "PASS")
    return 2 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
