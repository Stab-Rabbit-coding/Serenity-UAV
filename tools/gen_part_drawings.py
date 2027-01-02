#!/usr/bin/env python3
"""gen_part_drawings.py -- dimensioned 2D drawings of every printed STL (issue #334).

Builds drawing SUAV-PRT-001, one multi-sheet ANSI D (34 x 22 in) PDF:

  * Every printed part in PRINTED (one row per STL file) gets at least three orthographic
    views -- FRONT (looking +Y), RIGHT SIDE (looking -X) and TOP (looking -Z), third-angle --
    plus a high isometric.  Each orthographic view carries its overall horizontal and vertical
    dimension, inches [mm].
  * A part whose largest extent is 4.0 in (101.6 mm) or more, or whose mesh has more than
    20,000 faces, gets the full set instead: all six principal views plus a high and a low
    isometric, on a sheet of its own, so faces hidden in three views are shown for print layout.
  * Small parts share sheets, each in its own bordered cell with its own scale.

Views are in each STL file's own axes.  For files in the aircraft frame R2 (most parts), FRONT
looks aft at the part, RIGHT SIDE is seen from port and TOP from above; *_print.stl files and
part-local files are in their own print or design axes, as noted in each cell.  Dimensions are
measured on the full mesh; hull sections are decimated for the render only (see
tools/gen_ga_drawings.py).

Outputs (docs/drawings/parts/):
  SUAV-PRT-001.pdf             all sheets
  SUAV-PRT-001_index.json      part -> sheet, scale, views, quantity, overall extents
  SUAV-PRT-001_index.md        the same index as a table, for the print shop

Run:
    /usr/bin/python3 tools/gen_part_drawings.py
    /usr/bin/python3 tools/gen_part_drawings.py --only twin_pack --dpi 120 --out /tmp/prt

Dependencies: as tools/gen_ga_drawings.py (numpy, trimesh, matplotlib, Pillow, Blender 4.0+).

Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP (Stab-Rabbit-coding)
AI note: Written by Claude (Anthropic, Claude Opus 5.5) under the author's direction, 2026-12-19
         (issue #334: "2d dimensioned drawings of each stl that needs printed ... each need at
         least 3 views, and an isometric").
License: CERN-OHL-W 2.0 -- see LICENSES/CERN-OHL-W 2.0 (SPDX-License-Identifier: CERN-OHL-W-2.0)
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

import gen_ga_drawings as ga  # noqa: E402  # pylint: disable=wrong-import-position

ROOT = ga.ROOT
STLS = ga.STLS
OUT_DEFAULT = ROOT / "docs" / "drawings" / "parts"
DRAWING_NO = "SUAV-PRT-001"
MM = ga.MM_PER_IN
PART_SCALES = (4.0, 2.0, 1.0) + ga.SCALES
LARGE_MM = 101.6            # 4.0 in: at or above this, the part gets the full view set
COMPLEX_FACES = 20_000
MATERIAL = "FDM PA12-CF (20 % CARBON FIBER), OD-27"
AXES_TITLE = "AXES: AS NOTED IN EACH CELL (FRAME R2, PRINT OR PART-LOCAL)"

#: Every printed STL, one row per file: (BOM ref, path under airframe/stls, qty of this file).
#: Source: the active "Printed Part" rows of current-specification/bom_revU.csv and the files
#: tools/auw_ledger.py prices for them (PRINTED, nacelle roll-up).  NOT_DRAWN lists the active
#: rows with no published STL.
PRINTED: tuple[tuple[str, str, int], ...] = (
    ("PRINT-HEAD-CARGO-ONEPIECE", "fuselage/head_cargo_shell24_2mm_recut.stl.tar.gz", 1),
    ("PRINT-CARGO-BELLY-PANEL", "fuselage/cargo/cargo_belly_panel.stl", 1),
    ("PRINT-MIDDLE-REAR-ONEPIECE", "fuselage/middle_rear_shell24_2mm_merged.stl.tar.gz", 1),
    ("PRINT-CARGO-MIDDLE-COLLAR", "fuselage/cargo_middle_splice_collar.stl", 1),
    ("PRINT-WINGS-S1223", "wings/wing_port_s1223_revo.stl", 1),
    ("PRINT-WINGS-S1223", "wings/wing_stbd_s1223_revo.stl", 1),
    ("PRINT-WING-TIP-FAIRING", "wings/wing_tip_fairing_port.stl", 1),
    ("PRINT-WING-TIP-FAIRING", "wings/wing_tip_fairing_stbd.stl", 1),
    ("PRINT-WING-ROOT-FLANGE", "fuselage/wing_root_flange_port.stl", 1),
    ("PRINT-WING-ROOT-FLANGE", "fuselage/wing_root_flange_stbd.stl", 1),
    ("PRINT-NAC64-POD", "nacelles/nacelle_port_64mm.stl", 1),
    ("PRINT-NAC64-POD", "nacelles/nacelle_stbd_64mm.stl", 1),
    ("PRINT-NAC64-CARTRIDGE", "nacelles/edf_motor_mount_64mm_stage2_port.stl", 1),
    ("PRINT-NAC64-CARTRIDGE", "nacelles/edf_motor_mount_64mm_stage2_stbd.stl", 1),
    ("PRINT-NAC64-TRUNNION", "nacelles/nacelle_trunnion_64mm_port.stl", 1),
    ("PRINT-NAC64-TRUNNION", "nacelles/nacelle_trunnion_64mm_stbd.stl", 1),
    ("PRINT-NAC64-TRUN-RETAINER", "nacelles/nacelle_trunnion_retainer_64mm_port.stl", 1),
    ("PRINT-NAC64-TRUN-RETAINER", "nacelles/nacelle_trunnion_retainer_64mm_stbd.stl", 1),
    ("PRINT-NAC64-ESC-COVER", "nacelles/esc/nacelle_esc_cover_64mm_port_a_logic.stl", 1),
    ("PRINT-NAC64-ESC-COVER", "nacelles/esc/nacelle_esc_cover_64mm_port_a_power.stl", 1),
    ("PRINT-NAC64-ESC-COVER", "nacelles/esc/nacelle_esc_cover_64mm_port_b_logic.stl", 1),
    ("PRINT-NAC64-ESC-COVER", "nacelles/esc/nacelle_esc_cover_64mm_port_b_power.stl", 1),
    ("PRINT-NAC64-ESC-COVER", "nacelles/esc/nacelle_esc_cover_64mm_stbd_a_logic.stl", 1),
    ("PRINT-NAC64-ESC-COVER", "nacelles/esc/nacelle_esc_cover_64mm_stbd_a_power.stl", 1),
    ("PRINT-NAC64-ESC-COVER", "nacelles/esc/nacelle_esc_cover_64mm_stbd_b_logic.stl", 1),
    ("PRINT-NAC64-ESC-COVER", "nacelles/esc/nacelle_esc_cover_64mm_stbd_b_power.stl", 1),
    ("PRINT-NOZ64-THROAT", "nacelles/nozzles/nacelle_nozzle_throat_64mm_port_print.stl", 1),
    ("PRINT-NOZ64-THROAT", "nacelles/nozzles/nacelle_nozzle_throat_64mm_stbd_print.stl", 1),
    ("PRINT-NOZ64-RING", "nacelles/nozzles/nacelle_nozzle_ring_64mm_port_print.stl", 1),
    ("PRINT-NOZ64-RING", "nacelles/nozzles/nacelle_nozzle_ring_64mm_stbd_print.stl", 1),
    ("PRINT-NOZ64-FLAP", "nacelles/nozzles/nacelle_nozzle_flap_64mm_print.stl", 8),
    ("PRINT-NOZ64-FLAP-SEAL", "nacelles/nozzles/nacelle_nozzle_flap_seal_64mm_print.stl", 8),
    ("PRINT-NOZ64-BELLCRANK", "nacelles/servo/nacelle_nozzle_servo_bellcrank_64mm_port.stl", 1),
    ("PRINT-NOZ64-BELLCRANK", "nacelles/servo/nacelle_nozzle_servo_bellcrank_64mm_stbd.stl", 1),
    ("PRINT-NOZ64-SERVO-COVER", "nacelles/servo/nacelle_nozzle_servo_cover_64mm_port.stl", 1),
    ("PRINT-NOZ64-SERVO-COVER", "nacelles/servo/nacelle_nozzle_servo_cover_64mm_stbd.stl", 1),
    ("PRINT-NAC64-DISC-COVER", "nacelles/nacelle_disc_cover_64mm_port.stl", 1),
    ("PRINT-NAC64-DISC-COVER", "nacelles/nacelle_disc_cover_64mm_stbd.stl", 1),
    ("PRINT-LG-BAY-PLATE", "fuselage/landing-gear/lg_r6_3_0in_bay_fore-port.stl", 1),
    ("PRINT-LG-BAY-PLATE", "fuselage/landing-gear/lg_r6_3_0in_bay_fore-stbd.stl", 1),
    ("PRINT-LG-BAY-PLATE", "fuselage/landing-gear/lg_r6_3_0in_bay_aft-port.stl", 1),
    ("PRINT-LG-BAY-PLATE", "fuselage/landing-gear/lg_r6_3_0in_bay_aft-stbd.stl", 1),
    ("PRINT-LG-LEG-FRAME-3.0IN", "fuselage/landing-gear/lg_r6_3_0in_leg_frame.stl", 4),
    ("PRINT-LG-FOOT", "fuselage/landing-gear/lg_r6_common_foot.stl", 4),
    ("PRINT-TWIN-PACK-TRAY", "fuselage/head/twin_pack_tray.stl", 1),
    ("PRINT-TWIN-PACK-SLED", "fuselage/head/twin_pack_sled.stl", 2),
    ("PRINT-TWIN-PACK-GATE", "fuselage/head/twin_pack_gate.stl", 1),
    ("PRINT-BAY-A-DRAWER", "fuselage/head/bay_a_cn1_drawer.stl", 1),
    ("PRINT-BAY-A-CARRIER", "fuselage/head/bay_a_cn1_carrier.stl", 1),
    ("PRINT-BAY-A-SHELF", "fuselage/head/bay_a_fc1_shelf.stl", 1),
    ("PRINT-BAY-A-HATCH-COVER", "fuselage/head/bay_a_hatch_cover.stl", 1),
    ("PRINT-BAY-A-HATCH-FLANGE", "fuselage/head/bay_a_hatch_flange.stl", 1),
    ("PRINT-TILT-BRACKET", "fuselage/cargo/tilt_actuator_bracket_port.stl", 1),
    ("PRINT-TILT-BRACKET", "fuselage/cargo/tilt_actuator_bracket_stbd.stl", 1),
    ("PRINT-TILT-WORM", "fuselage/cargo/tilt_actuator_worm.stl", 2),
    ("PRINT-TILT-WHEEL", "fuselage/cargo/tilt_actuator_wheel.stl", 2),
    ("PRINT-TILT-BRAKE-GUIDE", "fuselage/cargo/tilt_brake_guide.stl", 1),
    ("PRINT-TILT-BRAKE-GUIDE", "fuselage/cargo/tilt_brake_guide_stbd.stl", 1),
    ("PRINT-CHIN-SHELF", "fuselage/cargo/chin_node_shelf.stl", 1),
    ("PRINT-CHIN-TAIL-BAR", "fuselage/cargo/chin_node_tail_bar.stl", 1),
    ("PRINT-CHIN-TOE", "fuselage/cargo/chin_node_toe.stl", 2),
    ("PRINT-STERN-NODE-CARRIER", "fuselage/cargo/stern_node_carrier.stl", 1),
    ("PRINT-GPS-LID", "fuselage/cargo/cargo_gps_lid.stl", 2),
    ("PRINT-GPS-RETENTION", "fuselage/cargo/cargo_gps_retention_ring.stl", 1),
    ("PRINT-FPV-BEZEL", "fuselage/cargo/cargo_fpv_bezel.stl", 1),
    ("PRINT-DORSAL-ANTENNA-FIN", "fuselage/dorsal_antenna_fin.stl", 1),
    ("PRINT-VOID-FORMER-CARGO", "fuselage/cargo/void_former_cargo_harness_trunk_port.stl", 1),
    ("PRINT-VOID-FORMER-CARGO", "fuselage/cargo/void_former_cargo_harness_trunk_stbd.stl", 1),
    ("PRINT-VOID-FORMER-CARGO", "fuselage/cargo/void_former_cargo_node_bay.stl", 1),
)

#: BOM rows still listed but retired by the 2026-11-16 design shift (plan 2026-11-15-002 KD5 and
#: R12, TEDF-10): the cargo doors are fused into the skin and one belly service panel on captive
#: quarter-turn fasteners replaces every door, hinge, servo and latch item.  Not drawn.
RETIRED: tuple[tuple[str, str], ...] = tuple(
    (ref, "retired 2026-11-16 (KD5/R12, TEDF-10): doors fused into the skin, belly service panel")
    for ref in ("PRINT-CARGO-DOOR-PORT", "PRINT-CARGO-DOOR-STBD", "(hinge retention, ledger row)",
                "PRINT-CARGO-DOOR-SERVO-BKT", "PRINT-CARGO-RELEASE-BKT",
                "PRINT-GW-DOOR-TRAY", "PRINT-DOOR-LATCH-BRACKET",
                "PRINT-DOOR-LATCH-CRANK", "PRINT-DOOR-HORN"))

#: Active BOM printed rows with no published STL, so no drawing yet.
NOT_DRAWN: tuple[tuple[str, str], ...] = (
    ("PRINT-STERN-NODE-RAILS", "cut into the aft hull at S47, not a separate print"),
    ("PRINT-NECK-INTAKE-FRAME", "only a deferred aft-EDF STL exists (deferred/aft-edf); "
                                "BOM Qty 1 to be reviewed"),
)

#: Principal views in the STL's own axes (third-angle, FRONT principal).
VIEWS = {
    "FRONT": {"dir": (0, 1, 0), "up": (0, 0, 1)},
    "RIGHT SIDE": {"dir": (-1, 0, 0), "up": (0, 0, 1)},
    "TOP": {"dir": (0, 0, -1), "up": (0, 1, 0)},
    "LEFT SIDE": {"dir": (1, 0, 0), "up": (0, 0, 1)},
    "REAR": {"dir": (0, -1, 0), "up": (0, 0, 1)},
    "BOTTOM": {"dir": (0, 0, 1), "up": (0, -1, 0)},
}
ISO = {k: v for k, v in ga.iso_views().items() if k in ("ISO HIGH PORT BOW", "ISO LOW PORT BOW")}

#: Grids of view names, top row first; None is an empty cell.
GRID_STD = (("TOP", "ISO HIGH PORT BOW"), ("FRONT", "RIGHT SIDE"))
GRID_FULL = ((None, "TOP", "ISO HIGH PORT BOW", "ISO LOW PORT BOW"),
             ("LEFT SIDE", "FRONT", "RIGHT SIDE", "REAR"),
             (None, "BOTTOM", None, None))
GAP = 0.75                      # paper inches between views (room for a dimension)
CELL_PAD = 0.35                 # paper inches inside each cell border
LABEL_H = 0.75                  # paper inches for the part label under the views
USABLE = (ga.BORDER + 0.2, ga.BORDER + ga.TITLE_H + 0.3,
          ga.SHEET_W - ga.BORDER - 0.2, ga.SHEET_H - ga.BORDER - 0.2)
SMALL_CELL_MAX = (15.9, 8.4)    # so at least four small parts share a sheet


def scale_label(s: float) -> str:
    """'2:1' or '1:4'."""
    return f"{round(s)}:1" if s >= 1 else f"1:{round(1 / s)}"


def frame_note(rel: str, header: bytes) -> str:
    """Which axes the file is drawn in."""
    if b"AIRCRAFT-FRAME R2" in header:
        return "AXES: AIRCRAFT FRAME R2 (INSTALLED POSITION)"
    if rel.endswith("_print.stl"):
        return "AXES: PRINT ORIENTATION (FILE AXES)"
    return "AXES: FILE AXES (PART-LOCAL)"


def view_spec(name: str) -> dict:
    """VIEWS or ISO entry."""
    return VIEWS[name] if name in VIEWS else ISO[name]


def grid_sizes(grid, ext: dict[str, tuple[float, float]], s: float):
    """Column widths and row heights in paper inches for a grid of views at scale s."""
    ncol = max(len(r) for r in grid)
    widths = [0.0] * ncol
    heights = [0.0] * len(grid)
    for r, row in enumerate(grid):
        for c, name in enumerate(row):
            if name:
                w, h = ext[name]
                widths[c] = max(widths[c], w / MM * s)
                heights[r] = max(heights[r], h / MM * s)
    return widths, heights


def cell_size(grid, ext, s) -> tuple[float, float]:
    """Paper size of a part's cell, including gaps, padding and label."""
    widths, heights = grid_sizes(grid, ext, s)
    w = sum(widths) + GAP * (len(widths) - 1) + 2 * CELL_PAD + 0.6
    h = sum(heights) + GAP * len(heights) + 2 * CELL_PAD + LABEL_H
    return w, h


