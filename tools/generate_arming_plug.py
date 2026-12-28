#!/usr/bin/env python3
"""generate_arming_plug.py -- roof arming plug and socket above the head packs (hull frame, mm).

Owner, 2026-12-27: a pull-out plug in the head roof above the packs breaks both pack positives. Its
top is a small panel flush with the canonical roof.  Pull it before the roof hatch or belly panel
is opened.  Moved forward and re-laid as one row on 2026-12-27 (Brief H5, X1): the pack hatch starts
right behind it, and its aft wall is the sill under the hatch's forward edge.

Contacts:  Amphenol RADSOK 5.7 mm, 120 A [REF-CONN-RADSOK-001]: knurled busbar socket 10-737503-001
           and solder pin 10-737585-178 (mating length 17.8 mm, from the part number suffix).  The
           sheet gives no sleeve, flange or solder-tail size: those are ASSUMED below and REQUIRE
           VERIFICATION from the maker's drawing before anything is cut.
Layout:    four contacts across the aircraft: bus, pack, pack, bus.  Each bridge joins one pack to
           its bus lead, so a plug turned end for end joins the same leads.  Pack leads leave aft,
           under the hatch; bus leads leave forward.  The socket holds only
           positives, below an insulating deck.
NOT sized: retention, seal, pre-charge for the speed controllers' capacitors, lead crimps.

Usage:   python3 tools/generate_arming_plug.py [--check]    (about 20 s; exit 1 on a FAIL)
Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP
AI note: Written by Claude Opus 5.6 (Anthropic) under the author's direction, 2026-12-27.
         ENGINEERING REVIEW REQUIRED.
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""
from __future__ import annotations

import argparse
import os
import sys

import numpy as np
import trimesh

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import winch_packaging_fit as wp  # noqa: E402

OUT = os.path.join(os.path.dirname(HERE), "airframe", "stls", "fuselage")
YC = 163.0                      # plug center station
PX = (-21.0, -7.0, 7.0, 21.0)   # contacts across the aircraft: bus, pack, pack, bus
HX, HY = 28.0, 5.0              # half size of the roof panel
CLR = 0.3                       # plug to socket, per side
WALL = 1.6
Z_BRIDGE = 239.0                # underside of the copper bridges = plug seat
BRIDGE = (26.0, 7.2, 3.0)
PIN_D, PIN_L = 5.7, 17.8        # [REF-CONN-RADSOK-001]
DECK = 1.5                      # insulating deck over the live socket bars
BAR = (12.0, 9.8, 2.0)          # socket bar, each contact (lead tab extra)
SLEEVE_D, SLEEVE_L = 9.5, 18.0  # ASSUMED, sleeve below the bar
TAIL_D = 4.0                    # ASSUMED, solder tail of the pin
FLOOR = 1.6
FLANGE = 6.0                    # socket flange bonded and screwed under the roof skin
TRAY_TOP = 213.9
PACK_A, RATED_A = 75.0, 120.0   # hover current per pack (ledger); contact rating
RHO_P, RHO_CU, IN = 1.08e-3, 8.96e-3, 25.4


def box(x0, x1, y0, y1, z0, z1):
    return trimesh.creation.box(bounds=[[x0, y0, z0], [x1, y1, z1]])


def cyl(x, y, z0, z1, d):
    c = trimesh.creation.cylinder(radius=d / 2, height=z1 - z0, sections=48)
    c.apply_translation([x, y, (z0 + z1) / 2])
    return c


def union(p):
    return trimesh.boolean.union(p, engine="manifold")


def cut(a, p):
    return trimesh.boolean.difference([a, *p], engine="manifold")


def roof(hull, x, y):
    """Outer and inner Z of the roof skin at (x, y)."""
    t = hull.triangles
    a, b, c = t[:, 0], t[:, 1], t[:, 2]
    d = (b[:, 1] - c[:, 1]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 1] - c[:, 1])
    ok = np.abs(d) > 1e-12
    a, b, c, d = a[ok], b[ok], c[ok], d[ok]
    u = ((b[:, 1] - c[:, 1]) * (x - c[:, 0]) + (c[:, 0] - b[:, 0]) * (y - c[:, 1])) / d
    v = ((c[:, 1] - a[:, 1]) * (x - c[:, 0]) + (a[:, 0] - c[:, 0]) * (y - c[:, 1])) / d
    w = 1.0 - u - v
    hit = (u >= 0) & (v >= 0) & (w >= 0)
    z = np.sort((u * a[:, 2] + v * b[:, 2] + w * c[:, 2])[hit])
    inner = z[z < z[-1] - 1.0]
    return float(z[-1]), float(inner[-1])


def under_roof(hull, hx, hy, z0, drop, step=1.0):
    """Solid from z0 up to the outer roof skin less `drop` over the plug footprint."""
    xs = np.linspace(-hx, hx, int(round(2 * hx / step)) + 1)
    ys = np.linspace(YC - hy, YC + hy, int(round(2 * hy / step)) + 1)
    top = np.array([[roof(hull, x + 0.0013, y + 0.0017)[0] - drop for y in ys] for x in xs])
    nx, ny = len(xs), len(ys)
    gx, gy = np.meshgrid(xs, ys, indexing="ij")
    v = np.vstack([np.c_[gx.ravel(), gy.ravel(), top.ravel()],
                   np.c_[gx.ravel(), gy.ravel(), np.full(nx * ny, z0)]])
    f = []
    n = nx * ny
    for i in range(nx - 1):
        for j in range(ny - 1):
            p, q, r, s = i * ny + j, (i + 1) * ny + j, (i + 1) * ny + j + 1, i * ny + j + 1
            f += [[p, q, r], [p, r, s], [p + n, r + n, q + n], [p + n, s + n, r + n]]
    rim = ([i * ny for i in range(nx)] + [(nx - 1) * ny + j for j in range(1, ny)]
           + [i * ny + ny - 1 for i in range(nx - 2, -1, -1)] + [j for j in range(ny - 2, 0, -1)])
    for p, q in zip(rim, rim[1:] + rim[:1]):
        f += [[p, p + n, q + n], [p, q + n, q]]
    m = trimesh.Trimesh(v, f, process=True)
    m.fix_normals()
    return m


def build(hull):
    pins = [(x, YC) for x in PX]
    mid = (PX[2] + PX[3]) / 2                       # center of the port bridge
    ix, iy = HX - CLR, HY - CLR
    cap = under_roof(hull, ix, iy, Z_BRIDGE, 0.0)
    hollow = trimesh.boolean.intersection(
        [under_roof(hull, ix, iy, Z_BRIDGE + BRIDGE[2] + WALL, WALL),
         box(-ix + WALL, ix - WALL, YC - iy + WALL, YC + iy - WALL, 230.0, 280.0)],
        engine="manifold")
    cap = cut(cap, [hollow]
              + [box(s * mid - BRIDGE[0] / 2 - 0.1, s * mid + BRIDGE[0] / 2 + 0.1,
                     YC - BRIDGE[1] / 2 - 0.1, YC + BRIDGE[1] / 2 + 0.1,
                     Z_BRIDGE - 1.0, Z_BRIDGE + BRIDGE[2]) for s in (-1, 1)]
              + [cyl(x, y, Z_BRIDGE, Z_BRIDGE + BRIDGE[2] + WALL + 1.0, TAIL_D + 1.0)
                 for x, y in pins])
    bridge = cut(box(mid - BRIDGE[0] / 2, mid + BRIDGE[0] / 2, YC - BRIDGE[1] / 2,
                     YC + BRIDGE[1] / 2, Z_BRIDGE, Z_BRIDGE + BRIDGE[2]),
                 [cyl(x, YC, 230.0, 250.0, TAIL_D) for x in PX[2:]])
    # Socket: tub under the roof, deck on top, one pocket per contact, lead slots fore and aft
    z_bar = Z_BRIDGE - DECK - BAR[2]
    z_floor = z_bar - SLEEVE_L - FLOOR
    ox, oy = HX + WALL, HY + WALL
    well = box(-HX, HX, YC - HY, YC + HY, Z_BRIDGE, 280.0)
    tub = trimesh.boolean.intersection(
        [box(-ox, ox, YC - oy, YC + oy, z_floor, 280.0),
         under_roof(hull, ox, oy, 200.0, 2.2)], engine="manifold")
    flange = cut(under_roof(hull, ox + FLANGE, oy + FLANGE, 200.0, 2.2),
                 [under_roof(hull, ox + FLANGE + 1.0, oy + FLANGE + 1.0, 190.0, 2.2 + 2.0),
                  box(-60, 60, YC + oy, YC + 60, 150, 300)])      # no flange aft: hatch opening
    pockets = []
    for x, y in pins:
        s = 1.0 if abs(x) < 10.0 else -1.0
        y0, y1 = sorted((y - s * BAR[1] / 2, YC + s * (oy + 1.0)))
        pockets += [box(x - BAR[0] / 2 - 0.2, x + BAR[0] / 2 + 0.2, y0 - 0.2, y1,
                        z_floor + FLOOR, z_bar + BAR[2]),
                    cyl(x, y, z_bar, Z_BRIDGE + 1.0, PIN_D + 1.0)]
    tub = cut(union([tub, flange]), [well, *pockets])
    bars = [cut(box(x - BAR[0] / 2, x + BAR[0] / 2, y - BAR[1] / 2, y + BAR[1] / 2,
                    z_bar, z_bar + BAR[2]), [cyl(x, y, 200.0, 250.0, SLEEVE_D)]) for x, y in pins]
    con = [union([cyl(x, y, z_bar - SLEEVE_L, z_bar + BAR[2], SLEEVE_D)]) for x, y in pins]
    pin = [cyl(x, y, Z_BRIDGE - PIN_L, Z_BRIDGE, PIN_D) for x, y in pins]
    mirror = bridge.copy()
    mirror.apply_translation([-2 * mid, 0, 0])
    return {"arming_plug_cap": cap, "arming_plug_socket": tub}, [bridge, mirror], bars, con, pin, \
        z_floor


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="do not write the STLs")
    args = ap.parse_args()
    hull = wp.load_hull()
    keep = ((np.abs(hull.triangles[:, :, 0]).min(1) < 40.0)
            & (hull.triangles[:, :, 1].max(1) > YC - 32.0)
            & (hull.triangles[:, :, 1].min(1) < YC + 32.0)
            & (hull.triangles[:, :, 2].max(1) > 200.0))
    skin = hull.submesh([np.where(keep)[0]], append=True)
    parts, bridges, bars, con, pin, z_floor = build(skin)
    # seat the socket flange on the real inner skin, which is thicker than 2.2 mm in places
    trimmed = cut(parts["arming_plug_socket"], [hull])
    parts["arming_plug_socket"] = max(trimmed.split(), key=lambda m: m.volume)
    ok = True

    def line(good: bool, text: str) -> None:
        nonlocal ok
        ok &= bool(good)
        print(f"{'PASS' if good else 'FAIL'}  {text}")

    for n, m in parts.items():
        line(m.is_volume and m.body_count == 1, f"{n}: one closed body, {m.volume * RHO_P:.1f} g")
        if not args.check:
            m.export(os.path.join(OUT, n + ".stl"))
    gap = z_floor - TRAY_TOP
    line(gap >= 1.0, f"socket floor to battery tray: {gap:.1f} mm ({gap / IN:.2f} in)")
    for n, m in parts.items():
        others = bridges + bars + con + pin
        v = sum(trimesh.boolean.intersection([m, o], engine="manifold").volume for o in others)
        line(v < 1.0, f"{n} clear of the copper parts: {v:.1f} mm3")
    v = trimesh.boolean.intersection(list(parts.values()), engine="manifold").volume
    line(v < 0.5, f"plug clear of the socket: {v:.1f} mm3")
    body = trimesh.boolean.intersection([parts["arming_plug_socket"], hull], engine="manifold")
    line(body.volume < 1.0, f"socket under the roof skin: {body.volume:.0f} mm3 shared")
    line(RATED_A >= 1.5 * PACK_A, f"contact {RATED_A:.0f} A against {PACK_A:.0f} A per pack in "
                                  f"hover: {RATED_A / PACK_A:.1f} x [REF-CONN-RADSOK-001]")
    dens = PACK_A / ((BRIDGE[1] - TAIL_D) * BRIDGE[2])         # beside a pin, the narrowest place
    cu = sum(m.volume for m in bridges + bars) * RHO_CU
    pl = sum(m.volume for m in parts.values()) * RHO_P
    met = (np.pi / 4) * (4 * PIN_D ** 2 * PIN_L
                         + 4 * (SLEEVE_D ** 2 - PIN_D ** 2) * (SLEEVE_L + BAR[2])) * RHO_CU
    print(f"      Bridge current density {dens:.1f} A/mm2; prints {pl:.1f} g, copper {cu:.1f} g, "
          f"contacts about {met:.0f} g (ASSUMED sizes): total {(pl + cu + met) / 28.35:.1f} oz "
          f"({pl + cu + met:.0f} g) without leads")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
