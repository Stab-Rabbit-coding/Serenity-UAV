#!/usr/bin/env python3
# ============================================================================
# HULL-FRAME COORDINATE STANDARD - Rev R1 (2026-06-11).  See CLAUDE.md.
#   Hull frame (canonical for ALL design artifacts): X = +port (left),
#   Y = +aft (back), Z = +dorsal (up); origin = SerenityAssembly.FCStd
#   world origin.  Primary-component STLs published to airframe/stls/
#   are stored directly in hull frame, baked by tools/bake_hull_frame.py
#   (marker 'SerenityUAV HULL-FRAME R1' in the binary STL header).
#   NEVER re-bake a mesh derived from an already-baked file.
#   This file:
#     Generates part-local print meshes centred on their own origins.
#     Hull-frame placements VERIFY pending (serenity_assembly.py).
# ============================================================================
"""
generate_cargo_mounts.py
Generate STL files for all Serenity UAV cargo handling equipment mounts.

Components generated (all to thingverse-serenity/files-hollowed-18in/):
    cargo_winch_pedestal_port.stl   -- Port bearing pocket + STS3032 ear posts (PA12-CF, 1)
    cargo_winch_pedestal_stbd.stl   -- Stbd bearing pocket + pawl pivot, spring seat, solenoid
                                       and the hook pocket (tools/cargo_hook_stow_fit.py)
                                        saddle (PA12-CF, 1)
    cargo_winch_spool_r2.stl        -- Drum, free on the steel tube, held by the clutch (PA12-CF, 1)
    cargo_winch_ratchet_ring.stl    -- 24-tooth ring, pinned to the tube (PA12-CF, 1)
    cargo_winch_pressure_plate.stl  -- Clutch plate, dogged to the collar (PA12-CF, 1)
    cargo_winch_clutch_collar.stl   -- Spring collar, pinned to the tube (PA12-CF, 1)
    cargo_winch_pawl.stl            -- Ratchet pawl, locks only (PA12-CF, print 1)
    cargo_winch_dog_coupler.stl     -- Lost-motion servo-to-tube dog (PA12-CF, print 1)
    cargo_winch_fairlead.stl        -- Fairlead and hook socket (PA12-CF20, print 1)
    cargo_door_servo_bracket.stl    -- SG90 bracket, clamshell door actuator (CF-PETG, print 1)
    cargo_release_servo_bracket.stl -- SG90 bracket, payload release (CF-PETG, print 1)
    cargo_drv8833_tray.stl          -- DRV8833 H-bridge PCB tray (PETG, print 1)
    cargo_cradle_autolatch.stl      -- Payload auto-latch retrieval cradle (PETG, print 1)
    cargo_gps_retention_ring.stl    -- GPS antenna retention ring (PETG, print 2)
    cargo_fpv_bezel.stl             -- FPV camera retention bezel (PETG, print 1)

Print specifications (CLAUDE.md fabrication standards):
    CF-PETG structural: 0.15 mm layer height, 4 perimeters, >= 40 % infill
    PETG non-structural: 0.15 mm layer height, 4 perimeters, 25 % infill

Design references:
    SPT5425LV servo (2026-08-02 fleet standardisation, supersedes STS3215):
        40.5 x 20 x 40.5 mm body, ~57 g -- REFERENCES.md REF-SENSOR-013
        (manufacturer product page + servodatabase.com independent listing).
        Converted with LibreServo v2 (REF-SENSOR-014); rotation-limiting pin
        removed. This RESOLVES the case-envelope gate that previously blocked
        make_winch_pedestal_port() under the STS3215 selection (its scanned/
        CID-encoded datasheet could not be text-extracted) -- envelope is now
        a published COTS figure.  Stall current is still NOT published by
        either source above; do not assume a value for RAIL-2 sizing.
        See docs/CARGO_WINCH_SPECIFICATION.md section 3.1 (Rev C).
    Winch shaft (2026-12-26): 3/8 in x 0.035 in wall 304 tube, turning in one R1038ZZ
        (3/8 x 5/8 x 5/32 in) in each pedestal.  It replaces the fixed 4 mm axle, whose port
        clamp was cut away by the bore that lets the coaxial servo through.
    SG90 servo: 22.8 x 12.2 x 23.0 mm body, 27.9 mm mount hole c/c, M2 mount holes.
        Control board: OpenServoCore "OSC SG90 M007" swap board (10 x 12.5 mm,
        replaces the SG90 factory PCB in place) -- REFERENCES.md REF-SENSOR-015.
        ⚠ Upstream project status is "in active development, nothing here is
        shippable yet" (hardware validated to rev B only) -- do not procure in
        flight-article quantity until upstream reaches a shippable release.
    DRV8833 carrier PCB: 26 x 23 mm nominal (generic breakout or SparkFun ROB-14450)
    Dyneema SK75 0.5 mm braid: OD 0.5 mm, min break load >= 100 N (Lankhorst Euronete)
    u-blox ANN-MB-00 GPS patch antenna: 35 mm OD circular (data sheet rev 1.0)
    Cargo shell GPS mount params (cargo_sect_shell24.scad):
        GPS_M2_BC_R = 22.0 mm, GPS_RECESS_D = 36.0 mm, GPS_M2_D = 2.4 mm
    Cargo shell FPV mount params (cargo_sect_shell24.scad):
        FPV_BEZ_W = 29.0 mm, FPV_APER_D = 16.0 mm, FPV_M2_S = 14.0 mm
    Ruthex RX-M3x5.7 heat-set insert: bore 4.0 mm, OD 5.7 mm (reference only)
    DIN 7991 M2 flathead countersink: 90 deg included angle, OD 4.5 mm at M2

Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP
License: CC BY 4.0 -- creativecommons.org/licenses/by/4.0
Year:    2026

Run:
    python3 serenity/stl/generate_cargo_mounts.py
Verify Z-range and dimensions in console output before committing STLs.
"""

import math
import os
import sys
from functools import lru_cache

import numpy as np
import trimesh
import trimesh.transformations as tft

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
OUT_DIR = SCRIPT_DIR

# ---------------------------------------------------------------------------
# Transform helpers
# ---------------------------------------------------------------------------


def _T(dx=0.0, dy=0.0, dz=0.0):
    """4x4 translation matrix."""
    m = np.eye(4)
    m[0, 3] = dx
    m[1, 3] = dy
    m[2, 3] = dz
    return m


def _Rx(deg):
    """4x4 rotation about X axis."""
    return tft.rotation_matrix(math.radians(deg), [1, 0, 0])


def _Ry(deg):
    """4x4 rotation about Y axis."""
    return tft.rotation_matrix(math.radians(deg), [0, 1, 0])


def _Rz(deg):
    """4x4 rotation about Z axis."""
    return tft.rotation_matrix(math.radians(deg), [0, 0, 1])


def moved(mesh, *transforms):
    """Return a copy of mesh with each transform applied in sequence."""
    m = mesh.copy()
    for t in transforms:
        m.apply_transform(t)
    return m


# ---------------------------------------------------------------------------
# Geometry primitives (all centered at origin unless otherwise noted)
# ---------------------------------------------------------------------------


def box(lx, ly, lz):
    """Axis-aligned box, centered at origin."""
    return trimesh.creation.box([lx, ly, lz])


def cyl(r, h, sections=64):
    """Cylinder along Z, centered at origin (Z = -h/2 .. h/2)."""
    return trimesh.creation.cylinder(r, h, sections=sections)


def cyl_x(r, h, sections=64):
    """Cylinder along X axis, centered at origin (X = -h/2 .. h/2)."""
    return moved(cyl(r, h, sections), _Ry(90))


def cyl_y(r, h, sections=64):
    """Cylinder along Y axis, centered at origin (Y = -h/2 .. h/2)."""
    return moved(cyl(r, h, sections), _Rx(90))


def bsub(base, *cutters):
    """Boolean difference: base minus each cutter in sequence."""
    result = base
    for c in cutters:
        result = trimesh.boolean.difference([result, c], engine="manifold")
    return result


def bunion(*meshes):
    """Boolean union of all meshes."""
    if len(meshes) == 1:
        return meshes[0]
    result = meshes[0]
    for m in meshes[1:]:
        result = trimesh.boolean.union([result, m], engine="manifold")
    return result


