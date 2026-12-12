#!/usr/bin/env python3
"""
add_structural_features.py  —  add structural features to the four baked fuselage shells.

Implements the structural engineering design from docs/structural_analysis.md (Rev R1,
2026-06-14).  All geometry is in the hull frame (X = +port, Y = +aft, Z = +dorsal).
All four input STLs must already be baked (header carries "SerenityUAV AIRCRAFT-FRAME R2").

Features added per shell:

    Head:   bore-open aft face
    Cargo:  DELEGATED to merge_cargo_interior.py (Rev R1, 2026-06-30) — that
            script starts from the clean Blender source and merges the joint
            features AND every cargo interior feature (clamshell doors, wing
            spar/mortises, bosses, interior-wall removal) in one robust
            manifold3d pass.  Cargo is SKIPPED here (see main()).
    Middle: bore-open fwd + aft faces;
            2× CF skid-rod channels (port + stbd)
    Rear:   bore-open fwd face;
            keel locating channel; ring-frame pocket at Y = +290 mm;
            2× CF skid-rod channels (port + stbd)

    JOINT BOSS-PINS REMOVED (2026-07-06, user directive): the three
    inter-section joints (Joint 1 head/cargo, Joint 2 cargo/middle,
    Joint 3 middle/rear) are each now secured AND aligned by a bonded
    internal splice collar (head_cargo / cargo_middle / middle_rear
    _splice_collar.stl, integrated in serenity_assembly.py).  The collar
    provides the 2-wall annulus + positive-stop + alignment the boss-pin
    dowels previously provided (they had already been re-roled from
    load-bearing pins to alignment dowels when the collars were added —
    docs/structural_analysis.md §7.3), so the Ø3.2 mm boss-pin bores are
    no longer cut into any shell.  The BOSS_PIN_BORES record was retained
    only as a historical record of the (now-removed) dowel positions.

MESH-01 root-cause fix (2026-06-30): _subtract_all now unions all cutters and
does a single manifold3d difference instead of fragile sequential per-cut
booleans — see that function's docstring.  Middle and rear still need a
clean-source regeneration pass with this fixed core (TODO.md MESH-01).

Ring-frame inner-profile CSVs are also exported to airframe/diagrams/ring_frames/.

Structural analysis basis: docs/structural_analysis.md.
References:
    docs/structural_analysis.md (Rev R1, 2026-06-14) — full first-principles analysis,
        load cases, FOS calculations, and design decisions implemented here.
    ASTM F2910-14 [ASTM F38] — Standard Specification for Design and Construction of a
        Small Unmanned Aircraft System (sUAS); primary design reference.
    ASTM F3264-18 [ASTM F44] — Normal Category Aeroplane Airworthiness; 1.5 FOS
        ultimate/limit load methodology adapted as conservative UAS engineering baseline.
        Not a compliance claim (F3264 applies to manned aircraft).
    14 CFR Part 107 — FAA Small Unmanned Aircraft Systems; operational envelope context.
    ISO 21384-1:2022 — UAS General Requirements; design intent reference.
        Compliance review is a pre-certification task.
    CF structural member material allowable σ_u = 1 500 N/mm²: estimated from typical
        commercial pultruded unidirectional CF rod/flat-bar stock data.  ASTM D3039
        tensile and ASTM D695 compressive test certificates from the actual supplier
        are required before fabrication.
    West System 105/206 technical data sheet — epoxy joint bonding properties.

Run (no Blender needed):
    python3 airframe/blender-scripts/add_structural_features.py

Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP
License: CC BY 4.0 — creativecommons.org/licenses/by/4.0
"""

import csv
import os
import struct
import sys

import numpy as np
import trimesh
from manifold3d import Manifold as _Manifold
from manifold3d import Mesh as _Mesh
from shapely.geometry import Polygon

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
STL_DIR = os.path.join(REPO_ROOT, "airframe", "stls")

# Mating-aperture allowlist (2026-09-05) — see tools/open_mating_faces.py's
# module docstring. process_head's/process_middle's own cutters are SUPPOSED
# to leave head_aft/middle_fwd/middle_aft open, but a downstream
# nondegenerate-face strip or watertight repair elsewhere in this file's
# pipeline can re-cap a thin membrane at the exact mating plane without
# tripping any of this file's own manifold/volume checks (they check
# is_watertight, which is True for a capped face too — see is_capped()'s
# docstring for why that check alone is insufficient). main() re-asserts
# every aperture this file owns is open as the last step before writing.
sys.path.insert(0, os.path.join(REPO_ROOT, "tools"))
import open_mating_faces as omf  # noqa: E402
RING_CSV_DIR = os.path.join(REPO_ROOT, "airframe", "diagrams", "ring_frames")

# Canonical baked shell paths (hull frame, identity placement)
SHELLS = {
    "head": os.path.join(STL_DIR, "fuselage", "head_shell24_2mm_repaired.stl"),
    "cargo": os.path.join(
        STL_DIR, "fuselage", "cargo", "cargo_sect_shell24_2mm_repaired.stl"
    ),
    "middle": os.path.join(STL_DIR, "fuselage", "middle_shell24_2mm_repaired.stl"),
    "rear": os.path.join(STL_DIR, "fuselage", "rear_shell24_2mm_repaired.stl"),
}

import sys as _sys  # noqa: E402
import os as _os  # noqa: E402
_sys.path.insert(0, _os.path.join(_os.path.dirname(_os.path.abspath(__file__)),
                                  '..', '..', 'tools'))
import hull_datums as hd  # noqa: E402
MARKER = hd.FRAME_MARKER  # single source (aircraft datum R2, 2026-10-19)

# ---------------------------------------------------------------------------
# Structural feature geometry (all dimensions in mm, hull frame)
# Basis: docs/structural_analysis.md Rev R1 2026-06-14
# ---------------------------------------------------------------------------

