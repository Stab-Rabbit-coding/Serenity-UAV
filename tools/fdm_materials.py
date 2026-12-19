#!/usr/bin/env python3
"""fdm_materials.py -- single source of FDM flight-material properties (OD-26/OD-27, WBS §0.16
FDM-U1).  Import, don't copy:  `from fdm_materials import PA12_CF, design, rho_g_mm3`.

Flight material (owner 2026-12-19, OD-27): PA12-CF filament with 20 % carbon fiber.  The
representative filament (owner-supplied datasheet 2026-12-19) is SUNLU Nylon-12 Carbon Fiber
(PA12-CF), technical data sheet SL-TE-WI-108 rev A/1 [REF-MAT-019], committed as
airframe/datasheets/SUNLU_PA12-CF_TDS_SL-TE-WI-108_A1.pdf.

Values are the TDS "typical values", verbatim (ISO methods).  What the TDS does NOT give, and how
this module treats it:
  * Fiber content: the TDS names the product "PA12-CF" only.  The owner confirmed (2026-12-19)
    that this TDS is the one on SUNLU's PA12-CF20 product page; 20 % rests on that product name.
  * Test specimens: printed at 100 % infill, 90 deg raster, 290 C nozzle, 45 mm/s (TDS note [1]).
    So these are solid-wall values; they do not hold for a part printed at partial infill.
  * Orientation: every strength row is X-Y except the unnotched Izod (Z-X).  No Z (build-axis)
    tensile or flexural value is published.  Z_STRENGTH_ASSUMED (0.5) is the same placeholder
    the SLS module used before proxy data existed: ASSUMED until X/Y/Z coupons on the
    makerspace printer (WBS §0.16 FDM-U1 coupon item).
  * Tensile modulus: "/" (not given).  design() substitutes the flexural modulus, ASSUMED.
  * No compressive or bearing value: compressive is set to the tensile ultimate, ASSUMED (as in
    sls_materials.py).

Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP (Stab-Rabbit-coding)
AI note: Written by Claude Opus 5.5 (Anthropic) under the author's direction, 2026-12-19.
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""

from typing import Any

PA12_CF: dict[str, Any] = {
    "name": "SUNLU PA12-CF (FDM)", "ref": "REF-MAT-019",
    "tds": "SL-TE-WI-108 A/1",
    "cf_content_pct": 20.0,          # product name PA12-CF20 (owner-confirmed), not on the TDS
    "rho_g_cc": 1.08,                # ISO 1183, 23 C
    "tensile_ult_mpa": 86.0,         # ISO 527/2, X-Y, +/-6
    "tensile_mod_mpa": None,         # not published ("/")
    "elong_break_pct": 13.7,         # ISO 527/2, X-Y, +/-2.5
    "flex_strength_mpa": 160.0,      # ISO 178, X-Y, +/-30
    "flex_mod_mpa": 5800.0,          # ISO 178, X-Y, +/-300
    "izod_notched_kj_m2": 11.3,      # ISO 180, X-Y
    "izod_unnotched_zx_kj_m2": 4.8,  # ISO 180, Z-X (the only build-axis row)
    "hdt_045_c": 175.0,              # ISO 75, 0.45 MPa (not the 1.82 MPa SLS row)
    "tg_c": 99.0,                    # ISO 11357-2
    "melt_c": 190.0,                 # ISO 11357-3
    "ul94_1p5mm": "HB",
    "nozzle_c": (260, 280), "bed_c": (60, 70), "dry_c": (80, 110),
}
PA12_CF["compressive_mpa"] = PA12_CF["tensile_ult_mpa"]  # ASSUMED, see docstring

#: Build-axis knockdown, ASSUMED until coupons (no Z strength or modulus in the TDS).
Z_STRENGTH_ASSUMED = 0.5
Z_MODULUS_ASSUMED = 0.5
_STRENGTH_KEYS = ("tensile_ult_mpa", "flex_strength_mpa", "compressive_mpa")
_MODULUS_KEYS = ("tensile_mod_mpa", "flex_mod_mpa")


def rho_g_mm3(mat=None):
    """Solid density, g/mm^3 (ISO 1183).  Valid for solid walls and perimeters only."""
    return (mat or PA12_CF)["rho_g_cc"] * 1e-3


def design(key, mat=None, z_loaded=True):
    """Value to size against.  Z-loaded (or orientation not fixed) takes the ASSUMED knockdown.

    A missing tensile modulus falls back to the flexural modulus (ASSUMED).
    """
    m = mat or PA12_CF
    v = m[key]
    if v is None and key == "tensile_mod_mpa":
        v = m["flex_mod_mpa"]
    if v is None:
        raise KeyError(f"{key}: not published in {m['tds']}")
    if z_loaded:
        if key in _STRENGTH_KEYS:
            v *= Z_STRENGTH_ASSUMED
        elif key in _MODULUS_KEYS:
            v *= Z_MODULUS_ASSUMED
    return v


if __name__ == "__main__":
    for k in ("tensile_ult_mpa", "flex_strength_mpa", "flex_mod_mpa", "tensile_mod_mpa"):
        print(f"{k:20s} XY {design(k, z_loaded=False):8.1f}  Z(ASSUMED) {design(k):8.1f} MPa")
    print(f"density {PA12_CF['rho_g_cc']} g/cm3 = {PA12_CF['rho_g_cc'] * 0.0361273:.4f} lbm/in3")
