"""Bring an Observer TRIAL board's footprints and pad nets in line with the schematic netlist.

Usage (KiCad's Python):
    kicad-python3 sync_pcb_from_netlist.py IN.kicad_pcb NETLIST.net OUT.kicad_pcb

Reads a kicad-cli `--format kicadsexpr` netlist. Every pad gets the net the netlist gives its
(ref, pin); pads the netlist leaves out get no net. Footprints in the netlist but not on the board
are loaded from their library footprint and dropped at the board origin for the placer to move.
Footprints on the board but not in the netlist are reported (mounting holes, test points and the
like are kept). Never run it on the committed Observer.kicad_pcb.
"""
import os
import re
import sys

import pcbnew

FP_DIRS = {
    "SecureControllers": os.environ.get(
        "SECURE_CONTROLLERS_FP",
        "/home/user/SecureControllers/kicad/libraries/SecureControllers.pretty"),
    "Observer": os.path.join(os.path.dirname(__file__), "..", "Observer.pretty"),
}
STOCK_CANDIDATES = ("/usr/share/kicad/footprints", "/opt/kicad-9.0.2/usr/share/kicad/footprints")
STOCK = next((p for p in STOCK_CANDIDATES if os.path.isdir(p)), "")


def parse(netlist):
    text = open(netlist, encoding="utf-8").read()
    comps = dict(re.findall(r'\(comp \(ref "([^"]+)"\)\s*\(value "[^"]*"\)\s*'
                            r'\(footprint "([^"]*)"\)', text))
    pins = {}
    for blk in text.split("(net (code")[1:]:
        name = re.search(r'\(name "([^"]*)"', blk).group(1)
        for ref, pin in re.findall(r'\(ref "([^"]+)"\) \(pin "([^"]+)"', blk):
            pins[(ref, pin)] = None if name.startswith("unconnected") else name
    return comps, pins


def load_fp(lib_id):
    lib, name = lib_id.split(":", 1)
    path = FP_DIRS.get(lib, os.path.join(STOCK, lib + ".pretty"))
    return pcbnew.FootprintLoad(path, name)


def main(src, netlist, out):
    board = pcbnew.LoadBoard(src)
    comps, pins = parse(netlist)
    have = {f.GetReference(): f for f in board.GetFootprints()}
    for ref, lib_id in comps.items():
        if ref not in have and lib_id:
            fp = load_fp(lib_id)
            fp.SetReference(ref)
            board.Add(fp)
            have[ref] = fp
            print(f"added {ref} ({lib_id})")
    in_net = set(comps) | {r for r, _ in pins}
    nets = {}
    for ref, fp in have.items():
        if ref not in in_net:
            continue
        for pad in fp.Pads():
            name = pins.get((ref, pad.GetNumber()))
            if name is None:
                pad.SetNetCode(0)
                continue
            if name not in nets:
                ni = board.FindNet(name)
                if ni is None:
                    ni = pcbnew.NETINFO_ITEM(board, name)
                    board.Add(ni)
                nets[name] = ni
            pad.SetNet(nets[name])
    extra = sorted(r for r in have if r not in in_net)
    print("not in netlist (kept):", " ".join(extra))
    board.Save(out)


if __name__ == "__main__":
    main(*sys.argv[1:4])
