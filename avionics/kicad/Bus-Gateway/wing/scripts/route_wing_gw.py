#!/usr/bin/env python3
"""Route WING-GW-1: planes, vias at the supply pads, tracks and ground fill.

    python3 scripts/route_wing_gw.py [--passes 120] [--seed 4] [--out board.kicad_pcb]

Runs gen_wing_gw_pcb.py for the placement, compiles router.cpp, and writes the board.  The same
parts table and seed give the same route.  Edit wing_gw_parts.py or this file, not the
.kicad_pcb: the next run overwrites hand edits.  The stages that need KiCad's Python run
under kicad-python3.  Frame: mm from the board's inboard corner, y down as KiCad draws it.
"""
# Authored by Claude (Anthropic) 2026-12-28. AI-generated; not human-authored.
import argparse
import itertools
import json
import math
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
from wing_gw_parts import (BOARD_H, BOARD_H_TIP, BOARD_L, GC, GCO, GR,  # noqa: E402
                           GRO, ISO_NETS, STEP_X, VC, VCO, VR, VRO)

NAME = "WING-GW-1"
OX = OY = 50.0
VIA_D, VIA_DRILL, EDGE = 0.5, 0.3, 0.32
CAN = {GC, GCO, VC, VCO, "CANH", "CANL"}
RS485 = ISO_NETS - CAN
# Regions of copper.  Bus sides are boxes round their pads; the logic side is everything
# BARRIER or more away from them.
BUS_BOXES = {2: [(EDGE, EDGE, 13.3, 3.85)],
             3: [(14.05, EDGE, 26.8, 2.5), (14.05, 2.5, 26.6, 3.85)]}
BARRIER = 3.27  # 3.2 mm by rule, plus the router's 0.05 mm grid rounding
STEP_Y = BOARD_H - BOARD_H_TIP
# Inner areas.  In1: ground of each region.  In2: 3.3 V, with a 5 V strip from the wires to the regulator.
IN2_5V = (EDGE, 7.0, 31.2, 9.1)
WIDTH = {"CANH": 0.25, "CANL": 0.25,
         "RS485_A": 0.25, "RS485_B": 0.25, GC: 0.25, GCO: 0.25, VC: 0.25, VCO: 0.25,
         GR: 0.25, GRO: 0.25, VR: 0.25, VRO: 0.25}
CLEAR = 0.15  # 6 mil between tracks; pours keep 0.2 mm
CODE = {"GND": 1, GC: 2, GR: 3, "+3V3": 4, "+5V": 5, GCO: 6, VC: 7, VCO: 8, GRO: 9, VR: 10,
        VRO: 11}
# The bus sides split at their ferrite beads: x, (In1 net, In2 net) inboard and outboard of it.
SPLIT = {2: (8.4, (GC, VC), (GCO, VCO)), 3: (21.9, (GR, VR), (GRO, VRO))}
# Pads that carry the supply current: how many vias each gets of its own.
HEAVY = {"J1.1": 3, "J1.2": 3, "C10.1": 2, "C10.2": 2, "U3.9": 2, "U3.10": 2, "C1.1": 3,
         "C1.2": 3, "C2.1": 3, "C2.2": 3, "L1.2": 2, "C16.1": 2, "C16.2": 2, "U4.9": 2,
         "U4.10": 2, "J4.1": 2, "J4.6": 2, "C4.1": 2, "C4.2": 2, "J5.4": 1, "U4.6": 1, "U3.4": 1, "U3.6": 1}
