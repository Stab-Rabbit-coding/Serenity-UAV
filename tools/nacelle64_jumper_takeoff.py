#!/usr/bin/env python3
"""nacelle64_jumper_takeoff.py -- Brief Q option Q6: ring-lug takeoff study for the ETFE jumpers.

WHY THIS EXISTS
---------------
tools/nacelle64_etfe_jumpers.py lets each jumper start anywhere within 5 mm of its stud and does
not read the bend inside the open disconnect pocket ("the lug turns freely").  A 10 AWG #6 ring
lug is not a point: the Panduit P10-6R-L (MS20659-165) is 0.78 in (19.8 mm) long and 0.31 in
(7.9 mm) wide, with a 0.22 in (5.6 mm) OD barrel [Panduit P10-6R-L product sheet], so the wire
leaves its barrel 0.62 in (15.85 mm) from the stud centre, pointing along the lug.  The owner asked
(2026-12-21) to look at the takeoff angle and at angled (60 or 90 deg) lugs to cure the kinks.  This
tool places a real lug on each stud, for each lug form and heading, checks that it fits the bay
(other studs, the feed lug on the same stud, the other lugs, and the skin, duct wall and feed
channels where the barrel leaves the pocket), then routes and smooths the jumper from the barrel
end, reading the bend on the whole wire from the barrel on.

LUG FORMS (lug plane = the stud face, x = OD17_X_LUG, nacelle-local, stbd)
  straight     P10-6R-L: ring + tongue + barrel on one axis, heading phi (the lug turns freely on
               the stud).  Dimensions from the product sheet.
  angled theta in-plane bend of theta (45, 60, 90 deg either way) at a knee KNEE mm from the stud
               centre; the barrel runs on, same developed length.  ASSUMED geometry: no angled
               10 AWG #6 lug drawing has been obtained (common catalogue forms are 45 and 90 deg
               "flag" terminals; 60 deg is not a common stock form).  UNVERIFIED part.
  upturned     out of the lug plane: a barrel turned toward the cover leaves through the cover;
               turned toward the duct by beta it drops 9.9 sin(beta) mm, and the flow-bore wall
               rule leaves 40.5 - 34.54 - 3.5 = 2.5 mm, so beta <= 14 deg.  Not studied further
               (reported).

Usage:   /usr/bin/python3 tools/nacelle64_jumper_takeoff.py --cache VOX.npz --routes SMOOTH.npz
             [--json OUT] [--out-npz OUT.npz] [--top 3] [--iters 3000]
Example: /usr/bin/python3 tools/nacelle64_jumper_takeoff.py --cache /tmp/vox.npz \\
             --routes /tmp/q6s.npz --json /tmp/takeoff.json --out-npz /tmp/takeoff.npz
         (SMOOTH.npz: tools/nacelle64_etfe_jumpers.py --out-npz)
Needs:   numpy, scipy, scikit-image (corridor tool).

Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP (GitHub Stab-Rabbit-coding) -- owner request
         2026-12-21 (takeoff angles, angled lugs).
AI note: Tool by Claude (Claude Opus 5.5, Anthropic), 2026-12-26, per AGENTS.md sec. 3.
         Geometric; ENGINEERING REVIEW REQUIRED (angled-lug geometry ASSUMED).
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nacelle64_esc_feed_options as fo  # noqa: E402
import nacelle64_etfe_jumpers as J  # noqa: E402

INCH = 25.4
# Panduit P10-6R-L product sheet (MS20659-165, 12-10 AWG, #6 stud, non-insulated)
LUG_L, LUG_W, LUG_T, BARREL_OD, STRIP = 19.8, 7.9, 1.0, 5.6, 7.1
# Molex 19069-0023 (Krimptite, 10-12 AWG, #6 stud): length 0.741 in, width 0.282 in from the
# DigiKey product listing (the Molex drawing 190560031_sd could not be fetched: molex.com is
# blocked here, UNVERIFIED); barrel OD ASSUMED as the Panduit part.  0.282 in clears the 7.5 mm
# stud pitch by 0.34 mm, the Panduit part's 0.31 in does not (-0.40 mm).
LUGS = {"panduit": (19.8, 7.9), "molex": (18.82, 7.16)}
LUG_PN = {"panduit": "Panduit P10-6R-L", "molex": "Molex 19069-0023"}
RING_R = LUG_W / 2                   # 3.95
REACH = LUG_L - RING_R               # 15.85: barrel end from the stud centre
KNEE = RING_R + 2.0                  # ASSUMED knee station of an angled lug
SLEEVE = 0.4                         # ASSUMED heat-shrink wall over the barrel: envelope 6.0 mm
BENV = BARREL_OD + SLEEVE            # barrel envelope 6.0 mm
SLOT_R = BENV / 2 + 0.5              # lug slot radius outside the pocket
STUDS = {"ESC A +": -3.75, "ESC A -": -11.25, "ESC B +": 3.75, "ESC B -": 11.25}
# OD-17 feed lug on the same stud (nacelle_pod_64mm_tandem.scad OD17_OFFS): barrel tilt G deg,
# arriving heading -Z; its body lies aft of the stud along -db
FEED = {"ESC A +": (-2.75, 0.0), "ESC A -": (-2.75, 8.0), "ESC B +": (2.75, 0.0),
        "ESC B -": (2.75, 8.0)}
FORMS = (0.0, 45.0, -45.0, 60.0, -60.0, 90.0, -90.0)
HEADINGS = np.arange(0.0, 360.0, 15.0)   # phi: 0 = forward (-Z), 90 = ventral (+y)


POCKET_AFT = 54.09                   # current pocket forward face (ESC_DISC_Z - ESC_DISC_H / 2)
POCKET_FLOOR_X = 37.6                # measured pocket floor |X| (render ray cast, 2026-12-26)
POCKET_HALF_W = 15.0                 # ESC_DISC_W / 2


def extend_pocket(V: dict, front_z: float) -> dict[str, int]:
    """Open the disconnect pocket forward to `front_z` (same floor and width): the new volume
    joins the open pocket (`disc`, every rule exempt), modelled as the built pocket is (not
    `air`, so a channel may open through its wall).  Returns the voxels of each other service
    it would cut."""
    i, j, k = np.indices(V["disc"].shape, sparse=True)
    x = fo.ORIGIN[0] + (i + 0.5) * fo.PITCH
    y = fo.ORIGIN[1] + (j + 0.5) * fo.PITCH
    z = fo.ORIGIN[2] + (k + 0.5) * fo.PITCH
    box = (x >= POCKET_FLOOR_X) & (np.abs(y) <= POCKET_HALF_W) & (z >= front_z) & (z < POCKET_AFT)
    hits = {g: int((V[g] & box).sum()) for g in V if g not in ("air", "disc")}
    V["disc"] = V["disc"] | box
    return hits


def set_lug(kind: str) -> None:
    global LUG_L, LUG_W, RING_R, REACH, KNEE
    LUG_L, LUG_W = LUGS[kind]
    RING_R = LUG_W / 2
    REACH = LUG_L - RING_R
    KNEE = RING_R + 2.0


def stud(name: str) -> np.ndarray:
    return np.array([fo.X_LUG, STUDS[name], fo.DISC_Z])


def u_of(phi: float) -> np.ndarray:
    a = np.radians(phi)
    return np.array([0.0, np.sin(a), -np.cos(a)])


def lug_line(name: str, phi: float, theta: float) -> tuple[np.ndarray, np.ndarray]:
    """Centreline of the lug (stud -> knee -> barrel end), 0.5 mm steps, and the barrel axis."""
    s = stud(name)
    u = u_of(phi)
    if theta == 0.0:
        pts = s + np.outer(np.arange(0.0, REACH + 1e-6, 0.5), u)
        return pts, u
    k = s + KNEE * u
    v = u_of(phi + theta)
    a = s + np.outer(np.arange(0.0, KNEE, 0.5), u)
    b = k + np.outer(np.arange(0.0, REACH - KNEE + 1e-6, 0.5), v)
    return np.vstack([a, b]), v


def feed_line(name: str) -> np.ndarray:
    y0, g = FEED[name]
    ys = STUDS[name]
    sg = 1.0 if ys >= y0 else -1.0
    db = np.array([0.0, sg * np.sin(np.radians(g)), -np.cos(np.radians(g))])
    return stud(name) + np.outer(np.arange(0.0, REACH + 1e-6, 0.5), -db)


def seg_min(a: np.ndarray, b: np.ndarray) -> float:
    return float(np.min(np.linalg.norm(a[:, None, :] - b[None, :, :], axis=2)))


def fit(V: dict, D: dict, name: str, line: np.ndarray, placed: dict[str, np.ndarray]) -> dict:
    """Clearances (mm, >= 0 fits) of a lug centreline against the bay and its neighbours."""
    s = stud(name)
    r = np.linalg.norm(line - s, axis=1)
    body = line[r > RING_R]                         # beyond the lug's own ring
    out: dict[str, float] = {}
    # same layer (jumper lugs on top of the feed lugs): the other studs' ring stacks
    others = [stud(n) for n in STUDS if n != name]
    # (ring to ring on the 7.5 mm stud pitch is the same for every heading and every lug form:
    # reported once by main() as ring_pitch_mm, not scored here)
    out["other_studs_mm"] = min(seg_min(body, o[None]) for o in others) - RING_R - RING_R
    # its own feed lug, one layer down: barrels must not meet
    out["own_feed_mm"] = seg_min(body, feed_line(name)[int(RING_R / 0.5) + 1:]) - BENV
    # the other feed lugs (one layer down) and the jumper lugs already placed (same layer)
    xs = [seg_min(body, feed_line(n)) - (BENV / 2 + RING_R) for n in STUDS if n != name]
    xs += [seg_min(body, q) - LUG_W for q in placed.values()]
    out["other_lugs_mm"] = min(xs)
    # where the barrel leaves the open pocket it needs a slot of SLOT_R
    q = line[~fo.sample(V["disc"], line).astype(bool)]
    if len(q):
        out["slot_skin_mm"] = float((fo.sample(D["air"], q) - SLOT_R - fo.SKIN).min())
        out["slot_duct_mm"] = float((np.hypot(q[:, 0], q[:, 1]) - SLOT_R - fo.DUCT_R).min())
        out["slot_dam_mm"] = float((fo.sample(D["svc"], q) - SLOT_R - fo.DAM).min())
        out["slot_od17_mm"] = float((fo.sample(D["od17"], q)
                                     - ((fo.WIRE + BENV) / 2 - fo.CH)).min())
    else:
        out.update(slot_skin_mm=99.0, slot_duct_mm=99.0, slot_dam_mm=99.0, slot_od17_mm=99.0)
    out["fit_mm"] = min(out.values())
    return out


def route(V: dict, D: dict, MF, name: str, line: np.ndarray, v: np.ndarray,
          done: list[np.ndarray], iters: int) -> tuple[np.ndarray, dict] | None:
    e = line[-1]
    head = np.vstack([e - 2 * v, e - v, e, e + v])
    y, az, z0 = fo.JUMPERS[name]
    blk = np.zeros(fo.ll.SHAPE, bool)
    for p in done:
        blk |= fo.tube_block(p, J.J_OD + 0.6)
    try:
        # from_bay: the corridor may leave the open pocket anywhere within 5 mm of the start
        _, p = fo.corridor(V, D, fo.window(V, az, z0, dz=12.0), [tuple(e + 2 * v)], block=blk,
                           wire=J.J_OD, from_bay=True)
    except (ValueError, IndexError) as ex:      # no corridor from that start
        print(f"    {name}: no corridor ({ex})")
        return None
    if p is None:
        return None
    # seed: a cubic Hermite from the barrel end (barrel tangent) to where the corridor leaves
    # the open pocket (corridor tangent), then the corridor; the smoother takes it from there
    p = J.resample(p, 1.0)
    out = np.flatnonzero(~fo.sample(V["disc"], p).astype(bool))
    j = int(out[0]) if len(out) else len(p) - 1
    j = min(max(j, 1), len(p) - 2)
    t1 = p[j + 1] - p[j - 1]
    t1 /= np.linalg.norm(t1)
    k = 1.2 * float(np.linalg.norm(p[j] - (e + v)))
    tt = np.linspace(0.0, 1.0, max(4, int(k)))[:, None]
    h = ((2 * tt ** 3 - 3 * tt ** 2 + 1) * (e + v) + (tt ** 3 - 2 * tt ** 2 + tt) * k * v
         + (-2 * tt ** 3 + 3 * tt ** 2) * p[j] + (tt ** 3 - tt ** 2) * k * t1)
    return J.smooth(V, D, np.vstack([h[1:], p[j + 1:]]), done, MF, iters=iters, head=head)


# ---- build mode: lugs straight forward, wires out through the pocket's front wall ---------
BUILD_ORDER = ("ESC B -", "ESC B +", "ESC A -", "ESC A +")
EXACT_BIAS = 0.4        # voxel skin/dam margins read up to 0.35 mm optimistic (exact tool)


def hermite(a, ta, b, tb, k, n):
    t = np.linspace(0.0, 1.0, n)[:, None]
    return ((2 * t ** 3 - 3 * t ** 2 + 1) * a + (t ** 3 - 2 * t ** 2 + t) * k * ta
            + (-2 * t ** 3 + 3 * t ** 2) * b + (t ** 3 - t ** 2) * k * tb)


def tangent(p, i):
    t = p[min(i + 1, len(p) - 1)] - p[max(i - 1, 0)]
    return t / np.linalg.norm(t)


def full_bend(p):
    return J.bend_min(p[1:], np.ones(len(p) - 1, bool))


def build_score(V, D, p, others):
    m = J.margins(V, D, p, others)
    bias = {"skin_mm": EXACT_BIAS, "dam_mm": EXACT_BIAS}
    return min([full_bend(p) - J.R_MIN] + [m[k] - bias.get(k, 0.0) for k in J.RULES]), m


def front_route(V, D, MF, name, front, done, iters=4000):
    """Lug straight forward; the corridor must leave the pocket through its front wall in
    line with the stud (every other pocket voxel closed to it); Hermite from the barrel."""
    line, v = lug_line(name, 0.0, 0.0)
    e = line[-1]
    head = np.vstack([e - 2 * v, e - v, e, e + v])
    _, az, z0 = fo.JUMPERS[name]
    s = np.array([fo.X_LUG - 1.0, e[1], front + 1.0])
    dv = np.argwhere(V["disc"])
    far = dv[np.linalg.norm(fo.ORIGIN + (dv + 0.5) * fo.PITCH - s, axis=1) > 4.0]
    Vc = dict(V)
    Vc["disc"] = V["disc"].copy()
    Vc["disc"][tuple(far.T)] = False
    blk = np.zeros(fo.ll.SHAPE, bool)
    for p in done:
        blk |= fo.tube_block(p, J.J_OD + 0.6)
    _, p = fo.corridor(Vc, D, fo.window(V, az, z0, dz=12.0), [tuple(s)], block=blk,
                       wire=J.J_OD, from_bay=True)
    if p is None:
        raise SystemExit(f"{name}: no corridor from the pocket front wall at Z {front}")
    p = J.resample(p, 1.0)
    out = np.flatnonzero(~fo.sample(V["disc"], p).astype(bool))
    j = min(max(int(out[0]) if len(out) else 1, 1), len(p) - 2)
    k = 1.3 * float(np.linalg.norm(p[j] - (e + v)))
    h = hermite(e + v, v, p[j], tangent(p, j), k, max(4, int(k)))
    c, _ = J.smooth(V, D, np.vstack([h[1:], p[j + 1:]]), done, MF, iters=iters, head=head)
    return c, line


def relax(V, D, p, others, rounds=10):
    """Replace the stretch round the tightest bend by Hermite spans (several lengths and
    tangent scales); keep a change only if the worst margin (bend, rules) improves."""
    best = build_score(V, D, p, others)[0]
    for _ in range(rounds):
        if best >= 0.0:
            break
        q = J.resample(p[1:], 0.5)
        a_, b_, c_ = q[:-8], q[4:-4], q[8:]
        ar = np.linalg.norm(np.cross(b_ - a_, c_ - a_), axis=1)
        rr = np.where(ar > 1e-9, np.linalg.norm(b_ - a_, axis=1) * np.linalg.norm(c_ - b_, axis=1)
                      * np.linalg.norm(c_ - a_, axis=1) / (2 * np.maximum(ar, 1e-9)), 1e9)
        i0 = int((int(np.argmin(rr)) + 4) * 0.5) + 1
        cand = best, p
        for a in (4, 8, 12, 18, 25, 32, 40):
            for b in (4, 8, 12, 18, 25, 35, 45):
                ia, ib = max(3, i0 - a), min(len(p) - 3, i0 + b)
                if ib - ia < 6:
                    continue
                L = float(np.linalg.norm(p[ib] - p[ia]))
                for kk in (0.8, 1.0, 1.3, 1.6, 2.0):
                    t = np.vstack([p[:ia], hermite(p[ia], tangent(p, ia), p[ib], tangent(p, ib),
                                                   kk * L, ib - ia + 1), p[ib + 1:]])
                    sc = build_score(V, D, t, others)[0]
                    if sc > cand[0]:
                        cand = sc, t
        if cand[0] <= best:
            break
        best, p = cand
    return p


def exact_nudge(p, M, in_disc, rounds=12):
    """Push the thinnest stretch (skin, duct wall, non-bay dams on the exact mesh) sideways or
    inward by up to 0.4 mm, tapered, keeping the bend rule."""
    import trimesh  # noqa: PLC0415
    import nacelle64_esc_feed_exact as X  # noqa: PLC0415

    def em(q):
        q = q[~in_disc(q)]
        if not len(q):
            return 99.0, None

        def d(g):
            return trimesh.proximity.closest_point(M[g], q)[1]
        m = np.minimum(np.minimum(d("air") - J.CH - fo.SKIN,
                                  np.hypot(q[:, 0], q[:, 1]) - J.CH - fo.DUCT_R),
                       np.min([d(g) for g in X.SVC if g != "bays"], axis=0) - J.CH - fo.DAM)
        return float(m.min()), q[int(np.argmin(m))]
    p = J.resample(p, 1.0)
    for _ in range(rounds):
        m0, at = em(p)
        if m0 >= 0.02:
            break
        i = int(np.argmin(np.linalg.norm(p - at, axis=1)))
        er = np.c_[p[:, 0], p[:, 1], np.zeros(len(p))]
        er /= np.linalg.norm(er, axis=1)[:, None]
        t = np.gradient(p, axis=0)
        t /= np.linalg.norm(t, axis=1)[:, None]
        nb = np.cross(t, er)
        best = None
        for half in (3, 6, 10, 15):
            ia, ib = max(4, i - half), min(len(p) - 2, i + half)
            w = np.sin(np.linspace(0, np.pi, ib - ia + 1))[:, None]
            for dr in (-0.3, -0.15, 0.0, 0.15):
                for dn in (-0.4, -0.2, 0.0, 0.2, 0.4):
                    if dr == 0.0 and dn == 0.0:
                        continue
                    q = p.copy()
                    q[ia:ib + 1] += w * (dr * er[ia:ib + 1] + dn * nb[ia:ib + 1])
                    if full_bend(q) < J.R_MIN:
                        continue
                    mm = em(q[max(0, ia - 8):ib + 9])[0]
                    if best is None or mm > best[0]:
                        best = mm, q
        if best is None or best[0] <= m0:
            break
        p = best[1]
    return p, em(p)[0]


def build(a, V, D, MF) -> int:
    print(f"build: lugs straight forward, exits through the pocket front wall (Z {a.pocket_front})")
    out: dict[str, np.ndarray] = {}
    lugs: dict[str, np.ndarray] = {}
    for n in BUILD_ORDER:
        c, line = front_route(V, D, MF, n, a.pocket_front, list(out.values()))
        f = fit(V, D, n, line, lugs)
        out[n], lugs[n] = c, line
        print(f"  {n}: routed; lug fit {f['fit_mm']:+.2f} mm", flush=True)
    for n in BUILD_ORDER:
        out[n] = relax(V, D, out[n], [out[k] for k in out if k != n])
    if a.meshes:
        import nacelle64_esc_feed_exact as X  # noqa: PLC0415
        M = X.meshes(a.meshes)

        def in_disc(q):
            i = np.clip(np.floor((q - fo.ORIGIN) / fo.PITCH).astype(int), 0,
                        np.array(V["disc"].shape) - 1)
            return V["disc"][tuple(i.T)]
        for n in BUILD_ORDER:
            out[n], em = exact_nudge(out[n], M, in_disc)
            print(f"  {n}: exact skin/duct/dam worst {em:+.2f} mm")
    ok = True
    rep: dict[str, Any] = {"pocket_front_z": a.pocket_front, "lug": a.lug, "wires": {}}
    for n in BUILD_ORDER:
        sc, m = build_score(V, D, out[n], [out[k] for k in out if k != n])
        L = float(np.linalg.norm(np.diff(out[n], axis=0), axis=1).sum())
        rep["wires"][n] = {"bend_min_mm": round(full_bend(out[n]), 2), "length_mm": round(L, 1),
                           **{k: round(v, 2) for k, v in m.items()}}
        good = full_bend(out[n]) >= J.R_MIN and min(m[k] for k in J.RULES) >= 0.0
        ok &= good
        print(f"  {n}: {L / INCH:.2f} in, bend {full_bend(out[n]):.2f} mm from the barrel "
              f"(rule {J.R_MIN}), " + ", ".join(f"{k[:-3]} {v:+.2f}" for k, v in m.items())
              + ("  OK" if good else "  CHECK"))
    if a.json:
        a.json.write_text(json.dumps(rep, indent=1) + "\n")
    if a.out_npz:
        np.savez_compressed(a.out_npz, **{f"{a.prefix}{n}".replace(" ", "_"): c
                                          for n, c in out.items()})
    if a.write_scad:
        J.write_scad({n: out[n] for n in J.NAMES}, front=a.pocket_front,
                     lug=LUG_PN[a.lug])
        print(f"wrote {J.PATH_SCAD.relative_to(J.ROOT)}")
    print("RESULT:", "PASS" if ok else "CHECK")
    return 0 if ok else 1


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0],
                                 epilog="example: see the module docstring (Usage / Example)")
    ap.add_argument("--cache", type=Path, required=True)
    ap.add_argument("--routes", type=Path, help="smoothed routes (npz; study mode)")
    ap.add_argument("--prefix", default="Q6 A first ")
    ap.add_argument("--top", type=int, default=3, help="headings routed per lug form")
    ap.add_argument("--iters", type=int, default=3000)
    ap.add_argument("--json", type=Path)
    ap.add_argument("--out-npz", type=Path)
    ap.add_argument("--lug", choices=sorted(LUGS), default="panduit")
    ap.add_argument("--build", action="store_true",
                    help="route the four jumpers from forward lugs out the pocket front wall")
    ap.add_argument("--meshes", type=Path, help="exact-mesh group dir (build: nudge thin spots)")
    ap.add_argument("--write-scad", action="store_true", help="build: write the jumper paths")
    ap.add_argument("--pocket-front", type=float, default=None,
                    help=f"open the pocket forward to this Z (mm; built: {POCKET_AFT})")
    a = ap.parse_args(argv)
    set_lug(a.lug)
    V = fo.load_groups(a.cache)
    if a.pocket_front is not None:
        hits = extend_pocket(V, a.pocket_front)
        print(f"pocket opened forward to Z {a.pocket_front} "
              f"({(POCKET_AFT - a.pocket_front) / INCH:.2f} in longer); cuts {hits}")
    D = fo.fields(V)
    MF = J.margin_field(D)
    if a.build:
        if a.pocket_front is None:
            raise SystemExit("--build needs --pocket-front")
        return build(a, V, D, MF)
    R = {k.replace("_", " ").replace(a.prefix, ""): v for k, v in np.load(a.routes).items()}
    lug = {"part": "Panduit P10-6R-L (MS20659-165)", "L_mm": LUG_L, "W_mm": LUG_W,
           "barrel_od_mm": BARREL_OD, "reach_mm": REACH, "angled_geometry": "ASSUMED"}
    rep: dict[str, Any] = {"pocket_front_z": a.pocket_front, "lug": lug, "wires": {}}
    pitch = float(np.diff(sorted(STUDS.values())).min())
    rep["ring_pitch_mm"] = round(pitch - LUG_W, 2)
    print(f"ring to ring on the {pitch} mm stud pitch: {pitch - LUG_W:+.2f} mm "
          f"({LUG_W} mm wide rings)")
    best_all: dict[str, np.ndarray] = {}
    placed: dict[str, np.ndarray] = {}
    for n in J.NAMES:
        done = [R[k] for k in J.NAMES if k != n and k not in best_all] + list(best_all.values())
        tgt = R[n][J.open_pts(V, R[n])][0] - stud(n)       # where today's route leaves
        tgt /= np.linalg.norm(tgt)
        rows = []
        for th in FORMS:
            cands = []
            for ph in HEADINGS:
                line, v = lug_line(n, float(ph), th)
                f = fit(V, D, n, line, placed)
                cands.append((f["fit_mm"], float(ph), line, v, f))
            ok = [c for c in cands if c[0] >= 0.0]
            # route the fitting headings whose barrel points nearest today's pocket exit
            ok.sort(key=lambda c: -float(np.dot(c[3], tgt)))
            res = []
            for fm, ph, line, v, f in ok[: a.top]:
                r = route(V, D, MF, n, line, v, done, a.iters)
                if r is None:
                    continue
                c, info = r
                res.append((J.score(info), ph, c, info, f, line))
            if res:
                sc, ph, c, info, f, line = max(res, key=lambda t: t[0])
                rows.append({"form_deg": th, "phi_deg": ph, "fits": len(ok),
                             "score_mm": round(sc, 2),
                             **{k: v for k, v in info.items() if k.endswith("_mm")},
                             "lug_fit_mm": round(f["fit_mm"], 2), "_c": c, "_line": line})
            else:
                rows.append({"form_deg": th, "fits": len(ok), "score_mm": None})
            r_ = rows[-1]
            print(f"  {n} form {th:+5.0f}: {r_['fits']:2d} headings fit; "
                  + (f"best phi {r_['phi_deg']:5.0f}, bend {r_['bend_min_mm']:.2f} mm, "
                     f"worst {r_['score_mm']:+.2f} mm" if r_["score_mm"] is not None
                     else "no route"), flush=True)
        good = [r for r in rows if r["score_mm"] is not None]
        if good:
            b = max(good, key=lambda r: r["score_mm"])
            best_all[n] = b["_c"]
            placed[n] = b["_line"]
        rep["wires"][n] = [{k: v for k, v in r.items() if not k.startswith("_")} for r in rows]
    if a.json:
        a.json.write_text(json.dumps(rep, indent=1) + "\n")
    if a.out_npz:
        np.savez_compressed(a.out_npz, **{f"{a.prefix}{n}".replace(" ", "_"): c
                                          for n, c in best_all.items()})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
