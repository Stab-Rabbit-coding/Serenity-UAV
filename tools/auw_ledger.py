#!/usr/bin/env python3
"""Serenity UAV -- bottom-up all-up-weight, CG, pitch inertia and hover T/W.

This is the single mass ledger the first-flight plan asks for (plan
2026-09-15-001 unit A0; root WBS MA-1 / MA-7).  Every installed item is one
row with a mass, a hull-frame station and the source of both:

* PRINTED parts are MEASURED: STL volume x the datasheet solid density of the
  part's material: FDM PA12-CF 1.08 g/cc (tools/fdm_materials.py, REF-MAT-019,
  ISO 1183; OD-27, density fix 2026-12-26), PA11 1.03 g/cc at the gear foot
  (REF-MAT-016).  Rev U priced them at SLS DuraForm PA CF 1.11 g/cc; before Rev U
  at the FDM CF-PETG bulk density 1.05 g/cc.  The tail-EDF envelope ESTIMATE rows
  (rear_cone_layout_fit) still carry the PA CF figure until their meshes exist.
  Hull-frame (baked/generated) STLs give their own CG and inertia tensor;
  part-local STLs give mass only and take an ESTIMATED station.
* The two NACELLE rotating assemblies come from tools/nacelle_mass_cg_64.py
  (the 64 mm pod is the adopted nacelle), placed at the hull-frame tilt pivot
  that airframe/FreeCAD-scripts/serenity_assembly.py uses (pivot = nacelle CG
  by construction), with the tilt-axis inertia of
  docs/NACELLE_64MM_VERIFICATION.md SS5b.
* Every other row is a BOM row of current-specification/bom_revU.csv with its
  installed quantity and a station read from the layout tools
  (tools/cargo_layout_fit.py, tools/middle_layout_fit.py) where one exists.

The BOM mass column cannot be summed: it mixes installed parts, superseded
rows still at Qty > 0, kit/stock masses and tooling.  So every airborne BOM
row with Qty > 0 must appear exactly once below -- INSTALLED, NACELLE (counted
inside the nacelle roll-up) or EXCLUDED with its reason -- and the run FAILS
(exit 2) on any unclassified row.  That is the MA-7 "Installed" flag, kept
here beside the stations that need it rather than as a BOM column.

Rows with no BOM line at all (coverage gaps found while building this) are
listed as GAP rows with a stated estimate, and reported as their own subtotal.

Outputs: a table, three configurations (hover / cargo mission / heaviest),
CG, pitch radius of gyration about the CG, and hover T/W against the owner
thrust of 2370 gf per fan (QF2822-2300KV) [REF-EDF-003].  --write stores the
result in current-specification/auw_ledger.json, which
tools/landing_gear_r6_sizing.py reads; --check fails if that file is stale.

Method: rigid-body mass properties -- parallel-axis theorem for the pitch
moment of inertia [REF-NCEES-009, "Dynamics", mass moment of inertia].

Run: /usr/bin/python3 tools/auw_ledger.py [--write | --check]

Author  : Steve Griffing, PE(CSE), CISSP-ISSEP, CEH (GitHub Stab-Rabbit-coding)
AI note : Written by Claude (Claude Opus 5.5, Anthropic) under the author's
          direction, 2026-10-19, per AGENTS.md AI attribution.
License : MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import os
import sys
import tarfile
from pathlib import Path
from typing import Any

import numpy as np
import trimesh

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(HERE))
import cargo_layout_fit as clf  # noqa: E402  (sibling tool, path set above)
import sls_materials as sls  # noqa: E402  datasheet densities (single source)
import fdm_materials as fdm  # noqa: E402  FDM PA12-CF (REF-MAT-019)
import middle_layout_fit as mlf  # noqa: E402
import head_layout_fit as hlf  # noqa: E402  Bay A nodes, nose Observer, battery cell
import twin_head_pack_fit as twin  # noqa: E402  twin pack tray station
import nacelle_mass_cg_64 as nac64  # noqa: E402

BOM = REPO / "current-specification" / "bom_revU.csv"
OUT_JSON = REPO / "current-specification" / "auw_ledger.json"
STL = REPO / "airframe" / "stls"

# Printed parts are FDM PA12-CF (OD-26/OD-27, owner 2026-12-19; SUNLU TDS SL-TE-WI-108,
# REF-MAT-019, 1.08 g/cc, tools/fdm_materials.py).  Until 2026-12-26 this ledger still priced
# them at the SLS DuraForm PA CF density, 1.11 g/cc (owner 2026-12-26: apply the density fix).
# The landing-gear foot keeps its PA11 impact-part assignment (owner 2026-10-31) until its own
# FDM material is chosen.  1.08 is the solid-resin density, so FDM masses here are upper bounds.
SLS_PA11_STEMS = {"lg_r6_common_foot"}


def sls_material(stem: str) -> dict:
    """Printed material for an STL (by file stem): PA11 at the impact parts, else PA12-CF."""
    return sls.PA11 if stem in SLS_PA11_STEMS else fdm.PA12_CF


LBM_PER_G = 1.0 / 453.592
X_CL = clf.X_CL

# Hull-frame tilt pivot, serenity_assembly.py nacelle_pivot_hull() for the
# 64 mm pod (local (0, 0, PIVOT_Z 109.7) through R_BAKE/T_BAKE): port
# (60.54, 21.0, 66.851), stbd (-399.02, 21.0, 66.851).  Y/Z equal the wing spar
# (merge_cargo_interior.py WING_SPAR_Y 21.00, cargo_bulkhead_context SPAR_Z).
import bake_hull_frame as bhf  # noqa: E402  pivot X from the bake table
import hull_datums as hd  # noqa: E402  aircraft datum R2 (2026-10-19)
PIVOT = {s: (bhf.COMPONENTS[f"Nacelle64_{s.capitalize()}"][1][0], hd.SPAR_Y, hd.SPAR_Z)
         for s in ("port", "stbd")}
# Nacelle tilt-axis inertia about its own CG (= pivot), 64 mm, adopted:
# docs/NACELLE_64MM_VERIFICATION.md SS5b (tools/nacelle_tilt_dynamics.py).
I_NACELLE_KGM2 = 2.74e-3

# Thrust per fan, owner 2026-10-28: the flight article is the QF2822-2300KV,
# 2370 gf at 24 V, 100 % throttle, 57.0 A (QX 2300KV manual sheet, recommended
# ESC 80 A) [REF-EDF-003, second sheet].  Was 2135 gf (2400KV at 22.2 V).
THRUST_PER_FAN_GF = 2370.0
# Tandem factor: thrust of two fans in series over the sum of their rated static thrusts.  COMPUTED
# by OpenFOAM and fan matching at the open hover nozzle (tools/nacelle_tandem_thrust_cfd.py,
# docs/NACELLE_TANDEM_THRUST_CFD.md; range 0.64-0.69); owner 2026-12-27: the ledger states what is
# generated.  Was 0.9 ASSUMED (owner 2026-12-14).  A thrust stand has yet to confirm it.
TANDEM_FACTOR = 0.66
N_FANS = 4
PAYLOAD_G = 226.8         # 8.0 oz mission payload, README.md "Payload capacity"
T_W_FLOOR = 1.2           # WA-R18 hover floor; owner D4 still to confirm one number

SPOOL_Z = clf.SPOOL_Z0 + 10.0

# Node stations (hull frame, centre of each node envelope).
# Bay A (2026-11-15, WBS BAYA-FWD-08): the station is read from the published head
# layout, the mean of the CN1 and FC1 node envelopes.  It was a typed estimate at Y 45.7
# from before the Bay A forward layout, 58 mm forward of where the nodes sit.
_HEAD = hlf.layout()[0]
_BAY_A = [_HEAD[k]["solid"].centroid for k in sorted(_HEAD) if k.startswith("Bay A node")]
if len(_BAY_A) != 2:
    raise RuntimeError(f"expected the CN1 and FC1 Bay A node envelopes, found {len(_BAY_A)}")
_BAY_A_M = np.mean(_BAY_A, axis=0)
_BAY_A_C = (float(_BAY_A_M[0]), float(_BAY_A_M[1]), float(_BAY_A_M[2]))
_OBS_M = hlf.observer_board().centroid
_OBS_NOSE_C = (float(_OBS_M[0]), float(_OBS_M[1]), float(_OBS_M[2]))
PITOT_TIP_C = hlf.PITOT_TUBE_A


# Wing gateway pocket center (wings_s1223_revo.scad GW_X, GW_Y, GW_Z), moved to the hull frame
# with the wing's root face at 88.85 mm outboard, leading edge at Y 311.4, chord line at Z 138.
WING_GW_X = 88.85 + 36.15
WING_GW_YZ = (311.4 + 44.75, 138.0 + 11.1)
WING_GW_SRC = "wings_s1223_revo.scad WING_GW_POCKET center"


def _pod_station(name: str) -> tuple[tuple[float, float, float], str]:
    """Centroid of a published nose-bay keep-out envelope (head_layout_fit.layout())."""
    c = _HEAD[name]["solid"].centroid
    return (float(c[0]), float(c[1]), float(c[2])), f"head_layout_fit '{name}' envelope centroid"


NODE_ST = {
    "A": (_BAY_A_C, "head_layout_fit Bay A node CN1 + FC1 envelopes (mean centroid)"),
    "inara": ((X_CL, 0.5 * (clf.NF_Y0 + clf.NF_Y1), 0.5 * (clf.NF_Z0 + clf.NF_Z1)),
              "cargo_layout_fit NF_* (Inara, merged NoNFO board in the chin)"),
    # 2026-12-28 (NODE-STATION-LEDGER): was the retired seat, cargo_layout_fit N_AFT_*, Y 416.2
    "aft": ((X_CL, 401.5, 192.0), "cargo_bay_mounts_check.BOARDS center, both sides (River)"),
    "simon": ((mlf.SIMON_XC, 0.5 * (mlf.SIMON_Y0 + mlf.SIMON_Y1), mlf.SIMON_ZC),
              "middle_layout_fit SIMON_* (stern stack)"),
}
# 2026-12-27: the box is two modules in the cargo duct (TEDF-06), no longer at the middle station.
# Board mass split by envelope volume, 77 % power and 23 % logic (ASSUMED); fuses, shunts, cover
# and hardware ride with the power module.
FE_POWER_ST = ((0.5, 346.5, 185.5), "cargo_duct_layout_fit Flight Engineer power module")
FE_ST = ((0.4, 358.4, 188.6), "cargo_duct_layout_fit Flight Engineer modules, 77/23 by volume")
BATT_ST = ((clf.BATT_XC, clf.BATT_Y0 + clf.BATT_L / 2,
            0.5 * (clf.BATT_Z0 + clf.BATT_Z1)), "cargo_layout_fit BATT_*")
# H1-B (owner 2026-12-19): winch on the belly panel, fairlead under the tilt pivot.  Drum axis
# 30 mm over the panel, whose outside is the canonical belly (hull_datums.WINCH_AXLE_Z).
# Payload stowed in the hook recess under the fairlead, 1.5 in below the belly (ESTIMATE).
# The servo, the solenoid and the two pedestals sit off the axle: centers from
# winch_packaging_fit.ELEMENTS_SPEC and the pedestal mesh centroids (2026-12-26).  Sides put right
# 2027-01-02: servo and its foot to PORT, solenoid and hook pocket to starboard, as drawn.
WINCH_SERVO_ST = ((X_CL + 43.2, 362.3, hd.WINCH_AXLE_Z),
                  "generate_cargo_mounts STS3032 body center")
WINCH_SOL_ST = ((X_CL - 18.0, 391.2, hd.WINCH_AXLE_Z - 3.9),
                "generate_cargo_mounts solenoid body center")
WINCH_ENC_ST = ((X_CL + 5.9, 360.5, hd.WINCH_AXLE_Z - 16.0),
                "generate_cargo_mounts encoder board center")
WINCH_PED_PORT = (X_CL + 20.6, 359.9, hd.WINCH_AXLE_Z - 13.0)
WINCH_PED_STBD = (X_CL - 19.0, 372.9, hd.WINCH_AXLE_Z - 13.9)
WINCH_ST = ((X_CL, 356.5, hd.WINCH_AXLE_Z), "cargo_duct_layout_fit winch on the belly panel (H1-B)")
FAIRLEAD_ST = ((X_CL, hd.SPAR_Y, hd.PANEL_IN_Z + 6.5),
               "fairlead on the belly panel under the tilt pivot, centreline (owner 2026-12-20)")
HOOK_ST = ((X_CL, hd.SPAR_Y, hd.BELLY_Z - 17.0),
           "ESTIMATE: hook stowed in the fairlead socket (tools/cargo_hook_fit.py)")
PAYLOAD_ST = ((X_CL, hd.SPAR_Y, hd.BELLY_Z - 38.1),
              "ESTIMATE: stowed under the fairlead at the tilt pivot (H1-B, KD7)")
TILT_ST = {"port": ((45.85, 353.3, 181.0), "tilt bracket centroid (placed STL)"),
           "stbd": ((-45.15, 353.3, 181.0), "tilt bracket centroid (placed STL)")}  # R2
SHAFT_ST = ((X_CL, clf.SHAFT_Y, clf.SHAFT_Z), "cargo_layout_fit SHAFT_Y/Z")
# Per-part tilt-drive stations from the cargo_layout_fit solids (2026-10-28):
# the 20D motor body points FORWARD from its face plate (centre ~2 mm ahead of
# the spar), not at the worm where TILT_ST lumped it (29 mm aft).  Port X
# shown; stbd mirrors.  Parts not listed here keep TILT_ST.
_MOT_Y = clf.MOTOR_FACE_Y - clf.MOTOR_L / 2
_SOL_Y = clf.BRAKE_SOL_Y0 + clf.BRAKE_SOL_L / 2
_TCB = (clf.BOARD_X0 + clf.BOARD_T / 2, clf.BOARD_Y0 + clf.BOARD_L / 2,
        clf.BOARD_Z0 + clf.BOARD_W / 2)
TILT_PART_ST = {
    "GM-TILT-20D": ((clf.WORM_X, _MOT_Y, clf.WORM_Z), "cargo_layout_fit motor solid centre"),
    "SOL-TILT-BRAKE": ((clf.BRAKE_SOL_X, _SOL_Y, clf.WORM_Z),
                       "cargo_layout_fit brake solenoid solid centre"),
    "OSESC-TILT-TC": (_TCB, "cargo_layout_fit tilt controller board centre"),
}
SPAR_ST = ((X_CL, hd.SPAR_Y, hd.SPAR_Z), "wing spar station, both sides (sym)")
HATCH_ST = ((X_CL, 115.0, 250.0), "Bay A hatch frame, 6 screw bosses (gen_bay_a_fwd_mounts.py)")
DOOR_ST = ((X_CL, (hd.CARGO_BAY_Y_FWD + hd.CARGO_BAY_Y_AFT) / 2, 88.0),
           "clamshell door aperture (hull_datums.CARGO_BAY_*)")
GW_DOOR_ST = ((X_CL, 305.7, 90.0), "ESTIMATE: fwd belly slab (CARGO_DOOR_GATEWAY_SPEC)")
WIRE_ST = ((X_CL, 395.7, 160.0), "ESTIMATE: battery (Y 13) -> FE (Y 162) -> nacelles")
KEEL_ST = ((X_CL, 345.7, 82.0), "ESTIMATE: keel bar mid-length")
NAV_POST_F = ((X_CL, 155.7, 285.0), "ESTIMATE: fwd 49 MHz post, head dorsal")
NAV_POST_A = ((X_CL, 685.7, 240.0), "ESTIMATE: aft post, rear nozzle top")

# ---------------------------------------------------------------------------
# Printed parts.  (BOM ref, STL, qty, placement)
#   "hull"      the STL is hull-frame -- CG and inertia from the mesh
#   ("st", P)   part-local STL -- mass from the mesh, station P (ESTIMATE)
#   ("mirror",) hull-frame port STL, starboard = mirror about X_CL
# ---------------------------------------------------------------------------
PRINTED = [
    # Rev U: the hull is two SLS parts, forward (head+cargo) and aft (middle+rear). Retired at
    # Qty 0 in bom_revU: PRINT-HEAD-SHELL, PRINT-CARGO-SECT, PRINT-HEAD-CARGO-COLLAR,
    # PRINT-MIDDLE-CANONICAL, PRINT-REAR-NECK-INTAKE, PRINT-MIDDLE-REAR-COLLAR, PRINT-BATT-CRADLE.
    ("PRINT-HEAD-CARGO-ONEPIECE", "fuselage/head_cargo_shell24_2mm_merged.stl", 1, "hull"),
    ("PRINT-MIDDLE-REAR-ONEPIECE", "fuselage/middle_rear_shell24_2mm_merged.stl", 1, "hull"),
    ("PRINT-TWIN-PACK-TRAY", "fuselage/head/twin_pack_tray.stl", 1, "hull"),
    # Roof hatch (Brief H5 X1, owner 2026-12-27).  The hatch itself is NOT listed: it is cut from
    # the published hull's roof, whose mass already carries it.
    ("PRINT-PACK-HATCH-RAILS", "fuselage/head/pack_hatch_rail_stbd.stl", 1, "hull"),
    ("PRINT-PACK-HATCH-RAILS", "fuselage/head/pack_hatch_rail_port.stl", 1, "hull"),
    ("PRINT-PACK-HATCH-RAILS", "fuselage/head/pack_hatch_bar_aft.stl", 1, "hull"),
    # Bay A forward node mounts (tools/gen_bay_a_fwd_mounts.py), published in the hull frame.
    # TEDF-01 (2026-11-17): they were in the head layout gate but not in this ledger.  The hatch
    # cover is NOT listed: it is the roof panel of the published merged hull (section check
    # 2026-11-17: 100 % inside that hull), whose mass already carries it.
    ("PRINT-BAY-A-DRAWER", "fuselage/head/bay_a_cn1_drawer.stl", 1, "hull"),
    ("PRINT-BAY-A-CARRIER", "fuselage/head/bay_a_cn1_carrier.stl", 1, "hull"),
    ("PRINT-BAY-A-SHELF", "fuselage/head/bay_a_fc1_shelf.stl", 1, "hull"),
    ("PRINT-BAY-A-HATCH-FLANGE", "fuselage/head/bay_a_hatch_flange.stl", 1, "hull"),
    ("PRINT-CARGO-MIDDLE-COLLAR", "fuselage/cargo_middle_splice_collar.stl", 1, "hull"),
    ("PRINT-WINGS-S1223", "wings/wing_port_s1223_revo.stl", 1, "hull"),
    ("PRINT-WINGS-S1223", "wings/wing_stbd_s1223_revo.stl", 1, "hull"),
    ("PRINT-WING-ROOT-FLANGE", "fuselage/wing_root_flange_port.stl", 1, "hull"),
    ("PRINT-WING-ROOT-FLANGE", "fuselage/wing_root_flange_stbd.stl", 1, "hull"),
    # WA-R17 split-collar pinch clamp (S6 part 2026-11-28), one per side on the spar at the
    # fuselage wall; classified 2026-12-06 (issue #318 gate).  The pair is symmetric about the
    # centreline, so it sits at the spar station; its exact Y on the spar is still open.
    # PRINT-SPAR-COLLAR retired 2026-12-12 (Brief M option M1): the clamp is integral to the hull
    # socket bosses, so its mass is in the cargo shell mesh; the #4-40 hardware is classified below.
    # Cargo doors, hinge retention, door and release servo brackets, door gateway tray, latch
    # brackets, cranks, horns and PIN-3X10 removed 2026-12-19 (owner, plan 2026-11-15-002 KD5,
    # R12, U14): the doors are fused into the skin; one belly service panel replaces them.
    ("PRINT-CARGO-WINCH-PEDESTAL-PORT", "fuselage/cargo/cargo_winch_pedestal_port.stl", 1,
     ("st", WINCH_PED_PORT, "S7 2026-12-26: mesh centroid at the winch station")),
    ("PRINT-CARGO-WINCH-PEDESTAL-STBD", "fuselage/cargo/cargo_winch_pedestal_stbd.stl", 1,
     ("st", WINCH_PED_STBD, "S7 2026-12-26: mesh centroid at the winch station")),
    ("PRINT-CARGO-WINCH-SPOOL-R2", "fuselage/cargo/cargo_winch_spool_r2.stl", 1,
     ("st", WINCH_ST[0], "S7 2026-12-20: Rev C1 winch part, at the winch station")),
    ("PRINT-CARGO-WINCH-RATCHET-RING", "fuselage/cargo/cargo_winch_ratchet_ring.stl", 1,
     ("st", WINCH_ST[0], "S7 2026-12-26: one-clutch winch part, at the winch station")),
    ("PRINT-CARGO-WINCH-PRESSURE-PLATE", "fuselage/cargo/cargo_winch_pressure_plate.stl", 1,
     ("st", WINCH_ST[0], "S7 2026-12-26: one-clutch winch part, at the winch station")),
    ("PRINT-CARGO-WINCH-CLUTCH-COLLAR", "fuselage/cargo/cargo_winch_clutch_collar.stl", 1,
     ("st", WINCH_ST[0], "S7 2026-12-26: one-clutch winch part, at the winch station")),
    ("PRINT-CARGO-WINCH-PAWL", "fuselage/cargo/cargo_winch_pawl.stl", 1,
     ("st", WINCH_ST[0], "S7 2026-12-20: Rev C1 winch part, at the winch station")),
    ("PRINT-CARGO-WINCH-DOG-COUPLER", "fuselage/cargo/cargo_winch_dog_coupler.stl", 1,
     ("st", WINCH_ST[0], "S7 2026-12-20: Rev C1 winch part, at the winch station")),
    ("PRINT-CARGO-WINCH-FAIRLEAD", "fuselage/cargo/cargo_winch_fairlead.stl", 1,
     ("st", FAIRLEAD_ST[0], "S7 2026-12-20: Rev C1 winch part, at the winch station")),
    # S9 2026-12-27: N2 (starboard) set in place, and the mirrored N4 set at its mirror station
    *[("PRINT-NODE-SADDLE", f"fuselage/cargo/cargo_node_{p}.stl", 1, at)
      for p, x, y, z in (("carrier", 31.6, 402.0, 185.6), ("hanger_fwd", 33.9, 382.5, 208.2),
                         ("hanger_aft", 33.6, 419.0, 204.4))
      for at in ("hull", ("st", (x, y, z), "S9 2026-12-27: mirror of the N2 mesh centroid"))],
    ("PRINT-CARGO-OBSERVER-MOUNT", "fuselage/cargo/cargo_observer_mount.stl", 1, "hull"),
    ("PRINT-ARMING-PLUG", "fuselage/arming_plug_cap.stl", 1, "hull"),
    ("PRINT-ARMING-PLUG", "fuselage/arming_plug_socket.stl", 1, "hull"),
    ("PRINT-TILT-BRACKET", "fuselage/cargo/tilt_actuator_bracket_port.stl", 1, "hull"),
    ("PRINT-TILT-BRACKET", "fuselage/cargo/tilt_actuator_bracket_stbd.stl", 1, "hull"),
    ("PRINT-TILT-WORM", "fuselage/cargo/tilt_actuator_worm.stl", 1, "hull"),
    ("PRINT-TILT-WORM", "fuselage/cargo/tilt_actuator_worm.stl", 1, ("dx", -89.2)),
    ("PRINT-TILT-WHEEL", "fuselage/cargo/tilt_actuator_wheel.stl", 1, "hull"),
    ("PRINT-TILT-WHEEL", "fuselage/cargo/tilt_actuator_wheel.stl", 1, ("dx", -88.2)),
    ("PRINT-TILT-BRAKE-GUIDE", "fuselage/cargo/tilt_brake_guide.stl", 1, "hull"),
    ("PRINT-TILT-BRAKE-GUIDE", "fuselage/cargo/tilt_brake_guide_stbd.stl", 1, "hull"),
    # (wing tilt pinion) rows removed 2026-12-14: the pinion is MACHINED brass or steel, never
    # printed, so it is priced from BOM PINION-TILT-14T (mesh volume x 8.5 g/cm3) below.
    # OD-17 option D (owner 2026-11-11): wing-fixed aft fairing + rounded end plate, one per side
    ("PRINT-WING-TIP-FAIRING", "wings/wing_tip_fairing_port.stl", 1, "hull"),
    ("PRINT-WING-TIP-FAIRING", "wings/wing_tip_fairing_stbd.stl", 1, "hull"),
    ("PRINT-CHIN-SHELF", "fuselage/cargo/chin_node_shelf.stl", 1, "hull"),
    ("PRINT-CHIN-TAIL-BAR", "fuselage/cargo/chin_node_tail_bar.stl", 1, "hull"),
    ("PRINT-CHIN-TOE", "fuselage/cargo/chin_node_toe.stl", 2, "hull"),
    # The INSTALLED (baked, aircraft-frame) bay meshes, not the *_print.stl bed
    # copies: those are part-local, so measuring them "hull" put all four bays at
    # the datum origin (CG Y -4.8 mm in R2; also wrong, by less, in R1).
    ("PRINT-LG-BAY-PLATE", "fuselage/landing-gear/lg_r6_3_0in_bay_fore-port.stl", 1, "hull"),
    ("PRINT-LG-BAY-PLATE", "fuselage/landing-gear/lg_r6_3_0in_bay_fore-stbd.stl", 1, "hull"),
    ("PRINT-LG-BAY-PLATE", "fuselage/landing-gear/lg_r6_3_0in_bay_aft-port.stl", 1, "hull"),
    ("PRINT-LG-BAY-PLATE", "fuselage/landing-gear/lg_r6_3_0in_bay_aft-stbd.stl", 1, "hull"),
    ("PRINT-LG-BACKPLATE-FORE", "fuselage/landing-gear/fore_gear_backing_plate_port.stl",
     1, "hull"),
    ("PRINT-LG-BACKPLATE-FORE", "fuselage/landing-gear/fore_gear_backing_plate_stbd.stl",
     1, "hull"),
    # Leg frames and feet: part-local; placed midway hip->foot / at the foot.
    ("PRINT-LG-LEG-FRAME-3.0IN", "fuselage/landing-gear/lg_r6_3_0in_leg_frame.stl", 2,
     ("st", (X_CL, 274.7, 80.0), "ESTIMATE: fore legs, midway hip Y -16 -> foot Y -46.5")),
    ("PRINT-LG-LEG-FRAME-3.0IN", "fuselage/landing-gear/lg_r6_3_0in_leg_frame.stl", 2,
     ("st", (X_CL, 439.2, 80.0), "ESTIMATE: aft legs, hip Y 422.2 -> foot Y 459.7")),
    ("PRINT-LG-FOOT", "fuselage/landing-gear/lg_r6_common_foot.stl", 2,
     ("st", (X_CL, 259.2, 2.0), "foot station Y_FOOT_FORE (landing_gear_r6_sizing)")),
    ("PRINT-LG-FOOT", "fuselage/landing-gear/lg_r6_common_foot.stl", 2,
     ("st", (X_CL, 457.2, 2.0), "foot station Y_FOOT_AFT + 16.5 mm (Brief H7)")),
    ("PRINT-GPS-LID", "fuselage/cargo/cargo_gps_lid.stl", 1, "hull"),
    ("PRINT-GPS-LID", "fuselage/cargo/cargo_gps_lid.stl", 1,
     ("st", (-36.9, 362.0, 234.7), "mirror of the port mesh centroid")),
    ("PRINT-FPV-BEZEL", "fuselage/cargo/cargo_fpv_bezel.stl", 1,
     ("st", (X_CL, 245.7, 140.0), "ESTIMATE: forward cargo")),
    ("PRINT-DORSAL-ANTENNA-FIN", "fuselage/dorsal_antenna_fin.stl", 1,
     ("st", (X_CL, 305.7, 250.0), "ESTIMATE: dorsal, cargo")),
]

# Non-printed installed rows: ref -> (qty, station, source).  A station of
# "pivot" splits the quantity evenly across both nacelle pivots.
INSTALLED: dict[str, tuple[int, Any]] = {
    # Retired 2026-12-27 (owner): the winch pays its line off the spool to release the load (OQ10)
    "SERVO-CARGO": (0, DOOR_ST),
    "CAN-PERIPH-GW-DOOR": (0, GW_DOOR_ST),
    "PIN-3X18": (16, "pivot"),     # nozzle flap pins; not in the 64 mm roll-up
    "PIN-2X4": (16, "pivot"),
    # Six nodes (owner 2026-12-27): Shepherd and River are full stacks; Inara and Simon are one
    # merged NoNFO-Pilot-PB2 board on one PB2-I each (avionics/WBS.md section 1.11).
    "PB2-I-FC": (2, "full"),
    "PB2-I-CN": (2, "full"),
    "Pilot": (2, "full"),
    "TACCO": (2, "full"),
    "PB2-I-STERN": (2, [NODE_ST["inara"], NODE_ST["simon"]]),
    "NoNFO-Pilot-PB2": (2, [NODE_ST["inara"], NODE_ST["simon"]]),
    "Commo": (2, ((X_CL, 355.7, 180.0), "ESTIMATE: Commo sub-modules, cargo")),
    "MICROSD-LOG": (4, "nodes"),
    "WIRE-49MHZ": (1, ((X_CL, 345.7, 252.0), "ESTIMATE: dorsal spine mid-length")),
    "POST-FWD-49": (1, NAV_POST_F),
    "POST-AFT-49": (1, NAV_POST_A),
    "Flight Engineer": (1, FE_ST),
    "SPT5425LV-WINCH-LS2": (0, WINCH_ST),   # replaced 2026-12-20 by STS3032-WINCH
    "STS3032-WINCH": (1, WINCH_SERVO_ST),
    "SOL-CATCH-5V": (1, WINCH_SOL_ST),
    "BRG-R1038ZZ": (2, WINCH_ST),
    "TUBE-WINCH-375": (1, WINCH_ST),
    "PIN-WINCH-0625": (2, WINCH_ST),
    "SPRING-PAWL": (1, WINCH_ST),
    "SCREW-256-PAWL": (1, WINCH_ST),
    "SPRING-WINCH-WAVE": (4, WINCH_ST),
    "LINING-WINCH": (2, WINCH_ST),
    "SHIM-WINCH-CLUTCH": (6, WINCH_ST),
    "HOOK-ARM-304": (4, HOOK_ST),
    "HOOK-LINK-304": (3, HOOK_ST),
    "HOOK-SPACER-304": (1, HOOK_ST),
    "PIN-HOOK-0625": (4, HOOK_ST),
    "KEEPER-WINCH": (1, WINCH_ST),
    "INSERT-256-KEEPER": (2, WINCH_ST),
    "SCREW-256-KEEPER": (2, WINCH_ST),
    "SHIM-PAWL": (8, WINCH_ST),
    "PLATE-PEDESTAL": (1, WINCH_ST),
    "SCREW-440-WINCH-FOOT": (4, ((X_CL + 19.2, 377.5, 91.0), "generate_cargo_mounts STOW_SCREWS")),
    "ENC-AK7455-SPOOL": (1, WINCH_ENC_ST),
    "SCREW-256-ENC": (2, WINCH_ENC_ST),
    "SCREW-256-SERVO": (4, WINCH_SERVO_ST),
    "MAG-RING-WINCH": (1, WINCH_ST),
    "FET-AO3400": (1, WINCH_ST),
    "DIODE-SS34": (1, WINCH_ST),
    "HX711-LC": (1, WINCH_ST),
    "LC-ADC": (1, WINCH_ST),   # ADS1231 load-cell ADC board, replaces HX711-LC (main, 2026-10-20)
    "DYNEEMA-SK75": (1, WINCH_ST),
    # PRINT-CARGO-WINCH-* (six Rev C1 parts) are mesh rows in PRINTED since S7 (2026-12-20)
    "FOAM-GASKET-CARGO": (1, DOOR_ST),
    "CF-BAR-6X3": (1, KEEL_ST),
    "WIRE-6AWG": (1, WIRE_ST),
    "WIRE-10AWG": (1, ((X_CL, 338.0, 148.0),
                       "MEASURED run: spar axis and tools/fuselage_feed_route.py")),
    "TAPE-CU-1125": (1, ((X_CL, 339.4, 146.8), "spar axis at the wing roots (Brief H6 foil)")),
    "TAPE-PI-05": (1, ((X_CL, 339.4, 146.8), "spar axis at the wing roots (Brief H6 foil)")),
    "WIRE-28AWG-STP": (1, ((X_CL, 345.7, 170.0), "ESTIMATE: full-length signal run")),
    "WIRE-26AWG-NSV-PWR": (2, WIRE_ST),                # nozzle-servo power pair, per nacelle
    "CONDUIT-PTFE": (0, ((X_CL, 345.7, 170.0), "retired 2026-12-27: laced bundle")),
    "LED-WS2812C-NAC": (4, "pivot"),
    "INSERT-M3-WING": (8, SPAR_ST),
    "SCREW-440-SHCS-SPAR": (4, SPAR_ST),    # M1 integral spar clamp, 2 per side (Brief M D4)
    "INSERT-440-BRASS-SPAR": (4, SPAR_ST),
    "LG-SPRING-WIRE": (8, ((X_CL, 355.7, 110.0), "gear bays, 4 corners (sym)")),
    # LG-DUCTILE-WIRE retired 2026-10-27 (LG-LOADPATH-A1B): Qty 0
    "LG-DUCTILE-WIRE": (0, ((X_CL, 355.7, 110.0), "gear bays, 4 corners (sym)")),
    # Option A1b balanced couple (plan 2026-10-27-001; tools/bom_edit_lg_a1b.py)
    "LG-A1B-FUSE": (8, ((X_CL, 355.7, 110.0), "gear bays, 4 corners (sym)")),
    "LG-A1B-SLEEVE": (4, ((X_CL, 355.7, 110.0), "gear bays, 4 corners (sym)")),
    "LG-A1B-CAGE": (4, ((X_CL, 355.7, 110.0), "gear bays, 4 corners (sym)")),
    "LG-A1B-PIN": (20, ((X_CL, 355.7, 110.0), "gear bays, 4 corners (sym)")),
    "LG-A1B-CF-CHEEK": (8, ((X_CL, 355.7, 110.0), "gear bays, 4 corners (sym)")),
    "LG-HARDWARE-MISC": (1, ((X_CL, 355.7, 110.0), "gear bays, 4 corners (sym)")),
    "LG-SAFETY-CORD": (4, ((X_CL, 355.7, 80.0), "gear, 4 corners (sym)")),
    "BATT-STRAP-CAM": (2, ((X_CL, 273.0, 157.0), "chin node shelf")),
    "INSERT-M25-BRASS": (6, HATCH_ST),
    "GASKET-ROOF-HATCH": (0, ((17.0, 233.0, 220.0), "mass in the pack hatch fasteners row")),
    "SCREW-256-BAY-A": (1, ((X_CL, 112.0, 230.0), "ESTIMATE: Bay A boards, shelf and hatch")),
    "BATT-FOAM-SILICONE": (1, BATT_ST),
    "MESH-VENT-SS": (1, BATT_ST),
    # Off-board EMI hardening dropped 2026-12-27 (owner): Qty 0
    "FAR-BOND-STRAP": (0, "nodes"),
    "FAR-FERRITE-4MM": (0, ((X_CL, 365.7, 170.0), "retired")),
    "SKIPPER-TILT-ENC-PCB": (2, "pivot"),
    "HALL-SCR-M2-BRASS": (8, "pivot"),
    "GM-TILT-20D": (2, "tilt"),
    "OSESC-TILT-TC": (2, "tilt"),
    "SOL-TILT-BRAKE": (2, "tilt"),
    "PIN-2X22": (2, "tilt"),
    "FUSE-TILT-3A": (2, "tilt"),
    "MAG-6X2.5-DIA": (2, "tilt"),
    "SPAR-CF-20X16": (2, SPAR_ST),
    "SHAFT-TILT-4MM": (2, SHAFT_ST),
    "BUSH-TILT-4MM": (2, SHAFT_ST),  # inboard pair (owner 2026-12-19, B)
    "BUSH-TILT-4X6": (2, "pivot"),                     # outboard pair in the wing-tip bosses
    "GEAR-TILT-FUS-38T": (4, SHAFT_ST),
    "SCREW-M3-BUTTON-8": (44, "pivot"),   # BOM qty since the SAE fit (2026-12-12); was 24
    # 2026-12-14 Theme N build-guide review: hardware the guide now names (BOM rows added).
    "SCREW-M3-CSK-MOTOR": (16, "pivot"),
    "INSERT-256-BRASS-ESC": (44, "pivot"),
    "SCREW-172-SHCS-CM07": (2, "pivot"),
    "NUTPLATE-172-CM07": (2, "pivot"),
    "TAB-SS-CM07": (2, "pivot"),
    "SCREW-256-COVER-NSV": (4, "pivot"),
    "INSERT-256-BRASS-NSV": (4, "pivot"),
    "SCREW-256-BH-NOZ64": (4, "pivot"),     # NAC-64-NOZ-RET-F1 pod ears
    "INSERT-256-BRASS-NOZ64": (4, "pivot"),
    "PRINT-NOZ64-SERVO-COVER": (2, "pivot"),   # not yet in the roll-up: fold in at the next re-bake
    "PINION-TILT-14T": (2, "pivot"),
    "PIN-SPRING-15X8": (2, "pivot"),
    "SCREW-M25-GM-TILT": (4, "tilt"),
    "SETSCREW-440-TILT": (4, "tilt"),
    "SLEEVE-TILT-STOP": (2, "pivot"),      # NAC-64-TILT-STOPS
    "KEEPER-WIRE-NAC64": (2, "pivot"),     # NAC-64-TRUN-AXIAL R-E wire lock
    "MESH-FOD-NOSEEUM": (4, "pivot"),
    # 2026-12-15 (owner: "fix both those items"): the first-build tail EDF (plan 2026-11-15-002
    # KD14) and its RCS valve servos, entered ahead of TEDF-14's mesh-derived pass.  Stations are
    # the tools' own placements: the motor and rotor on the tail axis (Z 165.25) from
    # rear_cone_layout_fit.py evaluate()['parts']; the speed controller and servos at the centres
    # of the cargo-duct boxes of cargo_duct_layout_fit.py (TEDF-06).
    "MOTOR-QF2822-2300KV-TAIL": (1, ((X_CL, 582.3, 165.25), "rear_cone_layout_fit motor")),
    "ROTOR-QX64-12B-TAIL": (1, ((X_CL, 620.65, 165.25), "rear_cone_layout_fit rotor")),
    "OSESC-TAIL": (1, ((28.5, 324.5, 110.0),
                       "cargo_duct_layout_fit tail speed controller box centre")),
    "SERVO-RCS-VALVE": (3, [((-15.25, 320.5, 116.25), "cargo_duct_layout_fit RCS servo 1"),
                            ((-29.25, 320.5, 102.25), "cargo_duct_layout_fit RCS servo 2"),
                            ((5.5, 313.75, 102.25), "cargo_duct_layout_fit RCS servo 3")]),
}

# BOM mass overrides with the measurement behind them.
MASS_OVERRIDE = {
    "FOAM-PU-2LB": (22.0, "installed foam, MASS_AUDIT SS4.2 (MA-3); BOM carries the kit"),
}
INSTALLED["FOAM-PU-2LB"] = (1, ((X_CL, 305.7, 180.0), "ESTIMATE: chin/head/flank pours"))

# Counted inside tools/nacelle_mass_cg_64.py's rotating assembly.
NACELLE = {
    # Rev U: the 64 mm nacelle.  Printed parts are priced from the published STLs by the
    # roll-up (nacelle_mass_cg_64.printed_by_ref) and synced to the BOM by check_bom_mesh_sync.
    "PRINT-NAC64-POD": "64 mm pod shell measured in the nacelle roll-up",
    "PRINT-NAC64-CARTRIDGE": "stage-2 cartridge measured in the nacelle roll-up",
    "PRINT-NAC64-TRUNNION": "64 mm trunnion (measured) in the nacelle roll-up",
    "PRINT-NOZ64-THROAT": "throat + housing measured in the nacelle roll-up",
    "PRINT-NOZ64-RING": "unison ring measured in the nacelle roll-up",
    "PRINT-NOZ64-FLAP": "4 master flaps per nozzle, measured in the nacelle roll-up",
    "PRINT-NOZ64-FLAP-SEAL": "4 seal flaps per nozzle, measured in the nacelle roll-up",
    "PRINT-NAC64-ESC-COVER": "4 x ESC covers per nacelle, measured mesh, in the nacelle roll-up",
    "MOTOR-QF2822-2300KV": "motors are in the nacelle roll-up (140 g, REF-EDF-003)",
    "ROTOR-QX64-12B": "rotors are in the nacelle roll-up (20 g ASSUMED, weigh)",
    "OSESC-NAC": "ESCs are in the nacelle roll-up (52.7 g estimate)",
    "SERVO-KST-CM07": "nozzle servo drive is in the nacelle roll-up",
    "HW-NOZ64-LINKAGE": "link, spring and bellcrank are in the nacelle roll-up",
    "HW-NOZ64-WEARPLATE": "Brief N1 bronze wear plate measured in the nacelle roll-up",
    "SCREW-080-SHCS-WP": "wear-plate screws in the nacelle roll-up",
    "DOWEL-062-SS-WP": "wear-plate dowels in the nacelle roll-up",
    "BRG-6804ZZ": "2 x 6804-ZZ per nacelle in the nacelle roll-up",
    "WIRE-16AWG": "phase leads (14 AWG) in the nacelle roll-up",
    "WIRE-28AWG-NAC": "nav 3-core in the nacelle roll-up",
    "HALL-RING-MAG": "ring magnet on the tilt axis in the nacelle roll-up",
    "STUD-M3-BRASS": "4 disconnect-bay studs per nacelle, at the bay, in the nacelle roll-up",
    "WIRE-10AWG-ETFE-JMP": "4 ETFE jumpers per nacelle (Brief Q6) in the nacelle roll-up",
    "TERM-RING-6-10AWG-JMP": "4 jumper ring lugs per nacelle in the nacelle roll-up",
    "TERM-RING-6-10AWG-FEED": "4 OD-17 feed ring lugs per nacelle in the nacelle roll-up",
    "PRINT-NAC64-DISC-COVER": "disconnect-pocket cover (measured) in the nacelle roll-up",
    "SCREW-256-BH-DISC": "2 x #2-56 cover screws per nacelle in the nacelle roll-up",
    "INSERT-256-BRASS-DISC": "2 x #2-56 cover inserts per nacelle in the nacelle roll-up",
    "SCREW-440-BRASS-TRUN": "3 x #2-56 brass trunnion screws per nacelle in the nacelle roll-up",
    "INSERT-440-BRASS-TRUN": "3 x #2-56 collar inserts per nacelle in the nacelle roll-up",
    "PRINT-NAC64-TRUN-RETAINER": "trunnion retaining ring on the tilt axis in the nacelle roll-up",
    "PRINT-NOZ64-BELLCRANK": "bellcrank in the nacelle roll-up servo-drive lump",
    "PIN-2X12-BELLCRANK": "bellcrank pivot dowel in the nacelle roll-up servo-drive lump",
    "CORD-NOZ64-SPRING": "spring cord in the nacelle roll-up servo-drive lump",
}

EXCLUDED = {
    "GPS-SAM-M10Q": "priced port and stbd in the SAM-M10Q rows, with their boards",
    # Counted twice until 2026-12-27: the 158 g row already holds fuses, holders and shunts.
    "FUSE-MAIN-150A": "inside the Flight Engineer 158 g assembly row",
    "FUSE-ESC-40A": "inside the Flight Engineer 158 g assembly row",
    "SHUNT-1MOHM": "inside the Flight Engineer 158 g assembly row",
    "CF-PLATE-2MM": "procurement sheet mass; installed thwarts + ring are GAP-style rows "
                    "(CF_PLATE_PARTS)",
    "BATT-6S-2800": "alternate pack; the configurations pick ONE battery",
    "BATT-6S-4000": "the configurations pick ONE battery",
    "PRINT-BAY-A-HATCH-COVER": "the roof panel is inside the published merged hull's mass "
                               "(the hatch opening is cut only in the separate _hatch mesh)",
    "PACK-SPACER": "priced by twin_pack_items() (ESTIMATE), hover_twin_2200 only",
    "CONN-ARMING-SOCKET": "priced in the gap row for the roof arming plug (ESTIMATE)",
    "CONN-ARMING-PIN": "priced in the gap row for the roof arming plug (ESTIMATE)",
    "CELL-6S-2200": "the two twin-pack cells; priced from this row by twin_pack_items() in "
                    "hover_twin_2200 only (the other configurations pick one pack)",
    "BRG-MF104ZZ": "50 mm pivot bearing, superseded by the trunnion (Rev T4)",
    "CF-ROD-4MM": "50 mm pivot rod, superseded by the trunnion (Rev T4)",
    "SPAR-TILT-CF4": "rotating tilt spar, superseded by the fixed CF spar (Rev T1)",
    "SPAR-TILT-4130": "rotating 4130 spar, retired Rev S1g (MASS_AUDIT SS7)",
    "PRINT-HALL-HUB": "spar-keyed magnet hub; the ring magnet bonds into the trunnion (SPAR-20-9)",
    "BRG-F688ZZ": "rotating-spar bearing, retired Rev S1g (MASS_AUDIT SS7)",
    "CF-TUBE-12MM": "12 mm spar tube, superseded by SPAR-CF-20X16 (Rev T1)",
    "PRINT-PYLON": "Rev O pylon, superseded by the Rev T1 fixed spar + trunnion; "
                   "no source in tree",
    "PRINT-NECK-INTAKE-FRAME": "former Phase 11 aft-EDF intake (superseded 2026-11-16)",
    "PRINT-PUSHROD-CRANK": "Option B nozzle crank, retired Rev S1g (MASS_AUDIT SS7)",
    "PUSHROD-BALL-M3": "Option B nozzle pushrod, superseded by the nozzle servo drive",
    "BALLSTUD-M3": "Option B nozzle pushrod, superseded by the nozzle servo drive",
    "PRINT-NACELLE-IDLER": "50 mm gear-train nozzle drive, deleted (build-guide A9)",
    "PRINT-NACELLE-IDLER-BKT": "50 mm gear-train nozzle drive, deleted",
    "SECTOR-M1-R22": "tilt gear train, deleted (trunnion + worm drive)",
    "PINION-A-M1-12T": "tilt gear train, deleted",
    "BEVEL-M1-14T": "tilt gear train, deleted",
    "CROWN-M1-12T": "nozzle gear train, deleted",
    "BEVEL-HOUSING": "tilt gear train, deleted",
    "SHAFT-CF-3MM": "gear-train shafts, deleted",
    "BRG-MR63ZZ": "gear-train bearings, deleted",
    "PTFE-SLEEVE-4MM": "gear-train shaft sleeve, deleted",
    "PRINT-PACK-HATCH": "cut from the roof of the published hull, whose mass already carries it",
    "PRINT-TWIN-PACK-SLED": "retired 2026-12-27, Qty 0: packs load from above (Brief H5 X1)",
    "PRINT-TWIN-PACK-GATE": "retired 2026-12-27, Qty 0: fixed aft end plate on the tray",
    "PRINT-BAY-A-GATE": "retired 2026-12-27, Qty 0: the CN1 carrier screws replace it",
    "PRINT-VOID-FORMER-CARGO": "PLA foam-pour tooling, removed after cure",
}

# CF-PLATE-2MM installed parts (docs/structural_analysis.md SS5.6: the cargo Y +30
# ring retired 2026-08-25 for two thwarts, fore Y -40 / aft Y +118, 2 x 25 mm
# (tools/wing_spar_carrythrough.py THWART_T/H) across ~170 mm; the rear Y +290
# ring stays, ~10 mm band on the 397 mm inner profile).  CF laminate 1.6e-3
# g/mm^3 ESTIMATE.  The BOM row carries two whole 200 x 300 sheets (114 g).
RHO_CF = 1.6e-3
CF_PLATE_PARTS = [
    ("CF thwart fore (CF-PLATE-2MM)", 2.0 * 25.0 * 170.0 * RHO_CF, ((X_CL, 265.7, 160.0),
     "structural_analysis SS5.6, thwart Y -40")),
    ("CF thwart aft (CF-PLATE-2MM)", 2.0 * 25.0 * 170.0 * RHO_CF, ((X_CL, 423.7, 160.0),
     "structural_analysis SS5.6, thwart Y +118")),
    ("CF ring frame rear Y +290 (CF-PLATE-2MM)", 397.0 * 10.0 * 2.0 * RHO_CF,
     ((X_CL, 595.7, 162.0), "structural_analysis SS5.2, ~10 mm band ESTIMATE")),
]

PITCH_INERTIA_CONFIG = "hover_twin_2200"  # the one config whose I_pitch the plans quote

TAIL_SRC = "tail axis, rear-cone layout"  # station source of the tail EDF gap rows below

# Coverage gaps: installed items with no BOM row.  Stated estimates.
GAPS = [
    # Roof back to canonical (owner 2027-01-02, WBS GPS-SEAT): the GPS cups and two retired winch
    # bosses leave the forward hull; openings, rims and hanger ribs go in.  Booked here until S48.
    ("Roof rebuild, change to the forward hull", -6.8,
     ((0.0, 364.5, 224.7), "centroid of the volume change"),
     "-6,282 mm3 x 1.08 g/cc (tools/generate_roof_rebuild.py --hull) until the S48 recut"),
    # Brief H7 (owner 2026-12-28): the aft gear moved 0.65 in (16.5 mm) aft.  The 11 mm joint tab is
    # part of the forward hull and replaces the 4 mm aft backing plate and the wall it is cut from.
    # Until the hull meshes are recut at S48 the difference is booked here.
    ("Fore gear collars, 5 mm wider all round", 17.0,
     ((X_CL, 283.0, 125.0), "fore bay plate origin"),
     "ESTIMATE: 7.9 cm3 a side (tools/fore_gear_mount_fe.py, LG-H7) until the S48 recut"),
    ("Aft gear joint tabs, net of wall and backing plate", 10.0,
     ((X_CL, 432.5, 127.0), "tab Y 418-447"), "ESTIMATE: tools/aft_gear_joint.py volumes"),
    # OD-17 wing-tip fairing foam core (owner 2026-11-11: hollow, foam filled): cavity 11,804 mm3 x
    # 2 lb/ft3 (32.04 kg/m3) = 0.38 g per side, centroid from tools/nacelle64_wing_fairing.py
    # (--skin 2.0).  Poured from the FOAM-PU-2LB kit.
    ("Wing-tip fairing foam core (port)", 0.38,
     ((188.7, 376.9, 146.5), "nacelle64_wing_fairing.py foam centroid"),
     "fairing cavity x 2 lb/ft3 foam"),
    ("Wing-tip fairing foam core (stbd)", 0.38,
     ((-188.7, 376.9, 146.5), "nacelle64_wing_fairing.py foam centroid"),
     "fairing cavity x 2 lb/ft3 foam"),
    # Wing foam cores (owner 2026-12-19, root AGENTS.md section 7 skin rule; FDM-U2): each wing
    # is a 0.060 in (1.52 mm) skin with the whole core poured, two compartments split by the spar
    # sleeve.  Core 39,456 mm3 x 2 lb/ft3 (32.04 kg/m3) = 1.26 g per side; centroid measured on
    # the RENDER_FOAM_CORE render of wings_s1223_revo.scad, placed with the bake_hull_frame.py
    # Wing_Port offset (starboard mirrored in X).  Poured from the FOAM-PU-2LB kit.
    ("Wing foam core (port)", 1.26,
     ((127.7, 350.1, 146.0), "wings_s1223_revo.scad RENDER_FOAM_CORE centroid"),
     "wing core x 2 lb/ft3 foam"),
    ("Wing foam core (stbd)", 1.26,
     ((-127.7, 350.1, 146.0), "wings_s1223_revo.scad RENDER_FOAM_CORE centroid"),
     "wing core x 2 lb/ft3 foam"),
    # The aluminum FE can, its brass entry plate and the node foil pouches left with the
    # off-board EMI hardening (owner 2026-12-27).  The FE still needs its mounting hardware and
    # an insulating cover: its bus bars and fuses carry the full battery current.
    ("FE insulating cover (0.5 mm sheet) + hardware",
     mlf.guard_mass() + mlf.M_FE_HW, FE_POWER_ST,
     "ESTIMATE: middle_layout_fit.py guard_mass(), M_FE_HW; no cover is designed yet"),
    ("Pack hatch fasteners, seal, rim and rib", 13.0,
     ((-6.0, 226.0, 232.0), "tools/generate_pack_hatch.py quarter turn stations"),
     "ESTIMATE: two 5R2 receptacles 1.9 g [REF-STD-BOLT-003], two studs 4 g and seal 2 g ASSUMED; "
     "5.0 g the hatch weighs over the roof it replaces (generate_pack_hatch.py: 19.5 less 14.5)"),
    ("Pack straps and pads", 12.0, ((9.0, 232.0, 195.0), "twin_pack_tray.scad STRAP_Y"),
     "ESTIMATE: two 3/4 in webbing straps with buckles 5 g each, pads 2 g; no part chosen"),
    ("Roof arming plug: four 5.7 mm contacts, copper bridges and bars", 61.0,
     ((0.0, 163.0, 230.0), "tools/generate_arming_plug.py plug center"),
     "ESTIMATE: copper 12 g from the model, contacts 49 g from ASSUMED sleeve sizes; no leads"),
    ("Cargo Observer node (vision/ToF/laser)", 56.0,
     ((X_CL, clf.OBSERVER_Y0 + clf.OBSERVER_T / 2, clf.OBSERVER_Z0 + clf.OBSERVER_W / 2),
      "cargo_layout_fit OBSERVER_*"),  # was a typed R1 Z 50 (below the R2 belly)
     "ESTIMATE 60 g less the 4.0 g printed mount, now its own row; board not weighed"),
    # Nose Observer (2026-11-15, WBS BAYA-FWD-08): in the head layout since Rev H2 but
    # never in this ledger.  60 g is the figure docs/CG_RELOCATION_STUDY.md section 2
    # assumes, the same as the cargo Observer estimate above.  The camera, ToF and laser
    # bodies and the pitot parts follow as their own ESTIMATE rows (TEDF-01, 2026-11-17).
    ("Nose Observer board (vision/ToF/laser carrier)", 60.0,
     (_OBS_NOSE_C, "head_layout_fit.observer_board() centroid"),
     "ESTIMATE 60 g -- no BOM row; docs/CG_RELOCATION_STUDY.md sec 2 ASSUMED"),
    # Nose sensor bodies and pitot parts (TEDF-01, 2026-11-17).  None has a selected, weighed
    # part, so each is a stated ESTIMATE at the centroid of its published keep-out envelope.
    ("Nose camera module (port pod)", 5.0, _pod_station("camera pod (port)"),
     "ASSUMED 5 g, the remote-head figure of docs/CG_RELOCATION_STUDY.md sec 5.2 row 3; the module "
     "is not selected (head_layout_fit CAM_FOV_DEG)"),
    ("Nose ToF module (stbd pod)", 5.0, _pod_station("ToF pod (stbd)"),
     "ASSUMED 5 g, the TFmini-S manual weight [REF-SENSOR-002] as a placeholder only; that "
     "part fails AGENTS.md sec 5 and is to be re-selected"),
    ("Nose laser module (centreline)", 1.4, _pod_station("laser module"),
     "ASSUMED upper bound: solid aluminium, 6 mm dia x 18 mm (head_layout_fit LASER_D/L) x "
     "2.70 g/cc; no part is selected (REFERENCES.md Observer laser item)"),
    ("Pitot hose, barb clamp and static line", 2.0, _pod_station("pitot hose"),
     "ASSUMED 2 g -- weigh at build; the tube and nipple are already in the hull mesh"),
    ("Pitot probe (owner-built, starboard dish post)", 3.0,
     ((float(PITOT_TIP_C[0]), float(PITOT_TIP_C[1]), float(PITOT_TIP_C[2])),
      "head_layout_fit PITOT_TUBE_A (the probe is ~10 mm forward)"),
     "ASSUMED 3 g -- the probe is owner-built (head_layout_fit PITOT-01); weigh at build"),
    # Two u-blox SAM-M10Q GPS modules, antenna inside (owner 2026-12-29, WBS GPS-SEAT), each on a
    # 1 in board, and their isolated CAN-FD boards.  No CAN-FD board exists: 10 g each stays
    # ASSUMED and stands for that board and its leads alone.  Stations: tools/gps_seat_fit.py.
    ("GPS module SAM-M10Q on a 1 in board (port)", 7.0,
     ((34.7, 362.1, 231.0), "gps_seat_fit, board and module in the roof edge seat"),
     "maker's 5.6 g module [REF-SENSOR-077] + 1.4 g ESTIMATE for the 1 in board"),
    ("GPS module SAM-M10Q on a 1 in board (stbd)", 7.0,
     ((-34.7, 362.1, 231.0), "gps_seat_fit, board and module in the roof edge seat"),
     "maker's 5.6 g module [REF-SENSOR-077] + 1.4 g ESTIMATE for the 1 in board"),
    ("GPS CAN-FD board, isolated (port)", 10.0,
     ((6.0, 398.0, 211.0), "gps_seat_fit RECEIVER_AT, center"),
     "ASSUMED 10 g -- no board exists; weigh at build"),
    ("GPS CAN-FD board, isolated (stbd)", 10.0,
     ((-6.0, 398.0, 211.0), "gps_seat_fit RECEIVER_AT, center"),
     "ASSUMED 10 g -- no board exists; weigh at build"),
    ("CAN-PERIPH-GW-1 gateway (winch)", 6.0, WINCH_ST,
     "ESTIMATE 6 g, N_STACKS=1 gateway board -- no BOM row"),
    # Nacelle angle gateways, one in each wing (owner 2026-12-28, avionics/WBS.md WING-GW).
    ("WING-GW-1 nacelle angle gateway (port wing)", 6.0,
     ((X_CL + WING_GW_X, *WING_GW_YZ), WING_GW_SRC),
     "ESTIMATE 6 g with its wires: 12.5 x 55 mm board, placement trial only -- weigh at build"),
    ("WING-GW-1 nacelle angle gateway (stbd wing)", 6.0,
     ((X_CL - WING_GW_X, *WING_GW_YZ), WING_GW_SRC),
     "ESTIMATE 6 g with its wires: 12.5 x 55 mm board, placement trial only -- weigh at build"),
    ("Harness lacing and adhesive clips (replace the PTFE conduit)", 1.5,
     ((X_CL, 345.7, 170.0), "ESTIMATE: full-length signal run"),
     "ASSUMED 1.5 g -- weigh at build"),
    # Tail EDF printed and fused parts and the RCS gateway (2026-12-15, owner direction).  Masses
    # and stations are the envelope estimates of tools/rear_cone_layout_fit.py evaluate()['parts']
    # on the tail axis (X 0, Z 165.25); the meshes replace them under TEDF-11/TEDF-14 (plan U14).
    ("Tail EDF printed pusher shroud", 45.63, ((X_CL, 587.65, 165.25), TAIL_SRC),
     "ESTIMATE: envelope x PA CF, no mesh yet"),
    ("Tail EDF mounting ring (fused)", 8.33, ((X_CL, 606.3, 165.25), TAIL_SRC),
     "ESTIMATE: envelope, no mesh yet"),
    ("Tail EDF motor plate + 11 stator vanes", 8.0, ((X_CL, 603.8, 165.25),
                                                     TAIL_SRC),
     "ASSUMED 8 g (rear_cone_layout_fit)"),
    ("Tail EDF thrust tube + nozzle (fused)", 11.43, ((X_CL, 638.5, 165.25),
                                                      TAIL_SRC),
     "ESTIMATE: envelope, no mesh yet"),
    ("RCS scoops, passages and valves x3", 15.0, ((X_CL, 631.0, 165.25), TAIL_SRC),
     "ASSUMED 5 g each (rear_cone_layout_fit)"),
    ("Tail EDF tube stator, 11 vanes", 3.18, ((X_CL, 637.0, 165.25), TAIL_SRC),
     "ESTIMATE: envelope x PA CF"),
    ("Tail EDF hub fairing (shell)", 1.81, ((X_CL, 633.0, 165.25), TAIL_SRC),
     "ESTIMATE: envelope x PA CF"),
    ("RCS servo gateway (CAN edge)", 6.0, ((-4.25, 346.5, 217.2),
                                           "cargo_duct_layout_fit RCS gateway box centre"),
     "ESTIMATE 6 g, N_STACKS=1 gateway board -- no BOM row"),
    ("Structural epoxy (West System 105/206 + 406), bonded joints", 40.0,
     ((X_CL, 345.7, 160.0), "ESTIMATE: spar sockets, flanges, collars, keel"),
     "ESTIMATE -- no installed-mass row (kit row is stock)"),
]

AIRBORNE_SKIP_CATEGORIES = {"GCS", "Filament"}


def load(rel: str) -> trimesh.Trimesh:
    path = STL / rel
    tarball = Path(str(path) + ".tar.gz")
    if not path.exists() and tarball.exists():
        # Hull STLs over GitHub's 100 MB limit ship as gzip tarballs; read in memory.
        with tarfile.open(tarball) as tz:
            member = tz.extractfile(path.name)
            if member is None:
                sys.exit(f"[auw_ledger] {tarball} has no member {path.name}")
            return trimesh.load_mesh(member, file_type="stl", force="mesh", process=True)
    if not path.exists():
        sys.exit(f"[auw_ledger] missing STL {path}")
    return trimesh.load_mesh(path, force="mesh", process=True)


def bom_rows() -> dict[str, dict]:
    with open(BOM, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    out: dict[str, dict] = {}
    for r in rows:
        if r["Category"] in AIRBORNE_SKIP_CATEGORIES:
            continue
        try:
            qty = float(r["Qty"] or 0)
        except ValueError:
            qty = 0.0
        if qty <= 0:
            continue
        out.setdefault(r["Ref"], r)
    return out


class Item:
    """One ledger row: mass g, CG (x, y, z) mm, own inertia tensor g.mm^2."""

    def __init__(self, name, ref, m, cg, inertia=None, src="", kind="BOM"):
        self.name, self.ref, self.m = name, ref, float(m)
        self.cg = np.asarray(cg, dtype=float)
        self.i = np.zeros((3, 3)) if inertia is None else np.asarray(inertia, float)
        self.src, self.kind = src, kind


def printed_items() -> list[Item]:
    items = []
    for ref, rel, qty, place in PRINTED:
        mesh = load(rel)
        mat = sls_material(Path(rel).stem)
        rho = sls.rho_g_mm3(mat)
        m1 = float(mesh.volume) * rho
        if place == "hull" or (isinstance(place, tuple) and place[0] == "dx"):
            cg = np.array(mesh.center_mass, float)
            inertia = np.array(mesh.moment_inertia, float) * rho
            src = f"MEASURED mesh x {mat['name']} {mat['rho_g_cc']} g/cc (hull frame)"
            if isinstance(place, tuple):
                cg = cg + np.array([place[1], 0.0, 0.0])
                src = f"MEASURED mesh, starboard copy translated dX {place[1]} " \
                      "(serenity_assembly.py T5_STBD_DX)"
        else:
            cg, inertia, src = np.array(place[1], float), None, \
                f"MEASURED mesh x {mat['name']} {mat['rho_g_cc']} g/cc; station {place[2]}"
        items.append(Item(Path(rel).stem, ref, m1 * qty, cg, None if inertia is None
                          else inertia * qty, src, "PRINT"))
    return items


def _nacelle_local_pod() -> Path:
    """The published (hull-baked) starboard pod brought back to its nacelle-local frame, which
    nacelle_mass_cg_64 needs for the CG (volume, so mass, is frame-free)."""
    import tempfile
    import nacelle64_assembly_check as asm  # noqa: PLC0415
    import trimesh  # noqa: PLC0415
    pod = trimesh.load(REPO / "airframe/stls/nacelles/nacelle_stbd_64mm.stl", force="mesh")
    pod.apply_transform(asm.hull_to_local("stbd"))
    out = Path(tempfile.mkdtemp(prefix="ledger_pod_")) / "pod_local.stl"
    pod.export(out)
    return out


def nacelle_items() -> list[Item]:
    """Each nacelle at its measured CG in HOVER (tilt 90, intake up; owner 2026-12-27: model the
    offset).  Nacelle-local (x tilt axis, y ventral, z aft from the intake) maps to hull
    (x, -z, -y) in cruise and, nose-up 90 deg, to (x, -y, -(z - PIVOT_Z)) about the pivot: a CG
    dorsal of the axis sits AFT of it in hover.  Port mirrors x."""
    items = []
    pod = _nacelle_local_pod()
    ru = nac64.roll_up(pod)
    total = ru["total_g"]
    lat = nac64.lateral(pod, total)
    dz = ru["cg_z"] - nac64.PIVOT_Z_SET
    i_own = I_NACELLE_KGM2 * 1e9                       # g.mm^2, tilt (X) axis
    for side, p in PIVOT.items():
        sx = 1.0 if side == "stbd" else -1.0
        off = np.array([sx * lat["cg_x_mm"], -lat["cg_y_mm"], -dz])
        inertia = np.diag([i_own, i_own, i_own])       # pitch term is the one used
        items.append(Item(f"Nacelle {side} rotating assembly (64 mm)", "NACELLE",
                          total, np.asarray(p, float) + off, inertia,
                          "tools/nacelle_mass_cg_64.py roll-up; hover CG offset from the pivot "
                          f"(x {off[0]:+.2f}, y {off[1]:+.2f}, z {off[2]:+.2f} mm; cross-axis "
                          "part ESTIMATE, lateral())", "NACELLE"))
    # OD-17 option D, re-baked 2026-11-21 (S3 NAC-64-REBAKE): the published pod now carries the
    # moved joint's collar boss, so the 20.8 g "render delta" is measured in the roll-up above and
    # is retired here.  The 0.91 in (23 mm) of extra CF spar is NOT in the BOM yet (SPAR-CF-20X16
    # is priced at ~173 mm installed, before the shift): it stays as an ESTIMATE until S6 updates
    # that row (86.5 g/m [REF-MAT-022] x 23 mm = 2.0 g per side).
    for side, p in PIVOT.items():
        items.append(Item(f"OD-17 spar extension {side} (23 mm CF)", "NACELLE",
                          2.0, p, None,
                          "ESTIMATE pending the S6 SPAR-CF-20X16 length update", "NACELLE"))
    return items


def station_items(bom: dict[str, dict]) -> list[Item]:
    items = []
    for ref, (qty, st) in INSTALLED.items():
        row = bom.get(ref)
        if row is None:
            continue
        unit = MASS_OVERRIDE.get(ref, (float(row["Unit_Mass_g"] or 0), ""))[0]
        msrc = MASS_OVERRIDE.get(ref, (0, "BOM Unit_Mass_g"))[1]
        if row["Category"] == "Printed Part" and ref not in MASS_OVERRIDE:
            # No STL prices this part; its BOM mass is on the FDM 1.05 g/cc basis.
            unit = sls.sls_from_fdm_mass(unit, fdm.PA12_CF)
            msrc = "BOM Unit_Mass_g (FDM 1.05 basis) x PA12-CF 1.08/1.05"
        if st == "pivot":
            for side, p in PIVOT.items():
                items.append(Item(f"{ref} ({side})", ref, unit * qty / 2, p, None,
                                  f"{msrc}; at the {side} nacelle pivot", "BOM"))
        elif st == "tilt":
            for side, (p, s) in TILT_ST.items():
                if ref in TILT_PART_ST:
                    (px, py, pz), s = TILT_PART_ST[ref]
                    p = (abs(px) if side == "port" else -abs(px), py, pz)
                items.append(Item(f"{ref} ({side})", ref, unit * qty / 2, p, None,
                                  f"{msrc}; {s}", "BOM"))
        elif st == "nodes":
            for site, (p, s) in NODE_ST.items():
                items.append(Item(f"{ref} (node {site})", ref, unit * qty / 4, p,
                                  None, f"{msrc}; {s}", "BOM"))
        elif st == "full":                           # Shepherd and River, not the merged stacks
            for site in ("A", "aft"):
                p, s = NODE_ST[site]
                items.append(Item(f"{ref} (node {site})", ref, unit * qty / 2, p,
                                  None, f"{msrc}; {s}", "BOM"))
        elif isinstance(st, list):
            # One station per unit-group: the quantity splits evenly across the list.
            for k, (p, s) in enumerate(st, 1):
                items.append(Item(f"{ref} ({k})", ref, unit * qty / len(st), p, None,
                                  f"{msrc}; {s}", "BOM"))
        else:
            p, s = st
            items.append(Item(ref, ref, unit * qty, p, None, f"{msrc}; {s}", "BOM"))
    return items


def gap_items() -> list[Item]:
    items = [Item(n, "CF-PLATE-2MM", m, st[0], None, f"ESTIMATE; {st[1]}", "BOM")
             for n, m, st in CF_PLATE_PARTS]
    for name, m, st, src in GAPS:
        if st == "nodes":
            for site, (p, _s) in NODE_ST.items():
                items.append(Item(f"{name} (node {site})", "GAP", m / 4, p, None,
                                  src, "GAP"))
        else:
            items.append(Item(name, "GAP", m, st[0], None, f"{src}; {st[1]}", "GAP"))
    return items


def classify(bom: dict[str, dict]) -> list[str]:
    """Every airborne BOM row must be accounted for exactly once."""
    printed_refs = {p[0] for p in PRINTED}
    known = printed_refs | set(INSTALLED) | set(NACELLE) | set(EXCLUDED)
    return sorted(r for r in bom if r not in known)


def properties(items: list[Item]) -> dict:
    m = sum(i.m for i in items)
    cg = sum(i.m * i.cg for i in items) / m
    i_cg = np.zeros((3, 3))
    for it in items:
        d = it.cg - cg
        i_cg += it.i + it.m * (np.dot(d, d) * np.eye(3) - np.outer(d, d))
    ixx = i_cg[0, 0]                               # pitch: about hull X (lateral)
    return {"mass_g": m, "cg": cg.tolist(), "I_pitch_gmm2": float(ixx),
            "k_pitch_mm": math.sqrt(ixx / m)}


def battery_item(ref: str, bom: dict[str, dict]) -> Item:
    row = bom[ref]
    m = float(row["Unit_Mass_g"])
    (x, y, z), s = BATT_ST
    l, w, h = clf.BATT_L, clf.BATT_W, clf.BATT_H
    inertia = m / 12.0 * np.diag([l * l + h * h, w * w + h * h, w * w + l * l])
    return Item(ref, ref, m, (x, y, z), inertia, f"BOM; {s}; solid box", "BOM")


def twin_pack_items() -> list[Item]:
    """Two Tattu R-Line 6S 2200 cells flat in the twin pack tray (published
    2026-11-01, WBS BAYA-FWD-02).  Cell mass and size from head_layout_fit; the
    cell mass is the BOM row CELL-6S-2200 (added TEDF-01, 2026-11-17; the same figure as
    head_layout_fit CELL_G)."""
    m = float(bom_rows()["CELL-6S-2200"]["Unit_Mass_g"])
    y = twin.PACK_Y
    ln, w, ht = hlf.CELL_L, hlf.CELL_H, hlf.CELL_W  # flat: 34 lateral, 38.5 tall
    inertia = m / 12.0 * np.diag([ln * ln + ht * ht, w * w + ht * ht, w * w + ln * ln])
    return [Item(f"Tattu R-Line 6S 2200 cell ({side})", "CELL-6S-2200", m,
                 (sgn * twin.LANE_X, y, twin.TRAY_ZC), inertia,
                 "head_layout_fit CELL_G; twin_head_pack_fit tray lane; solid box", "BOM")
            for side, sgn in (("port", 1.0), ("stbd", -1.0))] + [
        Item("Pack spacers (2)", "GAP", 1.06,
             (0.0, twin.TRAY_Y0 + twin.PACK_SPACER_T / 2, twin.TRAY_ZC), None,
             "ESTIMATE: 2 x 0.53 x 1.52 in PORON 4701-60, 1/8 in + 1/32 in [REF-MAT-023]", "GAP")]


# ---------------------------------------------------------------------------
# Cooling airflow budget -- PROVISIONAL planning estimate (2026-11-16 document
# review of docs/plans/2026-11-15-002-feat-ramp-intake-edf-cooling-plan.md,
# finding 30; owner direction to carry it in this ledger).  Not computed here:
# the node heat path is tools/node_thermal_forced_air.py's, the flow split and
# throttle-to-flow relation are the constant-flow-power tail EDF model of plan
# U3.  Plan U2 replaces these figures when the node tool takes the EDF flow.
# Ambient 104 F (40 C) and node limit 185 F (85 C); restrained ground, still air.
CFM_PER_LPS = 2.11888
COOLING_AIRFLOW: dict[str, Any] = {
    "status": "PROVISIONAL -- ASSUMED heat loads, film coefficients and fan model",
    "basis": "plan 002 finding 30, 2026-11-16; replaced by plan U2/U13",
    "heat_sources_w": {
        "CN node avg / peak": [3.0, 8.3],  # docs/AVIONICS_PB2_REDESIGN.md Power
        "FC node": 1.25,
        "Flight Engineer box": 3.0,  # ASSUMED
        "tail speed controller": "21.7 W at 50 A, x (I/50)^2 (tools/nacelle_esc_thermal.py)",
    },
    "governing_node": "CN2/CN3 chin (retired 2026-12-27; recompute for Inara, INARA-THERM)",
    # minimum flow at which every node passes, L/s: (plain screened ramp, louvred ramp K 2.3)
    "need_lps": {
        "avg_no_guides": [18.8, 24.8],
        "avg_chin_3000mm2": [4.9, 6.4],
        "peak_chin_3000mm2": [37.3, 49.3],
    },
    "full_throttle_lps": [140.0, 116.0],
    "esc_min_stable_throttle": 0.10,  # ASSUMED
}


def cooling_idle_throttle(need_lps: float, full_lps: float,
                          esc_min: float = COOLING_AIRFLOW["esc_min_stable_throttle"]) -> float:
    """Minimum cooling throttle (plan 002 R7): the larger of the controller's lowest
    stable throttle and the throttle that delivers the needed flow (Q ~ throttle)."""
    return max(esc_min, need_lps / full_lps)


def build() -> dict:
    bom = bom_rows()
    missing = classify(bom)
    base = printed_items() + nacelle_items() + station_items(bom) + gap_items()
    payload = Item("Mission payload 8 oz", "PAYLOAD", PAYLOAD_G, PAYLOAD_ST[0], None,
                   PAYLOAD_ST[1], "PAYLOAD")
    configs = {
        "hover_4000": base + [battery_item("BATT-6S-4000", bom)],
        "cargo_2800_payload": base + [battery_item("BATT-6S-2800", bom), payload],
        "heaviest_4000_payload": base + [battery_item("BATT-6S-4000", bom), payload],
        # The published battery arrangement.  The three configurations above keep the
        # retired single cargo pack so that their consumers do not change silently; the
        # owner decides when this one becomes the headline (root WBS, twin tray BOM item).
        "hover_twin_2200": base + twin_pack_items(),
    }
    thrust = THRUST_PER_FAN_GF * N_FANS * TANDEM_FACTOR
    result: dict[str, Any] = {"unclassified": missing, "thrust_gf": thrust, "configs": {},
                              "cooling_airflow": dict(COOLING_AIRFLOW)}
    ca = result["cooling_airflow"]
    pairs = zip(ca["need_lps"]["avg_chin_3000mm2"], ca["full_throttle_lps"])
    ca["idle_throttle"] = [round(cooling_idle_throttle(n, f), 3) for n, f in pairs]
    for name, items in configs.items():
        p = properties(items)
        p["T_W"] = thrust / p["mass_g"]
        result["configs"][name] = p
    by_kind: dict[str, float] = {}
    for it in configs["hover_4000"]:
        by_kind[it.kind] = by_kind.get(it.kind, 0.0) + it.m
    # The ONE pitch inertia every plan-002 tool takes (TEDF-01, 2026-11-17): about the CG, about
    # hull X, in the published twin-pack configuration.  Replaces the ASSUMED 225 lbm.in^2.
    pp = result["configs"][PITCH_INERTIA_CONFIG]
    result["pitch_inertia"] = {
        "config": PITCH_INERTIA_CONFIG,
        "I_kg_m2": pp["I_pitch_gmm2"] * 1e-9,
        "I_lbm_in2": pp["I_pitch_gmm2"] * LBM_PER_G / 25.4 ** 2,
        "k_pitch_in": pp["k_pitch_mm"] / 25.4,
    }
    result["subtotals_hover_g"] = by_kind
    result["nacelle_printed_unit_g"] = {k: round(v, 2)
                                        for k, v in nac64.printed_by_ref().items()}
    result["rows_hover"] = [
        {"name": i.name, "ref": i.ref, "kind": i.kind, "mass_g": round(i.m, 2),
         "cg": [round(c, 1) for c in i.cg], "source": i.src}
        for i in configs["hover_4000"]]
    return result


def report(r: dict) -> None:
    print("Serenity UAV -- bottom-up AUW / CG / pitch inertia ledger")
    print(f"{'Item':52} {'g':>8} {'Y mm':>7} {'Z mm':>6}  source")
    for row in sorted(r["rows_hover"], key=lambda x: -x["mass_g"]):
        print(f"{row['name'][:52]:52} {row['mass_g']:8.1f} {row['cg'][1]:7.1f} "
              f"{row['cg'][2]:6.1f}  {row['source'][:70]}")
    print("\nSubtotals (hover config):")
    for k, v in sorted(r["subtotals_hover_g"].items(), key=lambda kv: -kv[1]):
        print(f"  {k:8} {v:8.1f} g  ({v * LBM_PER_G:5.2f} lbm)")
    print(f"\nThrust: {N_FANS} x {THRUST_PER_FAN_GF:.0f} gf x tandem {TANDEM_FACTOR} (CFD) = "
          f"{r['thrust_gf']:.0f} gf ({r['thrust_gf'] * LBM_PER_G:.2f} lbf) [REF-EDF-003]")
    for name, p in r["configs"].items():
        x, y, z = p["cg"]
        print(f"  {name:24} AUW {p['mass_g']:7.0f} g ({p['mass_g'] * LBM_PER_G:5.2f} lbm)  "
              f"CG X {x:7.1f} Y {y:+6.1f} Z {z:5.1f} mm  k_pitch {p['k_pitch_mm']:5.1f} mm "
              f"({p['k_pitch_mm'] / 25.4:4.2f} in)  T/W {p['T_W']:.2f}"
              f"{'' if p['T_W'] >= T_W_FLOOR else '  ** BELOW ' + str(T_W_FLOOR) + ' **'}")
    print(f"  hover thrust line (tilt pivot) Y +{PIVOT['port'][1]:.1f} mm; "
          f"CG offset {r['configs']['hover_4000']['cg'][1] - PIVOT['port'][1]:+.1f} mm "
          f"(hover_4000: retired single cargo pack)")
    print(f"  CG offset {r['configs']['hover_twin_2200']['cg'][1] - PIVOT['port'][1]:+.1f} mm "
          f"(hover_twin_2200: two cells in the published twin tray)")
    pi = r["pitch_inertia"]
    print(f"  pitch inertia ({pi['config']}, about the CG): {pi['I_lbm_in2']:.0f} lbm.in^2 "
          f"({pi['I_kg_m2']:.4f} kg.m^2), k {pi['k_pitch_in']:.2f} in")
    ca = r["cooling_airflow"]
    print(f"\nCooling airflow ({ca['status']}):")
    for case, (plain, louv) in ca["need_lps"].items():
        print(f"  {case:20} {plain * CFM_PER_LPS:6.1f} cfm ({plain:5.1f} L/s) plain ramp; "
              f"{louv * CFM_PER_LPS:6.1f} cfm ({louv:5.1f} L/s) louvred")
    print(f"  governing node {ca['governing_node']}; idle throttle "
          f"{ca['idle_throttle'][0]:.0%} plain / {ca['idle_throttle'][1]:.0%} louvred")
    if r["unclassified"]:
        print("\nUNCLASSIFIED airborne BOM rows (Qty > 0):")
        for ref in r["unclassified"]:
            print("  ", ref)


def _round(v: object) -> object:
    """Round floats to 6 decimals, recursively.

    The mesh volumes behind the ledger (trimesh/manifold3d) differ in the last bits between machines
    and library builds, so an exact text compare made --check fail with no real mass change
    (2026-11-16: every diff was below 1e-9 g). 1e-6 of a gram or millimetre is far below any
    quantity the ledger is used for.
    """
    if isinstance(v, float):
        return round(v, 6)
    if isinstance(v, dict):
        return {k: _round(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [_round(x) for x in v]
    return v


def strip(r: dict) -> dict:
    out = {k: v for k, v in r.items() if k != "rows_hover"} | {
        "rows_hover": r["rows_hover"]}
    return _round(out)  # type: ignore[return-value]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--write", action="store_true", help=f"store {OUT_JSON.name}")
    g.add_argument("--check", action="store_true", help="fail if the stored file is stale")
    args = ap.parse_args(argv)
    os.chdir(REPO)
    r = build()
    report(r)
    if r["unclassified"]:
        print("\nRESULT: FAIL -- classify every airborne BOM row first")
        return 2
    text = json.dumps(strip(r), indent=1, sort_keys=True) + "\n"
    if args.write:
        OUT_JSON.write_text(text, encoding="utf-8")
        print(f"\nwrote {OUT_JSON.relative_to(REPO)}")
    elif args.check:
        if not OUT_JSON.exists() or OUT_JSON.read_text(encoding="utf-8") != text:
            print(f"\nRESULT: FAIL -- {OUT_JSON.relative_to(REPO)} is stale; run --write")
            return 2
    print("\nRESULT: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