# ---------- bore-open joint-face cutters (measured-geometry, subtracted) ----------
#
# HOLE-01 fix (2026-06-22): this used to be a hand-picked rectangular box per
# joint, "sized to ~80% of the inner cross-section at each face." That sizing
# assumed the cross-section's Z-height is roughly constant across its X-width,
# which is false for Serenity's tapering/oval/horseshoe profiles — at the
# lateral edges of every one of the six joints the true hull is shorter in Z
# than the box, so the box's full Z-range exited through the side skin and
# punched a clean hole through the fuselage wall instead of staying inside the
# cavity. Confirmed on the pristine pre-cut shells: all 6 joints punched
# through at the lateral edges (cargo_aft and middle_fwd punched through
# across roughly half their X-span). This is what produced the "huge gaps
# between sections" defect. See TODO.md HOLE-01 for the incident writeup.
#
# Fix: instead of guessing a box, _bore_open_cutter() measures the actual
# inner-cavity cross-section of the shell being processed (it slices the
# REAL mesh, not an assumed bounding box) at several stations across the
# joint's Y-span, insets each one by FACE_BORE_MARGIN, and intersects them
# all together. The result is, by construction, never larger than the
# narrowest true cavity opening anywhere in that Y-span, so it can never
# reach the inner wall — let alone the outer skin — regardless of how the
# cross-section tapers. Only the Y-span (how deep into each section the bore
# reaches) is still a hand-picked constant; X/Z shape is always measured.
FACE_BORE_Y_RANGES = {
    # Head aft face (Y = -70.7 mm): bore from 14 mm inside head to 2.7 mm past face
    "head_aft": (220.70, 237.70),   # R2; R1 (-85, -68)
    # Cargo fwd face (Y = -71.5 mm): from 2 mm before face to 13.5 mm inside cargo
    "cargo_fwd": (230.70, 247.70),  # R2; R1 (-75, -58)
    # Cargo aft face (Y = +132.0 mm): 10 mm inside cargo to 2 mm past face
    "cargo_aft": (427.70, 439.70),  # R2; R1 (122, 134)
    # Middle fwd face (Y = +130.4 mm): 2 mm before face to 14.6 mm inside middle
    "middle_fwd": (433.70, 450.70),  # R2; R1 (128, 145)
    # Middle aft face (Y = +203.6 mm): 10 mm inside middle to 3.4 mm past face
    "middle_aft": (498.70, 512.70),  # R2; R1 (193, 207)
    # Rear fwd face (Y = +203.2 mm): 2 mm before face to 13.8 mm inside rear
    "rear_fwd": (506.70, 522.70),   # R2; R1 (201, 217)
}
FACE_BORE_MARGIN = 1.5  # mm — inset from the measured inner-cavity wall
FACE_BORE_SAMPLES = 7  # Y stations sampled across each joint's span

# ---------- boss-pin bores (Ø 3.2 mm cylinders, Y-axis, 8 mm each section) ----------
# RETIRED 2026-07-06 (user directive): no longer cut into any shell — the three
# splice collars secure and align the joints (see module docstring).  Kept only
# as a historical record of the (now-removed) dowel positions; not referenced by
# any process_*() function.
# Positions on r = 35 mm circle at 0° / 120° / 240° from cross-section centroid.
# Y range spans both mating sections (≈ 8–10 mm depth each).
# Basis: structural_analysis.md §7.2
# BOSS_PIN_BORES (the retired 2026-07-06 joint dowel positions, R1 frame)
# removed 2026-10-19 in the aircraft-datum migration: nothing read it; the
# record is in git history.
BOSS_PIN_RADIUS = 1.6  # mm — Ø 3.2 mm bore (CF rod 3.0 mm OD + 0.1 mm clearance/side)

# ---------- keel locating channel (3.5 mm wide × 1.0 mm deep, inner belly surface) ----------
# Groove centred at hull X = -170 mm; 1 mm removed from inner surface.
# Cargo belly outer Z ≈ 0 mm → inner Z ≈ 2 mm → groove at Z = [1.0, 2.0].
# Rear belly outer Z ≈ 3.7 mm → inner Z ≈ 5.7 mm → groove at Z = [4.7, 5.7].
# Middle section has no belly (horseshoe open at -Z) → no channel.
# Basis: structural_analysis.md §4.5
#
# MESH-01 fix (2026-06-16): the groove's outer face (z_max for cargo, z_max for
# rear) previously landed exactly ON the shell's existing inner-wall surface —
# a zero-overlap coincident face that the manifold3d boolean difference turned
# into non-manifold edges / degenerate slivers (see TODO.md MESH-01). CUT_OVERLAP
# pushes that face CUT_OVERLAP past the existing surface, into the already-hollow
# interior, where there is no material to over-remove.
CUT_OVERLAP = 0.5  # mm — clearance past an existing mesh surface for any cutter
# face meant to coincide with it (avoids manifold3d non-manifold
# edges from exactly-coplanar cut/surface faces; MESH-01 fix)

KEEL_CHANNEL = {
    "cargo": {
        "x_range": (-1.90, 1.60),     # R2; R1 (-171.75, -168.25)
        "z_range": (81.0, 82.0 + CUT_OVERLAP),
        "y_range": (234.20, 437.70),
    },
    "rear": {
        "x_range": (-1.90, 1.60),     # R2; R1 (-171.75, -168.25)
        "z_range": (84.7, 85.7 + CUT_OVERLAP),
        "y_range": (508.90, 690.00),
    },
}

# ---------- ring-frame pockets (2.5 mm wide in Y, 1.0 mm deep, 4 side cutters) ----------
# Four thin rectangular slabs are subtracted around the inner perimeter to create a
# locating groove for the 2 mm CF plate to slide into.
# Inner surface estimated as outer bounding-box inset 2 mm each side.
# Basis: structural_analysis.md §5.5
#
# MESH-01 fix (2026-06-16): the original hardcoded top/bottom slab Z-ranges were on
# the WRONG side of the inner surface — they sat entirely in the already-hollow
# interior and never actually touched the solid wall, so the pocket groove was never
# cut at the top/bottom of the ring (only port/stbd were ever real cuts). Replaced
# with _ring_pocket_slabs(), which derives all 4 slabs from the outer bounds + wall
# inset so the pocket geometry is provably on the solid-material side, with
# CUT_OVERLAP clearance past every face that meets the existing mesh surface (both
# the inner-wall face and the four corners where adjacent slabs must overlap).
POCKET_DEPTH = 1.0  # mm — groove depth, per structural_analysis.md §5.5
WALL_INSET = 2.0  # mm — 2 mm wall thickness (outer-to-inner offset)