class Part:
    """One printed STL: its mesh extents per view, grid, scale and placement."""

    def __init__(self, ref: str, rel: str, qty: int, path: Path, tmp: Path):
        import trimesh  # pylint: disable=import-outside-toplevel

        self.ref, self.rel, self.qty, self.path = ref, rel, qty, path
        mesh = trimesh.load_mesh(path)
        self.verts = np.asarray(mesh.vertices)
        self.faces = len(mesh.faces)
        with open(path, "rb") as fh:
            self.axes_note = frame_note(rel, fh.read(80))
        ext = np.ptp(self.verts, axis=0)
        self.extent = tuple(float(e) for e in ext)
        self.full = max(self.extent) >= LARGE_MM or self.faces > COMPLEX_FACES
        self.grid = GRID_FULL if self.full else GRID_STD
        self.names = [n for row in self.grid for n in row if n]
        self.tmp = tmp
        self.ext2d = {}
        for name in self.names:
            right, up, _ = ga.view_basis(view_spec(name))
            h0, h1 = ga.extent(self.verts, right)
            v0, v1 = ga.extent(self.verts, up)
            self.ext2d[name] = (h1 - h0, v1 - v0)
        self.scale = 1.0
        self.cell = (0.0, 0.0)
        self.origin = (0.0, 0.0)
        self.sheet = 0
        self.views: dict[str, dict] = {}

    def choose_scale(self, limit: tuple[float, float]) -> bool:
        """Largest standard scale whose cell fits limit; False if none does."""
        for s in PART_SCALES:
            w, h = cell_size(self.grid, self.ext2d, s)
            if w <= limit[0] and h <= limit[1]:
                self.scale, self.cell = s, (w, h)
                return True
        return False

    def stem(self) -> str:
        """File stem used for render names."""
        return Path(self.rel.replace(".tar.gz", "")).stem


