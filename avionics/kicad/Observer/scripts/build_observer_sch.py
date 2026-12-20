#!/usr/bin/env python3
"""Build Observer.kicad_sch from scripts, every time, and gate it on ERC 0 errors.

Pipeline
    1. gen_observer_carrier_sch.py writes the schematic (netlist, labels, footprints).
    2. tools/kicad_relink.py --rewire moves parts onto SecureControllers symbols
       and tools/kicad_add_part.py adds parts the generator lacks, both from
       observer_relink_pins.json ("relink" and "add"): the regulators
       (TLV62569PDRL x2, TLV75725PDRV), the CAN TVS (ESD2CANFD24-Q1) and the
       Ethernet line-side TVS (ESD101-B1-02ELS, one per line).
    3. Five power symbols the generator leaves unconnected are deleted.
    4. kicad-cli runs ERC; the build fails (exit 1) on any ERC error.

The relink step also rewrites those footprints on a scratch copy of the PCB; the
committed Observer.kicad_pcb is never touched.

Dependencies: Python 3.10+, kicad-cli 9 on PATH, the SecureControllers checkout
beside this repo (gen_Jayne.py helper and libraries), KiCad stock footprints.

Example:
    python3 avionics/kicad/Observer/scripts/build_observer_sch.py
    python3 avionics/kicad/Observer/scripts/build_observer_sch.py --out /tmp/Observer.kicad_sch
"""

import argparse
import json
import os
import pathlib
import shutil
import subprocess
import sys
import re
import tempfile
import uuid

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[3]
KICADS = HERE.parent / "kicads"
SC = REPO.parent / "SecureControllers"
STOCK_FP_CANDIDATES = [
    pathlib.Path("/usr/share/kicad/footprints"),
    pathlib.Path("/opt/kicad-9.0.2/usr/share/kicad/footprints"),
]


def generate(sch_path):
    sys.path[:0] = [str(HERE), str(SC / "kicad" / "Jayne" / "scripts")]
    import gen_observer_carrier_sch as gen
    sch_path.write_text(gen.fill_footprints(gen.gen_sch()), encoding="utf-8")


def _sym_at(text, ref):
    m = re.search(r'\(symbol \(lib_id "[^"]+"\) \(at ([-\d.]+) ([-\d.]+)[^)]*\)'
                  r'(?:(?!\(symbol \(lib_id).)*?\(property "Reference" "%s"' % re.escape(ref),
                  text, re.S)
    if not m:
        sys.exit(f"{ref} not found in schematic")
    return float(m.group(1)), float(m.group(2))


def _fp_at(text, ref):
    m = re.search(r'\(footprint "[^"]+"(?:(?!\(footprint ").)*?\(at ([-\d.]+) ([-\d.]+)'
                  r'(?:(?!\(footprint ").)*?\(property "Reference" "%s"' % re.escape(ref),
                  text, re.S)
    if not m:
        sys.exit(f"{ref} not found on PCB")
    return float(m.group(1)), float(m.group(2))


def relink(sch_path, pcb_path):
    """Move parts onto SecureControllers symbols and add the extra ones (parts JSON)."""
    sys.path.insert(0, str(REPO / "tools"))
    import kicad_relink as kr
    import kicad_add_part as ka
    stock = next((p for p in STOCK_FP_CANDIDATES if p.is_dir()), None)
    if stock is None:
        sys.exit("KiCad stock footprint library not found")
    kr.STOCK_FP = stock
    # Deterministic UUIDs so every build writes the same file.
    counter = iter(range(1, 1 << 30))
    uuid.uuid4 = lambda: uuid.uuid5(uuid.NAMESPACE_URL, f"observer-relink-{next(counter)}")
    spec = json.loads((HERE / "observer_relink_pins.json").read_text())
    for ref, part in spec["relink"].items():
        argv = [str(sch_path), str(pcb_path), ref, part["symbol"], "--rewire"]
        for pin, net in sorted(part["pins"].items()):
            argv += ["--set", f"{pin}={net}"]
        sys.argv = ["kicad_relink.py"] + argv
        try:
            kr.main()
        except SystemExit as e:
            if e.code not in (0, None):
                sys.exit(f"relink {ref} failed: {e.code}")
        print(f"  relinked {ref} -> {part['symbol']}")
    lib = kr.LIB_DIR / (kr.NICK + ".kicad_sym")
    for ref, part in spec["add"].items():
        sx, sy = _sym_at(sch_path.read_text(encoding="utf-8"), part["near"])
        px, py = _fp_at(pcb_path.read_text(encoding="utf-8"), part["near"])
        fp = re.search(r'\(symbol "%s".*?\(property "Footprint" "([^"]+)"'
                       % re.escape(part["symbol"]), lib.read_text(encoding="utf-8"),
                       re.S).group(1)
        argv = [str(sch_path), str(pcb_path), ref, f"{kr.NICK}:{part['symbol']}",
                part["value"], fp, "--sch-at", f"{sx + 10.16},{sy}",
                "--pcb-at", f"{px + 1.0},{py}"]
        for pin, net in sorted(part["pins"].items()):
            argv += ["--net", f"{pin}={net}"]
        sys.argv = ["kicad_add_part.py"] + argv
        if ka.main():
            sys.exit(f"add {ref} failed")


