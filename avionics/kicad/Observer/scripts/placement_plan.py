#!/usr/bin/env python3
"""Zone-level placement plan for the resized Cargo Observer (OBS-CARGO-RESIZE).

Board frame: u along the flow from the forward edge (0 to W mm), v up from the panel edge
(0 to H mm). Each footprint is a rectangle of pad extent plus 0.25 mm per side (area_budget.py).
Fixed parts go where the plan says; the rest are packed first-fit on a 0.25 mm raster. This
checks that a placement exists at the pad-extent level. It is NOT a courtyard-level layout and
moves no footprint in the KiCad file.
Run: python3 -I placement_plan.py [W H]
"""
import re
import sys
from pathlib import Path

PCB = Path(__file__).resolve().parents[1] / "kicads" / "Observer.kicad_pcb"
W = float(sys.argv[1]) if len(sys.argv) > 1 else 46.0
H = float(sys.argv[2]) if len(sys.argv) > 2 else 58.0
STEP = 0.25
EDGE = 0.5  # keep-out from board edge (copper-to-edge floor is 0.3 mm)
MARGIN = 0.25
OVERRIDE: dict = {}  # ref -> (w, h) courtyard size in mm, set by placement_trial.py
# SoM NPTH holes as (du, dv, keep-out size) from the module rect corner, v up
SOM_HOLES: list = []
SENSORS = ("J_CAM1", "J_CAM2", "J_TOF", "J_LASER")
HARNESS = ("J_ETH_IN", "J_ETH_OUT", "J_PWR", "J_CANFD", "J_RS485_IN", "J_RS485_OUT")


def load() -> dict:
    text = PCB.read_text()
    starts = [m.start() for m in re.finditer(r"\n\t\(footprint ", text)]
    out: dict = {}
    for i, a in enumerate(starts):
        b = starts[i + 1] if i + 1 < len(starts) else text.find("\n\t(gr_", a)
        blk = text[a:b]
        mref = re.search(r'\(property "Reference" "([^"]*)"', blk)
        if mref is None or mref.group(1).startswith("MH"):
            continue
        xs: list = []
        ys: list = []
        pad = r"\(pad .*?\(at ([-\d.]+) ([-\d.]+)[^)]*\)\s*\(size ([-\d.]+) ([-\d.]+)\)"
        for m in re.finditer(pad, blk, re.S):
            x, y, w, h = map(float, m.groups())
            xs += [x - w / 2, x + w / 2]
            ys += [y - h / 2, y + h / 2]
        if mref.group(1) in OVERRIDE:
            out[mref.group(1)] = OVERRIDE[mref.group(1)]
        elif xs:
            out[mref.group(1)] = (
                max(xs) - min(xs) + 2 * MARGIN,
                max(ys) - min(ys) + 2 * MARGIN,
            )
    return out


