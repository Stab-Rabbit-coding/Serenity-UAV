#!/usr/bin/env python3
"""nozzle64_f1_drive.py -- F1 nozzle drive: CM07, horn, link, bellcrank, push rod, ring ear.

WHY THIS EXISTS
---------------
Owner decision F1 (2026-11-22, `docs/THEME_N_DECISION_BRIEFS.md` brief F) moves the nozzle hinge to
the canonical petal root: the unison ring's ear moves to Z 164.25 mm and the closed gas load at the
ear rises x 1.28.  Owner direction with it: "add a bell crank or gear to the servo linkage to
provide more mechanical advantage".  A gear is a fixed ratio (at most 120 / 23.75 = 5.05:1,
~130 N per N.m at the ear) and a meshed gear holds the ring if the servo seizes (breaks KTD3
fail-open); a bellcrank phased near toggle reaches the ~400 N per N.m the CM07 needs to hold closed
on its continuous rating and keeps the push-only rod into the open cup.  This tool records and
checks the chosen bellcrank design, F1-B.

DESIGN PROVENANCE
-----------------
F1-B was found on 2026-11-22 by a two-stage search (output side: bellcrank pivot, axis, output arm
and phase, accepted when the rod follows the ear and pushes it toward closed (transmission
<= 60 deg) and stays >= 10 deg from dead centre; servo side: input arm and phase, horn length and
index, servo position) followed by a penalised hill climb requiring >= 20 deg from dead centre at
every joint and hardware-size clearance to the CM07 case.  The constants below are its result;
this tool re-solves the whole chain from them in closed form and re-checks every constraint.
Mesh-level verification
against the F1 assembly (pod, nozzle, ESC, leads, screws, A1 bays) is recorded in brief F's F1-B
section.

METHOD
  * Nacelle-local frame, starboard (duct axis +Z from the intake, az 270 = top).  Ring ear ball r 39
    at Z 164.25 (F1 pocket face 160.25 + 4.0), psi 292.5 (closed) -> 268.75 (open).
  * Each loop solved in closed form: |C + L (cos t u + sin t v) - P| = l is A cos t + B sin t = K.
  * Mechanical advantage by virtual work, F_ear / T_servo = |d theta / d psi| / r_ear.
  * Load: F1 design gas load at the ear (nozzle64_hinge_root_brief.loads(), calibrated 1-D model)
    + 2.0 N fail-open spring, x 1.5.  CM07: continuous 0.45 kgf.cm (7.4 V chart), stall 1.80 kgf.cm
    at 6.0 V, travel +/-60 deg (KST technical specification 2026-05, open-servo-core-secure
    hardware/CM07_Technical_Specifcation.pdf; not yet in REFERENCES.md, plan 2026-11-16-001 U2).
  * Envelope: every part inside the outer mould line (canonical shell + resized dorsal shroud, made
    from nacelle_nozzle_servo_64mm.scad nsv_outer()) less the 1.6 mm cover and 0.6 mm (CLR,
    2 x the SLS tolerance; was 1.0 until 2026-11-30), outside the
    36.4 mm pocket floor, forward of the nozzle housing face (only the rod enters the ear window).

  * Servo-to-ESC web (2026-12-05, Brief K K1): every servo cut, the lug pedestals and the moving
    sweep >= 2.6 mm from ESC A's rendered bay cut, as a distance (tools/mesh_field.py); it was an
    azimuth band until code review P1-2 / P2-1.  See WEB_ESC.

Usage:  /usr/bin/python3 tools/nozzle64_f1_drive.py [--json PATH] [--fig PATH] [--design JSON]
Example: /usr/bin/python3 tools/nozzle64_f1_drive.py --design docs/figures/brief_j/design_J1a.json
Needs:  OpenSCAD (manifold backend), numpy, scipy, trimesh, matplotlib.  ~2 min (the ESC field).

Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP (GitHub Stab-Rabbit-coding) -- owner direction.
AI note: Design and tool by Claude (Claude Opus 5.5, Anthropic), 2026-11-22, per AGENTS.md sec. 3.
         ENGINEERING REVIEW REQUIRED before any result is applied to hardware.
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""

from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

import numpy as np
import trimesh

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nozzle64_hinge_root_brief as hrb  # noqa: E402
from mesh_field import CAP  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
FIG = REPO / "docs" / "figures"
LBF = 4.448222
OZIN = 0.141612  # ozf.in per mN.m

# ── F1 geometry ────────────────────────────────────────────────────────────────────────────────
Z0N = 160.25  # F1 nozzle pocket face (hinge 175.25 - 15)
BR, BZ = 39.0, Z0N + 4.0
PSI_C, PSI_O = 292.5, 268.75
# CLR: moving parts to the cover's inner face.  Standoff audit (owner 2026-11-30): was 1.0 mm
# with no stated basis; now the running clearance used everywhere else in the drive, 0.6 mm =
# 2 x the SLS +/-0.3 mm design tolerance (docs/MATSPEC_SLS_PA_CF.md; NSV_CLR).
FLOOR, COVER, CLR = 36.4, 1.6, 0.6
CM07 = {
    "L": 20.5,
    "W": 7.5,
    "H": 19.0,
    "stub": 4.99,
    "lugs": 28.5,
    "lug_t": 1.2,
    "lug_top": 13.4,
}  # axial, radial, tangential; shaft 4.99 from the aft body end, on the centreline; lugs 28.5 over,
#  1.2 thick, top 13.4 above the base, Ø2 holes on 24.5 -- KST CM07 sheet 2026-05 [REF-ACT-006]
#  (was 4.5, an estimate; corrected 2026-11-28 from the published drawing, owner direction)
T_CONT, T_STALL6 = 0.45 * 0.0980665, 1.80 * 0.0980665  # N.m
SPRING, FS = 2.0, 1.5
F1_FLAP_L = 46.6

# NOTE (sprint close 2026-12-05): this DESIGN is the 2026-11-29 committed point (J0, lug Z 119.4).
# The search default is now --lug-z-min 116.6 (Brief K); Brief J's J1a is in
# docs/figures/brief_j/design_J1a.json.  DESIGN changes only on the owner's Brief J decision.
# ── F1-B (re-solved 2026-11-29) ──────────────────────────────────────────────────────────────
# Brief J option J1a, chosen by the owner 2026-12-06: re-solved by tools/nozzle64_f1b_search.py
# --lug-z-min 117.4 --keepout-extra 2.5 --seed 2 (2026-11-29; docs/figures/brief_j/design_J1a.json),
# re-checked under Brief K K1 at CLR 0.6 (servo-to-ESC web 3.01 mm >= 2.6).  The superseded
# committed drive (b55ce29c, Brief J's J0/J2): docs/figures/brief_j/nozzle_servo_f1b_params_J0.scad.
DESIGN = {
    "pivot_az_deg": 270.129282,
    "pivot_z_mm": 150.603384,
    "pivot_r_mm": 39.797887,  # +0.5 mm outboard (owner 2026-12-07): 2.0 mm pocket floor
    "out_arm_mm": 7.889546,
    "out_phase_rad": 4.126947,  # -0.05 rad (2026-12-07): ear transmission <= 60 deg
    "in_arm_mm": 7.881164,
    "in_offset_rad": -1.190575,
    "horn_mm": 7.120044,
    "horn_closed_rad": -0.855057,
    "servo_az_deg": 281.833605,
    "servo_shaft_z_mm": 136.911031,
}
N = 97


def er(az: float) -> np.ndarray:
    a = math.radians(az)
    return np.array([math.cos(a), math.sin(a), 0.0])


def et(az: float) -> np.ndarray:
    a = math.radians(az)
    return np.array([-math.sin(a), math.cos(a), 0.0])


EZ = np.array([0.0, 0.0, 1.0])


def solve_circle(C, u, v, L, P, lr, t0):
    d = C[None, :] - P
    A, B = d @ u, d @ v
    K = (lr**2 - np.sum(d * d, 1) - L**2) / (2 * L)
    R = np.hypot(A, B)
    if np.any(np.abs(K) > R):
        raise ValueError("loop does not close over the stroke")
    base, ac = np.arctan2(B, A), np.arccos(np.clip(K / R, -1, 1))
    w = lambda x: (x + math.pi) % (2 * math.pi) - math.pi  # noqa: E731
    br = base + ac if abs(w(base[0] + ac[0] - t0)) < abs(w(base[0] - ac[0] - t0)) else base - ac
    t = np.unwrap(br)
    return t - (t[0] - t0)


def gam(vel, d):
    """Angle between a joint's velocity and the link force line (90 deg = dead centre)."""
    vel = vel / np.linalg.norm(vel, axis=1)[:, None]
    d = d / np.linalg.norm(d, axis=1)[:, None]
    return np.degrees(np.arccos(np.clip(np.abs(np.sum(vel * d, 1)), 0, 1)))


