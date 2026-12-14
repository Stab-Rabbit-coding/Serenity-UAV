#!/usr/bin/env python3
"""trunnion_interface_brief.py -- measurements and figures for the trunnion-to-pod interface brief.

Backs docs/TRUNNION_POD_INTERFACE_BRIEF.md (WBS NAC-64-TRUN-AXIAL, NAC-64-TRUN-INSTALL,
NAC-64-TRUN-BOLTS).  Everything is measured on the published, baked meshes, mapped into the
TRUNNION PART frame of nacelle_trunnion_64mm.scad:

    u = axial along the tilt axis, 0 at the spar tip / trunnion outboard face, + toward the wing
    s = signed radius in a section plane that contains the tilt axis, at part azimuth `az`
        (part x = aft, part y = up; prep_nacelle_64_bake.py P2L: x_l = u + X0, y_l = -y_p,
        z_l = x_p + PIVOT_Z)

Writes docs/figures/trunnion_interface_*.png and docs/figures/trunnion_interface_brief.json.
Proposed-option geometry is drawn from the numbers in OPTIONS below; nothing here edits a SCAD.

Usage:  python3 tools/trunnion_interface_brief.py

Author: Claude (Claude Opus 5.5, Anthropic) under the direction of Stab-Rabbit-coding, 2026-12-14,
per AGENTS.md AI attribution.  License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.patches as mp  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import trimesh  # noqa: E402
from shapely.geometry import Point, Polygon  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nacelle64_assembly_check as asm  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "docs" / "figures"
STL = ROOT / "airframe" / "stls"
X0, PZ = asm.TRUNNION_X0, asm.PIVOT_Z
IN = 25.4
G = 9.80665

# ── Values read from the SCAD (nacelle_trunnion_64mm.scad, echoed 2026-12-14) ────────────────────
GEAR_RA, GEAR_Z = 20.8, (2.0, 12.5)
BRG = dict(d=20.0, D=32.0, B=7.0, n=2)          # 6804ZZ [REF-BRG-002]
FLANGE_Z, FLANGE_T, FLANGE_D = 14.0, 2.5, 54.0
CARRIER_R = (41.2 + 2 * 0.100 * IN) / 2           # MAG_OD + 2 WALL_T -> 23.14
MAG = (13.0, 20.6, 15.0, 17.0)                    # r0, r1, u0, u1 (MAG_ID/2, MAG_OD/2, seat)
PAD_U = 18.5                                      # wing tip pad face, part u
TIP_FACE_U = PAD_U + 2.0                          # wing tip face (TIP_PAD_PROUD 2.0)
BOLT_D_NOW, BOLTS_NOW = 45.5, (175.0, 255.0, 335.0)
SHAFT_R = math.hypot(25.6, 2.2391)
SPAR_OD, SPAR_ID = 20.0, 16.3
# #4-40 / #2-56 (airframe/openscad/fasteners_sae.scad; insert bores ASSUMED there)
F440 = dict(major=0.112 * IN, clear=0.1285 * IN, insert=0.159 * IN, insert_l=0.135 * IN,
            head_d=0.183 * IN, head_h=0.112 * IN)
F256 = dict(major=0.086 * IN, clear=0.096 * IN, insert=0.126 * IN, insert_l=0.169 * IN,
            head_d=0.140 * IN, head_h=0.086 * IN)
DENS = 1.11e-3                                    # g/mm3, DuraForm PA CF (ledger density)
M_NAC = 1.001                                     # kg, rotating assembly (nacelle_hw_mass_harness)

# Load cases (docs/structural_analysis.md): 3 g gust + 1 g manoeuvre = 4 g limit, x1.5;
# crash 9 g x 1.5
CASES = {"limit 4 g": 4.0, "ultimate 4 g x 1.5": 6.0, "crash ultimate 9 g x 1.5": 13.5}

# ── Proposed geometry (brief options) ─────────────────────────────────────────────────────────────
WALL = 2.0                                        # AGENTS.md section 7 minimum wall
OPEN_BORE_R = 42.4 / 2                            # pod register bore, opened to clear the gear
REG_NEW_R = 42.3 / 2                              # trunnion register band (u 12.5 .. 14)


def bolt_layout(f: dict) -> dict:
    """Smallest bolt circle with the head outside the magnet carrier, and the collar it needs."""
    r = CARRIER_R + 0.25 + f["head_d"] / 2
    wall_in = r - f["insert"] / 2 - OPEN_BORE_R
    collar_r = r + f["insert"] / 2 + WALL
    flange_r = max(collar_r, r + f["clear"] / 2 + WALL)
    return dict(bolt_r=round(r, 2), insert_wall_to_bore=round(wall_in, 2),
                collar_od=round(2 * collar_r + 0.05, 1), flange_od=round(2 * flange_r + 0.05, 1))


def fmt(mm: float, d: int = 3) -> str:
    """Imperial first (AGENTS.md section 5)."""
    return f"{mm / IN:.{d}f} in ({mm:.2f} mm)"


# ── Mesh handling ─────────────────────────────────────────────────────────────────────────────────
def load(rel: str) -> trimesh.Trimesh:
    """Baked hull-frame STL -> nacelle-local frame (starboard)."""
    m = trimesh.load_mesh(STL / rel, force="mesh")
    m.apply_transform(asm.hull_to_local("stbd"))
    return m


def axial_section(m: trimesh.Trimesh, az: float):
    """Section through the tilt axis at part azimuth `az`; returns shapely solid in (u, s)."""
    a = math.radians(az)
    d = np.array([0.0, -math.sin(a), math.cos(a)])
    n = np.array([0.0, math.cos(a), math.sin(a)])
    sec = m.section(plane_origin=[X0, 0, PZ], plane_normal=n)
    if sec is None:
        return None
    polys = []
    for c in sec.discrete:
        u = c[:, 0] - X0
        s = (c[:, 1:3] - np.array([0.0, PZ])) @ d[1:]
        if len(u) > 3:
            polys.append(Polygon(np.c_[u, s]).buffer(0))
    return _even_odd(polys)


def _even_odd(polys: list) -> Any:
    """Even-odd union of section loops (outer skin minus bores), largest first."""
    if not polys:
        return None
    ordered = sorted(polys, key=lambda p: -p.area)
    solid: Any = ordered[0]
    for p in ordered[1:]:
        solid = solid.symmetric_difference(p)
    return solid


def radial_section(m: trimesh.Trimesh, u: float):
    """Section normal to the tilt axis at part u; returns shapely solid in part (x, y)."""
    sec = m.section(plane_origin=[X0 + u, 0, PZ], plane_normal=[1, 0, 0])
    if sec is None:
        return None
    polys = []
    for c in sec.discrete:
        yl, zl = c[:, 1], c[:, 2] - PZ
        polys.append(Polygon(np.c_[zl, -yl]).buffer(0))   # part x = z_l - PZ, part y = -y_l
    return _even_odd(polys)


def clear_radius(solid, about=(0.0, 0.0)) -> float:
    return solid.distance(Point(*about))


# ── Measurements ──────────────────────────────────────────────────────────────────────────────────
def measure(parts: dict) -> dict:
    pod, tr, fair, wing = parts["pod"], parts["trunnion"], parts["fairing"], parts["wing"]
    out: dict = {}
    reg = [clear_radius(radial_section(pod, u)) for u in (12.6, 13.25, 13.9)]
    cav = [clear_radius(radial_section(pod, u)) for u in (-20.0, 0.0, 10.0)]
    tsec = radial_section(tr, 7.0)
    gear_r = max(math.hypot(*xy) for xy in np.asarray(tsec.exterior.coords))
    out["install"] = dict(pod_register_r=round(min(reg), 2), pod_cavity_r=round(min(cav), 2),
                          gear_tip_r=round(gear_r, 2), interference_r=round(gear_r - min(reg), 2),
                          flange_r=FLANGE_D / 2, verdict="cannot be installed in either direction")
    # bolt holes roofed by the carrier
    top = radial_section(tr, 16.75)
    roof = []
    for a in BOLTS_NOW:
        rb = BOLT_D_NOW / 2
        c = Point(rb * math.cos(math.radians(a)), rb * math.sin(math.radians(a)))
        hole = c.buffer(F440["major"] / 2)
        roof.append(round(hole.intersection(top).area / hole.area * 100, 1))
    out["bolts_now"] = dict(bolt_r=BOLT_D_NOW / 2, carrier_r=round(CARRIER_R, 2),
                            shank_roofed_pct=roof,
                            head_overlaps_carrier_mm=round(
                                CARRIER_R - (BOLT_D_NOW / 2 - F440["head_d"] / 2), 2))
    # fairing bore about the tilt axis over the collar / flange band
    v = fair.vertices
    r = np.hypot(v[:, 1], v[:, 2] - PZ)
    band = (v[:, 0] >= X0 - 10) & (v[:, 0] <= X0 + TIP_FACE_U)
    out["fairing_bore_r"] = round(float(r[band].min()), 2)
    # pod collar azimuths at the bolt radius over the insert depth (the pinion relief is the rest)
    arcs = {}
    for name, f in (("I-A #4-40", F440), ("I-C #2-56", F256)):
        rr = bolt_layout(f)["bolt_r"]
        lo, hi = -1e9, 1e9
        for u in np.arange(14.0 - f["insert_l"], 13.95, 0.5):
            rim = radial_section(pod, float(u))
            sol = [a for a in np.arange(0, 360, 0.25)
                   if rim.contains(Point(rr * math.cos(math.radians(a)),
                                         rr * math.sin(math.radians(a))))]
            lo, hi = max(lo, min(sol)), min(hi, max(sol))   # one contiguous arc
        half = math.degrees((f["insert"] / 2 + WALL) / rr)
        angs = (round(lo + half, 1), round((lo + hi) / 2, 1), round(hi - half, 1))
        arcs[name] = dict(radius=rr, collar_solid_arc_deg=(round(lo, 2), round(hi, 2)),
                          insert_half_angle_deg=round(half, 2), bolt_angles_deg=angs)
    out["collar_relief"] = arcs
    for k, v in arcs.items():
        BOLT_ANGLES_NEW[k] = v["bolt_angles_deg"]
    out["sweep"] = head_sweep(wing)
    return out


BOLT_ANGLES_NEW: dict = {}


def head_sweep(wing: trimesh.Trimesh) -> dict:
    """Closest approach of each proposed bolt head to the wing over the tilt sweep (-6 .. +141)."""
    res = {}
    lays = {"now #4-40 r22.75": (BOLT_D_NOW / 2, BOLTS_NOW, F440),
            "I-A #4-40": (bolt_layout(F440)["bolt_r"], BOLT_ANGLES_NEW["I-A #4-40"], F440),
            "I-C #2-56": (bolt_layout(F256)["bolt_r"], BOLT_ANGLES_NEW["I-C #2-56"], F256)}
    pq = trimesh.proximity.ProximityQuery(wing)
    for nm, (rb, angs, f) in lays.items():
        pl: list[list[float]] = []
        for a in angs:
            for t in np.linspace(0, 2 * math.pi, 24, endpoint=False):
                for h in (0.0, f["head_h"]):
                    cx = rb * math.cos(math.radians(a)) + f["head_d"] / 2 * math.cos(t)
                    cy = rb * math.sin(math.radians(a)) + f["head_d"] / 2 * math.sin(t)
                    u = FLANGE_Z + FLANGE_T + h
                    pl.append([u + X0, -cy, cx + PZ])
        pts = np.asarray(pl)
        best: tuple[float, float] = (1e9, float("nan"))
        for deg in np.arange(-6.0, 141.01, 1.0):
            p = trimesh.transform_points(pts, asm.tilt_matrix(deg))
            d = -pq.signed_distance(p)          # trimesh: positive inside -> flip
            if d.min() < best[0]:
                best = (float(d.min()), float(deg))
        res[nm] = dict(min_gap_mm=round(best[0], 2), at_tilt_deg=best[1])
    return res


# ── Figures ───────────────────────────────────────────────────────────────────────────────────────
BOX = dict(fc="white", ec="none", alpha=0.88)
COL = dict(pod="#9aa0a6", trunnion="#e8892b", fairing="#9cc3e6", wing="#7fa37f",
           new="#2e9d57", removed="#d64545", brass="#c9a227", steel="#6b7a8f", cf="#333333")


def draw_solid(ax, solid, color, alpha=0.85, label=None):
    if solid is None:
        return
    geoms = getattr(solid, "geoms", [solid])
    for i, g in enumerate(geoms):
        if g.area < 1e-3:
            continue
        ax.add_patch(mp.Polygon(np.asarray(g.exterior.coords), closed=True, fc=color, ec="k",
                                lw=0.4, alpha=alpha, label=label if i == 0 else None))
        for h in g.interiors:
            ax.add_patch(mp.Polygon(np.asarray(h.coords), closed=True, fc="white", ec="k", lw=0.3))


def draw_cots(ax, mirror=(1, -1)):
    for sg in mirror:
        for k in range(BRG["n"]):
            u0 = k * BRG["B"]
            ax.add_patch(mp.Rectangle((u0, sg * BRG["d"] / 2), BRG["B"],
                                      sg * (BRG["D"] - BRG["d"]) / 2,
                                      fc=COL["steel"], ec="k", lw=0.5, alpha=0.9,
                                      label="6804ZZ bearings" if (k == 0 and sg == 1) else None))
            ax.add_patch(mp.Circle((u0 + BRG["B"] / 2, sg * (BRG["d"] + BRG["D"]) / 4), 1.6,
                                   fc="w", ec="k", lw=0.4))
        ax.add_patch(mp.Rectangle((0, sg * SPAR_ID / 2), 40, sg * (SPAR_OD - SPAR_ID) / 2,
                                  fc=COL["cf"], ec="k",
                                  lw=0.4, label="CF spar stub" if sg == 1 else None))
        ax.add_patch(mp.Rectangle((MAG[2], sg * MAG[0]), MAG[3] - MAG[2],
                                  sg * (MAG[1] - MAG[0]), fc="#7b3fa0",
                                  ec="k", lw=0.4, label="ring magnet" if sg == 1 else None))


def arrow(ax, x0, y0, dx, dy, txt, c="#c0392b", fs=7):
    ax.annotate("", xy=(x0 + dx, y0 + dy), xytext=(x0, y0),
                arrowprops=dict(arrowstyle="-|>", lw=1.6, color=c))
    if txt:
        ax.text(x0 + dx / 2, y0 + dy / 2 + 0.8, txt, color=c, fontsize=fs, ha="center")


def fig_current(parts, sec, out):
    fig, ax = plt.subplots(figsize=(11, 7.2))
    for nm in ("pod", "fairing", "wing", "trunnion"):
        draw_solid(ax, sec[nm], COL[nm], label=nm)
    draw_cots(ax)
    ax.axhline(0, color="k", lw=0.5, ls="-.")
    ax.set_xlim(-30, 34)
    ax.set_ylim(-36, 36)
    ax.set_aspect("equal")
    ax.set_xlabel("u along the tilt axis, mm (0 = spar tip; + toward the wing)")
    ax.set_ylabel("radius in the section plane, mm")
    m = out["install"]
    ax.annotate(f"A  gear tip r {m['gear_tip_r']:.1f} mm cannot pass the\n"
                f"   pod register r {m['pod_register_r']:.2f} mm (and the flange\n"
                f"   r {FLANGE_D / 2:.0f} mm cannot pass it the other way)",
                xy=(12.4, 20.3), xytext=(-29, 30), fontsize=8, color="#b03a2e", bbox=BOX,
                arrowprops=dict(arrowstyle="->", color="#b03a2e"))
    b = out["bolts_now"]
    pct = b["shank_roofed_pct"][0]
    ax.annotate(f"B  #4-40 holes at r {b['bolt_r']:.2f} are {pct:.0f} % roofed\n"
                f"   by the magnet carrier (r {b['carrier_r']:.2f}, u 16.5-17)",
                xy=(16.7, 22.9), xytext=(15, 31), fontsize=8, color="#b03a2e", bbox=BOX,
                arrowprops=dict(arrowstyle="->", color="#b03a2e"))
    ax.annotate("C  bearing seat open at u 0:\n   nothing stops the outer races\n"
                "   moving toward -u",
                xy=(0, -15), xytext=(-29, -24), fontsize=8, color="#b03a2e", bbox=BOX,
                arrowprops=dict(arrowstyle="->", color="#b03a2e"))
    ax.annotate("D  inner races slip on the stub\n   (no axial lock)", xy=(3.5, -10.2),
                xytext=(-29, -33), fontsize=8, color="#b03a2e", bbox=BOX,
                arrowprops=dict(arrowstyle="->", color="#b03a2e"))
    f = M_NAC * G * CASES["crash ultimate 9 g x 1.5"]
    arrow(ax, -2, 33.5, 10, 0, f"F_in {f:.0f} N ({f / 4.44822:.1f} lbf)")
    arrow(ax, 8, -35, -10, 0, f"F_out {f:.0f} N")
    ax.text(22, -33, f"fairing bore r {out['fairing_bore_r']:.2f} mm", fontsize=7)
    ax.set_title("Trunnion joint today: real section through the tilt axis at the #4-40 bolt "
                 "azimuth (175 deg), starboard\nmeshes as published; bearings, magnet and "
                 "spar drawn "
                 "from their dimensions", fontsize=9)
    ax.legend(loc="center", bbox_to_anchor=(0.42, 0.5), fontsize=7, ncol=2)
    fig.tight_layout()
    fig.savefig(FIG / "trunnion_interface_current.png", dpi=150)
    plt.close(fig)


def fig_fbd(out):
    fig, ax = plt.subplots(figsize=(11, 3.5))
    ax.axis("off")
    chain = ["nacelle\nmass 1.001 kg", "pod collar\nrim", "flange\n3 x #4-40 + bond", "trunnion",
             "seat lip (u 14)\n/ retainer (u 0)", "outer\nraces", "balls", "inner\nraces",
             "stub\n(compound / keeper)", "wing"]
    xs = np.linspace(0.5, 10.5, len(chain))
    for y, dirn, ok in ((2.2, "F_in (toward the wing, +u)", [1, 1, 0, 1, 0, 1, 1, 1, 0, 1]),
                        (0.6, "F_out (away from the wing, -u)", [1, 1, 0, 1, 1, 1, 1, 1, 0, 1])):
        for i, (x, t) in enumerate(zip(xs, chain)):
            c = "#d8f0dd" if ok[i] else "#f6d5d2"
            ax.add_patch(mp.FancyBboxPatch((x - 0.45, y - 0.42), 0.9, 0.84,
                                           boxstyle="round,pad=0.02",
                                           fc=c, ec="k", lw=0.6))
            ax.text(x, y, t, ha="center", va="center", fontsize=6.5)
            if i < len(chain) - 1:
                ax.annotate("", xy=(xs[i + 1] - 0.47, y), xytext=(x + 0.47, y),
                            arrowprops=dict(arrowstyle="-|>", lw=1.0))
        ax.text(0.05, y + 0.62, dirn, fontsize=8, weight="bold")
    rows = [f"{k}: {M_NAC * G * n:.1f} N ({M_NAC * G * n / 4.44822:.1f} lbf)"
            for k, n in CASES.items()]
    ax.text(0.05, 3.15, "Spanwise load on one nacelle (m = 1.001 kg, the 64 mm rotating roll-up):  "
            + "   |   ".join(rows), fontsize=7.5)
    ax.text(0.05, -0.3, "Red = no load path today.  F_in: the outer races are not held at u 0, "
            "so the trunnion slides 0.012 in (0.3 mm) until the pilot rubs the pad.\nF_out: the "
            "lip pushes the outer races, but the inner races slide on the stub.  Both: the flange "
            "screws cannot be "
            "fitted (finding B).", fontsize=7.5)
    ax.set_xlim(0, 11)
    ax.set_ylim(-0.75, 3.4)
    fig.tight_layout()
    fig.savefig(FIG / "trunnion_interface_fbd.png", dpi=150)
    plt.close(fig)


def zoom(ax, xl, yl, title):
    ax.set_xlim(*xl)
    ax.set_ylim(*yl)
    ax.set_aspect("equal")
    ax.set_title(title, fontsize=8.5)
    ax.tick_params(labelsize=7)


def rect(ax, u0, u1, r0, r1, c, label=None, hatch=None, alpha=0.9):
    ax.add_patch(mp.Rectangle((u0, r0), u1 - u0, r1 - r0, fc=c if not hatch else "none",
                              ec=c if hatch else "k", hatch=hatch, lw=0.6, alpha=alpha,
                              label=label))


def fig_part1(sec, out):
    fig, axs = plt.subplots(1, 3, figsize=(13, 5.2))
    lay_a, lay_c = bolt_layout(F440), bolt_layout(F256)
    for ax, key in zip(axs, ("I-A", "I-B", "I-C")):
        for nm in ("pod", "fairing", "wing", "trunnion"):
            draw_solid(ax, sec[nm], COL[nm])
        draw_cots(ax, mirror=(1,))
        # opened register (removed pod), new trunnion register band
        rect(ax, 12.0, 14.0, out["install"]["pod_register_r"], OPEN_BORE_R, COL["removed"],
             label="pod removed", hatch="////")
        rect(ax, 12.5, 14.0, 19.0, REG_NEW_R, COL["new"], label="trunnion added")
        if key in ("I-A", "I-C"):
            lay, f = (lay_a, F440) if key == "I-A" else (lay_c, F256)
            rb = lay["bolt_r"]
            rect(ax, 8.0, 14.0, FLANGE_D / 2, lay["collar_od"] / 2, COL["new"])
            rect(ax, FLANGE_Z, FLANGE_Z + FLANGE_T, FLANGE_D / 2, lay["flange_od"] / 2, COL["new"])
            rect(ax, 14 - f["insert_l"], 14, rb - f["insert"] / 2, rb + f["insert"] / 2,
                 COL["brass"],
                 label="heat-set insert")
            rect(ax, 14 - f["insert_l"] - 0.5, FLANGE_Z + FLANGE_T + f["head_h"],
                 rb - f["major"] / 2,
                 rb + f["major"] / 2, COL["brass"], alpha=0.6)
            rect(ax, FLANGE_Z + FLANGE_T, FLANGE_Z + FLANGE_T + f["head_h"], rb - f["head_d"] / 2,
                 rb + f["head_d"] / 2, COL["brass"], label="brass SHCS")
            ax.add_patch(mp.Rectangle((8.0, 27.99), 14, out["sweep_fairing_needed_r"][key] - 27.99,
                                      fc="none", ec="#1f5fa0", hatch="\\\\", lw=0.6,
                                      label="fairing bore must grow"))
            size = "#4-40" if key == "I-A" else "#2-56"
            ttl = (f"{key}: open register + bolts outside the carrier\n{size}"
                   f" on r {rb:.2f}; collar/flange OD {lay['collar_od']:.1f} mm "
                   f"({lay['collar_od'] / IN:.2f} in)")
        else:
            rect(ax, FLANGE_Z - 0.15, FLANGE_Z, 19.0, FLANGE_D / 2, "#7d5a3c",
                 label="epoxy bond line")
            ttl = "I-B: open register, bond only (no screws)\nflange and collar unchanged"
        arrow(ax, 30, 12, -6, 0, "install", c="#1f5fa0")
        zoom(ax, (-2, 34), (8, 36), ttl)
        ax.set_xlabel("u, mm", fontsize=7)
    axs[0].legend(loc="lower left", fontsize=6)
    fig.suptitle("Part 1 options (installability and flange fastening), real section at 175 deg + "
                 "proposed changes", fontsize=9)
    fig.tight_layout()
    fig.savefig(FIG / "trunnion_interface_part1.png", dpi=150)
    plt.close(fig)


def fig_part2(sec, out):
    fig, axs = plt.subplots(1, 4, figsize=(15, 5.0))
    f = M_NAC * G * CASES["crash ultimate 9 g x 1.5"]
    for ax, key in zip(axs, ("R-A", "R-B", "R-C", "R-E")):
        for nm in ("pod", "wing", "trunnion", "fairing"):
            draw_solid(ax, sec[nm], COL[nm])
        draw_cots(ax, mirror=(1,))
        if key == "R-A":
            rect(ax, -5.0, 0.0, 17.46, 20.0, COL["new"],
                 label="trunnion extension, 1-3/8-16 UN internal")
            for k in range(4):
                ax.add_patch(mp.Polygon([(-5 + k * 1.5875, 17.46), (-5 + k * 1.5875 + 0.79, 16.6),
                                         (-5 + (k + 1) * 1.5875, 17.46)],
                                        fc=COL["new"], ec="k", lw=0.3))
            rect(ax, -5.0, 0.0, 12.5, 16.6, "#3a7bd5", label="printed threaded ring")
            rect(ax, 0, 14, 10.0, 10.25, COL["removed"], label="retaining compound")
            ttl = "R-A: threaded retaining ring\n+ retaining compound on the inner races"
        elif key == "R-B":
            rect(ax, -2.5, 0.0, 16.0, 18.54, COL["new"], label="trunnion extension + groove")
            rect(ax, -1.1, 0.0, 16.0, 16.9, "white")
            rect(ax, -1.0, -0.1, 15.3, 16.85, COL["steel"], label="302 SS spiral ring")
            rect(ax, 0, 14, 10.0, 10.25, COL["removed"], label="retaining compound")
            ttl = "R-B: internal spiral retaining ring\n+ retaining compound on the inner races"
        elif key == "R-C":
            rect(ax, -2.0, 0.0, 12.5, 20.0, "#3a7bd5", label="printed cup")
            rect(ax, 0.0, 2.0, 18.6, 20.0, "#3a7bd5")
            rect(ax, -0.15, 2.0, 18.54, 18.6, "#7d5a3c", label="epoxy")
            rect(ax, 0, 14, 10.0, 10.25, COL["removed"], label="retaining compound")
            ttl = "R-C: bonded retainer cup\n+ retaining compound on the inner races"
        else:
            rect(ax, -5.0, 0.0, 12.5, 16.6, "#3a7bd5", label="threaded ring (as R-A)")
            rect(ax, -5.0, 0.0, 17.46, 20.0, COL["new"])
            rect(ax, FLANGE_Z, FLANGE_Z + FLANGE_T, FLANGE_D / 2, 32.5, COL["new"],
                 label="flange overhang")
            top = FLANGE_Z + FLANGE_T + 0.3
            keeper = [(FLANGE_Z - 1.6, 30.0), (FLANGE_Z - 0.3, 30.0), (FLANGE_Z - 0.3, 33.3),
                      (top, 33.3), (top, 33.0), (TIP_FACE_U, 33.0), (TIP_FACE_U, 35.0),
                      (FLANGE_Z - 1.6, 35.0)]
            ax.add_patch(mp.Polygon(keeper,
                                    fc=COL["brass"], ec="k", lw=0.5, label="wing-fixed keeper"))
            ttl = "R-E: threaded ring + wing-tip keeper\non a flange overhang (no compound)"
        arrow(ax, -7, 7.5, 6, 0, f"F_in {f:.0f} N", fs=6)
        zoom(ax, (-8, 22), (6, 36), ttl)
        ax.legend(loc="upper left", fontsize=5.5)
        ax.set_xlabel("u, mm", fontsize=7)
    fig.suptitle("Part 2 options (nacelle axial retention), drawn on the real section at 175 deg; "
                 "dimensions from the brief", fontsize=9)
    fig.tight_layout()
    fig.savefig(FIG / "trunnion_interface_part2.png", dpi=150)
    plt.close(fig)


def fig_angular(out):
    fig = plt.figure(figsize=(7.2, 7.2))
    ax = fig.add_subplot(projection="polar")
    th = np.radians(np.arange(-0.06, 145.06, 0.5))
    ax.fill_between(th, SHAFT_R - 2.8, SHAFT_R + 2.8, color="#f3c6a5",
                    label="flange shaft slot (stops)")
    ax.fill_between(np.radians(np.arange(0, 360, 1)), 0, CARRIER_R, color="#d9c7ea", alpha=0.6,
                    label=f"magnet carrier r {CARRIER_R:.2f}")
    lays = {"now": (BOLT_D_NOW / 2, BOLTS_NOW, F440, "#c0392b"),
            "I-A": (bolt_layout(F440)["bolt_r"], BOLT_ANGLES_NEW["I-A #4-40"], F440, "#2e9d57"),
            "I-C": (bolt_layout(F256)["bolt_r"], BOLT_ANGLES_NEW["I-C #2-56"], F256, "#1f5fa0")}
    for nm, (rb, angs, f, c) in lays.items():
        for k, a in enumerate(angs):
            x, y = rb * math.cos(math.radians(a)), rb * math.sin(math.radians(a))
            t = np.linspace(0, 2 * math.pi, 60)
            hx, hy = x + f["head_d"] / 2 * np.cos(t), y + f["head_d"] / 2 * np.sin(t)
            ax.plot(np.arctan2(hy, hx), np.hypot(hx, hy), color=c, lw=1.2,
                    label=f"{nm} bolt head" if k == 0 else None)
    d = out["collar_relief"]["I-A #4-40"]
    lo, hi = d["collar_solid_arc_deg"]
    rel = np.radians(np.linspace(hi, lo + 360, 120))
    ax.plot(rel, [d["radius"]] * len(rel), color="k", lw=3, alpha=0.5,
            label="pod pinion relief (no collar)")
    ax.set_ylim(0, 32)
    ax.set_title("Flange plane, part frame (0 deg = aft, 90 deg = up): what the bolt heads must "
                 "clear\ngrey arc = pod pinion relief at the bolt radius (no collar, so no insert "
                 "there)", fontsize=8)
    ax.legend(loc="lower left", fontsize=6.5, bbox_to_anchor=(-0.1, -0.12))
    fig.tight_layout()
    fig.savefig(FIG / "trunnion_interface_angular.png", dpi=150)
    plt.close(fig)


def masses() -> dict:
    """Mass deltas per side, g (DuraForm PA CF 1.11 g/cc; ESTIMATE from the brief geometry)."""
    a, c = bolt_layout(F440), bolt_layout(F256)

    def ann(r0, r1, h):
        return math.pi * (r1 ** 2 - r0 ** 2) * h * DENS
    reg_band = ann(19.0, REG_NEW_R, 1.5)
    reg_open = -ann(19.03, OPEN_BORE_R, 1.8)
    d = {
        "I-A": ann(FLANGE_D / 2, a["flange_od"] / 2, FLANGE_T) + reg_band
        + ann(FLANGE_D / 2, a["collar_od"] / 2, 6.0) + reg_open,
        "I-B": reg_band + reg_open + 0.3,                       # + ~0.3 g epoxy, ESTIMATE
        "I-C": ann(FLANGE_D / 2, c["flange_od"] / 2, FLANGE_T) + reg_band
        + ann(FLANGE_D / 2, c["collar_od"] / 2, 6.0) + reg_open,
        "R-A": ann(17.03, 20.0, 5.0) + ann(12.5, 17.03, 5.0),
        "R-B": ann(16.0, 18.54, 2.5) + 0.3,                     # + ~0.3 g steel ring, ESTIMATE
        "R-C": ann(12.5, 20.0, 2.0) + ann(18.6, 20.0, 2.0) + 0.3,
        # + flange overhang 1.5 g + brass keepers 2.0 g, ESTIMATE
        "R-E": ann(17.03, 20.0, 5.0) + ann(12.5, 17.03, 5.0) + 1.5 + 2.0,
    }
    return {k: round(v, 2) for k, v in d.items()}


def fig_mass(ms):
    fig, ax = plt.subplots(figsize=(8, 3.4))
    ks = list(ms)
    ax.bar(ks, [ms[k] for k in ks],
           color=["#2e9d57" if k.startswith("I") else "#3a7bd5" for k in ks])
    for k in ks:
        ax.text(k, ms[k] + 0.1, f"{ms[k] / 453.592:.4f} lbm\n({ms[k]:.1f} g)", ha="center",
                fontsize=7)
    ax.set_ylabel("mass change per side, g")
    ax.set_title("Weight: change per nacelle side (x2 per aircraft); ESTIMATE from the brief "
                 "geometry, "
                 "measured at re-render", fontsize=8.5)
    ax.set_ylim(-1, max(ms.values()) + 2)
    fig.tight_layout()
    fig.savefig(FIG / "trunnion_interface_mass.png", dpi=150)
    plt.close(fig)


def stresses() -> dict:
    f = M_NAC * G * CASES["crash ultimate 9 g x 1.5"]
    # 1-3/8-16 UN, basic dims (ASME B1.1 form): D 1.375, P 1/16; external-thread strip area per inch
    d_maj, p = 1.375, 1 / 16
    e = d_maj - 0.649519 * p
    d1 = d_maj - 1.082532 * p
    le = 0.16
    a_ext = math.pi * le * d1 * (0.5 + 0.57735 * (1 / p) * (e - d1)) * IN ** 2
    a_int = math.pi * le * d_maj * (0.5 + 0.57735 * (1 / p) * (d_maj - e)) * IN ** 2
    a_groove = math.pi * 33.8 * 1.4
    a_cup = math.pi * (18.54 ** 2 - 16 ** 2) + math.pi * 37.08 * 2
    a_comp = BRG["n"] * math.pi * BRG["d"] * BRG["B"]

    def s(a):
        return dict(area_mm2=round(a, 1), mpa=round(f / a, 3), psi=round(f / a * 145.038, 1))
    return {"design_load_N": round(f, 1), "design_load_lbf": round(f / 4.44822, 1),
            "R-A thread strip (external, Le 0.16 in)": s(a_ext),
            "R-A thread strip (internal, Le 0.16 in)": s(a_int),
            "R-B groove shoulder shear": s(a_groove), "R-C bond": s(a_cup),
            "inner-race compound (2 x 6804 bores)": s(a_comp),
            "flange screws, per screw (3), N": round(f / 3, 1),
            "fraction of 6804 C0r 2.45 kN": round(f / 2450, 4),
            "PA-CF tensile, MPa (only cited strength)": 84}


def main() -> int:
    FIG.mkdir(parents=True, exist_ok=True)
    parts = {"pod": load("nacelles/nacelle_stbd_64mm.stl"),
             "trunnion": load("nacelles/nacelle_trunnion_64mm_stbd.stl"),
             "fairing": load("wings/wing_tip_fairing_stbd.stl"),
             "wing": load("wings/wing_stbd_s1223_revo.stl")}
    out = measure(parts)
    out["layouts"] = {"I-A #4-40": bolt_layout(F440), "I-C #2-56": bolt_layout(F256)}
    out["sweep_fairing_needed_r"] = {"I-A": round(bolt_layout(F440)["collar_od"] / 2 + 1.0, 2),
                                     "I-C": round(bolt_layout(F256)["collar_od"] / 2 + 1.0, 2)}
    out["loads_N"] = {k: round(M_NAC * G * n, 1) for k, n in CASES.items()}
    out["stress"] = stresses()
    out["mass_g_per_side"] = masses()
    sec = {nm: axial_section(m, 175.0) for nm, m in parts.items()}
    fig_current(parts, sec, out)
    fig_fbd(out)
    fig_part1(sec, out)
    fig_part2(sec, out)
    fig_angular(out)
    fig_mass(out["mass_g_per_side"])
    (FIG / "trunnion_interface_brief.json").write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
