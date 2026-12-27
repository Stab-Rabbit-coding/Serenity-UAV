#!/usr/bin/env python3
"""brief_h5_pack_access.py -- numbers for Brief H5: how the battery packs get into the head.

Hull frame, mm: X + port, Y + aft, Z + dorsal.  What it does:
  1. Roof way: which roof opening lets a 116 x 38.5 mm pack lift out (Y-Z search with tilt).
  2. Belly way: which placed boxes must come out before a pack can pass (X-Y-Z-tilt search on a
     3 x 4 x 3 mm x 6 deg grid, boxes as the duct layout tool prints them, plain-box hull walls).
  3. Crash loads on the hull from Y 172 to 292: 79.4 g (plan 2026-10-26-001 R7) times 1.5, ledger
     masses.  Stresses come from tools/brief_h5_fe.py, which must have been run first.
  4. Mass and CG of each option; pack hold-down load.
  5. Belly panel fasteners: screws instead of quarter turns.
Stud, strap, plug and screw masses are ASSUMED or ESTIMATE (marked).
Needs airframe/stls/fuselage/head_cargo_shell24_2mm_merged.stl (extract its .stl.tar.gz).

Usage:   python3 tools/brief_h5_pack_access.py      (about 60 s; writes docs/figures/brief_h5.json)
Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP
AI note: Written by Claude Opus 5.6 (Anthropic) under the author's direction, 2026-12-27.
         ENGINEERING REVIEW REQUIRED.
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""
from __future__ import annotations

import json
import math
import sys
from collections import deque
from pathlib import Path

import numpy as np
import trimesh
from scipy import ndimage as nd
from shapely import affinity, prepare
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import belly_panel_fastener_fit as bp  # noqa: E402
from belly_panel_fastener_load import F_LINE_BREAK, per_fastener  # noqa: E402
from fdm_materials import design  # noqa: E402

HULL = ROOT / "airframe/stls/fuselage/head_cargo_shell24_2mm_merged.stl"
LEDGER = ROOT / "current-specification/auw_ledger.json"
OUT = ROOT / "docs/figures/brief_h5.json"
IN, LBF, G, OZ = 25.4, 4.44822, 9.80665e-3, 28.3495
PACK_L, PACK_H, PACK_W, PACKS_G = 116.0, 38.5, 34.0, 653.4
TRAY_Y0, TRAY_Y1, TRAY_Z0, TRAY_TOP = 172.0, 292.0, 170.5, 211.5
PIVOT_Y = 339.4
HATCHES = {"one": (-3.5, 38.0, 171.0, 296.0),    # seam X0 X1 Y0 Y1: one pack wide, port side
           "full": (-38.0, 38.0, 171.0, 296.0)}  # both packs wide
LIP = 3.0                                     # land inside the seam: packs lift out between lips
PLUG_G, PLUG_Y = (91.6, 176.0), 164.5         # arming plug as drawn; one row of contacts, moved
SLED_G, CEIL_G = 11.4, 18.8                  # tray sleds; tray ceiling (tray mesh above Z 211.5)
STRAP_G = 10.0                                # ESTIMATE, removable tray lid, one pack wide
TRIM_Y = 640.0                                # rear-cone ballast provision (R34)
N_G, FS_ULT = 79.4, 1.5
S_ALLOW = design("tensile_ult_mpa")           # build-axis value, 0.5 knockdown ASSUMED
STUD_G = 2.0                                  # ASSUMED, no stud mass on the Camloc sheet
FASTENER_G = STUD_G + bp.REC_G + 0.02 * 453.592 / 100.0
SCREW_G, NUT_G = 0.6, 0.7                     # ESTIMATE, #4-40 x 3/8 in steel and locknut
# Placed boxes (tools/cargo_duct_layout_fit.py, 2026-12-27): X0 X1 Y0 Y1 Z0 Z1
BOXES = {"Flight Engineer power box": (-27, 28, 318, 375, 163, 208),
         "Flight Engineer logic box": (-9, 9, 378, 418, 169, 229),
         "RCS gateway": (-17, 8.5, 322, 371, 210.4, 224),
         "RCS servo 1": (-21, -9.5, 308, 333, 102, 130.5),
         "RCS servo 3": (-7, 18, 308, 319.5, 88, 116.5)}


def section(hull: trimesh.Trimesh, y: float):
    """Hull cross section in (X, Z) at station y."""
    path, tf = hull.section([0, 1, 0], [0, y, 0]).to_2D()

    def ring(c):
        c = np.asarray(c)
        p = np.c_[c, np.zeros(len(c)), np.ones(len(c))] @ tf.T
        return p[:, [0, 2]]
    return unary_union([Polygon(ring(q.exterior.coords), [ring(i.coords) for i in q.interiors])
                        .buffer(0) for q in path.polygons_full])


def lift_out(y_open: float, y_end: float = 296.0) -> int | None:
    """Largest-needed tilt (deg) to lift a pack from the tray through an opening that starts at
    y_open, with the arming socket or roof (underside Z 214.4) forward of it.  None: no way out."""
    solid = unary_union([box(160, 140, 172, 215), box(100, 214.4, y_open, 262),
                         box(y_end, 210, 330, 235), box(160, 140, 330, 171)])
    prepare(solid)
    p0 = box(173, 172, 173 + PACK_L, 172 + PACK_H)
    turned = {t: affinity.rotate(p0, t, origin=(173, 172)) for t in range(0, 91, 3)}
    for cap in (0, 9, 18, 27, 36, 45, 60, 90):
        seen = {(0, 0, 0)}
        todo = deque(seen)
        while todo:
            y, z, t = todo.popleft()
            if turned[t].bounds[1] + z > 262:
                return cap
            for a, b, c in ((2, 0, 0), (-2, 0, 0), (0, 2, 0), (0, -2, 0), (0, 0, 3), (0, 0, -3)):
                n = (y + a, z + b, t + c)
                if (n not in seen and 0 <= n[2] <= cap and abs(n[0]) < 60 and 0 <= n[1] < 120
                        and not affinity.translate(turned[n[2]], n[0], n[1]).intersects(solid)):
                    seen.add(n)
                    todo.append(n)
    return None


def belly_way() -> dict[str, bool]:
    """Can a pack go from the tray to below the belly opening with the named boxes taken out?"""
    import cargo_duct_layout_fit as cdl
    xs, ys = np.arange(-42, 43, 3.0), np.arange(170, 432, 4.0)
    zs, ts = np.arange(30, 230, 3.0), np.deg2rad(np.arange(-90, 91, 6))
    # half a millimeter a side is given to the pack, so a "no" is not a grid artifact
    hl, hh, hw = PACK_L / 2 - 0.5, PACK_H / 2 - 0.5, PACK_W / 2 - 0.25

    def clear(o) -> np.ndarray:
        x0, x1, y0, y1, z0, z1 = o
        gy, gz, t = np.meshgrid(ys - (y0 + y1) / 2, zs - (z0 + z1) / 2, ts, indexing="ij")
        by, bz, c, s = (y1 - y0) / 2, (z1 - z0) / 2, np.cos(t), np.sin(t)
        hit = ((abs(gy) < by + hl * abs(c) + hh * abs(s))
               & (abs(gz) < bz + hl * abs(s) + hh * abs(c))
               & (abs(gy * c + gz * s) < hl + by * abs(c) + bz * abs(s))
               & (abs(gz * c - gy * s) < hh + by * abs(s) + bz * abs(c)))
        in_x = (xs + hw > x0) & (xs - hw < x1)
        return ~(in_x[:, None, None, None] & hit[None])

    def way(obstacles) -> bool:
        free = np.logical_and.reduce([clear(o) for o in obstacles])
        lab, _n = nd.label(free)
        at = lab[abs(xs - 18).argmin(), abs(ys - 231).argmin(), abs(zs - 191).argmin(),
                 len(ts) // 2]
        out = lab[:, (ys > 298) & (ys < 424), 0]
        return bool(at and (out == at).any())
    walls = [(-60, 60, 140, 292, 60, 170.5), (-60, 60, 140, 292, 211.5, 280),
             (-60, 60, 140, 298, 60, 92), (-60, 60, 424, 470, 60, 92),
             (-90, 90, 292, 330, 214, 280), (-90, 90, 330, 470, 229, 280),
             (-60, 60, 140, 172, 60, 280),
             (37.2, 60, 140, 292, 60, 280), (-60, -37.2, 140, 292, 60, 280),
             (39.5, 90, 298, 424, 60, 92), (-90, -39.5, 298, 424, 60, 92),
             (60, 95, 292, 470, 60, 280), (-95, -60, 292, 470, 60, 280),
             (-90, 90, 440, 470, 60, 280)]
    kept = {q.name: (q.x0, q.x1, q.y0, q.y1, q.z0, q.z1) for q in cdl.kept_boxes()
            if "observer" not in q.name}           # Observer and winch leave with the panel
    kept |= BOXES
    pwr, log, gw, n4 = ("Flight Engineer power box", "Flight Engineer logic box", "RCS gateway",
                        "node N4 FC3")
    cases = {"hull walls only (control)": tuple(kept), "nothing": (), "power box": (pwr,),
             "power, logic, gateway": (pwr, log, gw), "power, logic, node N4": (pwr, log, n4),
             "power, gateway, node N4": (pwr, gw, n4),
             "power, logic, gateway, node N4": (pwr, log, gw, n4)}
    return {k: way(walls + [v for n, v in kept.items() if n not in out])
            for k, out in cases.items()}


def crash_loads(hull: trimesh.Trimesh, rows: list[dict]) -> list[dict]:
    """Ultimate shear, bending and side-crash twist carried by the hull at stations by the packs."""
    ys = np.arange(5.0, 435.0, 10.0)
    area = np.array([section(hull, y + 0.013).area for y in ys])
    shell = next(r["mass_g"] for r in rows if r["ref"] == "PRINT-HEAD-CARGO-ONEPIECE")
    items = [(r["mass_g"], r["cg"][1], r["cg"][2]) for r in rows
             if r["ref"] != "PRINT-HEAD-CARGO-ONEPIECE" and not r["ref"].startswith("BATT-6S")]
    items += [(shell * a / area.sum(), y, 180.0) for y, a in zip(ys, area)]
    items += [(PACKS_G / 24, y, 191.0) for y in np.linspace(174.5, 289.5, 24)]
    n, out = FS_ULT * N_G * G, []
    for y in range(172, 293, 10):
        fwd = [(m, y - yy, z) for m, yy, z in items if yy < y]
        g = section(hull, y + 0.013).difference(box(-38, 214.0, 38, 300.0))
        x0, z0, x1, z1 = g.bounds                   # shear center of a channel, below its web
        z_sc = z0 - 3 * (z1 - z0) ** 2 / ((x1 - x0) + 6 * (z1 - z0))
        out.append({"y": y, "moment_Nm": n * sum(m * d for m, d, _z in fwd) / 1e3,
                    "shear_N": n * sum(m for m, _d, _z in fwd),
                    "torque_Nm": n * sum(m * (z - z_sc) for m, _d, z in fwd) / 1e3})
    return out


def cut_tray() -> dict[str, float]:
    """Least factor of safety of the tray hoops, port half of the ceiling gone.

    Same frame as twin_pack_tray_strength.py (held at the two upper corners only), with the port
    half of the ceiling at no stiffness; up: the starboard pack alone on its half ceiling."""
    import twin_pack_tray_strength as tp
    t, w, h = tp.scad("RAIL_T"), tp.scad("TRAY_W"), tp.scad("TRAY_H")
    q = tp.PACKS_G * 1e-3 * tp.N_G * 9.80665 / (tp.scad("TRAY_Y1") - tp.scad("TRAY_Y0"))
    solid, n = 1.0 - tp.scad("MESH_WIN") / tp.scad("MESH_PITCH"), tp.N_EL
    b_c, h_c, edge = w + t, h + t, tp.scad("MESH_EDGE") + t / 2
    out = {}
    for name, side, f in (("down", 0, (0.0, -q)), ("sideways", 1, (q, 0.0))):
        v = tp.frame(b_c, h_c, t, side, f, gone=range(2 * n, 2 * n + n // 2))
        x = (np.arange(4 * n) % n + 0.5) / n * np.where(np.arange(4 * n) // n % 2, h_c, b_c)
        span = np.where(np.arange(4 * n) // n % 2, h_c, b_c)
        mesh = np.minimum(x, span - x) > edge
        keep = np.r_[0:2 * n, 2 * n + n // 2:4 * n]
        out[name] = float(tp.ALLOW / np.where(mesh, v / solid, v)[keep].max())
    # starboard half ceiling as a cantilever from its wall, one pack's load spread over it
    half = b_c / 2
    s_root = 6 * (q / 2) * half / 2 / t ** 2
    out["up, starboard half ceiling"] = float(tp.ALLOW / (s_root / solid))
    return out


def balance(led: dict, fe: dict) -> dict[str, dict]:
    """Mass and CG aft of the pivot for each option, from the ledger's hover_twin_2200 state."""
    c = led["configs"]["hover_twin_2200"]
    m0, y0 = c["mass_g"], c["cg"][1]
    plug = [(-PLUG_G[0], PLUG_G[1]), (PLUG_G[0], PLUG_Y)]
    one = [(fe["one_frame+"]["frame_g"], 232.0), (1.5, 232.0), (2 * FASTENER_G, 290.0),
           (1.2, 232.0), (-SLED_G, 232.0), (-CEIL_G / 2, 232.0), (STRAP_G, 232.0)]
    full = [(fe["full_keyed+"]["frame_g"], 232.0), (2.5, 232.0), (4 * FASTENER_G, 262.0),
            (1.5, 232.0), (-SLED_G, 232.0), (-CEIL_G, 232.0), (2 * STRAP_G, 232.0)]
    opts: dict = {"today": [], "X1": one + plug, "X2": full + plug, "X3": [(80.0, 372.0)],
                  "X4": [(20.0, 176.0)]}
    out: dict = {}
    for k, d in opts.items():
        rec: dict = {"dm_g": sum(a for a, _ in d)}
        # Theme A cuts as booked in PR 362: 33 g off, CG 0.11 mm further aft
        for tag, m1, y1 in (("alone", m0, y0), ("with Theme A cuts", m0 - 33.0, y0 + 0.11)):
            m = m1 + rec["dm_g"]
            y = (m1 * y1 + sum(a * b for a, b in d)) / m
            rec[tag] = {"mass_g": m, "aft_mm": y - PIVOT_Y,
                        "trim_to_mid_g": max(0.0, m * (PIVOT_Y + 1.40 - y) / (TRIM_Y - y0))}
        out[k] = rec
    return out