def oml_grid() -> dict[str, np.ndarray]:
    with tempfile.TemporaryDirectory() as td:
        f = Path(td) / "oml.scad"
        f.write_text(
            f"use <{REPO}/airframe/openscad/nacelles/nacelle_nozzle_servo_64mm.scad>\n"
            "nsv_outer();\n"
        )
        out = Path(td) / "oml.stl"
        subprocess.run(
            ["openscad", "--backend=manifold", "-o", str(out), str(f)],
            check=True,
            capture_output=True,
        )
        m = trimesh.load_mesh(out)
    # Z from 100 (code review P2-7: the F1 lugs and cover start at Z 116-119; was 120)
    azs, zs = np.arange(200, 341, 1.0), np.arange(100, 200.1, 1.0)
    R = np.full((len(azs), len(zs)), np.nan)
    for j, az in enumerate(azs):
        a = math.radians(az)
        org = np.array([[90 * math.cos(a), 90 * math.sin(a), z] for z in zs])
        loc, ri, _ = m.ray.intersects_location(
            org, np.tile([-math.cos(a), -math.sin(a), 0.0], (len(zs), 1)), multiple_hits=False
        )
        for p, i in zip(loc, ri):
            R[j, i] = math.hypot(p[0], p[1])
    return {"azs": azs, "zs": zs, "R": R}


def solve(d: dict[str, float]) -> dict[str, Any]:
    psis = np.linspace(PSI_C, PSI_O, N)
    pr = np.radians(psis)
    B = np.stack([BR * np.cos(pr), BR * np.sin(pr), np.full(N, BZ)], 1)
    TC = np.stack([-np.sin(pr), np.cos(pr), np.zeros(N)], 1)
    C = d["pivot_r_mm"] * er(d["pivot_az_deg"]) + d["pivot_z_mm"] * EZ
    ax = er(d["pivot_az_deg"])  # radial pivot pin
    u = np.cross(ax, EZ)
    u /= np.linalg.norm(u)
    v = np.cross(ax, u)
    Lo, Li = d["out_arm_mm"], d["in_arm_mm"]
    p0 = d["out_phase_rad"]
    O0 = C + Lo * (math.cos(p0) * u + math.sin(p0) * v)
    l_rod = float(np.linalg.norm(O0 - B[0]))
    ph = solve_circle(C, u, v, Lo, B, l_rod, p0)
    Op = C + Lo * (np.cos(ph)[:, None] * u + np.sin(ph)[:, None] * v)
    off = d["in_offset_rad"]
    Ip = C + Li * (np.cos(ph + off)[:, None] * u + np.sin(ph + off)[:, None] * v)
    e_r = er(d["servo_az_deg"])
    S0 = (FLOOR + CM07["W"] / 2) * e_r + d["servo_shaft_z_mm"] * EZ
    h, t0 = d["horn_mm"], d["horn_closed_rad"]
    Hc = S0 + h * (math.cos(t0) * e_r + math.sin(t0) * EZ)
    l_link = float(np.linalg.norm(Ip[0] - Hc))
    th = solve_circle(S0, e_r, EZ, h, Ip, l_link, t0)
    H = S0 + h * (np.cos(th)[:, None] * e_r + np.sin(th)[:, None] * EZ)
    dth = np.gradient(th, pr)
    MA = np.abs(dth) / (BR / 1000)
    ur = (B - Op) / np.linalg.norm(B - Op, axis=1)[:, None]
    vO = -np.sin(ph)[:, None] * u + np.cos(ph)[:, None] * v
    vI = -np.sin(ph + off)[:, None] * u + np.cos(ph + off)[:, None] * v
    vH = -np.sin(th)[:, None] * e_r + np.cos(th)[:, None] * EZ
    return {
        "psis": psis,
        "ring": PSI_C - psis,
        "B": B,
        "TC": TC,
        "C": C,
        "ax": ax,
        "u": u,
        "v": v,
        "O": Op,
        "I": Ip,
        "H": H,
        "S0": S0,
        "th": th,
        "ph": ph,
        "MA": MA,
        "l_rod": l_rod,
        "l_link": l_link,
        "ur": ur,
        "monotonic": bool(np.all(dth > 0) or np.all(dth < 0)),
        "servo_sweep_deg": abs(math.degrees(th[-1] - th[0])),
        "bellcrank_sweep_deg": abs(math.degrees(ph[-1] - ph[0])),
        "ear_tx_deg": np.degrees(np.arccos(np.clip(np.sum(ur * TC, 1), -1, 1))),
        "dc_out": 90 - gam(vO, ur),
        "dc_in": 90 - gam(vI, H - Ip),
        "dc_horn": 90 - gam(vH, Ip - H),
    }


