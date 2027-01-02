#!/usr/bin/env python3
"""gen_ga_drawings.py -- general-arrangement drawing sheets for the whole aircraft (issue #334).

Builds drawing SUAV-GA-001 from the published STLs (aircraft datum frame R2, identity
placement, nacelles at the cruise attitude):

  Sheet 1  the six principal orthographic views in third-angle arrangement, principal view the
           port profile: TOP above it, BOTTOM below, FRONT (looking aft at the nose) to its
           left, REAR and STARBOARD to its right.  Each view carries its overall horizontal and
           vertical dimensions; PORT, FRONT and TOP also carry the hull length, wing span and
           hull beam.
  Sheet 2  eight isometric views: high (+35.26 deg) and low (-35.26 deg) from each of the four
           quadrants (port bow, starboard bow, port quarter, starboard quarter).

Dimensions are inches with millimeters in brackets, measured from the vertices of the
published meshes (reference dimensions: overall extents, not inspection dimensions).  Hidden
lines are removed; the line work is a Blender Cycles + Freestyle render
(tools/blender_drawing_views.py).  Meshes above --decimate triangles are decimated for the
render only (Freestyle runs out of memory above about 30,000 per hull section in a 16 GB
container); every dimension is measured on the full mesh.

Outputs (docs/drawings/general-arrangement/):
  SUAV-GA-001.pdf             two ANSI D (34 x 22 in) sheets, vector line work over raster views
  SUAV-GA-001_sheet{1,2}.png  150 dpi previews with CC BY-SA 4.0 XMP
  SUAV-GA-001_dimensions.json every dimension on the sheets, in mm and inches, with its source

Run:
    /usr/bin/python3 tools/gen_ga_drawings.py
    /usr/bin/python3 tools/gen_ga_drawings.py --dpi 120 --out /tmp/ga   # quicker draft

Dependencies: Python 3.10+, numpy, trimesh, matplotlib, Pillow; Blender 4.0 or later on PATH
(or --blender).  No display needed.  A full run takes several minutes on CPU.

Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP (Stab-Rabbit-coding)
AI note: Written by Claude (Anthropic, Claude Opus 5.5) under the author's direction, 2026-12-19
         (issue #334, dimensioned drawings).
License: CERN-OHL-W 2.0 -- see LICENSES/CERN-OHL-W 2.0 (SPDX-License-Identifier: CERN-OHL-W-2.0)
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import shutil
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
STLS = ROOT / "airframe" / "stls"
OUT_DEFAULT = ROOT / "docs" / "drawings" / "general-arrangement"
MM_PER_IN = 25.4
SHEET_W, SHEET_H = 34.0, 22.0          # ANSI D, inches
BORDER = 0.5
TITLE_W, TITLE_H = 9.0, 3.2
SCALES = (1 / 2, 1 / 3, 1 / 4, 1 / 5, 1 / 6, 1 / 8, 1 / 10)
DRAWING_NO = "SUAV-GA-001"

#: Exterior parts shown on the general arrangement: (path under airframe/stls, group).
#: Same files and identity placement as airframe/FreeCAD-scripts/serenity_assembly.py.
#: A ".tar.gz" entry is a hull tarball, unpacked to a temporary folder first.
#: dorsal_antenna_fin.stl is left out: it has no frame-R2 header and sits at the origin
#: (bounds X +/-10, Y +/-2, Z 0-35 mm), so it is not at its installed position.
PARTS: tuple[tuple[str, str], ...] = (
    ("fuselage/head_cargo_shell24_2mm_recut.stl.tar.gz", "hull"),
    ("fuselage/middle_rear_shell24_2mm_merged.stl.tar.gz", "hull"),
    ("fuselage/cargo_middle_splice_collar.stl", "hull"),
    ("fuselage/cargo/cargo_belly_panel.stl", "hull"),
    ("fuselage/head/pack_hatch.stl", "hull"),
    ("fuselage/head/bay_a_hatch_cover.stl", "hull"),
    ("fuselage/arming_plug_cap.stl", "hull"),
    ("wings/wing_port_s1223_revo.stl", "wing"),
    ("wings/wing_stbd_s1223_revo.stl", "wing"),
    ("fuselage/wing_root_flange_port.stl", "wing"),
    ("fuselage/wing_root_flange_stbd.stl", "wing"),
    ("wings/wing_tilt_pinion_port.stl", "wing"),
    ("wings/wing_tilt_pinion_stbd.stl", "wing"),
    ("nacelles/nacelle_port_64mm.stl", "nacelle"),
    ("nacelles/nacelle_stbd_64mm.stl", "nacelle"),
    ("nacelles/nacelle_trunnion_64mm_port.stl", "nacelle"),
    ("nacelles/nacelle_trunnion_64mm_stbd.stl", "nacelle"),
    ("nacelles/nozzles/nacelle_nozzle_assembly_64mm_port_preview.stl", "nacelle"),
    ("nacelles/nozzles/nacelle_nozzle_assembly_64mm_stbd_preview.stl", "nacelle"),
    ("nacelles/servo/nacelle_nozzle_servo_cover_64mm_port.stl", "nacelle"),
    ("nacelles/servo/nacelle_nozzle_servo_cover_64mm_stbd.stl", "nacelle"),
    ("nacelles/nacelle_disc_cover_64mm_port.stl", "nacelle"),
    ("nacelles/nacelle_disc_cover_64mm_stbd.stl", "nacelle"),
    ("fuselage/landing-gear/lg_r6_3_0in_hull_legs.stl", "gear"),
    ("fuselage/landing-gear/lg_r6_3_0in_bay_fore-port.stl", "gear"),
    ("fuselage/landing-gear/lg_r6_3_0in_bay_fore-stbd.stl", "gear"),
    ("fuselage/landing-gear/lg_r6_3_0in_bay_aft-port.stl", "gear"),
    ("fuselage/landing-gear/lg_r6_3_0in_bay_aft-stbd.stl", "gear"),
)

#: Principal views.  dir = viewing direction, up = sheet-up, both in aircraft axes
#: (X port, Y aft, Z up).  right = up x (-dir) is checked in view_basis().
ORTHO = {
    "FRONT": {"dir": (0, 1, 0), "up": (0, 0, 1), "title": "FRONT (LOOKING AFT AT THE BOW)"},
    "PORT": {"dir": (-1, 0, 0), "up": (0, 0, 1), "title": "PORT SIDE (PRINCIPAL VIEW)"},
    "REAR": {"dir": (0, -1, 0), "up": (0, 0, 1), "title": "REAR (LOOKING FORWARD)"},
    "STBD": {"dir": (1, 0, 0), "up": (0, 0, 1), "title": "STARBOARD SIDE"},
    "TOP": {"dir": (0, 0, -1), "up": (-1, 0, 0), "title": "TOP"},
    "BOTTOM": {"dir": (0, 0, 1), "up": (1, 0, 0), "title": "BOTTOM"},
}
ISO_TILT = float(np.degrees(np.arctan(1 / np.sqrt(2))))  # 35.26 deg, true isometric


def iso_views() -> dict:
    """Eight isometric views: high/low from port bow, stbd bow, port quarter, stbd quarter."""
    views = {}
    for quad, (sx, sy) in (("PORT BOW", (1, -1)), ("STBD BOW", (-1, -1)),
                           ("PORT QUARTER", (1, 1)), ("STBD QUARTER", (-1, 1))):
        for level, sz in (("HIGH", 1), ("LOW", -1)):
            eye = np.array([sx, sy, sz], float) / np.sqrt(3.0)
            look = -eye
            up = np.array([0.0, 0.0, 1.0]) - look * look[2]
            views[f"ISO {level} {quad}"] = {
                "dir": tuple(look), "up": tuple(up / np.linalg.norm(up)),
                "title": f"ISOMETRIC, {level}, FROM {quad}",
            }
    return views


def view_basis(view: dict) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return unit (right, up, dir) for a view; right-handed camera frame."""
    look = np.asarray(view["dir"], float)
    look /= np.linalg.norm(look)
    up = np.asarray(view["up"], float)
    up /= np.linalg.norm(up)
    right = np.cross(up, -look)
    if abs(float(np.dot(up, look))) > 1e-9 or abs(np.linalg.norm(right) - 1) > 1e-9:
        raise ValueError(f"view basis not orthonormal: {view}")
    return right, up, look