def _ring_pocket_slabs(
    x_outer,
    z_outer,
    y_centre,
    y_half=1.25,
    inset=WALL_INSET,
    depth=POCKET_DEPTH,
    overlap=CUT_OVERLAP,
):
    """
    Return the 4 perimeter slab cutters (top, port, stbd, bottom) for a ring-frame
    pocket, given the OUTER cross-section bounds at the ring station.

    Each slab removes `depth` mm of the solid wall starting at the inner (cavity-
    facing) surface; the face that meets the existing inner surface is pushed
    `overlap` mm further into the already-hollow interior (MESH-01 fix), and the
    in-plane extent of each slab is grown by `overlap` mm so adjacent slabs overlap
    at the four corners instead of leaving an uncut sliver.
    """
    xo_min, xo_max = x_outer
    zo_min, zo_max = z_outer
    xi_min, xi_max = xo_min + inset, xo_max - inset
    zi_min, zi_max = zo_min + inset, zo_max - inset
    y0, y1 = y_centre - y_half, y_centre + y_half

    top = (xi_min - overlap, xi_max + overlap, zi_max - overlap, zi_max + depth, y0, y1)
    bottom = (
        xi_min - overlap,
        xi_max + overlap,
        zi_min - depth,
        zi_min + overlap,
        y0,
        y1,
    )
    port = (
        xi_min - overlap,
        xi_min + depth,
        zi_min - overlap,
        zi_max + overlap,
        y0,
        y1,
    )
    stbd = (
        xi_max - depth,
        xi_max + overlap,
        zi_min - overlap,
        zi_max + overlap,
        y0,
        y1,
    )
    return [top, port, stbd, bottom]


RING_POCKETS = {
    # Cargo wing-spar zone, Y = +30 mm.  SUPERSEDED 2026-08-25 (U4, plan
    # docs/plans/2026-08-24-001-fix-wing-repair-root-joint-plan.md): the
    # SPAR-01 couple-closure analysis found this station's own bottom chord
    # cut away by the clamshell aperture (three-sided frame, not a ring —
    # see WBS.md SPAR-01 finding 3), so it never closed the couple it was
    # sized for. Retained here, DISABLED at the call site
    # (`merge_cargo_interior.py` RING_Y30_ENABLED), per this repo's "keep
    # documented, not deleted" convention — not recut, not procured.
    # Outer bounds at Y=30: X[-257.6..-81.1]  Z[+0.5..+158.6]
    "cargo_Y30": _ring_pocket_slabs((-87.75, 88.75), (80.5, 238.6), 335.7),  # R2
    # Rear anti-ovalisation zone, Y = +290 mm
    # Outer bounds at Y=290: X[-235.5..-116.0]  Z[+11.9..+152.4]
    # R2.  The X range moves WITH the rear section: it was measured on the rear
    # before its 2026-10-19 re-centre (+5.914 mm), so R1 (-235.5, -116.0) +
    # 5.914 + 169.85 -> symmetric about the centreline.
    "rear_Y290": _ring_pocket_slabs((-59.736, 59.764), (91.9, 232.4), 595.7),
    # SPAR-01 CF thwart pair (U4) -- replaces cargo_Y30 as the couple closure.
    # Sited on measured-intact structure straddling the wing-spar station
    # (WBS.md SPAR-01 point 4): fore Y-40 is a true closed ring (1 poly, 1
    # hole); aft Y+118 has belly + both flanks intact but is not a full
    # topological ring (7 disjoint loops at that cut) -- the 4-slab cutter
    # below is a no-op wherever a chord is absent, same as it always has been
    # for cargo_Y30/rear_Y290, so this is safe at both stations.
    # Outer bounds at Y=-40 (measured, published shell): X[-234.4..-102.8]  Z[43.4..142.7]
    "cargo_Yn40": _ring_pocket_slabs((-64.55, 67.05), (123.4, 222.7), 265.7),  # R2
    # Outer bounds at Y=+118 (measured, published shell): X[-256.1..-83.8]  Z[-0.0..155.0]
    "cargo_Y118": _ring_pocket_slabs((-86.25, 86.05), (80.0, 235.0), 423.7),  # R2
}