def loads(ring: np.ndarray) -> np.ndarray:
    ld = hrb.loads()
    f1 = ld["case"](F1_FLAP_L)
    th = np.array([s["theta"] for s in f1["stroke"]])
    fe = np.array([s["F_ear"] for s in f1["stroke"]]) * ld["cal_F"]
    return np.interp(ring, th, fe)


def in_box(p, S0, az_s, clr):
    r0 = math.hypot(S0[0], S0[1])
    x, y, z = p @ er(az_s), p @ et(az_s), p[..., 2]
    zs = S0[2]
    return (
        (x > r0 - CM07["W"] / 2 - clr)
        & (x < r0 + CM07["W"] / 2 + clr)
        & (y > -(1.5 + CM07["H"]) - clr)
        & (y < -1.5 + clr)
        & (z > zs - (CM07["L"] - CM07["stub"]) - clr)
        & (z < zs + CM07["stub"] + clr)
    )


def in_lugs(p, S0, az_s, clr):
    """CM07 mounting lugs: L-wise 'lugs' over, 'lug_t' thick in H, top 'lug_top' above the base
    (base at H = -(1.5 + H)), W wide radially, centred on the body.  Added 2026-11-29 (S5): the
    body-only box missed them, and the aft lug end sits 4 mm from the F1-B pivot."""
    r0 = math.hypot(S0[0], S0[1])
    x, y, z = p @ er(az_s), p @ et(az_s), p[..., 2]
    zc = S0[2] - (CM07["L"] - CM07["stub"]) + CM07["L"] / 2
    y1 = -(1.5 + CM07["H"]) + CM07["lug_top"]
    return (
        (x > r0 - CM07["W"] / 2 - clr)
        & (x < r0 + CM07["W"] / 2 + clr)
        & (y > y1 - CM07["lug_t"] - clr)
        & (y < y1 + clr)
        & (z > zc - CM07["lugs"] / 2 - clr)
        & (z < zc + CM07["lugs"] / 2 + clr)
    )


# Servo-to-ESC web (Brief K option K1; code review 2026-12-05 P1-2 / P2-1).  Until 2026-12-05 this
# was an azimuth band, KEEPOUT_AZ = (249, 298): the bare servo corners were tested against az 249
# (ESC A power bay's cover recess reaches az ~246.4 at r 43), so a search could report FEASIBLE
# while the measured web failed, and the lug pedestals, ~1 deg nearer ESC A than the case, were not
# tested at all.  It is now a DISTANCE on the render: ESC_BAYS' cut (esc_bay_cut(), F1) against
#   * the servo pocket (case box + CLR) and the lug envelope (+ CLR): cuts, web >= WEB_ESC;
#   * the lug pilot bores (dia PILOT_D): cuts, web >= WEB_ESC;
#   * the moving chain's swept capsules (part radius + CLR, as nsv_sweep(2 * NSV_CLR)) and the
#     bellcrank well (radius max(arm) + 2.5, nsv_drive_cuts()): cuts, web >= WEB_ESC;
#   * the lug PEDESTALS (material), held to the same WEB_ESC from their faces: the owner's
#     direction for this fix (2026-12-05: "2.6 mm web + CLR at each corner's radius, pedestals
#     included"); conservative, since pod material next to the ESC cut is itself wall.
# Only surface points inside the outer mould line count (outside the skin is air, not a web).
# The margin subtracts the distance-field error (tools/mesh_field.py) and the sampling
# half-diagonal, so it never over-reads.  tools/brief_j_measure.py (web_pass) stays the render
# gate on the whole cut set (it also sees the cover opening and the service wells).
WEB_ESC = 2.0 + 2 * 0.3  # mm: 2.0 land (AGENTS.md sec. 7, convention) + 2 x SLS +/-0.3 (MATSPEC)
WEB_H = 0.25  # mm, surface sampling pitch (margin subtracts the half-diagonal, 0.18 mm)
ESC_BOX = [[-32.0, -58.0, 100.0], [30.0, -26.0, 170.0]]  # field crop, nacelle frame


def servo_corners(S0, az_s) -> np.ndarray:
    """The 8 corners of the CM07 body box and the 8 of its lug plate, nacelle frame."""
    r0 = math.hypot(S0[0], S0[1])
    z0 = S0[2] - (CM07["L"] - CM07["stub"])
    zc, y1 = z0 + CM07["L"] / 2, -(1.5 + CM07["H"]) + CM07["lug_top"]
    boxes = [((r0 - CM07["W"] / 2, r0 + CM07["W"] / 2), (-(1.5 + CM07["H"]), -1.5),
              (z0, z0 + CM07["L"])),
             ((r0 - CM07["W"] / 2, r0 + CM07["W"] / 2), (y1 - CM07["lug_t"], y1),
              (zc - CM07["lugs"] / 2, zc + CM07["lugs"] / 2))]
    pts = [x * er(az_s) + y * et(az_s) + z * EZ
           for bx in boxes for x in bx[0] for y in bx[1] for z in bx[2]]
    return np.array(pts)


