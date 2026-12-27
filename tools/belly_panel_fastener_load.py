#!/usr/bin/env python3
"""Belly service panel fastener loads with the winch and Cargo Observer on the panel (H1-B).

Owner direction 2026-12-19 (Reep): "Make sure the belly panel's fasteners can handle the load
of the winch and cargo."  This tool sets the demand on each captive quarter-turn fastener so a
part can be chosen against it (WBS HATCH-FAST-1).  It cannot close the check by itself: the
fastener part is not yet sourced (plan 2026-11-15-002 R12), so no allowable is asserted here.

Hull frame: +Y aft, +Z up, mm.  Every load pulls the panel DOWN (out of the hull), so the
fasteners carry it in tension (pull-through of the panel / pull-out of the receptacle).

Sources
  * Panel opening 79 x 126 mm, 10 fasteners: tools/cargo_duct_layout_fit.py evaluate()
    on main after PR 341 (belly_panel(); FASTENER_PITCH 45 mm).
  * Winch stack mass: current-specification/auw_ledger.json rows at the winch station
    (six Rev C1 printed parts from the meshes, the rest BOM masses).
  * Cargo Observer 60 g: ledger GAP row (ESTIMATE, board resize is Theme A OBS-CARGO-RESIZE).
  * Payload 226.8 g (8.0 oz): tools/auw_ledger.py PAYLOAD_G (README "Payload capacity").
  * Slip shed 8.0 N (1.80 lbf): docs/CARGO_WINCH_SPECIFICATION.md section 4.2; OD-15 kept it
    (owner 2026-12-20) with slung flight limited to 2.5 g.
  * Thrust 8,532 gf and heaviest AUW 7,105 gf: auw_ledger.json thrust_gf / configs.
  * Line break 300 N: spec section 4.1 (DYNEEMA-SK75).
  * Ultimate = limit x 4.0 for printed-structure joints: docs/structural_analysis.md section 7.3
    (joint-FOS-4.0 convention).
ASSUMED (flagged in the output): vertical load factor 3.0 and snatch factor 2.0 (Brief H1
"Still unverified"); panel mass 20 g; the load spreads over the 4 fasteners nearest the
fairlead with a prying factor 1.3.

Dependencies: Python 3.10+ standard library only.
Example: python3 tools/belly_panel_fastener_load.py
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

G = 9.80665
ROOT = Path(__file__).resolve().parents[1]
LEDGER = ROOT / "current-specification" / "auw_ledger.json"

N_FASTENERS = 10            # cargo_duct_layout_fit belly_panel()
N_SHARING = 4               # ASSUMED: nearest the fairlead carry the line load
PRYING = 1.3                # ASSUMED prying factor on a thin printed panel
N_Z = 3.0                   # ASSUMED vertical load factor (Brief H1)
SNATCH = 2.0                # ASSUMED (Brief H1)
F_SLIP = 8.0                # N, spec 4.2 / OD-15
F_LINE_BREAK = 300.0        # N, spec 4.1
JOINT_FOS = 4.0             # structural_analysis.md 7.3
PAYLOAD_G = 226.8
OBSERVER_G = 60.0           # ESTIMATE (ledger GAP row)
PANEL_G = 20.0              # ASSUMED: 79 x 126 mm, 0.060 in PA12-CF skin + 0.5 in foam
WINCH_REFS = ("PRINT-CARGO-WINCH-", "SPT5425LV-WINCH", "STS3032-", "SOL-CATCH-5V", "BRG-R1038ZZ",
              "TUBE-WINCH-", "PIN-WINCH-", "SPRING-PAWL", "SPRING-WINCH-", "SCREW-256-PAWL",
              "SHIM-", "LINING-WINCH",
              "KEEPER-WINCH", "PLATE-PEDESTAL", "ENC-AK7455-SPOOL",
              "MAG-RING-WINCH", "SCREW-256-ENC", "FET-AO3400", "DIODE-SS34",
              "LC-ADC", "DYNEEMA-SK75")


def lbf(n: float) -> str:
    return f"{n / 4.44822:.2f} lbf ({n:.1f} N)"


def winch_mass_g(ledger: dict) -> float:
    return sum(r["mass_g"] for r in ledger["rows_hover"]
               if r["ref"].startswith(WINCH_REFS))


def cases(ledger: dict) -> list[tuple[str, float, float]]:
    """(name, distributed load on all fasteners N, line load on the sharing group N)."""
    on_panel = (winch_mass_g(ledger) + OBSERVER_G + PANEL_G) / 1000.0 * G
    payload = PAYLOAD_G / 1000.0 * G
    thrust = ledger["thrust_gf"] / 1000.0 * G
    auw = ledger["configs"]["heaviest_4000_payload"]["mass_g"] / 1000.0 * G
    return [
        ("L1 payload stowed in the hook recess, n 3.0", N_Z * on_panel, N_Z * payload),
        ("L2 slung, line at the slip shed x snatch 2.0", N_Z * on_panel, SNATCH * F_SLIP),
        ("L3 slip seized, load snagged, full thrust", on_panel, thrust - auw),
    ]


def per_fastener(dist: float, line: float) -> float:
    return dist / N_FASTENERS + PRYING * line / N_SHARING


def main(argv: list[str] | None = None) -> int:
    argparse.ArgumentParser(description=__doc__.splitlines()[0]).parse_args(argv)
    ledger = json.loads(LEDGER.read_text())
    print(f"Winch stack on the panel {winch_mass_g(ledger):.0f} g; Observer {OBSERVER_G:.0f} g "
          f"(ESTIMATE); panel {PANEL_G:.0f} g (ASSUMED); payload {PAYLOAD_G:.1f} g")
    worst = 0.0
    for name, dist, line in cases(ledger):
        f = per_fastener(dist, line)
        worst = max(worst, f)
        print(f"  {name}: limit {lbf(f)} per fastener; ultimate x{JOINT_FOS:.0f} "
              f"{lbf(f * JOINT_FOS)}")
    print("REQUIRED fastener + receptacle allowable (tension, ultimate): "
          f">= {lbf(worst * JOINT_FOS)}")
    brk = per_fastener(0.0, F_LINE_BREAK)
    print(f"Containment (line breaks at {lbf(F_LINE_BREAK)}): {lbf(brk)} per fastener -- "
          "the panel shall stay on at this load (dropped-object WARNING, spec 3.10)")
    print("OPEN: fastener part not sourced (HATCH-FAST-1); no allowable asserted; ASSUMED "
          "n 3.0, snatch 2.0, 4-fastener share, prying 1.3; bench pull test AE9.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
