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
  exemptions the open disconnect pocket (the jumper starts there) and the last 8.05 mm before the
             bay (the wire enters its bay), as the corridor tool.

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


def checked(V: dict, p: np.ndarray) -> np.ndarray:
    """Points the rules apply to: outside the disconnect pocket and short of the bay entry."""
    to_end = np.r_[np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1)[::-1])[::-1], 0.0]
    return ~fo.sample(V["disc"], p).astype(bool) & (to_end > END_EXEMPT)


def margins(V: dict, D: dict, p: np.ndarray, others=()) -> dict[str, float]:
    q = p[checked(V, p)]
    if not len(q):
        return {"skin_mm": 99.0, "dam_mm": 99.0, "duct_wall_mm": 99.0, "trunnion_mm": 99.0,
                "spacing_mm": 99.0}
    from scipy.spatial import cKDTree  # noqa: PLC0415
    sp = min([float(cKDTree(o).query(q)[0].min()) - J_OD for o in others] or [99.0])
    return {"skin_mm": float((fo.sample(D["air"], q) - CH - fo.SKIN).min()),
            "dam_mm": float((fo.sample(D["svc"], q) - CH - fo.DAM).min()),
            "duct_wall_mm": float((np.hypot(q[:, 0], q[:, 1]) - CH - fo.DUCT_R).min()),
            "trunnion_mm": float((fo.sample(D["trun"], q) - CH - fo.DAM).min()),
            "spacing_mm": sp}


def bend_min(p: np.ndarray, mask: np.ndarray | None = None) -> float:
    """Tightest centreline bend (mm), from the curvature of the 0.5 mm resampled line; with
    `mask`, only where the rules apply (in the open pocket and the bay mouth the wire lies free
    and takes its own radius).  Curvature is taken on the whole line so a mask edge does not
    read as a kink."""
    d = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    s = np.r_[np.arange(0.0, d[-1], 0.5), d[-1]]
    q = np.array([np.interp(s, d, p[:, k]) for k in range(3)]).T
    d1 = np.gradient(q, axis=0)
    d2 = np.gradient(d1, axis=0)
    k = np.linalg.norm(np.cross(d1, d2), axis=1) / np.maximum(np.linalg.norm(d1, axis=1), 1e-9) ** 3
    keep = np.ones(len(q), bool)
    keep[:2] = keep[-2:] = False
    if mask is not None:
        keep &= np.interp(s, d, mask.astype(float)) > 0.5
    if not keep.any():
        return 99.0
    return float(1.0 / max(k[keep].max(), 1e-9))


def margin_field(D: dict) -> tuple[np.ndarray, list[np.ndarray]]:
    """Worst rule margin (mm) at every voxel for a CH-radius channel, and its gradient."""
    m = np.minimum(np.minimum(D["air"] - CH - fo.SKIN, D["svc"] - CH - fo.DAM),
                   np.minimum(D["r"] - CH - fo.DUCT_R, D["trun"] - CH - fo.DAM)).astype(np.float32)
    return m, [g.astype(np.float32) for g in np.gradient(m, fo.PITCH)]


def smooth(V: dict, D: dict, taut: np.ndarray, others=(), MF=None,
           iters: int = 6000) -> tuple[np.ndarray, dict[str, Any]]:
    """Elastic-band smoothing: points 1 mm apart; each step pulls a point toward its
    neighbours' mean where the local bend is under R_MIN + 1 mm, and pushes it up the margin
    field (rules) and away from the wires already placed where its margin is under TARGET.
    The two end points (lug on its stud; bay mouth) stay fixed."""
    from scipy.spatial import cKDTree  # noqa: PLC0415
    target = 0.3
    m, g = MF if MF is not None else margin_field(D)
    trees = [cKDTree(o) for o in others]
    p = resample(taut, 1.0)
    p0 = p[0].copy()
    for _ in range(iters):
        chk = checked(V, p)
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
        mm = fo.sample(m, q)
        gr = np.stack([fo.sample(gk, q) for gk in g], axis=1)
        low = (mm < target) & chk[1:-1]
        step[1:-1][low] += 0.05 * gr[low] / np.maximum(np.linalg.norm(gr[low], axis=1)[:, None],
                                                       1e-6)
        for t in trees:
            dd, ii = t.query(q)
            close = (dd < J_OD + target) & chk[1:-1]
            if close.any():
                away = q[close] - t.data[ii[close]]
                step[1:-1][close] += 0.05 * away / np.maximum(
                    np.linalg.norm(away, axis=1)[:, None], 1e-6)
        # the lug turns freely on its stud, so the start may slide inside the open pocket
        # (within START_FREE of the stud); the bay-mouth end stays put
        if fo.sample(V["disc"], p[1:2])[0]:
            step[0] = 0.25 * (p[1] - p[0]) * (np.linalg.norm(p[1] - p[0]) > 1.2)
        p = p + step
        off = p[0] - p0
        if np.linalg.norm(off) > START_FREE:
            p[0] = p0 + off * START_FREE / np.linalg.norm(off)
        if _ % 50 == 49:
            p = np.vstack([p[0], resample(p, 1.0)[1:-1], p[-1]])
    mg = margins(V, D, p, others)
    return p, {"s": "band", "bend_min_mm": round(bend_min(p, checked(V, p)), 2),
               **{k: round(v, 2) for k, v in mg.items()}}