def intersect(a, b):
    """Boolean intersection of two meshes."""
    return trimesh.boolean.intersection([a, b], engine="manifold")


# ---------------------------------------------------------------------------
# Output helper
# ---------------------------------------------------------------------------


def save(mesh, filename):
    """Export mesh to OUT_DIR and print verification data."""
    path = os.path.join(OUT_DIR, filename)
    mesh.export(path)
    b = mesh.bounds
    dims = b[1] - b[0]
    print(
        f"  {filename}: "
        f"{dims[0]:.1f} x {dims[1]:.1f} x {dims[2]:.1f} mm  "
        f"Z = {b[0][2]:.2f} .. {b[1][2]:.2f}  "
        f"faces = {len(mesh.faces)}  "
        f"watertight = {mesh.is_watertight}"
    )


# ===========================================================================
# Part generators
# ===========================================================================


def _superseded(part, replacement, reason):
    """Raise for a Rev P/Q/R winch part retired by the bus-servo winch conversion."""
    raise NotImplementedError(
        f"{part} is SUPERSEDED by {replacement}. {reason} "
        "See docs/CARGO_WINCH_SPECIFICATION.md Rev B section 2."
    )


def make_motor_mount():
    """
    SUPERSEDED (Rev S, 2026-07-27) -- do not regenerate.

    The Rev P/Q/R bracket clamped an N20 gearmotor to the gondola ceiling and
    hung the spool off the motor's 3 mm output shaft.  That cantilever put the
    full line load on the N20's sintered output bushing: 8.0 N at 11 mm =
    0.088 N.m, and 20 N at the 2.5 g cargo dynamic factor -- far beyond a
    locating bushing's side-load capacity.  The failure mode is a seized winch
    with a payload hanging under the aircraft.

    Replaced by a two-pedestal support (make_winch_pedestal_port/_stbd) that
    carries the spool on its own bearings at BOTH ends, with the winch servo
    (SPT5425LV + LibreServo v2 as of the 2026-08-02 fleet standardisation,
    was STS3215 under Rev B) transmitting torque only through a lost-motion
    dog coupler.
    """
    _superseded(
        "cargo_winch_motor_mount.stl",
        "cargo_winch_pedestal_port.stl + cargo_winch_pedestal_stbd.stl",
        "The N20 cantilever mount violates the both-ends spool-support requirement.",
    )


def make_winch_spool():
    """
    SUPERSEDED (Rev S, 2026-07-27) -- do not regenerate.

    Two features tie the Rev P/Q/R spool to the retired design:
      * a 3.15 mm D-bore + M2 set-screw, which exist only to hang the drum on
        the N20 output shaft; and
      * a tangential Dyneema anchor slot, which permanently ties the line to
        the drum and so defeats the overload line-shed requirement.

    Replaced by make_winch_spool_r2(): same core OD 20 mm / usable width 18 mm
    / flange OD 26 mm (line capacity unchanged), but with twin MR84ZZ
    counterbores, an integral 24-tooth ratchet ring, and NO anchor slot.
    """
    _superseded(
        "cargo_winch_spool.stl",
        "cargo_winch_spool_r2.stl",
        "The N20 D-bore and the Dyneema anchor slot both belong to the retired design.",
    )


# ---------------------------------------------------------------------------
# Rev S winch train (SPT5425LV/LibreServo v2 + both-ends spool support +
# safety ratchet).  Servo updated 2026-08-02 (was STS3215 under Rev B).
#
# IMPLEMENTED 2026-12-19 (Theme H S7) from docs/CARGO_WINCH_SPECIFICATION.md Rev C1
# sections 3.2-3.6 and 3.10.3, with the stack positions of tools/winch_packaging_fit.py and
# the station of tools/cargo_duct_layout_fit.py (owner Brief H1, H1-B: the whole stack mounts
# on the belly service panel at Y 356.5, fairlead under the tilt pivot).  Part-local frames:
# X along the axle (+port), Z up, origin on the axle at the spool centre, panel face at
# Z = -WINCH_AXLE_H.  Flight material is now FDM PA12-CF20 (OD-26/27), not CF-PETG.
# Every value not in the spec is marked ASSUMED below.
# ---------------------------------------------------------------------------

WINCH_AXLE_H = 30.0         # axle above the panel face (hull_datums: axle Z 112, panel 82)
# --- one-clutch winch (owner 2026-12-26, Brief S7-PAWL C).  All X stations: part frame, mm ---
TUBE_OD, TUBE_ID = 9.525, 7.747                     # 3/8 in x 0.035 in wall 304 tube
TUBE_X = (-19.0, 26.0)
BORE_R = TUBE_OD / 2 + 0.1                          # printed bores that slide on the tube
BRG_OD, BRG_W = 15.875, 3.967                       # R1038ZZ, 5/8 x 5/32 in
BRG_POCKET_R, BRG_SHOULDER_R = 8.0, 6.0             # pocket slip fit; positive-stop shoulder
BRG_POCKET = 4.3                                    # pocket depth from the inboard face
RACE_R = 5.5                                        # boss that touches the inner race only
PIN_D, PIN_L = 1.588, 19.05                         # 1/16 x 3/4 in cross pins
PIN_X = (-13.2, 17.4)                               # ring pin, collar pin
PIN_SLOT_R = 9.7                                    # closed slot: the pin cannot work out
DRUM_R, DRUM_W = 10.0, 15.6                         # 13.2 mm needed for 59 in of line
LINING_T, LINING_R0, LINING_R1 = 0.5, 9.7, 12.8     # 0.020 in sheet, bonded to the drum
PLATE_T, SPRING_GAP, COLLAR_T = 2.0, 2.2, 3.6
DOG_W, DOG_R0, DOG_R1 = 4.0, 9.6, 12.6              # collar dogs in the plate's notches
FLANGE_R, FLANGE_T = 13.0, 2.0                      # spec 3.3
RING_R_TIP, RING_TOOTH_H, RING_W, RING_N = 15.0, 2.0, 3.0, 24   # spec 3.4
RING_X = (-14.0, -11.0)
RAMP_DEG, LOCK_FACE_DEG = 30.0, -10.0               # - pulls the pawl in: it locks, never cams
PAWL_AZ_DEG, R_CONTACT, PAWL_STRUT = -20.0, 14.0, 18.0   # tooth contact azimuth, radius, strut
PIVOT_CLR_R = 1.15                                  # #2-56 screw (0.086 in)
# Spool angle (3.7.3): ring magnet, magnetised across its diameter, in the drum's port face; the
# fleet encoder board ENC-NACELLE-1 (7 x 14 mm, chip 6.1 mm from the hole end) stands below the drum
MAG_OD, MAG_ID, MAG_L = 16.0, 10.0, 5.0             # to be sourced (special order)
ENC_BOARD = (5.3, 6.1)                              # X faces, chip side to port
ENC_Y, ENC_Z = 4.0, -16.0                           # chip center
ENC_POST_T, ENC_HOLE_DY, ENC_HOLE_DZ = 4.3, -4.3, 2.1   # holes from the chip center
PILOT_R = 0.9                                       # #2-56 brass screw into the print
PED_T_PORT, PED_T_STBD = 6.0, 9.5                   # winch_packaging_fit stack widths
PED_Y = 24.0                                        # ASSUMED pedestal length along Y
PED_FOOT_T, PED_FOOT_Y = 4.0, 40.0                  # ASSUMED foot on the panel, through-bolted
M3_CLR = 3.4                                        # M3 clearance (through-bolt, FM3)
KEEPER_TOP_Z = 16.0                                 # FM4 bar seat, axle frame (ring tip R 15)
KEEPER_POST_Y0, KEEPER_POST_Y1 = 5.0, 11.5          # post aft of the clamp split (Y +-0.5)
KEEPER_POST_X = 6.5                                 # 1.6 mm wall (winch_hardware_sizing.py)
KEEPER_INSERT_D, KEEPER_INSERT_L = 3.25, 4.75       # #2-56 x 0.157 in, McMaster 94459A240
PED_TOP = 10.5                                      # above the axle; 2.5 mm over the pocket
# Pawl spring (0.180 in OD, 0.342 in installed) in a blind pocket; shims at its closed end (FM5)
SPRING_POCKET_D, SPRING_POCKET_L, SPRING_LEN, SPRING_Z = 5.1, 2.0, 8.7, 6.5
# REF-SENSOR-071 STS3032: X shaft, Y ears, Z thick; 4 x D2.5 ear holes, ears 20.5-22 mm up.
# The 8.21 and 19.79 mm on the outline drawing run from the output to the ear HOLES (28 mm apart);
# the ear ends are 2 mm farther out.  Corrected 2027-01-02: the ears had been drawn 2 mm aft.
SERVO_ENV = (31.9, 32.0, 12.0)
SERVO_Y0 = -10.21
SERVO_EAR_Y = (-8.21, 19.79)                        # ear holes, from the output axis
SERVO_EAR_Z = 3.5                                   # +-; SCALED from the drawing, measure one
SERVO_EAR_X = 34.9                                  # inboard face of the ears
SERVO_BODY = (29.4, 56.9, -5.71, 17.29)             # X, Y
SERVO_POST_W = 2.45                                 # ear hole to post side, beside the body
SOL_W, SOL_L = 12.0, 20.5                           # Adafruit 2776 body, UNVERIFIED drawing
SOL_SHAFT_R, SOL_SHAFT = 1.5, 4.3                   # ASSUMED: 29.1 mm overall, both ends alike
LINK_D = 1.2                                        # 0.032 in lockwire loop, 0.047 in hole
SOL_FACE_Y, SOL_Z, SOL_X = 24.5, -3.9, -18.0        # plunger pulls the pawl's lug aft
SPLINE_BORE_D = 4.95                                # REF-SENSOR-071 6-9: 25T, OD 4.95 mm
SPLINE_X = (25.0, 28.4)                             # REF-SENSOR-071 9: 3.4 mm spline
DOG_EAR_W, DOG_SLOT_W = 2.4, 2.9                    # coupler ears in the tube's end slots
HORN_SCREW_R = 1.25                                 # M2.3 x 5 horn screw, 6-13
# Fairlead = socket that keeps the retracted cargo hook shut (owner 2026-12-27).  Heights are above
# the belly skin's OUTSIDE face; profile agreed with tools/cargo_hook_fit.py.
SOCK_MOUTH_R, SOCK_BORE_R = 11.32, 5.70
SOCK_CONE_DEG, SOCK_CONE_H, SOCK_BORE_H = 40.0, 6.70, 17.9
SOCK_WALL, SOCK_LIP_R = 1.6, 3.0                    # lip for the line, above the straight bore
SOCK_TAB_T, SOCK_TAB_R = 2.0, 4.5                   # tabs lie on the panel's inside face
SOCK_SKIN_T = 2.0                                   # belly panel skin
SOCK_SCREWS = ((-13.0, -10.9), (13.0, -10.9), (-5.0, 16.4))     # #4-40, clear of the winch feet
NO4_CLR = 3.264                                     # #4 close clearance, 0.1285 in
FAIRLEAD_DY = 17.1                                  # drum axle Y 356.5 aft of the pivot, Y 339.4
SOCK_FOOT_CLR = 1.0                                 # gap to the starboard winch foot