def paginate(parts: list[Part]) -> list[list[Part]]:
    """Full-view parts on their own sheets; small parts shelf-packed onto shared sheets."""
    x0, y0, x1, y1 = USABLE
    full_limit = (x1 - x0, y1 - y0)
    sheets: list[list[Part]] = []
    small = []
    for part in parts:
        if part.full:
            if not part.choose_scale(full_limit):
                raise ValueError(f"{part.rel} does not fit a sheet at 1:10")
            part.origin = (x0, y1 - part.cell[1])
            sheets.append([part])
        else:
            if not part.choose_scale(SMALL_CELL_MAX):
                part.choose_scale(full_limit)
            small.append(part)
    current: list[Part] = []
    cx, cy, row_h = x0, y1, 0.0
    for part in small:
        w, h = part.cell
        if cx + w > x1:                       # next shelf
            cx, cy, row_h = x0, cy - row_h, 0.0
        if cy - h < y0:                       # next sheet
            sheets.append(current)
            current, cx, cy, row_h = [], x0, y1, 0.0
        part.origin = (cx, cy - h)
        current.append(part)
        cx += w
        row_h = max(row_h, h)
    if current:
        sheets.append(current)
    return sheets


def plan_part_views(part: Part, ppm: float, index: int) -> list[dict]:
    """Blender view jobs for one part (rendered alone via 'show')."""
    jobs = []
    for name in part.names:
        view = ga.plan_view(f"{part.stem()} {name}", view_spec(name), part.verts, ppm,
                            part.tmp, 1.0)
        view["show"] = [index]
        part.views[name] = view
        jobs.append(view)
    return jobs


