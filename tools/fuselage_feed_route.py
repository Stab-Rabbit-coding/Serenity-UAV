#!/usr/bin/env python3
"""fuselage_feed_route.py -- 10 AWG nacelle feeds and nav-light leads inside the hull (mm).

WBS FEED-10AWG-FUSE and NAV-LEAD-FUSE (Theme H, S9).  Port side is drawn; starboard is its mirror.

Feeds:     four 10 AWG wires, OD 0.207 in (5.30 mm) [REF-PWR-016], two over two, leave the spar
           bore at its mouth, jog forward past the tilt wheel, pass a notch in the bracket web
           (one cable tie holds them there) and rise to 0.2 in under the Flight Engineer module.
Nav lead:  3-core, OD 2.2 mm maximum, in the valley on top of the feeds, then over them and aft
           beside the power module to the aft node on the same side.  ASSUMED: no board is named
           yet for the nav lights (Theme A).
Encoder:   lead from the wing tip angle sensor, taken as the full 0.26 in (6.5 mm) wing conduit,
           each cable in it 0.16 in (4 mm) at most (ASSUMED, none chosen).  Its bore stops blind in
           the wing root boss; the lead turns down through a slot to a tie below the boss (BHD-04).
           The board it goes to has no place in the hull yet (avionics/WBS.md, gateway rows).
Bend:      radius at least 3 x OD on each wire's centreline [REF-NASA-001 Table 7-1].
Mouth:     |X| 62.8 = wing root skin 81.3 less the 18.5 socket (WBS NAC-64-SPAR-LEN, not confirmed).
NOT done:  lugs at the module (NAC-64-FUSE-COORD), the twist inside the spar, wire flexing tests.

Usage:   python3 tools/fuselage_feed_route.py        (about 30 s; exit 1 on a FAIL)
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
sys.path.insert(0, os.path.join(HERE, os.pardir, "airframe", "blender-scripts"))
import cargo_bay_mounts_check as cb  # noqa: E402
import merge_cargo_interior as mci  # noqa: E402
import winch_packaging_fit as wp  # noqa: E402

FEED_OD, NAV_OD = 5.30, 2.2
FEED_G_M = 69.5                    # REF-PWR-016; the nav lead has no maker's mass
MOUTH = (62.8, 339.4, 146.85)      # spar axis at the socket's inboard end
JOG_Y, JOG_R = 4.4, 18.6           # forward jog, and the bundle radius that keeps 3 x OD inside
RISE = 6.0                         # upper wires end 0.2 in (5 mm) under the module (Z 163)
IN = 25.4
ENC_OD, ENC_CABLE_OD, ENC_R = 6.5, 4.0, 12.5
ENC_TIE_Z = 125.0                  # the lead is tied here, under the root boss
GAP = 1.0                          # least clearance to anything, per wire


def s_bend(p, d, n, h, r):
    """Points of an S-bend: from p along d, offset h along n, two equal arcs of radius r."""
    a = np.arccos(1.0 - h / (2.0 * r))
    t = np.linspace(0.0, a, 24)
    first = [p + d * r * np.sin(u) + n * r * (1 - np.cos(u)) for u in t]
    end = p + d * 2 * r * np.sin(a) + n * h
    second = [end - d * r * np.sin(u) - n * r * (1 - np.cos(u)) for u in t[::-1]]
    return first + second[1:]


def resample(pts, step=0.5):
    p = np.asarray(pts, float)
    keep = np.r_[True, np.linalg.norm(np.diff(p, axis=0), axis=1) > 1e-9]
    p = p[keep]
    s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    q = np.linspace(0.0, s[-1], int(s[-1] / step) + 1)
    return np.c_[[np.interp(q, s, p[:, k]) for k in range(3)]].T, float(s[-1])


def round_corners(pts, r):
    """Polyline with each corner replaced by an arc of radius r."""
    p = [np.asarray(q, float) for q in pts]
    out = [p[0]]
    for a, b, c in zip(p, p[1:], p[2:]):
        u, v = (a - b) / np.linalg.norm(a - b), (c - b) / np.linalg.norm(c - b)
        half = np.arccos(np.clip(u @ v, -1, 1)) / 2
        cut = r / np.tan(half)
        mid = b + (u + v) / np.linalg.norm(u + v) * r / np.sin(half)
        e0, e1 = b + u * cut - mid, b + v * cut - mid
        ang = np.arccos(np.clip(e0 @ e1 / r ** 2, -1, 1))
        out += [mid + (np.sin((1 - t) * ang) * e0 + np.sin(t * ang) * e1) / np.sin(ang)
                for t in np.linspace(0, 1, 24)]
    return out + [p[-1]]


def min_radius(p):
    """Least bend radius, from the circle through points 2 mm apart."""
    a, b, c = p[:-8:1], p[4:-4], p[8:]
    ab, bc, ca = (np.linalg.norm(x, axis=1) for x in (b - a, c - b, a - c))
    area = np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2
    with np.errstate(divide="ignore"):
        return float(np.min(ab * bc * ca / (4 * area)))


def offset(pts, side, up):
    """The path moved bodily: side mm aft and up mm dorsal, both square to the wire."""
    p = np.asarray(pts, float)
    t = np.gradient(p, axis=0)
    t /= np.linalg.norm(t, axis=1)[:, None]
    aft = np.cross(t, [0.0, 0.0, 1.0])
    aft /= np.linalg.norm(aft, axis=1)[:, None]
    return p + side * aft + up * np.cross(aft, t)


def feeds():
    p0 = np.array(MOUTH)
    d, fwd, up = np.array([-1.0, 0, 0]), np.array([0, -1.0, 0]), np.array([0, 0, 1.0])
    pts = s_bend(p0, d, fwd, JOG_Y, JOG_R)
    pts += s_bend(pts[-1] + d * 1.0, d, up, RISE, JOG_R)
    h = FEED_OD / 2
    return {f"feed {i + 1}": resample(offset(pts, sy * h, sz * h))
            for i, (sy, sz) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1)))}, pts


def nav(pts):
    """In the valley of the upper pair past the bracket, then up over them and aft."""
    path = list(offset(pts, 0.0, FEED_OD + 0.05)[:47])
    y, z = path[-1][1], path[-1][2]
    return resample(path[:-1] + round_corners(
        [path[-1], [41.5, y, z], [32.5, y, 158.8], [32.5, 366.0, 160.0], [20.4, 380.0, 161.0]],
        6.7))


def encoder():
    """Along the wing conduit, a quarter turn down inside the slot, then to the tie."""
    x, y, z = mci.WING_ENC_INB_PORT + ENC_OD / 2 + 0.25, mci.WING_ENC_Y, mci.WING_ENC_Z
    return resample(round_corners([[mci.PORT_OUTB, y, z], [x, y, z], [x, y, ENC_TIE_Z]], ENC_R))


def main() -> int:
    ok = True

    def line(good: bool, text: str) -> None:
        nonlocal ok
        ok &= bool(good)
        print(f"{'PASS' if good else 'FAIL'}  {text}")

    wires, centre = feeds()
    wires["nav lead"] = nav(centre)
    hull = wp.load_hull()
    t = hull.triangles
    near = ((t[:, :, 0].max(1) > 10) & (t[:, :, 0].min(1) < 75) & (t[:, :, 1].max(1) > 310)
            & (t[:, :, 1].min(1) < 390) & (t[:, :, 2].max(1) > 130) & (t[:, :, 2].min(1) < 175))
    solid: dict = {"hull": hull.submesh([np.where(near)[0]], append=True)}
    for n in (*cb.TILT, cb.NODE[0], *cb.NODE[1:]):
        if not n.endswith("stbd"):
            m = trimesh.load_mesh(os.path.join(cb.STL, n + ".stl"))
            solid[n] = cb.port(m) if n in cb.NODE else m
    for k, v in cb.PLACED.items():
        solid[k] = cb.block(v)
    for n in ("lg_r6_3_0in_hull_legs", "lg_r6_3_0in_bay_fore-port", "lg_r6_3_0in_bay_aft-port",
              "lg_a1b_housing_fore-port"):
        solid[n] = trimesh.load_mesh(os.path.join(cb.STL, os.pardir, "landing-gear", n + ".stl"))
    motor = trimesh.creation.cylinder(radius=10.0, height=47.0)
    motor.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0]))
    motor.apply_translation([44.6, 334.0, 182.09])
    solid["tilt gearmotor"] = motor
    total = 0.0
    for name, (p, length) in wires.items():
        od = NAV_OD if name.startswith("nav") else FEED_OD
        r = min_radius(p)
        line(r >= 3 * od - 0.05, f"{name}: bend radius {r:.1f} mm ({r / IN:.2f} in), least allowed "
                                 f"{3 * od:.1f}; length {length:.0f} mm ({length / IN:.2f} in)")
        total += length if name.startswith("feed") else 0.0
        body = p[int(6.0 / 0.5):]        # the first 6 mm are still leaving the bore
        worst = (99.0, "")
        for k, m in solid.items():
            d = trimesh.proximity.closest_point(m, body)[1].min() - od / 2
            if m.is_volume and m.contains(body).any():
                d = -d - od
            worst = min(worst, (float(d), k))
        line(worst[0] >= GAP or (name.startswith("nav") and worst[0] >= 0.0),
             f"{name}: nearest {worst[1]} at {worst[0]:.1f} mm ({worst[0] / IN:.2f} in)")
    four = [p for n, (p, _) in wires.items() if n != "nav lead"]
    apart = min(float(np.linalg.norm(a[:, None] - b[None], axis=2).min())
                for i, a in enumerate(four) for b in four[i + 1:]) - FEED_OD
    line(apart >= -0.05, f"feeds against each other: least gap {apart:.2f} mm (0 = touching)")
    lead = wires["nav lead"][0]
    gap = min(float(np.linalg.norm(lead[:, None] - p[None], axis=2).min())
              for p in four) - (FEED_OD + NAV_OD) / 2
    line(gap >= -0.05, f"nav lead against the feeds: least gap {gap:.2f} mm (0 = lying on them)")
    enc, length = encoder()
    r = min_radius(enc)
    line(r >= 3 * ENC_CABLE_OD - 0.05,
         f"encoder lead: bend radius {r:.1f} mm ({r / IN:.2f} in), least allowed "
         f"{3 * ENC_CABLE_OD:.1f}; skin to tie {length:.0f} mm ({length / IN:.2f} in)")
    # The published hull still has the old through bore: cut it with the new slot (S48 recut).
    solid["hull"] = trimesh.boolean.difference(
        [wp.load_hull(), mci.encoder_slot(mci.WING_ENC_INB_PORT, 1.0)], check_volume=False)
    solid["tilt wheel"] = solid.pop("tilt_actuator_wheel")
    for k in ("hull", "tilt wheel", "tilt_actuator_bracket_port", "lg_r6_3_0in_bay_fore-port"):
        inside = enc[enc[:, 0] < 80.0]
        d = float(trimesh.proximity.closest_point(solid[k], inside)[1].min()) - ENC_OD / 2
        line(d >= (0.0 if k == "hull" else GAP),
             f"encoder lead: {k} at {d:.1f} mm ({d / IN:.2f} in)")
    d = min(float(np.linalg.norm(enc[:, None] - p[None], axis=2).min()) for p in four)
    print(f"      Encoder lead to the nearest feed, center to center: {d:.0f} mm ({d / IN:.2f} in)")
    both = 2 * total
    print(f"      Eight feeds, spar mouth to module: {both / 1e3:.2f} m ({both / 304.8:.2f} ft), "
          f"{both / 1e3 * FEED_G_M:.0f} g ({both / 1e3 * FEED_G_M / 28.35:.1f} oz), "
          "no lug or slack")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