def reroute(V: dict, D: dict, name: str, done: dict[str, np.ndarray]) -> np.ndarray | None:
    blk = np.zeros(fo.ll.SHAPE, bool)
    for p in done.values():
        blk |= fo.tube_block(p, J_OD)
    _, az, z0 = fo.JUMPERS[name]
    goal = fo.window(V, az, z0, dz=12.0)
    start = (fo.X_LUG, fo.JUMPERS[name][0], fo.DISC_Z)
    _, p = fo.corridor(V, D, goal, [start], block=blk, wire=J_OD, from_bay=True)
    return p


def write_scad(paths: dict[str, np.ndarray], path: Path = PATH_SCAD) -> None:
    def rows(p):
        q = resample(p, 1.0)
        return ",\n".join(f"        [{v[0]:.3f}, {v[1]:.3f}, {v[2]:.3f}]" for v in q)
    body = ",\n".join(f'    ["{n}", [\n{rows(p)}\n    ]]' for n, p in paths.items())
    path.write_text(
        "// etfe_jumpers_64mm_path.scad -- GENERATED by tools/nacelle64_etfe_jumpers.py;"
        " do not edit.\n"
        "// The four in-pod 10 AWG ETFE jumper centrelines (GS22759-34-10), disconnect bay ->\n"
        "// ESC power bays, nacelle-local frame, starboard, tilt 0 (mm).  Brief Q option Q6,\n"
        "// owner 2026-12-21.\n"
        "// License: CERN-OHL-W-2.0 -- see LICENSES/CERN-OHL-W 2.0 "
        "(SPDX-License-Identifier: CERN-OHL-W-2.0)\n"
        f"ETFE_JUMPER_OD   = {J_OD};   // [mm] wire envelope (GS22759-34-10 max OD 0.138 in)\n"
        f"ETFE_JUMPER_BORE = {2 * CH};   // [mm] channel bore\n"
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
        c, info = smooth(V, D, R[key], list(out.values()), MF)
        if info["bend_min_mm"] < R_MIN - 0.05:
            # No smoothing of the taut route keeps the bend rule (ESC B -, 2026-12-21: routed
            # last round the forward ring, it turns 90 deg in the 0.19 in between the pocket
            # face and the Z 47.9 web).  Re-route it at the widest clearance with the wires
            # already smoothed blocked within one OD, then smooth that.
            taut = reroute(V, D, n, out)
            if taut is not None:
                c, info = smooth(V, D, taut, list(out.values()), MF)
                info["rerouted"] = True
        L = float(np.linalg.norm(np.diff(c, axis=0), axis=1).sum())
        info["length_mm"] = round(L, 1)
        good = (info["bend_min_mm"] >= R_MIN - 0.05 and min(info[k] for k in
                ("skin_mm", "dam_mm", "duct_wall_mm", "trunnion_mm", "spacing_mm")) >= 0.0)
        ok &= good
        rep["wires"][n] = info
        out[n] = c
        print(f"  {n}: {L / INCH:.2f} in ({L:.1f} mm), bend {info['bend_min_mm'] / INCH:.3f} in "
              f"({info['bend_min_mm']} mm, rule {R_MIN}), skin {info['skin_mm']:+.2f}, dam "
              f"{info['dam_mm']:+.2f}, duct {info['duct_wall_mm']:+.2f}, trunnion "
              f"{info['trunnion_mm']:+.2f} mm  {'OK' if good else 'CHECK'}")
    sp = {}
    for i, n1 in enumerate(NAMES):
        for n2 in NAMES[i + 1:]:
            p1, p2 = out[n1], out[n2]
            m1, m2 = checked(V, p1), checked(V, p2)
            if m1.any() and m2.any():
                sp[f"{n1} | {n2}"] = round(float(cKDTree(p2[m2]).query(p1[m1])[0].min()
                                                 - J_OD), 2)
    rep["wire_spacing_margin_mm"] = sp
    for k, v in sp.items():
        print(f"  spacing {k}: {v:+.2f} mm")
        ok &= v >= -0.25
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
