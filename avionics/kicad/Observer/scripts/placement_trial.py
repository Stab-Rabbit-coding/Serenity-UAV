#!/usr/bin/env python3
"""Write a TRIAL copy of the Observer PCB with the Option 1 outline and placement.

Run through KiCad's bundled Python (it has pcbnew):
  ln -s /usr/local/lib/kicad-9.0.2/run /tmp/kicad-python3
  /tmp/kicad-python3 placement_trial.py OUT.kicad_pcb [W H]
Reads kicads/Observer.kicad_pcb, never writes it. Moves every footprint to the pad-extent
plan of placement_plan.py, redraws the outline W x H mm, drops the three copper zones and the
old outline. Nothing is routed. Output is for review, not for fabrication.
"""
import importlib.util
import os
import sys
from typing import Any
from pathlib import Path

import pcbnew  # type: ignore[import-not-found]

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("placement_plan", HERE / "placement_plan.py")
assert spec is not None and spec.loader is not None
plan = importlib.util.module_from_spec(spec)
OUT_PATH = sys.argv[1] if len(sys.argv) > 1 else "trial.kicad_pcb"
sys.argv = [sys.argv[0]] + sys.argv[2:]
spec.loader.exec_module(plan)

MM = 1_000_000
# corner radius, mm: 2.2 mm (0.087 in) puts each arc concentric with its corner hole
CORNER_R = 2.2
# extra room (mm, total across the part) left round big ICs so support parts fit beside pins
HALO = {"U2": 3.2, "U3": 2.4, "U5": 1.6, "U4": 1.0, "U6": 1.0,
        "U_REG_3V3": 2.6, "U_REG_1V2": 2.6, "U_REG_2V5": 2.0,
        "J_ETH_IN": 3.0, "J_ETH_OUT": 3.0}


class Box:
    def __init__(self, x0, y0, x1, y1):
        self.x0, self.y0, self.x1, self.y1 = x0, y0, x1, y1

    def GetWidth(self):
        return self.x1 - self.x0

    def GetHeight(self):
        return self.y1 - self.y0

    def center(self):
        return (self.x0 + self.x1) // 2, (self.y0 + self.y1) // 2


def pad_bbox(fp):
    """Courtyard box of the footprint at its current pose (falls back to the pad box)."""
    layer = pcbnew.B_CrtYd if fp.GetLayer() == pcbnew.B_Cu else pcbnew.F_CrtYd
    cb = fp.GetCourtyard(layer).BBox()
    if cb.GetWidth() > 0:
        return Box(cb.GetX(), cb.GetY(), cb.GetX() + cb.GetWidth(), cb.GetY() + cb.GetHeight())
    xs0, ys0, xs1, ys1 = [], [], [], []
    for pad in fp.Pads():
        b = pad.GetBoundingBox()
        xs0.append(b.GetX())
        ys0.append(b.GetY())
        xs1.append(b.GetX() + b.GetWidth())
        ys1.append(b.GetY() + b.GetHeight())
    return Box(min(xs0), min(ys0), max(xs1), max(ys1))


def strip_blocks(text: str) -> str:
    """Remove top-level (zone ...) blocks and Edge.Cuts (gr_line ...) blocks (SWIG cannot)."""
    out = []
    i = 0
    n = len(text)
    while i < n:
        j = min(
            (x for x in (text.find("\n\t(", i), text.find("\n(gr_", i)) if x >= 0), default=-1
        )
        if j < 0:
            out.append(text[i:])
            break
        out.append(text[i:j])
        k = j + (2 if text.startswith("\n\t(", j) else 1)
        depth = 0
        m = k
        while m < n:
            c = text[m]
            if c == "(":
                depth += 1
            elif c == ")":
                depth -= 1
                if depth == 0:
                    break
            m += 1
        block = text[k:m + 1]
        drop = block.startswith("(zone") or (
            block.startswith("(gr_") and '(layer "Edge.Cuts")' in block
        )
        if not drop:
            out.append(text[j:m + 1])
        i = m + 1
    return "".join(out)


def courtyard_size(fp):
    """Courtyard width and height in mm at the footprint's current orientation."""
    layer = pcbnew.B_CrtYd if fp.GetLayer() == pcbnew.B_Cu else pcbnew.F_CrtYd
    box = fp.GetCourtyard(layer).BBox()
    return box.GetWidth() / MM, box.GetHeight() / MM


