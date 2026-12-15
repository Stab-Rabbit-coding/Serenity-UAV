#!/usr/bin/env python3
"""nacelle64_wing_fairing.py -- OD-17 option D: the wing-fixed aft fairing and rounded end plate.

Builds the published part decided by the owner on 2026-11-11
(docs/NACELLE_64MM_POWER_CROSSING_BRIEF.md,
"Option D with an aft fairing behind the collar" and "Junction CFD"):

  * a wing-fixed fairing BEHIND the rotating collar (the collar is the section's round nose); its
    section is the NACA 4-digit symmetric tail from the collar line back to the wing trailing-edge
    line, which is measured on the wing mesh and extended outboard;
  * a rounded end plate where the fairing meets the wing tip: 0.24 in (6 mm) convex rounding, a
    0.04 in (1 mm) wall, then a 0.24 in (6 mm) concave fillet that ends tangent to the wing
    (the case that CFD showed 14 % less drag than the 1.50 in glove,
    tools/od17_junction_cfd/geom.py);
  * the wing's own 22.8 deg trailing-edge taper is kept (owner, 2026-11-11).

Built in the nacelle-local frame of nacelle64_assembly_check.py (stbd, pylon +X), then written in
the
hull frame (R2) for both sides (port = X mirror), next to the wing STLs.  The part is bonded to the
wing; it is cut away from the wing mesh so the two never interpenetrate.

Printable-wall deviation from the CFD shape (recorded in the brief and WBS, OD17-FAIR-WALL): the CFD
body had zero wall where the fairing meets the collar bore (outer half-thickness equal to the bore
radius).  AGENTS.md section 7 requires a 2.0 mm minimum wall, so the outer half-thickness at the
tilt axis here is bore radius + 0.079 in (2.0 mm), and the trailing edge is truncated at 0.079 in
(2.0 mm).  The section is otherwise the CFD shape.

Trunnion interface I-C + R-E (owner, 2026-12-14; docs/TRUNNION_POD_INTERFACE_BRIEF.md):
  * the collar rim and trunnion flange grew to r 28.8 (#2-56 flange screws outside the magnet
    carrier), so the section scales up: bore r 29.8, outer half-thickness at the axis r 31.8 (was
    28.0 / 30.0, +6 %; the OD-17 junction CFD drag figure is stale until re-run);
  * the fairing carries the R-E KEEPER: two ribs on its aft half straddle the groove round the pod
    collar's keeper band (pod KEEPER_RING_U / KEEPER_GROOVE_U); a 0.065 in nylon line pushed in
    tangentially from the front through groove and ribs holds the nacelle on the spar both ways.
    The fairing stays BONDED to the wing (screws were rejected 2026-12-14: near the tip the wing is
    a shell, solid only 3.3 mm between the spar bore and its internal void).  Pull the wire and the
    nacelle slides off; everything on it is r <= 28.8, inside the ribs' r 29.0.

Usage:  python3 tools/nacelle64_wing_fairing.py [--write] [--json OUT.json]
        (reads the published wing, pinion STLs; --write writes
        airframe/stls/wings/wing_tip_fairing_*.stl)

Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP
AI note: Written by Claude (Anthropic) under the author's direction, 2026-11-11; the outline, the
NACA
         tail and the end-plate profile follow tools/nacelle64_optD_aft_fairing.py and
         tools/od17_junction_cfd/geom.py (same author and AI).
Sources: NACA 4-digit thickness distribution (Abbott and von Doenhoff, Theory of Wing Sections,
         eq. 6.1 form, as already used by the two tools above); material density from
         tools/sls_materials.py (3D Systems DuraForm PA CF, 3DS-30108A, ASTM D792) [REF-MAT-015].
License: CERN-OHL-W-2.0 -- see LICENSES/CERN-OHL-W 2.0 (SPDX-License-Identifier: CERN-OHL-W-2.0)
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import manifold3d as m
import numpy as np
import trimesh
from shapely.geometry import LineString, Polygon

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nacelle64_assembly_check as a  # noqa: E402
import sls_materials as sm  # noqa: E402

PZ = a.PIVOT_Z
# collar RIM / trunnion flange radius (pod COLLAR_RIM_OD / 2, I-C 2026-12-14; was 27.0, the tube)
R_COL = 28.8
CLR = 1.0                       # running clearance, collar to fairing bore
WALL = 2.0                      # outer thickening at the tilt axis (OD-24 item 2, CFD hold)
R_BORE = R_COL + CLR            # 28.0
R_OUT = R_BORE + WALL           # 30.0: outer half-thickness at the tilt axis
X0F = 52.8                      # 1.0 mm outboard of the pod's collar flare (pod X <= 51.8)
XA = a.SEAT + 2.0               # wing-tip pad face + 2 mm: the end plate starts here
R1 = R2 = 6.0                   # convex rounding / concave fillet
WALL_EP = 1.0                   # near-vertical wall between them
DMAX = 16.4                     # offset between fairing and wing outlines at the end plate
# The fillet stops at 94 % of the way (0.04 in (1 mm) of lip left), not on the wing surface:
# a tangent toe is a zero-thickness contact line.
FILLET_TOE = 0.94
SPAN = R1 + WALL_EP + R2
NS = 90                         # points per half-ring
RHO = sm.rho_g_mm3(sm.PA_CF)    # g/mm^3
# Hollow shell, foam filled (owner 2026-11-11: the fairing is not structural; minimum skin that
# holds its shape with a foam core).  Skin 1.5 mm: owner OD-24 item 4 / OD-25 option A, 2026-11-11,
# the foam-backed non-load-bearing row of docs/SLS_MIN_WALL_THICKNESS.md (interim PA CF floor; the
# earlier "1.0 mm SLS process minimum" mis-cited REF-MFG-001 p. 15, a tank wall).
# Foam: 2 lb/ft3 (32.04 kg/m3) closed-cell PU, BOM FOAM-PU-2LB (AGENTS.md section 7).  Two
# fill/vent holes through the outboard cap double as the SLS powder-escape holes
# (> 2 mm [REF-MFG-001 p. 6]).
SKIN = 1.5
RHO_FOAM = 32.04e-6             # g/mm^3, 2 lb/ft3
HOLE_D = 4.0                    # fill / vent / powder-escape hole, 0.16 in
# R-E keeper (owner 2026-12-14): wire lock.  Pod groove at part u -3.65..-1.85, floor r 28.0, in a
# band at r 28.8.  The fairing ribs (r 29.0 .. bore) flank it: 0.2 mm radial running clearance over
# the band, and the 1/16 in wire (centre r 28.9, r 28.1..29.7) sits between them under the bore.
KEEPER_GROOVE_U = (-3.65, -1.85)             # part u, mm (u = local X - TRUNNION_X0)
RIB_W = 2.0                                  # mm, each rib, axially (AGENTS.md section 7 wall)
RIB_R_IN = 29.0                              # mm
WIRE_D = 0.065 * 25.4                        # 0.065 in nylon line (MASS-01; was 1/16 in brass)
WIRE_R = 28.9                                # mm, centre radius of the pre-bent wire
YZ = np.array([[0, 1, 0, 0], [0, 0, 1, 0], [1, 0, 0, 0]], float)


def naca_half(xc: Any, t: float) -> Any:
    """NACA 4-digit half-thickness / chord at x/c, for thickness ratio t."""
    return 5 * t * (0.2969 * np.sqrt(xc) - 0.1260 * xc - 0.3516 * xc ** 2 + 0.2843 * xc ** 3
                    - 0.1036 * xc ** 4)


class Builder:
    def __init__(self, wing: m.Manifold, pinion: m.Manifold):
        self.wing, self.pinion = wing, pinion
        self.s = 0.5 * (1 - np.cos(np.linspace(0, np.pi, NS)))
        x1, x2 = 90.0, 150.0
        self.te_k = (self._te_at(x2) - self._te_at(x1)) / (x2 - x1)
        self.te_z1 = self._te_at(x1)

    def _te_at(self, x: float) -> float:
        polys = self.wing.transform(YZ).slice(float(x)).to_polygons()
        if not polys:
            raise SystemExit(f"wing has no section at X {x} mm")
        return max(float(np.max(np.asarray(p)[:, 1])) for p in polys)

    def z_te(self, x: float) -> float:
        """Trailing-edge line of the wing, measured on the mesh, extended outboard."""
        return self.te_z1 + self.te_k * (x - 90.0)

    def outline(self, x: float):
        """(z, y_low, y_high) of the fairing section at span station x."""
        zte = self.z_te(x)
        c = (zte - PZ) / 0.70                       # chord: the collar line is x/c = 0.30
        t = 2 * R_OUT / c / (2 * naca_half(0.30, 1.0))
        z = PZ + self.s * (zte - PZ)
        yh = np.maximum(naca_half(0.30 + (z - PZ) / c, t) * c, WALL / 2)   # 2 mm TE truncation
        return z, -yh, yh

    def wing_outline(self, x: float):
        g: Any = None
        for p in self.wing.transform(YZ).slice(float(x)).to_polygons():
            pg = Polygon(p).buffer(0)
            g = pg if g is None else g.symmetric_difference(pg)
        zmin, zmax = g.bounds[1], g.bounds[3]
        z = zmin + 0.2 + self.s * (zmax - zmin - 0.4)
        up, lo = [], []
        for zz in z:
            seg = g.intersection(LineString([(-80, zz), (80, zz)]))
            b = seg.bounds if not seg.is_empty else (0.0, 0.0, 0.0, 0.0)
            up.append(b[0])
            lo.append(b[2])
        return z, np.array(up), np.array(lo)

    @staticmethod
    def ep_frac(sv: float) -> float:
        """Offset fraction (0 fairing outline, 1 wing) at distance sv along the end plate."""
        if sv <= R1:
            dlt = R1 - np.sqrt(max(R1 ** 2 - sv ** 2, 0.0))
        elif sv <= R1 + WALL_EP:
            dlt = R1 + (DMAX - R1 - R2) * (sv - R1) / WALL_EP
        else:
            q = sv - R1 - WALL_EP
            dlt = DMAX - R2 + np.sqrt(max(R2 ** 2 - (R2 - q) ** 2, 0.0))
        return min(dlt / DMAX, FILLET_TOE)

    def loft(self) -> m.Manifold:
        xs_gap = list(np.linspace(X0F, XA, 12))
        sv = np.r_[np.linspace(0, R1, 10), np.linspace(R1 + 0.1, R1 + WALL_EP, 4),
                   np.linspace(R1 + WALL_EP + 0.1, SPAN, 10)]
        xs = xs_gap + list(XA + sv[1:])
        fs = [0.0] * len(xs_gap) + [self.ep_frac(v) for v in sv[1:]]
        za, ua, la = self.outline(XA)
        zb, ub, lb = self.wing_outline(XA + SPAN)
        rings = []
        for x, f in zip(xs, fs):
            if x <= XA:
                z, u, lo = self.outline(x)
            else:
                z = (1 - f) * za + f * zb
                u = (1 - f) * ua + f * ub
                lo = (1 - f) * la + f * lb
            rings.append(np.vstack([np.c_[np.full(NS, x), u, z],
                                    np.c_[np.full(NS, x), lo, z][::-1][1:-1]]))
        n = len(rings[0])
        verts = np.vstack(rings)
        faces = []
        for i in range(len(rings) - 1):
            for j in range(n):
                a0, a1 = i * n + j, i * n + (j + 1) % n
                b0, b1 = a0 + n, a1 + n
                faces += [[a0, b0, b1], [a0, b1, a1]]
        for i, rev in ((0, True), (len(rings) - 1, False)):
            cid = len(verts)
            verts = np.vstack([verts, rings[i].mean(axis=0)])
            for j in range(n):
                p_, q_ = i * n + j, i * n + (j + 1) % n
                faces.append([cid, q_, p_] if rev else [cid, p_, q_])
        mesh = trimesh.Trimesh(verts, faces, process=True)
        mesh.fix_normals()
        return a.to_man(mesh)

    def ribs(self) -> m.Manifold:
        """R-E keeper ribs: r RIB_R_IN..bore, RIB_W wide each side of the groove, aft half only."""
        out = None
        x0 = a.TRUNNION_X0
        for u0, u1 in ((KEEPER_GROOVE_U[0] - RIB_W, KEEPER_GROOVE_U[0]),
                       (KEEPER_GROOVE_U[1], KEEPER_GROOVE_U[1] + RIB_W)):
            ring = (m.Manifold.cylinder(u1 - u0, R_BORE + 0.5, R_BORE + 0.5, 160)
                    - m.Manifold.cylinder(u1 - u0, RIB_R_IN, RIB_R_IN, 160)).rotate(
                [0, 90, 0]).translate([x0 + u0, 0, PZ])
            aft = m.Manifold.cube([u1 - u0 + 2, 2 * R_BORE + 4, R_BORE + 2]).translate(
                [x0 + u0 - 1, -R_BORE - 2, PZ])
            out = (ring ^ aft) if out is None else out + (ring ^ aft)
        return out

    def part(self) -> m.Manifold:
        body = self.loft()
        x_hi = XA + SPAN + 2.0
        bore = m.Manifold.cylinder(x_hi - X0F + 4, R_BORE, R_BORE, 160).rotate(
            [0, 90, 0]).translate([X0F - 2, 0, PZ])
        pc = self.pinion.bounding_box()
        cy, cz = 0.5 * (pc[1] + pc[4]), 0.5 * (pc[2] + pc[5])
        pocket = m.Manifold.cylinder(x_hi - X0F + 4, 7.2, 7.2, 48).rotate(
            [0, 90, 0]).translate([X0F - 2, cy, cz])
        return (body - bore + self.ribs()) - pocket - self.wing

    def section_poly(self, x: float) -> Polygon:
        z, u, lo = self.outline(x)
        return Polygon(list(zip(u, z)) + list(zip(lo[::-1], z[::-1]))).buffer(0)

    def cavity(self, skin: float) -> tuple[m.Manifold, list[tuple[float, float]]]:
        """Foam cavity: the fairing section shrunk by `skin`, kept `skin` clear of the collar bore,
        the pinion pocket, the outboard face and the wing tip pad face.  The aft-fairing section is
        convex, so the body between two stations is the convex hull of their two sections.
        Also returns the (y, z) centres of the two fill/vent holes in the outboard cap."""
        x_tip = a.SEAT                                 # wing tip pad face
        xs = np.linspace(X0F + skin, x_tip - skin, 10)
        secs = []
        for x in xs:
            pg = self.section_poly(x).buffer(-skin)
            secs.append(np.c_[np.full(len(pg.exterior.coords), x), np.asarray(pg.exterior.coords)])
        inner = None
        for p0, p1 in zip(secs[:-1], secs[1:]):
            h = m.Manifold.hull_points(np.vstack([p0, p1]).tolist())
            inner = h if inner is None else inner + h
        bore = m.Manifold.cylinder(x_tip - X0F + 4, R_BORE + skin, R_BORE + skin, 160).rotate(
            [0, 90, 0]).translate([X0F - 2, 0, PZ])
        pc = self.pinion.bounding_box()
        cy, cz = 0.5 * (pc[1] + pc[4]), 0.5 * (pc[2] + pc[5])
        pocket = m.Manifold.cylinder(x_tip - X0F + 4, 7.2 + skin, 7.2 + skin, 48).rotate(
            [0, 90, 0]).translate([X0F - 2, cy, cz])
        cav = inner - bore - pocket
        # hole centres: on the chord line (y = 0), one just aft of the bore, one near the tail,
        # each where the first cavity section leaves at least a hole radius + 1 mm of foam around it
        from shapely.geometry import Point  # noqa: PLC0415

        first = self.section_poly(xs[0]).buffer(-skin)
        z_lo, z_hi = PZ + R_BORE + skin + HOLE_D / 2 + 1.0, first.bounds[3] - HOLE_D / 2 - 1.0
        cands = [z for z in np.linspace(z_lo, z_hi, 60)
                 if first.contains(Point(0.0, z).buffer(HOLE_D / 2 + 1.0))
                 and np.hypot(0.0 - cy, z - cz) > 7.2 + skin + HOLE_D / 2 + 1.0]
        holes = [(0.0, float(cands[0])), (0.0, float(cands[-1]))] if len(cands) >= 2 else []
        return cav, holes

    def hollow(self, skin: float) -> tuple[m.Manifold, m.Manifold, list[tuple[float, float]]]:
        """(shell, foam core, hole centres): the solid part less the cavity, plus the fill holes."""
        solid = self.part()
        cav, holes = self.cavity(skin)
        cav = cav ^ solid                              # never outside the part
        shell = solid - cav
        for y, z in holes:
            shell = shell - m.Manifold.cylinder(skin + 2.0, HOLE_D / 2, HOLE_D / 2, 32).rotate(
                [0, 90, 0]).translate([X0F - 1.0, y, z])
        return shell, cav, holes


def to_hull(t: trimesh.Trimesh, side: str) -> trimesh.Trimesh:
    """Local (stbd, pylon +X) -> hull R2; the port part is the X mirror of the stbd one."""
    out = t.copy()
    out.apply_transform(np.linalg.inv(a.hull_to_local("stbd")))
    if side == "port":
        out.apply_transform(np.diag([-1.0, 1, 1, 1]))  # trimesh flips a mirror's winding itself
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--write", action="store_true", help="write the two hull-frame STLs")
    ap.add_argument("--json", type=Path)
    ap.add_argument("--skin", type=float, default=SKIN,
                    help="shell skin, mm (1.5 = OD-25 A foam-backed non-load-bearing floor)")
    args = ap.parse_args(argv)

    h2l = a.hull_to_local("stbd")

    def load(name: str) -> m.Manifold:
        mesh_in: Any = trimesh.load(a.STL / name, force="mesh")
        return a.to_man(a.xform(mesh_in, h2l))

    wing = load("wings/wing_stbd_s1223_revo.stl")
    pin = load("wings/wing_tilt_pinion_stbd.stl")
    bld = Builder(wing, pin)
    solid_v = float(bld.part().volume())
    part, foam, holes = bld.hollow(args.skin)
    if len(holes) != 2:
        raise SystemExit("no room for the two fill/vent holes in the outboard cap")
    mesh = a.to_trimesh(part)
    vol = float(part.volume())
    res = {
        "status": part.status().name, "watertight": bool(mesh.is_watertight),
        "volume_mm3": round(vol, 1), "mass_g": round(vol * RHO, 2),
        "te_slope": round(bld.te_k, 4), "te_z_at_x90_mm": round(bld.te_z1, 2),
        "x_range_mm": [round(float(mesh.bounds[0, 0]), 2), round(float(mesh.bounds[1, 0]), 2)],
        "wall_mm": WALL, "bore_radius_mm": R_BORE, "outer_half_thickness_mm": R_OUT,
        "overlap_with_wing_mm3": round(float((part ^ wing).volume()), 2),
        "overlap_with_pinion_mm3": round(float((part ^ pin).volume()), 2),
        "skin_mm": args.skin, "solid_volume_mm3": round(solid_v, 1),
        "foam_volume_mm3": round(float(foam.volume()), 1),
        "foam_mass_g": round(float(foam.volume()) * RHO_FOAM, 2),
        "foam_centroid_local_mm": [round(float(c), 2) for c in a.to_trimesh(foam).center_mass],
        "fill_holes_yz_mm": [[round(y, 2), round(z, 2)] for y, z in holes],
        "keeper_ribs": {"groove_u_mm": list(KEEPER_GROOVE_U), "rib_w_mm": RIB_W,
                        "r_in_mm": RIB_R_IN, "r_out_mm": R_BORE,
                        "volume_mm3": round(float((bld.ribs() ^ part).volume()), 1)},
        "keeper_wire": {"d_mm": round(WIRE_D, 3), "centre_r_mm": WIRE_R,
                        "arc_len_mm": round(np.pi * WIRE_R, 1)},
    }
    print(f"fairing + end plate: {part.status().name}, watertight {mesh.is_watertight}, "
          f"{a.cu_in(vol)} = {vol * RHO / 453.592:.3f} lbm ({vol * RHO:.1f} g) PA CF shell "
          f"[REF-MAT-015]; X {a.inch(res['x_range_mm'][0])} to {a.inch(res['x_range_mm'][1])}")
    print(f"  hollow, skin {a.inch(args.skin)}: shell {a.cu_in(vol)}; foam core "
          f"{a.cu_in(res['foam_volume_mm3'])} = {res['foam_mass_g'] / 453.592:.4f} lbm "
          f"({res['foam_mass_g']:.1f} g) at 2 lb/ft3; solid part was {a.cu_in(solid_v)} = "
          f"{solid_v * RHO:.1f} g; 2 fill/vent holes Dia {a.inch(HOLE_D)} in the outboard cap")
    print(f"  TE line slope {bld.te_k:.4f} (measured on the wing mesh); "
          f"bore {a.inch(R_BORE)} radius, "
          f"outer half-thickness at the axis {a.inch(R_OUT)}; wing overlap "
          f"{a.cu_in(res['overlap_with_wing_mm3'])}, pinion overlap "
          f"{a.cu_in(res['overlap_with_pinion_mm3'])}")
    if args.write:
        for side in ("stbd", "port"):
            h = to_hull(mesh, side)
            f = a.STL / f"wings/wing_tip_fairing_{side}.stl"
            h.export(f)
            print("wrote", f.relative_to(a.ROOT),
                  f"({len(h.faces)} faces, watertight {h.is_watertight}, "
                  f"volume {h.volume:.1f} mm3)")
    if args.json:
        args.json.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