# Both bus sides are drawn here, not routed: they are 0.14 in (3.5 mm) high with parts on both
# faces.  Net, layer (0 F.Cu, 1 B.Cu), width, points.  The CAN part repeats 13.5 mm outboard.
SUPPLY = [
    (VCO, 1, 0.4, [(8.88, 1.3), (10.4, 1.3), (11.82, 1.1)]),
    (VCO, 1, 0.3, [(11.55, 1.2), (11.55, 2.95)]),
    (VCO, 0, 0.4, [(11.4, 2.2), (11.55, 2.95)]),
    (VC, 1, 0.25, [(7.92, 1.3), (6.3, 1.02)]),
    (VC, 1, 0.25, [(7.05, 1.15), (7.05, 2.95)]),
    (GCO, 1, 0.4, [(8.88, 2.9), (10.4, 3.25)]),
    (GCO, 1, 0.3, [(12.78, 1.1), (12.8, 2.95)]),
    (GCO, 0, 0.4, [(12.66, 2.2), (12.8, 2.95)]),
    (GC, 0, 0.3, [(7.6, 2.2), (7.7, 3.55)]),
    (GC, 1, 0.3, [(7.92, 2.9), (7.7, 3.55)]),
]
TWIN = {VCO: VRO, VC: VR, GC: GR, GCO: GRO}
DRAWN = SUPPLY + [(TWIN[n], la, w, [(x + 13.5, y) for x, y in pts]) for n, la, w, pts in SUPPLY]
DRAWN += [
    (VCO, 0, 0.4, [(10.12, 2.2), (10.12, 2.85), (11.55, 2.95)]),
    (GRO, 0, 0.3, [(23.62, 2.2), (22.93, 3.45)]),
    (GC, 1, 0.3, [(6.3, 1.98), (5.9, 2.95)]),
    (GC, 0, 0.4, [(6.32, 2.2), (5.9, 2.95), (5.05, 2.95), (5.05, 2.2)]),
    (GC, 1, 0.4, [(4.4, 1.8), (4.4, 2.95)]),
    (GC, 0, 0.4, [(5.05, 2.95), (4.4, 2.95)]),
    (VC, 0, 0.4, [(1.23, 2.2), (0.75, 3.35)]),
    ("CANH", 0, 0.25, [(2.51, 2.2), (2.51, 2.6), (1.9, 2.7)]),
    ("CANH", 1, 0.25, [(1.4, 1.8), (1.64, 3.35)]),
    ("CANL", 0, 0.25, [(3.77, 2.2), (3.45, 3.3)]),
    ("CANL", 1, 0.25, [(3.45, 3.3), (2.66, 3.35), (2.9, 1.8)]),
    ("RS485_A", 0, 0.25, [(18.55, 2.2), (18.55, 3.5), (14.73, 3.5), (14.73, 2.2)]),
    ("RS485_A", 1, 0.25, [(14.73, 3.35), (15.14, 3.35), (14.9, 1.8)]),
    ("RS485_B", 0, 0.25, [(16.0, 2.2), (16.0, 2.8), (17.28, 2.8), (17.28, 2.2)]),
    ("RS485_B", 1, 0.25, [(16.16, 3.35), (16.4, 1.8)]),
    ("RS485_B", 1, 0.25, [(16.16, 3.35), (16.75, 2.9)]),
    (GR, 1, 0.4, [(17.9, 1.8), (17.9, 2.9)]),
    (GR, 1, 0.3, [(19.8, 1.98), (19.2, 2.95)]),
    (VR, 0, 0.25, [(19.82, 2.3), (19.95, 2.45), (20.55, 2.95)]),
    # regulator: feedback up the middle of U5, switch node, enable to 5 V, 3.3 V sense
    ("FB", 1, 0.2, [(31.89, 10.8), (32.6, 10.8), (32.6, 8.6)]),
    ("FB", 1, 0.2, [(32.16, 8.6), (33.04, 8.6)]),
    ("SW", 1, 0.35, [(33.31, 9.8), (35.33, 9.8)]),
    ("+5V", 1, 0.3, [(29.6, 9.4), (31.2, 9.4), (31.6, 9.8), (31.89, 9.8)]),
    ("+5V", 1, 0.14, [(33.31, 10.3), (33.95, 10.3), (33.95, 11.35), (30.65, 11.35), (30.65, 9.4)]),
    ("GND", 1, 0.2, [(31.89, 10.3), (31.15, 10.3)]),
    ("+3V3", 1, 0.2, [(34.06, 8.6), (34.6, 8.75), (36.67, 8.75), (36.67, 9.6)]),
    # ground pins of the two processors, straight in to the exposed pads
    ("VCORE", 0, 0.2, [(30.9, 8.55), (30.4, 9.3), (30.1, 10.6)]),
    ("+3V3", 0, 0.2, [(33.35, 9.24), (33.4, 10.6)]),
    ("GND", 0, 0.2, [(33.85, 9.24), (33.85, 8.2)]),
    ("GND", 0, 0.2, [(47.95, 8.05), (47.0, 8.05)]),
    ("GND", 0, 0.2, [(47.25, 4.35), (47.25, 5.4)]),
    ("GND", 0, 0.2, [(43.75, 4.35), (43.75, 5.4)]),
    ("GND", 0, 0.2, [(43.05, 8.05), (44.0, 8.05)]),
    ("GND", 0, 0.2, [(47.25, 9.25), (47.25, 8.2)]),
]
DRAWN_VIAS = [(x + d, y, n if not d else TWIN[n]) for d in (0, 13.5) for x, y, n in (
    (11.55, 2.95, VCO), (7.05, 2.95, VC), (9.43, 3.45, GCO), (12.8, 2.95, GCO), (7.7, 3.55, GC))]