def stage_parts(tmp: Path) -> list[tuple[Path, str]]:
    """Resolve PARTS to STL paths, unpacking hull tarballs into tmp."""
    out = []
    for rel, group in PARTS:
        src = STLS / rel
        if not src.exists():
            raise FileNotFoundError(f"missing published STL: {src}")
        if rel.endswith(".tar.gz"):
            with tarfile.open(src) as tar:
                members = [m for m in tar.getmembers() if m.name.endswith(".stl")]
                if len(members) != 1:
                    raise ValueError(f"{src}: expected one STL, found {len(members)}")
                # Copy the one member's bytes to a fixed name: no path from the archive is used.
                dest = tmp / Path(members[0].name).name
                stream = tar.extractfile(members[0])
                if stream is None:
                    raise ValueError(f"{src}: STL member is not a regular file")
                with stream, open(dest, "wb") as fh:
                    shutil.copyfileobj(stream, fh)
                out.append((dest, group))
        else:
            out.append((src, group))
    return out


def load_vertices(parts: list[tuple[Path, str]]) -> dict[str, np.ndarray]:
    """Vertices (mm, frame R2) per group plus 'all'."""
    import trimesh  # pylint: disable=import-outside-toplevel

    groups: dict[str, list[np.ndarray]] = {}
    for path, group in parts:
        mesh = trimesh.load_mesh(path)
        groups.setdefault(group, []).append(np.asarray(mesh.vertices))
        print(f"[ga] loaded {path.name}: {len(mesh.faces)} faces", flush=True)
    verts = {g: np.vstack(v) for g, v in groups.items()}
    verts["all"] = np.vstack(list(verts.values()))
    return verts


