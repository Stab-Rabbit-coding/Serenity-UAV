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
    cargo_winch_pedestal_port.stl   -- Port axle clamp + bearing seat + SPT5425LV
                                        cradle (CF-PETG, 1)
    cargo_winch_pedestal_stbd.stl   -- Stbd axle clamp + bearing seat + pawl/solenoid (CF-PETG, 1)
    cargo_winch_spool_r2.stl        -- Dyneema drum, twin bearings + ratchet ring (CF-PETG, 1)
    cargo_winch_pawl.stl            -- Ratchet pawl lever (CF-PETG, print 1)
    cargo_winch_dog_coupler.stl     -- Lost-motion servo-to-spool dog (CF-PETG, print 1)
    cargo_winch_fairlead.stl        -- Line exit fairlead (PETG, print 1)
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
    MR84ZZ bearing: 4 mm bore x 8 mm OD x 3 mm width, static rating ~130 N
    Winch axle: 4 mm A2 stainless x 46 mm, FIXED (does not rotate); the spool
        rides on two MR84ZZ pressed into its own hub, so it is supported at BOTH
        ends rather than cantilevered off the motor shaft.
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

WINCH_AXLE_D = 4.0          # spec 3.2, A2 stainless, fixed
WINCH_AXLE_CLR = 4.2        # ASSUMED clamp bore (slip fit before pinch)
WINCH_AXLE_H = 30.0         # axle above the panel face (duct tool: spool Z 119, belly 89)
SLEEVE_OD, SLEEVE_ID, SLEEVE_L = 10.0, 8.0, 25.0   # spec 3.10.3 FM2, BOM SLEEVE-HUB-STEEL
DRUM_R, DRUM_W = 10.0, 18.0                         # spec 3.3
FLANGE_R, FLANGE_T = 13.0, 2.0                      # spec 3.3
RING_R_TIP, RING_TOOTH_H, RING_W, RING_N = 15.0, 2.0, 3.0, 24   # spec 3.4
RAMP_DEG, LOCK_UNDERCUT_DEG = 30.0, 8.0             # spec 3.4
MAGNET_D, MAGNET_T, MAGNET_R = 4.0, 2.0, 7.5        # ASSUMED diametric magnet pocket (3.7.3)
PED_T_PORT, PED_T_STBD = 6.0, 9.5                   # winch_packaging_fit stack widths
PED_Y = 24.0                                        # ASSUMED pedestal length along Y
PED_FOOT_T, PED_FOOT_Y = 4.0, 40.0                  # ASSUMED foot on the panel, through-bolted
M3_CLR = 3.4                                        # M3 clearance (through-bolt, FM3)
SERVO_ENV = (40.5, 20.0, 40.5)                      # REF-SENSOR-013 (X along spline, Y, Z)
SERVO_Y0 = -12.0                                    # winch_packaging_fit (shaft offset ASSUMED)
CRADLE_WALL = 2.0                                   # ASSUMED
SOL_D, SOL_L = 12.0, 24.0                           # winch_packaging_fit catch solenoid
SOL_Y0 = 12.0
PAWL_L, PAWL_SPRING_AT, PAWL_T, PAWL_H = 18.0, 15.0, 3.0, 4.0   # spec 3.4
PAWL_PIVOT_D = 2.1                                  # M2 dowel, slip fit (ASSUMED)
COUPLER_R, COUPLER_L = 8.0, 8.0                     # winch_packaging_fit
SPLINE_BORE_D = 5.9                                 # ASSUMED 25T servo spline OD (verify)
DOG_PIN_D, DOG_SLOT_W, DOG_R = 2.5, 4.0, 6.0        # ASSUMED lost-motion dogs (3.3)
FAIRLEAD_THROAT_D, FAIRLEAD_LIP_R = 3.0, 10.0       # spec 3.3 "10 mm throat radius"
FAIRLEAD_BOSS_R, FAIRLEAD_H = 8.0, 10.0             # cargo_duct_layout_fit FAIRLEAD_R/H
FAIRLEAD_FLANGE_R, FAIRLEAD_FLANGE_T = 14.0, 2.0    # ASSUMED bolt flange on the panel


