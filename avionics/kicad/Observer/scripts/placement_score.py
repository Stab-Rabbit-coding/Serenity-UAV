"""Score an Observer board's support-part placement AS PLACED (moves nothing).

    python3 placement_score.py BOARD.kicad_pcb

Uses the anchor table and tiers of placement_by_function.py and its metric: the copper
gap between the part's pad on its own net and the nearest anchor pad on the anchor net
(axis-aligned pad boxes), weighted beyond each tier's tolerance; test points (TP_*)
anchor to the nearest pad of their net on any non-TP part.  Prints the same
"WEIGHTED" figure, so a routed board can be checked without re-placing it.
placement_by_function.py itself re-places parts, and its GetCourtyard() call crashes
in the KiCad 9.0.2 SWIG bindings, so it cannot score a routed board.

Written by Claude Opus 5.5 (AI), 2026-12-27.  MIT license.
"""
import sys
from pathlib import Path

import pcbnew  # type: ignore[import-not-found]

sys.path.insert(0, str(Path(__file__).resolve().parent))
import placement_by_function as pbf  # noqa: E402

MM = 1_000_000


def box(p):
    b = p.GetBoundingBox()
    return (b.GetX() / MM, b.GetY() / MM, (b.GetX() + b.GetWidth()) / MM,
            (b.GetY() + b.GetHeight()) / MM)


def gap(a, b):
    gx = max(0.0, max(a[0], b[0]) - min(a[2], b[2]))
    gy = max(0.0, max(a[1], b[1]) - min(a[3], b[3]))
    return (gx * gx + gy * gy) ** 0.5


def main() -> None:
    board = pcbnew.LoadBoard(sys.argv[1])
    pads = {}
    for f in board.GetFootprints():
        pads[f.GetReference()] = [(p.GetNetname(), box(p)) for p in f.Pads()]
    anchors = dict(pbf.ANCHORS)
    for ref, pl in pads.items():
        if ref.startswith("TP_") and pl:
            anchors[ref] = ("*", pl[0][0], pl[0][0])
    report = []
    for ref, (aref, anet, onet) in anchors.items():
        own = [b for n, b in pads.get(ref, []) if n == onet]
        if aref == "*":
            anc = [b for k, pl in pads.items() if not k.startswith(("TP_", "MH"))
                   for n, b in pl if n == anet]
        else:
            anc = [b for n, b in pads.get(aref, []) if n == anet]
        d = min((gap(o, a) for o in own for a in anc), default=None)
        report.append((ref, aref, d, ""))
    for ref, a, d, _ in sorted(report, key=lambda r: -(r[2] or 99)):
        t, w = pbf.tol(ref)
        over = w * (30.0 if d is None else max(0.0, d - t))
        if over > 0:
            print(f"{ref:14s} -> {a:12s} {'none' if d is None else f'{d:6.2f} mm'} tol {t} w {w} "
                  f"adds {over:.2f}")
    print(f"WEIGHTED {pbf.excess(report):.2f}")


if __name__ == "__main__":
    main()
