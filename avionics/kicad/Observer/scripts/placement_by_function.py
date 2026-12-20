"""Re-place support parts of the Observer TRIAL board next to the pins they serve.

Run inside the KiCad Python (pcbnew):
    kicad-python3 placement_by_function.py IN.kicad_pcb OUT.kicad_pcb

Each support part (decoupling, feedback, pull-up, crystal, TVS, choke, laser gate)
names its anchor part and anchor net below. The script takes the anchor pad on that
net, then searches outward for the nearest legal spot on the anchor's board face and
the rotation that puts the part's own pad on that net closest to the anchor pad.
Never run it on the real Observer.kicad_pcb.
"""
import sys
from typing import Any

import pcbnew  # type: ignore[import-not-found]

MM = 1_000_000
EDGE = 0.4          # mm, courtyard to board edge
PAD_MARGIN = 0.25   # mm, used when a footprint has no courtyard
HOLE_KEEP = 3.2     # mm square keep-out around NPTH holes
STEP = 0.1          # mm search grid
MAX_R = 30.0        # mm search radius
PASSES = 1          # re-ordering passes after the first

# part -> (anchor part, anchor net, own net that touches the anchor pin)
ANCHORS = {
    "Q1": ("J_LASER", "LASER_CATHODE", "LASER_CATHODE"),
    "R1": ("Q1", "LASER_GATE", "LASER_GATE"),
    "R2": ("Q1", "LASER_GATE", "LASER_GATE"),
    "D5": ("J_CANFD", "CANFD_H", "CANFD_H"),
    "CMC5": ("D5", "CANFD_H", "CANFD_H"),
    "C_VISO": ("U4", "CANFD_VISO", "CANFD_VISO"),
    "C_ISO": ("R_SHIELD", "PGND", "PGND"),
    "T1_D1": ("J_ETH_IN", "ETH_IN_TXP", "ETH_IN_TXP"),
    "T1_D2": ("J_ETH_IN", "ETH_IN_RXP", "ETH_IN_RXP"),
    "T1_CMC1": ("T1_D1", "ETH_IN_TXP", "ETH_IN_TXP"),
    "T1_CMC2": ("T1_D2", "ETH_IN_RXP", "ETH_IN_RXP"),
    "T2_D1": ("J_ETH_OUT", "ETH_OUT_TXP", "ETH_OUT_TXP"),
    "T2_D2": ("J_ETH_OUT", "ETH_OUT_RXP", "ETH_OUT_RXP"),
    "T1_D1N": ("J_ETH_IN", "ETH_IN_TXN", "ETH_IN_TXN"),
    "T1_D2N": ("J_ETH_IN", "ETH_IN_RXN", "ETH_IN_RXN"),
    "T2_D1N": ("J_ETH_OUT", "ETH_OUT_TXN", "ETH_OUT_TXN"),
    "T2_D2N": ("J_ETH_OUT", "ETH_OUT_RXN", "ETH_OUT_RXN"),
    "T2_CMC1": ("T2_D1", "ETH_OUT_TXP", "ETH_OUT_TXP"),
    "T2_CMC2": ("T2_D2", "ETH_OUT_RXP", "ETH_OUT_RXP"),
    "R_SHIELD": ("J_ETH_IN", "PGND_SHIELD", "PGND_SHIELD"),
    "J_CHASSIS_R": ("R_SHIELD", "PGND", "PGND"),
    "R_FLT485": ("U6", "RS485_FLT_N", "RS485_FLT_N"),
    "U_REG_3V3_L": ("U_REG_3V3", "U_REG_3V3_SW", "U_REG_3V3_SW"),
    "U_REG_1V2_L": ("U_REG_1V2", "U_REG_1V2_SW", "U_REG_1V2_SW"),
    "U_REG_3V3_CI": ("U_REG_3V3", "+5V", "+5V"),
    "U_REG_1V2_CI": ("U_REG_1V2", "+5V", "+5V"),
    "U_REG_3V3_CO": ("U_REG_3V3_L", "+3V3", "+3V3"),
    "U_REG_1V2_CO": ("U_REG_1V2_L", "+1V2", "+1V2"),
    "R_FB3T": ("U_REG_3V3", "U_REG_3V3_FB", "U_REG_3V3_FB"),
    "R_FB3B": ("U_REG_3V3", "U_REG_3V3_FB", "U_REG_3V3_FB"),
    "R_FB1T": ("U_REG_1V2", "U_REG_1V2_FB", "U_REG_1V2_FB"),
    "R_FB1B": ("U_REG_1V2", "U_REG_1V2_FB", "U_REG_1V2_FB"),
    "R_PG3": ("U_REG_3V3", "+3V3_PG", "+3V3_PG"),
    "R_PG1": ("U_REG_1V2", "+1V2_PG", "+1V2_PG"),
    "C_2V5I": ("U_REG_2V5", "+3V3", "+3V3"),
    "C_2V5O": ("U_REG_2V5", "+2V5", "+2V5"),
    "C_ADM1": ("U6", "+3V3", "+3V3"),
    "C_ADM2": ("U6", "ISO_3V3_485", "ISO_3V3_485"),
    "C_VCORE": ("U3", "MCU_VCORE", "MCU_VCORE"),
    "R_NRST": ("U3", "MCU_NRST", "MCU_NRST"),
    "R_PORZ": ("U_SOM", "SOC_PORZ", "SOC_PORZ"),
    "R_ISET": ("U2", "KSZ_ISET", "KSZ_ISET"),
    "R_REXT": ("U2", "KSZ_SREXT", "KSZ_SREXT"),
    "Y1": ("U2", "KSZ_XI", "KSZ_XI"),
    "R_485TERM": ("J_RS485_IN", "RS485_A", "RS485_A"),
    "SJ_485": ("R_485TERM", "TERM485_MID", "TERM485_MID"),
}


