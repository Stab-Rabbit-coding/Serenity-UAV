#!/usr/bin/env python3
# flake8: noqa: E501,E114,E116
"""brief_h6_antenna_fig.py -- the candidate TACCO antenna stations drawn on the forward hull.

Draws the published forward hull (head_cargo_shell24_2mm_merged_hatch.stl, unpack the tarball first)
as a shaded point-cloud projection in two views, top and port side, and overlays the stations of
Brief H6 (docs/THEME_H_DECISION_BRIEFS.md): the existing dorsal antenna fin, a lengthened fin, the
915 MHz patch inside the roof, the canonical spine row and the hatch-side spines.

Only the forward hull (Y 0 to 435 mm) is in the picture.  The tail-end stations lie aft of it and
are shown as arrows only.  Boxes are envelopes, not antenna drawings.

Usage:   python3 tools/brief_h6_antenna_fig.py [OUT.png]   (about 1 min)
Units:   mm in the hull frame (X port, Y aft, Z up); labels are inches first, mm in parentheses.
Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP
AI note: Written by Claude (model: Claude Sonnet 5.5, Anthropic) under the author's
         direction, 2026-12-28, per AGENTS.md section 3 AI attribution.
         ENGINEERING REVIEW REQUIRED.
License: MIT (SPDX-License-Identifier: MIT)
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import matplotlib
import numpy as np
import trimesh
from scipy import ndimage

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

REPO = Path(__file__).resolve().parents[1]
HULL = REPO / "airframe" / "stls" / "fuselage" / "head_cargo_shell24_2mm_merged_hatch.stl"
FIN_BASE_Z = 240.0   # roof crown at Y 340 (measured on the hull, mm)
FIN = (20.0, 4.0, 35.0)           # dorsal_antenna_fin.stl bounds X, Y, Z (mm)
FIN_Y = 330.0                      # aft of the spine row and of Y 320 (brief H5 rule)
PATCH = (88.0, 40.0, 6.2)          # Ezurio FlexPIFA 902-928 MHz: X, Y, Z (datasheet v3.0), long axis across
PATCH_Y = 328.0                    # under the roof between the spine row and the GNSS cups (Y 393+);
                                   # the 88 mm side cannot lie along Y: 328 + 88 reaches the cups
DIPOLE_H = 110.0                   # Taoglas GW.71.5153 standing height, ASSUMED (datasheet not scaled)
BIG_FIN = (4.0, 90.0, 45.0)        # lengthened fin to carry a flat 88 mm patch on its face
COLORS = {"F": "#d35400", "G": "#8e44ad", "E": "#0e8a8a", "A": "#c0392b", "B": "#2471a3", "C": "#1e8449", "S": "#b7950b", "H": "#7d3c98"}


def shade(points: np.ndarray, normals: np.ndarray, axes: tuple[int, int, int], res: float,
          lo: tuple[float, float], hi: tuple[float, float]) -> np.ndarray:
    """Z-buffer a point cloud looking down the third axis (toward -axis), lit from one corner."""
    ua, va, da = axes
    nu, nv = int((hi[0] - lo[0]) / res), int((hi[1] - lo[1]) / res)
    iu = ((points[:, ua] - lo[0]) / res).astype(int)
    iv = ((points[:, va] - lo[1]) / res).astype(int)
    ok = (iu >= 0) & (iu < nu) & (iv >= 0) & (iv < nv)
    light = np.array([0.4, 0.5, 0.77])
    lum = np.clip(normals @ light, 0, 1) * 0.7 + 0.3
    u, v, d, lm = iu[ok], iv[ok], points[ok][:, da], lum[ok]
    order = np.lexsort((d, v, u))           # by cell, nearest point last
    u, v, lm = u[order], v[order], lm[order]
    img = np.full((nu, nv), np.nan)
    img[u, v] = lm                           # last write per cell wins: the nearest point
    valid = ~np.isnan(img)
    grown = ndimage.grey_dilation(np.where(valid, img, 0.0), size=5)
    near = ndimage.uniform_filter(valid.astype(float), size=7) > 0.5      # close pinholes only
    img = np.where(valid, img, np.where(near, grown, np.nan))
    return img.T


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                 epilog="example: python3 tools/brief_h6_antenna_fig.py out.png")
    ap.add_argument("out", nargs="?", type=Path,
                    default=REPO / "docs" / "figures" / "brief_h6_antennas.png")
    out = ap.parse_args().out
    mesh = trimesh.load(HULL, force="mesh")
    pts, face = trimesh.sample.sample_surface(mesh, 6_000_000)
    nrm = mesh.face_normals[face]
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(11, 12), gridspec_kw={"height_ratios": [1.5, 1]})

    # top view: X across, Y down the page (nose at the bottom of the picture is Y 0)
    img = shade(pts, nrm, (0, 1, 2), 0.8, (-100, 0), (100, 440))
    a1.imshow(img, origin="lower", extent=[-100, 100, 0, 440], cmap="gray", vmin=0, vmax=1)
    a1.set_title("Top view of the forward hull (nose at the bottom, Y aft up the page)")
    a1.set_xlabel("X, mm (port +)")
    a1.set_ylabel("Y, mm (aft +)")
    # 49 MHz wire runs (E): flank posts at 120 mm from the nose (WBS rcrs49_wire_post), wire aft
    ys = np.arange(120, 436, 12.0)
    hw = [np.abs(pts[(pts[:, 1] >= y) & (pts[:, 1] < y + 3) & (pts[:, 2] > 190) & (pts[:, 2] < 260), 0]).max()
          for y in ys]
    for sx in (-1, 1):
        a1.plot(sx * (np.array(hw) - 1.5), ys, color=COLORS["E"], lw=1.6, ls="--", zorder=5)
        a1.scatter([sx * (hw[0] - 1.5)], [120], s=45, c=COLORS["E"], marker="s", zorder=7)
    a1.text(0, 112, "E", color=COLORS["E"], fontsize=9, ha="center")
    # canonical spine row S (measured on the hull: arc Y 295-315, +-45 mm, about 4 mm tall)
    xs = np.linspace(-45, 45, 11)
    a1.scatter(xs, 300 + 15 * (xs / 45) ** 2, s=22, c=COLORS["S"], marker="^", zorder=5)
    a1.text(50, 306, "S", color=COLORS["S"], fontsize=8, va="center")
    # F: two socket antennas on the spine row (free-space quarter wave, computed: 915 MHz 82 mm, 2.4 GHz 31 mm, 5.5 GHz 14 mm)
    for fx, fy in ((-50.0, 97.0), (50.0, 97.0)):
        a1.scatter([fx], [fy], s=40, c=COLORS["F"], marker="o", zorder=8)
        a1.plot([fx, fx], [fy, fy + 82], color=COLORS["F"], lw=4, zorder=8)
    a1.text(-62, 97, "F", color=COLORS["F"], fontsize=9, ha="center")
    # G: port nose probes (positions read from the hull mesh)
    for zlo, zhi in ((199, 206), (194, 200)):
        sel = pts[(pts[:, 0] > 0) & (pts[:, 1] < 56) & (pts[:, 2] > zlo) & (pts[:, 2] < zhi)]
        if len(sel):
            a1.plot([np.median(sel[:, 0])] * 2, [sel[:, 1].min(), sel[:, 1].max()], color=COLORS["G"], lw=3, zorder=8)
    a1.text(30, 30, "G", color=COLORS["G"], fontsize=9)
    # hatch-side spines H (about 14 mm of rise)
    for sx in (-1, 1):
        a1.add_patch(Rectangle((sx * 50 - 8, 84), 16, 26, fill=False, ec=COLORS["H"], lw=1.6))
    a1.text(-62, 112, "H", color=COLORS["H"], fontsize=8)
    # existing fin
    a1.add_patch(Rectangle((-FIN[0] / 2, FIN_Y), FIN[0], FIN[1], fc=COLORS["A"], ec="k", zorder=6))
    a1.text(14, FIN_Y, "A", color=COLORS["A"], fontsize=8)
    # lengthened fin
    a1.add_patch(Rectangle((-BIG_FIN[0] / 2, FIN_Y + 8), BIG_FIN[0], BIG_FIN[1], fc="none",
                           ec=COLORS["A"], ls="--", lw=1.6, zorder=6))
    a1.text(12, FIN_Y + 55, "A2", color=COLORS["A"],
            fontsize=8)
    # inside patch
    a1.add_patch(Rectangle((-PATCH[0] / 2, PATCH_Y), PATCH[0], PATCH[1], fill=False, ec=COLORS["B"],
                           lw=2, ls=":", zorder=6))
    a1.text(-44, PATCH_Y + 44, "B",
            color=COLORS["B"], fontsize=8)
    # tail-end stations
    a1.annotate("C", xy=(0, 438), xytext=(-45, 425),
                color=COLORS["C"], fontsize=8, arrowprops={"arrowstyle": "->", "color": COLORS["C"]})
    # GNSS cups
    a1.add_patch(Rectangle((-60, 393), 120, 38, fill=False, ec="0.5", lw=1, ls="-."))
    a1.text(62, 400, "GNSS", color="0.4", fontsize=7, va="center")
    # hatch
    a1.add_patch(Rectangle((-27, 60), 54, 77, fill=False, ec="w", lw=1))
    a1.text(0, 98, "pack hatch\n(no antenna)", color="w", fontsize=7, ha="center")
    a1.set_xlim(-100, 100)
    a1.set_ylim(0, 445)

    # port side view: Y across, Z up
    img2 = shade(pts, nrm, (1, 2, 0), 0.8, (0, 60), (440, 290))
    a2.imshow(img2, origin="lower", extent=[0, 440, 60, 290], cmap="gray", vmin=0, vmax=1)
    a2.set_title("Port side view (X toward the viewer), nose left")
    a2.set_xlabel("Y, mm (aft +)")
    a2.set_ylabel("Z, mm (up +)")
    a2.add_patch(Rectangle((FIN_Y - FIN[1] / 2, FIN_BASE_Z), FIN[1], FIN[2], fc=COLORS["A"], ec="k"))
    a2.add_patch(Rectangle((FIN_Y + 6, FIN_BASE_Z - 5), BIG_FIN[1], BIG_FIN[2] + 5, fill=False,
                           ec=COLORS["A"], ls="--", lw=1.6))
    a2.add_patch(Rectangle((PATCH_Y, 238 - PATCH[2]), PATCH[1], PATCH[2], fill=False, ec=COLORS["B"],
                           ls=":", lw=2))
    a2.plot([120, 435], [217.4, 217.4], color=COLORS["E"], ls="--", lw=1.6)
    a2.scatter([120], [217.4], s=45, c=COLORS["E"], marker="s", zorder=7)
    a2.text(125, 224, "E 49 MHz wire (height ASSUMED: widest point)", color=COLORS["E"], fontsize=8)
    for L_, lab in ((82, "915"), (31, "2.4"), (14, "5")):
        pass
    a2.plot([97, 97 + 82], [252, 252], color=COLORS["F"], lw=3)
    a2.text(60, 272, "F 915 MHz spine, 82 mm, horizontal aft", color=COLORS["F"], fontsize=7)
    a2.plot([5, 52], [203, 203], color=COLORS["G"], lw=3)
    a2.plot([5, 52], [197, 197], color=COLORS["G"], lw=3)
    a2.text(8, 212, "G port probes", color=COLORS["G"], fontsize=8)
    a2.text(FIN_Y - 20, FIN_BASE_Z + 48, "A / A2", color=COLORS["A"], fontsize=8)
    a2.text(PATCH_Y, 205, "B", color=COLORS["B"], fontsize=8)
    a2.set_xlim(0, 445)
    a2.set_ylim(60, 340)
    fig.text(0.01, 0.045, "A existing dorsal fin 0.79 x 0.16 x 1.38 in (20 x 4 x 35 mm), Y 13.0 in.  "
             "A2 lengthened fin, 3.5 in (90 mm) long, to carry the patch.\nB 915 MHz patch inside the roof, "
             "3.5 x 1.6 x 0.24 in (88 x 40 x 6.2 mm), long side across the hull; clearance NOT checked.  C tail-end stations aft of Y 17.2 in "
             "(436 mm).\nE 49 MHz wire runs, port and starboard, post at 4.7 in (120 mm) from the nose, wire aft; shoulder height is not yet set (WBS).\nS canonical spine row, about 0.16 in (4 mm) tall.  H hatch-side spines, about 0.55 in (14 mm).",
             fontsize=8)
    fig.text(0.01, 0.125, "F socket antennas on the port and starboard spines beside the hatch (X +-2.0 in, Y 3.8 in, from a height scan).\n (lengths are free-space quarter waves, computed, not tuned).  "
             "G the two thin port nose probes, positions read from the hull mesh.", fontsize=8)
    fig.text(0.01, 0.005, "ENGINEERING REVIEW REQUIRED. Envelopes only; the tail-end stations lie aft of this hull. "
             "Fin height above the roof crown 1.38 in (35 mm).", fontsize=7)
    fig.tight_layout(rect=(0, 0.15, 1, 1))
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=90)
    print("wrote", out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
