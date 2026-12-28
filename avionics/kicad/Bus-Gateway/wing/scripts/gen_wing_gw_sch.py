#!/usr/bin/env python3
"""Write WING-GW-1.kicad_sch from wing_gw_parts.py.

Symbols are copied from the committed CAN-PERIPH-GW-1 sheet, so both boards share
one checked pin table.  Run:  python3 gen_wing_gw_sch.py [--check]
"""
import argparse
import re
import sys
import uuid
from pathlib import Path

from wing_gw_parts import FLAGS, PARTS

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[1] / "kicads" / "CAN-PERIPH-GW-1.kicad_sch"
OUT = HERE.parent / "WING-GW-1.kicad_sch"
SPACE = uuid.UUID("7d0b0f5e-6a63-4c5e-9d53-1b0f6a0c2812")
FONT = "(effects (font (size 1.27 1.27)))"
HIDE = "(effects (font (size 1.27 1.27)) (hide yes))"


def uid(key):
    """Return a repeatable UUID so a re-run gives the same file."""
    return uuid.uuid5(SPACE, key)


def children(text):
    """Return the top-level s-expressions inside the outer pair of parentheses."""
    out, depth, start, quoted = [], 0, 0, False
    for k in range(1, len(text)):
        c = text[k]
        if c == '"' and text[k - 1] != "\\":
            quoted = not quoted
        if quoted:
            continue
        if c == "(":
            if depth == 0:
                start = k
            depth += 1
        elif c == ")":
            depth -= 1
            if depth == 0:
                out.append(text[start:k + 1])
            elif depth < 0:
                break
    return out


def load_symbols():
    """Return {name: symbol text} from the source sheet's embedded library."""
    lib = next(e for e in children(SOURCE.read_text().strip()) if e.startswith("(lib_symbols"))
    return {re.match(r'\(symbol "([^"]+)"', s).group(1): s for s in children(lib)}


def pins(symbol):
    """Return [(number, x, y, angle)] of a library symbol."""
    pat = (r"\(pin \w+ \w+\s*\(at ([-\d.]+) ([-\d.]+) ([-\d.]+)\)"
           r".*?\(number \"([^\"]+)\"")
    return [(m[3], float(m[0]), float(m[1]), int(float(m[2])))
            for m in re.findall(pat, symbol, re.S)]


def label(net, x, y, angle, key):
    """Return a global label at a pin end."""
    turn = {0: 180, 180: 0, 90: 270, 270: 90}[angle]
    return (f'  (global_label "{net}" (shape bidirectional) (at {x:.2f} {y:.2f} {turn})\n'
            f'    (effects (font (size 1.016 1.016)))\n    (uuid "{uid(key)}"))\n')


def instance(ref, name, value, footprint, x, y, dnp, top):
    """Return one symbol instance."""
    flag = "yes" if dnp else "no"
    bom = "no" if ref.startswith("#") else "yes"
    return (f'  (symbol (lib_id "{name}") (at {x:.2f} {y:.2f} 0)\n'
            f"    (unit 1) (exclude_from_sim no) (in_bom {bom}) (on_board yes) (dnp {flag})\n"
            f'    (uuid "{uid(ref)}")\n'
            f'    (property "Reference" "{ref}" (at {x:.2f} {y - top - 2.54:.2f} 0)\n'
            f"      {HIDE if ref.startswith('#') else FONT})\n"
            f'    (property "Value" "{value}" (at {x:.2f} {y + top + 2.54:.2f} 0)\n'
            f"      {HIDE if ref.startswith('#') else FONT})\n"
            f'    (property "Footprint" "{footprint}" (at 0 0 0) {HIDE})\n'
            f'    (property "Datasheet" "" (at 0 0 0) {HIDE})\n'
            f'    (instances (project "WING-GW-1" (path "/{uid("root")}"\n'
            f'      (reference "{ref}") (unit 1))))\n  )\n')


def build():
    """Return the schematic text."""
    lib = load_symbols()
    used = sorted({p[0] for p in PARTS.values()} | {"PWR_FLAG"})
    body = []
    big_x = {"U1": 80.01, "U2": 179.07, "U3": 80.01, "U4": 179.07}
    big_y = {"U1": 60.96, "U2": 60.96, "U3": 130.81, "U4": 130.81}
    slot = 0
    for ref, (name, value, footprint, nets, _, dnp) in PARTS.items():
        plist = pins(lib[name])
        assert set(nets) <= {p[0] for p in plist}, ref
        if ref in big_x:
            x, y = big_x[ref], big_y[ref]
        else:
            x = 270.51 + 60.96 * (slot % 5)
            y = 30.48 + 27.94 * (slot // 5)
            slot += 1
        top = max(abs(p[2]) for p in plist)
        body.append(instance(ref, name, value, footprint, x, y, dnp, top))
        for number, px, py, angle in plist:
            key = f"{ref}.{number}"
            if number in nets:
                body.append(label(nets[number], x + px, y - py, angle, key))
            else:
                body.append(f'  (no_connect (at {x + px:.2f} {y - py:.2f}) (uuid "{uid(key)}"))\n')
    for i, net in enumerate(FLAGS):
        x, y = 40.64 + 25.4 * i, 185.42
        body.append(instance(f"#FLG{i + 1:02d}", "PWR_FLAG", "PWR_FLAG", "", x, y, False, 1.27))
        body.append(label(net, x, y, 90, f"flag.{net}"))
    symbols = "\n".join("    " + lib[n] for n in used)
    return (
        f'(kicad_sch (version 20240101) (generator eeschema)\n  (uuid "{uid("root")}")\n'
        '  (paper "A2")\n  (title_block\n'
        '    (title "WING-GW-1 -- narrow nacelle angle gateway (CAN-FD + RS-485)")'
        ' (date "2026-12-28") (rev "A") (company "Griffing Technology LLC")\n'
        '    (comment 1 "Serenity UAV -- one per wing, aft of the spar; placement trial, not for'
        ' fabrication")\n'
        '    (comment 2 "License: CERN-OHL-W-2.0 (SPDX-License-Identifier: CERN-OHL-W-2.0)")\n'
        f"  )\n  (lib_symbols\n{symbols}\n  )\n" + "".join(body) + ")\n")


def main():
    """Write the sheet, or compare it with the committed one."""
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check", action="store_true", help="fail if the file is out of date")
    text = build()
    if ap.parse_args().check:
        same = OUT.read_text() == text
        print("WING-GW-1 schematic is", "current" if same else "OUT OF DATE")
        return 0 if same else 1
    OUT.write_text(text)
    print("wrote", OUT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