def _ring_profile():
    """2-D sawtooth outline of the ratchet ring (Y, Z plane), 24 teeth: ramp face 30 deg from
    the tangent, locking face undercut 8 deg from radial (spec 3.4)."""
    from shapely.geometry import Polygon
    r_tip, r_root = RING_R_TIP, RING_R_TIP - RING_TOOTH_H
    pitch = 2.0 * math.pi / RING_N
    pts = []
    for k in range(RING_N):
        a_tip = k * pitch
        # locking face: from the tip down to the root, leaning back 8 deg (undercut)
        a_lock_root = a_tip + math.radians(LOCK_UNDERCUT_DEG) * RING_TOOTH_H / r_root
        pts.append((r_tip * math.cos(a_tip), r_tip * math.sin(a_tip)))
        pts.append((r_root * math.cos(a_lock_root), r_root * math.sin(a_lock_root)))
        # ramp: from the root rising to the next tip; its tangent angle sets the span
        span = RING_TOOTH_H / math.tan(math.radians(RAMP_DEG)) / r_root
        a_ramp0 = a_tip + pitch - span
        pts.append((r_root * math.cos(a_ramp0), r_root * math.sin(a_ramp0)))
    return Polygon(pts).buffer(0)


def make_winch_spool_r2():
    """Drum + flanges + integral ratchet ring on the starboard flange; Ø10 bore for the full-
    length steel sleeve (FM2, bearings press into the sleeve); magnet pocket in the port hub
    (3.7.3); two dog slots in the port flange face (3.3); no anchor slot (3.6)."""
    drum = cyl_x(DRUM_R, DRUM_W)
    fl_p = moved(cyl_x(FLANGE_R, FLANGE_T), _T(DRUM_W / 2 + FLANGE_T / 2))
    fl_s = moved(cyl_x(FLANGE_R, FLANGE_T), _T(-DRUM_W / 2 - FLANGE_T / 2))
    poly = _ring_profile()
    ring = trimesh.creation.extrude_polygon(poly, RING_W)      # along local Z
    ring = moved(ring, _Ry(-90), _T(-DRUM_W / 2 - FLANGE_T))   # now X -14..-11
    body = bunion(drum, fl_p, fl_s, ring)
    x0 = -DRUM_W / 2 - FLANGE_T - RING_W
    bore = moved(cyl_x(SLEEVE_OD / 2, SLEEVE_L + 2.0), _T(x0 + SLEEVE_L / 2))
    mag = moved(cyl_x(MAGNET_D / 2, MAGNET_T * 2), _T(DRUM_W / 2 + FLANGE_T, MAGNET_R, 0))
    slots = [moved(box(4.0, DOG_SLOT_W, 3.0), _Rx(a), _T(DRUM_W / 2 + FLANGE_T, 0, 0),
                   _T(0, DOG_R * math.cos(math.radians(a + 90)),
                      DOG_R * math.sin(math.radians(a + 90))))
             for a in (0.0, 180.0)]
    return bsub(body, bore, mag, *slots)


def _pedestal_block(t, x_c):
    """Upright from the panel foot to above the axle, with the split axle clamp and M3 pinch,
    and a foot with two M3 through-bolt holes (FM3 backing plate on the panel's outer face)."""
    up_h = WINCH_AXLE_H + 8.0
    up = moved(box(t, PED_Y, up_h), _T(x_c, 0, -WINCH_AXLE_H + up_h / 2))
    foot = moved(box(t + 8.0, PED_FOOT_Y, PED_FOOT_T),
                 _T(x_c, 0, -WINCH_AXLE_H + PED_FOOT_T / 2))
    body = bunion(up, foot)
    axle = moved(cyl_x(WINCH_AXLE_CLR / 2, t + 2.0), _T(x_c))
    split = moved(box(t + 2.0, 1.0, 8.0), _T(x_c, 0, 4.0))          # clamp split above the bore
    pinch = moved(cyl_y(M3_CLR / 2, PED_Y + 2.0), _T(x_c, 0, 6.0))
    bolts = [moved(cyl(M3_CLR / 2, PED_FOOT_T + 2.0),
                   _T(x_c, sy * (PED_FOOT_Y / 2 - 5.0), -WINCH_AXLE_H + PED_FOOT_T / 2))
             for sy in (-1, 1)]
    return bsub(body, axle, split, pinch, *bolts)


