#!/usr/bin/env python3
# License: MIT — see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""Gravity cargo hook: geometry source, STL generator and gate (owner request, 2026-12-27).

A scissor claw on the winch line.  The payload's grab knob pushes the claws open as the hook is
lowered over it.  Line tension pulls them shut.  Pulled home, the elbows seat in a tapered socket in
the fairlead, so the claws cannot open.  No servo.

Every plate is 0.060 in 304 stainless, cut from two outlines (arm x4, link x3) plus one spacer:
layers, port to starboard: side | center | center | side.  Arm A is the two center plates, arm B
the two side plates, so every pin is in double shear.  The steel is also the weight that works the
claws and pulls the empty line off the drum.

Frame: millimeters, the claws open along X, Z up, pivot at the origin (part) or belly at 0 (stowed).
Checks: motion, opening on the knob under the hook's own weight, grip, lock, clean unpowered
drop from the socket, strength, stowed envelope.

    python3 tools/cargo_hook_fit.py            # gate, exit 1 on FAIL
    python3 tools/cargo_hook_fit.py --write    # also write the STLs
    python3 tools/cargo_hook_fit.py --figure   # also draw docs/figures/cargo_hook.png
"""
from __future__ import annotations

import argparse
import math
import sys
from functools import lru_cache
from pathlib import Path
from typing import Any

import numpy as np
from shapely.affinity import rotate, scale, translate
from shapely.geometry import LineString, Point, Polygon
from shapely.geometry.base import BaseGeometry
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parents[1]
STL_DIR = ROOT / "airframe/stls/fuselage/cargo"
FIGURE = ROOT / "docs/figures/cargo_hook.png"

IN = 25.4
G = 9.80665
T = 0.060 * IN              # one plate, 304 sheet
STACK = 4 * T
PIN_D = IN / 16             # 1/16 in 18-8 dowel pin
HOLE_D = PIN_D + 0.10       # running fit, ASSUMED cutter tolerance to confirm
RHO = 7.90e-3               # g/mm3, 304 (REF-MAT-006)
SY = 205.0                  # MPa, 304 minimum yield (REF-MAT-006)

A = 10.0                    # pivot to elbow, and elbow to apex
SHANK_BOW = 3.0             # shank set outward below the pivot, room for the knob
RING = 2.6                  # end-ring radius around each pin
W_ARM = 5.2                 # arm width
W_LINK = 3.2                # link waist, narrow so that it clears the socket bore
TH_CLOSED = 20.0            # deg from vertical, claw tips touching
L_TIP = 21.0                # claw tip below the pivot along the arm
LEAD_DX, LEAD_DZ = 9.0, 10.0  # lead-in face: out and down from the tip, claws shut

KNOB_R = 0.25 * IN          # grab knob, 1/2 in ball
NECK_R = 0.125 * IN         # 1/4 in neck
GRIP_MAX_R = 8.0            # widest neck the socket locks (half width)

SHED_HI = 10.55             # N, 2.37 lbf: top of the clutch shed range (winch spec 3.8)
PAYLOAD_N = 0.2268 * G
N_SLUNG = 2.5               # slung-load limit, g
MU = 0.30                   # ASSUMED dry steel on steel or plastic
MU_PIN = 0.30               # ASSUMED

# locking socket asked of the fairlead (belly outside face = 0, up is positive)
SOCK_HALF = 40.0            # deg, cone half angle
BORE_R = 5.7                # straight bore over the cone
TOP_Z = 17.9                # roof of the bore: nothing may touch it
SEAT_Z = 1.0                # lowest elbow contact above the mouth
EYELET = 3.0                # eyelet thickness over the bore
SOCKET_WALL = 1.6
KEEPOUT_R = 14.0            # reserved recess radius (cargo_duct_layout_fit HOOK_R)


def rot(p: tuple[float, float], th: float) -> np.ndarray:
    """Local arm point to the pivot frame: elbow swings to +X as the claws open."""
    c, s = math.cos(math.radians(th)), math.sin(math.radians(th))
    return np.array([p[0] * c + p[1] * s, -p[0] * s + p[1] * c])


def unrot(p: tuple[float, float], th: float) -> tuple[float, float]:
    x, z = rot(p, -th)
    return float(x), float(z)


TIP = (L_TIP * math.tan(math.radians(TH_CLOSED)), -L_TIP)
_t = rot(TIP, TH_CLOSED)
LEAD = unrot((_t[0] - LEAD_DX, _t[1] - LEAD_DZ), TH_CLOSED)


def knob_z(th: float) -> float:
    """Ball center below the pivot when its underside rests on both tips."""
    return float(rot(TIP, th)[1]) + math.sqrt(KNOB_R ** 2 - min(tip_x(th), KNOB_R) ** 2)


@lru_cache(maxsize=1)
def arm_outline() -> BaseGeometry:
    """One arm: elbow ring, pivot ring, bowed shank that clears the knob, and the inward claw."""
    x = -SHANK_BOW
    shank = unary_union([LineString([(0, A), (0, 0), (0, -2.0)]).buffer(W_ARM / 2),
                         LineString([(0, -1.0), (x, -9.0), (x, -L_TIP + 3.0)]).buffer(W_ARM / 2)])
    claw = Polygon([(x - W_ARM / 2, -L_TIP + 5.5), (x + W_ARM / 2, -L_TIP + 5.5), TIP, LEAD,
                    (x - W_ARM / 2, -L_TIP - 1.0)])
    body = unary_union([shank, claw, Point(0, A).buffer(RING), Point(0, 0).buffer(3.2)])
    body = body.buffer(2.0).buffer(-2.0)        # fillet the inside corners
    th = theta_for(NECK_R)
    body = body.difference(Point(unrot((0.0, knob_z(th)), th)).buffer(KNOB_R + 0.25))
    body = body.buffer(-0.4).buffer(0.4)        # no sharp tips
    for z in (A, 0.0):
        body = body.difference(Point(0, z).buffer(HOLE_D / 2))
    return body


def link_outline() -> BaseGeometry:
    body = unary_union([LineString([(0, 0), (0, A)]).buffer(W_LINK / 2),
                        Point(0, 0).buffer(RING), Point(0, A).buffer(RING)])
    for z in (0.0, A):
        body = body.difference(Point(0, z).buffer(HOLE_D / 2))
    return body


def spacer_outline() -> BaseGeometry:
    return Point(0, 0).buffer(RING).difference(Point(0, 0).buffer(HOLE_D / 2))


def place(poly, th: float, mirror=False):
    """Arm outline at opening angle th (shapely turns counter-clockwise)."""
    p = rotate(poly, -th, origin=(0, 0))
    return scale(p, -1, 1, origin=(0, 0)) if mirror else p


def apex_z(th: float) -> float:
    return 2 * A * math.cos(math.radians(th))


def link_at(th: float, mirror=False):
    e = rot((0, A), th)
    p = translate(rotate(link_outline(), th, origin=(0, 0)), e[0], e[1])
    return scale(p, -1, 1, origin=(0, 0)) if mirror else p


def masses() -> dict[str, float]:
    arm, link, sp = (p.area * T * RHO
                     for p in (arm_outline(), link_outline(), spacer_outline()))
    pin = math.pi / 4 * PIN_D ** 2 * STACK * RHO
    return {"arm": arm, "link": link, "spacer": sp, "pin": pin,
            "total": 4 * arm + 3 * link + sp + 4 * pin}


def potential(th: float) -> float:
    """Weight moment sum m*z about the pivot, g*mm (all parts)."""
    m, c = masses(), arm_outline().centroid
    ez = rot((0, A), th)[1]
    arms = 4 * m["arm"] * rot((c.x, c.y), th)[1]
    links = 3 * m["link"] * (ez + apex_z(th)) / 2
    return arms + links + m["spacer"] * ez + m["pin"] * (2 * ez + apex_z(th))


def d(f, th: float, h=0.01) -> float:
    """Derivative per radian."""
    return (f(th + h) - f(th - h)) / math.radians(2 * h)


def tip_x(th: float) -> float:
    return -float(rot(TIP, th)[0])


def theta_for(half: float) -> float:
    lo, hi = TH_CLOSED, 85.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if tip_x(mid) < half else (lo, mid)
    return (lo + hi) / 2


def opening_margin(th: float) -> float:
    """Knob under the claws, line slack: opening moment over resisting moment."""
    p, q = rot(TIP, th), rot(LEAD, th)          # port claw, x < 0
    u = (q - p) / np.linalg.norm(q - p)         # down and out along the face
    n = np.array([-u[1], u[0]])
    n = n if n[0] < 0 else -n                   # force on the claw is outward
    # ball center at x = 0 touching the face line, or the tip once the face is passed
    zc = p[1] + (-KNOB_R + p[0] * n[0]) / n[1]
    contact = np.array([0.0, zc]) + KNOB_R * n
    s = float((contact - p) @ u)
    if s < 0:
        contact = p
        n = np.array([p[0], math.sqrt(max(KNOB_R ** 2 - p[0] ** 2, 1e-9))]) / KNOB_R
        u = np.array([n[1], -n[0]]) if n[1] > 0 else -np.array([n[1], -n[0]])
        u = u if u[1] < 0 else -u
    f = n - MU * u                              # friction resists the claw moving down the ball
    if f[1] <= 0:
        return 0.0
    w = masses()["total"] * 1e-3 * G
    f = f * (w / 2) / f[1]
    dr = np.array([contact[1], -contact[0]])    # rotation opens the claw: d(rot)/dth
    drive = 2 * float(f @ dr)
    grav = -d(potential, th) * 1e-3 * G
    pins = MU_PIN * PIN_D / 2 * (4 * w + 4 * abs(f[0]))
    resist = pins + max(-grav, 0.0)
    return (drive + max(grav, 0.0)) / resist


def grip_force(th: float, load: float) -> float:
    """Inward force at each tip from a load hung on the claws (virtual work)."""
    def drop(t):                                # apex to tip, grows as the claws shut
        return apex_z(t) - float(rot(TIP, t)[1])
    return load * -d(drop, th) / (2 * d(tip_x, th))


@lru_cache(maxsize=None)
def profile(th: float) -> np.ndarray:
    """(r, z) of the linkage outline, pivot at 0; every layer taken at the full stack width."""
    whole: Any = unary_union([place(arm_outline(), th), place(arm_outline(), th, True),
                              link_at(th), link_at(th, True)])
    ring = np.asarray(whole.segmentize(0.2).exterior.coords)
    return np.c_[np.hypot(ring[:, 0], STACK / 2), ring[:, 1]]


@lru_cache(maxsize=1)
def socket() -> dict[str, float]:
    """Mouth sized so the elbows of the widest grip touch the cone just inside it."""
    slope = math.tan(math.radians(SOCK_HALF))
    e = rot((0, A), theta_for(GRIP_MAX_R))
    r_mouth = max(math.hypot(e[0] + RING * math.cos(a), STACK / 2)
                  + (SEAT_Z + RING * math.sin(a)) * slope
                  for a in np.linspace(0, math.pi / 2, 91))
    return {"r_mouth": r_mouth, "r_bore": BORE_R, "cone_h": (r_mouth - BORE_R) / slope}


def wall_z(r: np.ndarray) -> np.ndarray:
    """Highest z the socket allows at radius r (mouth at 0)."""
    so = socket()
    slope = math.tan(math.radians(SOCK_HALF))
    cone = (so["r_mouth"] - r) / slope
    return np.where(r <= so["r_bore"], TOP_Z, cone)


def seat(th: float) -> dict[str, float]:
    """Where the hook stops when pulled home, and which part of the linkage touches."""
    pr = profile(th)
    room = wall_z(pr[:, 0]) - pr[:, 1]
    i = int(np.argmin(room))
    z = float(room[i])
    e = rot((0, A), th)[1]
    return {"pivot_z": z, "apex_z": z + apex_z(th), "elbow_z": z + float(e),
            "touch_from_elbow": abs(float(pr[i, 1]) - float(e))}


def lock_slip(th: float) -> float:
    """How far a tip can open before the linkage meets the cone, with the apex held (mm).
    Opening moves the elbow out AND up, both into the wall."""
    apex = seat(th)["apex_z"]
    clr = 0.3                                   # hole play, two pins (0.1 mm each) and print error
    t = th
    while t < 80:
        t += 0.1
        pr = profile(round(t, 3))
        if np.max(pr[:, 1] + apex - apex_z(t) - wall_z(pr[:, 0])) > clr:
            break
    return tip_x(t) - tip_x(th)


def stress(th: float, load: float) -> dict[str, float]:
    """One arm (two plates) carries half the load at its tip plus the grip force."""
    n = grip_force(th, load)
    p = rot(TIP, th)
    m_pivot = abs(p[0]) * load / 2 + abs(p[1]) * n
    t = 2 * T
    b = 6.4                                     # pivot ring width
    i_net = t * (b ** 3 - HOLE_D ** 3) / 12
    link = load / 2 / math.cos(math.radians(th))
    # inside corner of the claw: tip force on the lever from the shank
    m_claw = math.hypot(load / 2, n) * (TIP[0] + W_ARM / 2)
    shank = min(arm_outline().intersection(LineString([(-20, z), (20, z)])).length
                for z in np.arange(-L_TIP + 4.0, -4.0, 0.25))
    m_shank = math.hypot(load / 2, n) * math.hypot(TIP[0] + SHANK_BOW, L_TIP - 4.0)
    pivot = math.hypot(link * 2, n)
    return {"arm": m_pivot * b / 2 / i_net, "claw": m_claw / (t * 4.5 ** 2 / 6),
            "shank": m_shank / (t * shank ** 2 / 6),
            "link": link / (T * min(2 * RING - HOLE_D, W_LINK)),
            "bearing": pivot / (2 * T * PIN_D),
            "pin_shear": pivot / 2 / (math.pi / 4 * PIN_D ** 2)}


def layer_clash(th: float) -> float:
    """Overlap of parts that share a layer, away from their common pin (mm2)."""
    arm_a, arm_b = place(arm_outline(), th), place(arm_outline(), th, True)
    link_a, link_b = link_at(th), link_at(th, True)
    # side layers: arm B with the links of arm A's elbow; center: the mirror image
    return max(arm_b.intersection(link_a).area, arm_a.intersection(link_b).area)


def extrude(poly, z0: float, t: float = T):
    import manifold3d as m3  # type: ignore[import-not-found]
    import trimesh
    poly = orient(poly, 1.0)                    # outside counter-clockwise, holes clockwise
    rings = [np.array(r.coords)[:-1] for r in (poly.exterior, *poly.interiors)]
    cs = m3.CrossSection(rings)
    mesh = m3.Manifold.extrude(cs, t).translate((0, 0, z0)).to_mesh()
    return trimesh.Trimesh(np.asarray(mesh.vert_properties)[:, :3], np.asarray(mesh.tri_verts))


def assembly(th: float, knob=False):
    """(name, color, mesh) list in the pivot frame, X open, Y stack, Z up."""
    import trimesh
    tf = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]])
    red, dark, pin = (0.80, 0.16, 0.14), (0.22, 0.24, 0.28), (0.75, 0.75, 0.78)
    arm, out = arm_outline(), []
    for k in (-1, 0):
        out.append(("arm A", red, extrude(place(arm, th), k * T)))
    for k in (-2, 1):
        out.append(("arm B", dark, extrude(place(arm, th, True), k * T)))
        out.append(("link A", dark, extrude(link_at(th), k * T)))
    out.append(("link B", red, extrude(link_at(th, True), -T)))
    e = rot((0, A), th)
    out.append(("spacer", pin, extrude(translate(spacer_outline(), -e[0], e[1]), 0.0)))
    for x, z in ((0, 0), (e[0], e[1]), (-e[0], e[1]), (0, apex_z(th))):
        c = trimesh.creation.cylinder(PIN_D / 2, STACK, sections=24)
        c.apply_translation((x, z, 0))
        out.append(("pin", pin, c))
    for _, _, m in out:
        m.apply_transform(tf)
    if knob:
        b = trimesh.creation.icosphere(3, KNOB_R)
        out.append(("knob", (0.85, 0.65, 0.2), b))
    return out


def write() -> None:
    for name, poly in (("cargo_hook_arm", arm_outline()), ("cargo_hook_link", link_outline()),
                       ("cargo_hook_spacer", spacer_outline())):
        extrude(poly, 0.0).export(STL_DIR / f"{name}.stl")
        print(f"wrote {name}.stl")


# --- figure ------------------------------------------------------------
RED, DARK, GREEN, GOLD, BLUE = "#c8291f", "#30343c", "#15924a", "#d9a636", "#1c3f94"


def _fill(ax, poly, color, z, dz):
    from matplotlib import patches
    for g in getattr(poly, "geoms", [poly]):
        xy = np.array(g.exterior.coords) + [0, dz]
        ax.add_patch(patches.Polygon(xy, closed=True, fc=color, ec="white", lw=0.7, zorder=z))


def _hook(ax, th, dz=0.0, line=22.0, slack=False):
    from matplotlib import patches
    arm = arm_outline()
    _fill(ax, link_at(th, True), RED, 3, dz)
    _fill(ax, place(arm, th), RED, 4, dz)
    _fill(ax, link_at(th), DARK, 5, dz)
    _fill(ax, place(arm, th, True), DARK, 6, dz)
    e = rot((0, A), th)
    az = apex_z(th)
    for x, z in ((0, 0), e, (-e[0], e[1]), (0, az)):
        ax.add_patch(patches.Circle((x, z + dz), PIN_D / 2, fc="#d5d8de", ec="black", lw=0.5,
                                    zorder=8))
    t = np.linspace(0, 1, 40)
    wob = 2.2 * np.sin(t * 9) * t if slack else 0 * t
    ax.plot(wob, az + dz + t * line, color=GREEN, lw=2.4, zorder=2)


def _knob(ax, zc):
    from matplotlib import patches
    ax.add_patch(patches.Circle((0, zc), KNOB_R, fc=GOLD, ec="black", lw=0.6, zorder=1))
    ax.add_patch(patches.Rectangle((-NECK_R, zc - 22), 2 * NECK_R, 18, fc=GOLD, ec="none",
                                   zorder=1))
    ax.add_patch(patches.Rectangle((-15, zc - 30), 30, 8, fc="#b9bdc6", ec="black",
                                   lw=0.6, zorder=1))


def _arrow(ax, x0, z0, x1, z1):
    ax.annotate("", (x1, z1), (x0, z0), zorder=9,
                arrowprops=dict(arrowstyle="-|>", color=BLUE, lw=2))


def socket_section(ax, th):
    from matplotlib import patches
    s, top = socket(), TOP_Z
    w = SOCKET_WALL
    for sg in (-1, 1):
        pts = [(s["r_mouth"], 0), (s["r_bore"], s["cone_h"]), (s["r_bore"], top), (1.0, top + 1.5),
               (2.2, top + EYELET), (s["r_bore"] + w, top + EYELET),
               (s["r_bore"] + w, s["cone_h"] + 1.0), (s["r_mouth"] + w, 1.4), (22, 1.4), (22, 0)]
        ax.add_patch(patches.Polygon([(sg * x, z) for x, z in pts], closed=True,
                                     fc="#8fa3bf", ec="black", lw=0.7, zorder=0))
    _hook(ax, th, dz=seat(th)["pivot_z"], line=14)


def draw() -> None:
    """Four positions and a 3-D view, to docs/figures/cargo_hook.png."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d import art3d  # type: ignore[import-untyped]

    fig = plt.figure(figsize=(15, 7.2), dpi=170)
    th_n, th_b = theta_for(NECK_R), theta_for(KNOB_R)
    titles = ["1. Lower it onto the knob\n(line going slack)", "2. The knob pushes the claws open",
              "3. Tension shuts the claws\nunder the knob",
              "4. Pulled home: the socket\nblocks opening"]
    axes = [fig.add_axes((0.01 + 0.185 * i, 0.04, 0.18, 0.92)) for i in range(4)]
    for ax, t in zip(axes, titles):
        ax.set_xlim(-24, 24)
        ax.set_ylim(-62, 56)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.text(0, 56, t, fontsize=12.5, ha="center", va="top")
    tip = rot(TIP, TH_CLOSED)[1]
    _hook(axes[0], TH_CLOSED, slack=True)
    slope = math.atan2(LEAD_DX, LEAD_DZ)
    _knob(axes[0], tip - KNOB_R / math.sin(slope))
    _arrow(axes[0], 15, 22, 15, 6)
    _hook(axes[1], th_b, slack=True)
    _knob(axes[1], rot(TIP, th_b)[1])
    _arrow(axes[1], -13, -40, -21, -40)
    _arrow(axes[1], 13, -40, 21, -40)
    _hook(axes[2], th_n)
    ball = knob_z(th_n)
    _knob(axes[2], ball)
    _arrow(axes[2], 8, 24, 8, 40)
    _arrow(axes[2], -24, -20, -17, -20)
    _arrow(axes[2], 24, -20, 17, -20)
    socket_section(axes[3], th_n)
    _knob(axes[3], ball + seat(th_n)["pivot_z"])
    axes[3].text(10, 13, "fairlead\n(section)", fontsize=9.5)
    axes[3].text(-23.5, -5, "belly skin", fontsize=9.5)
    ax3: Any = fig.add_axes((0.745, 0.04, 0.25, 0.84), projection="3d")
    light = np.array([0.4, -0.75, 0.55])
    light /= np.linalg.norm(light)
    tris, cols = [], []
    for _, c, m in assembly(th_n):
        tris.append(m.triangles)
        sh = 0.45 + 0.55 * np.clip(m.face_normals @ light, 0, 1)
        cols.append(np.clip(np.array(c)[None] * sh[:, None] * 1.25, 0, 1))
    pc = art3d.Poly3DCollection(np.vstack(tris), facecolors=np.vstack(cols), edgecolors="none")
    ax3.add_collection3d(pc)
    ax3.set_xlim(-22, 22)
    ax3.set_ylim(-22, 22)
    ax3.set_zlim(-36, 24)
    ax3.set_box_aspect((44, 44, 60), zoom=1.45)
    ax3.view_init(18, -58)
    ax3.axis("off")
    ax3.set_title("0.060 in stainless plates,\nfour 1/16 in pins", fontsize=12.5)
    fig.savefig(FIGURE)
    print("wrote", FIGURE)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--figure", action="store_true", help="also draw docs/figures/cargo_hook.png")
    args = ap.parse_args()
    fails: list[str] = []

    def check(ok: bool, text: str) -> None:
        print(("PASS  " if ok else "FAIL  ") + text)
        if not ok:
            fails.append(text)

    m, so = masses(), socket()
    th_ball, th_neck, th_max = (theta_for(r) for r in (KNOB_R, NECK_R, GRIP_MAX_R))
    print(f"hook {m['total']:.1f} g ({m['total'] / 28.3495:.2f} oz); arm {m['arm']:.2f} g, "
          f"link {m['link']:.2f} g; angles: shut {TH_CLOSED:.1f}, neck {th_neck:.1f}, "
          f"knob {th_ball:.1f}, widest {th_max:.1f} deg")
    clash = max(layer_clash(t) for t in np.arange(TH_CLOSED, th_max + 5, 1.0))
    check(clash < 0.01, f"motion: same-layer overlap {clash:.2f} mm2, shut to "
          f"{th_max + 5:.0f} deg")
    ths = np.arange(TH_CLOSED, th_ball, 0.5)
    om = [opening_margin(float(t)) for t in ths]
    check(min(om) > 1.5, f"opens on the knob under its own weight: worst margin {min(om):.2f} "
          f"at {ths[int(np.argmin(om))]:.1f} deg (friction {MU} ASSUMED)")
    knob = Point(0.0, knob_z(th_neck)).buffer(KNOB_R)
    foul = place(arm_outline(), th_neck).intersection(knob).area
    check(foul < 0.05, f"knob seated on the claws, arms clear of it: overlap {foul:.2f} mm2")
    wall = [arm_outline().intersection(LineString([(-20, z), (20, z)])).length
            for z in np.arange(-L_TIP + 4.0, -4.0, 0.25)]
    check(min(wall) > 3.0, f"narrowest shank {min(wall):.1f} mm")
    g = -d(potential, th_ball)
    print(f"      slack line, knob inside: gravity {'opens' if g > 0 else 'shuts'} the claws "
          f"({abs(g) * 1e-3 * G:.3f} N*mm)")
    room = -float(rot(TIP, th_ball)[1]) - 3.2 - 2 * KNOB_R
    check(room > 1.0, f"knob fits under the pivot: {room:.1f} mm spare below it as the claws shut")
    for half, name in ((NECK_R, "1/4 in neck"), (GRIP_MAX_R, "widest neck")):
        th = theta_for(half)
        n = grip_force(th, PAYLOAD_N)
        check(n > 0, f"{name}: tension shuts the claws, {n:.1f} N each side at 8 oz")
        slip = lock_slip(th)
        lip = KNOB_R - NECK_R
        check(slip < lip / 2, f"{name}: socket stops the claws after {slip:.2f} mm each side "
              f"({lip:.2f} mm would free the knob)")
        st = stress(th, SHED_HI)
        worst = max(st, key=lambda k: st[k])
        fos = min(SY / st[k] if k != "pin_shear" else 0.577 * SY / st[k] for k in st)
        check(fos > 2.0, f"{name}: factor {fos:.1f} on yield at {SHED_HI} N, highest {worst} "
              f"{st[worst]:.0f} MPa")
    n25 = PAYLOAD_N * N_SLUNG
    print(f"      8 oz at {N_SLUNG} g pulls {n25:.1f} N; clutch sheds by {SHED_HI} N")
    phi = math.degrees(math.atan(MU))
    check(SOCK_HALF > phi + 10, f"clean drop: socket half angle {SOCK_HALF:.0f} deg against a "
          f"{phi:.1f} deg friction angle, so the elbows cannot wedge")
    span = [float(t) for t in np.linspace(TH_CLOSED, th_max, 15)]
    apex = max(seat(t)["apex_z"] for t in span) + RING
    print(f"socket: mouth radius {so['r_mouth']:.2f}, cone {so['cone_h']:.2f} high at "
          f"{SOCK_HALF:.0f} deg half angle, bore radius {so['r_bore']:.2f} to {TOP_Z:.2f}, "
          f"eyelet to {TOP_Z + EYELET:.2f} mm above the belly's outside face")
    check(apex < TOP_Z - 0.5, f"apex tops out at {apex:.1f} mm, under the {TOP_Z} mm roof")
    grips = [t for t in span if t >= th_neck - 0.1]
    off = max(seat(t)["touch_from_elbow"] for t in grips)
    check(off <= RING, f"the elbows, not the links, touch the cone at every grip ({off:.1f} mm)")
    check(so["r_mouth"] + SOCKET_WALL <= KEEPOUT_R,
          f"socket radius {so['r_mouth'] + SOCKET_WALL:.1f}"
          f" inside the {KEEPOUT_R:.0f} mm reservation")
    for th, name in ((TH_CLOSED, "empty"), (th_neck, "on the knob")):
        low = seat(th)["pivot_z"] + place(arm_outline(), th).bounds[1]
        print(f"      stowed {name}: hook hangs {-low:.1f} mm ({-low / IN:.2f} in) below the belly")
    if args.write:
        write()
    if args.figure:
        draw()
    print("RESULT", "FAIL" if fails else "PASS")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