def main() -> int:
    hull = trimesh.load(HULL)
    led = json.loads(LEDGER.read_text(encoding="utf-8"))
    fe = json.loads(OUT.with_name("brief_h5_fe.json").read_text(encoding="utf-8"))
    res: dict = {"lift_out_tilt_deg": {str(y): lift_out(y) for y in (171, 180, 195)},
                 "belly_way_open_with_out": belly_way(), "hatches": HATCHES}
    res["crash"] = crash_loads(hull, led["rows_hover"])
    res["balance"] = balance(led, fe)
    res["cut_tray_fos"] = cut_tray()
    f_up = PACKS_G / 2 * N_G * G
    res["hold_down_each_pack_lbf"] = {"limit": f_up / LBF, "ultimate": FS_ULT * f_up / LBF}
    res["lift_clear_in"] = (HATCHES["one"][1] - HATCHES["one"][0] - 2 * LIP - PACK_W) / IN
    brk = per_fastener(0.0, F_LINE_BREAK)

    def tilt() -> int:
        found = bp.least_tilt(bp.slices())
        assert found is not None, "belly panel has no way out"
        return found[0]
    # belly land with #4-40 screws into trapped 1/4 in locknuts (7.33 mm across corners)
    quarter = {"land_mm": bp.land_needed(), "t_mm": bp.land_thickness(brk),
               "tilt": tilt()}
    arm = bp.ROOT_CLR + 7.33 / 2
    width = 2 * arm + 6.35 - 2.95
    t = math.sqrt(6 * brk * arm * bp.KT * bp.FOS / (width * S_ALLOW))
    bp.REC_W, bp.REC_L = 7.33, 7.33
    res["belly"] = {"line_break_lbf": brk / LBF, "quarter_turn": quarter,
                    "screw": {"land_mm": bp.land_needed(), "t_mm": t,
                              "tilt": tilt()},
                    "mass_quarter_g": 10 * FASTENER_G, "mass_screw_g": 10 * (SCREW_G + NUT_G)}
    OUT.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(res, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
