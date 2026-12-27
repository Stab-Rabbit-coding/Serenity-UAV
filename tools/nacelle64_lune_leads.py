#!/usr/bin/env python3
"""nacelle64_lune_leads.py -- NAC-64-SERVO-PAIR option A.

The three signal-class leads in the free spar lunes.

WHY THIS EXISTS
---------------
Owner decision 2026-12-20 (NAC-64-SERVO-PAIR option A): besides the nav lead (dorsal lune,
tools/nacelle64_nav_route.py), three more leads cross the tilt joint, one in each free wall lune
of the 2 x 2 OD-17 feed group in the spar bore, each with its own pod channel:
    fore lune     SERVO-PWR   nozzle servo 6 V pair (F_NOZ branch, POWER_DISTRIBUTION sec. 3.3)
    ventral lune  SERVO-DATA  nozzle servo data pair (plan 2026-11-16-001 KTD4: the fuselage
                              nacelle gateway sends authenticated goal positions; no PWM)
    aft lune      ESC-CMD   ESC A + ESC B command lead (BOM WIRE-28AWG-STP)
Each lead is <= LEAD_OD_MAX (0.087 in, 2.2 mm), the same limit as the nav lead: that is what a
wall lune holds (0.008 in to the spar wall).

ROUTE (nacelle-local frame, starboard, tilt 0; nacelle64_assembly_check.py header)
  spar side   on the lune line, twisting with the feeds (same model as the nav lead);
  bend chamber (trunnion collar cut, open): laid loose, >= 1.1 mm from the OD-17 channel
              envelope (which is itself 0.6 mm round each feed) and >= 2.4 mm from other leads;
  pod channel NAV_WIRE_BORE (2.4 mm) bore through printed wall/foam, centre >= 3.0 mm from the
              air side and from every other service path (1.2 mm bore + the 1.8 mm foam dam),
              and >= 3.9 mm from another lead's channel (a 1.5 mm web), bend radius >= 7.2 mm;
  feed gallery the channel ends inside nac_feed_galleries(): the lead is LAID through the open
              galleries and the disconnect bay beside the 10 AWG feeds (ASSUMED lay, owner
              review), the servo leads into the ESC A logic bay, the ESC command lead (a 2-pair
              cable split in the disconnect bay) into both logic bays;
  servo stub  a SERVO_STUB_BORE channel from the ESC A logic bay into the nozzle servo pocket
              carrying both servo leads, centre >= 4.3 mm from air and other paths.

METHOD: the pod's service paths are rendered from the live pod SCAD and voxelised at 0.5 mm; a
minimum-cost path (scikit-image MCP, cost rising near obstacles) is found from each lune to the
galleries, string-pulled, then fitted with a smoothing spline accepted only if every channel point
stays in the allowed set and the bend radius holds.  The lead polylines are written to
airframe/openscad/nacelles/lune_leads_64mm_path.scad, which the pod includes and cuts
(lune_lead_channels(), a service path, so the foam core keeps its dam round it).

Usage:   /usr/bin/python3 tools/nacelle64_lune_leads.py [--write-scad] [--json OUT]
Example: /usr/bin/python3 tools/nacelle64_lune_leads.py --write-scad
Needs:   numpy, scipy, scikit-image, trimesh, manifold3d, Pillow;
         OpenSCAD with the manifold backend.

Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP (GitHub Stab-Rabbit-coding) -- owner decision
         2026-12-20 (option A, "one lead per free spar lune").
AI note: Tool by Claude (Claude Opus 5.5, Anthropic), 2026-12-20, per AGENTS.md sec. 3.
         Geometric; ENGINEERING REVIEW REQUIRED (gallery lays ASSUMED; lead ODs UNVERIFIED).
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
SCAD_DIR = ROOT / "airframe" / "openscad" / "nacelles"
POD_SCAD = SCAD_DIR / "nacelle_pod_64mm_tandem.scad"
PATH_SCAD = SCAD_DIR / "lune_leads_64mm_path.scad"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nacelle64_assembly_check as a  # noqa: E402

PZ, X0 = a.PIVOT_Z, a.TRUNNION_X0
LUNE = 6.85                       # lune offset from the axis (nav tool LUNE_Y)
LEADS = {                         # name: (lune, dy, dz) in the pod frame at tilt 0
    "SERVO-PWR": ("fore", 0.0, -LUNE),
    "SERVO-DATA": ("ventral", LUNE, 0.0),
    "ESC-CMD": ("aft", 0.0, LUNE),
}
ORDER = ("SERVO-DATA", "SERVO-PWR", "ESC-CMD")   # planning order (each avoids the earlier)
LEAD_OD_MAX = 2.2
BORE = 2.4                        # channel bore = NAV_WIRE_BORE
R_MIN = 7.2                       # 3 x bore
DAM = 1.8                         # NAC_DAM_R
CH_SEP = 3.9                      # channel centre spacing: 2.4 bore + 1.5 mm web
LOOSE_FEED = 1.1                  # chamber: lead radius from the OD-17 channel envelope
LOOSE_SEP = 2.4                   # chamber: lead to lead / nav lead
SERVO_STUB_BORE = 5.0             # two 2.2 mm leads side by side + 0.6
PITCH = 0.5
ORIGIN = (-62.0, -90.0, 0.0)
SHAPE = (280, 300, 350)
INCH = 25.4

GROUPS = {
    "air": "nac_air_side();",
    "bays": "esc_bay_cut(); esc_wire_exit_slot(pylon_side = PYLON_SIDE); esc_discharge_ports();",
    "disc": "esc_disconnect_bay(pylon_side = PYLON_SIDE);",
    "rest": "nav_light_pocket(pylon_side = PYLON_SIDE); hull() nav_wire_channel(pylon_side = "
            "PYLON_SIDE); nav_lead_channel(); bore_key_slots(); translate([0, 0, "
            "STATOR_SLV_Z_START]) cylinder(r = SLEEVE_BORE_R, h = AFT_SLV_Z_END - "
            "STATOR_SLV_Z_START); nozzle_ring_pocket(); tilt_drive_relief(); motor_lead_routes();",
    "gal": "nac_feed_galleries();",
    "servo": "$nsv_side = PYLON_SIDE; nsv_pod_cuts();",
    "trun": "trunnion_collar_cut();",
    "od17": "od17_wire_channels();",
}


# ---- voxel model ---------------------------------------------------------------------------------
def idx(p) -> tuple[int, int, int]:
    i, j, k = (int(round((p[n] - ORIGIN[n]) / PITCH - 0.5)) for n in range(3))
    return i, j, k


def pt(ijk) -> np.ndarray:
    return np.array([ORIGIN[i] + (ijk[i] + 0.5) * PITCH for i in range(3)])


def edt(b: np.ndarray) -> np.ndarray:
    from scipy import ndimage  # noqa: PLC0415
    return ndimage.distance_transform_edt(~b) * PITCH


def render_groups(tmp: Path) -> dict[str, np.ndarray]:
    import manifold3d as m  # noqa: PLC0415
    import trimesh  # noqa: PLC0415

    grid = {"pitch": PITCH, "x0": ORIGIN[0], "y0": ORIGIN[1], "z0": ORIGIN[2], "shape": SHAPE}
    procs = {}
    for g, body in GROUPS.items():
        src = tmp / f"{g}.scad"
        src.write_text(f"P64_NO_RENDER = 1;\ninclude <{POD_SCAD}>\n{body}\n")
        procs[g] = subprocess.Popen(["openscad", "--backend=manifold", "-o", str(tmp / f"{g}.stl"),
                                     str(src)],
                                    stdout=subprocess.DEVNULL,
                                    stderr=subprocess.DEVNULL)
    vox = {}
    for g, pr in procs.items():
        if pr.wait(timeout=1800) != 0:
            raise RuntimeError(f"openscad failed on group {g}")
        t = trimesh.load_mesh(tmp / f"{g}.stl")
        q = m.Mesh(vert_properties=np.asarray(t.vertices, np.float32),
                   tri_verts=np.asarray(t.faces, np.uint32))
        q.merge()
        vox[g] = a.raster(m.Manifold(q), grid)
    return vox


# ---- planner -------------------------------------------------------------------------------------
def allowed(V: dict, D: dict, goal: np.ndarray, others: np.ndarray | None):
    """Allowed set for a lune lead, and a per-voxel clearance margin for the cost."""
    d_other = edt(others) if others is not None else np.full(goal.shape, 99.0)
    cham = V["trun"]
    okc = cham & (D["od17"] >= LOOSE_FEED) & (D["rest"] >= LOOSE_SEP) & (d_other >= LOOSE_SEP)
    clear = DAM + BORE / 2
    near_goal = (D["goal"] < clear) & (D["obst_not_goal"] >= clear)
    okb = (~cham) & (D["air"] >= clear) & ((D["obst"] >= clear) | near_goal) & (d_other >= CH_SEP)
    ok = okc | okb | goal
    ok[idx((X0 - 0.4, 0, 0))[0]:, :, :] = False          # the spar itself: the lune line only
    marg = np.where(cham, np.minimum(D["od17"] - LOOSE_FEED, d_other - LOOSE_SEP),
                    np.minimum(np.minimum(D["obst"], D["air"]) - clear, d_other - CH_SEP))
    return ok, np.clip(marg, 0, None)


def okp(ok, p) -> bool:
    i = idx(p)
    return all(0 <= i[k] < ok.shape[k] for k in range(3)) and bool(ok[i])


def string_pull(ok, p: np.ndarray) -> np.ndarray:
    def los(u, v):
        n = max(2, int(np.linalg.norm(v - u) / 0.25))
        return all(okp(ok, u + (v - u) * t) for t in np.linspace(0, 1, n))
    out, i = [p[0]], 0
    while i < len(p) - 1:
        j = len(p) - 1
        while j > i + 1 and not los(p[i], p[j]):
            j -= 1
        out.append(p[j])
        i = j
    return np.array(out)


def bend_radius(c: np.ndarray) -> np.ndarray:
    d1 = np.gradient(c, axis=0)
    d2 = np.gradient(d1, axis=0)
    k = np.linalg.norm(np.cross(d1, d2), axis=1) / np.linalg.norm(d1, axis=1) ** 3
    return 1.0 / np.maximum(k, 1e-9)


def min_bend_mm(p: np.ndarray, step: float = 0.5) -> float:
    """Tightest bend of a polyline, resampled at `step` (the generated points are rounded to
    0.001 mm at ~0.1 mm spacing, so a three-point circumradius on them is rounding noise)."""
    d = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    s = np.arange(0.0, d[-1], step)
    return float(bend_radius(np.array([np.interp(s, d, p[:, k]) for k in range(3)]).T).min())


def tube_mask(paths, shape) -> np.ndarray:
    mk = np.zeros(shape, bool)
    for p in paths:
        p = p[p[:, 0] < X0 - 1]
        for u, v in zip(p[:-1], p[1:]):
            for t in np.linspace(0, 1, max(2, int(np.linalg.norm(v - u) / 0.25))):
                mk[idx(u + (v - u) * t)] = True
    return mk


def plan_lead(V, D, dy, dz, done):
    """Smoothest lead from the lune to a feed gallery that keeps every clearance.

    Tries the original corridor (cost weight 4, first gallery voxel reached) and, since the
    2026-12-27 pivot shift to 104.55 mm left the ventral lead short of the bend rule at its
    gallery entry, a centre-hugging corridor (weight 25) aimed 4 mm inside the gallery, so the
    spline turns inside it; the 2026-12-27 shift to 104.25 mm added the in-between and deeper
    corridors (weight 4-50, 2-6 mm inside).  The best bend that passes wins."""
    from scipy import ndimage  # noqa: PLC0415

    goal = V["gal"]
    ok, marg = allowed(V, D, goal, tube_mask(done, goal.shape) if done else None)
    start = idx((X0 - 1.5, dy, PZ + dz))
    ok[start] = True
    inside = ndimage.distance_transform_edt(goal) * PITCH
    best = None
    for weight, depth in ((4.0, 0.0), (25.0, 4.0), (10.0, 2.0), (25.0, 6.0), (50.0, 4.0),
                          (15.0, 3.0), (50.0, 6.0), (4.0, 2.0)):
        c = _smooth_lead(ok, marg, goal, inside, start, dy, dz, weight, depth)
        if c is not None and (best is None or c[0] > best[0]):
            best = c
    if best is None:
        raise RuntimeError("no smooth path keeps the bend radius and clearances "
                           f"(lead at dy {dy}, dz {dz})")
    c = best[1]
    if not goal[idx(c[-1])]:                              # finish inside the gallery
        t = (c[-1] - c[-2]) / np.linalg.norm(c[-1] - c[-2])
        c = np.vstack([c, c[-1] + t * 2.0])
    return c


def _smooth_lead(ok, marg, goal, inside, start, dy, dz, weight, depth):
    from scipy.interpolate import splev, splprep  # noqa: PLC0415
    from skimage.graph import MCP_Geometric  # noqa: PLC0415

    mcp = MCP_Geometric(np.where(ok, 1.0 + weight / (1.0 + marg), np.inf))
    cum, _ = mcp.find_costs([start])
    gi = np.argwhere(goal)
    gi = gi[np.isfinite(cum[tuple(gi.T)])]
    if not len(gi):
        raise RuntimeError("no path from the lune to a feed gallery")
    if depth > 0:
        gi = gi[inside[tuple(gi.T)] >= depth]
        if not len(gi):
            return None
    p = np.array([pt(q) for q in mcp.traceback(tuple(gi[np.argmin(cum[tuple(gi.T)])]))])
    if depth > 0:
        q = string_pull(ok, p)
    else:
        k = next(i for i, x in enumerate(p) if goal[idx(x)])
        q = string_pull(ok, p[:min(len(p), k + 12)])      # about 6 mm into the gallery
    q = np.vstack([[X0 + 30, dy, PZ + dz], [X0 + 14, dy, PZ + dz], [X0 + 2, dy, PZ + dz], q])
    dense = []
    for u, v in zip(q[:-1], q[1:]):
        dense += [u + (v - u) * t
                  for t in np.linspace(0, 1, max(2, int(np.linalg.norm(v - u) / 2)),
                                       endpoint=False)]
    dense = np.array(dense + [q[-1]])
    w = np.where(dense[:, 0] > X0 - 1, 20.0, 1.0)         # hold the spar part on the lune line
    best = None
    for s in (3, 5, 8, 10, 15, 20, 25, 28, 30, 40, 60, 80, 120, 160):
        tck, _ = splprep(dense.T, s=s, w=w)
        c = np.array(splev(np.linspace(0, 1, 700), tck)).T
        if any(not okp(ok, x) for x in c[c[:, 0] < X0 - 1.0]):
            continue
        spar = c[c[:, 0] > X0 + 1]
        if np.abs(np.hypot(spar[:, 1] - dy, spar[:, 2] - PZ - dz)).max() >= 0.6:
            continue
        r = float(bend_radius(c)[5:-5].min())
        if r >= R_MIN and (best is None or r > best[0]):
            best = (r, c)
    return best


def plan_servo_stub(V, D):
    from scipy import ndimage  # noqa: PLC0415
    from skimage.graph import MCP_Geometric  # noqa: PLC0415

    w = np.argwhere(V["bays"])
    q = np.array([pt(x) for x in w])
    az = np.degrees(np.arctan2(q[:, 1], q[:, 0])) % 360
    src = w[(az > 250) & (az < 290) & (q[:, 2] < 106)]      # ESC A logic bay (az 268)
    srcm = np.zeros(V["bays"].shape, bool)
    srcm[tuple(src.T)] = True
    clear = SERVO_STUB_BORE / 2 + DAM
    ok = (D["air"] >= clear) & (edt(V["rest"] | V["gal"] | V["od17"] | V["trun"]) >= clear) \
        & (edt(V["bays"] & ~srcm) >= clear)
    ok |= srcm | V["servo"]
    mcp = MCP_Geometric(np.where(ok, 1.0, np.inf))
    cum, _ = mcp.find_costs([tuple(x) for x in src[::4]])
    gi = np.argwhere(V["servo"])
    gi = gi[np.isfinite(cum[tuple(gi.T)])]
    path = np.array([pt(x) for x in mcp.traceback(tuple(gi[np.argmin(cum[tuple(gi.T)])]))])
    inb = np.array([srcm[idx(x)] for x in path])
    ins = np.array([V["servo"][idx(x)] for x in path])
    k0, k1 = np.where(~inb)[0][0], np.where(ins)[0][0]
    u, v = path[k0 - 1], path[k1]
    d = (v - u) / np.linalg.norm(v - u)
    del ndimage
    return u - d * 1.5, v + d * 1.5


# ---- report and outputs ------------------------------------------------------------------------
def report(V, D, leads: dict, stub) -> dict:
    from scipy.interpolate import RegularGridInterpolator as RGI  # noqa: PLC0415

    g = [ORIGIN[k] + (np.arange(SHAPE[k]) + 0.5) * PITCH for k in range(3)]
    f = {k: RGI(g, D[k], bounds_error=False, fill_value=99.0) for k in ("air", "obst_ng2", "od17")}
    out: dict = {"leads": {}}
    chans = {}
    for name, c in leads.items():
        body = c[:, 0] < X0 - 1
        cham = np.array([b and bool(V["trun"][idx(x)]) for x, b in zip(c, body)])
        gal = np.array([b and bool(V["gal"][idx(x)]) for x, b in zip(c, body)])
        ch = body & ~cham & ~gal
        chans[name] = c[ch]
        seg = np.linalg.norm(np.diff(c, axis=0), axis=1)
        e = c[np.argmax(gal)]
        out["leads"][name] = {
            "lune": LEADS[name][0],
            "pod_length_mm": round(float(seg[c[:-1, 0] < X0].sum()), 1),
            "channel_length_mm": round(float(seg[ch[:-1]].sum()), 1),
            "bend_min_mm": round(float(bend_radius(c)[5:-5].min()), 2),
            "channel_air_min_mm": round(float(f["air"](c[ch]).min()), 2),
            "channel_paths_min_mm": round(float(f["obst_ng2"](c[ch]).min()), 2),
            "chamber_od17_min_mm": round(float(f["od17"](c[cham]).min()), 2),
            "gallery_entry_az_deg": round(float(np.degrees(np.arctan2(e[1], e[0])) % 360)),
            "gallery_entry_z_mm": round(float(e[2]), 1),
        }
    gaps = {}
    names = list(chans)
    for i, n1 in enumerate(names):
        for n2 in names[i + 1:]:
            if len(chans[n1]) and len(chans[n2]):
                d = np.linalg.norm(chans[n1][:, None] - chans[n2][None], axis=2).min()
                gaps[f"{n1}|{n2}"] = round(float(d), 2)
    out["channel_centre_gaps_mm"] = gaps
    s = [stub[0] + (stub[1] - stub[0]) * t for t in np.linspace(0, 1, 40)]
    out["servo_stub"] = {"length_mm": round(float(np.linalg.norm(stub[1] - stub[0])), 1),
                         "air_min_mm": round(float(f["air"](s).min()), 2),
                         "bore_mm": SERVO_STUB_BORE}
    out["lead_od_max_mm"] = LEAD_OD_MAX
    return out


def load_paths(path: Path = PATH_SCAD) -> tuple[dict[str, np.ndarray], np.ndarray]:
    """Read the generated pod-side polylines back (single source for the assembly check)."""
    import re  # noqa: PLC0415
    s = path.read_text(encoding="utf-8")

    def arr(txt: str) -> np.ndarray:
        return np.array([[float(v) for v in r.split(",")]
                         for r in re.findall(r"\[([-\d., ]+)\]", txt)])
    leads = {n: arr(b) for n, b in re.findall(r'\["([A-Z-]+)", \[(.*?)\]\]', s, re.S)}
    hit = re.search(r"SERVO_STUB = \[(.*?)\];", s, re.S)
    if hit is None:
        raise ValueError(f"no SERVO_STUB in {path}")
    stub = arr(hit.group(1))
    return leads, stub


def spar_side_path(dy: float, dz: float, tilt: float = 0.0, x_fuse: float = X0 + 80.0,
                   twist_l: float = 70.0) -> np.ndarray:
    """A lune lead in the bore at tilt `tilt` (pattern of nacelle64_nav_route.spar_side_path):
    wing-fixed to X0 + twist_l, then twisting with the feed group to the pod end at X0 + 6."""
    pts = [(x, dy, PZ + dz) for x in np.linspace(x_fuse, X0 + twist_l, 20, endpoint=False)]
    for f in np.linspace(0.0, 1.0, 25):
        th = np.radians(-tilt * f)
        x = X0 + twist_l - (twist_l - 6.0) * f
        pts.append((x, np.cos(th) * dy - np.sin(th) * dz, PZ + np.sin(th) * dy + np.cos(th) * dz))
    return np.array(pts)


def write_scad(leads: dict, stub, path: Path = PATH_SCAD) -> None:
    def rows(p):
        return ",\n".join(f"        [{q[0]:.3f}, {q[1]:.3f}, {q[2]:.3f}]" for q in p)
    body = ",\n".join(f'    ["{n}", [\n{rows(c[c[:, 0] <= X0 + 0.5])}\n    ]]'
                      for n, c in leads.items())
    path.write_text(
        "// lune_leads_64mm_path.scad -- GENERATED by tools/nacelle64_lune_leads.py; do not edit.\n"
        "// Pod-side polylines of the three lune leads, nacelle-local frame, tilt 0 (mm).\n"
        "// NAC-64-SERVO-PAIR option A (owner 2026-12-20).\n"
        "// License: CERN-OHL-W-2.0 -- see LICENSES/CERN-OHL-W 2.0 "
        "(SPDX-License-Identifier: CERN-OHL-W-2.0)\n"
        f"LUNE_LEAD_OD_MAX = {LEAD_OD_MAX};   // [mm] design maximum lead OD (UNVERIFIED parts)\n"
        f"LUNE_LEAD_BORE   = {BORE};   // [mm] channel bore (= NAV_WIRE_BORE)\n"
        f"SERVO_STUB_BORE  = {SERVO_STUB_BORE};   // [mm] both servo leads, A logic bay -> servo\n"
        f"SERVO_STUB = [[{stub[0][0]:.3f}, {stub[0][1]:.3f}, {stub[0][2]:.3f}], "
        f"[{stub[1][0]:.3f}, {stub[1][1]:.3f}, {stub[1][2]:.3f}]];\n"
        f"LUNE_LEADS = [\n{body}\n];\n")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--write-scad", action="store_true", help=f"write {PATH_SCAD.name}")
    ap.add_argument("--json", type=Path, help="write the report as JSON")
    args = ap.parse_args(argv)

    tmp = Path(tempfile.mkdtemp(prefix="luneleads_"))
    V = render_groups(tmp)
    V["gal"] = V["gal"] & ~V["trun"]
    obst = V["bays"] | V["disc"] | V["rest"] | V["gal"] | V["servo"] | V["od17"]
    D = {"air": edt(V["air"]), "od17": edt(V["od17"]), "rest": edt(V["rest"]),
         "goal": edt(V["gal"]), "obst": edt(obst), "obst_not_goal": edt(obst & ~V["gal"]),
         "obst_ng2": edt(obst & ~V["gal"])}
    leads: dict[str, np.ndarray] = {}
    done: list[np.ndarray] = []
    for name in ORDER:
        _, dy, dz = LEADS[name]
        c = plan_lead(V, D, dy, dz, done)
        leads[name] = c
        done.append(c)
    stub = plan_servo_stub(V, D)
    res = report(V, D, leads, stub)
    print(f"lune leads (max OD {LEAD_OD_MAX / INCH:.3f} in ({LEAD_OD_MAX} mm), bore {BORE} mm, "
          f"bend radius >= {R_MIN / INCH:.3f} in ({R_MIN} mm)):")
    ok = True
    for n, r in res["leads"].items():
        good = (r["bend_min_mm"] >= R_MIN and r["channel_air_min_mm"] >= DAM + BORE / 2 - 0.25
                and r["chamber_od17_min_mm"] >= LOOSE_FEED - 0.25)
        ok &= good
        print(f"  {n:10s} {r['lune']:7s} lune: pod run {r['pod_length_mm'] / INCH:.2f} in, channel "
              f"{r['channel_length_mm'] / INCH:.2f} in, bend {r['bend_min_mm'] / INCH:.3f} in, "
              f"skin side {r['channel_air_min_mm'] / INCH:.3f} in, "
              f"feeds {r['chamber_od17_min_mm']:.2f}"
              f" mm, gallery az {r['gallery_entry_az_deg']} Z {r['gallery_entry_z_mm']}  "
              f"{'OK' if good else 'CHECK'}")
    for k, v in res["channel_centre_gaps_mm"].items():
        ok &= v >= CH_SEP - 0.25
        print(f"  channel centres {k}: {v / INCH:.3f} in ({v} mm)")
    st = res["servo_stub"]
    print(f"  servo stub {st['length_mm'] / INCH:.2f} in, bore {SERVO_STUB_BORE} mm, centre to air "
          f"{st['air_min_mm'] / INCH:.3f} in")
    if args.write_scad:
        write_scad(leads, stub)
        print(f"wrote {PATH_SCAD.relative_to(ROOT)}")
    if args.json:
        args.json.write_text(json.dumps(res, indent=2) + "\n")
    print("RESULT:", "PASS" if ok else "CHECK")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