def extent(verts: np.ndarray, axis: np.ndarray) -> tuple[float, float]:
    """Min and max of the vertices projected on a unit axis, mm."""
    proj = verts @ axis
    return float(proj.min()), float(proj.max())


def fmt(mm: float) -> str:
    """Dual dimension: inches first, millimeters in brackets."""
    return f"{mm / MM_PER_IN:.2f} [{mm:.1f}]"


class Sheet:
    """One ANSI D sheet in paper inches, drawn with matplotlib."""

    def __init__(self, plt, number: int, of: int):
        self.fig = plt.figure(figsize=(SHEET_W, SHEET_H))
        self.ax = self.fig.add_axes((0, 0, 1, 1))
        self.ax.set_xlim(0, SHEET_W)
        self.ax.set_ylim(0, SHEET_H)
        self.ax.set_axis_off()
        self.number, self.of = number, of
        self.dim_size = 9
        self.ax.add_patch(plt.Rectangle((BORDER, BORDER), SHEET_W - 2 * BORDER,
                                        SHEET_H - 2 * BORDER, fill=False, lw=1.6))

    def image(self, png: Path, x0: float, y0: float, w: float, h: float) -> None:
        """Place a rendered view with its lower-left corner at (x0, y0) paper inches."""
        from PIL import Image  # pylint: disable=import-outside-toplevel

        with Image.open(png) as img:
            arr = np.asarray(img.convert("L"))
        self.ax.imshow(arr, cmap="gray", vmin=0, vmax=255, extent=(x0, x0 + w, y0, y0 + h),
                       interpolation="lanczos", zorder=1)

    def text(self, x, y, s, size=9, **kw) -> None:
        """Sheet text in paper inches."""
        self.ax.text(x, y, s, fontsize=size, family="DejaVu Sans", zorder=3, **kw)

    def dim_h(self, x1, x2, y_obj, y_dim, label) -> None:
        """Horizontal dimension from x1 to x2, extension lines from y_obj to past y_dim."""
        sgn = 1 if y_dim > y_obj else -1
        for x in (x1, x2):
            self.ax.plot([x, x], [y_obj + 0.06 * sgn, y_dim + 0.12 * sgn], lw=0.5, c="k", zorder=2)
        self.ax.annotate("", (x1, y_dim), (x2, y_dim), zorder=2,
                         arrowprops={"arrowstyle": "<|-|>", "lw": 0.7, "mutation_scale": 9})
        self.text((x1 + x2) / 2, y_dim + 0.05, label, size=self.dim_size, ha="center", va="bottom",
                  bbox={"fc": "white", "ec": "none", "pad": 0.5})

    def dim_v(self, y1, y2, x_obj, x_dim, label) -> None:
        """Vertical dimension from y1 to y2, extension lines from x_obj to past x_dim."""
        sgn = 1 if x_dim > x_obj else -1
        for y in (y1, y2):
            self.ax.plot([x_obj + 0.06 * sgn, x_dim + 0.12 * sgn], [y, y], lw=0.5, c="k", zorder=2)
        self.ax.annotate("", (x_dim, y1), (x_dim, y2), zorder=2,
                         arrowprops={"arrowstyle": "<|-|>", "lw": 0.7, "mutation_scale": 9})
        self.text(x_dim + 0.05 * sgn, (y1 + y2) / 2, label, size=self.dim_size, rotation=90,
                  ha="left" if sgn > 0 else "right", va="center",
                  bbox={"fc": "white", "ec": "none", "pad": 0.5})

    def title_block(self, plt, title: str, scale: str, commit: str, notes: list[str],
                    drawing_no: str = DRAWING_NO, tool: str = "tools/gen_ga_drawings.py",
                    datum: str = "DATUM: AIRCRAFT FRAME R2 (X PORT, Y AFT, Z UP; ORIGIN NOSE TIP, "
                                 "GROUND PLANE)") -> None:
        """Title block in the lower-right corner, notes above it."""
        x0, y0 = SHEET_W - BORDER - TITLE_W, BORDER
        self.ax.add_patch(plt.Rectangle((x0, y0), TITLE_W, TITLE_H, fill=False, lw=1.2))
        rows = [
            ("SERENITY UAV", 13, "bold"),
            (title, 11, "bold"),
            (f"DWG {drawing_no}   SHEET {self.number} OF {self.of}   REV U   SCALE {scale}",
             9, None),
            ("DIMENSIONS: INCHES [MILLIMETERS]   THIRD-ANGLE PROJECTION", 9, None),
            (datum, 8, None),
            ("AUTHOR: STEVE GRIFFING, PE(CSE) (Stab-Rabbit-coding)", 8, None),
            (f"DRAWN BY: CLAUDE OPUS 5.5 (ANTHROPIC) WITH {tool}", 8, None),
            (f"SOURCE: Serenity-UAV @ {commit}   DATE {dt.date.today().isoformat()}", 8, None),
            ("LICENSE: CC BY-SA 4.0 (SPDX-License-Identifier: CC-BY-SA-4.0)", 8, None),
        ]
        y = y0 + TITLE_H - 0.35
        for text, size, weight in rows:
            self.text(x0 + 0.15, y, text, size=size, weight=weight, va="center")
            y -= 0.33
        ny = y0 + TITLE_H + 0.25
        for note in reversed(notes):
            self.text(x0, ny, note, size=8, va="bottom")
            ny += 0.22
        self.text(x0, ny, "NOTES:", size=9, weight="bold", va="bottom")


