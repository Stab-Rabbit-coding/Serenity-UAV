#!/usr/bin/env python3
"""winch_hardware_sizing.py -- cargo winch checks on the committed parts (Theme H S7).

The winch is option C of Brief S7-PAWL (owner 2026-12-26): one greased flat clutch sets the shed
load, the pawl only locks.  A steel tube turns in a bearing in each pedestal.  The ratchet ring and
a spring collar are pinned to the tube; the drum turns on it, clamped between two linings.

  1. Clashes between every printed and bought part, pawl seated, half and fully lifted.
  2. Pawl: does the nose reach a tooth at every ring phase, and which lift clears them all?
  3. Clutch: spring force for the shed load, friction band, one spring broken, shim step.
  4. Pawl spring and the solenoid pull it needs.
  5. Strength: tooth, pawl arm, pivot, cross pins and their slots, dogs, coupler, tube, bearings.
  6. Keeper-bar post: insert, boss wall, post and bar stress.
  7. Servo column wall; each printed part is one watertight body.
  8. Spool angle: flux of the ring magnet at the AK7455, and whether the field turns one way.

ASSUMED: lining friction 0.10 +/-30 % (greased; US 5,964,334 gives 0.05 to 0.14 for wet friction
materials), sliding friction equal to static.  Values marked UNVERIFIED are not from an opened
manufacturer document.
Usage: python3 tools/winch_hardware_sizing.py [--fig]     exit 1 while any check fails

Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP
AI note: Written by Claude (Anthropic) under the author's direction, 2026-12-26.
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""

from __future__ import annotations

import argparse
import itertools
import math
import sys
from pathlib import Path

import numpy as np
import trimesh
from shapely import affinity
from shapely.geometry import Polygon
from shapely.geometry.base import BaseGeometry

ROOT = Path(__file__).resolve().parent.parent
STL = ROOT / "airframe/stls/fuselage/cargo"
FIG = ROOT / "docs/figures/winch_pawl_engagement.png"
sys.path[:0] = [str(ROOT / "tools"), str(STL)]
import generate_cargo_mounts as g  # noqa: E402
from fdm_materials import PA12_CF, design  # noqa: E402

LBF, IN, G0 = 4.4482, 25.4, 9.80665
SHED_N, R_LINE = 8.0, 10.3              # OD-15; first line layer
ONE_G_N, SLUNG_G = 0.2268 * G0, 2.5     # 8 oz payload; OD-15 limit
MU, DRIFT = 0.10, 0.30
STALL_NMM = 4.0 * 98.0665               # REF-SENSOR-071 at RAIL-2 5.4 V (interpolated, ESTIMATE)
STALL_6V_NMM = 4.5 * 98.0665
SOL_PULL_N = 0.080 * G0                 # Adafruit 2776 at 3 mm, REF-SENSOR-073

# Clutch spring: wave washer 0.440 ID x 0.618 OD, 0.040 in free, 3 to 5 lbf at 0.025 in.
# PIC Design D6-5 / SDP/SI A7X9-3W06108, search excerpts, UNVERIFIED.  Thickness ASSUMED.
WAVE = {"free": 0.040, "work": 0.025, "load": 4.0, "tol": 1.0, "t": 0.008}
FLAT_IN, CLUTCH_SHIM_IN = 0.010, 0.002

# Pawl spring: Lee Spring CI 012E 05 S; catalog values from a search excerpt, UNVERIFIED
SPRING_PN = "Lee Spring CI 012E 05 S"
SPRING = {"od": 0.180, "wire": 0.012, "free": 0.500,
          "solid": 0.086, "rate": 1.42, "max_load": 0.57}

# Insert: McMaster 94459A240, #2-56 x 0.157 in, max hole 0.129 in, min material 0.187 in
INS_HOLE, INS_L = 0.128 * IN, 0.157 * IN
BOSS_WALL = 1.6                         # skill 3d-print-design, screw boss wall minimum, mm
POST_X, POST_Y, POST_H = 6.5, 6.5, 5.5  # KEEPER_POST_*, KEEPER_TOP_Z - PED_TOP
BAR_W, BAR_T, BAR_SPAN = 15.5, 1.0, 43.0
SERVO_G, CRASH_G = 20.6, 79.4           # REF-SENSOR-071; crash factor of winch_foot_strength.py
BRG_C0_N = 50 * LBF                     # lowest listing for this size, UNVERIFIED
YIELD_304 = 205.0                       # MPa, ASTM A276 304 annealed minimum, REQUIRES VERIFICATION
FOS = 4.0                               # joint factor of safety used for the belly panel fasteners
WIND_IN = 1.5                           # deg the servo turns the ring before the nose can lift
MAG_BR = 1.28                           # T, ASSUMED N42 remanence; the magnet is not sourced
FLUX_MT = (10.0, 70.0)                  # AK7455 operating flux density, REF-SENSOR-008
PARTS = [n for n in g.WINCH_REV_S_PARTS if "fairlead" not in n]


def lbf(n: float) -> str:
    return f"{n / LBF:.2f} lbf ({n:.1f} N)"


def verdict(ok: bool) -> str:
    return "PASS" if ok else "FAIL"


def parts() -> dict[str, trimesh.Trimesh]:
    return {n[12:-4]: trimesh.load_mesh(STL / n) for n in PARTS}


def clashes(printed: dict[str, trimesh.Trimesh], lift: float) -> bool:
    bad = []
    for a in (0.0, lift / 2, lift):
        s = {**printed, **g.winch_hardware()}
        if a:                            # the ring is wound in first, then the solenoid lifts
            s["pawl"] = g.moved(s["pawl"], turn(a, g.PAWL_PIVOT))
            pull = math.radians(a) * (g.PAWL_PIVOT[1] - g.SOL_Z)
            s["plunger"] = g.moved(s["plunger"], g._T(0, pull, 0))
            for n in ("ratchet_ring", "tube", "ring pin", "collar pin", "clutch_collar",
                      "pressure_plate"):
                s[n] = g.moved(s[n], turn(-WIND_IN))
        for x, y in itertools.combinations(s, 2):
            if {x, y} == {"pawl", "pawl spring"} or (a and "dog_coupler" in (x, y)):
                continue                 # spring rests on the arm; the coupler turns with the tube
            v = trimesh.boolean.intersection([s[x], s[y]], engine="manifold").volume
            if v > 0.02:
                bad.append(f"{x} x {y} {v:.2f} mm3 (pawl at {a:.1f} deg)")
    print(f"1) clashes, {len(s)} parts, pawl seated, half and fully lifted: {bad or 'none'}")
    return not bad


def turn(deg: float, about: tuple[float, float] = (0.0, 0.0)) -> np.ndarray:
    return trimesh.transformations.rotation_matrix(math.radians(deg), [1, 0, 0], [0, *about])


def engagement(ring: BaseGeometry, pawl: BaseGeometry) -> tuple[float, float]:
    """Nose rise and fall over one tooth, mm, and the lift that clears every phase, deg."""
    rest = []
    for phase in np.arange(0.0, 15.0, 0.25):
        r = affinity.rotate(ring, -phase, origin=(0, 0))
        a = 20.0
        while a > -20 and affinity.rotate(pawl, a, origin=g.PAWL_PIVOT).intersection(r).area < .02:
            a -= 0.1
        rest.append(a + 0.1)
    return math.radians(max(rest) - min(rest)) * g.PAWL_STRUT, max(rest)


def section(mesh: trimesh.Trimesh, x: float) -> Polygon:
    cut = mesh.section(plane_origin=[x, 0, 0], plane_normal=[1, 0, 0])
    if cut is None:
        raise ValueError(f"no section at x {x}")
    return max((Polygon(np.asarray(d)[:, 1:]).buffer(0) for d in cut.discrete),
               key=lambda p: p.area)


def pawl_check(printed: dict[str, trimesh.Trimesh], fig: bool) -> tuple[bool, float]:
    ring, pawl = section(printed["ratchet_ring"], -11.5), section(printed["pawl"], -11.5)
    drop, lift = engagement(ring, pawl)
    # negative control: an arm on the tangent line rides the tooth tips
    ctl = engagement(ring, pawl.union(Polygon([g._uv(12, 2), g._uv(16, 2), g._uv(16, 18),
                                               g._uv(12, 18)])))[0]
    ok = drop >= g.RING_TOOTH_H / 2 > ctl
    print(f"2) pawl nose rises and falls {drop / IN:.3f} in ({drop:.2f} mm) over one tooth of "
          f"{g.RING_TOOTH_H / IN:.3f} in; {lift:.1f} deg clears them all; control, arm on the "
          f"tangent: {ctl / IN:.3f} in: {verdict(ok)}")
    if fig:
        draw(ring, pawl, lift + 1.5, printed)
    return ok, lift + 1.5


def hold(clamp: float, f: float = 1.0) -> float:
    """Line tension, N, that slips the drum: two lining faces plus rubbing on the tube."""
    r = (g.LINING_R0 + g.LINING_R1) / 2                 # uniform wear
    return 2 * MU * f * clamp * r / (R_LINE - MU * f * g.BORE_R)


def clutch() -> bool:
    need = SHED_N / hold(1.0)
    k = 2 * WAVE["load"] / (WAVE["free"] - WAVE["work"])     # one nested pair, lbf/in
    stack_k = k / 2                                          # two pairs in series
    height = 2 * (WAVE["work"] + WAVE["t"]) + FLAT_IN
    shims = g.SPRING_GAP / IN - height
    have = 2 * WAVE["load"] * LBF
    trim = (need - have) / LBF / stack_k
    step = stack_k * CLUTCH_SHIM_IN * LBF / need
    broken = (k * k / 2) / (k + k / 2) / stack_k              # one of the four gives no force
    lo, hi = hold(need, 1 - DRIFT), hold(need, 1 + DRIFT)
    b, blo = hold(need * broken), hold(need * broken, 1 - DRIFT)
    ok = 0 <= shims - trim and trim > -0.5 * (WAVE["free"] - WAVE["work"]) * 2 and blo > ONE_G_N
    print(f"3) clutch springs must press {lbf(need)}; two nested pairs give "
          f"{2 * (WAVE['load'] - WAVE['tol']):.0f} to {2 * (WAVE['load'] + WAVE['tol']):.0f} lbf "
          f"at {height:.3f} in (UNVERIFIED), room {g.SPRING_GAP / IN:.3f} in: shims "
          f"{shims + trim:.3f} in\n"
          f"   sheds at {lbf(hold(need))}, {lbf(lo)} to {lbf(hi)} over friction +/-30 %; low end "
          f"{lo / ONE_G_N:.2f} g\n"
          f"   one of four washers broken: {broken * 100:.0f} % of the force, holds "
          f"{b / ONE_G_N:.2f} g, {blo / ONE_G_N:.2f} g with friction 30 % down\n"
          f"   one {CLUTCH_SHIM_IN:.3f} in shim, or that much lining wear, moves it "
          f"{step * 100:.0f} %; lining pressure "
          f"{need / (math.pi * (g.LINING_R1 ** 2 - g.LINING_R0 ** 2)):.2f} MPa: {verdict(ok)}")
    if lo / ONE_G_N < SLUNG_G:
        print(f"   NOTE: the low end is under the {SLUNG_G} g slung limit (accepted in the brief)")
    return ok


def pawl_spring(lift: float) -> bool:
    arm_s, arm_p = g.PAWL_PIVOT[1] - g.SPRING_Z, g.PAWL_PIVOT[1] - g.SOL_Z
    f0 = (SPRING["free"] - g.SPRING_LEN / IN) * SPRING["rate"] * LBF
    f1 = f0 + SPRING["rate"] * LBF / IN * math.radians(lift) * arm_s
    pull = f1 * arm_s / arm_p
    ok = f1 / LBF < SPRING["max_load"] and SOL_PULL_N > pull
    print(f"4) {SPRING_PN}: {lbf(f0)} at {g.SPRING_LEN / IN:.3f} in, {lbf(f1)} lifted; the "
          f"solenoid must pull {lbf(pull)} over {math.radians(lift) * arm_p / IN:.3f} in; the part "
          f"found gives {lbf(SOL_PULL_N)}: {SOL_PULL_N / pull:.1f} x: {verdict(ok)}")
    return ok


def strength() -> bool:
    """Governing case: servo stalled against a seated pawl.  Ring, pawl, collar and plate print flat
    (loaded in X-Y).  The coupler prints on end: its ears load in X-Y, its stub in torsion across
    the layers.  The spline bore itself is not computed."""
    sig, sig_z = design("tensile_ult_mpa", z_loaded=False), design("tensile_ult_mpa")
    f = STALL_NMM / g.R_CONTACT
    base = 2 * math.pi * 13.0 / g.RING_N - g.RING_TOOTH_H * math.tan(math.radians(10))
    r_t, wall = g.TUBE_OD / 2, (g.TUBE_OD - g.TUBE_ID) / 2
    arm = (r_t + g.PIN_L / 2) / 2
    slot = STALL_NMM / (2 * arm) / ((g.PIN_L / 2 - r_t) * g.PIN_D)
    ear_r = (g.TUBE_ID / 2 + r_t) / 2
    ear = STALL_NMM / (2 * ear_r)
    pull = 2 * LBF * (WAVE["load"] + WAVE["tol"]) / 2
    web = 2.1                                            # collar and ring behind the pin slot
    i_tube = math.pi * (g.TUBE_OD ** 4 - g.TUBE_ID ** 4) / 64
    r_s = g.TUBE_ID / 2 - 0.12
    side = SLUNG_G * SHED_N
    bend = side * 38.0 / 4 * r_t / i_tube
    fs = {
        "ring tooth": sig / (f * g.RING_TOOTH_H / (3.0 * base ** 2 / 6)),
        "pawl arm": sig / (f * 3.6 / (3.0 * 4.0 ** 2 / 6)),
        "pivot screw": 0.577 * YIELD_304 / (f / 2 / (math.pi * 1.6 ** 2 / 4)),
        "pin slot bearing": sig / slot,
        "cross pin shear": 0.577 * YIELD_304 / (
            STALL_NMM / g.TUBE_OD / (math.pi * g.PIN_D ** 2 / 4)),
        "tube at the pin": YIELD_304 / (STALL_NMM / g.TUBE_OD / (g.PIN_D * wall)),
        "collar web": 0.577 * sig / (pull / (2 * (g.PIN_SLOT_R - r_t) * web)),
        "coupler ears": 0.577 * sig / (ear / (g.DOG_EAR_W * 3.3)),
        "ear bearing": sig / (ear / (wall * 3.3)),
        "coupler stub torsion": 0.577 * sig_z / (STALL_NMM * r_s / (math.pi / 2 * (
            r_s ** 4 - (g.SPLINE_BORE_D / 2) ** 4))),
        "tube bending, 2.5 x shed": YIELD_304 / bend,
        "bearing static": BRG_C0_N / (side / 2 * 1.0),
    }
    low = min(fs, key=lambda k: fs[k])
    ok = fs[low] >= FOS
    print(f"5) servo stall {STALL_NMM / 1000:.2f} N-m on a seated pawl: tooth load {lbf(f)}\n   FS "
          + ", ".join(f"{k} {v:.1f}" for k, v in fs.items())
          + f"\n   lowest {low} {fs[low]:.1f}, required {FOS:.0f}: {verdict(ok)}")
    return ok


def keeper() -> bool:
    """One post takes the whole shed load, vertically or sideways (one pedestal cracked)."""
    wall = (min(POST_X, POST_Y) - INS_HOLE) / 2
    sig = design("tensile_ult_mpa")                     # Z-loaded, 0.5 knockdown ASSUMED
    pull = 0.577 * sig * math.pi * INS_HOLE * INS_L
    inertia = POST_Y * POST_X ** 3 / 12 - math.pi * INS_HOLE ** 4 / 64
    bend = SHED_N * POST_H * POST_X / 2 / inertia
    bar = SHED_N * BAR_SPAN / 4 / (BAR_W * BAR_T ** 2 / 6)
    ok = wall >= BOSS_WALL - 0.01 and min(pull / SHED_N, sig / bend) >= FOS
    print(f"6) keeper boss wall {wall / IN:.3f} in ({wall:.2f} mm) vs {BOSS_WALL:.1f} mm; insert "
          f"pull-out FS {pull / SHED_N:.0f}; post bending FS {sig / bend:.0f}; bar {bar:.0f} MPa: "
          f"{verdict(ok)}")
    return ok


def bodies(printed: dict[str, trimesh.Trimesh]) -> bool:
    """Servo posts as two cantilevers from the port upright.  Stall torque is a couple between the
    ears; a crash pulls the servo's mass sideways or down at its body center.  The fore post is
    checked alone for half of each, in its weak direction, across the print layers."""
    wide = 2 * g.SERVO_POST_W + 0.8
    deep = g.SERVO_ENV[2]
    root = 25.0
    couple = STALL_6V_NMM / (g.SERVO_EAR_Y[1] - g.SERVO_EAR_Y[0])
    crash = SERVO_G / 1000 * CRASH_G * 9.80665 / 2
    arm = (g.SERVO_BODY[0] + g.SERVO_BODY[1]) / 2 - root
    bend = couple * (g.SERVO_EAR_X - root) * 6 / (wide * deep ** 2) + crash * arm * 6 / (
        deep * wide ** 2)
    fs = design("tensile_ult_mpa") / bend
    loose = [n for n, m in printed.items()
             if len(m.split(only_watertight=False)) != 1 or not m.is_watertight]
    grams = {n: m.volume * PA12_CF["rho_g_cc"] / 1000 for n, m in printed.items()}
    ok = fs >= FOS and not loose
    print(f"7) servo post {bend:.1f} MPa at stall plus crash: FS {fs:.0f}; loose or open parts: "
          f"{loose or 'none'}: {verdict(ok)}\n   printed, g: "
          + ", ".join(f"{n} {v:.1f}" for n, v in grams.items())
          + f"; total {sum(grams.values()):.1f}")
    return ok


def ring_field(p: np.ndarray, ri: float, ro: float, length: float) -> np.ndarray:
    """Flux density, mT, at p (mm, ring axis along X) of a ring magnetised along +Y: sheets of
    magnetic charge M.n on the outer and inner faces.  Air only, no steel nearby."""
    na, nl, out = 72, 12, np.zeros(3)
    x, a = np.meshgrid(((np.arange(nl) + 0.5) / nl - 0.5) * length,
                       (np.arange(na) + 0.5) * 2 * np.pi / na)
    for r, sign in ((ro, 1), (ri, -1)):
        d = p - np.stack([x, r * np.cos(a), r * np.sin(a)], -1)
        q = sign * np.cos(a) * r * (2 * np.pi / na) * (length / nl) * MAG_BR / (4 * np.pi)
        out += (q[..., None] * d / np.linalg.norm(d, axis=-1)[..., None] ** 3).sum((0, 1))
    return out * 1e3


def encoder() -> bool:
    r = math.hypot(g.ENC_Y, g.ENC_Z)
    x = g.ENC_BOARD[1] + 0.4 - (g.DRUM_W / 2 + g.FLANGE_T - g.MAG_L / 2)   # die height ASSUMED
    size = (g.MAG_ID / 2, g.MAG_OD / 2, g.MAG_L)
    # control: far away the ring is a point dipole, B = 2 (mu0/4pi) m / d^3 on its axis
    far = ring_field(np.array([0.0, 200.0, 0.0]), *size)[1]
    moment = MAG_BR / 2 * (size[1] ** 2 - size[0] ** 2) * size[2] / 200.0 ** 3 * 1e3
    b, step = [], 3
    for t in np.radians(np.arange(0, 361, step)):
        c, s = math.cos(t), math.sin(t)
        f = ring_field(np.array([x, r * c, r * s]), *size)
        b.append((f[1] * c + f[2] * s, f[2] * c - f[1] * s))
    v = np.array(b)
    mag = np.hypot(*v.T)
    ph = np.degrees(np.unwrap(np.arctan2(v[:, 1], v[:, 0])))
    slope = np.diff(ph) / step * np.sign(ph[-1] - ph[0])
    err = np.ptp(np.abs(ph - ph[0]) - np.arange(0, 361, step)) / 2
    ok = (FLUX_MT[0] < mag.min() and mag.max() < FLUX_MT[1] and slope.min() > 0
          and abs(far / moment - 1) < 0.02)
    print(f"8) AK7455 {r / IN:.2f} in ({r:.1f} mm) from the axle, ring magnet {2 * size[1]:.0f} x "
          f"{2 * size[0]:.0f} x {size[2]:.0f} mm: {mag.min():.0f} to {mag.max():.0f} mT (needs "
          f"{FLUX_MT[0]:.0f} to {FLUX_MT[1]:.0f}); field turns {slope.min():.2f} to "
          f"{slope.max():.2f} deg per deg, +/-{err:.0f} deg error before calibration; control "
          f"{far / moment:.3f} of a point dipole: {verdict(ok)}")
    return ok


def draw(ring: Polygon, pawl: Polygon, lift: float, printed: dict[str, trimesh.Trimesh]) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fg, (ax, a2) = plt.subplots(1, 2, figsize=(14, 6))
    hwd = g.winch_hardware()
    for p, c, lab, ls in (
            (ring, "tab:blue", "ratchet ring", "-"), (pawl, "tab:red", "pawl, seated", "-"),
            (affinity.rotate(pawl, lift, origin=g.PAWL_PIVOT), "tab:red", "pawl, lifted", "--"),
            (section(printed["pedestal_stbd"], -17.0), "gray", "stbd pedestal, behind", "-"),
            (section(hwd["pawl spring"], -12.5), "tab:green", "pawl spring", "-"),
            (section(hwd["solenoid"], -21.0), "tab:olive", "solenoid body", "-"),
            (section(hwd["plunger"], -18.0), "tab:brown", "plunger", "-"),
            (section(hwd["keeper bar"], -12.0), "k", "keeper bar", "-")):
        xs, ys = np.array(p.exterior.xy) / IN
        ax.plot(xs, ys, color=c, ls=ls, label=lab)
    ax.set(aspect="equal", xlabel="aft of axle, in", ylabel="above axle, in",
           title="Side view: the nose drops between the teeth")
    ax.legend(fontsize=7, loc="lower left")
    color = {"tube": "k", "spool_r2": "tab:blue", "ratchet_ring": "tab:orange",
             "clutch_collar": "tab:orange", "pressure_plate": "tab:orange",
             "stbd lining": "tab:red", "port lining": "tab:red",
             "clutch springs": "tab:green", "dog_coupler": "tab:purple",
             "ring magnet": "tab:pink", "encoder board": "tab:cyan",
             "ring pin": "tab:brown", "collar pin": "tab:brown", "servo": "tab:olive"}
    for n, m in {**printed, **hwd}.items():
        if n in ("pawl", "pivot screw", "pawl spring", "solenoid", "plunger",
                 "keeper bar"):
            continue
        # cut on the plane of the cross pins (Y = 0.3 mm keeps clear of coincident faces)
        cut = m.section(plane_origin=[0, 0.3, 0], plane_normal=[0, 1, 0])
        for i, d in enumerate(cut.discrete if cut else []):
            q = np.asarray(d)[:, [0, 2]] / IN
            a2.fill(q[:, 0], q[:, 1], fc=color.get(n, "0.6"), alpha=0.35 if n in color else 0.15,
                    ec=color.get(n, "0.5"), lw=1, label=n.replace("_", " ") if i == 0 else None)
    a2.set(aspect="equal", xlabel="along the axle, in (port +)", xlim=(-1.2, 1.5),
           ylim=(-1.2, 0.8), title="Section through the axle and both cross pins")
    a2.legend(fontsize=6, loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=5)
    fg.suptitle("Cargo winch, option C, committed parts.  ENGINEERING REVIEW REQUIRED")
    fg.tight_layout()
    fg.savefig(FIG, dpi=130)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--fig", action="store_true", help=f"write {FIG.relative_to(ROOT)}")
    printed = parts()
    ok, lift = pawl_check(printed, ap.parse_args().fig)
    checks = [ok, clashes(printed, lift), clutch(), pawl_spring(lift), strength(), keeper(),
              bodies(printed), encoder()]
    print(f"RESULT: {verdict(all(checks))}")
    return 0 if all(checks) else 1


if __name__ == "__main__":
    sys.exit(main())