def add_outline(board: Any, x0: int, y0: int, W: float, H: float, r: float) -> None:
    """W x H mm outline with corner radius r mm (arcs concentric with the corner holes)."""
    def pt(u: float, v: float) -> Any:
        return pcbnew.VECTOR2I(int(x0 + u * MM), int(y0 + (H - v) * MM))

    def shape(kind: Any) -> Any:
        sh = pcbnew.PCB_SHAPE(board)
        sh.SetShape(kind)
        sh.SetLayer(pcbnew.Edge_Cuts)
        sh.SetWidth(int(0.1 * MM))
        return sh

    for a, b in (((r, 0), (W - r, 0)), ((W, r), (W, H - r)),
                 ((W - r, H), (r, H)), ((0, H - r), (0, r))):
        seg = shape(pcbnew.SHAPE_T_SEGMENT)
        seg.SetStart(pt(*a))
        seg.SetEnd(pt(*b))
        board.Add(seg)
    # arcs by start, middle and end points (unambiguous direction)
    k = r * (1 - 0.5 ** 0.5)
    for st, mid, en in (((0, r), (k, k), (r, 0)),
                        ((W - r, 0), (W - k, k), (W, r)),
                        ((W, H - r), (W - k, H - k), (W - r, H)),
                        ((r, H), (k, H - k), (0, H - r))):
        arc = shape(pcbnew.SHAPE_T_ARC)
        arc.SetArcGeometry(pt(*st), pt(*mid), pt(*en))
        board.Add(arc)


def main(out: str) -> None:
    W, H = plan.W, plan.H
    src_path = Path(os.environ.get("OBS_SRC_PCB", HERE.parent / "kicads" / "Observer.kicad_pcb"))
    src = src_path.read_text()
    tmp = Path(out).with_suffix(".src.kicad_pcb")
    tmp.write_text(strip_blocks(src))
    board = pcbnew.LoadBoard(str(tmp))
    x0, y0 = 200 * MM, 130 * MM  # board origin: forward edge at x0, panel edge at y0 + H
    add_outline(board, x0, y0, W, H, CORNER_R)
    fps = {f.GetReference(): f for f in board.GetFootprints()}
    for ref, fp in fps.items():
        fp.SetOrientationDegrees(0)
        w, h = courtyard_size(fp)
        if w > 0 and not ref.startswith("MH"):
            plan.OVERRIDE[ref] = (w + 0.2 + HALO.get(ref, 0.0), h + 0.2 + HALO.get(ref, 0.0))
    som = fps["U_SOM"]
    som_w, som_h = plan.OVERRIDE["U_SOM"]
    for pad in som.Pads():
        if pad.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
            px = (pad.GetPosition().x - som.GetPosition().x) / MM
            py = (pad.GetPosition().y - som.GetPosition().y) / MM
            size = pad.GetSizeX() / MM
            plan.SOM_HOLES.append((px + som_w / 2, som_h / 2 - py, size + 2.3))
    front, back, failed, dims = plan.build()
    placed = {}
    for face in (front, back):
        for ref, u, v, w, h in face.items:
            if ref in ("MOUNT", "SOMHOLE"):
                continue
            placed[ref] = (u, v, w, h)
    # mounting holes to the corners
    holes = [(2.2, 2.2), (W - 2.2, 2.2), (W - 2.2, H - 2.2), (2.2, H - 2.2)]
    for name, (hu, hv) in zip(("MH1", "MH2", "MH3", "MH4"), holes):
        fp = fps[name]
        fp.SetPosition(pcbnew.VECTOR2I(int(x0 + hu * MM), int(y0 + (H - hv) * MM)))
    for ref, (u, v, w, h) in placed.items():
        fp = fps[ref]
        # try orientations until the pad box matches the planned w x h (mm)
        best = None
        for rot in (0, 90, 180, 270):
            fp.SetOrientationDegrees(rot)
            bb = pad_bbox(fp)
            extra = 0.2 + HALO.get(ref, 0.0)
            err = abs(bb.GetWidth() / MM + extra - w) + abs(bb.GetHeight() / MM + extra - h)
            if ref == "U_SOM":
                err = 0.0 if rot == 0 else 9.0
            if best is None or err < best[0] - 1e-6:
                best = (err, rot)
        assert best is not None
        fp.SetOrientationDegrees(best[1])
        bb = pad_bbox(fp)
        cx, cy = bb.center()
        px, py = fp.GetPosition().x, fp.GetPosition().y
        tx = x0 + (u + w / 2) * MM
        ty = y0 + (H - (v + h / 2)) * MM
        fp.SetPosition(pcbnew.VECTOR2I(int(px + tx - cx), int(py + ty - cy)))
    board.Save(out)
    tmp.unlink()
    print("saved", out, "placed", len(placed), "failed", failed or "none")


main(OUT_PATH)
