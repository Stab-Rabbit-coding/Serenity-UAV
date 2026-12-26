#!/usr/bin/env python3
"""brief_winch_pawl.py -- numbers, solids and figures for Brief S7-PAWL (Theme H S7).

Question: how shall the cargo winch hold its load unpowered, shed at 1.80 lbf (8.0 N, OD-15) and
release for pay-out?  Options (torques about the spool axle, line at 10.3 mm):
  A  as specified: cam-out pawl set to the shed torque, plus the spec 3.8 hub clutch
  B  shared: the hub clutch and the cam-out pawl together make the shed torque, and either one
     alone still holds the 8 oz load at 1 g with friction 30 percent down
  C  one greased flat clutch (reel-drag type): servo dog and ratchet ring both
     on the hub sleeve; the drum slips on the sleeve;
     the pawl only locks
  D  C's clutch, no pawl and no solenoid; the unpowered servo gear train holds
  E  C with a toothed face clutch (30 deg ramps) in place of the flat friction face

Solids are drawn for B, C and E, in the part frame of
generate_cargo_mounts.py: X along the axle, Y aft, Z up, origin on the axle at the spool centre.
They are layout solids for the decision, not print files.
ASSUMED: friction 0.25 +/-30 percent (the spec 3.4 figure for printed parts), used as a
bound; greased clutch lining 0.10 (US 5,964,334 gives 0.05 to 0.14 for wet friction materials).
UNVERIFIED: solenoid pull 80 gf at 3 mm, 1.1 A at 5 V (Adafruit 2776, search excerpt).

Usage: python3 tools/brief_winch_pawl.py [--hull] [--fig]
Exit 1 if the option B or C layout fails.
  --hull also tests the hull wall and the other cargo items (about a minute)

Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP
AI note: Written by Claude (Anthropic) under the author's direction, 2026-12-26.
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np
import trimesh
from shapely import affinity
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "airframe/stls/fuselage/cargo")]
import generate_cargo_mounts as g  # noqa: E402
import winch_hardware_sizing as hw  # noqa: E402
from fdm_materials import PA12_CF, design  # noqa: E402

LBF, IN, LBFIN = hw.LBF, hw.IN, 0.112985
G0 = 9.80665
MU, DRIFT = 0.25, 0.30
MU_GREASED = 0.10                                # option C lining, ASSUMED
T_SHED = hw.SHED_N * hw.R_LINE / 1000            # N m
T_HUB = {"A": 0.060, "B": 0.050}                 # A: spec 3.8.2; B: chosen here
PAYLOAD_G, SLUNG_G = 226.8, 2.5                  # OD-15: 8 oz, 2.5 g slung limit
SOL_PULL_N = 0.080 * G0                          # 80 gf, UNVERIFIED
CAM_FACE = 25.0
T_PAWL = {"A": T_SHED, "B": T_SHED - T_HUB["B"]}
SERVO_RATED, SERVO_STALL = 1.5 * 0.0980665, 4.0 * 0.0980665   # REF-SENSOR-071; stall at 5.4 V

# Option C pawl layout
ALPHA, UNDERCUT = -20.0, -10.0                   # contact azimuth (Y toward Z); locking face, deg
RING_X = (-14.0, -11.0)
R_MID, STRUT = 14.0, 18.0
SOL_FACE_Y, SOL_Z, SOL_X = 24.5, -3.9, -18.0
SPRING_Z = 6.5
# One-clutch options: the drum also rubs on the 10 mm sleeve it turns on (radius with clearance)
R_JOURNAL, R_WASHER, R_FLAT = 5.1, 8.5, 9.0
CROWN_DEG, CROWN_H, CROWN_N, R_CROWN = 30.0, 0.75, 24, (8.0, 13.0)
WIND_IN = 1.5                                    # deg; 2 mm x tan(10 deg) at 14 mm is 1.4
FIG_DIR = ROOT / "docs/figures"


def lb(n: float) -> str:
    return f"{n / LBF:.2f} lbf ({n:.1f} N)"


# ---------------------------------------------------------------- loads

def cam_ratio(mu: float) -> float:
    """Cam-out torque at friction mu relative to MU, 25 deg face, pivot on the tooth tangent."""
    def t(m: float) -> float:
        return math.tan(math.radians(CAM_FACE) - math.atan(m))
    return t(MU) / t(mu) if t(mu) > 0 else math.inf      # locks solid


def flat(mu: float) -> float:
    """Flat clutch torque per newton of clamp, mm: drum between the ring and the keyed washer."""
    return mu * (R_FLAT + R_WASHER)


def crown(mu: float) -> float:
    """Toothed face clutch, torque per newton of spring at the tooth crest, mm.  Climbing a ramp of
    CROWN_DEG takes F tan(ramp + friction angle); the washer side adds sliding friction."""
    return (math.tan(math.radians(CROWN_DEG) + math.atan(mu)) * sum(R_CROWN) / 2
            + mu * R_WASHER)


def one_clutch(law, mu: float, axial: bool, clamp: float) -> float:
    """Line tension, N, that slips the drum.  Rubbing on the sleeve helps to hold the line.  A
    toothed drum also moves axially (axial=True): it slides along a helix, so most of the sleeve
    friction then opposes the axial move and adds to the load on the teeth."""
    r = sum(R_CROWN) / 2
    climb = r * math.tan(math.radians(CROWN_DEG))
    share = climb / math.hypot(climb, R_JOURNAL) if axial else 0.0
    turn = math.sqrt(1 - share ** 2)
    lever = hw.R_LINE - mu * R_JOURNAL * turn
    if axial:
        lever -= mu * share * r * math.tan(math.radians(CROWN_DEG) + math.atan(mu))
    return clamp * law(mu) / lever if lever > 0 else math.inf


def clamp(k: str) -> float:
    """Clutch spring force, N, that sheds at SHED_N at the trim friction."""
    law, ax, mu = (flat, False, MU_GREASED) if k in "CD" else (crown, True, MU)
    return hw.SHED_N / one_clutch(law, mu, ax, 1.0)


def tension(k: str, f: float, pawl_in: bool = True) -> float:
    """Line tension, N, that lets the line out, servo stopped; f = friction / trim friction."""
    if k in "AB":
        pawl = T_PAWL[k] * cam_ratio(MU * f) if pawl_in else 0.0
        return (pawl + T_HUB[k] * f) * 1000 / hw.R_LINE
    if k in "CD":
        return one_clutch(flat, MU_GREASED * f, False, clamp(k))
    return one_clutch(crown, MU * f, True, clamp(k))


def run_on(k: str, f: float = 1.0) -> float:
    """Mean line drag, N, once slipping: no credit for impact, static = kinetic friction, and full
    spring force through the travel (all but the first flatter E)."""
    if k in "AB":
        return T_HUB[k] * f * 1000 / hw.R_LINE
    if k in "CD":
        return tension(k, f)
    b, a, r = math.radians(CROWN_DEG), math.atan(MU * f), sum(R_CROWN) / 2
    return clamp(k) * ((math.tan(b + a) - math.tan(b - a)) / 2 * r + MU * f * R_WASHER) / (
        hw.R_LINE - MU * f * R_JOURNAL)


def one_left(k: str, f: float = 1.0) -> tuple[float, float]:
    """Line tension held, N, after losing the clutch, and after losing the pawl (servo drag then
    has to resist the clutch torque: UNVERIFIED for every option)."""
    if k in "AB":
        return T_PAWL[k] * cam_ratio(MU * f) * 1000 / hw.R_LINE, T_HUB[k] * f * 1000 / hw.R_LINE
    return 0.0, tension(k, f)


def one_spring(k: str, f: float = 1.0) -> float:
    """Options C and D: line tension held, N, with one of the two parallel clutch springs broken
    (no force at all credited to the broken one)."""
    return one_clutch(flat, MU_GREASED * f, False, clamp(k) / 2)


def lone_pawl_drag(k: str, f: float = 1.0) -> float:
    """Mean line drag, N, of a cam-out pawl skipping with the clutch gone: the peak torque acts only
    while the tooth climbs out, once per tooth pitch; the return ramp is ignored."""
    climb = engagement(CAM_FACE)[0] * math.tan(math.radians(CAM_FACE)) / R_MID
    return T_PAWL[k] * cam_ratio(MU * f) * 1000 / hw.R_LINE * climb * g.RING_N / (2 * math.pi)


def window(k: str) -> tuple[float, float]:
    """Friction ratio at which the 2.5 g load slips, and at which shed exceeds the spare lift."""
    need, ex = PAYLOAD_G / 1000 * G0 * SLUNG_G, excess_lift()
    fs = np.arange(0.0, 4.0, 0.005)
    t = np.array([tension(k, f) for f in fs])
    return float(fs[t >= need][0]), float(fs[t <= ex][-1])


def loads() -> dict[str, dict[str, float]]:
    lo, hi = 1 - DRIFT, 1 + DRIFT
    return {k: {"nom": tension(k, 1.0), "lo": tension(k, lo), "hi": tension(k, hi),
                "dry0": tension(k, 0.0), "dbl": tension(k, 2.0),
                "payout_lo": tension(k, lo, False), "after": run_on(k),
                "after_lo": run_on(k, lo), "f_lo": window(k)[0], "f_hi": window(k)[1]}
            for k in "ABCDE"}


def excess_lift() -> float:
    led = json.loads((ROOT / "current-specification/auw_ledger.json").read_text())
    c = led["configs"]["heaviest_4000_payload"]
    return (c["T_W"] - 1) * c["mass_g"] / 1000 * G0


# ---------------------------------------------------------------- option C geometry

def frame() -> tuple[np.ndarray, np.ndarray]:
    a = math.radians(ALPHA)
    return np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])


def uv(u: float, v: float) -> tuple[float, float]:
    er, et = frame()
    p = er * u + et * v
    return float(p[0]), float(p[1])


PIVOT = uv(R_MID, STRUT)


def ring_poly(face: float = UNDERCUT) -> Polygon:
    """24 teeth, 2 mm high, 30 deg ramp; locking face `face` deg from radial (+ cams out)."""
    n, rt, rr = g.RING_N, g.RING_R_TIP, g.RING_R_TIP - g.RING_TOOTH_H
    pts = []
    for k in range(n):
        a = math.radians(ALPHA) + 2 * math.pi * k / n
        b = a + math.tan(math.radians(face)) * g.RING_TOOTH_H / rr
        pts += [(rt * math.cos(a), rt * math.sin(a)), (rr * math.cos(b), rr * math.sin(b))]
        c = a + 2 * math.pi / n - g.RING_TOOTH_H / math.tan(math.radians(g.RAMP_DEG)) / rr
        if c > b:
            pts.append((rr * math.cos(c), rr * math.sin(c)))
    return Polygon(pts).buffer(0)


def pawl_poly(face: float = UNDERCUT) -> Polygon:
    """Strut pawl: nose, arm kept outside the tooth tips, pivot eye on the tooth tangent."""
    t = math.tan(math.radians(face))
    nose = Polygon([uv(13.4, 0.05 + 1.6 * t), uv(16.0, 0.05 - 1.0 * t), uv(16.0, 3.2),
                    uv(15.0, 2.7), uv(13.4, 0.5 + 1.6 * t + 0.2)])
    arm = Polygon([uv(15.6, 0.05), uv(19.6, 0.05), uv(19.6, 13.0), uv(16.0, 20.0), uv(12.0, 17.0),
                   uv(15.6, 8.0)])
    eye = Point(PIVOT).buffer(3.0)
    return unary_union([nose, arm, eye]).difference(Point(PIVOT).buffer(g.PAWL_PIVOT_D / 2))


def swing(p: Polygon, deg: float) -> Polygon:
    """+deg lifts the nose off the ring."""
    return affinity.rotate(p, deg, origin=PIVOT)


def engagement(face: float = UNDERCUT, pawl: Polygon | None = None) -> tuple[float, float]:
    """(nose rise and fall over one tooth, lift angle that clears every phase)."""
    p = pawl if pawl is not None else pawl_poly(face)
    rest = []
    for ph in np.arange(0.0, 15.0, 0.25):
        r = affinity.rotate(ring_poly(face), -ph, origin=(0, 0))
        a = 20.0
        while a > -20.0 and swing(p, a).intersection(r).area < 0.02:
            a -= 0.1
        rest.append(a + 0.1)
    return math.radians(max(rest) - min(rest)) * STRUT, max(rest)


def prism(poly: Polygon, x0: float, x1: float) -> trimesh.Trimesh:
    m = trimesh.creation.extrude_polygon(poly, x1 - x0)
    m.apply_transform(np.array([[0, 0, 1, x0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]]))
    return m


def bx(x0, x1, y0, y1, z0, z1) -> trimesh.Trimesh:
    return g.moved(g.box(x1 - x0, y1 - y0, z1 - z0),
                   g._T((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))


def disc(r: float, x0: float, x1: float, bore: float = g.SLEEVE_OD / 2 + 0.1) -> trimesh.Trimesh:
    return g.bsub(g.moved(g.cyl_x(r, x1 - x0), g._T((x0 + x1) / 2)), g.cyl_x(bore, 80.0))


def crown_teeth(x0: float, sense: int, phase: float) -> trimesh.Trimesh:
    """Radial face teeth on the plane X = x0, pointing along sense * X, CROWN_DEG at mid radius."""
    half = CROWN_H / math.tan(math.radians(CROWN_DEG)) / (sum(R_CROWN) / 2)
    teeth = []
    for k in range(CROWN_N):
        a = math.radians(phase) + 2 * math.pi * k / CROWN_N
        rs = np.linspace(*R_CROWN, 8)        # short segments: the flanks are slightly twisted
        for seg in zip(rs[:-1], rs[1:] + 0.001):
            pts = [(x0 + sense * h, r * math.cos(a + d), r * math.sin(a + d)) for r in seg
                   for h, d in ((-0.05, -half), (-0.05, half), (0, -half), (0, half),
                                (CROWN_H, 0))]
            teeth.append(trimesh.convex.convex_hull(np.array(pts)))
    return trimesh.boolean.union(teeth, engine="manifold")


def solids(lift: float = 0.0, wind_in: float = 0.0, slip: float = 0.0,
           turned: float = 0.0, kind: str = "B") -> dict[str, trimesh.Trimesh]:
    """Option B: ring and drum in one piece; the servo's drive plate is clamped to the drum's port
    flange.  Options C and E: ring and dog plate fixed on the sleeve, drum turning on it.
    Drum width 14 mm
    (13.2 mm needed for 59 in of line) frees the axial room for the spring pack."""
    s: dict[str, trimesh.Trimesh] = {}
    s["sleeve"] = g.bsub(g.moved(g.cyl_x(5.0, 27.5), g._T(-0.25)), g.cyl_x(4.0, 80.0))
    face = CAM_FACE if kind == "B" else UNDERCUT
    ring = affinity.rotate(ring_poly(face), -wind_in, origin=(0, 0))
    s["ring"] = g.bsub(prism(ring, *RING_X), g.cyl_x(5.0, 80.0))
    x = slip * CROWN_H                       # a slipping drum rides up and moves to port
    drum = g.bunion(disc(13.0, -10.2, -8), disc(10.0, -8.1, 6.1), disc(13.0, 6, 8))
    if kind == "E":
        s["ring"] = g.bunion(s["ring"], crown_teeth(-11.0, 1, -wind_in))
        drum = g.bunion(drum, crown_teeth(-10.2, -1, 180.0 / CROWN_N * (1 + turned) - wind_in))
    elif kind == "C":
        s["lining"] = disc(12.8, -10.99, -10.21)
    s["drum"] = g.moved(drum, g._T(x))
    s["friction washer"] = g.moved(disc(12.0, 8.0, 8.5), g._T(x))
    s["wave spring + shims"] = disc(8.0, 8.5 + x, 10.5)
    s["dog plate"] = disc(9.0, 10.5, 13.5, 5.0)
    s["coupler"] = g.bsub(g.moved(g.cyl_x(8.0, 5.3), g._T(16.25)), g.cyl_x(2.5, 80.0))
    if kind == "B":
        s["drum"] = g.bunion(s.pop("ring"), disc(13.0, -11.05, -8), drum)
        s["friction washer"] = disc(12.0, 8.0, 8.5)
        s["dog plate"] = disc(12.0, 8.5, 10.5)
        s["wave spring + shims"] = disc(8.0, 11.0, 13.0)
        s["keyed washer"] = disc(8.5, 10.5, 11.0)
        s["clip"] = disc(7.0, 13.0, 13.5, 5.0)
        pins = [g.moved(g.cyl_x(1.25, 5.0), g._T(11.5, 0, z)) for z in (-10.2, 10.2)]
        s["dog plate"] = g.bsub(s["dog plate"], *[g.moved(g.cyl_x(1.6, 9.0), g._T(9.5, 0, z))
                                                  for z in (-10.2, 10.2)])
        s["coupler"] = g.bunion(s["coupler"], disc(11.5, 13.6, 15.0, 2.5), *pins)
    s["port pedestal"] = trimesh.load(hw.STL / "cargo_winch_pedestal_port.stl")
    # the arm carries a side lug at the solenoid's height: the plunger pulls it aft
    lug = Polygon([(17.0, SOL_Z - 2), (19.5, SOL_Z - 2), (19.5, SOL_Z + 2), (17.0, SOL_Z + 2)])
    s["pawl"] = g.bunion(prism(swing(pawl_poly(face), lift), *RING_X),
                         prism(swing(lug, lift), -19.8, -10.9))
    s["dowel"] = g.moved(g.cyl_x(1.0, 9.5), g._T(-15.75, *PIVOT))
    s["solenoid"] = g.moved(g.cyl_y(6.0, 24.0), g._T(SOL_X, SOL_FACE_Y + 12.0, SOL_Z))
    s["plunger"] = g.moved(g.cyl_y(1.5, 2.0), g._T(SOL_X, SOL_FACE_Y - 1.0, SOL_Z))   # drawn in
    ys = max(c[0] for c in _arm_back())
    s["spring"] = g.moved(g.cyl_y(0.09 * IN, 8.7), g._T(-12.5, ys + 4.35, SPRING_Z))
    s["keeper bar"] = bx(-24, 25.5, -3.5, 12, 16, 17)
    s["pedestal"] = pedestal(ys)
    return s


def _arm_back() -> list[tuple[float, float]]:
    line = Polygon([(0, SPRING_Z - .01), (60, SPRING_Z - .01), (60, SPRING_Z + .01),
                    (0, SPRING_Z + .01)]).intersection(pawl_poly())
    return list(line.envelope.exterior.coords)


def pedestal(ys: float) -> trimesh.Trimesh:
    """Starboard pedestal, one body: the block of the generator, a 4 mm web aft to the pivot boss
    and the spring seat, and a solenoid saddle."""
    seat0 = ys + 8.7
    ped = g._pedestal_block(g.PED_T_STBD, -24.0 + g.PED_T_STBD / 2)
    web = bx(-19.0, -15.0, 8.0, seat0 + 3.0, -29.0, 11.0)
    boss = g.moved(g.cyl_x(3.4, 6.0), g._T(-17.5, *PIVOT))
    tie = bx(-19.0, -15.0, 10.0, PIVOT[0] + 2.0, 6.0, PIVOT[1])
    seat = bx(-19.0, -9.0, seat0, seat0 + 3.0, SPRING_Z - 3.9, SPRING_Z + 3.9)
    saddle = bx(SOL_X - 8, SOL_X + 8, SOL_FACE_Y, SOL_FACE_Y + 20, -30.0, SOL_Z + 1.0)
    hollow = bx(SOL_X - 6, SOL_X + 6, SOL_FACE_Y + 2, SOL_FACE_Y + 18, -31.0, SOL_Z - 8.0)
    body = g.bunion(ped, web, boss, tie, seat, saddle)
    sol = g.moved(g.cyl_y(6.2, 26.0), g._T(SOL_X, SOL_FACE_Y + 12.0, SOL_Z))
    top = bx(SOL_X - 6.2, SOL_X + 6.2, SOL_FACE_Y - 1, SOL_FACE_Y + 25, SOL_Z, SPRING_Z - 3.9)
    plunger = bx(-21, -14, 13.0, SOL_FACE_Y + 1, SOL_Z - 3.2, SOL_Z + 3.4)
    dowel = g.moved(g.cyl_x(1.0, 20.0), g._T(-17.5, *PIVOT))
    return g.bsub(body, sol, top, hollow, plunger, dowel)


ALLOWED = ({"sleeve", "ring"}, {"dowel", "pedestal"}, {"spring", "pawl"}, {"dowel", "pawl"})


def clashes() -> tuple[list[str], float]:
    """Boolean overlaps between option B and C solids, pawl seated, half and fully lifted, and the
    body count.  The undercut face needs the ring wound in by WIND_IN deg before the nose lifts.
    For E, the drum half a tooth round: clear when pushed to port by CROWN_H, and (negative control)
    overlapping when it is not, so the teeth do hold the drum by shape."""
    bad = []
    n = 1
    for kind, face in (("B", CAM_FACE), ("C", UNDERCUT)):
        lift = engagement(face)[1] + 1.5
        for a in (0.0, lift / 2, lift):
            # B: the tooth itself pushes the nose out while the ring turns in the pay-out sense
            cam = -a * STRUT * math.tan(math.radians(CAM_FACE)) / R_MID
            back = 0.0 if a == 0 else WIND_IN if kind == "C" else cam
            s = solids(a, back, kind=kind)
            n = max(n, len(s["pedestal"].split(only_watertight=False)))
            names = list(s)
            for i, x in enumerate(names):
                for y in names[i + 1:]:
                    if {x, y} in ALLOWED:
                        continue
                    v = trimesh.boolean.intersection([s[x], s[y]], engine="manifold").volume
                    if v > 0.05:
                        bad.append(f"{kind}: {x} x {y} {v:.1f} mm3 (pawl at {a:.1f} deg)")
    rng = [trimesh.boolean.intersection([s[p], s[q]], engine="manifold").volume
           for s in (solids(slip=1.0, turned=1.0, kind="E"),
                     solids(turned=1.0, kind="E"), solids(kind="E"))
           for p, q in (("ring", "drum"),)]
    if max(rng[0], rng[2]) > 0.05:
        bad.append(f"ring x drum {rng[0]:.1f} mm3 at the crest or seated, E")
    if rng[1] < 1.0:
        bad.append("control failed: the face teeth do not engage")
    return bad, n


def hull_fit() -> bool:
    """Option C elements in winch_packaging_fit."""
    import winch_packaging_fit as wp
    seated, lifted = solids(kind="C"), solids(engagement()[1] + 1.5, WIND_IN, 0.0, 0.0, "C")
    spec = [e for e in wp.ELEMENTS_SPEC if e[0] != "catch solenoid"]
    for n in ("solenoid", "pedestal", "pawl"):
        lo = np.minimum(seated[n].bounds[0], lifted[n].bounds[0])
        hi = np.maximum(seated[n].bounds[1], lifted[n].bounds[1])
        z0 = max(lo[2], -26.0)        # the foot below stands on the panel, as in the parent tool
        spec.append((f"C {n}", "box", lo[0], hi[0], lo[1], hi[1], z0, hi[2]))
    wp.ELEMENTS = [(n, k, -x1, -x0, a, c, d, e) for n, k, x0, x1, a, c, d, e in spec]
    walls = wp.wall_polygons(wp.load_hull(), np.arange(300.0, 420.0, wp.SLICE_MM))
    ok = wp.report(walls, wp.WINCH_X, wp.HOIST_Y, wp.AXLE_Z)
    hits = wp.others_overlap(wp.WINCH_X, wp.HOIST_Y, wp.AXLE_Z)
    for k, v in hits.items():
        print(f"   other equipment: {k}: {v} mm3")
    return ok and not hits


def strength() -> dict[str, dict[str, float]]:
    """Ring tooth and pawl arm.  The servo and the ring share the sleeve, so the governing case is
    the servo stalled against a seated pawl, not the shed load.  Ring and pawl are printed flat, so
    both are loaded in the X-Y plane (no build-axis knockdown).  Impact is not included."""
    sig = design("tensile_ult_mpa", z_loaded=False)
    base = 2 * math.pi * 13.0 / g.RING_N - g.RING_TOOTH_H * math.tan(math.radians(-UNDERCUT))
    out = {}
    for k, t in (("shed, high", hw.SHED_N * 1.3 * hw.R_LINE / 1000), ("servo rated", SERVO_RATED),
                 ("servo stall", SERVO_STALL)):
        f = t * 1000 / R_MID
        out[k] = {"load": f, "tooth": sig / (f * g.RING_TOOTH_H / (g.RING_W * base ** 2 / 6)),
                  "arm": sig / (f * 3.6 / (g.PAWL_T * 4.0 ** 2 / 6)),
                  "pin": f * 2.0 / (math.pi * 2.0 ** 3 / 32)}
    return out


def masses() -> dict[str, float]:
    rho = PA12_CF["rho_g_cc"] / 1000
    s = solids()
    out = {n: float(s[n].volume) * rho for n in ("drum", "dog plate", "coupler", "pawl",
                                                 "pedestal")}
    c = solids(kind="C")
    out.update({"C " + n: float(c[n].volume) * rho for n in ("ring", "drum", "dog plate",
                                                             "coupler")})
    out["pedestal, option D"] = float(g._pedestal_block(g.PED_T_STBD, -19.25).volume) * rho
    out["friction washer"] = float(s["friction washer"].volume) * 7.9e-3
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--hull", action="store_true")
    ap.add_argument("--fig", action="store_true")
    a = ap.parse_args()
    ex = excess_lift()
    need = PAYLOAD_G / 1000 * G0 * SLUNG_G
    print(f"slung load at {SLUNG_G} g: {lb(need)}; excess lift, heaviest payload case: {lb(ex)}")
    for k, r in loads().items():
        print(f"{k}: shed {lb(r['nom'])}, band {lb(r['lo'])} to {lb(r['hi'])} (low end "
              f"{r['lo'] / need * SLUNG_G:.2f} g, "
              f"paying out {r['payout_lo'] / need * SLUNG_G:.2f} g);"
              f"\n   friction window {r['f_lo']:.2f} to {r['f_hi']:.2f}; no friction "
              f"{r['dry0'] / need * SLUNG_G:.2f} g; doubled {lb(r['dbl'])}; drag once slipping "
              f"{lb(r['after'])}, low {lb(r['after_lo'])}; 1 g load {lb(need / SLUNG_G)}")
    for k in "ABCDE":
        c, p = one_left(k, 1 - DRIFT)
        print(f"{k}: friction 30 % down and clutch lost holds {c / need * SLUNG_G:.2f} g, "
              f"pawl lost {p / need * SLUNG_G:.2f} g; both sound at friction 0.4 of trim "
              f"{tension(k, 0.4) / need * SLUNG_G:.2f} g")
    b_rise, b_lift = engagement(CAM_FACE)
    b_nose = T_PAWL["B"] * 1000 / R_MID * math.tan(math.radians(CAM_FACE) - math.atan(MU))
    b_pull = b_nose * STRUT / (PIVOT[1] - SOL_Z)
    b_clamp = T_HUB["B"] * 1000 / (MU * 2 * R_WASHER)
    print(f"B pawl nose drops {b_rise / IN:.3f} in ({b_rise:.2f} mm), clears at {b_lift:.1f} deg; "
          f"nose force {lb(b_nose)}, solenoid {lb(b_pull)} seated: {SOL_PULL_N / b_pull:.1f} x; "
          f"clutch clamp {lb(b_clamp)}")
    b_spring = b_nose * STRUT / (PIVOT[1] - SPRING_Z)
    drive = T_HUB["B"] - T_PAWL["B"]
    print(f"B pawl spring needs {lb(b_spring)}, drawn seat gives {lb(hw.SPRING_N)}; servo command "
          f"beats the seated pawl by {drive / LBFIN:.2f} lbf-in; lone pawl skipping drags "
          f"{lone_pawl_drag('B') / need * SLUNG_G:.2f} g")
    print(f"C, one of two springs broken: {one_spring('C') / need * SLUNG_G:.2f} g, friction "
          f"30 % down {one_spring('C', 1 - DRIFT) / need * SLUNG_G:.2f} g")
    rise, lift = engagement()
    # negative control: the same pawl with a straight arm on the tangent line rides the tooth tips
    ctl = engagement(UNDERCUT, pawl_poly().union(
        Polygon([uv(12.0, 2.0), uv(16.0, 2.0), uv(16.0, STRUT), uv(12.0, STRUT)])))[0]
    print(f"C and E pawl nose drops {rise / IN:.3f} in ({rise:.2f} mm) into a tooth of "
          f"{g.RING_TOOTH_H / IN:.3f} in; clears all teeth at {lift:.1f} deg; control, "
          f"straight arm on the tangent: {ctl:.2f} mm")
    spring_nose = hw.SPRING_N * (PIVOT[1] - SPRING_Z) / STRUT
    arm = PIVOT[1] - SOL_Z
    travel = math.radians(lift + 1.5) * arm
    f_rel = hw.SPRING_N + hw.SPRING["rate"] * LBF / IN * math.radians(lift + 1.5) * (
        PIVOT[1] - SPRING_Z)
    pull = f_rel * (PIVOT[1] - SPRING_Z) / arm
    print(f"C and E nose spring {lb(spring_nose)}; solenoid needs {lb(pull)} over "
          f"{travel:.1f} mm, has {lb(SOL_PULL_N)} UNVERIFIED: {SOL_PULL_N / pull:.1f} x")
    st = strength()
    for k, v in st.items():
        print(f"tooth load, {k}: {lb(v['load'])}; FS ring tooth {v['tooth']:.1f}, pawl arm "
              f"{v['arm']:.1f}; dowel {v['pin']:.0f} MPa ({v['pin'] / 6.895:.1f} ksi)")
    print(f"clutch spring: C {lb(clamp('C'))} on two greased faces, "
          f"E {lb(clamp('E'))} at the crest")
    bad, n = clashes()
    print(f"B, C and E clashes: {bad or 'none'}; pedestal bodies {n}")
    print("printed masses, g:", {k: round(v, 1) for k, v in masses().items()})
    ok = b_rise >= g.RING_TOOTH_H / 2
    ok = ok and rise >= g.RING_TOOTH_H / 2 and not bad and n == 1 and ctl < rise
    ok = ok and min(st["servo stall"][k] for k in ("tooth", "arm")) >= hw.FOS
    if a.hull:
        ok = hull_fit() and ok
    if a.fig:
        import brief_winch_pawl_fig as f
        f.draw()
    print(f"RESULT: {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