def render(job_views: list[dict], parts: list[tuple[Path, str]], tmp: Path, args) -> None:
    """Run Blender once for all views in job_views."""
    job = {"parts": [str(p) for p, _ in parts], "decimate": args.decimate,
           "crease_deg": 135.0, "line_px": args.line_px, "views": job_views}
    job_path = tmp / "job.json"
    job_path.write_text(json.dumps(job), encoding="utf-8")
    cmd = [args.blender, "-b", "-P", str(ROOT / "tools" / "blender_drawing_views.py"), "--",
           str(job_path)]
    print(f"[ga] rendering {len(job_views)} views in Blender ...", flush=True)
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if proc.returncode != 0 or any(not Path(v["out"]).exists() for v in job_views):
        print(proc.stdout[-3000:], proc.stderr[-3000:], sep="\n")
        raise RuntimeError("Blender render failed")


def plan_view(name: str, view: dict, verts: np.ndarray, ppm: float, tmp: Path,
              margin_mm: float) -> dict:
    """Model-plane bounds and Blender camera job for one view."""
    right, up, look = view_basis(view)
    h0, h1 = extent(verts, right)
    v0, v1 = extent(verts, up)
    d0, d1 = extent(verts, look)
    width = (h1 - h0) + 2 * margin_mm
    res_x = round(width * ppm)
    res_y = round(((v1 - v0) + 2 * margin_mm) * ppm)
    height = width * res_y / res_x            # exact vertical coverage of the render
    hc, vc, dc = (h0 + h1) / 2, (v0 + v1) / 2, (d0 + d1) / 2
    center = right * hc + up * vc + look * dc
    return {
        "name": name.replace(" ", "_"), "right": right.tolist(), "up": up.tolist(),
        "dir": look.tolist(), "center": center.tolist(), "width_mm": width,
        "height_mm": height, "px_per_mm": res_x / width,
        "out": str(tmp / f"{name.replace(' ', '_')}.png"),
        "h": (h0, h1), "v": (v0, v1), "hc": hc, "vc": vc,
    }


