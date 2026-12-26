#!/usr/bin/env python3
"""winch_hardware_sizing.py -- winch pawl spring, insert and FDM wall sizing (Theme H S7).

  1. Pawl engagement, on the committed STLs: does the pawl nose reach a ratchet tooth?
  2. Pawl release statics: line tension at cam-out against locking-face angle and friction.
  3. Pawl spring: installed length, force at release, shear stress, shim step.
  4. Keeper-bar post: heat-set insert, boss wall, post and bar stress, mass.
  5. Servo column wall in torsion at servo stall, and each pedestal is one connected body.

Inputs marked ASSUMED or UNVERIFIED are not from an opened manufacturer document.
Usage: python3 tools/winch_hardware_sizing.py [--fig]
Exit 1 while any check fails (the pawl engagement check fails on the 2026-12-26 parts).

Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP
AI note: Written by Claude (Anthropic) under the author's direction, 2026-12-26.
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""

from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

import numpy as np
import trimesh
from shapely import affinity
from shapely.geometry import Polygon

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from fdm_materials import PA12_CF, design  # noqa: E402

STL = ROOT / "airframe/stls/fuselage/cargo"
FIG = ROOT / "docs/figures/winch_pawl_engagement.png"
LBF, IN = 4.4482, 25.4

# Winch (docs/CARGO_WINCH_SPECIFICATION.md 3.3, 3.4, 3.6)
SHED_N, R_LINE = 8.0, 10.3
R_CONTACT, TOOTH_H = 14.0, 2.0          # mid-tooth radius, tooth height
PAWL_L, PAWL_SPRING_AT = 18.0, 15.0
PIVOT = (18.0, 4.0)                     # (Y, Z) in generate_cargo_mounts.make_winch_pedestal_stbd
MU = (0.15, 0.25, 0.35)                 # printed on printed, ASSUMED band
LOCK_FACE_DEG = 8.0

# Spring: Lee Spring CI 012E 05 S; catalog values from a search excerpt, UNVERIFIED
SPRING_PN = "Lee Spring CI 012E 05 S"
SPRING = {"od": 0.180, "wire": 0.012, "free": 0.500,
          "solid": 0.086, "rate": 1.42, "max_load": 0.57}
SPRING_N, SPRING_TOL_N = 1.0, 0.2
SHIM_IN = 0.004                         # McMaster 98126A017: 0.125 ID x 0.1875 OD x 0.004 in

# Insert: McMaster 94459A240, #2-56 x 0.157 in, max hole 0.129 in, min material 0.187 in
INS_HOLE, INS_L = 0.128 * IN, 0.157 * IN
BOSS_WALL = 1.6                         # skill 3d-print-design, screw boss wall minimum, mm
POST_X, POST_Y, POST_H = 6.5, 6.5, 8.0  # KEEPER_POST_* in generate_cargo_mounts.py
BAR_W, BAR_T, BAR_SPAN = 15.5, 1.0, 43.0
SERVO_X, SERVO_Y, COL_WALL = 31.9, 32.0, 2.0   # SERVO_ENV, CRADLE_WALL in the generator
STALL_NMM = 4.5 * 98.07                 # REF-SENSOR-071, 6 V stall
FOS = 4.0                               # joint factor of safety used for the belly panel fasteners


def section(name: str, x: float) -> Polygon:
    mesh = trimesh.load(STL / name)
    cut = mesh.section(plane_origin=[x, 0, 0], plane_normal=[1, 0, 0])
    polys = [Polygon(np.asarray(d)[:, 1:]).buffer(0) for d in cut.discrete if len(d) > 3]
    polys.sort(key=lambda p: -p.area)
    out = polys[0]
    for p in polys[1:]:
        inside = out.contains(p.representative_point())
        out = out.difference(p) if inside else out.union(p)
    return out


def engagement(fig: bool) -> bool:
    """Lower the pawl on the ring at every ring phase; the catch works only if some phase lets
    the nose drop between teeth by at least half the tooth height."""
    ring = section("cargo_winch_spool_r2.stl", -12.5)
    pawl = affinity.scale(section("cargo_winch_pawl.stl", 0.01), -1, 1, origin=(0, 0))

    def pose(a: float) -> Polygon:
        return affinity.translate(affinity.rotate(pawl, a, origin=(0, 0)), *PIVOT)

    rest = []
    for phase in np.arange(0.0, 15.0, 0.5):
        r = affinity.rotate(ring, phase, origin=(0, 0))
        a = -70.0
        while a < 60.0 and pose(a).intersection(r).area < 1e-3:
            a += 0.25
        rest.append((a - 0.25, phase))
    drop = math.radians(max(rest)[0] - min(rest)[0]) * PAWL_L
    ok = drop >= TOOTH_H / 2
    verdict = "PASS" if ok else "FAIL -- the arm rides the tooth tips, the nose never engages"
    print(f"1) pawl nose rises and falls {drop / IN:.3f} in ({drop:.2f} mm) as the ring turns one "
          f"tooth; tooth height {TOOTH_H / IN:.3f} in ({TOOTH_H:.1f} mm): "
          f"{verdict}")
    if fig:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        a, phase = max(rest)
        fg, ax = plt.subplots(figsize=(6, 5.4))
        for g, c, lab in ((affinity.rotate(ring, phase, origin=(0, 0)), "tab:blue", "ratchet ring"),
                          (pose(a), "tab:red", "pawl, as low as it goes"),
                          (section("cargo_winch_pedestal_stbd.stl", -19.0), "gray",
                           "pedestal (other X plane)")):
            for i, h in enumerate(getattr(g, "geoms", [g])):
                xs, ys = np.array(h.exterior.xy) / IN
                ax.plot(xs, ys, color=c, label=lab if i == 0 else None)
        ax.add_patch(plt.Rectangle((-3.5 / IN, 16 / IN), BAR_W / IN, BAR_T / IN, color="tab:orange",
                                   label="keeper bar"))
        ax.set(aspect="equal", xlabel="aft of axle, in", ylabel="above axle, in",
               title="Pawl arm rides the tooth tips; nose never engages")
        ax.legend(fontsize=7, loc="lower left")
        fg.tight_layout()
        fg.savefig(FIG, dpi=150)
    return ok


def spring_forces() -> tuple[float, float]:
    """Spring force engaged and with the pawl lifted one tooth height, N."""
    lift = TOOTH_H * PAWL_SPRING_AT / PAWL_L
    return SPRING_N, SPRING_N + SPRING["rate"] * LBF / IN * lift


def release() -> None:
    """Moment balance about the pivot, pivot on the tooth's tangent line:
    T L tan(face - phi) = Fs a, T r_contact = F_line r_line."""
    f1 = spring_forces()[1]
    need = SHED_N * R_LINE / R_CONTACT
    print(f"2) tooth force at {SHED_N / LBF:.2f} lbf ({SHED_N:.1f} N) line tension: "
          f"{need / LBF:.2f} lbf ({need:.2f} N).  Pivot on the tooth tangent, spring at release")
    for face in (LOCK_FACE_DEG, 20.0, 25.0, 30.0):
        row = []
        for mu in MU:
            d = math.radians(face) - math.atan(mu)
            if d <= 0:
                row.append("locks solid")
            else:
                f = f1 * PAWL_SPRING_AT / (PAWL_L * math.tan(d)) * R_CONTACT / R_LINE
                row.append(f"{f / LBF:.2f} lbf ({f:.1f} N)")
        print(f"   face {face:4.1f} deg: " + ", ".join(f"mu {m}: {r}" for m, r in zip(MU, row)))


def spring() -> bool:
    s = SPRING
    f0, f1 = spring_forces()
    length = [s["free"] - f / LBF / s["rate"] for f in (f0, f1)]
    dm = s["od"] - s["wire"]
    c = dm / s["wire"]
    wahl = (4 * c - 1) / (4 * c - 4) + 0.615 / c
    tau = wahl * 8 * f1 / LBF * dm / (math.pi * s["wire"] ** 3) / 1000
    step = s["rate"] * SHIM_IN * LBF
    ok = length[1] > s["solid"] and f1 / LBF < s["max_load"]
    print(f"3) {SPRING_PN}: engaged {f0 / LBF:.3f} lbf ({f0:.2f} N) at {length[0]:.3f} in "
          f"({length[0] * IN:.2f} mm); released {f1 / LBF:.3f} lbf ({f1:.2f} N) at "
          f"{length[1]:.3f} in ({length[1] * IN:.2f} mm); solid {s['solid']:.3f} in; "
          f"max {s['max_load']:.2f} lbf\n"
          f"   shear {tau:.0f} ksi ({tau * 6.895:.0f} MPa) at release (Wahl); "
          f"one shim {step:.3f} N, "
          f"so +/-{SPRING_TOL_N} N is {SPRING_TOL_N / step:.0f} shims: "
          f"{'PASS' if ok else 'FAIL'}")
    return ok


def keeper() -> bool:
    """One post takes the whole shed load, vertically or sideways (one pedestal cracked)."""
    wall = (min(POST_X, POST_Y) - INS_HOLE) / 2
    sig = design("tensile_ult_mpa")                     # Z-loaded, 0.5 knockdown ASSUMED
    pull = 0.577 * sig * math.pi * INS_HOLE * INS_L
    inertia = POST_Y * POST_X ** 3 / 12 - math.pi * INS_HOLE ** 4 / 64
    bend = SHED_N * POST_H * POST_X / 2 / inertia
    bar = SHED_N * BAR_SPAN / 4 / (BAR_W * BAR_T ** 2 / 6)
    mass = POST_X * POST_Y * POST_H * PA12_CF["rho_g_cc"] / 1000
    print(f"4) boss wall {wall / IN:.3f} in ({wall:.2f} mm) vs {BOSS_WALL / IN:.3f} in "
          f"({BOSS_WALL:.1f} mm) minimum; post about {mass:.2f} g\n"
          f"   insert pull-out {pull / LBF:.0f} lbf ({pull:.0f} N) by hole-wall shear, FS "
          f"{pull / SHED_N:.0f}; post bending {bend:.1f} MPa, FS {sig / bend:.0f}; "
          f"bar bending {bar:.0f} MPa ({bar / 6.895:.1f} ksi)")
    ok = wall >= BOSS_WALL - 0.01 and min(pull / SHED_N, sig / bend) >= FOS
    print(f"   {'PASS' if ok else 'FAIL'} (needs FS >= {FOS:.0f})")
    return ok


def pedestals() -> bool:
    """Thin-walled closed tube (Bredt): shear = T / (2 A t).  The servo stall
    torque is the largest torque the cradle can see."""
    area = (SERVO_X - COL_WALL) * (SERVO_Y + COL_WALL)
    tau = STALL_NMM / (2 * area * COL_WALL)
    allow = 0.577 * design("tensile_ult_mpa")
    print(f"5) servo column wall {COL_WALL / IN:.3f} in ({COL_WALL:.1f} mm): shear {tau:.2f} MPa "
          f"at servo stall, FS {allow / tau:.0f}")
    ok = allow / tau >= FOS
    for side in ("port", "stbd"):
        mesh = trimesh.load(STL / f"cargo_winch_pedestal_{side}.stl")
        n = len(mesh.split(only_watertight=False))
        print(f"   {side} pedestal: {n} connected bod{'y' if n == 1 else 'ies'}: "
              f"{'PASS' if n == 1 else 'FAIL -- loose pieces'}")
        ok = ok and n == 1
    return ok


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--fig", action="store_true", help=f"write {FIG.relative_to(ROOT)}")
    ok = engagement(ap.parse_args().fig)
    release()
    ok = spring() and ok
    ok = keeper() and ok
    ok = pedestals() and ok
    print(f"RESULT: {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
