#!/usr/bin/env python3
# License: MIT — see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""PocketBeagle 2 Industrial stack heights from the one measured source.

Reads avionics/kicad/pb2i_mechanical.json (owner's caliper readings, 2026-12-27) and gives the
height of each node's stack, bare boards, no cables plugged in, no allowance.  The gate checks that
the layouts agree with the source.  A cape has parts on both faces:

    cape parts above | cape PCB | header standoff + PB2-I socket face to USB-C shell

    python3 tools/pb2i_stack.py        # table and gate, exit 1 on FAIL
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[1]
SOURCE = REPO / "avionics/kicad/pb2i_mechanical.json"
NONFO = REPO / "avionics/kicad/NoNFO-Pilot-PB2/zone_contract.json"
CAPE_T = 1.6                # Pilot and TACCO .kicad_pcb board thickness
# Tallest part on the face away from the PB2-I, nominal.  Next below: T-RMII2 5.4 +/- 0.25
# (749010012A drawing; 8.9 was its pad row length), JST-GH side entry 4.25 (eGH.pdf).
CAPE_TOP = {
    "TACCO": (6.64, "PWR-IN, Molex 105313-1204 (SD-105313-100), no plug"),
    "Pilot": (3.81 + 5.84, "J-PWM header, Samtec TSM-108-01-L-DV, no plug"),
}
NODES = {"CN1 (Shepherd)": "TACCO", "CN3 (River)": "TACCO", "FC1 (Shepherd)": "Pilot",
         "FC3 (River)": "Pilot"}


def load(path: Path = SOURCE) -> dict[str, Any]:
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def pb2_side(d: dict[str, Any]) -> float:
    """Cape face to the top of the USB-C shell, seated."""
    return d["rail"]["seat_h"] + d["board"]["height"]


def stack(cape: str, d: dict[str, Any]) -> float:
    return CAPE_TOP[cape][0] + CAPE_T + pb2_side(d)


def checks(d: dict[str, Any], contract: dict[str, Any]) -> list[tuple[str, bool]]:
    b, r, s, n = d["board"], d["rail"], d["stacking"], contract["stack"]
    shadow = contract["pb2_shadow"]
    return [
        ("cape gap is socket plus header standoff",
         abs(s["cape_to_pb2_gap"] - b["receptacle_h"] - r["seat_h"]) < 1e-9),
        ("NoNFO contract uses the same header standoff", n["rail_seat_h"] == r["seat_h"]),
        ("NoNFO contract holds the measured height", n["pb2_max_height"] >= b["height"]),
        ("NoNFO underside limit fits the gap",
         n["under_pb2_max"] <= s["cape_to_pb2_gap"] - s["height_margin"] + 1e-9),
        ("NoNFO shadow width", abs(shadow["y1"] - shadow["y0"] - b["width"]) < 1e-9),
        ("USB-C shell inside the NoNFO outline",
         shadow["x0"] + b["length_with_usb"] <= contract["outline"]["w"]),
    ]


def main() -> int:
    d, c = load(), load(NONFO)
    print(f"cape face to USB-C shell, seated: {pb2_side(d):.2f} mm "
          f"({pb2_side(d) / 25.4:.3f} in); cape to PB2-I PCB {d['stacking']['cape_to_pb2_gap']} mm")
    for node, cape in NODES.items():
        h = stack(cape, d)
        print(f"  {node:16s} {cape:6s} {h:5.2f} mm ({h / 25.4:.3f} in); outer face: "
              f"{CAPE_TOP[cape][1]}")
    n = c["stack"]
    h = sum(n[k] for k in ("carrier_bottom_max", "carrier_t", "rail_seat_h",
                           "pb2_max_height", "hold_down_bridge"))
    print(f"  Inara, Simon     NoNFO  {h:5.2f} mm ({h / 25.4:.3f} in), with its 0.5 mm allowance "
          "and 1.0 mm bridge")
    bad = 0
    for name, ok in checks(d, c):
        bad += not ok
        print(f"{'PASS' if ok else 'FAIL'}  {name}")
    print("RESULT:", "PASS" if not bad else "FAIL")
    return int(bad > 0)


if __name__ == "__main__":
    sys.exit(main())