def choose_scale(need_w_mm: float, need_h_mm: float, avail_w: float, avail_h: float) -> float:
    """Largest standard scale at which need (model mm) fits avail (paper in)."""
    for s in SCALES:
        if need_w_mm / MM_PER_IN * s <= avail_w and need_h_mm / MM_PER_IN * s <= avail_h:
            return s
    raise ValueError("model does not fit the sheet at 1:10")


def scale_label(s: float) -> str:
    """'1:4' style label."""
    return f"1:{round(1 / s)}"


def sheet1(plt, verts, parts, tmp, args, commit, dims) -> Sheet:
    """Six principal views, third-angle, with overall and key dimensions."""
    gap = 1.3                                  # paper inches between views, room for dimensions
    margin = 2.0                               # mm of white around each render
    spec = {n: plan_view(n, v, verts["all"], 1.0, tmp, margin) for n, v in ORTHO.items()}
    span_x = spec["FRONT"]["h"][1] - spec["FRONT"]["h"][0]
    length = spec["PORT"]["h"][1] - spec["PORT"]["h"][0]
    height = spec["PORT"]["v"][1] - spec["PORT"]["v"][0]
    avail_w = SHEET_W - 2 * BORDER - 5 * gap
    avail_h = SHEET_H - 2 * BORDER - 4 * gap
    s = choose_scale(2 * span_x + 2 * length, 2 * span_x + height, avail_w, avail_h)
    ppm = args.dpi * s / MM_PER_IN
    spec = {n: plan_view(n, v, verts["all"], ppm, tmp, margin) for n, v in ORTHO.items()}
    render(list(spec.values()), parts, tmp, args)

    def paper(mm):
        return mm / MM_PER_IN * s

    col_w = [paper(span_x), paper(length), paper(span_x), paper(length)]
    row_h = [paper(span_x), paper(height), paper(span_x)]   # top, middle, bottom
    x_cols = [BORDER + gap]
    for w in col_w[:-1]:
        x_cols.append(x_cols[-1] + w + gap)
    y_mid = BORDER + gap + row_h[2] + gap
    y_rows = {"TOP": y_mid + row_h[1] + gap, "MID": y_mid, "BOTTOM": BORDER + gap}
    where = {"FRONT": (0, "MID"), "PORT": (1, "MID"), "REAR": (2, "MID"), "STBD": (3, "MID"),
             "TOP": (1, "TOP"), "BOTTOM": (1, "BOTTOM")}

    sheet = Sheet(plt, 1, 2)
    boxes = {}
    for name, (col, row) in where.items():
        v = spec[name]
        x_obj0, y_obj0 = x_cols[col], y_rows[row]
        img_x0 = x_obj0 - paper(v["h"][0] - (v["hc"] - v["width_mm"] / 2))
        img_y0 = y_obj0 - paper(v["v"][0] - (v["vc"] - v["height_mm"] / 2))
        sheet.image(Path(v["out"]), img_x0, img_y0, paper(v["width_mm"]), paper(v["height_mm"]))
        box = (x_obj0, y_obj0, x_obj0 + paper(v["h"][1] - v["h"][0]),
               y_obj0 + paper(v["v"][1] - v["v"][0]))
        boxes[name] = box
        sheet.text((box[0] + box[2]) / 2, box[3] + 0.3, ORTHO[name]["title"], size=11,
                   weight="bold", ha="center")
        w_mm, h_mm = v["h"][1] - v["h"][0], v["v"][1] - v["v"][0]
        sheet.dim_h(box[0], box[2], box[1], box[1] - 0.45, fmt(w_mm))
        sheet.dim_v(box[1], box[3], box[2], box[2] + 0.45, fmt(h_mm))
        dims.append({"sheet": 1, "view": name, "what": "overall, sheet horizontal",
                     "mm": round(w_mm, 2), "in": round(w_mm / MM_PER_IN, 3), "group": "all"})
        dims.append({"sheet": 1, "view": name, "what": "overall, sheet vertical",
                     "mm": round(h_mm, 2), "in": round(h_mm / MM_PER_IN, 3), "group": "all"})

    # Second-tier dimensions on the principal, front and top views.
    def tier_h(name, group, label, y_off):
        v = spec[name]
        right = np.asarray(v["right"])
        g0, g1 = extent(verts[group], right)
        box = boxes[name]
        x1 = box[0] + paper(g0 - v["h"][0])
        x2 = box[0] + paper(g1 - v["h"][0])
        sheet.dim_h(x1, x2, box[1], box[1] - y_off, f"{label} {fmt(g1 - g0)}")
        dims.append({"sheet": 1, "view": name, "what": label, "mm": round(g1 - g0, 2),
                     "in": round((g1 - g0) / MM_PER_IN, 3), "group": group})

    def tier_v(name, group, label, x_off):
        v = spec[name]
        up = np.asarray(v["up"])
        g0, g1 = extent(verts[group], up)
        box = boxes[name]
        y1 = box[1] + paper(g0 - v["v"][0])
        y2 = box[1] + paper(g1 - v["v"][0])
        sheet.dim_v(y1, y2, box[2], box[2] + x_off, f"{label} {fmt(g1 - g0)}")
        dims.append({"sheet": 1, "view": name, "what": label, "mm": round(g1 - g0, 2),
                     "in": round((g1 - g0) / MM_PER_IN, 3), "group": group})

    # The hull is the longest item (hull length = overall length), so PORT needs no second tier.
    tier_h("FRONT", "wing", "WING SPAN", 1.0)
    tier_v("TOP", "hull", "HULL BEAM", 1.0)

    z0 = extent(verts["all"], np.array([0.0, 0.0, 1.0]))[0]
    notes = [
        "1. REFERENCE DIMENSIONS: OVERALL EXTENTS OF THE PUBLISHED STL MESHES (FRAME R2),",
        "   NOT INSPECTION DIMENSIONS. DETAIL TOLERANCES ARE ON THE PART DRAWINGS (WBS DRW-PART).",
        "2. NACELLES AT 0 DEG TILT (CRUISE); LANDING GEAR 3.0 IN, STATIC. LOWEST POINT Z = "
        f"{fmt(z0)}.",
        "3. HIDDEN LINES REMOVED. PARTS LISTED IN tools/gen_ga_drawings.py PARTS. SHORT STRAY",
        "   LINES ON THE HULL ARE ARTIFACTS OF THE RENDER-ONLY MESH DECIMATION, NOT FEATURES.",
        "4. PRINT PROCESS: FDM PER ROOT AGENTS.md SECTION 7 (OD-26, 2026-12-19).",
    ]
    sheet.title_block(plt, "GENERAL ARRANGEMENT, PRINCIPAL VIEWS", scale_label(s), commit, notes)
    return sheet


