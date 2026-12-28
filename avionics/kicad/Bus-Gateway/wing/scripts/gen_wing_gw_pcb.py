#!/usr/bin/env python3
"""Place WING-GW-1: footprints, nets and outline, no tracks (route_wing_gw.py adds those).

Run with KiCad's own Python:  kicad-python3 scripts/gen_wing_gw_pcb.py [board.kicad_pcb]
Then:  kicad-cli pcb drc --severity-all WING-GW-1.kicad_pcb
Also prints the smallest pad-to-edge gap and the smallest gap across the isolation.
"""
import itertools
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import pcbnew

sys.path.insert(0, str(Path(__file__).resolve().parent))
from wing_gw_parts import (BOARD_H, BOARD_T, ISO_NETS, OUTLINE, PARTS,  # noqa: E402
                           STEP_X)

ROOT = Path(__file__).resolve().parents[1]
LOCAL = ROOT / "WING-GW.pretty"
STOCK = Path(os.environ.get("KICAD9_FOOTPRINT_DIR", "/usr/share/kicad/footprints"))
OUT = ROOT / "WING-GW-1.kicad_pcb"
OX, OY = 50.0, 50.0


def mm(v):
    """Millimeters to board units."""
    return pcbnew.FromMM(float(v))


def at(x, y):
    """Placement frame (y up) to KiCad coordinates (y down)."""
    return pcbnew.VECTOR2I(mm(OX + x), mm(OY + BOARD_H - y))


def pad(fp, number, x, y, w, h):
    """Add one surface pad."""
    p = pcbnew.PAD(fp)
    p.SetNumber(str(number))
    p.SetShape(pcbnew.PAD_SHAPE_ROUNDRECT)
    p.SetRoundRectRadiusRatio(0.1)
    p.SetAttribute(pcbnew.PAD_ATTRIB_SMD)
    p.SetLayerSet(pcbnew.PAD.SMDMask())
    p.SetSize(pcbnew.VECTOR2I(mm(w), mm(h)))
    p.SetPosition(pcbnew.VECTOR2I(mm(x), mm(y)))
    fp.Add(p)


def rect(fp, layer, x, y, width):
    """Add a centered rectangle."""
    s = pcbnew.PCB_SHAPE(fp, pcbnew.SHAPE_T_RECT)
    s.SetStart(pcbnew.VECTOR2I(mm(-x), mm(-y)))
    s.SetEnd(pcbnew.VECTOR2I(mm(x), mm(y)))
    s.SetLayer(layer)
    s.SetWidth(mm(width))
    fp.Add(s)


def local_footprints():
    """Write the library: TI's land pattern and the wire pads."""
    LOCAL.mkdir(exist_ok=True)
    plugin = pcbnew.PCB_IO_MGR.PluginFind(pcbnew.PCB_IO_MGR.KICAD_SEXP)
    jobs = {"SOIC-20W_TI_DFM0020A":
            "TI DFM0020A land pattern, isow1044.pdf p. 46: 2.1 x 0.6 mm pads, 9.7 mm rows"}
    jobs.update({f"WirePads_1x{n:02d}_P1.5mm": f"{n} soldered wire pads, 1.0 x 1.9 mm, 30-26 AWG"
                 for n in (2, 3, 4, 7)})
    for name, text in jobs.items():
        fp = pcbnew.FOOTPRINT(None)
        fp.SetFPID(pcbnew.LIB_ID("WING-GW", name))
        fp.SetLibDescription(text)
        fp.SetAttributes(pcbnew.FP_SMD)
        if name.startswith("SOIC"):
            for i in range(10):
                pad(fp, i + 1, -4.85, -5.715 + 1.27 * i, 2.1, 0.6)
                pad(fp, 20 - i, 4.85, -5.715 + 1.27 * i, 2.1, 0.6)
            rect(fp, pcbnew.F_Fab, 3.75, 6.4, 0.1)
            rect(fp, pcbnew.F_CrtYd, 6.15, 6.72, 0.05)
        else:
            n = int(name[11:13])
            for i in range(n):
                pad(fp, i + 1, 1.5 * (i - (n - 1) / 2), 0, 1.0, 1.9)
            rect(fp, pcbnew.F_CrtYd, 0.75 * n, 1.2, 0.05)
        plugin.FootprintSave(str(LOCAL), fp)


