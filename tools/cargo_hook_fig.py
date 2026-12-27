#!/usr/bin/env python3
# License: MIT — see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""Draw the gravity cargo hook from tools/cargo_hook_fit.py: docs/figures/cargo_hook.png."""
from __future__ import annotations

import math
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import Polygon as MplPoly  # noqa: E402
from mpl_toolkits.mplot3d.art3d import Poly3DCollection  # type: ignore[import-untyped]  # noqa: E402

import cargo_hook_fit as h  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "docs/figures/cargo_hook.png"
RED, DARK, GREEN, GOLD, BLUE = "#c8291f", "#30343c", "#15924a", "#d9a636", "#1c3f94"


def fill(ax, poly, color, z, dz):
    for g in getattr(poly, "geoms", [poly]):
        xy = np.array(g.exterior.coords) + [0, dz]
        ax.add_patch(MplPoly(xy, closed=True, fc=color, ec="white", lw=0.7, zorder=z))


def hook(ax, th, dz=0.0, line=22.0, slack=False):
    arm = h.arm_outline()
    fill(ax, h.link_at(th, True), RED, 3, dz)
    fill(ax, h.place(arm, th), RED, 4, dz)
    fill(ax, h.link_at(th), DARK, 5, dz)
    fill(ax, h.place(arm, th, True), DARK, 6, dz)
    e = h.rot((0, h.A), th)
    az = h.apex_z(th)
    for x, z in ((0, 0), e, (-e[0], e[1]), (0, az)):
        ax.add_patch(plt.Circle((x, z + dz), h.PIN_D / 2, fc="#d5d8de", ec="black", lw=0.5,
                                zorder=8))
    t = np.linspace(0, 1, 40)
    wob = 2.2 * np.sin(t * 9) * t if slack else 0 * t
    ax.plot(wob, az + dz + t * line, color=GREEN, lw=2.4, zorder=2)


def knob(ax, zc):
    ax.add_patch(plt.Circle((0, zc), h.KNOB_R, fc=GOLD, ec="black", lw=0.6, zorder=1))
    ax.add_patch(plt.Rectangle((-h.NECK_R, zc - 22), 2 * h.NECK_R, 18, fc=GOLD, ec="none",
                               zorder=1))
    ax.add_patch(plt.Rectangle((-15, zc - 30), 30, 8, fc="#b9bdc6", ec="black", lw=0.6, zorder=1))


def arrow(ax, x0, z0, x1, z1):
    ax.annotate("", (x1, z1), (x0, z0), zorder=9,
                arrowprops=dict(arrowstyle="-|>", color=BLUE, lw=2))


def socket_section(ax, th):
    s, top = h.socket(), 0.0
    top = max(h.seat(float(t))["apex_z"] for t in np.linspace(h.TH_CLOSED, 41, 30)) + h.RING + 0.5
    w = h.SOCKET_WALL
    for sg in (-1, 1):
        pts = [(s["r_mouth"], 0), (s["r_bore"], s["cone_h"]), (s["r_bore"], top), (1.0, top + 1.5),
               (2.2, top + h.EYELET), (s["r_bore"] + w, top + h.EYELET),
               (s["r_bore"] + w, s["cone_h"] + 1.0), (s["r_mouth"] + w, 1.4), (22, 1.4), (22, 0)]
        ax.add_patch(MplPoly([(sg * x, z) for x, z in pts], closed=True, fc="#8fa3bf", ec="black",
                             lw=0.7, zorder=0))
    hook(ax, th, dz=h.seat(th)["pivot_z"], line=14)


def main() -> None:
    fig = plt.figure(figsize=(15, 7.2), dpi=170)
    th_n, th_b = h.theta_for(h.NECK_R), h.theta_for(h.KNOB_R)
    titles = ["1. Lower it onto the knob\n(line going slack)", "2. The knob pushes the claws open",
              "3. Tension shuts the claws\nunder the knob",
              "4. Pulled home: the socket\nblocks opening"]
    axes = [fig.add_axes((0.01 + 0.185 * i, 0.04, 0.18, 0.92)) for i in range(4)]
    for ax, t in zip(axes, titles):
        ax.set_xlim(-24, 24)
        ax.set_ylim(-62, 56)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.text(0, 56, t, fontsize=12.5, ha="center", va="top")
    tip = h.rot(h.TIP, h.TH_CLOSED)[1]
    hook(axes[0], h.TH_CLOSED, slack=True)
    slope = math.atan2(h.LEAD_DX, h.LEAD_DZ)
    knob(axes[0], tip - h.KNOB_R / math.sin(slope))
    arrow(axes[0], 15, 22, 15, 6)
    hook(axes[1], th_b, slack=True)
    knob(axes[1], h.rot(h.TIP, th_b)[1])
    arrow(axes[1], -13, -40, -21, -40)
    arrow(axes[1], 13, -40, 21, -40)
    hook(axes[2], th_n)
    ball = h.knob_z(th_n)
    knob(axes[2], ball)
    arrow(axes[2], 8, 24, 8, 40)
    arrow(axes[2], -24, -20, -17, -20)
    arrow(axes[2], 24, -20, 17, -20)
    socket_section(axes[3], th_n)
    knob(axes[3], ball + h.seat(th_n)["pivot_z"])
    axes[3].text(10, 13, "fairlead\n(section)", fontsize=9.5)
    axes[3].text(-23.5, -5, "belly skin", fontsize=9.5)
    ax3: Any = fig.add_axes((0.745, 0.04, 0.25, 0.84), projection="3d")
    light = np.array([0.4, -0.75, 0.55])
    light /= np.linalg.norm(light)
    tris, cols = [], []
    for _, c, m in h.assembly(th_n):
        tris.append(m.triangles)
        sh = 0.45 + 0.55 * np.clip(m.face_normals @ light, 0, 1)
        cols.append(np.clip(np.array(c)[None] * sh[:, None] * 1.25, 0, 1))
    pc = Poly3DCollection(np.vstack(tris), facecolors=np.vstack(cols), edgecolors="none")
    ax3.add_collection3d(pc)
    ax3.set_xlim(-22, 22)
    ax3.set_ylim(-22, 22)
    ax3.set_zlim(-36, 24)
    ax3.set_box_aspect((44, 44, 60), zoom=1.45)
    ax3.view_init(18, -58)
    ax3.axis("off")
    ax3.set_title("0.060 in stainless plates,\nfour 1/16 in pins", fontsize=12.5)
    fig.savefig(OUT)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