def sheet2(plt, verts, parts, tmp, args, commit, dims) -> Sheet:
    """Eight isometric views on a 4 x 2 grid at one common scale."""
    views = iso_views()
    margin = 2.0
    gap_x, gap_y = 0.8, 1.4
    probe = {n: plan_view(n, v, verts["all"], 1.0, tmp, margin) for n, v in views.items()}
    need_w = max(p["h"][1] - p["h"][0] for p in probe.values())
    need_h = max(p["v"][1] - p["v"][0] for p in probe.values())
    cell_w = (SHEET_W - 2 * BORDER - 5 * gap_x) / 4
    cell_h = (SHEET_H - 2 * BORDER - TITLE_H - 3 * gap_y - 0.6) / 2
    s = choose_scale(need_w, need_h, cell_w, cell_h)
    ppm = args.dpi * s / MM_PER_IN
    spec = {n: plan_view(n, v, verts["all"], ppm, tmp, margin) for n, v in views.items()}
    render(list(spec.values()), parts, tmp, args)

    def paper(mm):
        return mm / MM_PER_IN * s

    sheet = Sheet(plt, 2, 2)
    order = [f"ISO {lvl} {q}" for lvl in ("HIGH", "LOW")
             for q in ("PORT BOW", "STBD BOW", "PORT QUARTER", "STBD QUARTER")]
    for i, name in enumerate(order):
        col, row = i % 4, i // 4
        v = spec[name]
        cx = BORDER + gap_x + col * (cell_w + gap_x) + cell_w / 2
        cy = SHEET_H - BORDER - gap_y - row * (cell_h + gap_y) - cell_h / 2
        w, h = paper(v["width_mm"]), paper(v["height_mm"])
        sheet.image(Path(v["out"]), cx - w / 2, cy - h / 2, w, h)
        sheet.text(cx, cy + cell_h / 2 + 0.2, views[name]["title"], size=11, weight="bold",
                   ha="center")
    ext = {ax: extent(verts["all"], np.eye(3)[i]) for i, ax in enumerate("XYZ")}
    overall = {ax: e[1] - e[0] for ax, e in ext.items()}
    for ax, what in (("Y", "overall length (Y)"), ("X", "overall span (X)"),
                     ("Z", "overall height (Z)")):
        dims.append({"sheet": 2, "view": "all", "what": what, "mm": round(overall[ax], 2),
                     "in": round(overall[ax] / MM_PER_IN, 3), "group": "all"})
    notes = [
        f"1. OVERALL: LENGTH {fmt(overall['Y'])}, SPAN {fmt(overall['X'])}, "
        f"HEIGHT {fmt(overall['Z'])}.",
        "2. TRUE ISOMETRIC: ELEVATION +/-35.26 DEG, AZIMUTH 45 DEG OFF THE CENTERLINE.",
        "   HIGH = FROM ABOVE, LOW = FROM BELOW. BOW = FORWARD QUADRANT, QUARTER = AFT QUADRANT.",
        "3. ISOMETRIC VIEWS ARE FOR ORIENTATION; DIMENSIONS ARE ON SHEET 1.",
    ]
    sheet.title_block(plt, "GENERAL ARRANGEMENT, ISOMETRIC VIEWS", scale_label(s), commit, notes)
    return sheet