# Power symbols the generator leaves with nothing on their pin (the 5 removed by
# hand in commit b0e223c; deleting them leaves the netlist unchanged).
ORPHAN_POWER = [("PGND", "148.59 353.73"), ("GND", "323.59 328.73"),
                ("GND", "323.59 340.73"), ("GND", "323.59 368.73"),
                ("GND", "323.59 380.73")]


def drop_orphan_power(sch_path):
    sys.path.insert(0, str(REPO / "tools"))
    import kicad_relink as kr
    text = sch_path.read_text(encoding="utf-8")
    for lib, at in ORPHAN_POWER:
        key = f'(symbol (lib_id "{lib}") (at {at} '
        if text.count(key) != 1:
            sys.exit(f"orphan power symbol {lib} at {at} not found once; generator changed")
        start = text.index(key)
        text = text[:start] + text[kr.block_end(text, start):].lstrip("\n")
    sch_path.write_text(text, encoding="utf-8")
    print(f"  removed {len(ORPHAN_POWER)} orphan power symbols")


def erc(sch_path):
    env = dict(os.environ)
    env.setdefault("SECURE_CONTROLLERS_LIB", str(SC / "kicad" / "libraries"))
    rpt = sch_path.with_suffix(".erc.json")
    subprocess.run(["kicad-cli", "sch", "erc", "--format", "json", "-o", str(rpt),
                    str(sch_path)], check=True, env=env, capture_output=True)
    data = json.loads(rpt.read_text())
    rpt.unlink()
    viol = [v for s in data["sheets"] for v in s["violations"]]
    errors = [v for v in viol if v["severity"] == "error"]
    print(f"  ERC: {len(errors)} errors, {len(viol) - len(errors)} warnings")
    for v in errors:
        print("   ", v["description"], [i.get("description") for i in v.get("items", [])])
    return len(errors)


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=pathlib.Path, default=KICADS / "Observer.kicad_sch",
                    help="schematic to write (default: the committed one)")
    ap.add_argument("--pcb-out", type=pathlib.Path,
                    help="write the relinked/added scratch PCB here (for trial layouts)")
    ap.add_argument("--update-pcb", action="store_true",
                    help="also write the relinked/added footprints to Observer.kicad_pcb")
    args = ap.parse_args()
    with tempfile.TemporaryDirectory() as td:
        tmp = pathlib.Path(td)
        sch, pcb = tmp / "Observer.kicad_sch", tmp / "Observer.kicad_pcb"
        shutil.copy(KICADS / "Observer.kicad_pcb", pcb)
        for f in ("sym-lib-table", "fp-lib-table", "Observer.kicad_pro"):
            if (KICADS / f).exists():
                shutil.copy(KICADS / f, tmp / f)
        generate(sch)
        relink(sch, pcb)
        drop_orphan_power(sch)
        if erc(sch):
            sys.exit("build failed: ERC errors (schematic not written)")
        shutil.copy(sch, args.out)
        if args.pcb_out:
            shutil.copy(pcb, args.pcb_out)
            print(f"  written {args.pcb_out}")
        if args.update_pcb:
            shutil.copy(pcb, KICADS / "Observer.kicad_pcb")
            print(f"  written {KICADS / 'Observer.kicad_pcb'}")
    print(f"  written {args.out}")


if __name__ == "__main__":
    main()
