#!/usr/bin/env python3
"""brief_h6_coverage.py -- which headings each Brief H6 antenna station can see past the hull.

Casts rays from each station over all headings and depressions against the published hull and
landing gear meshes. Level flight. Heading 0 = ground station dead ahead, 90 = to starboard, 180
= astern. Blocked rays count as no signal, which is pessimistic at 915 MHz (12.9 in wave, bends
round the hull). Landing gear, wings and nacelles (cruise, or hover with --hover) are modeled; the
payload is not. Pattern =
short dipole, sin(angle off the wire); belly patch = cos(angle off straight down).
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

STL = Path(__file__).resolve().parent.parent / "airframe" / "stls" / "fuselage"
OUT = Path(sys.argv[sys.argv.index("--") + 1])
# station, element axis (None = patch facing down)
STATIONS = {
    "915 port spine": ((42.6, 110, 249.8), (0, 1, 0)),
    "915 stbd spine": ((-42.6, 110, 249.8), (0, 1, 0)),
    "2.4 port probe": ((26.2, 23, 196.7), (0, 1, 0)),
    "2.4 port skid": ((37.5, 657, 115.7), (-0.20, 0.93, 0.30)),
    "5 port fork": ((30.4, 17, 206), (0, 0, 1)),
    "5 stbd skid": ((-34.5, 670, 119.7), (0.24, 0.92, 0.34)),
    # under-skid and crossbar stations: wire in a slot on the underside, so nothing is excluded
    "915 port skid": ((46.2, 580, 89.0), (-0.05, 1, 0.09)),
    "915 stbd skid": ((-46.2, 580, 89.0), (0.05, 1, 0.09)),
    "915 crossbar": ((0, 621, 93.4), (1, 0, 0)),
    "2.4 belly pipe": ((5.3, 578, 90.0), (0, 1, 0.1)),
    "5 belly pipe": ((-5.3, 578, 90.0), (0, 1, 0.1)),
    "2.4 forward bar": ((0, 496, 82.4), (1, 0, 0)),
    "belly patch": ((0, 474, 89.7), None),
    "dorsal fin": ((0, 330, 262), (0, 0, 1)),
}
SETS = {
    "915 MHz, one spine": ["915 port spine"],
    "915 MHz, both spines": ["915 port spine", "915 stbd spine"],
    "915 MHz, one skid": ["915 port skid"],
    "915 MHz, both skids": ["915 port skid", "915 stbd skid"],
    "915 MHz, crossbar": ["915 crossbar"],
    "915 MHz, port skid + crossbar": ["915 port skid", "915 crossbar"],
    "915 MHz, both skids + crossbar": ["915 port skid", "915 stbd skid", "915 crossbar"],
    "915 MHz, port spine + crossbar": ["915 port spine", "915 crossbar"],
    "2.4 GHz, belly pipe": ["2.4 belly pipe"],
    "5 GHz, belly pipe": ["5 belly pipe"],
    "2.4 GHz, forward bar": ["2.4 forward bar"],
    "2.4 GHz, pipe + forward bar": ["2.4 belly pipe", "2.4 forward bar"],
    "2.4 GHz, nose probe + pipe": ["2.4 port probe", "2.4 belly pipe"],
    "2.4 GHz, nose probe": ["2.4 port probe"],
    "2.4 GHz, nose probe + port skid": ["2.4 port probe", "2.4 port skid"],
    "2.4 GHz, nose probe + forward bar": ["2.4 port probe", "2.4 forward bar"],
    "5 GHz, nose fork + pipe": ["5 port fork", "5 belly pipe"],
    "5 GHz, nose fork": ["5 port fork"],
    "5 GHz, nose fork + starboard skid": ["5 port fork", "5 stbd skid"],
    "belly patch": ["belly patch"],
    "dorsal fin (rejected)": ["dorsal fin"],
}
AZ = list(range(0, 360, 5))
EL = [5, 10, 20, 30, 45, 60]


def own_feature(name, p, c):
    """The antenna's own carbon-free housing does not block it."""
    if "skid" in name and "915" not in name:
        return p.y > 620 and p.z < 142 and p.x * c[0] > 0 and abs(p.x) > 22
    if "probe" in name:
        return abs(p.x - 26.4) < 3 and abs(p.z - 196.7) < 2.6 and p.y < 41
    if "fork" in name:
        return abs(p.x - 30.5) < 3 and 200 < p.z < 212 and p.y < 34
    if "spine" in name:
        return abs(p.x - c[0]) < 1.6 and abs(p.z - 249.8) < 1.6
    return False


def wings_and_nacelles(hover):
    """Wings and nacelles; hover swings the nacelle 90 deg about the spar (Y 339.4, Z 146.85)."""
    tris = []
    for side in ("port", "stbd"):
        for f, tilts in ((f"wings/wing_{side}_s1223_revo.stl", False),
                         (f"nacelles/nacelle_{side}_64mm.stl", True),
                         (f"nacelles/nozzles/nacelle_nozzle_assembly_64mm_{side}_preview.stl",
                          True)):
            v = np.fromfile(STL.parent / f, offset=84, dtype=np.dtype(
                [("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]))["v"].copy()
            if hover and tilts:
                dy, dz = v[..., 1] - 339.4, v[..., 2] - 146.85
                v[..., 1], v[..., 2] = 339.4 + dz, 146.85 - dy
            tris.append(v)
    raw = np.concatenate(tris)
    return BVHTree.FromPolygons(raw.reshape(-1, 3).tolist(), np.arange(
        3 * len(raw)).reshape(-1, 3).tolist(), all_triangles=True)


def main():
    trees = []
    for f in ("head_cargo_shell24_2mm_merged.stl", "middle_rear_shell24_2mm_merged.stl",
              "landing-gear/lg_r6_3_0in_hull_legs.stl"):
        raw = np.fromfile(STL / f, offset=84, dtype=np.dtype(
            [("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]))["v"]
        trees.append(BVHTree.FromPolygons(raw.reshape(-1, 3).tolist(), np.arange(
            3 * len(raw)).reshape(-1, 3).tolist(), all_triangles=True))
    trees.append(wings_and_nacelles("--hover" in sys.argv))
    gain = {}
    for name, (c, axis) in STATIONS.items():
        rows = []
        for dep in EL:
            e, row = math.radians(-dep), []
            for a in map(math.radians, AZ):
                d = Vector((-math.cos(e) * math.sin(a), -math.cos(e) * math.cos(a), math.sin(e)))
                blocked = False
                for t in trees:
                    o = Vector(c) + d * 2.5
                    for _ in range(20):
                        hit = t.ray_cast(o, d)[0]
                        if hit is None:
                            break
                        if not own_feature(name, hit, c):
                            blocked = True
                            break
                        o = hit + d * 0.05
                if axis is None:
                    g = -d.z
                else:
                    u = Vector(axis).normalized()
                    g = math.sqrt(max(1 - d.dot(u) ** 2, 0))
                row.append(None if blocked else round(20 * math.log10(max(g, 0.01)), 1))
            rows.append(row)
        gain[name] = rows
    share = {}
    for name, members in SETS.items():
        share[name] = [round(100 * sum(max((-99 if gain[m][i][j] is None else gain[m][i][j])
                                           for m in members) > -10 for j in range(len(AZ)))
                             / len(AZ)) for i in range(len(EL))]
        print(f"{name:36s}", dict(zip(EL, share[name])))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "coverage.json").write_text(json.dumps(dict(az=AZ, el=EL, gain=gain, share=share)))


main()