#: XMP namespace names.  These are fixed identifiers defined by the RDF, Dublin Core, XMP and
#: ccREL specifications, compared as strings and never fetched, so they stay "http".
NS_RDF = "http://www.w3.org/1999/02/22-rdf-syntax-ns#"  # DevSkim: ignore DS137138
NS_DC = "http://purl.org/dc/elements/1.1/"  # DevSkim: ignore DS137138
NS_XMP_RIGHTS = "http://ns.adobe.com/xap/1.0/rights/"  # DevSkim: ignore DS137138
NS_CC = "http://creativecommons.org/ns#"  # DevSkim: ignore DS137138


def add_xmp(png: Path) -> None:
    """Embed the CC BY-SA 4.0 licence in the PNG's XMP (root AGENTS.md section 3)."""
    from PIL import Image, PngImagePlugin  # pylint: disable=import-outside-toplevel

    xmp = ('<x:xmpmeta xmlns:x="adobe:ns:meta/"><rdf:RDF '
           f'xmlns:rdf="{NS_RDF}"><rdf:Description '
           f'xmlns:dc="{NS_DC}" '
           f'xmlns:xmpRights="{NS_XMP_RIGHTS}" '
           f'xmlns:cc="{NS_CC}">'
           '<dc:creator><rdf:Seq><rdf:li>Steve Griffing (Stab-Rabbit-coding); drawn with '
           'Claude Opus 5.5 (Anthropic)</rdf:li></rdf:Seq></dc:creator>'
           '<dc:rights><rdf:Alt><rdf:li xml:lang="x-default">CC BY-SA 4.0</rdf:li></rdf:Alt>'
           '</dc:rights><xmpRights:Marked>True</xmpRights:Marked>'
           '<cc:license rdf:resource="https://creativecommons.org/licenses/by-sa/4.0/"/>'
           '</rdf:Description></rdf:RDF></x:xmpmeta>')
    with Image.open(png) as img:
        img.load()
        info = PngImagePlugin.PngInfo()
        info.add_itxt("XML:com.adobe.xmp", xmp)
        img.save(png, pnginfo=info)


