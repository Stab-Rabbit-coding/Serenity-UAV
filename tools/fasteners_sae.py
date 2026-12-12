"""fasteners_sae.py -- Python view of airframe/openscad/fasteners_sae.scad (the single source).

The SCAD table is parsed, not copied, so the generators and the SCAD parts cannot drift.

    from fasteners_sae import fs
    fs("4-40").clear   # free-fit clearance, mm

Values are mm. Only the #1-72 tap drill is verified; the rest are ASSUMED (see the SCAD header).

Author: Steve Griffing, PE(CSE), CISSP-ISSEP, CPP (GitHub Stab-Rabbit-coding) -- owner direction.
AI note: Written by Claude (Claude Opus 5.5, Anthropic), 2026-12-12, per AGENTS.md sec. 3.
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""
from __future__ import annotations

import re
from fractions import Fraction
from pathlib import Path
from typing import NamedTuple

SCAD = Path(__file__).resolve().parents[1] / "airframe" / "openscad" / "fasteners_sae.scad"
FIELDS = ("major", "tap", "close", "clear", "insert", "insert_l",
          "shcs_d", "shcs_h", "button_d", "button_h", "nut_af")
# metric size -> SAE size, owner 2026-12-11 (nearest size)
NEAREST = {"M1.6": "0-80", "M2": "2-56", "M2.5": "3-48", "M3": "4-40",
           "M4": "8-32", "M5": "10-32", "M6": "1/4-20"}


class Fastener(NamedTuple):
    major: float
    tap: float
    close: float
    clear: float
    insert: float
    insert_l: float
    shcs_d: float
    shcs_h: float
    button_d: float
    button_h: float
    nut_af: float


def _load() -> dict[str, Fastener]:
    out = {}
    for name, body in re.findall(r"^FS_(\w+)\s*=\s*\[(.*)\];", SCAD.read_text(), re.M):
        vals = [float(Fraction(v)) * 25.4 for v in re.findall(r"_in\(([\d./]+)\)", body)]
        if len(vals) != len(FIELDS):
            raise ValueError(f"FS_{name}: {len(vals)} values, expected {len(FIELDS)}")
        key = name.replace("1_4_", "1/4-").replace("_", "-")
        out[key] = Fastener(*vals)
    return out


TABLE = _load()


def fs(size: str) -> Fastener:
    """Row for an SAE size ('4-40', '#4-40', '1/4-20') or a metric size via NEAREST ('M3')."""
    size = NEAREST.get(size, size).lstrip("#")
    return TABLE[size]
