"""move_fp.py BOARD DX DY REF [REF ...] -- move footprints and rip the copper they strand.

Rev U4d (2026-12-28, owner decision): U3 (VQFN-48 MCU) moves 0.6 mm north so its
south pad row clears U_SOM pad C33 (CAM_SDA, B.Cu) and a via fits beside it.

What it does:
  * shifts each named footprint by (DX, DY) mm;
  * rips every track and via of the signal nets on those footprints, whole, so
    no dangling stubs are left (the routers rebuild them);
  * spot-rips power/GND copper inside the old and new courtyard boxes only;
  * refills the zones.

Written by Claude Opus 5.5 (AI), 2026-12-28, for the cargo Observer Rev U4
routing, at the owner's direction (GitHub Stab-Rabbit-coding).  MIT license.
"""
import sys

import pcbnew

POWER = ('GND', '+1V2', '+2V5', '+3V3', '+5V')


def main(argv: list) -> None:
    board, dx, dy, refs = argv[1], float(argv[2]), float(argv[3]), argv[4:]
    b = pcbnew.LoadBoard(board)
    F, mm = pcbnew.FromMM, pcbnew.ToMM
    boxes, nets = [], set()
    for r in refs:
        fp = b.FindFootprintByReference(r)
        bb = fp.GetBoundingBox(False)
        old = (mm(bb.GetLeft()) - 0.3, mm(bb.GetTop()) - 0.3, mm(bb.GetRight()) + 0.3, mm(bb.GetBottom()) + 0.3)
        boxes += [old, (old[0] + dx, old[1] + dy, old[2] + dx, old[3] + dy)]
        p = fp.GetPosition()
        fp.SetPosition(pcbnew.VECTOR2I(p.x + F(dx), p.y + F(dy)))
        nets |= {pd.GetNetname() for pd in fp.Pads()}
    sig = {n for n in nets if n and n not in POWER}

    def inside(x: float, y: float) -> bool:
        return any(bx[0] <= x <= bx[2] and bx[1] <= y <= bx[3] for bx in boxes)

    dead = []
    for t in list(b.GetTracks()):
        n = t.GetNetname()
        pts = [t.GetPosition()] if t.Type() == pcbnew.PCB_VIA_T else [t.GetStart(), t.GetEnd()]
        if n in sig or (n in POWER and any(inside(mm(q.x), mm(q.y)) for q in pts)):
            dead.append(t)
    for t in dead:
        b.Remove(t)
    print('removed', len(dead), 'items; ripped signal nets:', ' '.join(sorted(sig)))
    pcbnew.ZONE_FILLER(b).Fill(b.Zones())
    pcbnew.SaveBoard(board, b)


if __name__ == '__main__':
    main(sys.argv)
