#!/usr/bin/env python3
"""tile_drawings_letter.py -- cut the ANSI D (34 x 22 in) drawing sheets into
8.5 x 11 in Letter tiles at 1:1 scale (issue #347).

Each source sheet is trimmed to its drawn content, then cut on a grid of 10.5 x 8.0 in strides.
Every output page is exactly Letter landscape (11 x 8.5 in) and shows its stride plus 0.25 in of the
neighbouring tile on every side, so the overlap lies under the printer's unprintable margin and no
line is lost.  Tiles with no linework are dropped.  Print at 100 % ("Actual size", never "Fit").
Vector line work is kept: tiles share one copy of each source page.

Usage: tile_drawings_letter.py SRC.pdf OUT.pdf [--label NAME]
"""
import argparse
import math
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image
from pypdf import PdfReader, PdfWriter
from pypdf.generic import ArrayObject, DecodedStreamObject, DictionaryObject, NameObject
from pypdf.generic import RectangleObject

PT = 72.0
LW, LH = 11.0, 8.5           # Letter landscape, in
STRIDE_W, STRIDE_H = 10.5, 8.0
EDGE = 0.25                  # overlap each side, in
DPI = 36


MIN_RULE_IN = 3.0   # a straight ink run at least this long is a frame/border rule, not content


def strip_rules(ink):
    """Drop long horizontal and vertical rules (sheet frame, title-block frame) so that an
    otherwise empty tile is recognised as blank."""
    n = int(MIN_RULE_IN * DPI)
    out = ink.copy()
    for arr, view in ((ink, out), (ink.T, out.T)):
        for i in range(arr.shape[0]):
            row = arr[i]
            if row.sum() < n:
                continue
            d = np.diff(np.concatenate(([0], row.astype(np.int8), [0])))
            for a, b in zip(np.nonzero(d == 1)[0], np.nonzero(d == -1)[0]):
                if b - a >= n:
                    view[i, a:b] = False
    return out


def render(src, page_no, out_dir):
    stem = Path(out_dir) / f"p{page_no}"
    subprocess.run(["pdftoppm", "-r", str(DPI), "-gray", "-f", str(page_no), "-l", str(page_no),
                    str(src), str(stem)], check=True)
    f = next(Path(out_dir).glob(f"p{page_no}-*.pgm"))
    return np.asarray(Image.open(f))


def add_label(wr, t, text, x, y):
    """Append a small label stream to this tile only.  The tile's /Contents becomes
    [shared source stream, own label stream]; the source stream itself is never changed."""
    res = t["/Resources"].get_object()
    if "/Font" not in res:
        res[NameObject("/Font")] = DictionaryObject()
    fonts = res["/Font"].get_object()
    if "/FHelv" not in fonts:
        fonts[NameObject("/FHelv")] = DictionaryObject({
            NameObject("/Type"): NameObject("/Font"), NameObject("/Subtype"): NameObject("/Type1"),
            NameObject("/BaseFont"): NameObject("/Helvetica")})
    esc = text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
    w = len(text) * 3.2 + 4
    st = DecodedStreamObject()
    ops = (f"q 1 1 1 rg {x:.2f} {y - 2:.2f} {w:.2f} 9 re f 0 g BT /FHelv 6 Tf "
           f"{x + 2:.2f} {y:.2f} Td ({esc}) Tj ET Q\n")
    st.set_data(ops.encode())
    ref = wr._add_object(st)
    old = t.raw_get("/Contents")
    body = old.get_object()
    arr = ArrayObject(list(body)) if isinstance(body, ArrayObject) else ArrayObject([old])
    arr.append(ref)
    t[NameObject("/Contents")] = arr


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("out")
    ap.add_argument("--label", default=None)
    a = ap.parse_args()
    name = a.label or Path(a.src).stem
    rd = PdfReader(a.src)
    wr = PdfWriter()
    kept = dropped = 0
    with tempfile.TemporaryDirectory() as td:
        for pn, page in enumerate(rd.pages, 1):
            pw, ph = float(page.mediabox.width), float(page.mediabox.height)
            img = render(a.src, pn, td)
            ink = strip_rules(img < 250)
            ys, xs = np.nonzero(ink)
            if xs.size == 0:
                continue
            sx, sy = pw / img.shape[1], ph / img.shape[0]   # pt per pixel
            bx0, bx1 = xs.min() * sx / PT, (xs.max() + 1) * sx / PT
            by1, by0 = ph / PT - ys.min() * sy / PT, ph / PT - (ys.max() + 1) * sy / PT
            cols = math.ceil((bx1 - bx0) / STRIDE_W - 1e-6)
            rows = math.ceil((by1 - by0) / STRIDE_H - 1e-6)
            for r in range(rows):
                for c in range(cols):
                    x0 = bx0 + c * STRIDE_W - EDGE
                    ytop = by1 + EDGE - r * STRIDE_H
                    y0 = ytop - LH
                    # blank test on the stride area only
                    px0 = int(max(0, (x0 + EDGE) * PT / sx))
                    px1 = int(min(img.shape[1], (x0 + EDGE + STRIDE_W) * PT / sx) + 1)
                    py0 = int(max(0, (ph / PT - ytop + EDGE) * PT / sy))
                    py1 = int(min(img.shape[0], (ph / PT - ytop + EDGE + STRIDE_H) * PT / sy) + 1)
                    if not ink[py0:py1, px0:px1].any():
                        dropped += 1
                        continue
                    wr.add_page(page)
                    t = wr.pages[-1]
                    box = RectangleObject([x0 * PT, y0 * PT, (x0 + LW) * PT, (y0 + LH) * PT])
                    t.mediabox = box
                    t.cropbox = box
                    tag = (f"{name}  sheet {pn}  col {c + 1}/{cols}  row {r + 1}/{rows}  "
                           "sheet scale 1:1, print at 100%")
                    add_label(wr, t, tag,
                              (x0 + EDGE) * PT + 2, (y0 + LH - EDGE) * PT - 9)
                    kept += 1
    wr.add_metadata({"/Title": f"{name} -- Letter tiles, 1:1",
                     "/Keywords": "issue 347; Letter; tiled"})
    with open(a.out, "wb") as f:
        wr.write(f)
    print(f"{a.out}: {kept} tiles kept, {dropped} blank dropped")


if __name__ == "__main__":
    sys.exit(main())