# Distance tolerance (mm, pad to pin) and weight by how much the part's job suffers with distance.
# A: switching/isolated-converter loops and core tank caps; B: LDO caps, crystal;
# C: feedback/bias nodes and connector protection; D: static pull-ups and DC parts.
# Sources: TLV62569 SLVSDV3 sec 10.1 p13 (caps + inductor as close as possible);
# ISOW1044 p36 and ISOW1412 (10 nF bypass < 1 mm); MSPM0G3519-Q1 p100 (VCORE tank close);
# TLV757P p21 (in/out caps close); PRTR5V0U2X p6 and ESD2CAN p13 (as close to connector);
# crystal load caps within 90 mil = 2.3 mm (Intel 82575 guide, general reference only).
# Tier C/D numbers are engineering judgment where no datasheet gives a figure.
TIER = {"A": (1.0, 4.0), "B": (2.0, 3.0), "C": (3.0, 2.0), "D": (5.0, 1.0)}
TIER_OF = {
    "C_VISO": "A", "C_ADM1": "A", "C_ADM2": "A", "C_VCORE": "A",
    "U_REG_3V3_CI": "A", "U_REG_1V2_CI": "A", "U_REG_3V3_L": "A", "U_REG_1V2_L": "A",
    "U_REG_3V3_CO": "A", "U_REG_1V2_CO": "A",
    "C_2V5I": "B", "C_2V5O": "B", "Y1": "B",
    "R_FB3T": "C", "R_FB3B": "C", "R_FB1T": "C", "R_FB1B": "C", "R_ISET": "C", "R_REXT": "C",
    "D5": "C", "CMC5": "C", "T1_D1": "C", "T1_D2": "C", "T2_D1": "C", "T2_D2": "C",
    "T1_D1N": "C", "T1_D2N": "C", "T2_D1N": "C", "T2_D2N": "C",
    "T1_CMC1": "C", "T1_CMC2": "C", "T2_CMC1": "C", "T2_CMC2": "C",
}


def tol(ref: str) -> tuple[float, float]:
    """(target mm, weight); parts not listed are tier D."""
    return TIER[TIER_OF.get(ref, "D")]


class Rect:
    def __init__(self, x0: float, y0: float, x1: float, y1: float) -> None:
        self.x0, self.y0, self.x1, self.y1 = x0, y0, x1, y1

    def hit(self, o: "Rect", pad: float = 0.0) -> bool:
        return not (self.x1 + pad <= o.x0 or o.x1 + pad <= self.x0 or
                    self.y1 + pad <= o.y0 or o.y1 + pad <= self.y0)


