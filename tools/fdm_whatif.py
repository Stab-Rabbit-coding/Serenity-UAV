"""fdm_whatif.py -- run a Serenity sizing tool with sls_materials.PA_CF replaced by the FDM PA12-CF
values of tools/fdm_materials.py (FDM-U6 margin re-check, WBS §0.16).  The tool is not edited.

Usage:  python3 tools/fdm_whatif.py tools/gen_head_cell_rail.py [args]
CAUTION: tools that write STLs or JSON still write them; restore with git checkout.

Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP (Stab-Rabbit-coding)
AI note: Written by Claude Opus 5.5 (Anthropic) under the author's direction, 2026-12-19.
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""
import os
import runpy
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fdm_materials as fm  # noqa: E402
import sls_materials as sm  # noqa: E402

f = fm.PA12_CF
sm.PA_CF.update({"name": f["name"], "ref": f["ref"], "rho_g_cc": f["rho_g_cc"],
                 "tensile_ult_mpa": f["tensile_ult_mpa"], "tensile_mod_mpa": f["flex_mod_mpa"],
                 "elong_break_pct": f["elong_break_pct"],
                 "flex_strength_mpa": f["flex_strength_mpa"],
                 "flex_mod_mpa": f["flex_mod_mpa"], "compressive_mpa": f["tensile_ult_mpa"]})
sm.Z_STRENGTH_PA_CF = fm.Z_STRENGTH_ASSUMED
sm.Z_MODULUS_PA_CF = fm.Z_MODULUS_ASSUMED
sm.Z_ELONGATION_PA_CF = 1.0
sm.Z_KNOCKDOWN_PA_CF = fm.Z_STRENGTH_ASSUMED

if __name__ == "__main__":
    tool = sys.argv[1]
    sys.argv = sys.argv[1:]
    runpy.run_path(tool, run_name="__main__")