def _box_surface(lo, hi, h=WEB_H) -> np.ndarray:
    """Points on the faces of an axis box in its own frame, pitch <= h, edges included."""
    lo, hi = np.asarray(lo, float), np.asarray(hi, float)
    ax = [np.linspace(lo[i], hi[i], max(2, int(math.ceil((hi[i] - lo[i]) / h)) + 1))
          for i in range(3)]
    pts = []
    for i in range(3):
        j, k = [n for n in range(3) if n != i]
        A, B = np.meshgrid(ax[j], ax[k], indexing="ij")
        for c in (lo[i], hi[i]):
            P = np.zeros(A.shape + (3,))
            P[..., i], P[..., j], P[..., k] = c, A, B
            pts.append(P.reshape(-1, 3))
    return np.concatenate(pts)


def _to_nacelle(p, az_s) -> np.ndarray:
    """Servo frame (x radial at az_s, y tangential, z axial) -> nacelle frame."""
    return (p[:, :1] * er(az_s) + p[:, 1:2] * et(az_s) + p[:, 2:3] * EZ)


def web_groups(k: dict[str, Any], d: dict[str, float]) -> dict[str, tuple[np.ndarray, float]]:
    """{name: (points, offset)}: the web is distance(point) - offset."""
    az_s, S0 = d["servo_az_deg"], k["S0"]
    r0 = math.hypot(S0[0], S0[1])
    W, H, L = CM07["W"], CM07["H"], CM07["L"]
    z0 = S0[2] - (L - CM07["stub"])
    zc, y1 = z0 + L / 2, -(1.5 + H) + CM07["lug_top"]
    y_base = -(1.5 + H)
    y0 = y1 - CM07["lug_t"]
    c = CLR
    groups = {
        "servo pocket (case + CLR)": (_box_surface(
            [r0 - W / 2 - c, y_base - c, z0 - c], [r0 + W / 2 + c, -1.5 + c, z0 + L + c]), 0.0),
        "lug envelope (+ CLR)": (_box_surface(
            [r0 - W / 2 - c, y0 - c, zc - CM07["lugs"] / 2 - c],
            [r0 + W / 2 + c + 8.0, y1 + c, zc + CM07["lugs"] / 2 + c]), 0.0),
    }
    ped, pil = [], []
    for dz, on in zip((-12.25, 12.25), PEDESTALS):  # holes on 24.5 [REF-ACT-006]
        if not on:
            continue
        ext = PED_EXT_AFT if (NUT and dz > 0) else 0.0
        ped.append(_box_surface([FLOOR, min(y_base, y0 - BOSS_L), zc + dz - BOSS_D / 2],
                                [r0 + W / 2, y0, zc + dz + BOSS_D / 2 + ext]))
        if not NUT:
            pil.append(np.array([[r0, y0 - s, zc + dz] for s in np.linspace(0, PILOT_L, 9)]))
    if ped:
        groups["lug pedestals (material)"] = (np.concatenate(ped), 0.0)
    if pil:
        groups["lug pilots (dia 1.6)"] = (np.concatenate(pil), PILOT_D / 2)
    if NUT and PEDESTALS[1]:
        zh, ys = zc + 12.25, y0 - CLR - NUT_CEIL
        h, t_ = NUT_PLATE[0] / 2 + NUT_SLOT_CLR, NUT_PLATE[1] + 2 * NUT_SLOT_CLR
        groups["aft plate slot"] = (_box_surface([r0 - h, ys - t_, zh - h - CLR - 0.5],
                                                 [r0 + h, ys, zh + h]), 0.0)
        groups["aft sleeve bore (dia 2.9)"] = (np.array(
            [[r0, y0 - s, zh] for s in np.linspace(0, CLR + NUT_CEIL, 5)]), SLEEVE_BORE / 2)
        groups["aft screw hole (dia 2.2)"] = (np.array(
            [[r0, ys - t_ - s, zh] for s in np.linspace(0, 2.0, 5)]), SCREW_HOLE / 2)
    for g in groups:
        p, off = groups[g]
        groups[g] = (_to_nacelle(p, az_s), off)
    # moving chain, swept: horn 3.0, link 3.2, bellcrank 4.0, rod 3.2 (nsv_moving) + CLR
    caps = [(seg(S0[None].repeat(N, 0), k["H"]), 1.5), (seg(k["H"], k["I"]), 1.6),
            (np.concatenate([seg(k["C"][None].repeat(N, 0), k["O"]),
                             seg(k["C"][None].repeat(N, 0), k["I"])]), 2.0),
            (seg(k["O"], k["B"] - 1.8 * k["ur"], 10), 1.6)]
    for name, (p, rad) in zip(("horn", "link", "bellcrank arms", "push rod"), caps):
        groups[f"{name} sweep"] = (p, rad + CLR)
    # bellcrank well: cylinder r max(arm) + 2.5 on the radial pin axis, -1.5 .. +10.5
    Rw = max(d["out_arm_mm"], d["in_arm_mm"]) + 2.5
    th = np.radians(np.arange(0, 360, 5))
    hs = np.arange(-1.5, 10.51, WEB_H)
    ring = (np.cos(th)[:, None, None] * k["u"] + np.sin(th)[:, None, None] * k["v"]) * Rw
    well = k["C"] + ring + hs[None, :, None] * k["ax"]
    groups["bellcrank well"] = (well.reshape(-1, 3), 0.0)
    return groups


def esc_field():
    """Signed-distance field to the F1 ESC bay cut (render, cached per process)."""
    global _ESC_FIELD
    if _ESC_FIELD is None:
        from mesh_field import MeshField

        with tempfile.TemporaryDirectory() as td:
            f = Path(td) / "bay.scad"
            f.write_text("P64_NO_RENDER = 1;\n"
                         f"include <{REPO / 'airframe/openscad/nacelles'}"
                         "/nacelle_pod_64mm_tandem.scad>\n"
                         "$nsv_side = PYLON_SIDE;\nesc_bay_cut();\n")
            out = Path(td) / "bay.stl"
            subprocess.run(["openscad", "--backend=manifold", "-o", str(out), str(f),
                            "-D", "SWIRL_DIR=1", "-D", "PYLON_SIDE=1", "-D", "NACELLE_SIDE=1",
                            "-D", 'P64_NOZ_LAYOUT="F1"'],
                           check=True, capture_output=True, cwd=f.parent)
            _ESC_FIELD = MeshField(trimesh.load_mesh(out), ESC_BOX)
    return _ESC_FIELD


