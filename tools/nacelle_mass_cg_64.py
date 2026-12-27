#!/usr/bin/env python3
"""
nacelle_mass_cg_64.py — rotating-assembly mass, CG and PIVOT_Z for the 64 mm
QX-Motor tandem nacelle (plan 2026-09-28-001 U5; WBS NAC-64-GEOM-05).

WHY A SEPARATE TOOL
-------------------
tools/nacelle_mass_cg.py is the authority for the 50 mm pod and stays so.  The
64 mm pod is a parameter override of the same SCAD
(airframe/openscad/nacelles/nacelle_pod_64mm_tandem.scad), so this tool reuses
that tool's measuring function, density, on-axis items and clearance model,
and replaces only the rows the 64 mm stack changes.  The tilt pivot sits at
the CG of everything that tilts (plan 003 KTD7), so PIVOT_Z is an OUTPUT here.

ROW PROVENANCE — every row is one of:
  MEASURED  a printed part measured from its own STL at RHO_PRINT;
  SHEET     a manufacturer figure [REF-EDF-003];
  SCALED    a measured 50 mm part scaled to the 64 mm geometry, est.;
  ASSUMED   no source exists yet — stated basis and a VERIFY flag.
No row is TBD (AGENTS.md engineering requirements).

STATIONS (nacelle-local Z from the intake face, mm) mirror
nacelle_pod_64mm_tandem.scad: proportion-trade pick (radial 1.21, axial
1.13, L 209.3), elliptical lip + straight duct, rotor-1 hub 30.5-41.2,
motor 1 45.2-103.2, rotor-2 hub 104.2-114.9, motor 2 118.9-176.9, nozzle
pocket 187.86.

Usage:
    /usr/bin/python3 tools/nacelle_mass_cg_64.py --pod-stl PATH [--json]

--pod-stl is the rendered 64 mm pod (nacelle-local frame, not hull-baked).
Exit 0 = rolled up and the 3.0 in gear clears in hover.

References (REFERENCES.md): [REF-EDF-003] QF2822-2300KV motor mass 140 g (2400KV: 135 g).

Author: Steve Griffing, PE(CSE), CISSP-ISSEP, CEH (GitHub Stab-Rabbit-coding) —
owner direction to recompute CG and re-site the pivot trunnion (2026-10-03).
Tool and analysis by Claude (Claude Opus 5.5, Anthropic) under the author's
direction, per AGENTS.md AI attribution.  Derivative of nacelle_mass_cg.py.
License: MIT — see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nacelle_mass_cg as base  # noqa: E402 sibling tool; path set above

import nacelle_64_scale  # noqa: E402  single-source shell scale (x1.06 on 2026-10-05)
K = nacelle_64_scale.get("P64_K")    # radial scale
A = nacelle_64_scale.get("P64_A")    # axial scale
ROTOR_Z = 30.5           # rotor-1 hub face, behind the elliptical lip + duct
STAGE = 72.7             # shaft 10.7 + gap 1 + plate 3 + body 58.0
NOZ_Z = nacelle_64_scale.get("P64_Z_NOZ")   # nozzle pocket station (F0 166.25 x A; F1 160.25)
F1 = nacelle_64_scale.layout() == "F1"      # S5: P64_NOZ_LAYOUT (environment override applied)
LBM_PER_G = 1.0 / 453.592

# Adopted stack stations [mm] — mirror nacelle_pod_64mm_tandem.scad.
ROTOR1 = (ROTOR_Z, ROTOR_Z + 10.7)
MOTOR1 = (ROTOR_Z + 14.7, ROTOR_Z + STAGE)
ROTOR2 = (ROTOR_Z + STAGE + 1.0, ROTOR_Z + STAGE + 11.7)
MOTOR2 = (ROTOR_Z + STAGE + 15.7, ROTOR_Z + 2 * STAGE + 1.0)
STATOR_SLV = (ROTOR_Z + 11.7, ROTOR_Z + STAGE + 0.5)
AFT_SLV = (ROTOR_Z + STAGE + 0.5, NOZ_Z)
ESC_BAY_CG = 95.0 * A    # bays centred with the stretched shell
DISC_BAY_Z = 51.0 * A    # 10 AWG disconnect bay (wrapper ESC_DISC_Z)
DISC_COVER_X, DISC_COVER_Z = 45.8, 48.0   # cover CG, nacelle-local (nacelle64_disc_cover.py)
PIVOT_Z_SET = nacelle_64_scale.pivot_z()   # PIVOT_Z currently set in the 64 mm wrapper
# Brief Q option Q6: GS22759-34-10 ETFE, 32.4 lb/1000 ft (48.2 g/m), Glenair GS22759-34 sheet
# (research_notes/UAV ESC wire market survey/verified_feed_wire.md, table row /34).
ETFE_10AWG_G_PER_M = 48.2
JUMPER_SCAD = (Path(__file__).resolve().parent.parent / "airframe" / "openscad" / "nacelles"
               / "etfe_jumpers_64mm_path.scad")


def jumper_lateral_rows() -> list[tuple[float, float, float]]:
    """(mass g, x, y) rows for the ETFE jumpers (per path segment) and their four lugs."""
    import re
    import numpy as np
    rows = []
    for blk in JUMPER_SCAD.read_text().split('    ["')[1:]:
        p = np.array([[float(v) for v in m.groups()] for m in
                      re.finditer(r"\[(-?[\d.]+), (-?[\d.]+), (-?[\d.]+)\]", blk)])
        seg = np.linalg.norm(np.diff(p, axis=0), axis=1)
        mid = 0.5 * (p[1:] + p[:-1])
        rows += [(float(L) / 1000.0 * ETFE_10AWG_G_PER_M, float(c[0]), float(c[1]))
                 for L, c in zip(seg, mid)]
    rows.append((4 * 2.1, 40.5, 0.0))     # lugs: X_LUG, stud line centred on y 0
    rows.append((4 * 2.1, 39.3, 0.0))     # OD-17 feed lugs, one layer below (ring X 38.1, barrel
    #                                       40.5; owner 2026-12-27)
    cov = printed_by_ref()["PRINT-NAC64-DISC-COVER"] + 2 * (0.47 + 0.2)
    rows.append((cov, DISC_COVER_X, 0.0))  # disconnect-pocket cover (nacelle64_disc_cover.py)
    return rows


def jumpers() -> tuple[float, float]:
    """Total centreline length [m] and length-weighted Z [mm] of the four ETFE jumpers, read
    from the generated path file (tools/nacelle64_jumper_takeoff.py --build)."""
    import re
    import numpy as np
    total = mom = 0.0
    for blk in JUMPER_SCAD.read_text().split('    ["')[1:]:
        p = np.array([[float(v) for v in m.groups()] for m in
                      re.finditer(r"\[(-?[\d.]+), (-?[\d.]+), (-?[\d.]+)\]", blk)])
        seg = np.linalg.norm(np.diff(p, axis=0), axis=1)
        total += seg.sum()
        mom += (seg * 0.5 * (p[1:, 2] + p[:-1, 2])).sum()
    return total / 1000.0, mom / total


# Iris reach aft of its pocket.  F0: 40 mm flaps (as published).  F1 (S5): hinge 15 + 46.6 mm
# flaps x cos(9.93 deg closed) = 60.9 mm.
NOZ_REACH = 15.0 + 46.6 * 0.98502 if F1 else 221.3 - 166.25
# F1 (S5) row stations: flap mass centre 15 + 46.6 / 2 (F0 31.95, 40 mm flaps); F1-B drive
# between the CM07 shaft (Z 136.9) and the bellcrank pivot (Z 150.6), nozzle_servo_f1b_params.scad.
FLAP_DZ = 15.0 + 46.6 / 2 if F1 else 31.95
DRIVE_Z = 0.5 * (136.91 + 150.60) if F1 else 0.5 * (NOZ_Z - 43.86 + NOZ_Z - 8.86)
CART_STL = "airframe/stls/nacelles/edf_motor_mount_64mm_stage2_stbd_print.stl"  # --cartridge-stl
NOZ_DIR = None   # --nozzle-dir: rendered iris parts (nz_<L>_<part>.stl) instead of the published


def mid(span: tuple[float, float]) -> float:
    """Midpoint of a station span."""
    return 0.5 * (span[0] + span[1])


def scaled_sleeve(rel: str, z0_50: float, l_50: float,
                  span64: tuple[float, float]) -> tuple[float, float, str]:
    """Scale a measured 50 mm sleeve: mass x K (radius) x length ratio.

    A thin-walled sleeve's volume goes with radius x length; its CG is placed
    at the same FRACTION of its length it measured at in 50 mm form.
    """
    mass50, cg50 = base.measure(rel, ("local", z0_50))
    l64 = span64[1] - span64[0]
    frac = (cg50 - z0_50) / l_50
    note = (f"SCALED est.: {mass50:.1f} g x {K:.2f} x {l64:.1f}/{l_50:.1f} "
            f"from {rel}; stator-as-mount sleeve not yet drawn (NAC-64-GEOM-01)")
    return mass50 * K * l64 / l_50, span64[0] + frac * l64, note


# Items ON the tilt axis for the 64 mm joint (CG at PIVOT_Z by construction).
# 2 x 6704-ZZ (9.8 g) -> 2 x 6804-ZZ, 18 g each [REF-BRG-002]; the trunnion is
# nacelle_trunnion_64mm.stl measured (9.1 g at RHO_PRINT, 2026-10-03).
ON_AXIS_64 = [
    # Re-measured 2026-12-12 from the published 0.100 in wall trunnion (SAE skin conversion).
    ("Trunnion 64 mm (printed, measured)",
     base.trimesh.load_mesh(base.REPO / "airframe/stls/nacelles/nacelle_trunnion_64mm_stbd.stl",
                            force="mesh").volume * base.RHO_PRINT,
     "published nacelle_trunnion_64mm_stbd.stl x PA CF density (0.100 in wall, 2026-12-12)"),
    ("2 x 6804-ZZ trunnion bearing", 2 * 18.0, "JTEKT 6804-ZZ [REF-BRG-002]"),
    # I-A + R-E (owner 2026-12-14): the printed outer-race retaining ring, on the tilt axis.
    ("Trunnion retaining ring (printed, measured)",
     base.trimesh.load_mesh(
         base.REPO / "airframe/stls/nacelles/nacelle_trunnion_retainer_64mm_stbd.stl",
         force="mesh").volume * base.RHO_PRINT,
     "published nacelle_trunnion_retainer_64mm_stbd.stl x PA CF density"),
    *[r for r in base.ON_AXIS if not r[0].startswith(("Trunnion", "2 x 6704", "3 x M3"))],
    # I-C (owner 2026-12-14): the flange joint is 3 x #2-56 brass SHCS + inserts.  ESTIMATE from
    # the BOM rows SCREW-440-BRASS-TRUN (0.25 g) and INSERT-440-BRASS-TRUN (0.2 g); weigh them.
    ("3 x #2-56 brass screw + inserts", 3 * (0.25 + 0.2),
     "ESTIMATE: BOM SCREW-440-BRASS-TRUN + INSERT-440-BRASS-TRUN, I-C 2026-12-14"),
]


# Flight-article motor, owner 2026-10-28: QF2822-2300KV, 140 g [REF-EDF-003 2nd sheet].
MOTOR_G = 140.0


def nozzle_masses() -> dict[str, float]:
    """Per-nacelle nozzle part masses, g, measured from the published 64 mm STLs."""
    if NOZ_DIR is not None:
        lay = "F1" if F1 else "F0"
        return {k: float(base.trimesh.load_mesh(NOZ_DIR / f"nz_{lay}_{k}.stl", force="mesh").volume
                         * base.RHO_PRINT) for k in ("throat", "ring", "flap", "flap_seal")}
    d = base.REPO / "airframe/stls/nacelles/nozzles"
    names = {"throat": "nacelle_nozzle_throat_64mm_stbd_print.stl",
             "ring": "nacelle_nozzle_ring_64mm_stbd_print.stl",
             "flap": "nacelle_nozzle_flap_64mm_print.stl",
             "flap_seal": "nacelle_nozzle_flap_seal_64mm_print.stl"}
    return {k: float(base.trimesh.load_mesh(d / v, force="mesh").volume * base.RHO_PRINT)
            for k, v in names.items()}


NAC_FOAM_G = 3.95      # g per pod, poured foam (owner 2026-12-19 skin rule, option A)
NAC_FOAM_Z = 58.4      # mm, axial CG of that foam from the intake face (RENDER_FOAM_CORE render)
RHO_C510 = 8.86e-3   # g/mm3, C51000 phosphor bronze [REF-MAT-018]


def wear_plate_g() -> float:
    """Brief N1 bronze cam-slot wear plate, g, from the published STL."""
    p = base.REPO / "airframe/stls/nacelles/nozzles/nacelle_nozzle_wear_plate_64mm_stbd.stl"
    if NOZ_DIR is not None:   # pivot iteration: same render set as the other nozzle parts
        p = NOZ_DIR / f"nz_{'F1' if F1 else 'F0'}_wear_plate.stl"
    return float(base.trimesh.load_mesh(p, force="mesh").volume * RHO_C510)


def printed_by_ref() -> dict[str, float]:
    """Unit mass in g of every 64 mm nacelle printed part that has a mesh, keyed by BOM ref.

    Priced from the published STLs at the SLS datasheet density.  The BOM
    (current-specification/bom_revU.*) must equal these; tools/check_bom_mesh_sync.py gates it.
    The ESC bay cover is the mean of the eight published G1 covers (four per nacelle).
    """
    n = base.REPO / "airframe/stls/nacelles"

    def g(rel: str) -> float:
        return float(base.trimesh.load_mesh(n / rel, force="mesh").volume * base.RHO_PRINT)

    noz = nozzle_masses()
    return {
        "PRINT-NAC64-POD": 0.5 * (g("nacelle_port_64mm.stl") + g("nacelle_stbd_64mm.stl")),
        "PRINT-NAC64-CARTRIDGE": 0.5 * (
            g("edf_motor_mount_64mm_stage2_port_print.stl")
            + g("edf_motor_mount_64mm_stage2_stbd_print.stl")
        ),
        "PRINT-NAC64-TRUNNION": 0.5 * (g("nacelle_trunnion_64mm_port.stl")
                                       + g("nacelle_trunnion_64mm_stbd.stl")),
        "PRINT-NAC64-TRUN-RETAINER": 0.5 * (g("nacelle_trunnion_retainer_64mm_port.stl")
                                            + g("nacelle_trunnion_retainer_64mm_stbd.stl")),
        "PRINT-NOZ64-THROAT": noz["throat"],
        "PRINT-NOZ64-RING": noz["ring"],
        "PRINT-NOZ64-FLAP": noz["flap"],
        "PRINT-NOZ64-FLAP-SEAL": noz["flap_seal"],
        "PRINT-NOZ64-BELLCRANK": 0.5 * (g("servo/nacelle_nozzle_servo_bellcrank_64mm_port.stl")
                                        + g("servo/nacelle_nozzle_servo_bellcrank_64mm_stbd.stl")),
        "PRINT-NOZ64-SERVO-COVER": 0.5 * (
            g("servo/nacelle_nozzle_servo_cover_64mm_port_print.stl")
            + g("servo/nacelle_nozzle_servo_cover_64mm_stbd_print.stl")
        ),
        "PRINT-NAC64-DISC-COVER": 0.5 * (g("nacelle_disc_cover_64mm_port_print.stl")
                                         + g("nacelle_disc_cover_64mm_stbd_print.stl")),
        "PRINT-NAC64-ESC-COVER": 0.125 * sum(
            g(f"esc/nacelle_esc_cover_64mm_{s}_{b}_print.stl")
            for s in ("port", "stbd")
            for b in ("a_power", "a_logic", "b_power", "b_logic")
        ),
    }


def rows_64(pod_stl: Path) -> list[tuple[str, float, float, str]]:
    """Every off-axis row of the 64 mm rotating assembly."""
    noz = nozzle_masses()
    mesh = base.trimesh.load_mesh(pod_stl, force="mesh")
    pod = (float(mesh.volume * base.RHO_PRINT), float(mesh.center_mass[2]))
    # NAC-64-GEOM-01 drawn 2026-10-03 (edf_motor_mount_64mm.scad): MEASURE
    # the cartridges (cartridge-local z from 0, placed at their forward face).
    # Stage 1 is INTEGRAL with the pod (owner 2026-10-03), so its plate and
    # vanes are already inside the measured pod shell row above.
    af_m, af_cg = base.measure(str(CART_STL), ("local", AFT_SLV[0]))
    aft = (af_m, af_cg, "MEASURED edf_motor_mount_64mm.scad STAGE=2")
    harness_50 = {r[0]: r for r in base.HARNESS}
    phase = harness_50["6 x 16 AWG EDF phase leads"]
    return [
        ("Pod shell, 64 mm (MEASURED)", pod[0], pod[1], str(pod_stl)),
        ("Pod pour foam, 2 lbm/ft3 (NAC-64-FDM-SKIN)", NAC_FOAM_G, NAC_FOAM_Z,
         ("MEASURED 2026-12-19: RENDER_FOAM_CORE=true render of nacelle_pod_64mm_tandem.scad, "
          "123.2 cm3 x 32.04e-6 g/mm3 (BOM FOAM-PU-2LB, 2 lbm/ft3); stbd 3.948 g, port 3.943 g")),
        ("Stage-2 cartridge (sleeve + stator + plate)", aft[0], aft[1], aft[2]),
        ("QF2822-2300KV motor 1", MOTOR_G, mid(MOTOR1),
         "SHEET 140 g (2300KV sheet) [REF-EDF-003]; CG at body midpoint, ASSUMED uniform"),
        ("QF2822-2300KV motor 2", MOTOR_G, mid(MOTOR2),
         "SHEET 140 g (2300KV sheet) [REF-EDF-003]; CG at body midpoint, ASSUMED uniform"),
        ("Rotor 1 (12-blade + spinner)", 20.0, mid(ROTOR1),
         "ASSUMED 20 g +/-10 g — QX publishes no rotor mass; WEIGH (FIT-02)"),
        ("Rotor 2 (12-blade + spinner)", 20.0, mid(ROTOR2),
         "ASSUMED 20 g +/-10 g — QX publishes no rotor mass; WEIGH (FIT-02)"),
        ("ESC A (70 A, fwd motor, G1 bays az 210/268)", 47.6, 110.3,
         ("ESTIMATE: G1 layout (S4.1, ESC_BAYS; tools/esc_f1_pivot_iter.py G1_ESC_G/G1_ESC_Z); "
          "was 52.7 g at Z 125.4 before G1 (corrected S4.5 2026-11-28)")),
        ("ESC B (70 A, aft motor, G1 bays az 78/136)", 47.6, 125.0,
         ("ESTIMATE: G1 layout (S4.1, ESC_BAYS; tools/esc_f1_pivot_iter.py G1_ESC_G/G1_ESC_Z); "
          "was 52.7 g at Z 136.4 before G1")),
        ("4 x ESC access cover", 4 * printed_by_ref()["PRINT-NAC64-ESC-COVER"],
         0.5 * (110.3 + 125.0),
         ("MEASURED per cover (mean of the eight published G1 covers); x 4 per nacelle for "
          "the 70 A two-bays-per-ESC layout (esc70_design.json)")),
        ("Nozzle throat + housing", noz["throat"], NOZ_Z + 8.55,
         "MEASURED nacelle_nozzle_throat_64mm_stbd_print.stl (Rev U); station from the iris frame"),
        ("Unison ring", noz["ring"], NOZ_Z + 3.65,
         "MEASURED nacelle_nozzle_ring_64mm_stbd_print.stl (Rev U)"),
        # Brief N option N1 (owner 2026-12-13): bronze cam-slot wear plate on the ring's cam face
        # (Z 6.41..8.0 in the ring frame, centroid ~7.2), plus 3 x #0-80 SHCS and 2 dowels
        # (ESTIMATE).
        ("Cam-slot wear plate, C510 bronze (Brief N1)", wear_plate_g(), NOZ_Z + 7.2,
         "MEASURED nacelle_nozzle_wear_plate_64mm_stbd.stl x C510 8.86 g/cm3 [REF-MAT-018]"),
        ("3 x #0-80 SHCS + 2 x 1/16 in dowel (wear plate)", 3 * 0.1 + 2 * 0.1, NOZ_Z + 4.0,
         "ESTIMATE: steel, not weighed"),
        ("8 x nozzle flap (46.6 mm)" if F1 else "8 x nozzle flap (40 mm)",
         4 * noz["flap"] + 4 * noz["flap_seal"], NOZ_Z + FLAP_DZ,
         "MEASURED 4 x nacelle_nozzle_flap_64mm_print.stl "
         "+ 4 x ..._flap_seal_64mm_print.stl (Rev U)"),
        ("Nozzle servo drive (KST CM07 + bellcrank)", 7.0 + 1.0 + 1.0 + 1.5,
         DRIVE_Z,
         ("KST CM07 7 g [REF-ACT-006] + link 1 + spring 1 + bellcrank/pins 1.5 g "
          "(ASSUMED); station midway servo shaft (Z_NOZ - 43.86) .. bellcrank "
          "(Z_NOZ - 8.86), nozzle_servo_linkage_64.py")),
        ("4 x 10 AWG feed",
         4 * (0.060 + (PIVOT_Z_SET - DISC_BAY_Z - 29.5) / 1000.0) * 40.0,
         0.5 * (PIVOT_Z_SET + DISC_BAY_Z),
         ("SCALED est.: 50 mm row (4 x 0.060 m x 40 g/m, 29.5 mm route) "
          "lengthened by the trunnion-to-bay run; CG midway")),
        ("4 x 10 AWG ETFE jumper, GS22759-34-10 (Brief Q6)",
         jumpers()[0] * ETFE_10AWG_G_PER_M, jumpers()[1],
         ("MEASURED centreline length etfe_jumpers_64mm_path.scad x 48.2 g/m (Glenair "
          "GS22759-34); no service slack; CG length-weighted")),
        ("4 x #6 ring lug, Molex 19069-0023 (jumpers)", 4 * 2.1, DISC_BAY_Z - 9.4,
         ("ESTIMATE: copper tongue 0.741 x 0.282 x 0.039 in + barrel 0.22 OD x 0.13 ID x "
          "0.28 in (ASSUMED) at 8.9 g/cm3, 2.1 g each; lug straight forward of the stud; "
          "weigh the purchased parts")),
        ("4 x #6 ring lug, Molex 19069-0023 (OD-17 feeds)", 4 * 2.1, DISC_BAY_Z + 9.4,
         ("ESTIMATE: as the jumper lug, 2.1 g each; one per stud under the jumper lug, body aft "
          "of the stud (owner 2026-12-27); weigh the purchased parts")),
        ("Disconnect-pocket cover + 2 x #2-56 screw and insert",
         printed_by_ref()["PRINT-NAC64-DISC-COVER"] + 2 * (0.47 + 0.2), DISC_COVER_Z,
         ("MEASURED nacelle_disc_cover_64mm_*_print.stl (tools/nacelle64_disc_cover.py, owner "
          "2026-12-27); screws and inserts as the NSV cover rows (0.47 + 0.2 g)")),
        ("4 x #6-32 brass stud + nut + insert (disconnect bay)", 4 * 1.2 * (3.505 / 3.0) ** 2,
         DISC_BAY_Z,
         ("ESTIMATE: BOM STUD-M3-BRASS 1.2 g x (3.505/3.0)^2 for the #6-32 SAE fit "
          "(2026-12-12), 4 per nacelle, at the bay (NAC-64-ASM-03); weigh the purchased parts")),
        ("6 x 14 AWG phase leads", phase[1] * 2.08 / 1.31,
         0.5 * (ESC_BAY_CG + 0.5 * (mid(MOTOR1) + mid(MOTOR2))),
         ("SCALED est.: 16 AWG row x copper-area ratio 14/16 AWG for 57 A "
         "candidate current (U10 sizes the conductor)")),
        (*base.HARNESS[2][:3], "unchanged"),
        (*base.HARNESS[3][:3], "unchanged"),
    ]


def roll_up(pod_stl: Path) -> dict:
    """Total mass and CG; on-axis items cannot move the CG (fixed point)."""
    rows = rows_64(pod_stl)
    off_m = sum(r[1] for r in rows)
    cg = sum(r[1] * r[2] for r in rows) / off_m
    on_m = sum(m for _, m, _ in ON_AXIS_64)
    total = off_m + on_m
    assert abs((cg * off_m + cg * on_m) / total - cg) < 1e-9
    arm = NOZ_Z + NOZ_REACH - cg
    tip = base.WING_SPAR_HULL_Z - arm
    return {"rows": rows, "total_g": total, "cg_z": cg,
            "pivot_z": round(cg, 1), "arm": arm, "tip_hull_z": tip,
            "clear_3in": tip - base.GROUND_PLANES[base.GEAR_3IN]}


def _az_xy(az_list: list[tuple[float, float]], r: float) -> tuple[float, float]:
    """Mean (x, y) of points at radius r, weighted: [(azimuth deg, weight), ...]."""
    import math
    w = sum(a[1] for a in az_list)
    return (sum(a[1] * r * math.cos(math.radians(a[0])) for a in az_list) / w,
            sum(a[1] * r * math.sin(math.radians(a[0])) for a in az_list) / w)


def lateral(pod_stl: Path, total_g: float) -> dict:
    """Cross-axis CG (WBS NAC-64-NOZ-ROOT-ESC 'lateral CG check', S5 2026-12-06).

    Nacelle-local frame of the render (stbd, PYLON_SIDE +1): tilt axis along X, so the CG's Y
    offset is the lever arm of the gravity moment on the tilt drive (largest when the offset is
    horizontal); the X offset only moves load between the two trunnion bearings.  MEASURED: pod and
    cartridge (mesh centroids).  ESTIMATE: ESC boards and covers at their bays' azimuths (G1 table,
    weighted by bay length) at r 33.5 / 43; the F1-B drive at its shaft and pivot (az 281.8 /
    270.1, r 40.2 / 39.3).  MEASURED path: the four Q6 ETFE jumpers (2026-12-27; 31 g, off-axis
    round the forward ring) and their lugs on the stud line.  On-axis rows (motors, rotors, nozzle,
    cans) contribute nothing; the other harness rows are left out (ESTIMATE, a few grams near the
    trunnion)."""
    mesh = base.trimesh.load_mesh(pod_stl, force="mesh")
    cart = base.trimesh.load_mesh(base.REPO / str(CART_STL), force="mesh")
    pod_m = float(mesh.volume * base.RHO_PRINT)
    cart_m = float(cart.volume * base.RHO_PRINT)
    esc_a = _az_xy([(210.0, 157.4 - 111.1), (268.0, 105.4 - 67.4)], 33.5)
    esc_b = _az_xy([(78.0, 133.7 - 73.4), (136.0, 157.4 - 135.4)], 33.5)
    cov_a = _az_xy([(210.0, 157.4 - 111.1), (268.0, 105.4 - 67.4)], 43.0)
    cov_b = _az_xy([(78.0, 133.7 - 73.4), (136.0, 157.4 - 135.4)], 43.0)
    drv = _az_xy([(281.8, 1.0), (270.1, 1.0)], 39.75)
    cov_g = 2 * printed_by_ref()["PRINT-NAC64-ESC-COVER"]
    rows = [(pod_m, *mesh.center_mass[:2]), (cart_m, *cart.center_mass[:2]),
            (47.6, *esc_a), (47.6, *esc_b), (cov_g, *cov_a), (cov_g, *cov_b), (10.5, *drv),
            *jumper_lateral_rows()]
    mx = sum(r[0] * r[1] for r in rows) / total_g
    my = sum(r[0] * r[2] for r in rows) / total_g
    moment = total_g / 1000.0 * 9.80665 * abs(my) / 1000.0   # N.m, CG offset horizontal
    return {"cg_x_mm": mx, "cg_y_mm": my, "tilt_moment_Nm": moment}


def main(argv: list[str] | None = None) -> int:
    """Print the roll-up, imperial-primary, and return the gate code."""
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    ap.add_argument("--pod-stl", type=Path, required=True)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--cartridge-stl", type=Path,
                    help="rendered stage-2 cartridge (print frame), e.g. an F1 render")
    ap.add_argument("--nozzle-dir", type=Path,
                    help="rendered iris parts nz_<F0|F1>_<throat|ring|flap|flap_seal>.stl")
    args = ap.parse_args(argv)
    global NOZ_DIR, CART_STL
    NOZ_DIR = args.nozzle_dir
    if args.cartridge_stl:
        CART_STL = args.cartridge_stl
    res = roll_up(args.pod_stl)
    if args.json:
        print(json.dumps({k: v for k, v in res.items() if k != "rows"},
                         indent=4))
        return 0 if res["clear_3in"] > 0 else 2
    print("Serenity 64 mm nacelle — rotating-assembly mass and CG")
    print(f"{'Item':<34}{'lbm':>7}{'(g)':>8}{'CG in':>7}{'(mm)':>8}")
    for label, m, z, _ in res["rows"]:
        print(f"{label:<34}{m * LBM_PER_G:7.3f}{m:8.1f}{z / 25.4:7.2f}"
              f"{z:8.1f}")
    for label, m, _ in ON_AXIS_64:
        print(f"{label + ' (on axis)':<34}{m * LBM_PER_G:7.3f}{m:8.1f}"
              f"{res['cg_z'] / 25.4:7.2f}{res['cg_z']:8.1f}")
    t = res["total_g"]
    print(f"{'TOTAL':<34}{t * LBM_PER_G:7.3f}{t:8.1f}"
          f"{res['cg_z'] / 25.4:7.2f}{res['cg_z']:8.1f}")
    print(f"\n=> PIVOT_Z = {res['pivot_z'] / 25.4:.2f} in "
          f"({res['pivot_z']:.1f} mm) from the intake face")
    delta = res["cg_z"] - PIVOT_Z_SET
    state = "CONVERGED" if abs(delta) <= 0.25 else "NOT CONVERGED — re-render"
    print(f"Fixed point: wrapper PIVOT_Z {PIVOT_Z_SET:.1f}, measured CG "
          f"{res['cg_z']:.2f}, residual {delta:+.2f} mm -> {state}")
    lat = lateral(args.pod_stl, res["total_g"])
    print(f"Cross-axis CG (stbd frame, tilt axis X): X {lat['cg_x_mm'] / 25.4:+.3f} in "
          f"({lat['cg_x_mm']:+.2f} mm), Y {lat['cg_y_mm'] / 25.4:+.3f} in "
          f"({lat['cg_y_mm']:+.2f} mm); "
          f"gravity moment on the tilt drive up to {lat['tilt_moment_Nm'] * 8.8507:.3f} lbf.in "
          f"({lat['tilt_moment_Nm']:.4f} N.m) -- ESTIMATE")
    print(f"Hover: arm {res['arm']:.1f} mm, nozzle tip at hull Z "
          f"{res['tip_hull_z']:+.1f} mm; clearance 3.0 in gear "
          f"{res['clear_3in'] / 25.4:+.2f} in ({res['clear_3in']:+.1f} mm)")
    return 0 if res["clear_3in"] > 0 else 2


if __name__ == "__main__":
    sys.exit(main())