def draw_part(plt, sheet: ga.Sheet, part: Part) -> None:
    """Border, views, dimensions and label for one part cell."""
    s = part.scale
    ox, oy = part.origin
    w, h = part.cell
    sheet.ax.add_patch(plt.Rectangle((ox, oy), w, h, fill=False, lw=0.6, ec="0.4"))
    widths, heights = grid_sizes(part.grid, part.ext2d, s)
    y_top = oy + h - CELL_PAD
    row_y = []
    for rh in heights:
        y_top -= rh
        row_y.append(y_top)
        y_top -= GAP
    col_x = []
    x = ox + CELL_PAD
    for cw in widths:
        col_x.append(x)
        x += cw + GAP

    def paper(mm):
        return mm / MM * s

    for r, row in enumerate(part.grid):
        for c, name in enumerate(row):
            if not name:
                continue
            v = part.views[name]
            bx, by = col_x[c], row_y[r]
            img_x0 = bx - paper(v["h"][0] - (v["hc"] - v["width_mm"] / 2))
            img_y0 = by - paper(v["v"][0] - (v["vc"] - v["height_mm"] / 2))
            sheet.image(Path(v["out"]), img_x0, img_y0, paper(v["width_mm"]),
                        paper(v["height_mm"]))
            bw, bh = paper(v["h"][1] - v["h"][0]), paper(v["v"][1] - v["v"][0])
            sheet.text(bx + bw / 2, by + bh + 0.08, name, size=7, weight="bold", ha="center")
            if name in VIEWS:
                sheet.dim_h(bx, bx + bw, by, by - 0.3, ga.fmt(v["h"][1] - v["h"][0]))
                sheet.dim_v(by, by + bh, bx + bw, bx + bw + 0.3, ga.fmt(v["v"][1] - v["v"][0]))
    lines = [
        f"{part.stem().upper()}   QTY {part.qty}   SCALE {scale_label(s)}",
        f"{part.ref}   airframe/stls/{part.rel}",
        f"{MATERIAL}   {part.axes_note}",
    ]
    for i, line in enumerate(lines):
        sheet.text(ox + CELL_PAD, oy + 0.12 + 0.2 * (len(lines) - 1 - i), line,
                   size=7 if i else 8, weight="bold" if i == 0 else None)