def make_winch_pedestal_port():
    """Port pedestal (X 19..25) + SPT5425LV case cradle (X 25..65.5, REF-SENSOR-013)."""
    ped = _pedestal_block(PED_T_PORT, 22.0)
    sx, sy, sz = SERVO_ENV
    cx = 25.0 + sx / 2
    cy = SERVO_Y0 + sy / 2
    shell = moved(box(sx, sy + 2 * CRADLE_WALL, sz / 2 + CRADLE_WALL),
                  _T(cx, cy, -sz / 4 - CRADLE_WALL / 2 + 0.0))
    pocket = moved(box(sx + 0.2, sy + 0.4, sz), _T(cx, cy, 0.0))
    column = moved(box(sx, sy + 2 * CRADLE_WALL, WINCH_AXLE_H - sz / 2),
                   _T(cx, cy, -WINCH_AXLE_H + (WINCH_AXLE_H - sz / 2) / 2))
    spline = moved(cyl_x(SPLINE_BORE_D / 2 + 1.0, PED_T_PORT + 2.0), _T(22.0))
    return bsub(bunion(ped, shell, column), pocket, spline)


def make_winch_pedestal_stbd():
    """Starboard pedestal (X -24..-14.5): axle clamp, pawl pivot boss (M2 dowel), set-screw
    spring seat, and the catch-solenoid saddle (X -24..-12, Y 12..36)."""
    xc = -24.0 + PED_T_STBD / 2
    ped = _pedestal_block(PED_T_STBD, xc)
    # pawl pivot boss: aft of the ring, at the ring's radius, outboard face
    piv_y, piv_z = RING_R_TIP + 3.0, 4.0
    boss = moved(cyl_x(3.0, PED_T_STBD), _T(xc, piv_y, piv_z))
    dowel = moved(cyl_x(PAWL_PIVOT_D / 2 - 0.1, PED_T_STBD + 2.0), _T(xc, piv_y, piv_z))
    seat = moved(box(PED_T_STBD, 6.0, 6.0), _T(xc, piv_y + 2.0, piv_z + 8.0))
    setscrew = moved(cyl(1.25, 8.0), _T(xc, piv_y + 2.0, piv_z + 8.0))   # M3 tap drill 2.5
    sol_c = (-24.0 + SOL_L / 2, SOL_Y0 + SOL_L / 2)
    saddle = moved(box(SOL_D + 2 * CRADLE_WALL, SOL_L, WINCH_AXLE_H - SOL_D / 2 + 2.0),
                   _T(xc, sol_c[1], -WINCH_AXLE_H + (WINCH_AXLE_H - SOL_D / 2 + 2.0) / 2))
    sol = moved(cyl_y(SOL_D / 2 + 0.2, SOL_L + 2.0), _T(xc, sol_c[1], 0.0))
    return bsub(bunion(ped, boss, seat, saddle), dowel, setscrew, sol)


def make_winch_pawl():
    """Pawl lever: pivot eye, 18 mm to the tooth tip, spring seat at 15 mm (spec 3.4)."""
    arm = moved(box(PAWL_T, PAWL_L, PAWL_H), _T(0, PAWL_L / 2, 0))
    eye = cyl_x(2.5, PAWL_T)
    tip = moved(box(PAWL_T, 2.0, 2.0), _Rx(45), _T(0, PAWL_L, -PAWL_H / 2))
    spring = moved(cyl(1.5, 2.0), _T(0, PAWL_SPRING_AT, PAWL_H / 2 + 0.5))
    hole = cyl_x(PAWL_PIVOT_D / 2, PAWL_T + 2.0)
    return bsub(bunion(arm, eye, tip, spring), hole)