# ---------- CF skid-rod bores (Ø 4.2 mm cylinders, Y-axis, 60 mm total) ----------
# Bore spans 30 mm each side of the middle/rear joint (Y = +203 mm).
# Positions from STL vertex survey; see structural_analysis.md §6.3.
# LG-26 (2026-08-25, airframe/landing-gear/WBS.md): the previous constants
# here (-202.0/-135.0) missed the skid arm's own hollow cavity entirely --
# direct measurement (docs/structural_analysis.md SS6.4) found the bore's
# nearest material at those stations was the MAIN HORSESHOE RING's wall
# (2.1-3.5 mm away), not the skid tube (13+ mm away). Re-derived by tracing
# the tube's actual inner-cavity center continuously across its full span
# (`middle_shell24_2mm_repaired.stl` Y=188-202, `rear_shell24_2mm_
# repaired.stl` Y=208-233 -- the tube is not yet a separate feature below
# Y~188, still fused to the ring) via cross-section slicing at 2-8 mm
# intervals, identifying the isolated ~140 mm^2 annulus loop (not the
# whole-hull cross-section, which spans the same X range and is easy to
# mistake for it) and averaging its measured (X, Z) center.
#
# Port's measured center is stable across its whole span (-220.0 to -226.5,
# a straight bore fits comfortably inside the ~8.5 mm inner-cavity radius
# anywhere in range). Stbd's is NOT: it measures ~-113.7 to -118.4 on the
# middle-shell side (Y188-200) but ~-127.0 to -127.9 on the rear-shell side
# (Y208-233) -- a genuine ~10 mm discontinuity at the print-split joint
# (Y~203), too large for one straight rod to stay centered in the hollow
# cavity on both sides at once (a stiff 4 mm CF rod cannot bend to follow
# it). -122.0 is a deliberate compromise center chosen to minimize the
# worst-case miss across the full span, not a true center for either side
# -- it stays within the ~6.4 mm safety margin (inner-cavity radius minus
# bore radius) for most of the rear-shell span and all but the earliest
# (Y~188) middle-shell stations, where the tube has only just become a
# separate feature and the miss is a few mm larger than ideal. This is a
# real improvement over the previous constant (which missed the cavity by
# 10-20 mm everywhere), not a perfect fit -- verify by slicer/test-fit
# before fabrication, and see LG-26 for the option of building this as two
# independently-anchored rod segments instead of one straight rod if the
# compromise proves inadequate in practice.
SKID_ROD_BORES = [
    # (x_centre, z_centre, y_start, y_end)
    # R2; R1 (-223.7/-122.0, 18.5/19.0, 173..233).  RE-MEASURE after the rear
    # re-centre (WBS SKID-ROD-RECENTRE): the "10 mm discontinuity" was mostly
    # the rear's 5.9 mm offset, now removed.
    (-53.85, 98.5, 478.70, 538.70),  # port arm
    (47.85, 99.0, 478.70, 538.70),  # stbd arm (compromise center, see above)
]
SKID_ROD_RADIUS = 2.1  # mm — Ø 4.2 mm bore (CF rod 4.0 mm OD + 0.1 mm clearance/side)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _box(x0, x1, z0, z1, y0, y1):
    """
    Return a trimesh.Trimesh box (watertight) matching the specified hull-frame
    X/Z/Y corner coordinates.

    trimesh.creation.box creates a box centred at origin; translate to correct centre.
    """
    dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
    # Hull frame: X=0, Y=1, Z=2  →  trimesh box extents in [X, Y, Z]
    box = trimesh.creation.box(extents=[dx, dy, dz])
    centre = np.array([(x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0])
    box.apply_translation(centre)
    return box


# ---------- flat OPEN mating-face cut (replaces the bore-open cutters) ----------
# Each section's mating end is cut FLAT at the plane below, removing the rounded
# closure cap the Blender hollowing left, so the end becomes a clean flat OPEN
# tube (2 mm wall rim, open bore) into which the splice collar slips.  A planar
# half-space cut cannot leave jagged fragments or bite the dorsal skin (the
# JOINT-01 failure modes), and — verified 2026-07-06 — the manifold3d difference
# of the (closed, watertight) shell with a half-space box yields a watertight
# result whose bore is genuinely open (volume = wall only), because the cut caps
# the 2 mm wall cross-section as a flat annular rim while leaving the interior
# cavity open to the face.
#
# Each plane is that section's last near-full cross-section station toward the
# joint (mapped 2026-07-06 from the baked meshes).  Adjacent sections' planes do
# not coincide (each shell rounds off over its own last ~2-5 mm), so a small
# inter-section gap remains at every joint — this is the DESIGNED collar
# slip-fit / bond line, bridged by the conforming lofted collar + West System
# 105/206 thickened with 406 (see generate_*_splice_collar.py).  (keep_sign: +1
# keeps Y > plane, -1 keeps Y < plane; the cutter removes the other side.)
MATING_PLANES = {
    # (plane_Y, keep_sign).  Planes chosen so every joint's inter-section gap is
    # ~2 mm (the collar slip-fit / bond line): head↔cargo 1.7 mm, cargo↔middle
    # 2.0 mm, middle↔rear 2.0 mm.  Where a section's rounded aft cap is deep
    # (cargo aft, rear fwd) the plane is pulled toward the tip so the gap stays
    # ~2 mm — the face is then a slightly-reduced (still open) section, which the
    # conforming collar bonds to regardless.
    "head_aft": (234.5, -1),     # R2; R1 -71.2
    "cargo_fwd": (236.2, +1),    # R2; R1 -69.5
    "cargo_aft": (434.7, -1),    # R2; R1 129.0
    "middle_fwd": (436.7, +1),   # R2; R1 131.0
    "middle_aft": (508.0, -1),   # R2; R1 202.3
    "rear_fwd": (510.0, +1),     # R2; R1 204.3
}


def _flat_face_cutter(mesh, key):
    """Half-space box that removes the rounded closure cap beyond MATING_PLANES[key],
    leaving a clean flat OPEN tube mating face.  Returns one trimesh box cutter."""
    cut_y, keep_sign = MATING_PLANES[key]
    b = mesh.bounds
    pad = 25.0
    if keep_sign > 0:  # keep Y > cut_y  → remove Y below the plane
        y0, y1 = b[0][1] - pad, cut_y
    else:  # keep Y < cut_y  → remove Y above the plane
        y0, y1 = cut_y, b[1][1] + pad
    return _box(b[0][0] - pad, b[1][0] + pad, b[0][2] - pad, b[1][2] + pad, y0, y1)


def _keel_channel_cutter(section_key):
    """Return the keel-locating-channel box cutter for KEEL_CHANNEL[section_key]
    (shared by process_cargo and process_rear — same geometry construction)."""
    kc = KEEL_CHANNEL[section_key]
    return _box(
        kc["x_range"][0],
        kc["x_range"][1],
        kc["z_range"][0],
        kc["z_range"][1],
        kc["y_range"][0],
        kc["y_range"][1],
    )


def _y_cylinder(x_cen, z_cen, y_start, y_end, radius, sections=32):
    """
    Return a trimesh cylinder aligned with the hull Y axis (positive aft).

    trimesh.creation.cylinder produces a Z-axis cylinder; rotate 90° about X to
    align with Y.
    """
    length = y_end - y_start
    cyl = trimesh.creation.cylinder(radius=radius, height=length, sections=sections)
    # Rotate 90° about +X: Z-axis becomes +Y-axis
    rot = trimesh.transformations.rotation_matrix(np.pi / 2.0, [1.0, 0.0, 0.0])
    cyl.apply_transform(rot)
    y_cen = (y_start + y_end) / 2.0
    cyl.apply_translation([x_cen, y_cen, z_cen])
    return cyl


CAVITY_JUNK_FLOOR = 5.0  # mm^2 — loops smaller than this are mesh artifacts
# (degenerate slivers, boss/rib details), never the
# real inner-cavity boundary; see HOLE-01 fix note.


def _inner_cavity_polygon(mesh, y, margin):
    """
    Return the shell's inner-cavity cross-section (X, Z) at hull Y = y, inset by
    `margin` mm, or None if no valid cross-section is found at that station.

    A 2 mm-wall hollow shell sliced at any interior Y produces, ideally, two
    closed loops: the outer skin boundary (largest area) and the inner cavity
    boundary (second-largest). In practice the slicer can also return several
    tiny sliver loops from mesh detail or float32 voxel-remesh noise — taking
    the SMALLEST loop above a trivial area threshold (the original approach)
    picked up these slivers instead of the real cavity, which silently shrank
    or emptied the cutter (see HOLE-01 fix note on FACE_BORE_Y_RANGES above).
    The second-largest loop, with a sanity floor (CAVITY_JUNK_FLOOR) well
    above any plausible artifact, is the robust choice. Insetting it (negative
    buffer) keeps the returned polygon strictly inside the cavity, away from
    the inner wall.
    """
    section = mesh.section(plane_origin=[0.0, y, 0.0], plane_normal=[0.0, 1.0, 0.0])
    if section is None:
        return None
    polys = []
    for loop in section.discrete:
        arr = np.asarray(loop)
        p = Polygon(arr[:, [0, 2]])
        if p.is_valid and p.area > CAVITY_JUNK_FLOOR:
            polys.append(p)
    if len(polys) < 2:
        return None
    polys.sort(key=lambda p: p.area, reverse=True)
    inset = polys[1].buffer(-margin)
    return None if inset.is_empty else inset


def _bore_open_cutter(
    mesh, y_range, margin=FACE_BORE_MARGIN, samples=FACE_BORE_SAMPLES
):
    """
    Build a bore-open cutter for a joint face that is, by construction, always
    inside the shell's measured inner cavity across the given hull-Y span —
    it can never reach the inner wall, let alone punch through the outer skin
    (see HOLE-01 fix note on FACE_BORE_Y_RANGES above).

    Lofted per-segment construction: the cavity cross-section is measured at
    `samples` stations spanning y_range, and a separate prism is extruded
    between each consecutive pair of stations using the INTERSECTION of just
    those two stations' (inset) cavity polygons. This follows a tapering
    cavity (e.g. near a section's narrowing nose/tail) instead of one global
    intersection across the whole span, which a single local pinch point
    would collapse to empty even though most of the span has plenty of
    clearance. A segment whose pair-wise intersection is empty is simply
    skipped (a real local pinch — nothing safe to cut there); the function
    only raises if EVERY segment across the whole span is empty.
    """
    ys = np.linspace(y_range[0], y_range[1], samples)
    polys = [_inner_cavity_polygon(mesh, y, margin) for y in ys]

    segments = []
    for i in range(len(ys) - 1):
        p0, p1 = polys[i], polys[i + 1]
        if p0 is None or p1 is None:
            continue
        seg_poly = p0.intersection(p1)
        if seg_poly.is_empty or seg_poly.area < 1.0:
            continue
        if seg_poly.geom_type == "MultiPolygon":
            seg_poly = max(seg_poly.geoms, key=lambda g: g.area)
        height = ys[i + 1] - ys[i]
        extrusion = trimesh.creation.extrude_polygon(seg_poly, height=height)
        # extrude_polygon builds (x, y, z) = (poly_x, poly_y, [0, height]);
        # remap to hull frame: hull_X = poly_x, hull_Z = poly_y,
        # hull_Y = z + ys[i].
        remap = np.array(
            [
                [1.0, 0.0, 0.0, 0.0],
                [0.0, 0.0, 1.0, ys[i]],
                [0.0, 1.0, 0.0, 0.0],
                [0.0, 0.0, 0.0, 1.0],
            ]
        )
        extrusion.apply_transform(remap)
        segments.append(extrusion)

    if not segments:
        raise RuntimeError(
            f"_bore_open_cutter: no safe inner-cavity opening anywhere across "
            f"y_range={y_range} (margin={margin} mm) — narrow y_range or "
            f"reduce margin and re-survey this joint"
        )
    # Return each segment as its own watertight solid rather than one
    # concatenated mesh: adjacent segments' polygons can differ slightly
    # (different pairwise intersections), so gluing them into a single mesh
    # risks non-manifold seams at the shared Y plane. _subtract_all() already
    # takes a list and subtracts cutters one at a time, so independent
    # segments are the natural fit.
    return segments


def _to_manifold_volume(mesh):
    """
    Round-trip the mesh through manifold3d's Manifold constructor to repair the small
    number of non-manifold edges (typically 4–6 degenerate float32 triangles) that the
    voxel-remesh + boolean pipeline leaves in the baked STLs.

    manifold3d silently drops degenerate topology and returns a guaranteed 2-manifold.
    The head, cargo, and rear shells need this pass; the middle is already a volume.
    """
    if mesh.is_volume:
        return mesh
    # 2026-12-12: a reloaded float32 STL arrives unwelded, so is_volume is False although the shell
    # is closed.  Weld first; repairing an unwelded mesh through float32 manifold3d returned the
    # FILLED solid for the 0.080 in middle (2.34e6 mm3 vs 2.36e5).
    welded = mesh.copy()
    welded.merge_vertices()
    if welded.is_volume:
        return welded
    mf = _manifold_from_trimesh(welded)
    out = mf.to_mesh()
    repaired = trimesh.Trimesh(
        vertices=np.array(out.vert_properties, dtype=np.float64),
        faces=np.array(out.tri_verts, dtype=np.int64),
        process=False,
    )
    # No fix_normals(): manifold3d's output is already consistently oriented, and fix_normals turns
    # EVERY component outward -- it flips a capped shell's separate inner cavity surface and adds the
    # cavity to the volume (0.080 in middle: 2.34e6 mm3 instead of 2.36e5; 2026-12-12).
    return repaired


def _manifold_from_trimesh(tm):
    """trimesh.Trimesh -> manifold3d.Manifold, float64 and welded.

    2026-12-12 (0.080 in hull rebuild): a reloaded float32 STL arrives unwelded; handed to
    manifold3d unwelded and in float32 at hull-frame coordinates, the shell was misread and the
    cutter subtraction returned the filled solid (middle 2.31e6 mm3 vs 2.36e5).  Weld first."""
    import manifold3d as _m3
    m = _m3.Mesh64(vert_properties=np.asarray(tm.vertices, dtype=np.float64),
                   tri_verts=np.asarray(tm.faces, dtype=np.uint64))
    m.merge()
    return _Manifold(m)


def _trimesh_from_manifold(man):
    """manifold3d.Manifold -> trimesh.Trimesh (float64 vertices)."""
    msh = man.to_mesh()
    return trimesh.Trimesh(
        vertices=np.asarray(msh.vert_properties, dtype=np.float64)[:, :3],
        faces=np.asarray(msh.tri_verts, dtype=np.int64),
        process=False,
    )


def _subtract_all(shell, cutters):
    """
    Subtract ALL cutters from the shell in ONE robust manifold3d expression:
    union every cutter into a single Manifold, then evaluate  shell - union.

    MESH-01 fix (2026-06-30): the previous implementation subtracted cutters
    one at a time with trimesh.boolean.difference(engine="manifold") plus a
    per-step _to_manifold_volume "repair" on a ~1.4 M-face shell, then dropped
    sub-1000-face junk.  That fragile sequential round-trip is the actual root
    cause of MESH-01 — it left the published cargo/middle/rear shells
    non-watertight and fragmented (cargo: 71 131 disconnected bodies,
    is_watertight=False; TODO.md MESH-01).

    Boolean subtraction/union of closed 2-manifolds is closed by construction,
    so unioning the cutters and doing a single difference is both robust
    (guaranteed watertight out, no compounding degenerate slivers, no junk
    components to sweep) and far faster than dozens of full-mesh round-trips.
    This is the same manifold3d-direct approach proven on the cargo section by
    merge_cargo_interior.py (watertight=True, single body, volume = the
    structural_analysis.md mass-budget figure).  CUT_OVERLAP (finite clearance
    past coincident surfaces) is still applied on the cutter geometry so no cut
    face lands exactly on an existing wall.
    """
    if not cutters:
        return shell
    shell_man = _manifold_from_trimesh(shell)
    neg = None
    for cutter in cutters:
        cm = _manifold_from_trimesh(cutter)
        neg = cm if neg is None else (neg + cm)
    result = _trimesh_from_manifold(shell_man - neg)

    # Post-boolean cleanup (2026-07-02, MESH-01 follow-up): the manifold3d ->
    # trimesh round trip can leave a small number (observed: 1-2) of zero-area
    # degenerate triangles at cut boundaries where float64 (manifold3d output)
    # is later re-quantized to float32 on binary STL export. These degenerate
    # faces show up as spurious non-manifold edges / isolated near-zero-volume
    # "junk" bodies only AFTER the STL round trip, even though the in-memory
    # result reports watertight=True. Stripping them here (before export)
    # keeps the exported file watertight through the float32 round trip too.
    # See TODO.md MESH-01 for the incident writeup (found while regenerating
    # the middle shell — 2 non-manifold edges / one 2-face 0-volume fragment).
    result.update_faces(result.nondegenerate_faces())
    result.remove_unreferenced_vertices()
    return result


def _stamp_header_export(mesh, out_path, shell_name):
    """
    Write the mesh as binary STL with the aircraft-frame R2 marker in the 80-byte header.

    Stamping the marker on the output means bake_hull_frame.py --check will see the
    file as already baked (the geometry is already in hull frame; we are only adding
    features, not re-applying a placement transform).
    """
    count = len(mesh.faces)
    tris = mesh.vertices[mesh.faces]  # (N, 3, 3) float64

    # Recompute normals from CCW winding
    e1 = tris[:, 1, :] - tris[:, 0, :]
    e2 = tris[:, 2, :] - tris[:, 0, :]
    normals = np.cross(e1, e2)
    lengths = np.linalg.norm(normals, axis=1, keepdims=True)
    safe = np.where(lengths > 0.0, lengths, 1.0)
    normals = np.where(lengths > 0.0, normals / safe, 0.0)

    rec_dtype = np.dtype([("data", "<f4", (12,)), ("attr", "<u2")])
    assert rec_dtype.itemsize == 50
    rec = np.zeros(count, dtype=rec_dtype)
    rec["data"][:, 0:3] = normals.astype("<f4")
    rec["data"][:, 3:12] = tris.reshape(count, 9).astype("<f4")

    header_str = (
        MARKER + b" " + shell_name.encode("ascii") + b" structural-features 2026-06-14"
    )
    header = header_str[:80].ljust(80, b"\0")

    with open(out_path, "wb") as fh:
        fh.write(header)
        fh.write(struct.pack("<I", count))
        fh.write(rec.tobytes())


def _export_ring_profile(shell_mesh, y_station, csv_path):
    """
    Slice the shell at hull Y = y_station and write the inner cross-section boundary
    as a two-column (X, Z) CSV.

    If multiple paths are found at the section, all paths are concatenated (separated
    by a blank row sentinel) so the DXF operator can identify inner vs outer wall.
    """
    section = shell_mesh.section(
        plane_origin=[0.0, y_station, 0.0],
        plane_normal=[0.0, 1.0, 0.0],
    )
    if section is None:
        print(f"    [WARN] no cross-section found at Y={y_station} for CSV export")
        return

    os.makedirs(os.path.dirname(csv_path), exist_ok=True)
    with open(csv_path, "w", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(["X_mm", "Z_mm", "path_index"])
        for idx, entity in enumerate(section.entities):
            pts = section.vertices[entity.points]
            for pt in pts:
                writer.writerow([f"{pt[0]:.3f}", f"{pt[2]:.3f}", idx])
            writer.writerow(["", "", ""])  # blank row between paths

    all_pts = section.vertices
    print(
        f"    ring profile @ Y={y_station}: {len(section.entities)} paths, "
        f"{len(all_pts)} vertices → {os.path.basename(csv_path)}"
    )


# ---------------------------------------------------------------------------
# Per-shell processing
# ---------------------------------------------------------------------------


def process_head(mesh):
    """
    Head section structural features:
      - bore-open aft face (Joint 1, hull Y ≈ -71 mm)
      (Joint 1 boss-pin bores removed 2026-07-06 — head/cargo splice collar
       now provides alignment; see module docstring.)
    """
    mesh = _to_manifold_volume(mesh)
    print("  [head] building cutters …")
    cutters = []

    # Flat OPEN aft mating face (Joint 1) — removes the rounded closure cap,
    # leaving a clean flat open tube the head/cargo splice collar slips into.
    cutters.append(_flat_face_cutter(mesh, "head_aft"))

    # Joint 1 boss-pin bores REMOVED (2026-07-06) — the head/cargo splice
    # collar secures and aligns the joint; no dowel bores are cut.

    print(f"  [head] subtracting {len(cutters)} cutters …")
    return _subtract_all(mesh, cutters)


def process_cargo(mesh):
    """
    Cargo section structural features:
      (pre-repair: manifold3d round-trip to remove degenerate float32 edges)
      - bore-open fwd face (Joint 1)
      - bore-open aft face (Joint 2)
      - keel locating channel
      - ring-frame pocket at Y = +30 mm
      (Joint 1/2 boss-pin bores removed 2026-07-06 — splice collars align.)
    """
    mesh = _to_manifold_volume(mesh)
    print("  [cargo] building cutters …")
    cutters = []

    # Flat OPEN fwd + aft mating faces (Joints 1 + 2).
    for key in ("cargo_fwd", "cargo_aft"):
        cutters.append(_flat_face_cutter(mesh, key))

    # Joint 1/2 boss-pin bores REMOVED (2026-07-06) — splice collars align.
    # (Cargo is DELEGATED to merge_cargo_interior.py; this path is retained
    #  for completeness only.)

    # Keel locating channel
    cutters.append(_keel_channel_cutter("cargo"))

    # Ring-frame pocket at Y = +30 mm (4 side cutters)
    for xm, xx, zm, zx, ym, yx in RING_POCKETS["cargo_Y30"]:
        cutters.append(_box(xm, xx, zm, zx, ym, yx))

    print(f"  [cargo] subtracting {len(cutters)} cutters …")
    return _subtract_all(mesh, cutters)


def process_middle(mesh):
    """
    Middle section structural features:
      - bore-open fwd face (Joint 2)
      - bore-open aft face (Joint 3)
      - 2× CF skid-rod bores (port + stbd)
      (Joint 2/3 boss-pin bores removed 2026-07-06 — splice collars align.)
    """
    mesh = _to_manifold_volume(mesh)
    print("  [middle] building cutters …")
    cutters = []

    # Flat OPEN fwd + aft mating faces (Joints 2 + 3) — clean flat open tubes
    # for the cargo/middle and middle/rear splice collars.
    for key in ("middle_fwd", "middle_aft"):
        cutters.append(_flat_face_cutter(mesh, key))

    # Joint 2/3 boss-pin bores REMOVED (2026-07-06) — splice collars align.

    # CF skid-rod bores
    for x_cen, z_cen, y0, y1 in SKID_ROD_BORES:
        cutters.append(_y_cylinder(x_cen, z_cen, y0, y1, SKID_ROD_RADIUS))

    print(f"  [middle] subtracting {len(cutters)} cutters …")
    return _subtract_all(mesh, cutters)


def process_rear(mesh):
    """
    Rear section structural features:
      - bore-open fwd face (Joint 3)
      - keel locating channel
      - ring-frame pocket at Y = +290 mm
      - 2× CF skid-rod bores (port + stbd)
      (Joint 3 boss-pin bores removed 2026-07-06 — splice collars align.)
    """
    mesh = _to_manifold_volume(mesh)
    print("  [rear] building cutters …")
    cutters = []

    # Flat OPEN fwd mating face (Joint 3).
    cutters.append(_flat_face_cutter(mesh, "rear_fwd"))

    # Joint 3 boss-pin bores REMOVED (2026-07-06) — splice collars align.

    # Keel locating channel
    cutters.append(_keel_channel_cutter("rear"))

    # Ring-frame pocket at Y = +290 mm
    for xm, xx, zm, zx, ym, yx in RING_POCKETS["rear_Y290"]:
        cutters.append(_box(xm, xx, zm, zx, ym, yx))

    # CF skid-rod bores
    for x_cen, z_cen, y0, y1 in SKID_ROD_BORES:
        cutters.append(_y_cylinder(x_cen, z_cen, y0, y1, SKID_ROD_RADIUS))

    print(f"  [rear] subtracting {len(cutters)} cutters …")
    return _subtract_all(mesh, cutters)


# ---------------------------------------------------------------------------
# Verification gate
# ---------------------------------------------------------------------------


def verify(mesh, name):
    """
    Manufacturing-watertight gate: no open boundary edges, no non-manifold edges,
    no small junk fragments (< JUNK_FACE_LIMIT faces), winding consistent, and
    `mesh.is_watertight` true.  Body count is NOT capped — a properly hollowed
    2 mm shell legitimately splits into 2+ large components (outer surface +
    disconnected inner surface, which never share an edge; rear additionally has
    skid/pod cavity lobes).  See verify_shells.py module docstring for the
    empirical confirmation (signed sub-volumes summing to the exact
    structural_analysis.md mass-budget figures).

    MESH-01 fix (2026-06-16): the previous gate only checked open-boundary edges
    (count == 1) and a 64-500-face junk-component window.  It missed non-manifold
    edges (count > 2, the actual defect signature left by near-coincident cutter
    faces) and never hard-required `is_watertight` — so it reported "PASS" on
    shells that were not watertight and, in the rear shell's case, fragmented into
    multiple disconnected solid islands.  An initial fix over-corrected to require
    exactly 1 body, which incorrectly failed the legitimate outer+inner double-wall
    topology; reverted in favour of a junk-fragment-size check.  See TODO.md
    MESH-01 for the full incident writeup.
    """
    JUNK_FACE_LIMIT = 64

    edge_counts = np.bincount(
        mesh.edges_unique_inverse,
        minlength=len(mesh.edges_unique),
    )
    b_count = int(np.sum(edge_counts == 1))  # open boundary edges
    nm_count = int(np.sum(edge_counts > 2))  # non-manifold edges

    comps = mesh.split(only_watertight=False)
    bodies = len(comps)
    junk = [c for c in comps if len(c.faces) < JUNK_FACE_LIMIT]

    status = (
        "PASS"
        if (
            b_count == 0
            and nm_count == 0
            and not junk
            and mesh.is_winding_consistent
            and mesh.is_watertight
        )
        else "FAIL"
    )
    print(
        f"    verify {name}: {status}  "
        f"boundary={b_count}  nonmanifold={nm_count}  bodies={bodies}  "
        f"junk_fragments={len(junk)}  "
        f"winding={mesh.is_winding_consistent}  "
        f"watertight={mesh.is_watertight}  "
        f"vol={mesh.volume:.0f} mm³  "
        f"faces={len(mesh.faces):,}"
    )
    return status == "PASS"


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main():
    """Process all four fuselage shells and export ring-frame profiles."""
    print("=== add_structural_features.py  Rev R1  2026-06-14 ===")

    processors = {
        "head": process_head,
        "cargo": process_cargo,
        "middle": process_middle,
        "rear": process_rear,
    }

    # Which open_mating_faces.APERTURES entries each shell owns — matches
    # MATING_PLANES above. cargo/rear are delegated elsewhere (SKIP below) so
    # they enforce their own apertures in merge_cargo_interior.py /
    # regen_rear_interior.py, not here.
    SHELL_APERTURES = {
        "head": ("head_aft",),
        "middle": ("middle_fwd", "middle_aft"),
    }

    # Ring-frame profile export: slice BEFORE modification (geometry unchanged at
    # those Y stations — ring pockets only affect a 2.5 mm Y slice).
    print("\n--- ring-frame inner-profile CSV export ---")
    cargo_mesh_raw = trimesh.load(SHELLS["cargo"], process=True)
    rear_mesh_raw = trimesh.load(SHELLS["rear"], process=True)
    _export_ring_profile(
        cargo_mesh_raw,
        335.7,  # R2; R1 Y 30
        os.path.join(RING_CSV_DIR, "ring_cargo_Y30_inner.csv"),
    )
    _export_ring_profile(
        rear_mesh_raw,
        595.7,  # R2; R1 Y 290
        os.path.join(RING_CSV_DIR, "ring_rear_Y290_inner.csv"),
    )

    # Cargo is now processed by airframe/blender-scripts/merge_cargo_interior.py,
    # which starts from the CLEAN Blender source and merges the joint features
    # AND all cargo interior features (doors, wing, bosses, interior-wall
    # removal) in one robust manifold3d pass (TODO.md §1.1.1.0a).  Running the
    # joint cuts here as well would double-process the cargo joints, so cargo is
    # skipped.  Middle and rear still need a clean-source regeneration pass with
    # the MESH-01-fixed _subtract_all above (TODO.md MESH-01 / §1.1.1.0a).
    # Rear is handled by airframe/blender-scripts/regen_rear_interior.py (like
    # cargo → merge_cargo_interior.py), NOT by this "cut the already-baked
    # published STL" flow.  The rear source is a delicate 3-body solid (main
    # shell + 2 disconnected inside-out cavity shells netting to 247 239 mm³);
    # the bake step's float32 STL write at the rear's large hull-frame Y
    # (≈+203..+384) splits coincident vertices so a reload no longer welds
    # watertight and manifold3d then inflates the volume to ~357 k — the old
    # "REAR STILL BROKEN" symptom (TODO.md MESH-01).  regen_rear_interior.py
    # avoids that by baking IN MEMORY (float64) and cutting before any float32
    # round-trip; it produces a clean watertight rear (0 boundary, single body,
    # 246 769 mm³).  RESOLVED 2026-07-06.
    SKIP = {"cargo", "rear"}

    results = {}
    for name, path in SHELLS.items():
        if name in SKIP:
            print(f"\n--- {name}: SKIPPED (see merge_cargo_interior.py) ---")
            continue
        print(f"\n--- {name} ({path}) ---")
        mesh = trimesh.load(path, process=True)
        print(f"  loaded: {len(mesh.faces):,} faces  vol={mesh.volume:.0f} mm³")

        modified = processors[name](mesh)

        print(f"  after:  {len(modified.faces):,} faces  vol={modified.volume:.0f} mm³")

        # Allowlist enforcement (2026-09-05): re-assert this shell's own known
        # mating apertures are open, unconditionally, before verify()/export —
        # see tools/open_mating_faces.py and the module-level note above.
        for aperture in SHELL_APERTURES.get(name, ()):
            modified, changed, note = omf.ensure_open(modified, aperture)
            print(f"  {note}")

        passed = verify(modified, name)

        # Write output with R2 frame header (geometry already in the aircraft frame;
        # no placement transform applied — only boolean subtractions).
        _stamp_header_export(modified, path, name.capitalize() + "_Shell")
        print(f"  written → {path}")
        results[name] = "PASS" if passed else "FAIL"

    # Summary
    print("\n=== Summary ===")
    for name, status in results.items():
        print(f"  {name:10s}: {status}")
    any_fail = any(s == "FAIL" for s in results.values())
    if any_fail:
        print(
            "\nWARN: one or more shells failed verification — inspect before printing."
        )
        sys.exit(1)
    else:
        print("\nAll shells PASS manufacturing-watertight gate.")
        print(
            "Run: python3 tools/bake_hull_frame.py --check  (to confirm R2 frame marker)"
        )
        print(
            "Slicer verification of feature positions is required before first print."
        )


if __name__ == "__main__":
    main()
