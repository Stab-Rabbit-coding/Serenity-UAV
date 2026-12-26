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
        _, p = fo.corridor(V, D, fo.window(V, az, z0, dz=12.0), [tuple(e + 2 * v)], block=blk,
                           wire=J.J_OD)
    except Exception:       # noqa: BLE001  (no corridor from that start)
        return None
    if p is None:
        return None
    return J.smooth(V, D, p, done, MF, iters=iters, head=head)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0],
                                 epilog="example: see the module docstring (Usage / Example)")
    ap.add_argument("--cache", type=Path, required=True)
    ap.add_argument("--routes", type=Path, required=True, help="smoothed routes (npz)")
    ap.add_argument("--prefix", default="Q6 A first ")
    ap.add_argument("--top", type=int, default=3, help="headings routed per lug form")
    ap.add_argument("--iters", type=int, default=3000)
    ap.add_argument("--json", type=Path)
    ap.add_argument("--out-npz", type=Path)
    a = ap.parse_args(argv)
    V = fo.load_groups(a.cache)
    D = fo.fields(V)
    MF = J.margin_field(D)
    R = {k.replace("_", " ").replace(a.prefix, ""): v for k, v in np.load(a.routes).items()}
    rep: dict[str, Any] = {"lug": {"part": "Panduit P10-6R-L (MS20659-165)", "L_mm": LUG_L,
                                   "W_mm": LUG_W, "barrel_od_mm": BARREL_OD,
                                   "reach_mm": REACH, "angled_geometry": "ASSUMED"},
                           "wires": {}}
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