def run_blender(jobs: list[dict], parts: list[Part], tmp: Path, args) -> None:
    """One Blender process for one sheet's parts."""
    job = {"parts": [str(p.path) for p in parts], "decimate": args.decimate,
           "crease_deg": 135.0, "line_px": args.line_px, "views": jobs}
    job_path = tmp / "job.json"
    job_path.write_text(json.dumps(job), encoding="utf-8")
    cmd = [args.blender, "-b", "-P", str(ROOT / "tools" / "blender_drawing_views.py"), "--",
           str(job_path)]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if proc.returncode != 0 or any(not Path(v["out"]).exists() for v in jobs):
        print(proc.stdout[-3000:], proc.stderr[-3000:], sep="\n")
        raise RuntimeError("Blender render failed")


def stage(rel: str, tmp: Path) -> Path:
    """Path of a printed STL, unpacking a hull tarball into tmp."""
    src = STLS / rel
    if not src.exists():
        raise FileNotFoundError(src)
    if not rel.endswith(".tar.gz"):
        return src
    saved = ga.PARTS
    try:
        ga.PARTS = ((rel, "hull"),)
        return ga.stage_parts(tmp)[0][0]
    finally:
        ga.PARTS = saved


def main(argv: list[str] | None = None) -> int:
    """Build every part sheet."""
    parser = argparse.ArgumentParser(
        description=__doc__.split("\n\n", 1)[0],
        epilog="Example: /usr/bin/python3 tools/gen_part_drawings.py --only foot --out /tmp/prt",
        formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path, default=OUT_DEFAULT, help="output folder")
    parser.add_argument("--dpi", type=float, default=300.0, help="render resolution on paper")
    parser.add_argument("--decimate", type=int, default=30_000,
                        help="render-only triangle cap per part (dimensions use full meshes)")
    parser.add_argument("--line-px", type=float, default=2.0, help="line width, render pixels")
    parser.add_argument("--only", default="", help="draw only files whose path contains this")
    parser.add_argument("--blender", default=shutil.which("blender") or "blender")
    args = parser.parse_args(argv)

    import matplotlib  # pylint: disable=import-outside-toplevel

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt  # pylint: disable=import-outside-toplevel
    from matplotlib.backends.backend_pdf import PdfPages  # pylint: disable=import-outside-toplevel

    commit = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--short", "HEAD"],
                            capture_output=True, text=True, check=False).stdout.strip() or "?"
    args.out.mkdir(parents=True, exist_ok=True)
    rows = [r for r in PRINTED if args.only in r[1]]
    index = []
    with tempfile.TemporaryDirectory(prefix="prt_") as tmpname:
        tmp = Path(tmpname)
        parts = []
        for ref, rel, qty in rows:
            part = Part(ref, rel, qty, stage(rel, tmp), tmp)
            parts.append(part)
            print(f"[prt] {rel}: {part.faces} faces, "
                  f"{'full set' if part.full else '3 views + iso'}", flush=True)
        sheets = paginate(parts)
        pdf_path = args.out / f"{DRAWING_NO}.pdf"
        meta = {"Title": f"Serenity UAV {DRAWING_NO} printed-part drawings, Rev U",
                "Author": "Steve Griffing, PE(CSE); drawn with Claude Opus 5.5 (Anthropic)",
                "Subject": "License: CC BY-SA 4.0 (SPDX-License-Identifier: CC-BY-SA-4.0)",
                "Keywords": "Serenity UAV; printed parts; FDM; issue 334"}
        with PdfPages(pdf_path, metadata=meta) as pdf:
            for n, sheet_parts in enumerate(sheets, 1):
                ppm_jobs = []
                for i, part in enumerate(sheet_parts):
                    part.sheet = n
                    ppm = args.dpi * part.scale / MM
                    ppm_jobs += plan_part_views(part, ppm, i)
                print(f"[prt] sheet {n}/{len(sheets)}: {len(sheet_parts)} part(s), "
                      f"{len(ppm_jobs)} views", flush=True)
                run_blender(ppm_jobs, sheet_parts, tmp, args)
                sheet = ga.Sheet(plt, n, len(sheets))
                sheet.dim_size = 6
                for part in sheet_parts:
                    draw_part(plt, sheet, part)
                notes = [
                    "1. DIMENSIONS: INCHES [MILLIMETERS], OVERALL EXTENTS OF THE PUBLISHED STL",
                    "   MESH (REFERENCE). PRINT THE STL ITSELF; IT IS THE MASTER GEOMETRY.",
                    "2. EACH CELL HAS ITS OWN SCALE. THIRD-ANGLE PROJECTION, VIEWS IN THE AXES",
                    "   NOTED IN EACH CELL.",
                    "3. PARTS 4.0 IN OR LARGER OR COMPLEX GET ALL SIX VIEWS AND TWO ISOMETRICS.",
                    f"4. MATERIAL: {MATERIAL}; ROOT AGENTS.md SECTION 7.",
                    "5. PART INDEX AND PARTS WITHOUT AN STL: SUAV-PRT-001_index.md.",
                ]
                sheet.title_block(plt, "PRINTED PARTS, DIMENSIONED VIEWS", "AS NOTED", commit,
                                  notes, drawing_no=DRAWING_NO, tool="tools/gen_part_drawings.py",
                                  datum=AXES_TITLE)
                pdf.savefig(sheet.fig)
                plt.close(sheet.fig)
                for part in sheet_parts:
                    index.append({
                        "ref": part.ref, "stl": f"airframe/stls/{part.rel}", "qty": part.qty,
                        "sheet": n, "scale": scale_label(part.scale),
                        "views": part.names, "axes": part.axes_note,
                        "extent_mm": [round(e, 2) for e in part.extent],
                        "extent_in": [round(e / MM, 3) for e in part.extent]})
                for f in tmp.glob("*.png"):
                    f.unlink()
        print(f"[prt] wrote {pdf_path}")
    write_index(args.out, index, commit, len(sheets))
    return 0


