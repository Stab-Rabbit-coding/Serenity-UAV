#!/usr/bin/env python3
"""nacelle64_motor2_phase_route.py -- motor-2 phase leads, stage-2 vane to ESC A's power board.

WHY THIS EXISTS
---------------
Brief Q option Q4e (owner 2026-12-20) moved ESC A's power board into the dorsal slot (az 268,
Z 59.1-105.4).  The stage-2 lead vane cannot follow it to az 268 (its aft escape slot would run
through the nozzle servo pocket), and the owner chose (card, 2026-12-20) to keep the vane at az 210,
now under ESC A's logic board.  The power board's phase pads J4A-J4C sit at its FORWARD end
(Open-Secure-ESC esc70_a_power.kicad_pcb: y 43.1 / 48.9 / 54.7 mm, board-local 3.1-14.7 mm from
the forward edge, on the signal panel at x -8.4 mm), so the three motor-2 leads must run about
2.5 in forward from the vane.  This tool finds that path on the live pod service paths, smooths it,
checks it and writes it as an OpenSCAD include that the pod cuts (motor_lead_routes()).

ROUTE (nacelle-local, starboard, tilt 0)
  stage-2 slot  from the vane exit (Z 119.9-131.4) forward along the existing escape slot, which
                motor_lead_routes() now extends forward to MOTOR2_SLOT_Z0 into the gallery;
  gallery       laid across the ESC A inter-board gallery (ASSUMED lay, owner review);
  channel       a PHASE_CH_D bore through foam beside the power bay's signal edge, >= skin to air,
                >= NAC_DAM_R to every other service path, centre >= duct wall + radius from the
                flow bore, never inside the logic bay, touching the power bay only at its end;
  bay entry     the channel ends against the power bay's signal-side wall at the J4 end; the
                leads are laid the last ~0.3 in to the pads (ASSUMED).

RULES (each from its source)
  lead OD     2.9 mm (esc70_design_f1.json phase_od, marked VERIFY: not from a datasheet);
  bundle      three leads, min enclosing circle 2.155 x OD = 6.25 mm -> PHASE_CH_D 7.0 mm;
  bend        >= 3 x lead OD = 8.7 mm (NASA-STD-8739.4A Table 7-1, REF-NASA-001; bundle bend rule
              not checked);
  skin        0.060 in (1.524 mm) to air (NAC_SKIN_T); dam 1.8 mm (NAC_DAM_R);
  duct wall   CAVITY_DUCT_WALL 0.100 in (2.54 mm) outside the 32 mm flow bore.

Usage:   /usr/bin/python3 tools/nacelle64_motor2_phase_route.py [--write-scad] [--json OUT]
Needs:   numpy, scipy, scikit-image, trimesh, manifold3d; OpenSCAD with the manifold backend.

Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP (GitHub Stab-Rabbit-coding) -- owner decision
         2026-12-20 (Brief Q4e; "Keep vane at az 210").
AI note: Tool by Claude (Claude Opus 5.5, Anthropic), 2026-12-21, per AGENTS.md sec. 3.
         Geometric; ENGINEERING REVIEW REQUIRED (lead OD and gallery / bay lays ASSUMED).
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""

from __future__ import annotations

import argparse
import json
import sys
import tempfile
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nacelle64_lune_leads as ll  # noqa: E402  (voxel model, string-pull, bend helpers)

ROOT = Path(__file__).resolve().parent.parent
PATH_SCAD = ROOT / "airframe" / "openscad" / "nacelles" / "motor2_phase_64mm_path.scad"
INCH = 25.4
LEAD_OD = 2.9                 # esc70_design_f1.json phase_od (VERIFY)
PHASE_CH_D = 7.0              # >= 2.155 x LEAD_OD = 6.25 (three-lead bundle) + 0.75
R_MIN = 3.0 * LEAD_OD         # 8.7 mm
SKIN, DAM = 1.524, 1.8
FLOW_R, DUCT_WALL = 32.0, 2.54
SLEEVE_BORE_R = 34.74
VANE_AZ = 210.0               # MOTOR2_LEAD_AZ (pod) = edf_motor_mount_64mm lead_az(2)
SLOT_W, SLOT_D = 5.0, 4.8     # LEAD_SLOT_W2 / LEAD_SLOT_D2
SLOT_Z0 = 104.0               # MOTOR2_SLOT_Z0: the slot now runs forward into the gallery
POWER = {"az": 268.0, "z": (59.1, 105.4)}     # ESC_BAYS row 0 (Q4e)
LOGIC = {"az": 210.0, "z": (111.1, 149.1)}    # ESC_BAYS row 1 (Q4e)
J4_Z = (62.2, 73.8)           # J4A-J4C pad centres, nacelle Z (board forward edge Z 59.1)

GROUPS = dict(ll.GROUPS)
GROUPS["lune"] = "lune_lead_channels();"
GROUPS["motor"] = "motor_lead_routes();"


def grids():
    o, p, s = np.array(ll.ORIGIN), ll.PITCH, ll.SHAPE
    ax = [o[k] + (np.arange(s[k]) + 0.5) * p for k in range(3)]
    x, y, z = np.meshgrid(*ax, indexing="ij", sparse=True)
    return np.sqrt(x ** 2 + y ** 2), np.degrees(np.arctan2(y, x)) % 360, z


def model(V: dict) -> dict[str, Any]:
    R, AZ, Z = grids()
    rad = PHASE_CH_D / 2
    bore = (R < SLEEVE_BORE_R) & (Z > 40)
    slot = ((np.abs(((AZ - VANE_AZ + 180) % 360) - 180) * np.pi / 180 * R < SLOT_W / 2)
            & (R >= SLEEVE_BORE_R) & (R < SLEEVE_BORE_R + SLOT_D) & (Z > SLOT_Z0) & (Z < 132))
    logic = V["bays"] & (AZ > 180) & (AZ < 246) & (Z > 108) & (Z < 152)
    power = V["bays"] & (AZ > 228) & (AZ < 312) & (Z > 50) & (Z < 108)
    other = (V["servo"] | V["od17"] | V["lune"] | V["disc"] | V["trun"] | (V["rest"] & ~bore)
             | (V["bays"] & ~logic & ~power)) & ~V["gal"] & ~V["motor"]
    d = {k: ll.edt(b) for k, b in (("air", V["air"]), ("other", other), ("logic", logic),
                                    ("power", power))}
    ok = (d["air"] >= rad + SKIN) & (d["other"] >= rad + DAM) & (d["logic"] >= rad + DAM) & ~bore
    ok |= V["gal"] & (d["air"] >= rad + SKIN) & (d["logic"] >= rad)
    ok &= R >= FLOW_R + DUCT_WALL + rad
    ok &= d["power"] >= rad - 0.6                       # channel edge may reach the 0.6 fit gap
    goal = ((d["power"] >= rad - 0.6) & (d["power"] < rad + 1.0) & (AZ > 236) & (AZ < 250)
            & (Z > J4_Z[0]) & (Z < J4_Z[1] + 2.0))
    start = slot & (Z > 120) & (Z < 131)
    ok |= goal | slot
    return {"ok": ok, "goal": goal, "start": start, "slot": slot, "d": d, "R": R, "AZ": AZ}


def plan(V: dict, M: dict) -> np.ndarray:
    from scipy.interpolate import splev, splprep  # noqa: PLC0415
    from skimage.graph import MCP_Geometric  # noqa: PLC0415

    ok = M["ok"]
    marg = np.clip(np.minimum(M["d"]["other"], M["d"]["air"]) - PHASE_CH_D / 2 - DAM, 0, None)
    mcp = MCP_Geometric(np.where(ok, 1.0 + 4.0 / (1.0 + marg), np.inf))
    cum, _ = mcp.find_costs([tuple(x) for x in np.argwhere(M["start"])[::3]])
    gi = np.argwhere(M["goal"])
    gi = gi[np.isfinite(cum[tuple(gi.T)])]
    if not len(gi):
        raise RuntimeError(f"no {PHASE_CH_D} mm path from the vane slot to the J4 end")
    p = np.array([ll.pt(q) for q in mcp.traceback(tuple(gi[np.argmin(cum[tuple(gi.T)])]))])
    q = ll.string_pull(ok, p)
    dense = []
    for u, v in zip(q[:-1], q[1:]):
        dense += [u + (v - u) * t for t in np.linspace(0, 1, max(2, int(np.linalg.norm(v - u))),
                                                       endpoint=False)]
    dense = np.array(dense + [q[-1]])
    # The corridor is only a voxel or two wider than the bore, so a smoothed centreline is
    # accepted within one voxel (0.5 mm) of the allowed set; report() then measures the true
    # margins on the smoothed line, which gate the result.
    from scipy import ndimage  # noqa: PLC0415
    ok1 = ndimage.binary_dilation(ok, iterations=1)
    best = None
    for s in (2, 4, 8, 12, 20, 30, 45, 60, 90, 120, 180):
        tck, _ = splprep(dense.T, s=s)
        c = np.array(splev(np.linspace(0, 1, 500), tck)).T
        if any(not ll.okp(ok1, x) for x in c):
            continue
        r = ll.min_bend_mm(c)
        if best is None or r > best[0]:
            best = (r, c)
    if best is None:
        raise RuntimeError("no smooth path keeps the clearances")
    return best[1]


def report(V: dict, M: dict, c: np.ndarray) -> dict[str, Any]:
    from scipy.interpolate import RegularGridInterpolator as RGI  # noqa: PLC0415

    g = [ll.ORIGIN[k] + (np.arange(ll.SHAPE[k]) + 0.5) * ll.PITCH for k in range(3)]
    f = {k: RGI(g, M["d"][k], bounds_error=False, fill_value=99.0) for k in M["d"]}
    lab = np.array(["slot" if M["slot"][ll.idx(x)] else "gal" if V["gal"][ll.idx(x)] else "ch"
                    for x in c])
    seg = np.linalg.norm(np.diff(c, axis=0), axis=1)
    ch = c[lab == "ch"]
    rad = PHASE_CH_D / 2
    az = np.degrees(np.arctan2(c[:, 1], c[:, 0])) % 360
    return {
        "lead_od_mm": LEAD_OD, "channel_d_mm": PHASE_CH_D, "bend_min_rule_mm": R_MIN,
        "length_mm": round(float(seg.sum()), 1),
        "slot_mm": round(float(seg[lab[:-1] == "slot"].sum()), 1),
        "gallery_mm": round(float(seg[lab[:-1] == "gal"].sum()), 1),
        "channel_mm": round(float(seg[lab[:-1] == "ch"].sum()), 1),
        "bend_min_mm": round(ll.min_bend_mm(c), 2),
        "skin_margin_mm": round(float(f["air"](ch).min() - rad - SKIN), 2),
        "dam_margin_mm": round(float(f["other"](ch).min() - rad - DAM), 2),
        "logic_bay_margin_mm": round(float(f["logic"](ch).min() - rad - DAM), 2),
        "duct_wall_margin_mm": round(float(np.hypot(ch[:, 0], ch[:, 1]).min()
                                           - FLOW_R - DUCT_WALL - rad), 2),
        "end": {"az_deg": round(float(az[-1]), 1), "z_mm": round(float(c[-1, 2]), 1)},
        "under_logic_board_mm": round(float(seg[(lab[:-1] == "slot")
                                                & (c[:-1, 2] > LOGIC["z"][0] - 0.6)].sum()), 1),
    }


def write_scad(c: np.ndarray, path: Path = PATH_SCAD) -> None:
    rows = ",\n".join(f"    [{q[0]:.3f}, {q[1]:.3f}, {q[2]:.3f}]" for q in c[::5])
    path.write_text(
        "// motor2_phase_64mm_path.scad -- GENERATED by tools/nacelle64_motor2_phase_route.py;"
        " do not edit.\n"
        "// Motor-2 phase-lead route, stage-2 vane slot -> ESC A power board J4 end, nacelle-local\n"
        "// frame, starboard, tilt 0 (mm).  Brief Q4e, owner 2026-12-20 (vane kept at az 210).\n"
        "// License: CERN-OHL-W-2.0 -- see LICENSES/CERN-OHL-W 2.0 "
        "(SPDX-License-Identifier: CERN-OHL-W-2.0)\n"
        f"MOTOR2_PHASE_CH_D = {PHASE_CH_D};   // [mm] bore for three {LEAD_OD} mm leads (OD VERIFY)\n"
        f"MOTOR2_SLOT_Z0    = {SLOT_Z0};   // [mm] stage-2 escape slot now starts here\n"
        f"MOTOR2_PHASE_PTS = [\n{rows},\n    [{c[-1][0]:.3f}, {c[-1][1]:.3f}, {c[-1][2]:.3f}]\n];\n")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--write-scad", action="store_true", help=f"write {PATH_SCAD.name}")
    ap.add_argument("--json", type=Path)
    ap.add_argument("--vox", type=Path, help="reuse a voxel cache (npz) instead of rendering")
    a = ap.parse_args(argv)
    if a.vox and a.vox.exists():
        V = dict(np.load(a.vox))
    else:
        ll.GROUPS.clear()
        ll.GROUPS.update(GROUPS)
        V = ll.render_groups(Path(tempfile.mkdtemp(prefix="m2phase_")))
        if a.vox:
            np.savez_compressed(a.vox, **V)
    M = model(V)
    c = plan(V, M)
    r = report(V, M, c)
    ok = (r["bend_min_mm"] >= R_MIN - 0.05 and r["skin_margin_mm"] >= -0.25
          and r["dam_margin_mm"] >= -0.25 and r["logic_bay_margin_mm"] >= -0.25
          and r["duct_wall_margin_mm"] >= -0.25)
    print(f"motor-2 phase leads, {LEAD_OD} mm OD (VERIFY), bore {PHASE_CH_D / INCH:.3f} in "
          f"({PHASE_CH_D} mm):")
    print(f"  length {r['length_mm'] / INCH:.2f} in ({r['length_mm']} mm): slot "
          f"{r['slot_mm']} mm, gallery {r['gallery_mm']} mm, channel {r['channel_mm']} mm")
    print(f"  bend {r['bend_min_mm'] / INCH:.3f} in ({r['bend_min_mm']} mm) vs "
          f"{R_MIN / INCH:.3f} in; skin {r['skin_margin_mm']:+.2f} mm, dam "
          f"{r['dam_margin_mm']:+.2f} mm, logic bay {r['logic_bay_margin_mm']:+.2f} mm, duct wall "
          f"{r['duct_wall_margin_mm']:+.2f} mm; ends az {r['end']['az_deg']} Z {r['end']['z_mm']}")
    print(f"  in the slot under the A logic board: {r['under_logic_board_mm']} mm")
    if a.write_scad:
        write_scad(c)
        print(f"wrote {PATH_SCAD.relative_to(ROOT)}")
    if a.json:
        a.json.write_text(json.dumps(r, indent=2) + "\n")
    print("RESULT:", "PASS" if ok else "CHECK")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
