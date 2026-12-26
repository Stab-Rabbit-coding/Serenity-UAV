#!/usr/bin/env python3
"""nacelle64_etfe_jumpers.py -- Brief Q option Q6: smooth and publish the four ETFE jumper routes.

WHY THIS EXISTS
---------------
The owner chose Brief Q option Q6 (2026-12-21, after the Q4e build was stopped): ESC A and ESC B
take their 10 AWG power from the built disconnect bay through four in-pod jumpers of thin-wall ETFE
wire, GS22759-34-10 (0.134 +/- 0.004 in, 3.40 +/- 0.10 mm; research_notes/UAV ESC wire market
survey/verified_feed_wire.md Q2).  tools/nacelle64_esc_feed_options.py found the routes as TAUT
polylines (string-pulled voxel paths, not bend-smoothed).  This tool turns each one into a smooth
centreline that keeps the bend rule, checks it against the same rules on the voxel fields, and
writes airframe/openscad/nacelles/etfe_jumpers_64mm_path.scad, which the pod cuts
(etfe_jumper_channels(), a service path, so the foam core dams it).  The exact-mesh margins are
then measured by tools/nacelle64_esc_feed_exact.py --paths OUT_NPZ --od 3.5.

RULES (from their sources, as nacelle64_esc_feed_options.py)
  wire       envelope 3.5 mm (J_OD: GS22759-34-10 max OD 0.138 in);
  channel    J_OD + 1.0 = 4.5 mm (0.177 in) bore;
  bend       >= 3 x OD = 10.5 mm centreline (NASA-STD-8739.4A Table 7-1, REF-NASA-001);
  skin       0.060 in (1.524 mm) to air; dam 1.8 mm to every other service path; duct wall
             0.100 in outside the 32 mm flow bore; trunnion dam 1.8 mm;
  spacing    wire to wire centre >= J_OD (channels of one ESC may merge);
  OD-17      (5.5 + 3.5) / 2 - 3.25 = 1.25 mm from the feed channels;
  exemptions the open disconnect pocket (every rule), and the ESC-bay dam only over the last
             7.05 mm before the bay wall, as nacelle64_esc_feed_exact.py; each line is cut at
             the bay wall.  The jumper starts within 5 mm of its stud: a POINT lug.  The real
             10 AWG ring lug is checked by tools/nacelle64_jumper_takeoff.py.

Usage:   /usr/bin/python3 tools/nacelle64_etfe_jumpers.py --cache VOX.npz --routes ROUTES.npz
             [--prefix "Q6 A first "] [--out-npz OUT.npz] [--write-scad] [--json OUT]
Example: /usr/bin/python3 tools/nacelle64_esc_feed_options.py --cache /tmp/vox.npz --only Q6 \\
             --paths /tmp/q6.npz && /usr/bin/python3 tools/nacelle64_etfe_jumpers.py \\
             --cache /tmp/vox.npz --routes /tmp/q6.npz --out-npz /tmp/q6s.npz --write-scad
Needs:   numpy, scipy (plus the corridor tool's dependencies when the cache is built).

Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP (GitHub Stab-Rabbit-coding) -- owner decision
         2026-12-21 (Brief Q, "Go back to Q6").
AI note: Tool by Claude (Claude Opus 5.5, Anthropic), 2026-12-21, per AGENTS.md sec. 3.
         Geometric; ENGINEERING REVIEW REQUIRED (lug and bay-entry lays ASSUMED).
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

ROOT = Path(__file__).resolve().parent.parent
PATH_SCAD = ROOT / "airframe" / "openscad" / "nacelles" / "etfe_jumpers_64mm_path.scad"
INCH = 25.4
J_OD = fo.J_OD                      # 3.5
CH = J_OD / 2 + 0.5                 # channel radius 2.25 (bore 4.5)
R_MIN = 3.0 * J_OD                  # 10.5
START_FREE = 5.0                    # lug start may sit anywhere within 5 mm of its stud
END_EXEMPT = CH + fo.DAM + 3.0      # 7.05 + ... as nacelle64_esc_feed_exact (ch + DAM + 3.0)
NAMES = ("ESC A +", "ESC A -", "ESC B +", "ESC B -")   # routing order of the A-first set


def resample(p: np.ndarray, step: float = 0.5) -> np.ndarray:
    d = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    s = np.r_[np.arange(0.0, d[-1], step), d[-1]]
    return np.array([np.interp(s, d, p[:, k]) for k in range(3)]).T


def open_pts(V: dict, p: np.ndarray) -> np.ndarray:
    """Points outside the disconnect pocket: skin, duct wall, OD-17, trunnion, non-bay dams and
    spacing apply to all of these, to the bay end (as nacelle64_esc_feed_exact)."""
    return ~fo.sample(V["disc"], p).astype(bool)


def checked(V: dict, p: np.ndarray) -> np.ndarray:
    """Points the ESC-bay dam applies to: open points short of the bay entry (END_EXEMPT)."""
    to_end = np.r_[np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1)[::-1])[::-1], 0.0]
    return open_pts(V, p) & (to_end > END_EXEMPT)


OD17_CLR = (fo.WIRE + J_OD) / 2 - fo.CH   # 1.25: feed wire beside jumper, as the exact tool


def margins(V: dict, D: dict, p: np.ndarray, others=()) -> dict[str, float]:
    op, far = open_pts(V, p), checked(V, p)
    q = p[op]
    if not len(q):
        return {"skin_mm": 99.0, "dam_mm": 99.0, "duct_wall_mm": 99.0, "od17_mm": 99.0,
                "trunnion_mm": 99.0, "spacing_mm": 99.0}
    from scipy.spatial import cKDTree  # noqa: PLC0415
    sp = min([float(cKDTree(o[open_pts(V, o)]).query(q)[0].min()) - J_OD for o in others
              if open_pts(V, o).any()] or [99.0])
    dam = fo.sample(D["svc_nb"], q) - CH - fo.DAM
    if far.any():
        dam = np.r_[dam, fo.sample(D["svc"], p[far]) - CH - fo.DAM]
    return {"skin_mm": float((fo.sample(D["air"], q) - CH - fo.SKIN).min()),
            "dam_mm": float(dam.min()),
            "duct_wall_mm": float((np.hypot(q[:, 0], q[:, 1]) - CH - fo.DUCT_R).min()),
            "od17_mm": float((fo.sample(D["od17"], q) - OD17_CLR).min()),
            "trunnion_mm": float((fo.sample(D["trun"], q) - CH - fo.DAM).min()),
            "spacing_mm": sp}


TARGET = 0.3        # push margin (mm).  0.4-0.5 clears ESC A - on the exact mesh but kinks it
#                     (8.4 mm at 0.4) at the forward ring, az 86 Z 44.  Voxel margins read up to
#                     0.35 mm optimistic against the exact mesh.
BEND_ARM = 2.0                      # bend read over a 4 mm chord (>= the 3.5 mm OD)


def bend_min(p: np.ndarray, mask: np.ndarray | None = None) -> float:
    """Tightest centreline bend (mm): circumradius of points BEND_ARM either side of each point
    of the 0.5 mm resampled line, i.e. over a chord longer than the wire OD (a 3.5 mm wire cannot
    follow a shorter wiggle, and a three-point radius on 0.5 mm steps reads the smoother's jitter
    as kinks).  With `mask`, only where the rules apply (in the open pocket and the bay mouth the
    wire lies free and takes its own radius)."""
    d = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    s = np.r_[np.arange(0.0, d[-1], 0.5), d[-1]]
    q = np.array([np.interp(s, d, p[:, k]) for k in range(3)]).T
    n = int(BEND_ARM / 0.5)
    if len(q) < 2 * n + 1:
        return 99.0
    a_, b_, c_ = q[:-2 * n], q[n:-n], q[2 * n:]
    ar = np.linalg.norm(np.cross(b_ - a_, c_ - a_), axis=1)
    rr = np.where(ar > 1e-9, np.linalg.norm(b_ - a_, axis=1) * np.linalg.norm(c_ - b_, axis=1)
                  * np.linalg.norm(c_ - a_, axis=1) / (2 * np.maximum(ar, 1e-9)), 1e9)
    keep = np.ones(len(rr), bool)
    if mask is not None:
        keep &= np.interp(s[n:-n], d, mask.astype(float)) > 0.5
    return float(rr[keep].min()) if keep.any() else 99.0


def trim_to_bay(V: dict, p: np.ndarray) -> np.ndarray:
    """Cut the line just past where it first enters an ESC power bay: beyond the bay wall the
    wire lies free in the open bay and no channel is cut, so no rule is checked there."""
    inb = fo.sample(V["bays"], p).astype(bool)
    if not inb.any():
        return p
    return p[: int(np.argmax(inb)) + 1]     # the first point inside (0 to 1 mm past the wall)


def margin_field(D: dict) -> tuple:
    """Worst rule margin (mm) at every voxel for a CH-radius channel, and its gradient: `near`
    without the ESC-bay dam (the last END_EXEMPT of a wire), `far` with it."""
    near = np.minimum(np.minimum(D["air"] - CH - fo.SKIN, D["svc_nb"] - CH - fo.DAM),
                      np.minimum(D["r"] - CH - fo.DUCT_R, D["trun"] - CH - fo.DAM))
    near = np.minimum(near, D["od17"] - OD17_CLR).astype(np.float32)
    far = np.minimum(near, D["svc"] - CH - fo.DAM).astype(np.float32)
    return tuple((m, [g.astype(np.float32) for g in np.gradient(m, fo.PITCH)])
                 for m in (near, far))


def smooth(V: dict, D: dict, taut: np.ndarray, others=(), MF=None, iters: int = 6000,
           head: np.ndarray | None = None) -> tuple[np.ndarray, dict[str, Any]]:
    """Elastic-band smoothing: points 1 mm apart; each step pulls a point toward its
    neighbours' mean where the local bend is under R_MIN + 1 mm, and pushes it up the margin
    field (rules) and away from the wires already placed where its margin is under TARGET.
    Both ends may slide up to START_FREE: the lug inside the open pocket, the bay end inside the
    open bay.  With `head` (the lug: stud, barrel end and a point along the barrel axis), the
    line starts with those points held fixed (the takeoff direction is the barrel's), and the
    bend is read on the whole line from the barrel end, pocket included."""
    from scipy.spatial import cKDTree  # noqa: PLC0415
    target = TARGET
    nh = 0 if head is None else len(head)
    if nh:
        taut = np.vstack([head, taut])
    (mn, gn), (mf, gf) = MF if MF is not None else margin_field(D)
    trees = [cKDTree(o[open_pts(V, o)]) for o in others if open_pts(V, o).any()]
    p = (np.vstack([head, resample(taut[nh - 1:], 1.0)[1:]]) if nh else resample(taut, 1.0))
    p0, p1 = p[0].copy(), p[-1].copy()
    for _ in range(iters):
        chk, opn = checked(V, p), open_pts(V, p)
        a_, b_, c_ = p[:-2], p[1:-1], p[2:]
        # circumradius of each interior triple
        ab = np.linalg.norm(b_ - a_, axis=1)
        bc = np.linalg.norm(c_ - b_, axis=1)
        ca = np.linalg.norm(c_ - a_, axis=1)
        ar = np.linalg.norm(np.cross(b_ - a_, c_ - a_), axis=1)
        rr = np.where(ar > 1e-9, ab * bc * ca / (2 * np.maximum(ar, 1e-9)), 1e9)
        step = np.zeros_like(p)
        tight = rr < R_MIN + 2.0
        step[1:-1][tight] += 0.45 * ((a_ + c_) / 2 - b_)[tight]
        q = p[1:-1]
        cf = chk[1:-1]
        mm = np.where(cf, fo.sample(mf, q), fo.sample(mn, q))
        gr = np.where(cf[:, None], np.stack([fo.sample(gk, q) for gk in gf], axis=1),
                      np.stack([fo.sample(gk, q) for gk in gn], axis=1))
        low = (mm < target) & opn[1:-1]
        step[1:-1][low] += 0.05 * gr[low] / np.maximum(np.linalg.norm(gr[low], axis=1)[:, None],
                                                       1e-6)
        for t in trees:
            dd, ii = t.query(q)
            close = (dd < J_OD + target) & opn[1:-1]
            if close.any():
                away = q[close] - t.data[ii[close]]
                step[1:-1][close] += 0.05 * away / np.maximum(
                    np.linalg.norm(away, axis=1)[:, None], 1e-6)
        # the lug turns freely on its stud, so the start may slide inside the open pocket
        # (within START_FREE of the stud); the bay-mouth end stays put
        if fo.sample(V["disc"], p[1:2])[0]:
            step[0] = 0.25 * (p[1] - p[0]) * (np.linalg.norm(p[1] - p[0]) > 1.2)
        # the bay end may slide inside the open bay too (the wire lies free there)
        end_step = 0.25 * (p[-2] - p[-1]) * (np.linalg.norm(p[-2] - p[-1]) > 1.2)
        if fo.sample(V["bays"], (p[-1] + end_step)[None])[0]:
            step[-1] = end_step
        if nh:
            step[:nh] = 0.0
        p = p + step
        off = p[-1] - p1
        if np.linalg.norm(off) > START_FREE:
            p[-1] = p1 + off * START_FREE / np.linalg.norm(off)
        off = p[0] - p0
        if not nh and np.linalg.norm(off) > START_FREE:
            p[0] = p0 + off * START_FREE / np.linalg.norm(off)
        if _ % 50 == 49:
            if nh:
                p = np.vstack([head, resample(p[nh - 1:], 1.0)[1:-1], p[-1]])
            else:
                p = np.vstack([p[0], resample(p, 1.0)[1:-1], p[-1]])
            n0 = len(p)
            p = trim_to_bay(V, p)
            if len(p) < n0:
                p1 = p[-1].copy()
    p = trim_to_bay(V, p)
    mg = margins(V, D, p, others)
    if nh:      # whole line from the barrel end (index 1 of head) to the bay wall
        bmask = np.ones(len(p) - 1, bool)
        bend = bend_min(p[1:], bmask)
    else:
        bend = bend_min(p, checked(V, p))
    return p, {"s": "band", "bend_min_mm": round(bend, 2),
               **{k: round(v, 2) for k, v in mg.items()}}


PARTNER = {"ESC A +": "ESC A -", "ESC A -": "ESC A +", "ESC B +": "ESC B -", "ESC B -": "ESC B +"}


# Pocket exits (az deg, r mm, Z mm) for the B pair, 2026-12-21.  Both B wires must leave the
# disconnect pocket through its ventral face and share one lane to the B power bay.  The taut
# routes leave it 0.13 in apart at Z 61 and Z 65, where the lower one runs under the skin and the
# upper one meets the OD-17 feed channel at the pocket's aft corner.  A map of the open voxels
# round the pocket wall, scored by every rule, shows the widest passable patch at az 20-25,
# Z 62-68 (r 38.6-41.8 mm where Z > 64); these two exits sit in it, 0.17 in apart.
EXITS = {"ESC B +": (21.0, 38.5, 63.5), "ESC B -": (23.0, 40.8, 67.2)}
EXIT_BACK = 6.0                     # seed runs this far back into the pocket along the exit line


def seed_via(V: dict, D: dict, name: str, done: list[np.ndarray]) -> np.ndarray:
    """Taut seed for a wire with a set pocket exit: stud -> a point EXIT_BACK inside the pocket
    on the exit line -> the widest-clearance corridor from the exit to the bay, with the wires
    already placed blocked within one OD + 0.6 mm."""
    y, az, z0 = fo.JUMPERS[name]
    ea, er, ez = EXITS[name]
    e = np.array([er * np.cos(np.radians(ea)), er * np.sin(np.radians(ea)), ez])
    blk = np.zeros(fo.ll.SHAPE, bool)
    for p in done:
        blk |= fo.tube_block(p, J_OD + 0.6)
    _, p = fo.corridor(V, D, fo.window(V, az, z0, dz=12.0), [tuple(e)], block=blk, wire=J_OD)
    if p is None:
        raise SystemExit(f"{name}: no corridor from its pocket exit {EXITS[name]}")
    t = p[min(4, len(p) - 1)] - p[0]
    t /= np.linalg.norm(t)
    return np.vstack([np.array([fo.X_LUG, y, fo.DISC_Z]), p[0] - EXIT_BACK * t, p])


def reroute(V: dict, D: dict, name: str, done: dict[str, np.ndarray]) -> np.ndarray | None:
    blk = np.zeros(fo.ll.SHAPE, bool)
    for p in done.values():
        blk |= fo.tube_block(p, J_OD)
    _, az, z0 = fo.JUMPERS[name]
    goal = fo.window(V, az, z0, dz=12.0)
    start = (fo.X_LUG, fo.JUMPERS[name][0], fo.DISC_Z)
    _, p = fo.corridor(V, D, goal, [start], block=blk, wire=J_OD, from_bay=True)
    return p


RULES = ("skin_mm", "dam_mm", "duct_wall_mm", "od17_mm", "trunnion_mm", "spacing_mm")


def score(info: dict) -> float:
    """Worst margin of a smoothed wire (mm): bend over the rule and every clearance rule."""
    return min([info["bend_min_mm"] - R_MIN] + [info[k] for k in RULES])


def write_scad(paths: dict[str, np.ndarray], path: Path = PATH_SCAD, front: float | None = None,
               lug: str | None = None) -> None:
    """Write the jumper centrelines.  With `front` (tools/nacelle64_jumper_takeoff.py --build)
    each line starts 2 mm inside its lug barrel and the pocket is opened forward to `front`."""
    def rows(p):
        q = resample(p, 1.0)
        return ",\n".join(f"        [{v[0]:.3f}, {v[1]:.3f}, {v[2]:.3f}]" for v in q)
    body = ",\n".join(f'    ["{n}", [\n{rows(p)}\n    ]]' for n, p in paths.items())
    if front is None:
        head = ("// etfe_jumpers_64mm_path.scad -- GENERATED by tools/nacelle64_etfe_jumpers.py;"
                " do not edit.\n"
                "// The four in-pod 10 AWG ETFE jumper centrelines (GS22759-34-10), disconnect bay"
                " ->\n// ESC power bays, nacelle-local frame, starboard, tilt 0 (mm).  Brief Q"
                " option Q6,\n// owner 2026-12-21.  Starts are POINT lugs (see"
                " tools/nacelle64_jumper_takeoff.py).\n")
        extra = ""
    else:
        head = ("// etfe_jumpers_64mm_path.scad -- GENERATED by tools/nacelle64_jumper_takeoff.py"
                " --build;\n// do not edit.  The four in-pod 10 AWG ETFE jumper centrelines"
                " (GS22759-34-10), from\n// 2 mm inside each ring-lug barrel (lug straight"
                f" forward, {lug}) out through the front\n// wall of the disconnect pocket"
                " (opened forward, owner 2026-12-26) to the ESC power\n// bays; nacelle-local"
                " frame, starboard, tilt 0 (mm).  Brief Q option Q6.\n")
        extra = (f"ETFE_JUMPER_POCKET_FRONT_Z = {front};   // [mm] pocket front these routes"
                 " were built for\n")
    path.write_text(
        head + "// License: CERN-OHL-W-2.0 -- see LICENSES/CERN-OHL-W 2.0 "
        "(SPDX-License-Identifier: CERN-OHL-W-2.0)\n"
        f"ETFE_JUMPER_OD   = {J_OD};   // [mm] wire envelope (GS22759-34-10 max OD 0.138 in)\n"
        f"ETFE_JUMPER_BORE = {2 * CH};   // [mm] channel bore\n" + extra +
        f"ETFE_JUMPERS = [\n{body}\n];\n")


def main(argv: list[str] | None = None) -> int:
    from scipy.spatial import cKDTree  # noqa: PLC0415
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0],
                                 epilog="example: see the module docstring (Usage / Example)")
    ap.add_argument("--cache", type=Path, required=True, help="corridor-tool voxel cache (npz)")
    ap.add_argument("--routes", type=Path, required=True, help="taut routes (npz, --paths)")
    ap.add_argument("--prefix", default="Q6 A first ", help="route key prefix (default A first)")
    ap.add_argument("--out-npz", type=Path, help="write the smoothed centrelines (npz)")
    ap.add_argument("--write-scad", action="store_true", help=f"write {PATH_SCAD.name}")
    ap.add_argument("--json", type=Path)
    a = ap.parse_args(argv)
    V = fo.load_groups(a.cache)
    D = fo.fields(V)
    MF = margin_field(D)
    R = dict(np.load(a.routes))
    keyed = {k.replace("_", " "): k for k in R}
    out: dict[str, np.ndarray] = {}
    rep: dict[str, Any] = {"bend_rule_mm": R_MIN, "bore_mm": 2 * CH, "wires": {}}
    ok = True
    for n in NAMES:
        key = keyed.get(a.prefix + n)
        if key is None:
            raise SystemExit(f"no route '{a.prefix + n}' in {a.routes}")
        taut = seed_via(V, D, n, list(out.values())) if n in EXITS else R[key]
        c, info = smooth(V, D, taut, list(out.values()), MF)
        if info["bend_min_mm"] < R_MIN - 0.05 and n not in EXITS:
            # No smoothing of the taut route keeps the bend rule (ESC B -, 2026-12-21: routed
            # last round the forward ring, it turns 90 deg in the 0.19 in between the pocket
            # face and the Z 47.9 web).  Re-route it at the widest clearance with the wires
            # already smoothed blocked within one OD, then smooth that.
            taut = reroute(V, D, n, out)
            if taut is not None:
                c2, i2 = smooth(V, D, taut, list(out.values()), MF)
                if i2["bend_min_mm"] > info["bend_min_mm"]:
                    c, info = c2, dict(i2, rerouted=True)
        if n in EXITS and PARTNER[n] in out and PARTNER[n] in EXITS:
            # the pair shares one lane from the pocket to the bay: re-smooth each against the
            # other in turn so neither is fixed where the other was laid first
            pn = PARTNER[n]
            rest = [v for k, v in out.items() if k != pn]
            for _ in range(3):
                out[pn], rep["wires"][pn] = smooth(V, D, out[pn], rest + [c], MF, iters=3000)
                c, info = smooth(V, D, c, rest + [out[pn]], MF, iters=3000)
            rep["wires"][pn]["length_mm"] = round(float(np.linalg.norm(
                np.diff(out[pn], axis=0), axis=1).sum()), 1)
        L = float(np.linalg.norm(np.diff(c, axis=0), axis=1).sum())
        info["length_mm"] = round(L, 1)
        good = score(info) >= -0.05
        ok &= good
        rep["wires"][n] = info
        out[n] = c
        print(f"  {n}: {L / INCH:.2f} in ({L:.1f} mm), bend {info['bend_min_mm'] / INCH:.3f} in "
              f"({info['bend_min_mm']} mm, rule {R_MIN}), skin {info['skin_mm']:+.2f}, dam "
              f"{info['dam_mm']:+.2f}, duct {info['duct_wall_mm']:+.2f}, OD-17 "
              f"{info['od17_mm']:+.2f}, trunnion "
              f"{info['trunnion_mm']:+.2f} mm  {'OK' if good else 'CHECK'}")
    sp = {}
    for i, n1 in enumerate(NAMES):
        for n2 in NAMES[i + 1:]:
            p1, p2 = out[n1], out[n2]
            m1, m2 = open_pts(V, p1), open_pts(V, p2)
            if m1.any() and m2.any():
                sp[f"{n1} | {n2}"] = round(float(cKDTree(p2[m2]).query(p1[m1])[0].min()
                                                 - J_OD), 2)
    rep["wire_spacing_margin_mm"] = sp
    for k, v in sp.items():
        print(f"  spacing {k}: {v:+.2f} mm")
        ok &= v >= 0.0
    if a.out_npz:
        np.savez_compressed(a.out_npz, **{f"{a.prefix}{n}".replace(" ", "_"): c
                                          for n, c in out.items()})
    if a.write_scad:
        write_scad(out)
        print(f"wrote {PATH_SCAD.relative_to(ROOT)}")
    if a.json:
        a.json.write_text(json.dumps(rep, indent=2) + "\n")
    print("RESULT:", "PASS" if ok else "CHECK")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
