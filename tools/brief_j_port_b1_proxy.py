# Author: Claude (Claude Opus 5.5, Anthropic) under the direction of Stab-Rabbit-coding.
# License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""Scratch: Brief J port-side web with ESC bays X-mirrored per Brief B (B1) -- a proxy for the
unimplemented NAC-64-LEAD-AZ.  Patches only the staged copy."""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, "/home/user/Serenity-UAV/tools")
import brief_j_measure as bm

_stage = bm.stage
def stage(params, work):
    nac = _stage(params, work)
    f = nac / "nacelle_pod_64mm_tandem.scad"; t = f.read_text()
    for mod in ("esc_bay_footprint(b, r_out, pad = 0)", "esc_boss_cylinders_local("):
        i = t.index("module " + mod)
        # wrap the body: rename the module, add a mirrored wrapper
        name = mod.split("(")[0]
        t = t[:i] + t[i:].replace("module " + name + "(", "module _" + name + "_raw(", 1)
        args = re.search(r"module _" + name + r"_raw\(([^)]*)\)", t).group(1)
        call = ", ".join(a.split("=")[0].strip() for a in args.split(",") if a.strip())
        t += f"\nmodule {name}({args}) mirror([NACELLE_SIDE < 0 ? 1 : 0, 0, 0]) _{name}_raw({call});\n"
    f.write_text(t)
    return nac
bm.stage = stage
bm.set_side(-1)
r = bm.measure(Path(sys.argv[1]).resolve(), sys.argv[2], Path(sys.argv[3]))
print(json.dumps(r, indent=1))
Path(sys.argv[4]).write_text(json.dumps(r, indent=1))