def rect_of(fp: Any) -> Rect:
    fp.BuildCourtyardCaches()
    layer = fp.GetLayer()
    cy = fp.GetCourtyard(layer)
    if cy.OutlineCount() > 0:
        bb = cy.BBox()
        return Rect(bb.GetX() / MM, bb.GetY() / MM,
                    (bb.GetX() + bb.GetWidth()) / MM, (bb.GetY() + bb.GetHeight()) / MM)
    xs, ys = [], []
    for p in fp.Pads():
        b = p.GetBoundingBox()
        xs += [b.GetX() / MM, (b.GetX() + b.GetWidth()) / MM]
        ys += [b.GetY() / MM, (b.GetY() + b.GetHeight()) / MM]
    return Rect(min(xs) - PAD_MARGIN, min(ys) - PAD_MARGIN,
                max(xs) + PAD_MARGIN, max(ys) + PAD_MARGIN)


def pad_on_net(fp: Any, net: str) -> list[Any]:
    return [p for p in fp.Pads() if p.GetNetname() == net]


def excess(report: list[Any]) -> float:
    """Weighted distance beyond each part's tolerance; an unplaced part counts as 30 mm."""
    total = 0.0
    for ref, _, d, _ in report:
        target, weight = tol(ref)
        total += weight * (30.0 if d is None else max(0.0, d - target))
    return total


def main() -> None:
    src, dst = sys.argv[1], sys.argv[2]
    # test points (TP_*) sit on the back, next to the nearest pad of their net on any part
    for f in pcbnew.LoadBoard(src).GetFootprints():
        if f.GetReference().startswith("TP_"):
            net = next(iter(f.Pads())).GetNetname()
            ANCHORS[f.GetReference()] = ("*", net, net)
    # most distance-sensitive parts pick first
    order = sorted(ANCHORS, key=lambda r: -tol(r)[1])
    best = place(src, order)
    # second pass: the parts that landed farthest get first pick of the free space
    # then worst-first passes: the parts that landed farthest get first pick of the space
    for _ in range(PASSES):
        over = {ref: tol(ref)[1] * (30.0 if d is None else max(0.0, d - tol(ref)[0]))
                for ref, _, d, _ in best[1]}
        again = place(src, sorted(ANCHORS, key=lambda r: (-over[r], -tol(r)[1])))
        if excess(again[1]) < excess(best[1]):
            best = again
    board, report = best
    pcbnew.SaveBoard(dst, board)
    for ref, a, d, note in report:
        t, w = tol(ref)
        print(f"{ref:14s} -> {a:12s} {'' if d is None else f'{d:5.2f} mm'} {note} tol {t} w {w}")
    print(f"WEIGHTED {excess(report):.2f}")