class Face:
    def __init__(self, name: str):
        self.name = name
        self.nu = int(W / STEP)
        self.nv = int(H / STEP)
        self.occ = [[False] * self.nu for _ in range(self.nv)]
        self.items: list = []

    def free(self, u0: int, v0: int, du: int, dv: int) -> bool:
        if u0 < 0 or v0 < 0 or u0 + du > self.nu or v0 + dv > self.nv:
            return False
        return not any(
            self.occ[v][u] for v in range(v0, v0 + dv) for u in range(u0, u0 + du)
        )

    def put(self, ref: str, u: float, v: float, w: float, h: float) -> bool:
        u0, v0 = int(round(u / STEP)), int(round(v / STEP))
        du, dv = int(-(-w // STEP)), int(-(-h // STEP))
        if not self.free(u0, v0, du, dv):
            return False
        for vv in range(v0, v0 + dv):
            for uu in range(u0, u0 + du):
                self.occ[vv][uu] = True
        self.items.append((ref, round(u0 * STEP, 2), round(v0 * STEP, 2), w, h))
        return True

    def first_fit(self, ref: str, w: float, h: float, near=(0.0, 0.0)) -> bool:
        best = None
        for rot in (False, True):
            ww, hh = (h, w) if rot else (w, h)
            du, dv = int(-(-ww // STEP)), int(-(-hh // STEP))
            for v0 in range(int(EDGE / STEP), self.nv - dv, 2):
                for u0 in range(int(EDGE / STEP), self.nu - du, 2):
                    if self.free(u0, v0, du, dv):
                        d = abs(u0 * STEP - near[0]) + abs(v0 * STEP - near[1])
                        if best is None or d < best[0]:
                            best = (d, u0 * STEP, v0 * STEP, ww, hh)
        if best is None:
            return False
        return self.put(ref, best[1], best[2], best[3], best[4])


def build():
    """Run the plan; return (front face, back face, failed refs, original pad-extent sizes)."""
    parts = load()
    dims = dict(parts)
    front, back = Face("F"), Face("B")
    # Board-to-panel mounting holes (ASSUMED at the four corners, 3.2 mm square keep-out each).
    for face in (front, back):
        for cu in (EDGE, W - EDGE - 3.2):
            for cv in (EDGE, H - EDGE - 3.2):
                face.put("MOUNT", cu, cv, 3.2, 3.2)
    # SoM geometry first: its hole keep-outs on the front face come before any fixed part.
    som_w, som_h = OVERRIDE.get("U_SOM", (32.0, 43.0))
    parts.pop("U_SOM")
    som_u = W - som_w - EDGE
    failed: list = []
    default_holes = [(2.8, 2.8, 5.0), (32.0 - 2.8, 43.0 - 2.8, 5.0)]
    for hu, hv, hs in SOM_HOLES or default_holes:
        # overlapping keep-outs of the module's own holes and pegs are expected, not a failure
        front.put("SOMHOLE", som_u + hu - hs / 2, 7.0 + hv - hs / 2, hs, hs)
    # SoM on the back, pushed aft so the forward strip stays free.
    if not back.put("U_SOM", som_u, 7.0, som_w, som_h):
        failed.append("U_SOM")

    def fixed(face, ref, u, v, w, h):
        if not face.put(ref, u, v, w, h) and not face.first_fit(ref, w, h, near=(u, v)):
            failed.append(ref)

    # Panel-edge row (v = EDGE): the four sensor connectors on the front face.
    u = 6.0
    for ref in SENSORS:
        w, h = parts.pop(ref)
        fixed(front, ref, u, EDGE, w, h)
        u += w + 1.0
    # Forward edge column (u = EDGE): the two side-entry Ethernet connectors on the front,
    # rotated so the long side lies along v, then power and CAN FD on the front.
    v = 8.0
    conn_mid = {}
    for ref in ("J_ETH_IN", "J_ETH_OUT", "J_PWR", "J_CANFD"):
        w, h = parts.pop(ref)
        long_side, short_side = max(w, h), min(w, h)
        fixed(front, ref, EDGE, v, short_side, long_side)
        conn_mid[ref] = (EDGE + short_side, v + long_side / 2)
        v += long_side + 0.6
    # Ethernet magnetics on the back, each as near its own connector as it fits, so the
    # line-side pairs stay short (connector, TVS and choke are on the front above them).
    for ref, conn in (("T1", "J_ETH_IN"), ("T2", "J_ETH_OUT")):
        w, h = parts.pop(ref)
        if not back.first_fit(ref, w, h, near=conn_mid[conn]):
            failed.append(ref)
    # RS-485 pair on the back, as close to the forward edge as they fit.
    for ref in ("J_RS485_IN", "J_RS485_OUT"):
        w, h = parts.pop(ref)
        if not back.first_fit(ref, w, h, near=(0.0, 8.0)):
            failed.append(ref)
    placed_ok: list = []
    big_first = sorted(parts.items(), key=lambda kv: -kv[1][0] * kv[1][1])
    for ref, (w, h) in big_first:
        pref_back = ref in ("T1", "T2")
        faces = (back, front) if pref_back else (front, back)
        ok = False
        for f in faces:
            if f.first_fit(ref, w, h, near=(W / 2, H / 2)):
                ok = True
                break
        (placed_ok if ok else failed).append(ref)
    return front, back, failed, dims


def main() -> int:
    front, back, failed, _ = build()
    for f in (front, back):
        area = sum(w * h for _, _, _, w, h in f.items)
        print(f"face {f.name}: {len(f.items)} parts, {area:.0f} mm2 of {W * H:.0f} mm2 "
              f"({100 * area / (W * H):.0f}%)")
    print("unplaced:", failed or "none")
    for f in (front, back):
        for ref, u0, v0, w, h in sorted(f.items, key=lambda t: -t[3] * t[4])[:18]:
            print(f"  {f.name} {ref:12s} u {u0:5.1f} v {v0:5.1f} size {w:4.1f} x {h:4.1f}")
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