DRAWN_VIAS += [(5.9, 2.95, GC), (4.4, 2.95, GC), (0.75, 3.35, VC), (1.9, 2.7, "CANH"),
               (3.45, 3.3, "CANL"), (14.73, 3.35, "RS485_A"), (16.75, 2.9, "RS485_B"),
               (17.9, 2.9, GR), (19.2, 2.95, GR), (31.15, 10.3, "GND")]
DONE = {"U5.2", "U5.3", "U5.5", "R1.1", "U1.5", "U2.2", "U2.9", "U2.16", "U2.23", "U2.32"}
EP_VIAS = {"U1": [(33.6 + a, 6.8 + b) for a in (-1.3, -0.43, 0.43, 1.3) for b in (-1.3, 1.0)],
           "U2": [(45.5 + a, 6.8 + b) for a in (-1.3, 0, 1.3) for b in (-1.3, 0, 1.3)]}
SKIP = ISO_NETS | {"FB", "SW", "VCORE"}  # drawn in full


def region(x, y):
    """0 none, 1 logic, 2 CAN bus side, 3 RS-485 bus side."""
    far = 9e9
    for code, boxes in BUS_BOXES.items():
        for a, b, c, d in boxes:
            gap = math.hypot(max(a - x, x - c, 0), max(b - y, y - d, 0))
            if gap <= 1e-9:
                return code
            far = min(far, gap)
    top = EDGE + (STEP_Y if x > STEP_X - EDGE else 0)
    inboard = EDGE <= x <= BOARD_L - EDGE and top <= y <= BOARD_H - EDGE
    return int(inboard and far >= BARRIER)


def net_region(net):
    """Region a net belongs to."""
    return 2 if net in CAN else 3 if net in RS485 else 1


def planes(x, y):
    """Plane codes on In1 and In2."""
    code = region(x, y)
    if code == 1:
        a, b, c, d = IN2_5V
        five = a <= x <= c and b <= y <= d
        return 1, CODE["+5V" if five else "+3V3"]
    if code:
        at, low, high = SPLIT[code]
        return tuple(CODE[n] for n in (low if x < at else high))
    return 0, 0


def box_gap(x, y, b):
    """Distance from a point to a box."""
    return math.hypot(max(b[0] - x, x - b[2], 0), max(b[1] - y, y - b[3], 0))