def make_winch_dog_coupler():
    """Lost-motion dog: spline bore + M3 horn screw on the servo side, two dog pins into the
    spool's port flange slots (pin 2.5 in a 4.0 mm slot; torque only, no radial load)."""
    hub = cyl_x(COUPLER_R, COUPLER_L)
    pins = [moved(cyl_x(DOG_PIN_D / 2, 3.0), _T(-COUPLER_L / 2 - 1.5, 0, sz * DOG_R))
            for sz in (-1, 1)]
    bore = moved(cyl_x(SPLINE_BORE_D / 2, COUPLER_L), _T(COUPLER_L / 4))
    screw = cyl_x(M3_CLR / 2, COUPLER_L + 2.0)
    axle = moved(cyl_x(WINCH_AXLE_CLR / 2 + 0.3, COUPLER_L / 2), _T(-COUPLER_L / 4))
    return bsub(bunion(hub, *pins), bore, screw, axle)


#: 2:1 rig (owner 2026-12-20, spec section 8 note): fairlead at X +7.5 (port, over the shifted
#: drum) and the line-end anchor at X -7.5 (starboard), both at the tilt pivot Y; the snatch block
#: on the hook hangs between them on the centreline.  Part frame = hull X, Y about the pivot.
LINE_X = 7.5                                         # winch_packaging_fit.WINCH_X
BLOCK_PLATE = (-22.0, 22.0, -38.0, 10.0)             # x0, x1, y0, y1 of the panel flange (ASSUMED)
REL_PIN_D, REL_PIN_Z = 2.2, 6.0                      # release pin bore across the anchor (ASSUMED)
ANCHOR_BORE_D = 3.2                                  # line-end eye splice passes up through it


def _fairlead_boss():
    r0 = FAIRLEAD_THROAT_D / 2
    h = FAIRLEAD_H
    n = 12
    inner = []                       # inner wall: arc of radius FAIRLEAD_LIP_R, top to bottom
    for i in range(n + 1):
        z = h - h * i / n
        dz = z - h / 2
        inner.append((r0 + FAIRLEAD_LIP_R - math.sqrt(max(FAIRLEAD_LIP_R ** 2 - dz ** 2, 0.0)), z))
    # closed, counter-clockwise in (r, z) so the revolved solid has outward normals
    prof = [(FAIRLEAD_BOSS_R, h)] + inner + [(FAIRLEAD_BOSS_R, 0.0), (FAIRLEAD_BOSS_R, h)]
    return trimesh.creation.revolve(np.array(prof), sections=64)


def make_winch_fairlead():
    """Fairlead + anchor block through the belly panel under the tilt pivot (2:1 rig).

    Port boss (X +7.5): the fairlead, throat 3 mm with a 10 mm lip radius flaring to both
    faces (spec 3.3).  Starboard boss (X -7.5): the line-end anchor -- the eye splice comes up
    the 3.2 mm bore and a 2.2 mm release pin crosses it at Z 6 along Y.  A spring holds the
    pin in (load held, de-energised = safe, spec 3.5); the pull solenoid in the saddle
    FORWARD of the boss (clear of the winch stack aft of the pivot) withdraws it on the shed
    command.  One flange, four M3 through-bolts (FM3)."""
    x0, x1, y0, y1 = BLOCK_PLATE
    t = FAIRLEAD_FLANGE_T
    plate = moved(box(x1 - x0, y1 - y0, t), _T((x0 + x1) / 2, (y0 + y1) / 2, t / 2))
    fair = moved(_fairlead_boss(), _T(LINE_X, 0, 0))
    anchor = moved(cyl(FAIRLEAD_BOSS_R, FAIRLEAD_H), _T(-LINE_X, 0, FAIRLEAD_H / 2))
    # solenoid saddle: block with a trough on the pin axis, aft of the anchor boss
    # forward of the boss, clear of the winch
    sy1, sy0 = -(FAIRLEAD_BOSS_R + 1.0), -(FAIRLEAD_BOSS_R + 1.0 + SOL_L)
    saddle = moved(box(SOL_D + 4.0, sy1 - sy0, REL_PIN_Z + 2.0),
                   _T(-LINE_X, (sy0 + sy1) / 2, (REL_PIN_Z + 2.0) / 2))
    trough = moved(cyl_y(SOL_D / 2 + 0.2, sy1 - sy0 + 0.2), _T(-LINE_X, (sy0 + sy1) / 2, REL_PIN_Z))
    body = bunion(plate, fair, anchor, bsub(saddle, trough))
    cut = [moved(cyl(FAIRLEAD_THROAT_D / 2 + 1.4, t * 3), _T(LINE_X, 0, 0)),
           moved(cyl(ANCHOR_BORE_D / 2, FAIRLEAD_H * 3), _T(-LINE_X, 0, 0)),
           moved(cyl_y(REL_PIN_D / 2, 2 * FAIRLEAD_BOSS_R + 4.0), _T(-LINE_X, 0, REL_PIN_Z))]
    cut += [moved(cyl(M3_CLR / 2, t * 3), _T(bx, by, 0))
            for bx in (x0 + 4.0, x1 - 4.0) for by in (y0 + 4.0, y1 - 4.0)]
    return bsub(body, *cut)


