# Author: Claude (Claude Opus 5.5, Anthropic) under the direction of Stab-Rabbit-coding.
# License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""Brief J port-side web with the ESC bays X-mirrored per Brief B (B1).

A proxy for the unbuilt NAC-64-LEAD-AZ: it patches only the staged scratch copy, wrapping
esc_bay_footprint and esc_boss_cylinders_local in mirror([NACELLE_SIDE < 0 ? 1 : 0, 0, 0]).
The skin grid stays the port pod's own.

Usage:  python tools/brief_j_port_b1_proxy.py PARAMS.scad PEDESTALS WORKDIR OUT.json
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import brief_j_measure as bm  # noqa: E402

_stage = bm.stage


def stage(params, work):
    nac = _stage(params, work)
    f = nac / "nacelle_pod_64mm_tandem.scad"
    t = f.read_text()
    for name in ("esc_bay_footprint", "esc_boss_cylinders_local"):
        t = t.replace("module " + name + "(", "module _" + name + "_raw(", 1)
        args = re.search(r"module _" + name + r"_raw\(([^)]*)\)", t).group(1)
        call = ", ".join(a.split("=")[0].strip() for a in args.split(",") if a.strip())
        t += (f"\nmodule {name}({args}) "
              f"mirror([NACELLE_SIDE < 0 ? 1 : 0, 0, 0]) _{name}_raw({call});\n")
    f.write_text(t)
    return nac


if __name__ == "__main__":
    bm.stage = stage
    bm.set_side(-1)
    r = bm.measure(Path(sys.argv[1]).resolve(), sys.argv[2], Path(sys.argv[3]))
    print(json.dumps(r, indent=1))
    Path(sys.argv[4]).write_text(json.dumps(r, indent=1))