def main(argv: list[str] | None = None) -> int:
    """Build both sheets."""
    parser = argparse.ArgumentParser(
        description=__doc__.split("\n\n", 1)[0],
        epilog="Example: /usr/bin/python3 tools/gen_ga_drawings.py --dpi 300",
        formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path, default=OUT_DEFAULT, help="output folder")
    parser.add_argument("--dpi", type=float, default=300.0, help="render resolution on paper")
    parser.add_argument("--decimate", type=int, default=30_000,
                        help="render-only triangle cap per part (dimensions use full meshes)")
    parser.add_argument("--line-px", type=float, default=2.0, help="line width, render pixels")
    parser.add_argument("--blender", default=shutil.which("blender") or "blender")
    args = parser.parse_args(argv)

    import matplotlib  # pylint: disable=import-outside-toplevel

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt  # pylint: disable=import-outside-toplevel
    from matplotlib.backends.backend_pdf import PdfPages  # pylint: disable=import-outside-toplevel

    commit = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--short", "HEAD"],
                            capture_output=True, text=True, check=False).stdout.strip() or "?"
    args.out.mkdir(parents=True, exist_ok=True)
    dims: list[dict] = []
    with tempfile.TemporaryDirectory(prefix="ga_") as tmpname:
        tmp = Path(tmpname)
        parts = stage_parts(tmp)
        verts = load_vertices(parts)
        sheets = [sheet1(plt, verts, parts, tmp, args, commit, dims),
                  sheet2(plt, verts, parts, tmp, args, commit, dims)]
        pdf_path = args.out / f"{DRAWING_NO}.pdf"
        meta = {"Title": f"Serenity UAV {DRAWING_NO} general arrangement, Rev U",
                "Author": "Steve Griffing, PE(CSE); drawn with Claude Opus 5.5 (Anthropic)",
                "Subject": "License: CC BY-SA 4.0 (SPDX-License-Identifier: CC-BY-SA-4.0)",
                "Keywords": "Serenity UAV; general arrangement; issue 334"}
        with PdfPages(pdf_path, metadata=meta) as pdf:
            for i, sheet in enumerate(sheets, 1):
                pdf.savefig(sheet.fig)
                png = args.out / f"{DRAWING_NO}_sheet{i}.png"
                sheet.fig.savefig(png, dpi=150)
                add_xmp(png)
                plt.close(sheet.fig)
                print(f"[ga] wrote {png.relative_to(ROOT) if png.is_relative_to(ROOT) else png}")
        print(f"[ga] wrote {pdf_path}")
    dim_path = args.out / f"{DRAWING_NO}_dimensions.json"
    dim_path.write_text(json.dumps({
        "drawing": DRAWING_NO, "source_commit": commit,
        "parts": [p for p, _ in PARTS], "units": "mm and in, frame R2 mesh extents",
        "license": "CC BY-SA 4.0", "dimensions": dims}, indent=2) + "\n", encoding="utf-8")
    print(f"[ga] wrote {dim_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