def seg_gap(x, y, a, b):
    """Distance from a point to a segment."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    q = dx * dx + dy * dy
    t = max(0, min(1, ((x - a[0]) * dx + (y - a[1]) * dy) / q)) if q else 0
    return math.hypot(a[0] + t * dx - x, a[1] + t * dy - y)


def fanout(pads):
    """Vias and short tracks at the exposed pads and the supply pads."""
    vias, done = list(DRAWN_VIAS), set(DONE)
    stubs = [(la, a, b, w, n) for n, la, w, pts in DRAWN for a, b in itertools.pairwise(pts)]
    def free_via(x, y, net, ep=""):
        r = VIA_D / 2
        ring = [(x + r * math.cos(k * math.pi / 8), y + r * math.sin(k * math.pi / 8))
                for k in range(16)]
        if any(region(a, b) != net_region(net) for a, b in ring):
            return False
        if net in CODE and any(CODE[net] not in planes(x + a, y + b)
                               for a in (-0.35, 0.35) for b in (-0.35, 0.35)):
            return False
        for key, _, b, n in pads:
            if key != f"{ep}.33" and box_gap(x, y, b) < r + (0.05 if n == net else CLEAR + 0.005):
                return False
        if any(math.hypot(x - a, y - b) < VIA_D + (0.06 if n == net else CLEAR + 0.005)
               for a, b, n in vias):
            return False
        return all(n == net or seg_gap(x, y, a, b) >= r + w / 2 + CLEAR + 0.005
                   for _, a, b, w, n in stubs)

    def free_stub(layer, a, b, w, net):
        k = max(2, int(math.dist(a, b) / 0.05))
        for i in range(k + 1):
            x, y = a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k
            if any(n != net and la == layer and box_gap(x, y, box) < w / 2 + CLEAR + 0.005
                   for _, la, box, n in pads):
                return False
            if any(n != net and math.hypot(x - p, y - q) < (w + VIA_D) / 2 + CLEAR + 0.005
                   for p, q, n in vias):
                return False
            if any(n != net and la == layer
                   and seg_gap(x, y, p, q) < (w + v) / 2 + CLEAR + 0.005
                   for la, p, q, v, n in stubs):
                return False
        return True

    for ref, spots in EP_VIAS.items():
        got = [(x, y, "GND") for x, y in spots if free_via(x, y, "GND", ref)]
        vias += got
        done.add(f"{ref}.33")
        print(f"  {ref} exposed pad: {len(got)} vias")
    where = {p[0]: p for p in pads}
    for key, want in HEAVY.items():
        _, layer, b, net = where[key]
        cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
        w = 0.2 if key[:2] == "U5" else min(0.5, b[2] - b[0], b[3] - b[1])
        spots = []
        for i in range(-40, 41):
            for j in range(-40, 41):
                x, y = cx + i * 0.1, cy + j * 0.1
                near = (min(max(x, b[0] + w / 2), b[2] - w / 2),
                        min(max(y, b[1] + w / 2), b[3] - w / 2))
                spots.append((round(box_gap(x, y, b), 3), round(math.hypot(x - cx, y - cy), 3),
                              x, y, near))
        got = 0
        for _, _, x, y, near in sorted(spots):
            if got == want:
                break
            if free_via(x, y, net) and free_stub(layer, near, (x, y), w, net):
                vias.append((x, y, net))
                stubs.append((layer, near, (x, y), w, net))
                got += 1
        print(f"  {key} {net}: {got} of {want} vias")
        if got:
            done.add(key)
    return vias, stubs, done


def problem(pads, vias, stubs, done):
    """Text input for router.cpp."""
    names = sorted({p[3] for p in pads if p[3] and not p[3].startswith("unconnected")})
    index = {n: i for i, n in enumerate(names)}
    out = [f"{BOARD_L} {BOARD_H} {VIA_D / 2}", str(len(names))]
    out += [f"{n} {WIDTH.get(n, 0.2 if n in CODE else 0.14)} {CLEAR + 0.005} {CLEAR + 0.005} {CODE.get(n, -1)} "
            f"{net_region(n)} 0" for n in names]
    out.append(str(len(pads)))
    out += [f"{index.get(n, -1)} {la} " + " ".join(f"{v:.4f}" for v in b) for _, la, b, n in pads]
    fixed = [(n, -1, x, y, x, y, VIA_D / 2) for x, y, n in vias]
    fixed += [(n, la, *a, *b, w / 2) for la, a, b, w, n in stubs]
    out.append(str(len(fixed)))
    out += [f"{index[f[0]]} {f[1]} " + " ".join(f"{v:.4f}" for v in f[2:]) for f in fixed]
    nx, ny = round(BOARD_L / 0.1) + 1, round(BOARD_H / 0.1) + 1

    def deep(fn, i, j):
        got = {fn(i / 10 + a, j / 10 + b) for a in (-0.35, 0, 0.35) for b in (-0.35, 0, 0.35)}
        return got.pop() if len(got) == 1 else 0

    for fn in (lambda i, j: deep(lambda x, y: planes(x, y)[0], i, j),
               lambda i, j: deep(lambda x, y: planes(x, y)[1], i, j),
               lambda i, j: region(i / 10, j / 10)):
        out += ["".join(chr(48 + fn(i, j)) for i in range(nx)) for j in range(ny)]
    conns, groups = [], {}
    for i, (key, _, _, n) in enumerate(pads):
        if n in SKIP:
            continue
        if n in CODE:
            if key not in done and key not in ("U1.4", "C3.1"):
                conns.append((n, 1, [i]))
        elif n in index:
            groups.setdefault(n, []).append(i)
    conns += [(n, 0, p) for n, p in groups.items() if len(p) > 1]
    where = {p[0]: i for i, p in enumerate(pads)}
    conns.append(("+3V3", 1, [where["C3.1"], where["U1.4"]]))  # joined by drawn track
    for group in JOIN:
        conns.append((pads[where[group[0]]][3], 0, [where[k] for k in group]))
    out.append(str(len(conns)))
    out += [f"{index[n]} {t} {len(p)} " + " ".join(map(str, p)) for n, t, p in conns]
    return "\n".join(out) + "\n"


# Supply loops that also need track on the part face, not only the plane.
JOIN = [("L1.2", "C2.1")]


def stage_export(work):
    """Pads of the placed board, as JSON."""
    import pcbnew
    board = pcbnew.LoadBoard(str(work / "placed.kicad_pcb"))
    pads = []
    for fp in board.GetFootprints():
        for p in fp.Pads():
            if not p.IsOnLayer(pcbnew.F_Cu) and not p.IsOnLayer(pcbnew.B_Cu):
                continue  # paste only
            b = p.GetBoundingBox()
            box = [round(pcbnew.ToMM(v) - 50.0, 4)
                   for v in (b.GetLeft(), b.GetTop(), b.GetRight(), b.GetBottom())]
            pads.append((f"{fp.GetReference()}.{p.GetNumber()}",
                         0 if p.IsOnLayer(pcbnew.F_Cu) else 1, box, p.GetNetname()))
    (work / "pads.json").write_text(json.dumps(sorted(pads)))


def outline_of(codes):
    """Zone outline: 1 for the logic side, (region, 0 or 1) for a bus side's two halves."""
    if codes == 1:
        top = EDGE + STEP_Y
        return [(EDGE, 3.85 + BARRIER), (26.6, 3.85 + BARRIER), (28.0, 6.88), (29.0, 6.2),
                (29.7, 5.1), (29.95, 3.9), (30.1, 2.5), (30.1, top), (BOARD_L - EDGE, top),
                (BOARD_L - EDGE, BOARD_H - EDGE), (EDGE, BOARD_H - EDGE)]
    x0, _, x1, _ = BUS_BOXES[codes[0]][0]
    at = SPLIT[codes[0]][0]
    a, b = (x0, at - 0.1) if codes[1] == 0 else (at + 0.1, x1)
    if codes == (3, 1):
        return [(a, EDGE), (b, EDGE), (b, 2.5), (b - 0.2, 2.5), (b - 0.2, 3.85), (a, 3.85)]
    return [(a, EDGE), (b, EDGE), (b, 3.85), (a, 3.85)]