_ESC_FIELD = None


def esc_webs(k: dict[str, Any], d: dict[str, float], oml) -> dict[str, float | None]:
    """Smallest web (mm) from each servo group to the ESC bay cut, inside the OML, conservative."""
    fld = esc_field()
    out = {}
    for g, (p, off) in web_groups(k, d).items():
        r = np.hypot(p[:, 0], p[:, 1])
        p = p[r <= oml(p)]
        if len(p) == 0:
            continue
        dmin = float(np.min(fld(p)))
        # None = farther than the field's cap (mesh_field.CAP), i.e. not a governing web
        out[g] = None if dmin >= CAP else dmin - off - fld.err_mm - WEB_H / math.sqrt(2)
    return out


# Lug fastener (Brief J, 2026-11-29): an M2 heat-set insert (dia 3.2) breaks 0.2 mm into the case
# pocket (holes 2.0 mm past the body end, 0.6 mm case clearance), so the holes take a thread-forming
# M2 in a dia 1.6 pilot, 4 mm deep.  The pedestal envelope follows the fastener: pilot + 2.0 mm
# wall each side, pilot depth + 2.0 mm floor (AGENTS.md sec. 7).
PILOT_D, PILOT_L = 1.6, 4.0
# Which lug holes get a pedestal, (forward, aft): NSV_PEDESTALS.  J1a (1, 1); J2 (1, 0)
# (--pedestals).
PEDESTALS: tuple[int, ...] = (1, 1)
BOSS_D, BOSS_L = PILOT_D + 2 * 2.0, PILOT_L + 2.0
# Brief L option 1 (owner 2026-12-06), as built (NSV_LUG_RETENTION = "nut"): the forward lug has no
# screw (no tool access); the aft lug takes a #1-72 SHCS through a compression sleeve (bore dia 2.9,
# lug underside + CLR + 1.5 ceiling) into a 3.8 x 3.8 x 1.2 tapped steel plate in a slot (+0.3 per
# face, open toward the case), with a dia 2.2 hole 2 mm below.  The aft pedestal is 1.6 mm longer
# outboard.  These replace the pilots in the ESC web groups.
NUT = True
NUT_PLATE, NUT_CEIL, NUT_SLOT_CLR = (3.8, 1.2), 1.5, 0.3
SLEEVE_BORE, SCREW_HOLE, PED_EXT_AFT = 2.9, 2.2, 1.6


def in_bosses(p, S0, az_s, clr, ext_on=True):
    """The two lug-screw PEDESTALS: from the pocket floor (FLOOR) up to the lug's outer face,
    BOSS_D wide axially round each hole, and from the lug underside down the case side to the
    case's base face, so each one is anchored to the floor and carries a BOSS_L deep insert.
    Added 2026-11-29 (S5, Brief J): the aft hole of the re-solved F1-B landed in the link sweep,
    and a column hanging under the lug alone floats (no pod material there once the shroud stops
    refilling the pocket)."""
    r0 = math.hypot(S0[0], S0[1])
    x, y, z = p @ er(az_s), p @ et(az_s), p[..., 2]
    zc = S0[2] - (CM07["L"] - CM07["stub"]) + CM07["L"] / 2
    y0 = -(1.5 + CM07["H"]) + CM07["lug_top"] - CM07["lug_t"]  # lug underside
    y_base = -(1.5 + CM07["H"])
    out = np.zeros(np.shape(z), bool)
    for dz, on in zip((-12.25, 12.25), PEDESTALS):  # holes on 24.5 [REF-ACT-006]
        if not on:
            continue
        ext = PED_EXT_AFT if (NUT and dz > 0 and ext_on) else 0.0
        out |= ((x > FLOOR - clr) & (x < r0 + CM07["W"] / 2 + clr)
                & (y < y0 + clr) & (y > min(y_base, y0 - BOSS_L) - clr)
                & (z > zc + dz - BOSS_D / 2 - clr) & (z < zc + dz + BOSS_D / 2 + ext + clr))
    return out


def seg(a, b, n=8):
    t = np.linspace(0, 1, n)[:, None, None]
    return (a[None] + t * (b - a)[None]).reshape(-1, 3)


def plate_points(k: dict[str, Any], t: float = 3.0, w: float = 5.8) -> np.ndarray:
    """Point cloud of the printed bellcrank plate over the stroke: both arms, hub to ends, from the
    pivot face (W = 0) to W = t, and +/- w/2 across each arm in the U-V plane."""
    wv = np.cross(k["u"], k["v"])
    pts = []
    for tip in (k["O"], k["I"]):
        along = tip - k["C"][None]
        ln = np.linalg.norm(along, axis=1)[:, None]
        a_hat = along / ln
        across = np.cross(wv[None], a_hat)
        for f_ in np.linspace(0, 1, 9):
            for c_ in np.linspace(-w / 2, w / 2, 5):
                for h_ in np.linspace(0, t, 4):
                    pts.append(k["C"][None] + f_ * along + c_ * across + h_ * wv[None])
    return np.concatenate(pts)