def unused_pins():
    """KiCad's own net names for the unused pins, as {(ref, pin): net}, from the schematic."""
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "wing.net"
        subprocess.run(["kicad-cli", "sch", "export", "netlist", "-o", str(out),
                        str(ROOT / "WING-GW-1.kicad_sch")], check=True, capture_output=True)
        text = out.read_text()
    names = {}
    for chunk in text.split("(net (code")[1:]:
        name = re.search(r'\(name "([^"]*)"\)', chunk)[1]
        if name.startswith("unconnected-"):
            for pin in re.findall(r'\(node \(ref "([^"]+)"\) \(pin "([^"]+)"\)', chunk):
                names[pin] = name
    return names


def build():
    """Place every part and return the board."""
    board = pcbnew.BOARD()
    board.SetCopperLayerCount(4)
    ds = board.GetDesignSettings()
    ds.SetBoardThickness(mm(BOARD_T))
    ds.m_CopperEdgeClearance = mm(0.3)
    for a, b in zip(OUTLINE, OUTLINE[1:] + OUTLINE[:1]):
        s = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(at(*a))
        s.SetEnd(at(*b))
        s.SetLayer(pcbnew.Edge_Cuts)
        s.SetWidth(mm(0.05))
        board.Add(s)
    nets = {}
    unused = unused_pins()
    for name in sorted({n for p in PARTS.values() for n in p[3].values()} | set(unused.values())):
        nets[name] = pcbnew.NETINFO_ITEM(board, name)
        board.Add(nets[name])
    for ref, (_, value, footprint, pins, (x, y, rot, side), dnp) in PARTS.items():
        lib, name = footprint.split(":")
        folder = LOCAL if lib == "WING-GW" else STOCK / f"{lib}.pretty"
        fp = pcbnew.FootprintLoad(str(folder), name)
        fp.SetFPID(pcbnew.LIB_ID(lib, name))
        fp.SetReference(ref)
        fp.SetValue(value)
        fp.SetDNP(dnp)
        fp.Reference().SetVisible(False)
        fp.Value().SetVisible(False)
        board.Add(fp)
        fp.SetPosition(at(x, y))
        if side == "B":
            fp.Flip(at(x, y), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
        fp.SetOrientationDegrees(rot)
        have = {p.GetNumber() for p in fp.Pads()}
        assert set(pins) <= have, (ref, set(pins) - have)
        for p in fp.Pads():
            if p.GetNumber() in pins:
                p.SetNet(nets[pins[p.GetNumber()]])
            elif (ref, p.GetNumber()) in unused:
                p.SetNet(nets[unused[ref, p.GetNumber()]])
    return board


def report(board):
    """Print the two gaps DRC does not state."""
    boxes = []
    for fp in board.GetFootprints():
        for p in fp.Pads():
            b = p.GetBoundingBox()
            v = [pcbnew.ToMM(q) for q in (b.GetLeft(), b.GetTop(), b.GetRight(), b.GetBottom())]
            boxes.append((fp.GetReference(), p.GetNumber(), p.GetNetname(), v))
    edge = []
    for ref, num, _, (x0, y0, x1, y1) in boxes:
        x0, x1 = x0 - OX, x1 - OX
        lo, hi = OY + BOARD_H - y1, OY + BOARD_H - y0
        top = BOARD_H if x1 <= STEP_X else OUTLINE[2][1]
        edge.append((round(min(x0, OUTLINE[1][0] - x1, lo, top - hi), 3), ref, num))
    print("pad to edge, smallest (mm):", sorted(edge)[:4])
    gaps = []
    for a, b in itertools.product([q for q in boxes if q[2] in ISO_NETS],
                                  [q for q in boxes if q[2] and q[2] not in ISO_NETS
                                   and not q[2].startswith("unconnected-")]):
        dx = max(a[3][0] - b[3][2], b[3][0] - a[3][2], 0)
        dy = max(a[3][1] - b[3][3], b[3][1] - a[3][3], 0)
        gaps.append((round((dx * dx + dy * dy) ** 0.5, 2), a[0], b[0]))
    print("pads across the isolation, smallest (mm, either face):", sorted(gaps)[:4])


if __name__ == "__main__":
    if len(sys.argv) == 1:
        local_footprints()
    trial = build()
    pcbnew.SaveBoard(sys.argv[1] if len(sys.argv) > 1 else str(OUT), trial)
    report(trial)