def stage_import(work, out):
    """Tracks, vias and zones into the placed board."""
    import pcbnew
    board = pcbnew.LoadBoard(str(work / "placed.kicad_pcb"))

    def pt(x, y):
        return pcbnew.VECTOR2I(pcbnew.FromMM(OX + x), pcbnew.FromMM(OY + y))

    def via(x, y, net):
        v = pcbnew.PCB_VIA(board)
        v.SetPosition(pt(x, y))
        v.SetWidth(pcbnew.F_Cu, pcbnew.FromMM(VIA_D))
        v.SetDrill(pcbnew.FromMM(VIA_DRILL))
        v.SetNet(board.FindNet(net))
        board.Add(v)

    def track(layer, a, b, w, net):
        t = pcbnew.PCB_TRACK(board)
        t.SetLayer(pcbnew.B_Cu if layer else pcbnew.F_Cu)
        t.SetStart(pt(*a))
        t.SetEnd(pt(*b))
        t.SetWidth(pcbnew.FromMM(w))
        t.SetNet(board.FindNet(net))
        board.Add(t)

    def zone(net, layer, points, priority):
        z = pcbnew.ZONE(board)
        z.SetLayer(layer)
        z.SetNet(board.FindNet(net))
        z.SetAssignedPriority(priority)
        z.SetLocalClearance(pcbnew.FromMM(0.2))
        z.SetMinThickness(pcbnew.FromMM(0.2))
        z.SetThermalReliefGap(pcbnew.FromMM(0.2))
        z.SetThermalReliefSpokeWidth(pcbnew.FromMM(0.3))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
        z.SetZoneName(f"{net}-{board.GetLayerName(layer)}")
        chain = pcbnew.SHAPE_LINE_CHAIN()
        for p in points:
            chain.Append(pt(*p))
        chain.SetClosed(True)
        z.Outline().AddOutline(chain)
        board.Add(z)

    fan = json.loads((work / "fan.json").read_text())
    for x, y, net in fan["vias"]:
        via(x, y, net)
    for layer, a, b, w, net in fan["stubs"]:
        track(layer, a, b, w, net)
    for line in (work / "routes.txt").read_text().splitlines():
        kind, net, *v = line.split()
        v = [float(q) for q in v]
        if kind == "V":
            via(*v, net)
        else:
            track(int(v[0]), v[2:4], v[4:6], v[1], net)
    a, b, c, d = IN2_5V
    zone("+5V", pcbnew.In2_Cu, [(a, b + 0.12), (c, b + 0.12), (c, d), (a, d)], 1)
    zone("+3V3", pcbnew.In2_Cu, outline_of(1), 0)
    for layer in (pcbnew.In1_Cu, pcbnew.F_Cu, pcbnew.B_Cu):
        zone("GND", layer, outline_of(1), 0)
    for code, (_, *sides) in SPLIT.items():
        for side, (gnd, supply) in enumerate(sides):
            for layer in (pcbnew.In1_Cu, pcbnew.F_Cu, pcbnew.B_Cu):
                zone(gnd, layer, outline_of((code, side)), 0)
            zone(supply, pcbnew.In2_Cu, outline_of((code, side)), 0)
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    board.BuildConnectivity()
    tracks = list(board.GetTracks())
    print("  tracks", sum(t.GetClass() == "PCB_TRACK" for t in tracks),
          "vias", sum(t.GetClass() == "PCB_VIA" for t in tracks),
          "unconnected", board.GetConnectivity().GetUnconnectedCount(False))
    pcbnew.SaveBoard(str(out), board, True)