def place(src: str, order: list[str]) -> tuple[Any, list[Any]]:
    board = pcbnew.LoadBoard(src)
    fps = {f.GetReference(): f for f in board.GetFootprints()}
    ob = board.GetBoardEdgesBoundingBox()
    ox0, oy0 = ob.GetX() / MM + EDGE, ob.GetY() / MM + EDGE
    ox1 = (ob.GetX() + ob.GetWidth()) / MM - EDGE
    oy1 = (ob.GetY() + ob.GetHeight()) / MM - EDGE

    holes = []
    for f in fps.values():
        for p in f.Pads():
            if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
                c = p.GetPosition()
                h = HOLE_KEEP / 2
                holes.append(Rect(c.x / MM - h, c.y / MM - h, c.x / MM + h, c.y / MM + h))

    fixed = {r: f for r, f in fps.items() if r not in ANCHORS and not r.startswith("MH")}
    placed: dict[str, Rect] = {r: rect_of(f) for r, f in fixed.items()}
    report = []
    n = int(MAX_R / STEP)
    CANDS = sorted(((dx * STEP, dy * STEP) for dx in range(-n, n + 1) for dy in range(-n, n + 1)),
                   key=lambda t: t[0] ** 2 + t[1] ** 2)

    for ref in order:
        anchor_ref, anchor_net, own_net = ANCHORS[ref]
        fp = fps[ref]
        if anchor_ref == "*":
            anchor = None
            pads = [p for k, f in fps.items() if not k.startswith(("TP_", "MH"))
                    for p in pad_on_net(f, anchor_net)]
            # many-pad nets (GND): try a handful spread round the board, not every pad
            pads = pads[:: max(1, len(pads) // 6)][:6]
        else:
            anchor = fps[anchor_ref]
            pads = pad_on_net(anchor, anchor_net)
        if not pads or not pad_on_net(fp, own_net):
            report.append((ref, anchor_ref, None, "no pad on net"))
            placed[ref] = rect_of(fp)
            continue
        placed.pop(ref, None)

        def search(want_back: bool) -> Any:
            res = [search_pad(want_back, ap) for ap in pads]
            res = [r for r in res if r]
            return min(res, key=lambda r: r[0]) if res else None

        def search_pad(want_back: bool, ap: Any) -> Any:
            ax, ay = ap.GetPosition().x / MM, ap.GetPosition().y / MM
            abb = ap.GetBoundingBox()
            aw, ah = abb.GetWidth() / MM, abb.GetHeight() / MM
            if fp.IsFlipped() != want_back:
                fp.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
            cur = fp.GetPosition()
            offs = {}
            for rot in (0, 90, 180, 270):
                fp.SetOrientationDegrees(rot)
                fp.SetPosition(cur)
                r = rect_of(fp)
                op = pad_on_net(fp, own_net)[0]
                own = op.GetPosition()
                obb = op.GetBoundingBox()
                offs[rot] = (r, (r.x0 + r.x1) / 2 - cur.x / MM, (r.y0 + r.y1) / 2 - cur.y / MM,
                             own.x / MM - cur.x / MM, own.y / MM - cur.y / MM,
                             obb.GetWidth() / MM, obb.GetHeight() / MM)
            blockers = [r for k, r in placed.items() if fps[k].IsFlipped() == want_back]
            for dx, dy in CANDS:
                cx, cy2 = ax + dx, ay + dy
                best = None
                for rot, (r, ox, oy, px, py, pw, ph) in offs.items():
                    w, h = r.x1 - r.x0, r.y1 - r.y0
                    nr = Rect(cx - w / 2, cy2 - h / 2, cx + w / 2, cy2 + h / 2)
                    if nr.x0 < ox0 or nr.y0 < oy0 or nr.x1 > ox1 or nr.y1 > oy1:
                        continue
                    if any(nr.hit(b, 0.05) for b in blockers) or any(nr.hit(h_) for h_ in holes):
                        continue
                    # copper gap between the two pads (axis-aligned boxes), squared
                    gx = max(0.0, abs(cx - ox + px - ax) - (pw + aw) / 2)
                    gy = max(0.0, abs(cy2 - oy + py - ay) - (ph + ah) / 2)
                    d = gx ** 2 + gy ** 2
                    if best is None or d < best[0]:
                        best = (d, rot, cx - ox, cy2 - oy, nr)
                if best:
                    return best
            return None

        want_back = True if anchor is None else anchor.IsFlipped()
        done = search(want_back)
        if (ref.startswith(("R", "C_", "U_REG_", "Y")) and not ref.endswith("_L")
                and (done is None or done[0] ** 0.5 > 4.0)):
            alt = search(not want_back)
            if alt and (done is None or alt[0] ** 0.5 < 0.6 * done[0] ** 0.5):
                done, want_back = alt, not want_back
            else:
                done = search(want_back)
        if not done:
            report.append((ref, anchor_ref, None, "no legal spot"))
            placed[ref] = rect_of(fp)
            continue
        d, rot, px, py, nr = done
        fp.SetOrientationDegrees(rot)
        fp.SetPosition(pcbnew.VECTOR2I(int(px * MM), int(py * MM)))
        placed[ref] = nr
        report.append((ref, anchor_ref, d ** 0.5, "back" if want_back else "front"))

    return board, report


if __name__ == "__main__":
    main()
