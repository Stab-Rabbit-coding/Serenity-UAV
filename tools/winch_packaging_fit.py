#!/usr/bin/env python3
"""winch_packaging_fit.py -- does the Rev C1 cargo winch fit the one-piece forward hull?

docs/CARGO_WINCH_SPECIFICATION.md (Rev C1) defines a fixed-axle spool, a 24-tooth ratchet
ring, a pawl and catch solenoid on the starboard pedestal, and an SPT5425LV servo on the port
pedestal that drives the spool through a dog coupler.  Only two retired-design STLs exist, so
before any pedestal is drawn this tool answers the prior question: with the spec's own
dimensions, is there a place in the cargo bay where the whole stack fits inside the hull?

Method (no boolean on the 115 MB hull): slice the fused forward hull every SLICE_MM of Y, take the
wall cross-section as a polygon in the (X, Z) plane, and test each winch element's footprint at
that Y against it.  An element is a prism along X (spool, flanges, ratchet ring, coupler) or a box.
Elements are inflated by CLEARANCE_MM.  Hull frame: X +port (starboard = -X), Y +aft, Z up.

The stack, relative to the spool centre (starboard = -X), is ELEMENTS_SPEC: since 2026-12-26 the
one-clutch winch of generate_cargo_mounts.py (Brief S7-PAWL C) with the STS3032 servo.
The solenoid envelope is the provisional Adafruit 2776 (drawing UNVERIFIED).

Usage:
    python3 tools/winch_packaging_fit.py            # report at the H1-B panel station
    python3 tools/winch_packaging_fit.py --search   # + the retired roof-band search
    python3 tools/winch_packaging_fit.py --at X Y Z # test one placement (spool centre, mm)
Exit 0 = the spec stack fits at the placement tested / found; 1 = it does not.

Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP
AI note: Written by Claude (Anthropic) under the author's direction, 2026-11-07.
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""

from __future__ import annotations

import argparse
import sys
import tarfile
from pathlib import Path

import numpy as np
import trimesh
from shapely.geometry import Polygon, box as sbox
from shapely.geometry.base import BaseGeometry
from shapely.ops import unary_union

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hull_datums as hd  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
RECUT = "head_cargo_shell24_2mm_recut"
HULL_TAR = ROOT / "airframe/stls/fuselage/head_cargo_shell24_2mm_merged.stl.tar.gz"
SLICE_MM = 2.0
CLEARANCE_MM = 1.0
#: H1-B station (owner 2026-12-19): the winch sits on the belly service panel, drum on the
#: centreline at Y 356.5 with its axle 30 mm over the panel, whose outside is the canonical
#: belly, line to the fairlead under the tilt pivot.  Numbers from
#: tools/cargo_duct_layout_fit.py evaluate() (winch_boxes, WINCH_Y) on main after PR 341; not
#: imported because that run takes minutes.
HOIST_Y = 356.5
AXLE_Z = hd.WINCH_AXLE_Z
#: S7 2026-12-20 FINDING: on the centreline the mirrored servo's outboard end (X -59..-66.5,
#: Z 108-123, Y 370-386) cuts the starboard lower wall, up to 0.05 in2 (31 mm2) per slice; no
#: Y 346-362 or Z 119-131 clears it.  A 7.5 mm (0.30 in) shift to port clears the hull and every
#: other cargo-layout item, but then the line leaves the drum 7.5 mm off the fairlead plane (the
#: dog coupler also enters the centreline line guard).  Owner 2026-12-20, final: replace the servo
#: with the slimmer STS3032 (REF-SENSOR-070, 37.2 mm flange to flange, 23 x 19 mm section);
#: the stack then clears on the centreline, so the spool and the fairlead stay at X 0.
WINCH_X = 0.0
#: Servo to PORT, as the printed parts are drawn; the hook pocket is in the starboard foot.  This
#: was -1 (servo to starboard) until 2027-01-02, a leftover from the retired larger servo.  The
#: duct tool clears the port tilt drive with hand +1 too.
HAND = 1
#: Retired 2026-12-19 (H1-B): the roof reservation over the internal payload, Z 221.4.
ROOF_AXLE_Z = 221.4

# (name, kind, x0, x1, y0, y1, z0, z1)  kind "cyl" = prism along X of radius R about (y,z)=(0,0)
# Boxes use y/z extents relative to the axle; cylinders use R in the y1 slot.
ELEMENTS_SPEC = [
    ("stbd pedestal", "box", -24.0, -14.5, -14.0, 14.0, -10.0, 16.0),
    ("ratchet ring", "cyl", -14.7, -11.0, 15.0, 0, 0, 0),
    ("stbd flange", "cyl", -11.0, -7.8, 13.0, 0, 0, 0),
    ("drum", "cyl", -7.8, 7.8, 10.0, 0, 0, 0),
    ("port flange", "cyl", 7.8, 9.8, 13.0, 0, 0, 0),
    ("clutch pack", "cyl", 9.8, 19.0, 13.0, 0, 0, 0),
    ("port pedestal", "box", 19.0, 25.5, -12.0, 28.5, -10.0, 16.0),
    ("servo", "box", 25.0, 56.9, -11.46, 23.04, -6.0, 6.0),   # STS3032 on its posts
    ("keeper bar", "box", -24.0, 25.5, -3.5, 12.0, 16.0, 17.0),  # FM4 1 mm Al strap
    ("pawl and pivot", "box", -24.1, -7.0, 12.0, 34.5, -6.7, 15.6),
    ("catch solenoid", "box", -26.0, -10.0, 20.2, 51.0, -10.1, 2.6),  # plunger ends, both states
]
#: Between the winch and the panel.  Only this tool tests them: the duct tool sets the axle height
#: from the lowest box above.
SADDLE = ("solenoid saddle", "box", -26.0, -10.0, 8.0, 44.5, -26.0, -10.1)
ENCODER = ("encoder post and board", "box", 1.0, 16.0, -2.3, 11.9, -30.0, -11.8)
LOW = (SADDLE, ENCODER)
ELEMENTS = ([(n, k, -x1, -x0, a, b, c, d) for n, k, x0, x1, a, b, c, d in [*ELEMENTS_SPEC, *LOW]]
            if HAND < 0 else [*ELEMENTS_SPEC, *LOW])


def inch(mm: float) -> str:
    """Length, imperial first (AGENTS.md section 5)."""
    return f"{mm / 25.4:.2f} in ({mm:.1f} mm)"


def sq_in(mm2: float) -> str:
    return f"{mm2 / 25.4 ** 2:.2f} in2 ({mm2:.0f} mm2)"


def cu_in(mm3: float) -> str:
    return f"{mm3 / 25.4 ** 3:.3f} in3 ({mm3:,.0f} mm3)"


def load_hull(stem: str = "head_cargo_shell24_2mm_merged") -> trimesh.Trimesh:
    """A forward hull from its tarball; RECUT is the flight hull, the default is the uncut one."""
    with tarfile.open(HULL_TAR.with_name(f"{stem}.stl.tar.gz")) as tz:
        member = tz.extractfile(f"{stem}.stl")
        assert member is not None
        return trimesh.load_mesh(member, file_type="stl", force="mesh")


def wall_polygons(hull: trimesh.Trimesh, ys: np.ndarray) -> dict[float, BaseGeometry]:
    """Wall cross-section (union of polygons) in (X, Z) at each Y."""
    out: dict[float, BaseGeometry] = {}
    for y in ys:
        sec = hull.section(plane_origin=[0, float(y), 0], plane_normal=[0, 1, 0])
        if sec is None:
            continue
        p2, T = sec.to_planar()
        polys = []
        for p in p2.polygons_full:
            def xz(c):
                o = (T @ np.array([c[0], c[1], 0.0, 1.0]))[:3]
                return (o[0], o[2])
            polys.append(Polygon([xz(c) for c in p.exterior.coords],
                                 [[xz(c) for c in h.coords] for h in p.interiors]))
        out[round(float(y), 3)] = unary_union(polys)
    return out


def footprint(el, ox, oy, oz, y):
    """XZ footprint of an element at world slice `y`, or None if the slice misses it."""
    name, kind, x0, x1, a, b, c, d = el
    pad = CLEARANCE_MM
    if kind == "cyl":
        r = a + pad
        dy = y - oy
        if abs(dy) >= r:
            return None
        h = np.sqrt(r * r - dy * dy)
        return sbox(ox + x0 - pad, oz - h, ox + x1 + pad, oz + h)
    if not (oy + a - pad <= y <= oy + b + pad):
        return None
    return sbox(ox + x0 - pad, oz + c - pad, ox + x1 + pad, oz + d + pad)


def interference(walls, ox, oy, oz) -> dict[str, float]:
    """Max overlap area (mm^2) with the hull wall, per element, over all Y slices."""
    worst: dict[str, float] = {el[0]: 0.0 for el in ELEMENTS}
    for y, wp in walls.items():
        for el in ELEMENTS:
            fp = footprint(el, ox, oy, oz, y)
            if fp is not None:
                a = fp.intersection(wp).area
                if a > worst[el[0]]:
                    worst[el[0]] = a
    return worst


def others_overlap(ox: float, oy: float, oz: float) -> dict[str, float]:
    """Overlap volume (mm^3) of the winch stack with every OTHER cargo-bay item in the layout
    tool (tools/cargo_layout_fit.py), excluding the old winch/hoist reservation and the shell."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import cargo_layout_fit as clf  # noqa: PLC0415  heavy import, only for stage 2

    if not hasattr(others_overlap, "L"):
        others_overlap.L = clf.layout_t5()  # type: ignore[attr-defined]
    # The layout tool still models the retired battery cradle and the cargo battery (the pack
    # moved to the head twin tray at Rev U); counting them would charge the winch for a gap.
    skip = ("winch", "hoist", "ramp fairing", "battery", "cradle")
    hits: dict[str, float] = {}
    for name, x0, x1, y0, y1, z0, z1, kind in _solids(ox, oy, oz):
        mine = clf.to_man(clf.cyl("x", y0, z0, x0, x1, y1) if kind == "cyl"
                          else clf.box(x0, x1, y0, y1, z0, z1))
        for iname, item in others_overlap.L.items():  # type: ignore[attr-defined]
            if any(k in iname for k in skip) or item.get("skin_seat"):
                continue
            v = (mine ^ clf.to_man(item["solid"])).volume()
            if v > 1.0:
                hits[f"{name} x {iname}"] = round(float(v), 1)
    return hits