def main():
    """Drive the stages."""
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--passes", type=int, default=120)
    ap.add_argument("--seed", type=int, default=4, help="net order of the router")
    ap.add_argument("--work", type=Path, help="scratch folder (default: a new one)")
    ap.add_argument("--out", type=Path, default=ROOT / f"{NAME}.kicad_pcb")
    ap.add_argument("--stage", choices=("export", "import"))
    a = ap.parse_args()
    if a.stage == "export":
        return stage_export(a.work)
    if a.stage == "import":
        return stage_import(a.work, a.out)
    work = a.work or Path(tempfile.mkdtemp(prefix="wing-gw-"))
    work.mkdir(parents=True, exist_ok=True)
    me = str(Path(__file__).resolve())
    subprocess.run(["kicad-python3", str(HERE / "gen_wing_gw_pcb.py"),
                    str(work / "placed.kicad_pcb")], check=True)
    subprocess.run(["kicad-python3", me, "--stage", "export", "--work", str(work)], check=True)
    pads = [tuple(p) for p in json.loads((work / "pads.json").read_text())]
    vias, stubs, done = fanout(pads)
    (work / "fan.json").write_text(json.dumps({"vias": vias, "stubs": stubs}))
    (work / "problem.txt").write_text(problem(pads, vias, stubs, done))
    subprocess.run(["g++", "-O3", "-o", str(work / "router"), str(HERE / "router.cpp")],
                   check=True, stderr=subprocess.DEVNULL)
    routed = subprocess.run([str(work / "router"), str(work / "problem.txt"),
                             str(work / "routes.txt"), str(a.passes), str(a.seed)], check=False)
    if routed.returncode:  # never write a part-routed board over the good one
        print(f"NOT ROUTED: {a.out} is unchanged; the attempt is in {work}", file=sys.stderr)
        return 1
    subprocess.run(["kicad-python3", me, "--stage", "import", "--work", str(work),
                    "--out", str(a.out.resolve())], check=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
