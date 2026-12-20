#!/usr/bin/env python3
"""nacelle64_nav_route.py -- NAC-64-NAV-CROSS: the nav-light lead from the fuselage to the light.

WHY THIS EXISTS
---------------
Owner decision 2026-12-19 (NAC-64-NAV-CROSS option A): the WS2812C nav-light 3-core
(WIRE-28AWG-NAC) crosses the tilt joint through the spar-bore centre twist with the four OD-17
10 AWG feeds.  This tool is the single source of that route.  It
  1. draws the lead in the NACELLE-LOCAL frame (nacelle64_assembly_check.py header):
       spar side  in the dorsal wall lune of the 2 x 2 feed group (0.27 in (6.85 mm) off the
                  axis), from the hull centre plane to the spar tip.  Over the 70 mm free length
                  it takes the tilt as twist with the feeds (same helix model as
                  nacelle64_optD_concept.spar_side_path); wing-ward of that it is wing-fixed.
                  The hull-side exit is ASSUMED (the wing-side run of the 10 AWG harness is not
                  drawn in the repo either, WIRE-10AWG-MASS);
       pod side   fixed to the pod: out of the lune dorsally through the open bend chamber
                  (trunnion collar cut), clear of the feeds as they drop forward, up through the
                  bore wall into the dorsal foam bay (az ~315), aft of ESC A's power bay and
                  through the ESC A inter-board gallery (az 268 -> 234, laid; Brief Q4e,
                  2026-12-20 -- it crossed the A logic bay before the board swap), forward
                  through the outboard foam (az 234 -> 190), and on a 7.4 mm arc into the
                  existing nav groove (az 180), which it follows down to the emitter pocket at
                  NAV_LIGHT_Z;
  2. writes the pod-side polyline as an OpenSCAD include
     (airframe/openscad/nacelles/nav_wire_route_64mm_path.scad); the pod SCAD includes it and cuts
     nav_lead_channel() along it (owner 2026-12-19), and nav_wire_route_64mm.scad draws it;
  3. with --pod-check, renders the pod's service-path solids from the live pod SCAD and checks the
     channel-plus-dam envelope against them (skin and duct air, OD-17 channels, servo, motor leads,
     feed galleries, ESC bays and discharge channel).

Why the wall lune, not the centre void: the OD-17 pod channels hold the feeds as a touching 2 x 2
from the spar mouth through the bend (offsets +/-2.75 mm, 5.5 mm wires), so a lead in the
0.090 in (2.28 mm) centre void cannot get out between them; the first route drawn that way hit
ESC A - by 0.085 in (2.17 mm) (assembly check, 2026-12-19).  The dorsal lune lead exits without
crossing a feed.  Cost: off the torsion axis it needs helix slack (reported).

Why a laid stretch: around the duct at r 1.4-1.8 in (36-46 mm), between the spar mouth (az 0)
and the light (az 180), the ESC bays, their discharge channel and the feed galleries close every
foam path in both directions (slices mapped 2026-12-19).  Until Brief Q4e (owner 2026-12-20) the
lead was laid across the ESC A logic bay; the swap put ESC A's power board in that bay, so the
lead now crosses in the inter-board gallery between ESC A's two boards (open, under no board),
and no longer lies in any ESC bay.  The lay inside the gallery is ASSUMED and needs owner
review; it shares the gallery with ESC A's inter-board harness.

Numbers (mm in the code; inches first in the report):
  NAV_WIRE_BORE 2.4: the pod's nav bore (nacelle_pod_64mm_tandem.scad).  The channel uses it.
  LEAD_OD_MAX 2.2: design maximum lead OD (the pod bore is 2.4; the lune leaves 0.008 in
      (0.20 mm) to the spar wall at this OD).  WIRE-28AWG-NAC OD is UNVERIFIED (marketplace part,
      no maker data); the lead shall be measured against this before it is bought.
  R_MIN 7.2: bend radius at least 3 x the bore (3 x the lead OD would be 6.6; the larger governs).
  NAC_DAM_R 1.80: the foam dam the pod grows around every service path (pod SCAD).

Usage:  /usr/bin/python3 tools/nacelle64_nav_route.py [--write-scad] [--pod-check] [--json OUT]
Example: /usr/bin/python3 tools/nacelle64_nav_route.py --write-scad --pod-check
Needs:   numpy, trimesh, manifold3d; OpenSCAD 2021+ with the manifold backend for --pod-check.

Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP (GitHub Stab-Rabbit-coding) -- owner decision
         and request 2026-12-19.
AI note: Tool by Claude (Claude Opus 5.5, Anthropic), 2026-12-19, per AGENTS.md sec. 3.
         Geometric; ENGINEERING REVIEW REQUIRED (the in-bay lay is ASSUMED).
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
PATH_SCAD = SCAD_DIR / "nav_wire_route_64mm_path.scad"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import nacelle64_assembly_check as a  # noqa: E402

PZ = a.PIVOT_Z                            # tilt axis Z (107.25)
X0 = a.TRUNNION_X0                        # spar tip (60.81)
NAV_WIRE_BORE = 2.4
LEAD_OD_MAX = 2.2
LUNE_Y = -6.85                            # dorsal wall lune of the 2 x 2 group (pod frame)
SPAR_ID = 16.3
R_MIN = round(3 * NAV_WIRE_BORE, 3)
NAC_DAM_R = 1.80
FEED_OD, FEED_OFF = 5.5, 2.75             # OD-17 modelled feed OD and 2 x 2 offsets
NAV_GROOVE_R = 41.24                      # nav bore centre radius at az 180 (pod SCAD chan_in)
NAV_LIGHT_Z = 83.846                      # emitter station (pod SCAD NAV_LIGHT_Z)
ARC_R, ARC_Z_END = 7.4, 86.0              # entry arc into the groove
INCH = 25.4


def pol(r: float, az: float, z: float) -> list[float]:
    a = np.radians(az)
    return [r * np.cos(a), r * np.sin(a), z]


# Pod-side control points (tilt 0).  "c" = cartesian [x, y, z]; "p" = polar [r, az deg, z].
CTRL = [
    ("c", [X0 + 30.0, LUNE_Y, PZ]), ("c", [X0 + 14.0, LUNE_Y, PZ]), ("c", [X0, LUNE_Y, PZ]),
    ("c", [54.0, LUNE_Y - 0.6, PZ - 0.3]),   # dorsal of the feeds, which drop forward (-Z)
    ("c", [47.0, -10.0, 106.0]),
    ("c", [42.0, -14.0, 103.5]),
    ("c", [38.0, -20.0, 99.5]),              # through the collar-cut wall
    ("c", [33.5, -27.0, 99.5]),              # dorsal foam bay, az ~321
    # Brief Q4e (owner 2026-12-20): the dorsal slot is now ESC A's POWER bay (Z 59.1-105.4), so
    # the lead no longer crosses it; it climbs aft of that bay into the ESC A inter-board gallery
    # (az 210-268, Z 101.4-115.1; laid there: ASSUMED, owner review), leaves it through its
    # forward face between the two A bays and runs forward of the A logic bay to the groove.
    ("p", [44.0, 312.0, 103.5]),             # dorsal foam, climbing aft of the power bay
    ("p", [43.0, 304.0, 107.5]),
    ("p", [42.0, 292.0, 110.5]),
    ("p", [41.0, 278.0, 110.5]),
    ("p", [40.0, 264.0, 110.5]),             # into the gallery's az-268 end
    ("p", [40.0, 250.0, 107.0]),             # laid through the gallery (ASSUMED)
    ("p", [40.0, 237.0, 101.0]),             # out through its forward face
    ("p", [40.0, 227.0, 94.0]),              # outboard foam, forward of the A logic bay
    ("p", [40.2, 216.0, 90.5]),
    ("p", [40.6, 211.0, 90.4]),
    ("p", [41.0, 203.0, 92.0]),
]


def _catmull(P: np.ndarray, n: int = 14) -> np.ndarray:
    """Centripetal Catmull-Rom through P (end tangents by reflection)."""
    out = []
    P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1:i + 3]
        t0 = 0.0
        t1 = t0 + np.linalg.norm(p1 - p0) ** 0.5
        t2 = t1 + np.linalg.norm(p2 - p1) ** 0.5
        t3 = t2 + np.linalg.norm(p3 - p2) ** 0.5
        for t in np.linspace(t1, t2, n, endpoint=False):
            a1 = (t1 - t) / (t1 - t0) * p0 + (t - t0) / (t1 - t0) * p1
            a2 = (t2 - t) / (t2 - t1) * p1 + (t - t1) / (t2 - t1) * p2
            a3 = (t3 - t) / (t3 - t2) * p2 + (t - t2) / (t3 - t2) * p3
            b1 = (t2 - t) / (t2 - t0) * a1 + (t - t0) / (t2 - t0) * a2
            b2 = (t3 - t) / (t3 - t1) * a2 + (t - t1) / (t3 - t1) * a3
            out.append((t2 - t) / (t2 - t1) * b1 + (t - t1) / (t2 - t1) * b2)
    out.append(P[-2])
    return np.array(out)


def pod_side_path() -> np.ndarray:
    """Pod-frame polyline (tilt 0) from 30 mm inside the spar to the emitter bore, mm."""
    ctl = [np.array(v if k == "c" else pol(*v), float) for k, v in CTRL]
    ys = -ARC_R
    zs = ARC_Z_END + ARC_R
    for y in (ys - 4.0, ys):                 # lead-in along +Y at the arc start height
        ctl.append(np.array([-np.sqrt(NAV_GROOVE_R ** 2 - y ** 2), y, zs]))
    arc = []
    for ph in np.radians(np.arange(5.0, 90.1, 5.0)):
        y = -ARC_R + ARC_R * np.sin(ph)
        arc.append([-np.sqrt(NAV_GROOVE_R ** 2 - y ** 2), y, ARC_Z_END + ARC_R * np.cos(ph)])
    for z in np.arange(ARC_Z_END - 0.5, NAV_LIGHT_Z, -0.5):
        arc.append([-NAV_GROOVE_R, 0.0, z])
    arc.append([-NAV_GROOVE_R, 0.0, NAV_LIGHT_Z])
    return np.vstack([_catmull(np.array(ctl)), np.array(arc)])


def hull_centre_x() -> float:
    """Local X of the hull centre plane (hull x = 0), starboard nacelle."""
    return float(a.hull_to_local("stbd")[0, 3])


TWIST_L = 70.0                            # free twist length in the bore (OD-17 model)


def spar_side_path(tilt: float = 0.0, x_fuse: float | None = None) -> np.ndarray:
    """Lead in the bore at tilt `tilt`: wing-fixed from the hull centre plane (ASSUMED exit) to
    X0 + TWIST_L, then twisting to the pod end at X0 + 6 (pod-fixed there), mm."""
    x_fuse = hull_centre_x() if x_fuse is None else x_fuse
    pts = [(x, LUNE_Y, PZ) for x in np.linspace(x_fuse, X0 + TWIST_L, 20, endpoint=False)]
    for f in np.linspace(0.0, 1.0, 25):
        th = np.radians(-tilt * f)               # tilt_matrix(t) = rot_x(-t) about the axis
        x = X0 + TWIST_L - (TWIST_L - 6.0) * f
        pts.append((x, np.cos(th) * LUNE_Y, PZ + np.sin(th) * LUNE_Y))
    return np.array(pts)


def helix_slack_mm(stroke_deg: float = 141.0) -> float:
    """Extra length the lune lead needs over the free length at the largest tilt from 0."""
    L = TWIST_L - 6.0
    return float(np.hypot(L, abs(LUNE_Y) * np.radians(stroke_deg)) - L)


def wall_gap_mm() -> float:
    return float(SPAR_ID / 2 - abs(LUNE_Y) - LEAD_OD_MAX / 2)


def lune_gap_to_feeds_mm() -> float:
    """Lead-to-feed gap in the bore section (the group twists rigidly: one section holds)."""
    c = np.hypot(abs(LUNE_Y) - FEED_OFF, FEED_OFF)
    return float(c - FEED_OD / 2 - LEAD_OD_MAX / 2)


def circumradius(p: np.ndarray, q: np.ndarray, r: np.ndarray) -> float:
    a_, b_, c_ = np.linalg.norm(q - r), np.linalg.norm(p - r), np.linalg.norm(p - q)
    area2 = np.linalg.norm(np.cross(q - p, r - p))
    return float("inf") if area2 < 1e-9 else float(a_ * b_ * c_ / (2.0 * area2))


def min_bend(pts: np.ndarray) -> tuple[float, np.ndarray]:
    rr = [circumradius(pts[i - 1], pts[i], pts[i + 1]) for i in range(1, len(pts) - 1)]
    k = int(np.argmin(rr))
    return float(rr[k]), pts[k + 1]


def write_scad(pts: np.ndarray, path: Path = PATH_SCAD) -> None:
    rows = ",\n".join(f"    [{p[0]:.3f}, {p[1]:.3f}, {p[2]:.3f}]" for p in pts)
    path.write_text(
        "// nav_wire_route_64mm_path.scad -- GENERATED by tools/nacelle64_nav_route.py;"
        " do not edit.\n"
        "// Pod-side nav lead polyline, nacelle-local frame, tilt 0 (mm)."
        "  NAC-64-NAV-CROSS option A.\n"
        "// License: CERN-OHL-W-2.0 -- see LICENSES/CERN-OHL-W 2.0 "
        "(SPDX-License-Identifier: CERN-OHL-W-2.0)\n"
        f"NAV_LEAD_OD_MAX = {LEAD_OD_MAX};   // [mm] design maximum lead OD"
        " (WIRE-28AWG-NAC OD UNVERIFIED)\n"
        f"NAV_LUNE_Y      = {LUNE_Y};   // [mm] lead offset in the spar bore (dorsal wall lune)\n"
        f"NAV_BEND_R_MIN  = {R_MIN};   // [mm] 3 x NAV_WIRE_BORE\n"
        f"NAV_HULL_CL_X   = {hull_centre_x():.3f};   // [mm] hull centre plane, local X"
        " (ASSUMED exit)\n"
        f"NAV_POD_PTS = [\n{rows}\n];\n")


# ---- pod service-path check (renders the live pod SCAD) -----------------------------------------
GROUPS = {
    "air": "nac_air_side();",
    "esc": "esc_bay_cut(); esc_disconnect_bay(pylon_side = PYLON_SIDE); "
           "esc_wire_exit_slot(pylon_side = PYLON_SIDE); esc_discharge_ports();",
    "od17": "od17_wire_channels();",
    "servo": "$nsv_side = PYLON_SIDE; nsv_pod_cuts();",
    "gal": "nac_feed_galleries();",
    "misc": "tilt_drive_relief(); motor_lead_routes(); nozzle_ring_pocket(); bore_key_slots();",
    "nav": "nav_light_pocket(pylon_side = PYLON_SIDE); "
           "hull() nav_wire_channel(pylon_side = PYLON_SIDE);",
    "trun": "trunnion_collar_cut();",
}


def _render(group: str, out: Path) -> None:
    src = out.with_suffix(".scad")
    src.write_text(f"P64_NO_RENDER = 1;\ninclude <{POD_SCAD}>\n{GROUPS[group]}\n")
    subprocess.run(["openscad", "--backend=manifold", "-o", str(out), str(src)],
                   check=True, capture_output=True, timeout=900)


def pod_check(pts: np.ndarray) -> dict:
    import manifold3d as m  # noqa: PLC0415
    import trimesh  # noqa: PLC0415

    def man(t):
        q = m.Mesh(vert_properties=np.asarray(t.vertices, np.float32),
                   tri_verts=np.asarray(t.faces, np.uint32))
        q.merge()
        return m.Manifold(q)

    def tubeman(p, d):
        acc = m.Manifold()
        for a_, b_ in zip(p[:-1], p[1:]):
            if np.linalg.norm(b_ - a_) < 1e-6:
                continue
            acc = acc + man(trimesh.creation.cylinder(radius=d / 2, segment=[a_, b_], sections=16))
            acc = acc + man(trimesh.creation.icosphere(subdivisions=1, radius=d / 2)
                            .apply_translation(b_))
        return acc

    tmp = Path(tempfile.mkdtemp(prefix="navroute_"))
    tm = {}
    for g in GROUPS:
        _render(g, tmp / f"{g}.stl")
        tm[g] = trimesh.load(tmp / f"{g}.stl", force="mesh")
    pod = pts[pts[:, 0] < X0 - 0.5]
    sd = {g: trimesh.proximity.signed_distance(tm[g], pod) for g in ("esc", "trun", "nav", "gal")}
    # B: laid in an ESC bay; G: laid in a feed gallery (Q4e, 2026-12-20); o: open chamber / groove
    lab = np.where(sd["esc"] > 0, "B", np.where(sd["gal"] > 0, "G", np.where(
        (sd["trun"] > 0) | (sd["nav"] > 0), "o", "c")))
    runs, i = [], 0
    while i < len(lab):
        if lab[i] == "c":
            j = i
            while j + 1 < len(lab) and lab[j + 1] == "c":
                j += 1
            runs.append(pod[max(i - 1, 0):min(j + 2, len(lab))])
            i = j + 1
        else:
            i += 1
    ch = m.Manifold()
    dam = m.Manifold()
    for r in runs:
        ch = ch + tubeman(r, NAV_WIRE_BORE)
        dam = dam + tubeman(r, NAV_WIRE_BORE + 2 * NAC_DAM_R)
    L = {g: man(tm[g]) for g in GROUPS}
    seg = np.linalg.norm(np.diff(pod, axis=0), axis=1)
    out: dict = {
        "channel_runs": len(runs),
        "channel_length_mm": round(float(sum(np.linalg.norm(np.diff(r, axis=0), axis=1).sum()
                                             for r in runs)), 1),
        "in_esc_bay_length_mm": round(float(seg[(lab[:-1] == "B") & (lab[1:] == "B")].sum()), 1),
        "in_gallery_length_mm": round(float(seg[(lab[:-1] == "G") & (lab[1:] == "G")].sum()), 1),
        "dam_vs_air_mm3": round(float((dam ^ L["air"]).volume()), 2),
        "channel_vs_air_mm3": round(float((ch ^ L["air"]).volume()), 2),
    }
    for g in ("od17", "servo", "misc"):
        out[f"dam_vs_{g}_mm3"] = round(float((dam ^ L[g]).volume()), 2)
        out[f"channel_gap_to_{g}_mm"] = round(float(ch.min_gap(L[g], 10.0)), 2)

    def pieces(cut):
        out_p = []
        for c in (dam ^ cut).decompose():
            if c.volume() < 0.05:
                continue
            v = np.asarray(c.to_mesh().vert_properties)[:, :3].mean(0)
            out_p.append({"mm3": round(float(c.volume()), 1),
                          "az_deg": round(float(np.degrees(np.arctan2(v[1], v[0])) % 360), 0),
                          "z_mm": round(float(v[2]), 1)})
        return out_p
    # Where the dam meets a cut the lead is laid through, only its entry and exit are expected:
    # since Q4e (2026-12-20) the ESC A inter-board gallery (az ~268 and ~210), and no ESC bay.
    out["dam_meets_esc_cuts"] = pieces(L["esc"])
    out["dam_meets_gal_cuts"] = pieces(L["gal"])
    return out


def report(pts: np.ndarray, spar: np.ndarray, pc: dict | None) -> dict:
    rb, at = min_bend(pts)
    pod = pts[pts[:, 0] < X0 - 0.5]
    res: dict = {
        "lead_od_max_mm": LEAD_OD_MAX,
        "lune_offset_mm": LUNE_Y,
        "bore_gap_to_feeds_mm": round(lune_gap_to_feeds_mm(), 2),
        "bore_gap_to_spar_wall_mm": round(wall_gap_mm(), 2),
        "lune_fits": lune_gap_to_feeds_mm() > 0 and wall_gap_mm() > 0,
        "helix_slack_mm": round(helix_slack_mm(), 2),
        "min_bend_radius_mm": round(rb, 2), "min_bend_at": [round(float(v), 1) for v in at],
        "bend_ok": rb >= R_MIN,
        "pod_side_length_mm": round(float(np.linalg.norm(np.diff(pod, axis=0), axis=1).sum()), 1),
        "spar_side_length_mm": round(float(np.linalg.norm(np.diff(spar, axis=0), axis=1).sum()), 1),
        "hull_centre_x_mm": round(float(spar[0, 0]), 2),
    }
    if pc:
        res["pod_check"] = pc
    print(f"nav lead, NAC-64-NAV-CROSS option A (lead OD max {LEAD_OD_MAX / INCH:.3f} in "
          f"({LEAD_OD_MAX} mm), UNVERIFIED for WIRE-28AWG-NAC)")
    print(f"  bore lune at {abs(LUNE_Y) / INCH:.3f} in ({abs(LUNE_Y)} mm) dorsal: gap to feeds "
          f"{lune_gap_to_feeds_mm() / INCH:.3f} in ({lune_gap_to_feeds_mm():.2f} mm), "
          f"to the spar wall "
          f"{wall_gap_mm() / INCH:.3f} in ({wall_gap_mm():.2f} mm): "
          f"{'fits' if res['lune_fits'] else 'DOES NOT FIT'}")
    print(f"  helix slack at 141 deg over the free length: {helix_slack_mm() / INCH:.3f} in "
          f"({helix_slack_mm():.2f} mm)")
    print(f"  min bend {rb / INCH:.3f} in ({rb:.1f} mm) vs {R_MIN / INCH:.3f} in ({R_MIN} mm): "
          f"{'PASS' if res['bend_ok'] else 'FAIL'}")
    print(f"  pod side {res['pod_side_length_mm'] / INCH:.2f} in ({res['pod_side_length_mm']} mm); "
          f"spar side {res['spar_side_length_mm'] / INCH:.2f} in ({res['spar_side_length_mm']} mm)")
    if pc:
        for k, v in pc.items():
            print(f"  {k}: {v}")
    return res


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--write-scad", action="store_true", help=f"write {PATH_SCAD.name}")
    ap.add_argument("--pod-check", action="store_true", help="render service paths and check")
    ap.add_argument("--json", type=Path)
    args = ap.parse_args(argv)
    pts = pod_side_path()
    spar = spar_side_path()
    if args.write_scad:
        write_scad(pts)
    pc = pod_check(pts) if args.pod_check else None
    res = report(pts, spar, pc)
    if args.json:
        args.json.write_text(json.dumps(res, indent=2))
    ok = res["bend_ok"] and res["lune_fits"]
    if pc:
        ok = ok and pc["dam_vs_air_mm3"] < 0.5 and all(
            pc[f"dam_vs_{g}_mm3"] < 0.5 for g in ("od17", "servo", "misc"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