def checks(k: dict[str, Any], grid: dict[str, np.ndarray], d: dict[str, float]) -> dict[str, Any]:
    def oml(p):
        az = np.degrees(np.arctan2(p[:, 1], p[:, 0])) % 360
        i = np.clip(np.round(az - grid["azs"][0]).astype(int), 0, len(grid["azs"]) - 1)
        j = np.clip(np.round(p[:, 2] - grid["zs"][0]).astype(int), 0, len(grid["zs"]) - 1)
        return grid["R"][i, j]

    C = np.repeat(k["C"][None], N, 0)
    body = np.concatenate([seg(C, k["O"]), seg(C, k["I"]), seg(k["H"], k["I"])])
    rod = seg(k["O"], k["B"] - 1.8 * k["ur"], 10)
    r_b, r_r = np.hypot(body[:, 0], body[:, 1]), np.hypot(rod[:, 0], rod[:, 1])
    in_win = rod[:, 2] > Z0N - 0.5
    raz = np.degrees(np.arctan2(rod[:, 1], rod[:, 0])) % 360
    off_t = et(d["servo_az_deg"])
    tt = np.linspace(0.15, 0.85, 6)[:, None, None]
    link = ((k["H"] + 1.2 * off_t)[None] * (1 - tt) + k["I"][None] * tt).reshape(-1, 3)
    groups = {
        "link rod (r 0.8 + 0.6)": (link, 1.4),
        "input ball link (2.3 + 0.6)": (k["I"], 2.9),
        "output ball link (2.3 + 0.6)": (k["O"], 2.9),
        "push rod (1.0 + 0.6)": (rod, 1.6),
        # Ø5.8 ends / Ø6.1 hub since the 2026-12-06 F1-B review fix (2.0 mm boss walls)
        # the printed 3 mm plate (outboard of the pivot along W = U x V), sampled through its
        # thickness and across the Ø5.8 end width in the arm plane, + CLR 0.6 (2026-12-07; the
        # isotropic 2.9 mm sphere reached inward past the plate's real inner face)
        "bellcrank plate (+ 0.6)": (plate_points(k), 0.6),
        "pivot boss (3.05 + 0.6)": (k["C"][None], 3.65),
    }
    case = {
        g: int(np.sum(in_box(p, k["S0"], d["servo_az_deg"], c)
                      | in_lugs(p, k["S0"], d["servo_az_deg"], c)))
        for g, (p, c) in groups.items()
    }
    # Gate on the pedestals without the aft extension: the SCAD trims the extension with
    # nsv_sweep_tight() (2 x CLR + 1.45 pad), so samples inside it are cut away, not clashes.  The
    # extension's count is reported for information; the render-measured slot end wall (Brief L,
    # 1.88-2.2 mm) is the check that the trim left the plate slot closed.
    bosses = {
        g: int(np.sum(in_bosses(p, k["S0"], d["servo_az_deg"], c, ext_on=False)))
        for g, (p, c) in groups.items()
    }
    bosses_ext = {
        g: int(np.sum(in_bosses(p, k["S0"], d["servo_az_deg"], c))) - bosses[g]
        for g, (p, c) in groups.items()
    }
    return {
        "inside_skin_and_cover": bool(
            np.all(r_b <= oml(body) - COVER - CLR) and np.all(r_r <= oml(rod) - COVER - CLR)
        ),
        "outside_pocket_floor": bool(np.all(r_b >= FLOOR + 0.2) and np.all(r_r >= FLOOR + 0.2)),
        "forward_of_housing": bool(np.all(body[:, 2] <= Z0N - 1.75)),
        "rod_only_in_ear_window": bool(
            not np.any(in_win & ((raz < PSI_O - 8) | (raz > PSI_C + 8) | (r_r > 42.0)))
        ),
        # aft-most of the body and the lugs (lugs run (lugs - L) / 2 past each body end)
        "servo_aft_face_to_housing_mm": float(
            Z0N - max(k["S0"][2] + CM07["stub"],
                      servo_corners(k["S0"], d["servo_az_deg"])[:, 2].max())
        ),
        "aft_pedestal_extension_trimmed_samples": bosses_ext,
        "esc_web_mm": (webs := esc_webs(k, d, oml)),
        "esc_web_margin_mm": float(min(v for v in webs.values() if v is not None) - WEB_ESC),
        "case_clearance_violations": case,
        "boss_clearance_violations": bosses,
        "push_only": bool(np.all(np.sum(k["ur"] * k["TC"], 1) > 0)),
        "min_skin_margin_mm": float(
            min(np.min(oml(body) - COVER - r_b), np.min(oml(rod) - COVER - r_r))
        ),
    }


def forces(k: dict[str, Any], gas: np.ndarray) -> dict[str, np.ndarray]:
    """Design-load forces through the chain (no 1.5 factor), statics by moment arms."""
    F_ear = SPRING + gas
    cos_ear = np.sum(k["ur"] * k["TC"], 1)
    F_rod = F_ear / cos_ear
    arm = lambda P, d_, C, a: np.abs(np.sum(np.cross(P - C, d_) * a, 1))  # noqa: E731
    M_bc = F_rod * arm(k["O"], k["ur"], k["C"], k["ax"])
    ul = (k["I"] - k["H"]) / np.linalg.norm(k["I"] - k["H"], axis=1)[:, None]
    F_link = M_bc / arm(k["I"], ul, k["C"], k["ax"])
    T = F_ear / k["MA"]
    return {"F_ear": F_ear, "F_rod": F_rod, "F_link": F_link, "M_bc_Nmm": M_bc, "T_Nm": T}


