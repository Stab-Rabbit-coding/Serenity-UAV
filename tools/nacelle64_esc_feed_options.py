#!/usr/bin/env python3
"""nacelle64_esc_feed_options.py -- Brief Q: how the 10 AWG ESC power reaches the ESC bays.

WHY THIS EXISTS
---------------
The ESC A logic bay fit check (2026-12-20) found that ESC A's two 10 AWG power jumpers cannot
reach ESC A's power bay: the only open path from the disconnect bay runs through the forward ring
(0.157 in throat after the owner's option A passage) and over the ESC A logic board (0.205 in
incl. the cooling lane), both under the 0.209 in (5.30 mm) Daburn 2617/10 OD [REF-PWR-016].  The
owner then chose to re-site the disconnect bay (option C, site C1, az 156); the C1 feed route and
pocket depth had not been checked.  This tool measures the options of Brief Q on the live pod
service paths so the brief's numbers are reproducible:

  Q1  keep the disconnect bay; each ESC's jumper pair in its own channel to its power bay;
      every wire is routed in turn, each blocking the next within one OD, in two orders
      (A pair first, B pair first);
  Q2  C1: bay at az 160 on the outboard flank, the four feeds as a ribbon round the forward ring;
  Q3  raise the ESC A housing (measured in the 2026-12-20 bay-fit study; not here);
  Q4  swap ESC A's power and logic bays: A power board in the az 268 slot;
  Q6  as Q1, but the in-pod jumpers are thin-wall 10 AWG ETFE (GS22759-34-10, 0.138 in max OD);
  Q4e as Q4 with the Q6 ETFE jumpers;
  Q5  no shared disconnect bay: each ESC's pair runs straight from the bend chamber to its power
      bay.
For each corridor the tool reports the LARGEST channel radius that connects start and goal
under the rules (binary search on voxel connectivity; +/- one voxel, 0.5 mm) and the shortest
centreline at that radius (string-pulled: a length lower bound, not bend-smoothed).

RULES (each from its source; nothing typed from memory)
  wire OD     5.5 mm envelope (OD17_WIRE_D; Daburn 2617/10 is 5.30 nominal, REF-PWR-016);
  channel     6.5 mm (OD17_CH_D = wire + 1.0);
  bend        >= 3 x OD = 16.5 mm centreline (OD17_R_MIN; NASA-STD-8739.4A Table 7-1, REF-NASA-001);
  skin        >= 0.060 in (1.524 mm) printed skin over a channel (NAC_SKIN_T, owner 2026-12-19;
              non-load-bearing channel skin, owner 2026-12-20);
  dam         >= 1.8 mm to every other service path (NAC_DAM_R);
  duct wall   channel outside CAVITY_DUCT_WALL 0.100 in (2.54 mm): centre r >= 32 + 2.54 + 3.25;
  wire to wire centre spacing >= 5.5 mm (channels may merge, as the OD-17 2 x 2 does).

METHOD: the pod service paths are rendered from the live pod SCAD (nacelle64_lune_leads groups,
plus the ESC A housing, the ESC A logic board envelope and the lune-lead channels with the servo
stub) and voxelised at 0.5 mm.  Jumpers: minimum-cost path (scikit-image MCP) from the open
pocket within 5 mm of the wire's own stud to the forward 12 mm of its power bay, string-pulled.
The paths are taut polylines: NOT bend-smoothed, so the bend rule is not checked here.
Q2 feeds: the parametric ribbon of Brief Q (fillet polylines in the unrolled cylinder, radius
ramps), checked against the same distance fields.

Usage:   /usr/bin/python3 tools/nacelle64_esc_feed_options.py [--cache NPZ] [--json OUT]
Example: /usr/bin/python3 tools/nacelle64_esc_feed_options.py --json /tmp/briefq.json
Needs:   numpy, scipy, scikit-image, trimesh, manifold3d; OpenSCAD with the manifold backend.

Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP (GitHub Stab-Rabbit-coding) -- owner request
         2026-12-20 ("do a full decision brief taking everything into consideration").
AI note: Tool by Claude (Claude Opus 5.5, Anthropic), 2026-12-20, per AGENTS.md sec. 3.
         Geometric; ENGINEERING REVIEW REQUIRED (bay entry lays ASSUMED).
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nacelle64_lune_leads as ll  # noqa: E402
import nacelle64_optD_concept as d  # noqa: E402

PITCH, ORIGIN = ll.PITCH, np.array(ll.ORIGIN)
PZ, X0, DISC_Z = d.PZ, d.X0, d.DZ
WIRE = d.WIRE_D                     # 5.5
CH = WIRE / 2 + 0.5                 # channel radius 3.25
R_MIN = d.R_MIN                     # 16.5
SKIN = 0.060 * 25.4                 # 1.524
DAM = 1.8
DUCT_R = 32.0 + 0.100 * 25.4        # 34.54
X_LUG = d.X_LUG                     # 40.5
BARREL = 9.0
G_PER_M = 69.5                      # Daburn 2617/10, BOM WIRE-10AWG note [REF-PWR-016]
OHM_PER_M = 1.08 / 304.8            # 1.08 ohm / 1000 ft, same source
J_OD = 3.5                          # Q6 jumper envelope: GS22759-34-10 max OD 0.138 in
J_G_PER_M = 48.2                    # same sheet, 32.4 lbm/1000 ft max
J_OHM_PER_M = 1.26 / 304.8          # same sheet, 1.26 ohm/1000 ft max at 20 deg C
I_SUST = 44.0                       # sustained design A per fan, NAC-64-DESIGN-AMPS (ESTIMATE)

# Q1 jumpers: stud row as built (STUD_Y), barrel leaves the stud forward (-Z); target = the
# forward end of the ESC's power bay (bay table ESC_BAYS: A power az 210 Z 111.1, B power az 78
# Z 73.4); the entry window is set in main().
JUMPERS = {"ESC A +": (-3.75, 210.0, 111.1), "ESC A -": (-11.25, 210.0, 111.1),
           "ESC B +": (3.75, 78.0, 73.4), "ESC B -": (11.25, 78.0, 73.4)}
ORDER = ("ESC A -", "ESC A +", "ESC B -", "ESC B +")


def az_of(x, y):
    return (np.degrees(np.arctan2(y, x)) + 360.0) % 360.0


def load_groups(cache: Path | None) -> dict[str, np.ndarray]:
    if cache and cache.exists():
        vox = dict(np.load(cache))
        if "lune" not in vox:
            vox["lune"] = _lune_group()
            np.savez_compressed(cache, **vox)  # type: ignore[arg-type]
        return vox
    import manifold3d as m  # noqa: PLC0415
    import nacelle64_esc_housing as hg  # noqa: PLC0415
    import trimesh  # noqa: PLC0415
    grid = {"pitch": PITCH, "x0": ORIGIN[0], "y0": ORIGIN[1], "z0": ORIGIN[2], "shape": ll.SHAPE}
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        vox = ll.render_groups(tmp)
        src = tmp / "cover.scad"
        cover = ll.SCAD_DIR / "nacelle_esc_cover_64mm.scad"
        src.write_text(f"include <{cover}>\nRENDER_BAY = 1;\n")
        subprocess.run(["openscad", "--backend=manifold", "-o", str(tmp / "cover.stl"), str(src)],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        tm = trimesh.load_mesh(tmp / "cover.stl")
        q = m.Mesh(vert_properties=np.asarray(tm.vertices, np.float32),
                   tri_verts=np.asarray(tm.faces, np.uint32))
        q.merge()
        vox["cover"] = ll.a.raster(m.Manifold(q), grid)
        vox["escenv"] = ll.a.raster(hg.board(hg.G1_BAYS["A"][1], hg.ENV["logic"]), grid)
    vox["lune"] = _lune_group()
    if cache:
        np.savez_compressed(cache, **vox)  # type: ignore[arg-type]
    return vox


def _lune_group() -> np.ndarray:
    """The lune-lead channels and the servo stub (lune_lead_channels(), NAC-64-SERVO-PAIR)."""
    import manifold3d as m  # noqa: PLC0415
    import trimesh  # noqa: PLC0415
    grid = {"pitch": PITCH, "x0": ORIGIN[0], "y0": ORIGIN[1], "z0": ORIGIN[2], "shape": ll.SHAPE}
    with tempfile.TemporaryDirectory() as t:
        src = Path(t) / "lune.scad"
        src.write_text(f"P64_NO_RENDER = 1;\ninclude <{ll.POD_SCAD}>\n"
                       "lune_lead_channels();\n")
        subprocess.run(["openscad", "--backend=manifold", "-o", str(Path(t) / "lune.stl"),
                        str(src)], check=True, stdout=subprocess.DEVNULL,
                       stderr=subprocess.DEVNULL)
        tm = trimesh.load_mesh(Path(t) / "lune.stl")
    q = m.Mesh(vert_properties=np.asarray(tm.vertices, np.float32),
               tri_verts=np.asarray(tm.faces, np.uint32))
    q.merge()
    return ll.a.raster(m.Manifold(q), grid)


def fields(V: dict) -> dict[str, np.ndarray]:
    from scipy import ndimage  # noqa: PLC0415

    def dist(b):
        return (ndimage.distance_transform_edt(~b) * PITCH).astype(np.float32)
    # every other service path keeps its dam: ESC bays, servo cuts, nav/rest, ESC A housing and
    # logic board, the lune leads + servo stub.  The feed galleries are NOT obstacles: power may
    # use them; the loose signal leads laid in them are not modelled (ASSUMED to share)
    other = V["servo"] | V["rest"] | V["cover"] | V["escenv"] | V["lune"]
    svc = V["bays"] | other
    i, j, k = np.indices(V["air"].shape, sparse=True)
    x = ORIGIN[0] + (i + 0.5) * PITCH
    y = ORIGIN[1] + (j + 0.5) * PITCH
    return {"air": dist(V["air"]), "svc": dist(svc), "svc_nb": dist(other),
            "trun": dist(V["trun"]), "od17": dist(V["od17"]),
            "r": np.sqrt(x ** 2 + y ** 2).astype(np.float32)}


def sample(F: np.ndarray, p: np.ndarray) -> np.ndarray:
    i = np.clip(np.floor((p - ORIGIN) / PITCH).astype(int), 0, np.array(F.shape) - 1)
    return F[i[:, 0], i[:, 1], i[:, 2]]


def margins(D: dict, p: np.ndarray) -> dict[str, float]:
    """Worst margin of each rule along a channel centreline (mm; >= 0 passes)."""
    return {"skin_mm": float((sample(D["air"], p) - CH - SKIN).min()),
            "dam_mm": float((sample(D["svc"], p) - CH - DAM).min()),
            "duct_wall_mm": float((np.hypot(p[:, 0], p[:, 1]) - CH - DUCT_R).min()),
            "trunnion_mm": float((sample(D["trun"], p) - CH - DAM).min())}


def window(V, az, z0, half=30.0, dz=6.0):
    i, j, k = np.indices(V["air"].shape, sparse=True)
    x = ORIGIN[0] + (i + 0.5) * PITCH
    y = ORIGIN[1] + (j + 0.5) * PITCH
    z = ORIGIN[2] + (k + 0.5) * PITCH
    da = np.abs(((az_of(x, y) - az + 180.0) % 360.0) - 180.0)
    return V["bays"] & (da <= half) & (z >= z0) & (z <= z0 + dz)


def corridor(V, D, goal, starts, block=None, near_ok=None, exit_trun=False, from_bay=False,
             wire=WIRE, fixed=None):
    """Largest channel radius (mm) that runs from `starts` to `goal` under the rules, and the
    string-pulled shortest centreline at that radius (a length LOWER BOUND: not bend-smoothed).

    near_ok: services that a channel may approach inside the clearance band of the goal (a lead
    entering a bay passes the bay's own wall); exit_trun lets the channel leave the bend chamber
    through its wall (the feeds do so today); from_bay: the channel starts anywhere in the open
    disconnect-bay pocket (a jumper leaves the pocket through its wall) and keeps clear of the
    OD-17 feed channels."""
    from scipy import ndimage  # noqa: PLC0415
    from skimage.graph import MCP_Geometric  # noqa: PLC0415
    dg = ndimage.distance_transform_edt(~goal) * PITCH
    near = D["svc_nb"] if near_ok is None else near_ok
    st = [ll.idx(p) for p in starts]
    if from_bay:      # the open pocket voxels within 0.20 in (5 mm) of the stud: the lug's reach
        dv = np.argwhere(V["disc"])
        pv = ORIGIN + (dv + 0.5) * PITCH
        near_stud = np.min([np.linalg.norm(pv - np.asarray(p), axis=1) for p in starts], axis=0)
        st = [tuple(q) for q in dv[near_stud <= 5.0]] or st

    def ok_at(ch):
        clear = ch + DAM
        ok = ((D["air"] >= ch + SKIN) & (D["r"] >= DUCT_R + ch)
              & ((D["svc"] >= clear) | ((dg < clear) & (near >= clear))))
        if not exit_trun:
            ok &= D["trun"] >= clear
        if from_bay:
            # centre spacing to a feed >= half the two ODs (Q1: 5.5 mm, the OD-17 rule)
            ok = (ok & (D["od17"] >= (WIRE + wire) / 2 - CH)) | V["disc"]
        ok |= goal
        if block is not None:
            ok &= ~(block & ~V["disc"])
        for q in st:
            ok[q] = True
        return ok

    def connected(ok):
        lab, _ = ndimage.label(ok)
        return bool((set(lab[q] for q in st) - {0}) & set(np.unique(lab[goal])))
    lo, hi = (fixed, fixed) if fixed else (1.5, 4.5)
    if not connected(ok_at(lo)):
        return 0.0, None
    for _ in range(0 if fixed else 8):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if connected(ok_at(mid)) else (lo, mid)
    ok = ok_at(lo)
    mcp = MCP_Geometric(np.where(ok, 1.0, np.inf))
    cum, _ = mcp.find_costs(st)
    gi = np.argwhere(goal)
    gi = gi[np.isfinite(cum[tuple(gi.T)])]
    p = np.array([ll.pt(q) for q in mcp.traceback(tuple(gi[np.argmin(cum[tuple(gi.T)])]))])
    return lo, ll.string_pull(ok, p)


def tube_block(p, r):
    from scipy import ndimage  # noqa: PLC0415
    m = np.zeros(ll.SHAPE, bool)
    for u, v in zip(p[:-1], p[1:]):
        for t in np.linspace(0, 1, max(2, int(np.linalg.norm(v - u) / 0.4))):
            m[ll.idx(u + (v - u) * t)] = True
    return ndimage.distance_transform_edt(~m) * PITCH < r


# ---- Q2 (C1) parametric ribbon --------------------------------------------------------------
RREF = 39.0
Q2: dict[str, Any] = dict(BAY_AZ=160.0, BAY_Z=71.0, FLOOR=37.5, LUG_UP=X_LUG - (41.14 - 6.0),
                          R=20.0,
                          RIB={"ESC B -": (40.6, 39.0), "ESC B +": (35.1, 39.0),
                               "ESC A +": (29.6, 39.0), "ESC A -": (15.8, 38.0)},
                          STUD={"ESC B -": -11.25, "ESC B +": -3.75, "ESC A +": 3.75,
                                "ESC A -": 11.25},
                          RAMP=40.0)


def _fillet(P, R, step=0.2):
    P = [np.asarray(q, float) for q in P]
    out = [P[0]]
    for i in range(1, len(P) - 1):
        a_, b, c = P[i - 1], P[i], P[i + 1]
        u = (a_ - b) / np.linalg.norm(a_ - b)
        v = (c - b) / np.linalg.norm(c - b)
        ang = np.arccos(np.clip(u @ v, -1, 1))
        if abs(np.pi - ang) < 1e-6:
            out.append(b)
            continue
        t = R / np.tan(ang / 2)
        p1, p2 = b + u * t, b + v * t
        cen = b + (u + v) / np.linalg.norm(u + v) * R / np.sin(ang / 2)
        a1 = np.arctan2(*(p1 - cen)[::-1])
        a2 = np.arctan2(*(p2 - cen)[::-1])
        da = (a2 - a1 + np.pi) % (2 * np.pi) - np.pi
        out += [cen + R * np.array([np.cos(a1 + da * k), np.sin(a1 + da * k)])
                for k in np.linspace(0, 1, max(3, int(abs(da) * R / step)))]
    out.append(P[-1])
    o = np.array(out)
    dd = np.r_[0, np.cumsum(np.linalg.norm(np.diff(o, axis=0), axis=1))]
    s = np.arange(0, dd[-1], step)
    return np.c_[np.interp(s, dd, o[:, 0]), np.interp(s, dd, o[:, 1])]


def q2_wire(off):
    nm = d.NAMES[off]
    y0, z0 = off
    sg = 1 if d.STUD_Y[off] >= y0 else -1
    be = d.TAIL[off][0]
    dd = np.array([0, sg * np.sin(np.radians(be)), -np.cos(np.radians(be))])
    s0 = np.array([X0, y0, PZ + z0])
    rb = PZ + z0 - (PZ - 2.75 - R_MIN)
    bend = np.array([s0 + [6, 0, 0]] + [s0 + rb * np.sin(np.radians(t)) * np.array([-1, 0, 0])
                                        + rb * (1 - np.cos(np.radians(t))) * dd
                                        for t in np.arange(0, 90.01, 1.0)])
    e = bend[-1]

    def unroll(p):
        return np.array([RREF * np.arctan2(p[1], p[0]), p[2], np.hypot(p[0], p[1])])
    E, C1 = unroll(e), unroll(e + 12 * dd)
    zi, rr = Q2["RIB"][nm]
    xl = Q2["FLOOR"] + Q2["LUG_UP"]
    ys = Q2["STUD"][nm]
    th = np.radians(Q2["BAY_AZ"]) + np.arctan2(ys, xl)
    r_s = np.hypot(xl, ys)
    q = _fillet([E[:2], C1[:2], (C1[0], zi), (RREF * th, zi), (RREF * th, Q2["BAY_Z"])], Q2["R"])
    ar = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
    a1 = ar[np.argmax(q[:, 1] <= zi + Q2["R"])]
    abar = ar[-1] - BARREL

    def cr(t):
        return 0.5 - 0.5 * np.cos(np.pi * np.clip(t, 0, 1))
    r = E[2] + (rr - E[2]) * cr(ar / a1)
    r = r + (r_s - rr) * cr((ar - (abar - Q2["RAMP"])) / Q2["RAMP"]) * (ar > a1)
    r[ar >= abar] = r_s
    t_ = q[:, 0] / RREF
    p = np.c_[r * np.cos(t_), r * np.sin(t_), q[:, 1]]
    return nm, np.vstack([bend[:-1], p]), (q[:, 1] < 88.0) & (q[:, 1] < Q2["BAY_Z"] - 7.0 - 2.0)


def q2_depth(V, D) -> dict:
    """Stack the C1 pocket needs (bore wall, insert, lug, wire, cover) vs the skin radius there."""
    need = 32.0 + 2.0 + 3.5 + Q2["LUG_UP"] + WIRE / 2 + 0.5 + SKIN   # radial, at the bay centre
    i, j, k = np.indices(V["air"].shape, sparse=True)
    rs = np.arange(34.0, 60.0, 0.25)
    out = []
    for az in np.arange(Q2["BAY_AZ"] - 15, Q2["BAY_AZ"] + 15.1, 5):
        for z in np.arange(Q2["BAY_Z"] - 7, Q2["BAY_Z"] + 7.1, 2):
            p = np.c_[rs * np.cos(np.radians(az)), rs * np.sin(np.radians(az)), np.full_like(rs, z)]
            a_ = sample(D["air"], p) <= 0.0
            out.append(float(rs[np.argmax(a_ & (rs > 40))]) if (a_ & (rs > 40)).any() else 60.0)
    return {"stack_needed_r_mm": round(need, 2), "skin_r_min_mm": round(min(out), 2),
            "skin_r_max_mm": round(max(out), 2),
            "cover_proud_in": [round((need - max(out)) / 25.4, 3),
                               round((need - min(out)) / 25.4, 3)]}


def in_turn(V, D, specs, extra_mm, blk=None, wire=WIRE, at_rule=False, **kw):
    """Route wires one after another: specs = [(name, goal, starts)]; each routed wire blocks
    centres within one wire OD (5.5 mm) of its centreline for the wires after it."""
    blk = np.zeros(ll.SHAPE, bool) if blk is None else blk.copy()
    out, paths = {}, {}
    for nm, goal, starts in specs:
        ch, p = corridor(V, D, goal, starts, block=blk, wire=wire,
                         fixed=(wire / 2 + 0.5) if at_rule else None, **kw)
        out[nm] = summary(ch, p, extra_mm, rule=wire / 2 + 0.5)
        if p is not None:
            paths[nm] = p
            blk |= tube_block(p, wire)
    return out, paths, blk


def summary(ch, p, extra_mm=0.0, rule=CH) -> dict:
    out = {"max_channel_r_mm": round(ch, 2), "rule_r_mm": rule, "margin_mm": round(ch - rule, 2),
           "fits_rule": bool(ch >= rule)}
    if p is not None:
        L = float(np.linalg.norm(np.diff(p, axis=0), axis=1).sum()) + extra_mm
        a_ = az_of(p[:, 0], p[:, 1])
        out.update({"length_lb_mm": round(L, 1), "length_lb_in": round(L / 25.4, 2),
                    "path_az_r_z": [[round(float(x), 1) for x in q]
                                    for q in np.c_[a_, np.hypot(p[:, 0], p[:, 1]), p[:, 2]]]})
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--cache", type=Path, default=None, help="voxel group cache (npz)")
    ap.add_argument("--json", type=Path, default=None)
    ap.add_argument("--paths", type=Path, default=None, help="write route polylines (npz)")
    ap.add_argument("--only", default="", help="comma list of Q1,Q2,Q4,Q4e,Q5,Q6 (default all)")
    args = ap.parse_args(argv)
    from scipy import ndimage  # noqa: PLC0415
    V = load_groups(args.cache)
    D = fields(V)
    print("voxel groups ready; measuring corridors (each takes a few minutes)", flush=True)
    res: dict = {"rules": {"wire_od_mm": WIRE, "channel_r_mm": CH, "bend_min_mm": R_MIN,
                           "skin_mm": round(SKIN, 3), "dam_mm": DAM, "duct_r_mm": round(DUCT_R, 2),
                           "voxel_mm": PITCH, "g_per_m": G_PER_M, "ohm_per_m": OHM_PER_M,
                           "q6_jumper_od_mm": J_OD, "q6_g_per_m": J_G_PER_M,
                           "q6_ohm_per_m": J_OHM_PER_M,
                           "i_sustained_a": I_SUST}}
    paths = {}
    # entry windows: the forward 0.47 in (12 mm) of each power bay, end or side (the battery pads
    # J5A/J5B sit 0.18 in (4.6 mm) behind the forward board edge, esc70_a_power)
    gA = window(V, 210.0, 111.1, dz=12.0)
    gB = window(V, 78.0, 73.4, dz=12.0)
    # each jumper starts AT its own stud (the ring lug turns freely about the stud) and may run
    # inside the open pocket before it leaves through the pocket wall
    barrel = {nm: (X_LUG, ys, DISC_Z) for nm, (ys, _, _) in JUMPERS.items()}
    only = set(args.only.split(",")) if args.only else {"Q1", "Q2", "Q4", "Q4e", "Q5", "Q6"}

    def bay(nm, goal):
        return (nm, goal, [barrel[nm]])
    A_, B_ = ("ESC A +", "ESC A -"), ("ESC B +", "ESC B -")
    # Q1: jumpers from the disconnect bay (as built).  Every wire is routed in turn, in two
    # orders (A pair first, B pair first): a route that only fits in one order still fits.
    if "Q1" in only:
        res["Q1"] = {}
        for tag, seq in (("A first", A_ + B_), ("B first", B_ + A_)):
            specs = [bay(n, gA if n in A_ else gB) for n in seq]
            r_, p_, _ = in_turn(V, D, specs, 0.0, from_bay=True)
            res["Q1"][tag] = r_
            paths.update({f"Q1 {tag} {n}": p for n, p in p_.items()})
        print("Q1 done", flush=True)
    # Q2: C1 ribbon (parametric) and pocket depth
    if "Q2" in only:
        res["Q2"] = {}
        for off in d.OFFS:
            nm, p, _ = q2_wire(off)
            a_ = az_of(p[:, 0], p[:, 1])
            ring = (p[:, 2] < 50.0) & (a_ > 5.0) & (a_ < 150.0)
            old, _, _ = d.pod_side_path(off, 0.0)
            L_new = float(np.linalg.norm(np.diff(p, axis=0), axis=1).sum())
            L_old = float(np.linalg.norm(np.diff(old, axis=0), axis=1).sum())
            res["Q2"][nm] = {"length_mm": round(L_new, 1), "old_length_mm": round(L_old, 1),
                             "min_bend_new_part_mm": round(ll.min_bend_mm(p[95:]), 1),
                             "ring": {k: round(v, 2) for k, v in margins(D, p[ring]).items()}}
            paths[f"Q2 {nm}"] = p
        res["Q2"]["depth"] = q2_depth(V, D)
        print("Q2 done", flush=True)
    # Q4: ESC A power board in the az 268 slot (entry under the housing allowed: only servo/nav
    # paths keep their dam near the slot); then the B pair as in Q1, after the A pair.
    for q4, w4 in (("Q4", WIRE), ("Q4e", J_OD)):     # Q4e: the same swap with ETFE jumpers
        if q4 not in only:
            continue
        sig = V["servo"] | V["rest"] | V["lune"]
        near4 = (ndimage.distance_transform_edt(~sig) * PITCH).astype(np.float32)
        g4 = window(V, 268.0, 67.4, half=40.0, dz=38.0)
        res[q4] = {}
        for tag, seq in (("A first", ("ESC A -", "ESC A +") + B_),
                         ("B first", B_ + ("ESC A -", "ESC A +"))):
            blk = None
            for grp in (seq[:2], seq[2:]):
                kw = dict(near_ok=near4) if grp[0] in A_ else {}
                r_, p_, blk = in_turn(V, D, [bay(n, g4 if n in A_ else gB) for n in grp],
                                      0.0, blk=blk, wire=w4, from_bay=True, **kw)
                res[q4].setdefault(tag, {}).update(r_)
                paths.update({f"{q4} {tag} {n}": p for n, p in p_.items()})
        print("Q4 done", flush=True)
    # Q5: feeds straight from the bend chamber to each power bay (any entry along the slot)
    if "Q5" in only:
        st = [(X0 - 8.0, y, PZ + z) for y in (-2.75, 2.75) for z in (-2.75, 2.75)]
        g5 = {"A": window(V, 210.0, 111.1, dz=46.3), "B": window(V, 78.0, 73.4, dz=60.3)}
        res["Q5"] = {}
        for tag, seq in (("A first", A_ + B_), ("B first", B_ + A_)):
            r_, p_, _ = in_turn(V, D, [(n, g5[n[4]], st) for n in seq], 8.0, exit_trun=True)
            res["Q5"][tag] = r_
            paths.update({f"Q5 {tag} {n}": p for n, p in p_.items()})
        print("Q5 done", flush=True)
    # Q6: Q1 with thin-wall jumpers, GS22759-34-10 (per AS22759/34), 0.134 +/- 0.004 in
    # (3.40 +/- 0.10 mm) [Glenair GS22759-34, research_notes/UAV ESC wire market survey/
    # verified_feed_wire.md]; envelope = max OD 3.5 mm.
    if "Q6" in only:
        res["Q6"] = {}
        for tag, seq in (("A first", A_ + B_), ("B first", B_ + A_)):
            specs = [bay(n, gA if n in A_ else gB) for n in seq]
            # routed at the LARGEST radius that connects (widest clearance), like the others
            r_, p_, _ = in_turn(V, D, specs, 0.0, wire=J_OD, from_bay=True)
            res["Q6"][tag] = r_
            paths.update({f"Q6 {tag} {n}": p for n, p in p_.items()})
        print("Q6 done", flush=True)
    txt = json.dumps(res, indent=1)
    print(txt)
    if args.json:
        args.json.write_text(txt + "\n")
    if args.paths:
        np.savez_compressed(args.paths, **{k.replace(" ", "_"): v for k, v in paths.items()})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
