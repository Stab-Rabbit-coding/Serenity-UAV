#!/usr/bin/env python3
"""brief_l_cover_options_fig.py -- renderings of the three cover / forward-lug hold-down options.

Owner, 2026-12-06: "I need to see renderings of these, with force vectors, part interactions and
exterior views."  For each option this renders, from the real J1a pod (Brief L option 1 nut scheme,
scratch copy; the repo copy is never touched):
  * an EXTERIOR view: pod + cover, the cover's panel line and any exposed screw heads;
  * an INTERIOR view: cover removed, the CM07 case and lugs, the aft rectangular nut and screw,
    the option's bosses / hold-down / pad / latch, and force vectors (magnitudes in the legend);
and checks each hardware item for interference with the pod (signed distance, tools/mesh_field.py).

Options:
  A  widen the opening's upper edge to az 306; two M2 cover bosses at az 300 carry the cover screws,
     and a stainless spring tab from the forward boss presses the forward lug onto the floor;
  B  one cover screw at the aft-upper corner (az 288.5 / Z 154.5, edge-rule waiver); an elastomer
     pad on the cover's lug tab presses the forward lug;
  C  no cover screws: the forward tongue plus an aft spring latch; the same pad as B.

Forces (design values from tools/nozzle64_f1_drive.py, solved for the servo + horn free body over
the stroke; see compute_forces): link force at the horn, aft lug in-plane and clamp reactions,
forward lug radial reaction and the hold-down design load (x FS 2.25 + inertia).

Usage:  python tools/brief_l_cover_options_fig.py [--scratch DIR]
Writes docs/figures/brief_l_cover_options_{A,B,C}.png and docs/figures/brief_l/cover_options.json.

Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP (GitHub Stab-Rabbit-coding) -- owner direction.
AI note: Tool by Claude (Claude Opus 5.5, Anthropic), 2026-12-06, per AGENTS.md sec. 3.
         Renderings for a decision; ENGINEERING REVIEW REQUIRED before any result is applied.
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""

from __future__ import annotations

import argparse
from typing import Any
import json
import math
import subprocess
import tempfile
from pathlib import Path

import numpy as np
import trimesh

import brief_j_measure as bm
import nozzle64_f1_drive as drv
from mesh_field import MeshField

REPO = Path(__file__).resolve().parents[1]
FIG = REPO / "docs" / "figures"
N_PER_LBF = 4.448222
FS = 2.25                      # MATSPEC sec. 2.3
INERTIA_N = 0.69 / 2           # Brief J: 7 g servo at n = 10 (ASSUMED), shared by the two lugs
L, W, H, STUB = 20.5, 7.5, 19.0, 4.99
LUG = (28.5, 1.2, 13.4)
SPAN_A = (251.5, 306.0)        # option A: upper edge widened
# Boss margin to the servo/drive keep-out (lift-out hulls, sweep, ESC web), from
# tools/servo_cover_bosses.py on J1a (2026-12-05): above the upper edge the zone az 297-306 /
# Z 117-148 passes; the aft-upper corner (az 291, Z 146.5) fails by 2.56 mm.
KEEPOUT: dict[str, dict[str, float]] = {"A": {"bosses az 300 vs drive keep-out (boss search)": 0.0},
           "B": {"boss aft-upper vs drive keep-out (boss search)": -2.56},
           "C": {}}


def lbf(n: float) -> str:
    return f"{n / N_PER_LBF:.2f} lbf ({n:.1f} N)"


# ---------------------------------------------------------------- geometry in the servo frame
def frame():
    d = drv.DESIGN
    k = drv.solve(d)
    az = math.radians(d["servo_az_deg"])
    ex = np.array([math.cos(az), math.sin(az), 0.0])
    ey = np.array([-math.sin(az), math.cos(az), 0.0])
    ez = np.array([0.0, 0.0, 1.0])
    s0 = k["S0"]
    r0 = math.hypot(s0[0], s0[1])
    zc = s0[2] - (L - STUB) + L / 2
    y0 = -(1.5 + H) + LUG[2] - LUG[1]       # lug underside

    def P(x, y, z):
        return x * ex + y * ey + z * ez
    return k, d, P, r0, zc, y0, ex, ey, ez


def world(az_deg: float, r: float, z: float) -> np.ndarray:
    a = math.radians(az_deg)
    return np.array([r * math.cos(a), r * math.sin(a), z])


def compute_forces():
    k, d, P, r0, zc, y0, ex, ey, ez = frame()
    gas = drv.loads(k["ring"])
    f = drv.forces(k, gas)
    A = P(r0, y0, zc + 12.25)
    Fw = P(r0, y0, zc - 12.25)
    ul = (k["I"] - k["H"]) / np.linalg.norm(k["I"] - k["H"], axis=1)[:, None]
    rows = []
    for i in range(len(f["F_link"])):
        for sgn in (1, -1):          # both link senses: an envelope, not a claim about push/pull
            F = sgn * f["F_link"][i] * ul[i]
            Hp = k["H"][i]
            cols = [np.r_[v, np.zeros(3)] for v in (ex, ey, ez)]
            cols += [np.r_[v, np.cross(Fw - A, v)] for v in (ex, ey)]
            cols.append(np.r_[np.zeros(3), ez])
            x = np.linalg.solve(np.array(cols).T, -np.r_[F, np.cross(Hp - A, F)])
            rows.append((i, sgn, *x))
    r = np.array(rows)
    i_pk = int(np.argmax(f["F_link"]))
    out = {
        "link_peak_N": float(f["F_link"].max()),
        "aft_inplane_peak_N": float(np.max(np.hypot(r[:, 2], r[:, 4]))),
        "aft_clamp_peak_N": float(np.max(np.abs(r[:, 3]))),
        "fwd_radial_peak_N": float(np.max(np.abs(r[:, 5]))),
        "fwd_tangential_peak_N": float(np.max(np.abs(r[:, 6]))),
    }
    out["holddown_design_N"] = FS * (out["fwd_radial_peak_N"] + INERTIA_N)
    geo = {"H": k["H"][i_pk], "ul": ul[i_pk], "A": A, "Fw": Fw, "ex": ex, "ey": ey, "ez": ez,
           "P": P, "r0": r0, "zc": zc, "y0": y0}
    return out, geo


# ---------------------------------------------------------------- SCAD scene helpers
def v(p) -> str:
    return "[" + ", ".join(f"{float(c):.3f}" for c in p) + "]"


def seg(p, q, d, col) -> str:
    return (f'color("{col}") hull() {{ translate({v(p)}) sphere(d = {d}, $fn = 12); '
            f'translate({v(q)}) sphere(d = {d}, $fn = 12); }}\n')


def arrow(tail, vec, length, col, d=0.9) -> str:
    u = np.asarray(vec, float)
    u = u / np.linalg.norm(u)
    head = np.asarray(tail) + u * length
    ax = np.cross([0, 0, 1], u)
    ang = math.degrees(math.acos(np.clip(u[2], -1, 1)))
    if np.linalg.norm(ax) < 1e-9:
        ax = np.array([1.0, 0, 0])
    return (seg(tail, head - u * 2.2, d, col)
            + f'color("{col}") translate({v(head - u * 2.2)}) rotate(a = {ang:.2f}, v = {v(ax)}) '
              f'cylinder(d1 = {2.4 * d}, d2 = 0, h = 2.2, $fn = 16);\n')


def frame_box(P, x0, x1, y0, y1, z0, z1, col) -> str:
    pts = [P(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    return f'color("{col}") hull() {{ ' + " ".join(
        f"translate({v(p)}) cube(0.01, center = true);" for p in pts) + " }\n"


def servo_parts(g) -> str:
    P, r0, zc, y0 = g["P"], g["r0"], g["zc"], g["y0"]
    s = frame_box(P, r0 - W / 2, r0 + W / 2, -(1.5 + H), -1.5, zc - L / 2, zc + L / 2, "#2c3e50")
    s += frame_box(P, r0 - W / 2, r0 + W / 2, y0, y0 + LUG[1], zc - LUG[0] / 2, zc + LUG[0] / 2,
                   "#34495e")
    zh = zc + 12.25
    ys = y0 - 0.6 - 1.5
    s += frame_box(P, r0 - 1.9, r0 + 1.9, ys - 1.5, ys - 0.3, zh - 1.9, zh + 1.9,
                   "#95a5a6")                                     # 3.8 sq steel plate, #1-72
    s += seg(P(r0, y0, zh), P(r0, ys - 0.3, zh), 2.8, "#c9a227")  # compression sleeve
    s += seg(P(r0, y0 + LUG[1], zh), P(r0, ys - 1.35 - 0.5, zh), 1.85, "#bdc3c7")  # #1-72
    s += seg(P(r0, y0 + LUG[1], zh), P(r0, y0 + LUG[1] + 1.85, zh), 3.0, "#7f8c8d")  # #1 SHCS
    return s


def boss(az, z, r_in=48.6) -> tuple[str, list]:
    a, b = world(az, 36.0, z), world(az, r_in - 1.5, z)
    screw = seg(world(az, r_in - 5, z), world(az, r_in + 1.6, z), 2.0, "#bdc3c7")
    return seg(a, b, 7.2, "#e67e22") + screw, [a, b]


# ---------------------------------------------------------------- options
def option_hardware(opt: str, g, frc) -> tuple[str, list, list]:
    """SCAD for the option's hardware, interference probes [(name, points, radius)], and arrows."""
    P, r0, zc, y0 = g["P"], g["r0"], g["zc"], g["y0"]
    lug_edge = P(r0 + W / 2, y0 + LUG[1] / 2, zc - 12.25 - 0.5)        # forward lug outer edge
    out = g["ex"]
    scad, probes, arrows = "", [], []
    hold = frc["holddown_design_N"]
    if opt == "A":
        for z in (127.5, 146.0):   # as built (forward boss moved 124 -> 127.5)
            s, pts = boss(300.0, z)
            scad += s
            probes.append((f"boss az 300 Z {z:.0f}", np.linspace(pts[0], pts[1], 25), 3.6))
        # Route searched 2026-12-06 against the pod and the cover (>= 0.79 mm clear): clamped on the
        # forward boss top under the cover, off the boss edge at az 294.5, across at r 46.6 aft of
        # the tongue, pressing the lug's outer edge at Z 124 (just aft of the lug end, 117.4-121.4).
        p0 = world(300.0, 48.6, 127.5)
        pa = world(294.5, 48.2, 127.0)
        p1 = world(274.0, 46.6, 125.5)   # 6 mm strip: >= 0.66 mm clear at Z 125 (2026-12-06)
        tab_lug = P(r0 + W / 2, y0 + LUG[1] / 2, 125.0)
        p2 = tab_lug + out * 0.4
        scad += seg(p0, pa, 0.6, "#d5dbdb") + seg(pa, p1, 0.6, "#d5dbdb") + seg(p1, p2, 0.6,
                                                                                "#d5dbdb")
        probes.append(("spring tab (off the boss)",
                       np.vstack([np.linspace(pa, p1, 40), np.linspace(p1, p2, 12)]), 0.3))
        lug_edge = tab_lug
        arrows += [("hold-down on forward lug (design)", lug_edge + out * 6.0, -out, hold,
                    "#c0392b"),
                   ("tab reaction at forward boss (+ moment)", p0, world(300, 1, 0), hold,
                    "#8e44ad")]
    else:
        pad = lug_edge + out * 0.9
        scad += seg(pad, pad + out * 1.6, 3.0, "#1c1c1c")
        probes.append(("elastomer pad", np.linspace(pad, pad + out * 1.6, 8), 1.5))
        arrows.append(("pad force on forward lug (design)", lug_edge + out * 6.0, -out, hold,
                       "#c0392b"))
        if opt == "B":
            s, pts = boss(288.5, 154.5)
            scad += s
            probes.append(("boss az 288.5 Z 154.5", np.linspace(pts[0], pts[1], 25), 3.6))
        else:  # C: aft spring latch on the cover's aft edge, catching the pod's aft land
            p0, p1 = world(272.0, 48.0, 156.0), world(272.0, 45.5, 157.6)
            scad += seg(p0, p1, 1.2, "#16a085")
            probes.append(("aft latch", np.linspace(p0, p1, 10), 0.6))
    arrows += [("link force on horn (peak)", g["H"], g["ul"], frc["link_peak_N"], "#2980b9"),
               ("aft lug in-plane reaction (peak)", g["A"], g["ez"], frc["aft_inplane_peak_N"],
                "#27ae60"),
               ("aft lug clamp (screw, peak)", g["A"] + g["ey"] * 3, -g["ey"],
                frc["aft_clamp_peak_N"], "#f39c12")]
    return scad, probes, arrows