def figure(k, f, gas, path: Path) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axs = plt.subplots(1, 3, figsize=(19, 5.8))
    a = axs[0]
    for i, (ls, lab) in ((0, ("-", "closed")), (N - 1, ("--", "open"))):
        pts = [
            ("servo shaft", k["S0"]),
            ("horn", k["H"][i]),
            ("link", k["I"][i]),
            ("pivot", k["C"]),
            ("arm", k["O"][i]),
            ("ear ball", k["B"][i]),
        ]
        zz = [p[1][2] for p in pts]
        ss = [
            math.radians(math.degrees(math.atan2(p[1][1], p[1][0])) % 360) * 40.0 for p in pts
        ]  # arc at r 40
        a.plot(zz, ss, ls, color="k", lw=2, marker="o", label=f"chain, {lab}")
    a.plot(
        k["B"][:, 2],
        np.radians(k["psis"]) * 40.0,
        color="tab:blue",
        lw=3,
        alpha=0.5,
        label="ear path",
    )
    i = 0
    for P, Q, nm, col, F in (
        (k["O"][i], k["B"][i], "rod", "tab:blue", f["F_rod"][i]),
        (k["H"][i], k["I"][i], "link", "tab:green", f["F_link"][i]),
    ):
        d_ = (Q - P) / np.linalg.norm(Q - P)
        s0 = math.radians(math.degrees(math.atan2(Q[1], Q[0])) % 360) * 40.0
        s1 = math.radians(math.degrees(math.atan2(Q[1] + d_[1], Q[0] + d_[0])) % 360) * 40.0
        sc = 0.15 * F
        a.annotate(
            "",
            xy=(Q[2] + sc * d_[2], s0 + sc * (s1 - s0)),
            xytext=(Q[2], s0),
            arrowprops=dict(arrowstyle="-|>", color=col, lw=2),
        )
        a.text(
            Q[2] + sc * d_[2],
            s0 + sc * (s1 - s0),
            f" {nm} {F / LBF:.2f} lbf ({F:.1f} N)",
            color=col,
            fontsize=8,
        )
    a.axvline(Z0N, color="0.5", ls=":")
    a.text(Z0N + 0.3, 182, "nozzle housing face", fontsize=7, rotation=90)
    a.set_xlabel("Z (mm) from the intake face")
    a.set_ylabel("circumferential position at r 40 mm (mm of arc from az 0)")
    a.set_title(
        "Chain, top view unrolled: closed (solid), open (dashed);\nforces at closed, design load",
        fontsize=10,
        loc="left",
    )
    a.legend(fontsize=8)
    a.grid(alpha=0.3)
    b = axs[1]
    sv = np.degrees(np.abs(k["th"] - k["th"][0]))
    need_c = FS * (SPRING + gas) / T_CONT
    need_s = FS * (SPRING + gas) / T_STALL6
    b.semilogy(sv, k["MA"], color="tab:red", lw=2, label="F1-B advantage (virtual work)")
    b.semilogy(sv, need_c, "k--", label="needed, CM07 continuous (x1.5)")
    b.semilogy(sv, need_s, color="0.5", ls="-.", label="needed, CM07 stall 6 V (x1.5)")
    b.set_xlabel("servo rotation from the closed command (deg)")
    b.set_ylabel("ear force per servo torque (N per N.m)")
    b.set_title("Mechanical advantage along the stroke", fontsize=10, loc="left")
    b.grid(alpha=0.3, which="both")
    b.legend(fontsize=8)
    c = axs[2]
    c.plot(
        sv, f["T_Nm"] * 1000 * OZIN * FS, color="tab:red", lw=2, label="servo torque needed x1.5"
    )
    c.axhline(T_CONT * 1000 * OZIN, color="k", ls="--", label="CM07 continuous 0.45 kgf.cm")
    c.axhline(T_STALL6 * 1000 * OZIN, color="0.5", ls="-.", label="CM07 stall 1.80 kgf.cm, 6.0 V")
    c2 = c.twinx()
    for key, col, lab in (
        ("F_link", "tab:green", "link"),
        ("F_rod", "tab:blue", "rod"),
        ("F_ear", "k", "ear push"),
    ):
        c2.plot(sv, f[key] / LBF, color=col, lw=1, alpha=0.7, label=f"{lab} force (lbf)")
    c.set_xlabel("servo rotation from the closed command (deg)")
    c.set_ylabel("torque (ozf.in)")
    c2.set_ylabel("force (lbf)")
    c.set_title(
        "Servo torque and chain forces (design load, full throttle, V_NE)", fontsize=10, loc="left"
    )
    c.legend(fontsize=8, loc="upper left")
    c2.legend(fontsize=8, loc="upper right")
    c.grid(alpha=0.3)
    fig.suptitle(
        "F1-B nozzle drive: KST CM07 + radial-pin bellcrank + push rod into the open cup "
        "(starboard; analytical, unreviewed)",
        fontsize=12,
    )
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(path, dpi=105)
    plt.close(fig)


SCAD_OUT = REPO / "airframe" / "openscad" / "nacelles" / "nozzle_servo_f1b_params.scad"