#: Snatch block on the cargo hook (2:1 rig).  Sheave pitch diameter 14 mm = 28 x the 0.5 mm
#: Dyneema line (ASSUMED adequate; no D/d rule cited for SK75 in REFERENCES).  Pin M3.
SHEAVE_OD, SHEAVE_W, SHEAVE_GROOVE_R = 16.0, 4.0, 0.6
CHEEK_T, CHEEK_GAP = 2.0, SHEAVE_W + 0.6


def make_snatch_sheave():
    """Grooved sheave, 16 mm OD x 4 mm, 3.4 mm bore on an M3 shoulder pin."""
    r = SHEAVE_OD / 2
    wheel = cyl_x(r, SHEAVE_W)
    groove = trimesh.creation.torus(major_radius=r, minor_radius=SHEAVE_GROOVE_R * 1.5,
                                    major_sections=64, minor_sections=16)
    groove = moved(groove, _Ry(90))
    return bsub(wheel, groove, cyl_x(M3_CLR / 2, SHEAVE_W * 3))


def make_snatch_cheek():
    """One cheek (print 2): pin hole at the sheave axis and a hook eye below.  The cheek stands
    3 mm proud of the sheave rim so the line cannot jump off; two M3 washers set the 4.6 mm
    gap (ASSUMED).  The cargo hook passes through both eyes."""
    r = SHEAVE_OD / 2 + 3.0
    disc = cyl_x(r, CHEEK_T)
    lug = moved(box(CHEEK_T, 10.0, 14.0), _T(0, 0, -r - 3.0))
    body = bunion(disc, lug)
    return bsub(body, cyl_x(M3_CLR / 2, CHEEK_T * 3),
                moved(cyl_x(2.6, CHEEK_T * 3), _T(0, 0, -r - 5.0)))


WINCH_REV_S_PARTS = (
    "cargo_winch_pedestal_port.stl",
    "cargo_winch_pedestal_stbd.stl",
    "cargo_winch_spool_r2.stl",
    "cargo_winch_pawl.stl",
    "cargo_winch_dog_coupler.stl",
    "cargo_winch_fairlead.stl",
    "cargo_snatch_sheave.stl",
    "cargo_snatch_cheek.stl",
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
    # obsolete geometry; they are deliberately NOT in this list.  Their six
    # replacements (WINCH_REV_S_PARTS) are blocked on the STS3215 envelope --
    # see docs/CARGO_WINCH_SPECIFICATION.md Rev B section 3.1.
    winch = [
        ("cargo_winch_pedestal_port.stl", make_winch_pedestal_port),
        ("cargo_winch_pedestal_stbd.stl", make_winch_pedestal_stbd),
        ("cargo_winch_spool_r2.stl", make_winch_spool_r2),
        ("cargo_winch_pawl.stl", make_winch_pawl),
        ("cargo_winch_dog_coupler.stl", make_winch_dog_coupler),
        ("cargo_winch_fairlead.stl", make_winch_fairlead),
        ("cargo_snatch_sheave.stl", make_snatch_sheave),
        ("cargo_snatch_cheek.stl", make_snatch_cheek),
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