def _solids(ox, oy, oz):
    """The stack as hull-frame solids: (name, x0, x1, a, b, c, kind) for clf.cyl / clf.box."""
    out = []
    for name, kind, x0, x1, a, b, c, d in ELEMENTS:
        if kind == "cyl":
            out.append((name, ox + x0, ox + x1, oy, a, oz, 0, "cyl"))
        else:
            out.append((name, ox + x0, ox + x1, oy + a, oy + b, oz + c, oz + d, "box"))
    return out


def line_offset(ox: float) -> float:
    return abs(ox)


def report(walls, ox, oy, oz) -> bool:
    w = interference(walls, ox, oy, oz)
    bad = {k: v for k, v in w.items() if v > 0.5}
    print(f"spool centre X {ox / 25.4:+.2f}  Y {oy / 25.4:.2f}  Z {oz / 25.4:.2f} in "
          f"(X {ox:+.1f}  Y {oy:.1f}  Z {oz:.1f} mm)   hoist line offset from the "
          f"payload centre: {inch(line_offset(ox))}")
    for k, v in w.items():
        verdict = f"CLASH {sq_in(v)}" if v > 0.5 else f"clear (>= {inch(CLEARANCE_MM)})"
        print(f"   {k:16s} {verdict}")
    return not bad


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--at", nargs=3, type=float, metavar=("X", "Y", "Z"))
    ap.add_argument("--search", action="store_true",
                    help="also run the retired roof-band placement search (informational)")
    args = ap.parse_args(argv)
    hull = load_hull()
    ys = np.arange(300.0, 420.0, SLICE_MM)
    walls = wall_polygons(hull, ys)
    if args.at:
        return 0 if report(walls, *args.at) else 1
    print("1) H1-B panel station: drum on the centreline, axle over the belly panel"
          + (" (stack mirrored, servo to starboard)" if HAND < 0 else ""))
    ok0 = report(walls, WINCH_X, HOIST_Y, AXLE_Z)
    hits0 = others_overlap(WINCH_X, HOIST_Y, AXLE_Z)
    for k, v in hits0.items():
        print(f"   CLASH with other equipment: {k}: {cu_in(v)}")
    ok0 = ok0 and not hits0
    print(f"   RESULT at the panel station: {'PASS' if ok0 else 'FAIL'}")
    if not args.search:
        return 0 if ok0 else 1
    print("\n2) Search for any placement where the whole spec stack is clear of the hull")
    best = []
    for oz in np.arange(190.0, 232.0, 2.0):
        for ox in np.arange(-60.0, 40.1, 2.5):
            for oy in np.arange(330.0, 391.0, 5.0):
                if sum(interference(walls, ox, oy, oz).values()) <= 0.5 * len(ELEMENTS):
                    best.append((abs(ox - 0.0), ox, oy, oz))
    best.sort()
    if not best:
        print("   NO placement in X -2.36..1.57, Y 12.99..15.35, Z 7.48..9.06 in "
              "(X -60..40, Y 330..390, Z 190..230 mm) clears the hull.")
    else:
        print(f"   {len(best)} clear placements; nearest the payload centre line:")
        for d, ox, oy, oz in best[:6]:
            print(f"     X {ox / 25.4:+6.2f}  Y {oy / 25.4:6.2f}  Z {oz / 25.4:6.2f} in   "
                  f"line offset {inch(d)}")
        print("\n3) The nearest hull-clear placements against every other cargo-bay item")
        rank = sorted(best, key=lambda t: np.hypot(t[1], t[2] - HOIST_Y))[:30]
        scored = []
        for _, ox, oy, oz in rank:
            hits = others_overlap(ox, oy, oz)
            scored.append((sum(hits.values()), np.hypot(ox, oy - HOIST_Y), ox, oy, oz, hits))
        scored.sort(key=lambda t: (t[0] > 0, t[1]))
        free = [t for t in scored if t[0] == 0]
        print(f"   {len(free)} of {len(scored)} tested placements also clear all other equipment")
        for tot, off, ox, oy, oz, hits in scored[:6]:
            tag = "CLEAR" if tot == 0 else f"{cu_in(tot)} overlap"
            print(f"     X {ox / 25.4:+6.2f}  Y {oy / 25.4:6.2f}  Z {oz / 25.4:6.2f} in   "
                  f"{inch(off)} from the payload centre   {tag}")
            for k, v in list(hits.items())[:3]:
                print(f"         {k}: {cu_in(v)}")
    return 0 if ok0 else 1


if __name__ == "__main__":
    sys.exit(main())