def write_scad(k: dict[str, Any], d: dict[str, float], path: Path) -> None:
    """Emit the F1-B chain for nacelle_nozzle_servo_64mm.scad (NF1_*, same roles as NSL_*).

    Angles are tabulated against the ring fraction f (0 closed .. 1 open) from the closed-form
    solve, so the SCAD sweep follows the real (non-linear) bellcrank and horn maps.
    """
    v3 = lambda p: "[" + ", ".join(f"{x:.4f}" for x in p) + "]"  # noqa: E731
    idx = np.linspace(0, N - 1, 9).round().astype(int)
    fr = np.abs((k["psis"][idx] - PSI_C) / (PSI_O - PSI_C))
    tab = lambda a: "[" + ", ".join(  # noqa: E731
        f"[{f:.4f}, {math.degrees(x):.3f}]" for f, x in zip(fr, a[idx])) + "]"
    lines = [
        "// GENERATED by tools/nozzle64_f1_drive.py --scad -- do not edit by hand.",
        "// F1-B nozzle drive (Brief F / F1-B), nacelle-local starboard frame; same roles as the",
        "// NSL_* (L1) parameters in nozzle_servo_linkage_64_params.scad.",
        "// Read when P64_NOZ_LAYOUT = \"F1\".",
        f"NF1_B_R = {BR}; NF1_B_Z = {BZ};",
        f"NF1_PSI_CLOSED = {PSI_C}; NF1_PSI_OPEN = {PSI_O};",
        f"NF1_C = {v3(k['C'])};  NF1_C_AZ = {d['pivot_az_deg']:.4f}; "
        f"NF1_C_R = {d['pivot_r_mm']:.4f};",
        f"NF1_U = {v3(k['u'])};  NF1_V = {v3(k['v'])};",
        f"NF1_L_OUT = {d['out_arm_mm']:.4f}; NF1_L_IN = {d['in_arm_mm']:.4f}; "
        f"NF1_L_ROD = {k['l_rod']:.4f}; NF1_LINK = {k['l_link']:.4f};",
        f"NF1_PHI_CLOSED = {math.degrees(k['ph'][0]):.3f}; "
        f"NF1_PHI_OPEN = {math.degrees(k['ph'][-1]):.3f};",
        f"NF1_ARM_OFFSET = {math.degrees(d['in_offset_rad']):.3f};   "
        "// input arm angle - output arm angle",
        f"NF1_SHAFT = {v3(k['S0'])};  NF1_SHAFT_AZ = {d['servo_az_deg']:.4f};",
        f"NF1_HORN = {d['horn_mm']:.4f}; NF1_SERVO_SWEEP = {k['servo_sweep_deg']:.2f};",
        f"NF1_TH_CLOSED = {math.degrees(k['th'][0]):.3f}; "
        f"NF1_TH_OPEN = {math.degrees(k['th'][-1]):.3f};",
        f"NF1_PHI_TAB = {tab(k['ph'])};",
        f"NF1_TH_TAB = {tab(k['th'])};",
        "NF1_SERVO_SIDE = -1;   // body on the -az side of the horn plane (tool in_box)",
        f"NF1_SERVO = [{CM07['L']}, {CM07['W']}, {CM07['H']}];   // KST CM07 L x W x H",
        f"NF1_SERVO_LUGS = [{CM07['lugs']}, {CM07['lug_t']}, {CM07['lug_top']}];  "
        "// over-length, thickness, top above base [REF-ACT-006]",
        f"NF1_FLOOR = {FLOOR}; NF1_Z0N = {Z0N};",
    ]
    path.write_text("\n".join(lines) + "\n")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--json", type=Path)
    ap.add_argument("--scad", type=Path, nargs="?", const=SCAD_OUT,
                    help=f"write the F1-B SCAD parameters (default {SCAD_OUT.name})")
    ap.add_argument("--fig", type=Path, default=FIG / "nozzle64_f1_drive.png")
    ap.add_argument("--design", type=Path,
                    help="check a candidate instead of DESIGN: a JSON file with a 'design' object "
                         "(e.g. docs/figures/brief_j/design_J1a.json)")
    ap.add_argument("--pedestals", default="1,1",
                    help="lug pedestals fitted, forward,aft (NSV_PEDESTALS): J1a 1,1; J2 1,0")
    a = ap.parse_args(argv)
    global PEDESTALS
    PEDESTALS = tuple(int(x) for x in a.pedestals.split(","))
    design = json.loads(a.design.read_text())["design"] if a.design else DESIGN
    k = solve(design)
    gas = loads(k["ring"])
    req = FS * (SPRING + gas)
    cont, stall = k["MA"] * T_CONT / req, k["MA"] * T_STALL6 / req
    f = forces(k, gas)
    ck = checks(k, oml_grid(), design)
    if a.scad:
        write_scad(k, design, a.scad)
    j = int(np.argmax(cont < 1.0)) if np.any(cont < 1.0) else N - 1
    res = {
        "design": design,
        "rod_mm": k["l_rod"],
        "link_mm": k["l_link"],
        "servo_sweep_deg": k["servo_sweep_deg"],
        "bellcrank_sweep_deg": k["bellcrank_sweep_deg"],
        "monotonic": k["monotonic"],
        "MA_closed": float(k["MA"][0]),
        "MA_min": float(k["MA"].min()),
        "MA_open": float(k["MA"][-1]),
        "cont_margin_closed": float(cont[0]),
        "cont_margin_open": float(cont[-1]),
        "cont_margin_min": float(cont.min()),
        "stall6_margin_min": float(stall.min()),
        "continuous_hold_to_ring_deg": float(k["ring"][j]),
        "continuous_window_servo_deg": float(abs(math.degrees(k["th"][j] - k["th"][0]))),
        "dead_centre_margin_deg": {
            "output arm": float(k["dc_out"].min()),
            "input arm": float(k["dc_in"].min()),
            "horn": float(k["dc_horn"].min()),
        },
        "ear_transmission_max_deg": float(k["ear_tx_deg"].max()),
        "forces_closed": {kk: float(v[0]) for kk, v in f.items()},
        "forces_peak": {kk: float(np.max(v)) for kk, v in f.items()},
        "checks": ck,
    }
    figure(k, f, gas, a.fig)
    if a.json:
        a.json.write_text(json.dumps(res, indent=1))
    print(
        f"F1-B: rod {k['l_rod']:.2f} mm, link {k['l_link']:.2f} mm, "
        f"servo sweep {k['servo_sweep_deg']:.1f} deg "
        f"(bellcrank {k['bellcrank_sweep_deg']:.1f}), monotonic {k['monotonic']}"
    )
    print(
        f"MA closed {res['MA_closed']:.0f} / min {res['MA_min']:.0f} / "
        f"open {res['MA_open']:.0f} N per N.m"
    )
    print(
        f"continuous margin over x1.5: closed {cont[0]:.2f}, open {cont[-1]:.2f}, "
        f"worst {cont.min():.2f} "
        f"(holds to ring {res['continuous_hold_to_ring_deg']:.1f} deg = servo "
        f"{res['continuous_window_servo_deg']:.0f} deg); 6 V stall worst {stall.min():.2f}"
    )
    print(
        "dead-centre margins (deg):",
        {kk: round(v, 1) for kk, v in res["dead_centre_margin_deg"].items()},
        f"ear transmission max {res['ear_transmission_max_deg']:.1f} deg",
    )
    print("forces closed:", {kk: round(v, 3) for kk, v in res["forces_closed"].items()})
    print("forces peak:", {kk: round(v, 3) for kk, v in res["forces_peak"].items()})
    print("checks:", ck)
    ok = (
        k["monotonic"]
        and k["servo_sweep_deg"] <= 115.0
        and cont[0] >= 1
        and cont[-1] >= 1
        and stall.min() >= 1
        and min(res["dead_centre_margin_deg"].values()) >= 20.0
        and res["ear_transmission_max_deg"] <= 60.0
        and ck["inside_skin_and_cover"]
        and ck["outside_pocket_floor"]
        and ck["forward_of_housing"]
        and ck["rod_only_in_ear_window"]
        and ck["push_only"]
        and not any(ck["case_clearance_violations"].values())
        and not any(ck["boss_clearance_violations"].values())
        and ck["servo_aft_face_to_housing_mm"] >= 2.0
        and ck["esc_web_margin_mm"] >= 0.0
    )
    print(f"wrote {a.fig} -> {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 2


if __name__ == "__main__":
    sys.exit(main())
