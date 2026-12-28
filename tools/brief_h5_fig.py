#!/usr/bin/env python3
"""brief_h5_fig.py -- six-check sheet for Brief H5 (how the battery packs get in).

Reads docs/figures/brief_h5.json and brief_h5_fe.json (run tools/brief_h5_fe.py, then
tools/brief_h5_pack_access.py, first) and sections of the published
forward hull; writes docs/figures/brief_h5_six_checks.png.  About 20 s.

Run:     python3 tools/brief_h5_fig.py
Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP
AI note: Written by Claude Opus 5.6 (Anthropic) under the author's direction, 2026-12-27.
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""
import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import trimesh  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

import brief_h5_pack_access as b  # noqa: E402

IN = 25.4
RED, GRN, BLU, ORG, GRY = "#b03a2e", "#2e7d4f", "#2b5c8a", "#c77d0a", "#777777"
HATCH = {"facecolor": GRN, "alpha": 0.25, "edgecolor": GRN}


def rect(a, x0, x1, y0, y1, label="", dy=0.0, size=8.5, **kw):
    a.add_patch(Rectangle((x0 / IN, y0 / IN), (x1 - x0) / IN, (y1 - y0) / IN, **kw))
    if label:
        a.text((x0 + x1) / 2 / IN, (y0 + y1) / 2 / IN + dy, label, ha="center", va="center",
               fontsize=size)


def outline(a, hull, normal, at, cols, lim=None):
    sec = hull.section(normal, at)
    for e in sec.discrete:
        if lim is None or (e[:, 1].min() < lim):
            a.plot(e[:, cols[0]] / IN, e[:, cols[1]] / IN, color="#333", lw=0.8)


def arrow(a, p, q, color, lw=2.5):
    a.annotate("", (q[0] / IN, q[1] / IN), (p[0] / IN, p[1] / IN),
               arrowprops={"arrowstyle": "-|>", "color": color, "lw": lw})


def main() -> None:
    r = json.loads(b.OUT.read_text(encoding="utf-8"))
    hull = trimesh.load(b.HULL)
    x0, x1, y0, y1 = b.HATCHES["one"]
    fig, ax = plt.subplots(2, 3, figsize=(21, 13))
    for a, t in zip(ax.flat, (
            "1  Statics and dynamics: crash loads on the opened hull (side view)",
            "2  Function: how a pack gets in (section 0.7 in port of center)",
            "3  Structural integrity: crash stress beside the opening (finite element)",
            "4  Interactions: everything on the roof (plan view)",
            "5  Weight and balance: CG against the hover window",
            "6  Canonical shape: roof line 0.7 in port of center")):
        a.set_title(t, loc="left", fontsize=11, fontweight="bold")
    # 1
    a = ax[0, 0]
    outline(a, hull, [1, 0, 0], [17.4, 0, 0], (1, 2))
    rect(a, 172, 292, 171, 210, "packs 1.44 lbm (653 g)", facecolor=ORG, alpha=0.35)
    rect(a, y0, y1, 212, 262, "", **HATCH)
    row = next(c for c in r["crash"] if c["y"] == 252)
    arrow(a, (90, 330), (90, 262), RED, 3)
    a.text(100 / IN, 305 / IN, f"shear at Y 9.9 in: {row['shear_N'] / b.LBF:.0f} lbf "
           f"({row['shear_N']:.0f} N)\nmoment: {row['moment_Nm'] * 8.8507:.0f} lbf-in "
           f"({row['moment_Nm']:.0f} N-m)\nside twist: {row['torque_Nm'] * 8.8507:.0f} lbf-in "
           f"({row['torque_Nm']:.0f} N-m)", color=RED, fontsize=10, va="center")
    arrow(a, (252, 130), (252, 168), BLU, 3)
    a.text(262 / IN, 118 / IN, "hull reaction, equal and\nopposite, at Y 9.9 in (252 mm)",
           color=BLU, fontsize=10, va="center", bbox={"facecolor": "white", "lw": 0, "pad": 1})
    a.set_xlim(-10 / IN, 440 / IN)
    a.set_ylim(70 / IN, 340 / IN)
    # 2
    a = ax[0, 1]
    outline(a, hull, [1, 0, 0], [17.4, 0, 0], (1, 2))
    rect(a, 173, 289, 172, 210, "pack", facecolor=ORG, alpha=0.4)
    rect(a, 173, 289, 272, 310, "pack, straight lift", facecolor=GRN, alpha=0.25)
    arrow(a, (231, 212), (231, 270), GRN, 3)
    a.text(300 / IN, 292 / IN, "X1, X2: up through the roof", color=GRN, fontsize=11)
    for n, v in b.BOXES.items():
        rect(a, v[2], v[3], v[4], v[5], "", facecolor=RED, alpha=0.35, edgecolor=RED)
    a.text(330 / IN, 184 / IN, "FE power", fontsize=9)
    a.text(379 / IN, 196 / IN, "FE logic", fontsize=9)
    a.plot([356 / IN, 356 / IN], [40 / IN, 190 / IN], color=RED, ls="--", lw=2)
    arrow(a, (356, 190), (296, 190), RED, 2.5)
    a.text(300 / IN, 48 / IN, "X3: belly panel, winch, FE power, FE logic,\n"
           "RCS gateway and one flight node out first",
           color=RED, fontsize=11, ha="right")
    a.set_xlim(100 / IN, 440 / IN)
    a.set_ylim(35 / IN, 330 / IN)
    # 3
    a = ax[0, 2]
    fe = json.loads(b.OUT.with_name("brief_h5_fe.json").read_text(encoding="utf-8"))
    names = [("closed+", "roof closed (X3, X4)"), ("full+", "both packs wide, no frame"),
             ("full_frame+", "both wide, frame, loose hatch"),
             ("full_keyed+", "both wide, frame, keyed (X2)"),
             ("one_frame+", "one pack wide, frame (X1)")]
    for i, (k, _n) in enumerate(names):
        for d, (c, col) in enumerate((("down", GRN), ("side", BLU), ("nose_on", ORG))):
            psi = fe[k][c]["p995"] * 145.038
            a.barh(-i + 0.27 - 0.27 * d, psi, color=col, height=0.25,
                   label={"down": "down", "side": "side", "nose_on": "nose-on, no bow crush"}[c]
                   if i == 0 else None)
            a.text(psi + 200, -i + 0.27 - 0.27 * d, f"{psi:,.0f}", va="center", fontsize=9)
    lim = b.S_ALLOW * 145.038
    a.axvline(lim, color="#222", ls="--")
    a.text(lim + 200, -4.75, f"allowable {lim:,.0f} psi (43 MPa,\nREF-MAT-019 halved)",
           fontsize=9.5)
    a.set_yticks([-i for i in range(5)], [n for _k, n in names], fontsize=10)
    a.set_xlim(0, 29500)
    a.set_ylim(-5.0, 0.6)
    a.legend(loc="lower right", fontsize=9.5)
    a.set_xlabel("stress that 99.5 % of the material beside the opening stays under, psi; "
                 "79.4 g x 1.5", fontsize=9.5)
    # 4
    a = ax[1, 0]
    outline(a, hull, [0, 0, 1], [0, 0, 210.0], (1, 0))
    rect(a, y0, y1, x0, x1, "HATCH X1\n1.6 x 4.9 in", **HATCH)
    rect(a, 173, 289, -34.8, -0.8, "second pack, under the roof", fill=False, edgecolor=ORG,
         ls="--")
    arrow(a, (281, -26), (281, 14), ORG, 2)
    rect(a, 157, 170.5, -28, 28, "", facecolor=RED, alpha=0.4)
    a.text(150 / IN, -72 / IN, "arming plug, moved forward", color=RED, fontsize=9, ha="center")
    rect(a, 159, 193, -15, 15, "", fill=False, edgecolor=RED, ls=":")
    rect(a, 60, 137, -27, 27, "Bay A hatch", facecolor=BLU, alpha=0.25)
    for s in (-1, 1):
        a.add_patch(plt.Circle((411.7 / IN, s * 30 / IN), 18 / IN, color=BLU, alpha=0.3))
        a.plot([120 / IN, 434 / IN], [s * 52 / IN] * 2, color=ORG, lw=2)
    for s in (-1, 1):
        a.text(411.7 / IN, s * 30 / IN, "GNSS\ncup", ha="center", va="center", fontsize=8)
    a.plot([156 / IN, 434 / IN], [0, 0], color=ORG, lw=1.2, ls=":")
    a.text(230 / IN, 66 / IN, "49 MHz wires on the flanks (WBS 2026-06-22)", fontsize=9,
           ha="center", color=ORG)
    a.text(345 / IN, 5 / IN, "old centerline wire", fontsize=8, color=ORG, ha="center")
    rect(a, 296, 316, -2, 2, "", facecolor="k")
    a.text(303 / IN, -20 / IN, "antenna fin, booked\nhere: move aft", fontsize=8.5,
           va="center")
    a.set_xlim(40 / IN, 440 / IN)
    a.set_ylim(-80 / IN, 80 / IN)
    a.set_ylabel("starboard  -   in   +  port")
    # 5
    a = ax[1, 1]
    a.axvspan(1.274 / IN, 2.719 / IN, color=GRN, alpha=0.12)
    a.axvspan(1.274 / IN, 1.529 / IN, color=GRN, alpha=0.25)
    cases = [("today", "today"), ("X1", "X1 one pack wide"), ("X2", "X2 both wide, keyed"),
             ("X3", "X3 boxes out"), ("X4", "X4 packs stay in")]
    tags = [("alone", "o", "k", "ledger as it stands"),
            ("with Theme A cuts", "s", BLU, "with Theme A's cuts (PR 362)")]
    for i, (k, n) in enumerate(cases):
        for t, m, c, lab in tags:
            a.plot(r["balance"][k][t]["aft_mm"] / IN, -i, m, color=c, ms=9,
                   label=lab if i == 0 else None)
        dm = r["balance"][k]["dm_g"]
        a.text(0.12, -i, f"{dm / 28.3495:+.1f} oz ({dm:+.0f} g)", va="center", fontsize=10)
    a.set_yticks([-i for i in range(5)], [n for _k, n in cases], fontsize=10)
    a.set_xlim(0.02, 0.165)
    a.set_ylim(-5.0, 1.0)
    a.text(0.022, 0.62, "hover window: dark 60 to 100 % throttle, light 80 to 100 %", fontsize=9.5)
    a.set_xlabel("CG aft of the tilt pivot, in")
    a.legend(loc="lower center", ncol=2, fontsize=9)
    # 6
    a = ax[1, 2]
    ys = np.arange(60.0, 430.0)
    o = np.c_[np.full(len(ys), 17.4), ys + 0.013, np.full(len(ys), 300.0)]
    loc, ray, _ = hull.ray.intersects_location(o, np.tile([0.0, 0.0, -1.0], (len(o), 1)))
    z = np.full(len(ys), -np.inf)
    np.maximum.at(z, ray, loc[:, 2])
    a.plot(ys / IN, z / IN, color="#333", lw=2)
    for lo, hi, n, c in ((60, 137, "Bay A hatch", BLU), (157, 171, "plug", RED),
                         (171, 296, "pack hatch", GRN)):
        k = (ys >= lo) & (ys <= hi)
        a.plot(ys[k] / IN, z[k] / IN, color=c, lw=6, alpha=0.6)
        a.text((lo + hi) / 2 / IN, z[k].mean() / IN + 0.45, n, color=c, ha="center",
               fontsize=11)
    a.text(60 / IN, 6.4, "The panels carry the roof surface itself: no change in shape.\n"
           "New: a seam line and two flush fastener heads at Y 11.4 in (290 mm).", fontsize=10.5)
    a.set_ylim(6, 12.5)
    for a in (ax[0, 0], ax[0, 1], ax[1, 0], ax[1, 2]):
        a.set_aspect("equal")
        a.set_xlabel("station aft of the nose, in")
    fig.suptitle("Brief H5 - How do the battery packs get in?  Analytical, unreviewed - "
                 "ENGINEERING REVIEW REQUIRED", fontsize=13)
    fig.tight_layout()
    fig.savefig(b.OUT.with_name("brief_h5_six_checks.png"), dpi=110)


if __name__ == "__main__":
    main()