def disc_x(r, x0, x1, bore=0.0):
    """Disc or ring along X between two stations."""
    d = moved(cyl_x(r, x1 - x0), _T((x0 + x1) / 2))
    return bsub(d, moved(cyl_x(bore, x1 - x0 + 2.0), _T((x0 + x1) / 2))) if bore else d


def block(x0, x1, y0, y1, z0, z1):
    """Box between stations."""
    return moved(box(x1 - x0, y1 - y0, z1 - z0),
                 _T((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))


def prism_x(poly, x0, x1):
    """Extrude a (Y, Z) outline along X."""
    m = trimesh.creation.extrude_polygon(poly, x1 - x0)
    m.apply_transform(np.array([[0, 0, 1, x0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]]))
    return m


def _uv(u, v):
    """(Y, Z) of a point u out along the tooth-contact radius and v along its tangent."""
    a = math.radians(PAWL_AZ_DEG)
    return (u * math.cos(a) - v * math.sin(a), u * math.sin(a) + v * math.cos(a))


PAWL_PIVOT = _uv(R_CONTACT, PAWL_STRUT)      # on the tangent: the strut takes the load end-on


def ring_profile():
    """(Y, Z) outline of the ratchet ring: 24 teeth, 30 deg ramp, locking face undercut."""
    from shapely.geometry import Polygon
    rt, rr = RING_R_TIP, RING_R_TIP - RING_TOOTH_H
    pts = []
    for k in range(RING_N):
        a = math.radians(PAWL_AZ_DEG) + 2 * math.pi * k / RING_N
        b = a + math.tan(math.radians(LOCK_FACE_DEG)) * RING_TOOTH_H / rr
        c = a + 2 * math.pi / RING_N - RING_TOOTH_H / math.tan(math.radians(RAMP_DEG)) / rr
        pts += [(rt * math.cos(a), rt * math.sin(a)), (rr * math.cos(b), rr * math.sin(b)),
                (rr * math.cos(c), rr * math.sin(c))]
    return Polygon(pts).buffer(0)


def pawl_profile():
    """(Y, Z) outline of the pawl, seated: nose, arm outside the tooth tips, pivot eye."""
    from shapely.geometry import Point, Polygon
    from shapely.ops import unary_union
    t = math.tan(math.radians(LOCK_FACE_DEG))
    nose = Polygon([_uv(13.4, 0.05 + 1.6 * t), _uv(16.0, 0.05 - 1.0 * t), _uv(16.0, 3.2),
                    _uv(15.0, 2.7), _uv(13.4, 0.7 + 1.6 * t)])
    arm = Polygon([_uv(15.6, 0.05), _uv(19.6, 0.05), _uv(19.6, 13.0), _uv(16.0, 20.0),
                   _uv(12.0, 17.0), _uv(15.6, 8.0)])
    eye = Point(PAWL_PIVOT).buffer(3.0)
    return unary_union([nose, arm, eye]).difference(Point(PAWL_PIVOT).buffer(PIVOT_CLR_R))


def _arm_back():
    """Y of the arm's aft face at the spring height."""
    from shapely.geometry import LineString
    return LineString([(0, SPRING_Z), (60, SPRING_Z)]).intersection(pawl_profile()).bounds[2]


def make_winch_spool_r2():
    """Drum and two flanges, free to turn on the steel tube and held only by the clutch; ring magnet
    pocket in the port face, closed by the pressure plate (3.7.3); no anchor slot (3.6)."""
    h = DRUM_W / 2
    body = bunion(disc_x(DRUM_R, -h - 0.1, h + 0.1), disc_x(FLANGE_R, -h - FLANGE_T, -h),
                  disc_x(FLANGE_R, h, h + FLANGE_T))
    mag = disc_x(MAG_OD / 2 + 0.05, h + FLANGE_T - MAG_L - 0.1, h + FLANGE_T + 1.0)
    return bsub(body, cyl_x(BORE_R, 60.0), mag)


def _pin_slot(x_pin, sense):
    """Blind slot for a cross pin, open toward sense * X, its floor against the pin."""
    x0, x1 = x_pin - sense * PIN_D / 2, x_pin + sense * 6.0
    return block(min(x0, x1), max(x0, x1), -PIN_D / 2 - 0.1, PIN_D / 2 + 0.1,
                 -PIN_SLOT_R, PIN_SLOT_R)


STACK_HALF = DRUM_W / 2 + FLANGE_T + LINING_T        # outer faces of the linings


def make_winch_ratchet_ring():
    """Ratchet ring and stbd clutch face.  The clutch springs push it onto a cross pin that sits in
    a closed slot: torque key, axial stop and pin retention in one."""
    ring = prism_x(ring_profile(), *RING_X)
    body = bunion(ring, disc_x(FLANGE_R, RING_X[1] - 0.1, -STACK_HALF),
                  disc_x(RACE_R, RING_X[0] - 0.7, RING_X[0] + 0.1))
    return bsub(body, cyl_x(BORE_R, 60.0), _pin_slot(PIN_X[0], -1))


def _dogs(x0, x1, r0, r1, w):
    return [block(x0, x1, min(s * r0, s * r1), max(s * r0, s * r1), -w / 2, w / 2)
            for s in (-1, 1)]


PLATE_X = (STACK_HALF, STACK_HALF + PLATE_T)
COLLAR_X = (PLATE_X[1] + SPRING_GAP, PLATE_X[1] + SPRING_GAP + COLLAR_T)


def make_winch_pressure_plate():
    """Port clutch face: slides on the tube, turned by the collar's two dogs."""
    return bsub(disc_x(FLANGE_R, *PLATE_X, BORE_R),
                *_dogs(PLATE_X[0] + 0.5, PLATE_X[1] + 1.0, DOG_R0 - 0.3, FLANGE_R + 1.0,
                       DOG_W + 0.6))


def make_winch_clutch_collar():
    """Spring seat, held on the tube by the second trapped cross pin."""
    body = bunion(disc_x(FLANGE_R, *COLLAR_X), disc_x(RACE_R, COLLAR_X[1] - 0.1, COLLAR_X[1] + 0.8),
                  *_dogs(PLATE_X[0] + 0.8, COLLAR_X[0] + 0.1, DOG_R0, DOG_R1, DOG_W))
    return bsub(body, cyl_x(BORE_R, 60.0), _pin_slot(PIN_X[1], 1))


def _pedestal_block(t, x_c):
    """Upright with a bearing pocket open inboard and a positive-stop shoulder outboard of it, the
    keeper-bar post, and a foot with two M3 through-bolt holes (FM3 backing plate outside)."""
    up_h = WINCH_AXLE_H + PED_TOP
    up = moved(box(t, PED_Y, up_h), _T(x_c, 0, -WINCH_AXLE_H + up_h / 2))
    foot = moved(box(t + 8.0, PED_FOOT_Y, PED_FOOT_T),
                 _T(x_c, 0, -WINCH_AXLE_H + PED_FOOT_T / 2))
    # FM4 keeper-bar post (2026-12-26): top at axle +16 (1 mm over the ratchet ring tip); #2-56
    # heat-set insert pocket from the top (KEEPER_INSERT_*)
    # inboard faces stay flush; the difference in width is taken outboard
    side = 1 if x_c > 0 else -1
    post_x = x_c + (KEEPER_POST_X - t) / 2 * side
    post = moved(box(KEEPER_POST_X, KEEPER_POST_Y1 - KEEPER_POST_Y0, KEEPER_TOP_Z - PED_TOP + 1.0),
                 _T(post_x, (KEEPER_POST_Y0 + KEEPER_POST_Y1) / 2,
                    (KEEPER_TOP_Z + PED_TOP - 1.0) / 2))
    body = bunion(up, foot, post)
    insert = moved(cyl(KEEPER_INSERT_D / 2, KEEPER_INSERT_L * 2),
                   _T(post_x, (KEEPER_POST_Y0 + KEEPER_POST_Y1) / 2, KEEPER_TOP_Z))
    inboard = x_c - side * t / 2
    pocket = moved(cyl_x(BRG_POCKET_R, BRG_POCKET * 2), _T(inboard))
    through = moved(cyl_x(BRG_SHOULDER_R, t + 2.0), _T(x_c))
    bolts = [moved(cyl(M3_CLR / 2, PED_FOOT_T + 2.0),
                   _T(x_c, sy * (PED_FOOT_Y / 2 - 5.0), -WINCH_AXLE_H + PED_FOOT_T / 2))
             for sy in (-1, 1)]
    return bsub(body, pocket, through, insert, *bolts)


def make_winch_pedestal_port():
    """Port pedestal (X 19..25) with two posts (X 25..34.9) that hold the STS3032 by its ears
    [REF-SENSOR-071], coaxial with the tube.  The coupler passes through the shoulder bore.

    Redrawn 2027-01-02.  The cradle before it stood on a skirt out to X 56.9, past the belly
    panel's edge (X 39.5): it cut into the hull's port wall, and the panel could not come out.
    Nothing outboard of X 25.5 may now reach below the servo (Z -6)."""
    ped = _pedestal_block(PED_T_PORT, 22.0)
    half, w = SERVO_ENV[2] / 2, SERVO_POST_W
    # the free side is wider; the fore one stops short of the panel receptacle at hull Y 330
    fore = (SERVO_EAR_Y[0] - w - 0.8, SERVO_EAR_Y[0] + w)
    aft = (SERVO_EAR_Y[1] - w, SERVO_EAR_Y[1] + w + 0.8)
    posts = [block(24.0, SERVO_EAR_X, *y, -half, half) for y in (fore, aft)]
    # the upright runs aft to carry the aft post, on a 45 deg underside that prints unsupported
    drop = aft[1] - PED_Y / 2
    wing = trimesh.convex.convex_hull(np.array([
        (x, y, z) for x in (19.0, 25.0) for y, z in (
            (PED_Y / 2 - 1.0, half), (aft[1], half), (aft[1], -half),
            (PED_Y / 2 - 1.0, -half - drop - 1.0))]))
    pilots = [moved(cyl_x(PILOT_R, 9.0), _T(SERVO_EAR_X - 4.0, y, z * SERVO_EAR_Z))
              for y in SERVO_EAR_Y for z in (-1, 1)]
    # encoder post under the drum, tied to the pedestal foot; the board screws to its port face
    xb, zb = ENC_BOARD[0], -WINCH_AXLE_H
    post = bunion(block(xb - ENC_POST_T, xb, ENC_Y - 6.3, ENC_Y + 7.9, zb, ENC_Z + 4.2),
                  block(xb - ENC_POST_T, 16.0, ENC_Y - 6.3, ENC_Y + 7.9, zb, zb + 2.5))
    holes = [moved(cyl_x(PILOT_R, 12.0), _T(xb, ENC_Y + ENC_HOLE_DY, ENC_Z + s * ENC_HOLE_DZ))
             for s in (-1, 1)]
    bore = moved(cyl_x(BRG_SHOULDER_R, 20.0), _T(32.0))             # coupler
    return bsub(bunion(ped, wing, *posts, bsub(post, *holes)), bore, *pilots)


# Starboard foot with the hook pocket (owner, 2026-12-27: "Create a pocket in the bottom panel to
# hold the hook flat against the bottom of the aircraft when not in use").  The pocket's shape
# belongs to tools/cargo_hook_stow_fit.py.  The foot drops through a cutout in the belly panel,
# flush outside; its flange lies on the panel's inside face, so line pull seats it on the panel.
STOW_SCREWS = ((-23.0, -19.5), (-7.5, 10.0), (-33.5, 47.0), (-10.8, 48.0))   # #4-40, axle X, Y
STOW_FLANGE_T, STOW_FLANGE_W = 2.5, 5.0
STOW_PAD_R, STOW_POST_R = 4.6, 3.4                   # nut land; screw post at the claw end
STOW_CUT_GAP = 0.3                                   # panel cutout around the pocket, for sealant
PANEL_IN_X, PANEL_AFT_Y = -37.1, 408.0               # panel removal path; aft frame land
LAND_WIDE_X = -30.7                                  # 1 mm off the wide land, starboard screws
LAND_WIDE_Y = ((297.0, 329.0), (340.0, 372.0))
AXLE_Y, AXLE_Z = 356.5, 112.0                        # hull frame; hull_datums.WINCH_AXLE_Z


def _plan(x0, x1, y0, y1):
    import shapely.geometry as sg
    return sg.box(x0, y0, x1, y1)


def _prism(plan, z0, z1):
    parts = [p for p in getattr(plan, "geoms", [plan]) if p.area > 0.05]
    out = []
    for p in parts:
        m = trimesh.creation.extrude_polygon(p, z1 - z0)
        out.append(moved(m, _T(0, 0, z0)))
    return bunion(*out)


@lru_cache(maxsize=1)
def stow_pocket():
    """(tub, cutter, outside plan of the tub) in the axle frame."""
    sys.path.insert(0, os.path.join(PROJECT_ROOT, "..", "..", "tools"))
    import cargo_hook_stow_fit as stow
    from shapely.affinity import translate
    solid = stow.solids()
    place = _T(0, -AXLE_Y, stow.BELLY_Z - AXLE_Z)
    return (moved(solid["tub"], place), moved(solid["cutter"], place),
            translate(stow.footprint(), 0, -AXLE_Y))


def stow_flange_plan():
    """Flange on the panel's inside face, clear of the fairlead, the frame land, the port foot."""
    from shapely.geometry import LineString, Point
    from shapely.ops import unary_union
    _, _, foot = stow_pocket()
    line = (0.0, -FAIRLEAD_DY)
    keep_out = unary_union(
        [Point(line).buffer(_socket_outer(SOCK_SKIN_T) + SOCK_FOOT_CLR)]
        + [LineString([line, (x, line[1] + y)]).buffer(SOCK_TAB_R + 0.5) for x, y in SOCK_SCREWS]
        + [_plan(-60, LAND_WIDE_X, a - AXLE_Y, b - AXLE_Y) for a, b in LAND_WIDE_Y]
        + [_plan(12.7, 40, -20.3, 20.3), _plan(0.7, 16.3, -2.6, 12.2)])       # port foot, encoder
    plan = unary_union([foot.buffer(STOW_FLANGE_W)]
                       + [Point(p).buffer(STOW_PAD_R) for p in STOW_SCREWS]).buffer(3).buffer(-3)
    plan = plan.intersection(_plan(PANEL_IN_X, 12, -40, PANEL_AFT_Y - AXLE_Y)).difference(keep_out)
    return max(getattr(plan, "geoms", [plan]), key=lambda q: q.area)


def stow_panel_cutter():
    """What the belly panel loses to the foot: tub outline plus sealant gap, and the screw holes.
    Hull frame; the countersinks are cut from outside."""
    _, _, foot = stow_pocket()
    z0 = AXLE_Z - WINCH_AXLE_H - SOCK_SKIN_T
    holes = [moved(cyl(NO4_CLR / 2, 20.0), _T(x, y + AXLE_Y, z0)) for x, y in STOW_SCREWS]
    from shapely.affinity import translate
    import cargo_hook_stow_fit as stow
    plan = translate(foot, 0, AXLE_Y).union(stow.groove().buffer(stow.WALL))
    return bunion(_prism(plan.buffer(STOW_CUT_GAP), z0 - 5, z0 + 5), *holes)


def make_winch_pedestal_stbd():
    """Starboard pedestal: bearing pocket; a web aft to the pawl pivot, held on both sides (boss and
    cheek); the blind spring pocket with shims at its closed end (FM5); the solenoid saddle; and the
    hook pocket as its foot.  Four #4-40 through-screws: two in the flange, two up the corners of
    the pocket's claw end, nuts on top."""
    from shapely.geometry import Point
    from shapely.ops import unary_union
    tub, cutter, _ = stow_pocket()
    top = float(tub.bounds[1][2])
    face = -WINCH_AXLE_H
    py, pz = PAWL_PIVOT
    seat0 = _arm_back() + SPRING_LEN                   # closed end of the spring pocket
    front = seat0 - SPRING_POCKET_L
    posts = []
    for x, y in STOW_SCREWS[2:]:
        inward = x + (2.5 if x < -21.6 else -2.5)
        posts.append(_prism(unary_union([Point(x, y).buffer(STOW_POST_R), Point(inward, y).buffer(
            STOW_POST_R)]).convex_hull, face, top))
    body = bunion(
        intersect(_pedestal_block(PED_T_STBD, -24.0 + PED_T_STBD / 2),
                  block(-24.0, -24.0 + PED_T_STBD, -PED_Y / 2, PED_Y / 2, face, 40.0)),
        block(-19.0, -15.0, 8.0, seat0 + 3.0, face + 1.0, 11.0),                 # web
        moved(cyl_x(3.4, 6.0), _T(-17.5, py, pz)),                               # pivot boss
        block(-19.0, -15.0, 10.0, py + 2.0, 6.0, pz),
        block(-19.0, -8.2, front, seat0 + 3.0, SPRING_Z - 3.9, pz + 3.4),        # spring seat
        block(-10.7, -8.2, py, seat0 + 1.0, pz - 3.0, pz + 3.4),                 # cheek
        moved(cyl_x(3.4, 2.5), _T(-9.45, py, pz)),
        block(SOL_X - 8, SOL_X + 8, SOL_FACE_Y, SOL_FACE_Y + 20, face, SOL_Z + 1.0),
        _prism(stow_flange_plan(), face, face + STOW_FLANGE_T), tub, *posts)
    # the fairlead's cone passes the foot inside the panel's thickness
    cone = moved(cyl(_socket_outer(0.0) + 0.4, 4.0),
                 _T(0, -FAIRLEAD_DY, face - SOCK_SKIN_T))
    return bsub(
        body, cutter, cone,
        moved(cyl(_socket_outer(SOCK_SKIN_T) + SOCK_FOOT_CLR, 20.0),             # hook socket
              _T(0, -FAIRLEAD_DY, face)),
        moved(cyl_y(SPRING_POCKET_D / 2, 10.0), _T(-12.5, seat0 - 5.0, SPRING_Z)),
        moved(cyl_x(PIVOT_CLR_R, 20.0), _T(-14.35, py, pz)),
        block(SOL_X - SOL_W / 2 - 0.15, SOL_X + SOL_W / 2 + 0.15, SOL_FACE_Y - 0.1, SOL_FACE_Y + 26,
              SOL_Z - SOL_W / 2 - 0.15, SPRING_Z - 3.9),
        block(SOL_X - 6, SOL_X + 6, SOL_FACE_Y + 2, SOL_FACE_Y + 30, top,         # open aft
              SOL_Z - 8.0),
        block(-21, -14, 13.0, SOL_FACE_Y + 1, SOL_Z - 3.2, SOL_Z + 3.4),         # plunger path
        *[moved(cyl(NO4_CLR / 2, 60.0), _T(x, y, face)) for x, y in STOW_SCREWS])


def make_winch_pawl():
    """Strut pawl, in the winch frame, seated; a side lug takes the lockwire link to the plunger."""
    from shapely.geometry import Polygon
    z = SOL_Z
    lug = Polygon([(17.0, z - 2), (19.8, z - 2), (19.8, z + 2), (17.0, z + 2)])
    return bsub(bunion(prism_x(pawl_profile(), *RING_X), prism_x(lug, -19.8, RING_X[1] + 0.1)),
                moved(cyl(LINK_D / 2, 10.0), _T(SOL_X, 18.3, z)))


def make_winch_dog_coupler():
    """Lost-motion dog: a stub over the servo spline, inside the tube, with two ears in the tube's
    end slots (torque only).  The horn screw goes in through the tube bore."""
    ear_r = TUBE_OD / 2 - 0.06
    ears = intersect(disc_x(ear_r, 22.7, 26.4), block(22.7, 26.4, -6, 6, -DOG_EAR_W / 2,
                                                      DOG_EAR_W / 2))
    body = bunion(disc_x(TUBE_ID / 2 - 0.12, 22.5, 26.4), ears, disc_x(5.75, 26.3, 28.3))
    return bsub(body, disc_x(SPLINE_BORE_D / 2, SPLINE_X[0], SPLINE_X[1]),
                disc_x(HORN_SCREW_R, 22.0, 26.0), disc_x(2.25, 22.0, 23.6))


def winch_hardware():
    """Bought parts of the winch, in the winch frame, for the clash check (not printed)."""
    tube = bsub(disc_x(TUBE_OD / 2, *TUBE_X, TUBE_ID / 2),
                block(22.5, 27.0, -6, 6, -DOG_SLOT_W / 2, DOG_SLOT_W / 2),
                *[moved(cyl(PIN_D / 2, 30.0), _T(x)) for x in PIN_X])
    h = DRUM_W / 2 + FLANGE_T
    seat0 = _arm_back() + SPRING_LEN
    race = TUBE_OD / 2 + 0.02                          # keeps turned facets apart
    enc_holes = [(ENC_Y + ENC_HOLE_DY, ENC_Z + s * ENC_HOLE_DZ) for s in (-1, 1)]
    return {
        "tube": tube,
        "ring pin": moved(cyl(PIN_D / 2, PIN_L), _T(PIN_X[0])),
        "collar pin": moved(cyl(PIN_D / 2, PIN_L), _T(PIN_X[1])),
        "stbd bearing": disc_x(BRG_OD / 2, -18.78, -18.78 + BRG_W, race),
        "port bearing": disc_x(BRG_OD / 2, 23.28 - BRG_W, 23.28, race),
        "stbd lining": disc_x(LINING_R1, -h - LINING_T, -h, LINING_R0),
        "port lining": disc_x(LINING_R1, h, h + LINING_T, LINING_R0),
        "clutch springs": disc_x(7.85, PLATE_X[1], COLLAR_X[0], 5.59),
        "pivot screw": bunion(moved(cyl_x(1.09, 15.9), _T(-16.15, *PAWL_PIVOT)),
                              moved(cyl_x(2.08, 1.17), _T(-7.615, *PAWL_PIVOT)),
                              moved(cyl_x(3.67, 3.6), _T(-22.3, *PAWL_PIVOT))),
        "pawl spring": moved(cyl_y(2.29, SPRING_LEN), _T(-12.5, seat0 - SPRING_LEN / 2, SPRING_Z)),
        "solenoid": bsub(
            block(SOL_X - SOL_W / 2, SOL_X + SOL_W / 2, SOL_FACE_Y, SOL_FACE_Y + SOL_L,
                  SOL_Z - SOL_W / 2, SOL_Z + SOL_W / 2),
            moved(cyl_y(SOL_SHAFT_R + 0.1, SOL_L + 2), _T(SOL_X, SOL_FACE_Y + SOL_L / 2, SOL_Z))),
        "plunger": moved(cyl_y(SOL_SHAFT_R, SOL_L + 2 * SOL_SHAFT),
                         _T(SOL_X, SOL_FACE_Y + SOL_L / 2, SOL_Z)),
        "ring magnet": disc_x(MAG_OD / 2, h - MAG_L, h, MAG_ID / 2),
        "encoder board": bunion(
            bsub(block(*ENC_BOARD, ENC_Y - 6.1, ENC_Y + 7.9, ENC_Z - 3.5, ENC_Z + 3.5),
                 *[moved(cyl_x(1.13, 3.0), _T(ENC_BOARD[0], y, z)) for y, z in enc_holes]),
            block(ENC_BOARD[1] - 0.05, ENC_BOARD[1] + 0.85, ENC_Y - 2, ENC_Y + 2, ENC_Z - 2,
                  ENC_Z + 2)),
        "encoder screws": bunion(*[
            m for y, z in enc_holes for m in (
                moved(cyl_x(PILOT_R - 0.02, 4.8), _T(3.75, y, z)),
                moved(cyl_x(2.08, 1.17), _T(ENC_BOARD[1] + 0.585, y, z)))]),
        "keeper bar": block(-24.0, 25.5, -3.5, 12.0, KEEPER_TOP_Z, KEEPER_TOP_Z + 1.0),
        "servo": bunion(block(29.4, 56.9, -5.71, 17.29, -6.0, 6.0),
                        block(SERVO_EAR_X, 36.4, SERVO_Y0, SERVO_Y0 + 32.0, -6.0, 6.0),
                        disc_x(4.5, 28.4, 29.5), disc_x(SPLINE_BORE_D / 2, *SPLINE_X)),
    }


#: Single line, fairlead on the centreline (owner 2026-12-20): the STS3032 servo
#: (REF-SENSOR-070) is slim enough that the spool stays centred over the fairlead.
#: Part frame = hull
#: X about the centreline, Y about the tilt pivot.
LINE_X = 0.0                                         # winch_packaging_fit.WINCH_X


def _socket_outer(z):
    """Outside radius of the socket cone at height z (wall SOCK_WALL square to the cone)."""
    a = math.radians(SOCK_CONE_DEG)
    return max(SOCK_MOUTH_R - z * math.tan(a) + SOCK_WALL / math.cos(a), SOCK_BORE_R + SOCK_WALL)


def make_winch_fairlead():
    """Fairlead and hook socket through the belly panel under the tilt pivot.  A smooth cone meets
    the bore with no step; at full retraction it blocks the hook's linkage elbows from swinging
    out.  It holds nothing: with the line free, hook and load fall out.  Three tabs on the panel's
    inside face, #4-40 screws from outside.  Part frame: X, Y about the line, Z 0 = outside face."""
    r_b, r_o, lip = SOCK_BORE_R, SOCK_BORE_R + SOCK_WALL, SOCK_LIP_R
    top = SOCK_BORE_H + lip
    arc = [(r_b + lip * (1 - math.cos(t)), SOCK_BORE_H + lip * math.sin(t))
           for t in np.linspace(0.0, math.pi / 2, 9)]
    z_o = (_socket_outer(0.0) - r_o) / math.tan(math.radians(SOCK_CONE_DEG))
    prof = ([(SOCK_MOUTH_R, 0.0), (_socket_outer(0.0), 0.0), (r_o, z_o), (r_o, SOCK_BORE_H - 1.0),
             (r_b + lip, top - 1.2)] + arc[::-1] + [(r_b, SOCK_CONE_H), (SOCK_MOUTH_R, 0.0)])
    body = trimesh.creation.revolve(np.array(prof), sections=128)
    z0, t = SOCK_SKIN_T, SOCK_TAB_T
    tabs = []
    for x, y in SOCK_SCREWS:
        d = math.hypot(x, y)
        arm = moved(box(d, 2 * SOCK_TAB_R, t), _T(d / 2, 0, z0 + t / 2), _Rz(
            math.degrees(math.atan2(y, x))))
        tabs += [arm, moved(cyl(SOCK_TAB_R, t), _T(x, y, z0 + t / 2))]
    core = moved(cyl(_socket_outer(z0 + t) - 0.5, 3 * t), _T(0, 0, z0 + t / 2))
    holes = [moved(cyl(NO4_CLR / 2, 4 * t), _T(x, y, z0 + t / 2)) for x, y in SOCK_SCREWS]
    # line groove to the hook pocket, through the rim only: the elbows seat to port and starboard
    # above it and are far wider than the groove
    stow_pocket()
    import cargo_hook_stow_fit as stow
    from shapely.affinity import translate
    groove = _prism(translate(stow.groove(), -stow.LINE[0], -stow.LINE[1]), -1.0, stow.GROOVE_H)
    return bsub(bunion(body, bsub(bunion(*tabs), core, *holes)), groove)


WINCH_REV_S_PARTS = (
    "cargo_winch_pedestal_port.stl",
    "cargo_winch_pedestal_stbd.stl",
    "cargo_winch_spool_r2.stl",
    "cargo_winch_ratchet_ring.stl",
    "cargo_winch_pressure_plate.stl",
    "cargo_winch_clutch_collar.stl",
    "cargo_winch_pawl.stl",
    "cargo_winch_dog_coupler.stl",
    "cargo_winch_fairlead.stl",
)


def make_servo_bracket():
    """
    SG90 servo mounting bracket for cargo bay.  Print 2x:
      -- cargo_door_servo_bracket.stl  (clamshell door actuator)
      -- cargo_release_servo_bracket.stl (payload release / DRV8833 direction)
    Both brackets are geometrically identical; installation orientation differs.

    Flat CF-PETG plate with SG90 body pocket on front face.
    Four M2.5 self-tap pilot holes anchor bracket to gondola interior wall.
    Two M2 clearance holes at 27.9 mm span retain SG90 via its mounting tabs.

    SG90 fits flush in pocket (zero external protrusion from bracket face).
    Bell-crank / pushrod hardware attaches directly to SG90 output horn.

    Dims: 44 x 28 x 5 mm.
    Material: CF-PETG.  Print: 0.15 mm layers, 4 perimeters, 40 % infill.
    Reference: SG90 servo data sheet (Tower Pro or compatible).

    Control board (2026-08-02): OpenServoCore "OSC SG90 M007" swap board
    (REFERENCES.md REF-SENSOR-015) -- physically replaces the SG90 factory
    PCB in place, same 22.8x12.2x23.0 mm body envelope, so this bracket's
    geometry is unchanged.  ⚠ Upstream hardware is pre-production ("nothing
    here is shippable yet" per the project's own status note) -- do not
    procure in flight-article quantity until upstream reaches a shippable
    release.
    """
    PL = 44.0  # plate length (X)
    PW = 28.0  # plate width (Y)
    PT = 5.0  # plate thickness (Z)

    SK_L = 23.2  # SG90 body pocket length (X): 22.8 mm + 0.4 mm clearance
    SK_W = 12.6  # SG90 body pocket width (Y): 12.2 mm + 0.4 mm clearance
    SK_D = 4.0  # SG90 body pocket depth (Z): servo seated half-depth in plate

    M2_SPAN = 27.9  # SG90 mount hole centre-to-centre (X)
    M2_R = 2.2 / 2  # M2 clearance hole radius
    M25_R = 2.8 / 2  # M2.5 self-tap pilot hole radius
    M25_X = PL / 2 - 5.0  # 5 mm from plate edge
    M25_Y = PW / 2 - 5.0  # 5 mm from plate end

    # Main plate (base at Z=0)
    plate = moved(box(PL, PW, PT), _T(0, 0, PT / 2))

    # SG90 body pocket in top face (Z = PT - SK_D .. PT)
    pocket = moved(
        box(SK_L + 0.1, SK_W + 0.1, SK_D + 0.1), _T(0, 0, PT - SK_D / 2 + 0.05)
    )

    # 2x M2 servo tab holes (through full plate Z)
    m2s = [
        moved(cyl(M2_R, PT + 0.2), _T(sx * M2_SPAN / 2, 0, PT / 2)) for sx in (-1, 1)
    ]

    # 4x M2.5 self-tap pilot holes at corners (through full plate Z)
    m25s = [
        moved(cyl(M25_R, PT + 0.2), _T(sx * M25_X, sy * M25_Y, PT / 2))
        for sx in (-1, 1)
        for sy in (-1, 1)
    ]

    return bsub(plate, pocket, *m2s, *m25s)


def make_drv8833_tray():
    """
    PCB mounting tray for DRV8833 dual H-bridge motor driver breakout board.

    Base plate with four M2 standoff posts that mate with PCB corner holes.
    PCB (26 x 23 mm) sits on posts at 4 mm above tray base; solder joints
    and SMD components clear the tray floor.  Four M2.5 self-tap pilot holes
    at tray corners anchor tray to gondola interior wall.

    PCB corner holes assumed at 2.5 mm from each PCB edge:
        x = +/- (26/2 - 2.5) = +/- 10.5 mm
        y = +/- (23/2 - 2.5) = +/-  9.0 mm

    Dims: 36 x 33 x 6 mm (base 2 mm + posts 4 mm).
    Material: PETG.  Print: 0.15 mm layers, 4 perimeters, 25 % infill.
    Reference: SparkFun ROB-14450 DRV8833 carrier PCB mechanical drawing.
    """
    TRAY_L = 36.0  # tray length (X): PCB 26 mm + 5 mm margin each side
    TRAY_W = 33.0  # tray width  (Y): PCB 23 mm + 5 mm margin each side
    BASE_T = 2.0  # base plate thickness (Z = 0 .. 2)

    POST_OD = 4.0  # standoff post outer diameter
    POST_H = 4.0  # standoff post height (PCB stands 4 mm above tray base)
    POST_R = POST_OD / 2
    POST_BORE_R = 2.2 / 2  # M2 clearance bore in post top

    PCB_HX = 10.5  # PCB hole X offset from tray centre
    PCB_HY = 9.0  # PCB hole Y offset from tray centre

    M25_R = 2.8 / 2  # M2.5 self-tap pilot hole radius
    M25_X = TRAY_L / 2 - 4.0
    M25_Y = TRAY_W / 2 - 4.0

    # Base plate
    base = moved(box(TRAY_L, TRAY_W, BASE_T), _T(0, 0, BASE_T / 2))

    # Four standoff posts (union onto base)
    posts = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            post_solid = moved(
                cyl(POST_R, POST_H), _T(sx * PCB_HX, sy * PCB_HY, BASE_T + POST_H / 2)
            )
            post_bore = moved(
                cyl(POST_BORE_R, POST_H + 0.2),
                _T(sx * PCB_HX, sy * PCB_HY, BASE_T + POST_H / 2),
            )
            posts.append(bsub(post_solid, post_bore))

    # Four M2.5 self-tap holes in base plate
    m25s = [
        moved(cyl(M25_R, BASE_T + 0.2), _T(sx * M25_X, sy * M25_Y, BASE_T / 2))
        for sx in (-1, 1)
        for sy in (-1, 1)
    ]

    result = bunion(base, *posts)
    return bsub(result, *m25s)


def make_autolatch_cradle():
    """
    Payload auto-latch retrieval cradle for Serenity UAV cargo delivery system.

    Hangs from Dyneema SK75 (0.5 mm) via tie-off boss at top centre.
    Rated: 250 g payload (2.45 N tension), safety factor ~2.5 in PETG.

    Auto-latch mechanism: four corner flex tabs (2 mm wall PETG, 10 mm tall)
    with 2 mm inward hooks that snap over matching 3 mm catch lips on the
    gondola clamshell door inner frame edge.  VERIFY catch lip geometry and
    add to cargo_sect_shell24.scad clamshell door frame before first flight.

    Dyneema tie-off boss (12 mm OD, 12 mm tall): 2 mm slot for line passage;
    5 mm central bore for double-bowline knot seating below boss.

    Outer dims: 110 x 80 x 80 mm (frame 60 mm + boss 12 mm + tabs 8 mm above top).
    Material: PETG.  Print: 0.15 mm layers, 4 perimeters, 25 % infill.
    Reference: Serenity UAV PHASED_BUILD_GUIDE.md Phase 6 cargo system.
    """
    OL = 110.0  # outer frame length (X)
    OW = 80.0  # outer frame width  (Y)
    OH = 60.0  # outer frame height (Z, floor to top rim)
    WT = 2.5  # wall and base thickness

    TAB_W = 5.0  # latch tab plan width (square, X and Y)
    TAB_H = 8.0  # latch tab height above frame top rim
    HOOK_D = 2.0  # hook notch depth (inward from tab outer face)
    HOOK_H = 3.0  # hook notch height (at tab tip)

    BOSS_R = 6.0  # Dyneema boss radius (OD 12 mm)
    BOSS_H = 12.0  # Dyneema boss height above frame top
    BOSS_SL = 2.0  # Dyneema line slot width
    BOSS_BR = 2.5  # central bore radius for knot seating (5 mm dia)

    # --- Hollow frame (solid outer - solid inner) ---
    outer = moved(box(OL, OW, OH), _T(0, 0, OH / 2))
    # Inner void: walls WT, open top, solid base WT thick
    inner = moved(
        box(OL - 2 * WT, OW - 2 * WT, OH - WT + 0.1),
        _T(0, 0, WT + (OH - WT) / 2 + 0.05),
    )
    frame = bsub(outer, inner)

    # --- Corner flex-latch tabs (at frame top rim corners) ---
    tabs = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            tcx = sx * (OL / 2 - TAB_W / 2)
            tcy = sy * (OW / 2 - TAB_W / 2)
            tab_solid = moved(box(TAB_W, TAB_W, TAB_H), _T(tcx, tcy, OH + TAB_H / 2))

            # Hook notch on outer X face of tab
            hx_cut = moved(
                box(HOOK_D + 0.1, TAB_W + 0.2, HOOK_H + 0.1),
                _T(
                    tcx + sx * (TAB_W / 2 - HOOK_D / 2 + 0.05),
                    tcy,
                    OH + TAB_H - HOOK_H / 2 + 0.05,
                ),
            )
            # Hook notch on outer Y face of tab
            hy_cut = moved(
                box(TAB_W + 0.2, HOOK_D + 0.1, HOOK_H + 0.1),
                _T(
                    tcx,
                    tcy + sy * (TAB_W / 2 - HOOK_D / 2 + 0.05),
                    OH + TAB_H - HOOK_H / 2 + 0.05,
                ),
            )
            tabs.append(bsub(tab_solid, hx_cut, hy_cut))

    # --- Dyneema tie-off boss at top centre ---
    boss_solid = moved(cyl(BOSS_R, BOSS_H), _T(0, 0, OH + BOSS_H / 2))
    # 2 mm line slot (X direction, full boss height) for Dyneema passage
    boss_slot = moved(
        box(BOSS_SL + 0.1, BOSS_R * 2 + 0.2, BOSS_H + 0.2), _T(0, 0, OH + BOSS_H / 2)
    )
    # 5 mm central bore for double-bowline knot seating (lower half of boss)
    boss_bore = moved(cyl(BOSS_BR, BOSS_H / 2 + 0.1), _T(0, 0, OH + BOSS_H / 4 - 0.05))
    boss = bsub(boss_solid, boss_slot, boss_bore)

    return bunion(frame, *tabs, boss)


def make_gps_retention_ring():
    """
    GPS antenna retention ring for cargo gondola dorsal mounts.  Print 2x:
      -- one for GPS-PORT mount (Z = CZ + 30 mm, FC/Sensor Cape 1 / primary GPS)
      -- one for GPS-STBD mount (Z = CZ - 30 mm, FC/Sensor Cape 2 / redundant GPS)

    Clamps u-blox ANN-MB-00 35 mm circular patch GPS antenna into the flush
    receptacle cut by gps_mount_cut() in cargo_sect_shell24.scad.
    Four M2 DIN 7991 flathead screws at 44 mm bolt circle (22 mm radius) pull
    the ring down onto the antenna body, seating it in the 36 mm x 6 mm recess.

    Parameters match cargo shell SCAD exactly:
        GPS_RECESS_D = 36 mm (shell recess diameter)
        GPS_M2_BC_R  = 22 mm (bolt circle radius)
        GPS_M2_D     = 2.4 mm (clearance hole dia in shell)
    Ring clearance holes are 2.4 mm to align with shell holes.

    Dims: 50 mm OD x 35 mm ID x 2.5 mm thick.
    Material: PETG.  Print: 0.15 mm layers, 4 perimeters, 25 % infill.
    Reference: u-blox ANN-MB-00 data sheet rev 1.0; cargo_sect_shell24.scad.
    """
    RING_OD = 50.0  # outer diameter: bolt circle 44 mm + 3 mm margin each side
    RING_ID = 35.0  # inner diameter: matches 35 mm GPS antenna OD exactly
    RING_T = 2.5  # ring thickness

    BC_R = 22.0  # bolt circle radius (GPS_M2_BC_R from shell SCAD)
    M2_R = 2.44 / 2  # #2-56 free clearance radius, 0.096 in (SAE fit 2026-12-12; was M2 2.4)
    # #2-56 82-deg flat head, 0.172 in head + clearance
    # (ASSUMED; SAE fit 2026-12-12; was M2 DIN 7991 4.5)
    CSK_R = 4.6 / 2
    CSK_D = 1.3  # 0.051 in head height (ASSUMED; was 1.2)

    # Annular ring body
    outer_disk = cyl(RING_OD / 2, RING_T)
    inner_bore = cyl(RING_ID / 2, RING_T + 0.2)
    ring = bsub(outer_disk, inner_bore)

    # 4x M2 countersunk holes at 45 / 135 / 225 / 315 deg on bolt circle
    # Matches gps_mount_cut() 45-deg hole pattern in cargo_sect_shell24.scad
    cutters = []
    for angle_deg in (45, 135, 225, 315):
        ang = math.radians(angle_deg)
        cx = BC_R * math.cos(ang)
        cy = BC_R * math.sin(ang)
        # Through bore
        cutters.append(moved(cyl(M2_R, RING_T + 0.2), _T(cx, cy, 0)))
        # Flat-bottomed countersink pocket on top face (screw head seats here)
        cutters.append(
            moved(cyl(CSK_R, CSK_D + 0.1), _T(cx, cy, RING_T / 2 - CSK_D / 2 + 0.05))
        )

    return bsub(ring, *cutters)


def make_fpv_bezel():
    """
    FPV camera retention bezel for cargo gondola nadir (belly) mount.

    Clamps 28 mm standard FPV camera body in the flush aperture cut by
    fpv_cut() in cargo_sect_shell24.scad.  Camera face sits flush with
    gondola belly skin; bezel presses camera body from below.
    Four M2 DIN 7991 flathead screws at 14 x 14 mm grid retain bezel.

    Parameters match cargo shell SCAD exactly:
        FPV_BEZ_W = 29 mm  (shell SCAD -- outer square recess size)
        FPV_APER_D = 16 mm (shell SCAD -- lens aperture bore dia)
        FPV_M2_S   = 14 mm (shell SCAD -- M2 hole grid spacing)
        FPV_M2_D   = 2.2 mm (shell SCAD -- M2 clearance dia)

    Dims: 29 x 29 x 2.5 mm.
    Material: PETG.  Print: 0.15 mm layers, 4 perimeters, 25 % infill.
    Reference: cargo_sect_shell24.scad fpv_cut() module.
    """
    BEZ_W = 29.0  # outer square side (FPV_BEZ_W from shell SCAD)
    APER_R = 8.0  # lens aperture radius (FPV_APER_D / 2 = 8 mm)
    BEZ_T = 2.5  # bezel thickness
    GRID = 14.0  # M2 hole grid spacing (FPV_M2_S from shell SCAD)
    M2_R = 2.2 / 2  # M2 clearance radius (FPV_M2_D from shell SCAD)
    CSK_R = 4.5 / 2  # DIN 7991 M2 flathead CSK radius (90 deg)
    CSK_D = 1.2  # countersink depth

    # Square bezel body
    bezel = moved(box(BEZ_W, BEZ_W, BEZ_T), _T(0, 0, BEZ_T / 2))

    # Lens aperture bore (centred)
    aperture = cyl(APER_R, BEZ_T + 0.2)

    # 4x M2 countersunk holes at +/-(GRID/2) in both X and Y
    cutters = [aperture]
    for dx in (-GRID / 2, GRID / 2):
        for dy in (-GRID / 2, GRID / 2):
            cutters.append(moved(cyl(M2_R, BEZ_T + 0.2), _T(dx, dy, BEZ_T / 2)))
            cutters.append(
                moved(cyl(CSK_R, CSK_D + 0.1), _T(dx, dy, BEZ_T - CSK_D / 2 + 0.05))
            )

    return bsub(bezel, *cutters)


# ===========================================================================
# Main
# ===========================================================================


def main():
    print("=" * 60)
    print("Serenity UAV -- Cargo Equipment Mount STL Generator")
    print(f"Output directory: {OUT_DIR}")
    print("=" * 60)

    # Rev S (2026-07-27): the N20 winch train is retired.  make_motor_mount()
    # and make_winch_spool() are kept only as documented NotImplementedError
    # stubs so a stale caller fails loudly instead of silently re-emitting
    # obsolete geometry; they are deliberately NOT in this list.  Their
    # replacements are WINCH_REV_S_PARTS.
    winch = [
        ("cargo_winch_pedestal_port.stl", make_winch_pedestal_port),
        ("cargo_winch_pedestal_stbd.stl", make_winch_pedestal_stbd),
        ("cargo_winch_spool_r2.stl", make_winch_spool_r2),
        ("cargo_winch_ratchet_ring.stl", make_winch_ratchet_ring),
        ("cargo_winch_pressure_plate.stl", make_winch_pressure_plate),
        ("cargo_winch_clutch_collar.stl", make_winch_clutch_collar),
        ("cargo_winch_pawl.stl", make_winch_pawl),
        ("cargo_winch_dog_coupler.stl", make_winch_dog_coupler),
        ("cargo_winch_fairlead.stl", make_winch_fairlead),
    ]
    parts = winch + [
        ("cargo_door_servo_bracket.stl", make_servo_bracket),
        ("cargo_release_servo_bracket.stl", make_servo_bracket),
        ("cargo_drv8833_tray.stl", make_drv8833_tray),
        ("cargo_cradle_autolatch.stl", make_autolatch_cradle),
        ("cargo_gps_retention_ring.stl", make_gps_retention_ring),
        ("cargo_fpv_bezel.stl", make_fpv_bezel),
    ]

    errors = []
    for filename, fn in parts:
        print(f"\nGenerating {filename} ...")
        try:
            mesh = fn()
            save(mesh, filename)
        except Exception as exc:  # noqa: BLE001
            print(f"  ERROR: {exc}")
            errors.append((filename, exc))

    print()
    if errors:
        print(f"FAILED ({len(errors)} errors):")
        for name, err in errors:
            print(f"  {name}: {err}")
        sys.exit(1)
    else:
        print("All cargo mount STLs generated successfully.")
        print("Verify Z-range and dimensions above before committing.")


if __name__ == "__main__":
    main()