def write_index(out: Path, index: list[dict], commit: str, n_sheets: int) -> None:
    """JSON and Markdown part index."""
    (out / f"{DRAWING_NO}_index.json").write_text(json.dumps({
        "drawing": DRAWING_NO, "source_commit": commit, "sheets": n_sheets,
        "material": MATERIAL, "license": "CC BY-SA 4.0", "parts": index,
        "not_drawn": [{"ref": r, "reason": why} for r, why in NOT_DRAWN + RETIRED]},
        indent=2) + "\n", encoding="utf-8")
    lines = [
        f"# {DRAWING_NO} — Printed-part drawing index",
        "",
        "License: CC BY-SA 4.0 — see LICENSES/CC-BY-SA 4.0 (SPDX-License-Identifier: CC-BY-SA-4.0)",
        "",
        f"Generated by `tools/gen_part_drawings.py` from Serenity-UAV @ `{commit}` (issue #334). "
        f"{len(index)} printed STL files on {n_sheets} ANSI D sheets of `{DRAWING_NO}.pdf`. "
        f"Material: {MATERIAL}. Extents are the overall mesh size in the file's axes, "
        "inches (mm).",
        "",
        "| Sheet | BOM ref | STL | Qty | Scale | Extents X × Y × Z, in (mm) |",
        "| ---: | --- | --- | ---: | --- | --- |",
    ]
    for row in index:
        ei, em = row["extent_in"], row["extent_mm"]
        lines.append(f"| {row['sheet']} | {row['ref']} | `{row['stl']}` | {row['qty']} | "
                     f"{row['scale']} | {ei[0]:.2f} × {ei[1]:.2f} × {ei[2]:.2f} "
                     f"({em[0]:.1f} × {em[1]:.1f} × {em[2]:.1f}) |")
    lines += ["", "## Active BOM printed rows with no STL yet (not drawn)", ""]
    lines += [f"- {r}: {why}" for r, why in NOT_DRAWN]
    lines += ["", "## BOM rows retired by the 2026-11-16 design shift (not drawn)", ""]
    lines += [f"- {r}: {why}" for r, why in RETIRED]
    (out / f"{DRAWING_NO}_index.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"[prt] wrote {out / (DRAWING_NO + '_index.md')}")


if __name__ == "__main__":
    sys.exit(main())
