#!/usr/bin/env python3
"""Measurement harness for the nacelle hardware-swap mass optimization (Theme N, S6).

Prints one JSON object: the nacelle rotating-assembly mass, the pivot residual
measured on the UN-BAKED published starboard pod (the roll-up's CLI reads the
pod CG as a local-frame Z, so a hull-frame STL gives a false ~23.6 mm residual),
and the AUW ledger's hover_twin_2200 AUW and T/W.
"""
import json
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "tools"))
import trimesh  # noqa: E402
import bake_hull_frame as bake  # noqa: E402
import nacelle_mass_cg_64 as nac  # noqa: E402
import auw_ledger  # noqa: E402


def unbake(mesh, component):
    _, (px, py, pz, qx, qy, qz, qw) = bake.COMPONENTS[component]
    rot = bake.quat_to_matrix(qx, qy, qz, qw)
    out = mesh.copy()
    out.vertices = (rot.T @ (mesh.vertices - [px, py, pz]).T).T
    return out


def main():
    out = {}
    for side, comp in (("stbd", "Nacelle64_Stbd"), ("port", "Nacelle64_Port")):
        stl = REPO / f"airframe/stls/nacelles/nacelle_{side}_64mm.stl"
        raw = trimesh.load_mesh(stl, force="mesh")
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "pod_local.stl"
            unbake(raw, comp).export(p)
            r = nac.roll_up(p)
        out[f"nacelle_g_{side}"] = round(r["total_g"], 2)
        out[f"pivot_residual_mm_{side}"] = round(r["cg_z"] - nac.PIVOT_Z_SET, 3)
    out["nacelle_g"] = out["nacelle_g_stbd"]
    out["pivot_residual_mm"] = max(abs(out["pivot_residual_mm_stbd"]),
                                   abs(out["pivot_residual_mm_port"]))
    led = auw_ledger.build()["configs"]["hover_twin_2200"]
    out["auw_g"] = round(led["mass_g"], 1)
    out["tw_hover_twin"] = round(led["T_W"], 4)
    print(json.dumps(out))


if __name__ == "__main__":
    main()