def arrow_scad(arrows) -> str:
    s = ""
    for _, tail, vec, n, col in arrows:
        s += arrow(np.asarray(tail, float), vec, 6.0 + 0.9 * n, col)
    return s


def render(scene: Path, png: Path, eye, centre, size=(1300, 1000)) -> None:
    cam = ",".join(f"{c:.2f}" for c in (*eye, *centre))
    subprocess.run(["openscad", "-o", str(png), f"--imgsize={size[0]},{size[1]}",
                    f"--camera={cam}", "--projection=o", "--colorscheme=Tomorrow", str(scene)],
                   check=True, capture_output=True)


# ---------------------------------------------------------------- main
def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--scratch", type=Path)
    ap.add_argument("--reuse", action="store_true", help="reuse pod/cover STLs in --scratch")
    ap.add_argument("--only", default="A,B,C", help="options to draw (A is the adopted design)")
    a = ap.parse_args(argv)
    work = a.scratch or Path(tempfile.mkdtemp(prefix="brief_l_cov_"))
    work.mkdir(parents=True, exist_ok=True)
    frc, g = compute_forces()
    params = bm.NAC / "nozzle_servo_f1b_params.scad"
    meshes: dict[str, tuple[Any, Any, Any, Any]] = {}
    for key, span in (("base", None), ("A", SPAN_A)):
        d = work / key
        d.mkdir(exist_ok=True)
        nac = d / "nac" if a.reuse and (d / "nac").exists() else bm.stage(params, d)
        if span and not a.reuse:
            f = nac / "nacelle_nozzle_servo_64mm.scad"
            t = f.read_text().replace("[251.5, 292.0] : [250.0, 292.0]",
                                      f"[{span[0]}, {span[1]}] : [250.0, 292.0]")
            f.write_text(t)
        if a.reuse and (d / "pod.stl").exists():   # re-draw only (geometry unchanged)
            pod = trimesh.load_mesh(d / "pod.stl")
        else:
            pod = bm._render(nac / "nacelle_pod_64mm_tandem.scad", d / "pod.stl")
            bm._render(bm._scad(d, "cov", "nsv_cover();"), d / "cover.stl")
        box = trimesh.creation.box(extents=[110, 80, 90],
                                   transform=trimesh.transformations.translation_matrix(
                                       [0, -40, 135]))
        crop = pod.slice_plane([0, 0, 95], [0, 0, 1]).slice_plane([0, 0, 175], [0, 0, -1])
        crop = crop.slice_plane([0, -20, 0], [0, -1, 0])
        crop.export(d / "pod_crop.stl")
        meshes[key] = (pod, d / "pod_crop.stl", d / "cover.stl", box)
    report = {"forces": {k: round(v_, 3) for k, v_ in frc.items()}, "options": {}}
    centre = world(276.0, 44.0, 137.0)
    eye_ext = world(276.0, 260.0, 150.0)
    eye_int = world(282.0, 260.0, 175.0)
    eye_obl = world(330.0, 220.0, 205.0)
    skin_cut = ("difference() { cylinder(r = 90, h = 200, $fn = 8); "
                "translate([0, 0, -1]) cylinder(r = 43.5, h = 202, $fn = 180); }")
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.image as mpimg
    import matplotlib.pyplot as plt
    for opt in a.only.split(","):
        pod, crop, cov_path, _ = meshes["A" if opt == "A" else "base"]
        hw, probes, arrows = option_hardware(opt, g, frc)
        inter: dict[str, float] = {}
        cov_mesh = trimesh.load_mesh(cov_path)
        for name, pts, rad in probes:   # one small field per part (a single 80 mm field ran OOM)
            if name.startswith("boss"):  # a boss is pod material by design: see KEEPOUT below
                continue
            pts = np.asarray(pts, float)
            bx = [pts.min(0) - 8, pts.max(0) + 8]
            dmin = float(np.min(MeshField(pod, box=bx, max_edge=0.3)(pts)) - rad)
            if opt == "A":                # the tab must also clear the cover (pads touch it)
                dmin = min(dmin, float(np.min(MeshField(cov_mesh, box=bx, max_edge=0.3)(pts))
                                       - rad))
            inter[name] = round(dmin, 2)
        inter.update(KEEPOUT[opt])
        report["options"][opt] = {"interference_mm (negative = clash with pod)": inter}
        ext = work / f"ext_{opt}.scad"
        ext.write_text(f'color("#d0d3d4") import("{crop}");\n'
                       f'color("#5dade2") import("{cov_path}");\n'
                       + (hw if opt != "C" else hw))
        inn = work / f"int_{opt}.scad"
        inn.write_text(f'color("#d0d3d4") difference() {{ import("{crop}"); {skin_cut} }}\n'
                       + servo_parts(g) + hw + arrow_scad(arrows))
        render(ext, work / f"ext_{opt}.png", eye_ext, centre)
        render(inn, work / f"int_{opt}.png", eye_int, centre)
        render(inn, work / f"obl_{opt}.png", eye_obl, centre)
        fig = plt.figure(figsize=(20, 15))
        gs = fig.add_gridspec(2, 2)
        for j, (img, ttl) in enumerate((
                (work / f"ext_{opt}.png", "Exterior: cover fitted (looking radially in)"),
                (work / f"int_{opt}.png", "Interior: cover and skin removed (radial view)"),
                (work / f"obl_{opt}.png", "Interior: oblique view (radial forces visible)"))):
            ax = fig.add_subplot(gs[j // 2, j % 2])
            ax.imshow(mpimg.imread(img))
            ax.set_title(ttl, fontsize=13, fontweight="bold")
            ax.axis("off")
        ax = fig.add_subplot(gs[1, 1])
        ax.axis("off")
        y = 0.97
        ax.text(0, y, "Force vectors (arrow length grows with load)", fontweight="bold",
                fontsize=11, va="top")
        for name, _, _, n, col in arrows:
            y -= 0.065
            ax.text(0, y, "■", color=col, fontsize=14, va="top")
            ax.text(0.07, y, f"{name}: {lbf(n)}", fontsize=10, va="top")
        y -= 0.09
        ax.text(0, y, "Part interactions (clearance to pod and cover, mm)", fontweight="bold",
                fontsize=11, va="top")
        for name, dmin in inter.items():
            y -= 0.06
            ax.text(0, y, f"{name}: {dmin:+.2f}  {'CLASH' if dmin < 0 else 'clear'}",
                    fontsize=10, va="top", color="#c0392b" if dmin < 0 else "k")
        y -= 0.09
        notes = {
            "A": ["ADOPTED (owner 2026-12-06). Upper edge az 292 -> 306 (~11 mm at r 48).",
                  "M2 bosses at az 300, Z 127.5 and 146 carry the cover; the forward one anchors",
                  "the 0.381 x 6 mm 301 spring tab (contact Z 125) on the forward lug."],
            "B": ["One screw at the aft-upper corner (edge rule waived: about 2.9 vs 3.6 mm).",
                  "Forward lug held by an elastomer pad on the cover's lug tab: the cover",
                  "fixing then carries the hold-down load (J2-type dependence)."],
            "C": ["No cover screws: forward tongue under the skin lip + aft spring latch.",
                  "Forward lug held by the cover pad as B; retention rests on the latch.",
                  "Latch catch on the 2 mm aft land before the housing (Z 158.25-160.25)."],
        }[opt]
        for line in notes:
            y -= 0.055
            ax.text(0, y, line, fontsize=9.5, va="top")
        fig.suptitle(f"Brief L - cover and forward-lug hold-down, option {opt} (J1a, starboard)",
                     fontsize=15, fontweight="bold")
        fig.text(0.5, 0.035, "Views: aft (nozzle) at the top, forward (intake) at the bottom; "
                 "orange = cover bosses, grey = aft tapped steel plate, gold = sleeve, "
                 "dark = CM07 case. "
                 "Hold-down parts are schematic (placement, not final shape).",
                 ha="center", fontsize=10)
        fig.text(0.5, 0.01, "Analytical, unreviewed - ENGINEERING REVIEW REQUIRED. Forces: design "
                 "values from nozzle64_f1_drive.py; hold-down = 2.25 x (peak radial + inertia).",
                 ha="center", color="#c0392b")
        fig.tight_layout(rect=(0, 0.03, 1, 0.95))
        fig.savefig(FIG / f"brief_l_cover_options_{opt}.png", dpi=80)
        plt.close(fig)
    (FIG / "brief_l").mkdir(exist_ok=True)
    (FIG / "brief_l" / "cover_options.json").write_text(json.dumps(report, indent=1))
    print(json.dumps(report, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
