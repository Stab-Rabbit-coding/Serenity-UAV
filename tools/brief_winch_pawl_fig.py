#!/usr/bin/env python3
"""brief_winch_pawl_fig.py -- figures for Brief S7-PAWL, from brief_winch_pawl.py.

Writes docs/figures/brief_s7_pawl_options.png, _layout.png and _checks.png.
Usage: python3 tools/brief_winch_pawl_fig.py

Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP
AI note: Written by Claude (Anthropic) under the author's direction, 2026-12-26.
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""

from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

import brief_winch_pawl as b  # noqa: E402
import winch_hardware_sizing as hw  # noqa: E402

IN, LBF = b.IN, b.LBF
F = b.UNDERCUT                                   # option C locking face
STAMP = "Analytical, unreviewed. ENGINEERING REVIEW REQUIRED."
BLUE, RED, GREEN, GRAY, GOLD = "#2f6db5", "#c0392b", "#3a9a5a", "#8a8a8a", "#d08a1e"


def poly(ax, p, color, label=None, alpha=0.35, ls="-"):
    for i, q in enumerate(getattr(p, "geoms", [p])):
        xy = np.array(q.exterior.coords) / IN
        ax.fill(xy[:, 0], xy[:, 1], fc=color, alpha=alpha, ec="none")
        ax.plot(xy[:, 0], xy[:, 1], color=color, lw=1.2, ls=ls, label=label if i == 0 else None)


def rect(ax, x0, x1, y0, y1, color, label=None, alpha=0.35):
    ax.add_patch(Rectangle((x0 / IN, y0 / IN), (x1 - x0) / IN, (y1 - y0) / IN, fc=color, ec=color,
                           alpha=alpha, label=label))


def arrow(ax, tail, tip, text, color=RED, at=None):
    ax.annotate("", np.array(tip) / IN, np.array(tail) / IN,
                arrowprops={"arrowstyle": "-|>", "color": color, "lw": 2})
    ax.annotate(text, np.array(at if at is not None else tip) / IN, fontsize=8, color=color)


def options() -> None:
    """Torque path of each option as a block diagram."""
    fg, axs = plt.subplots(3, 2, figsize=(13, 10.5))
    L = b.loads()
    rows = {
        "A  As specified: two devices, torques add": (
            ["servo", "hub clutch\n0.53 lbf-in", "drum + ring", "LINE"],
            "cam-out pawl\n0.73 lbf-in", 2),
        "B  Shared: two lighter devices, torques add": (
            ["servo", "hub clutch\n0.44 lbf-in", "drum + ring", "LINE"],
            "cam-out pawl\n0.29 lbf-in", 2),
        "C  One FLAT clutch, two springs; pawl only locks": (
            ["servo", "sleeve + ring", "flat clutch\nsheds at 1.80 lbf", "drum", "LINE"],
            "locking pawl", 1),
        "D  C's clutch, no pawl, no solenoid": (
            ["servo gears\nmust hold", "sleeve", "flat clutch\nsheds at 1.80 lbf", "drum", "LINE"],
            "", 1),
        "E  One TOOTHED clutch, pawl only locks": (
            ["servo", "sleeve + ring", "toothed clutch\nsheds at 1.80 lbf", "drum", "LINE"],
            "locking pawl", 1)}
    axs[2, 1].axis("off")
    for ax, (k, (blocks, pawl, at)) in zip(axs.flat, rows.items()):
        n = len(blocks)
        for i, t in enumerate(blocks):
            c = GOLD if "clutch" in t else (BLUE if t != "LINE" else GRAY)
            ax.add_patch(Rectangle((i * 1.3, 0), 1.05, 0.7, fc=c, alpha=0.35, ec=c))
            ax.text(i * 1.3 + 0.525, 0.35, t, ha="center", va="center", fontsize=9)
            if i < n - 1:
                ax.annotate("", (i * 1.3 + 1.3, 0.35), (i * 1.3 + 1.05, 0.35),
                            arrowprops={"arrowstyle": "<->"})
        if pawl:
            ax.add_patch(Rectangle((at * 1.3, -1.2), 1.05, 0.6, fc=RED, alpha=0.3, ec=RED))
            ax.text(at * 1.3 + 0.525, -0.9, pawl, ha="center", va="center", fontsize=9)
            ax.annotate("", (at * 1.3 + 0.525, 0), (at * 1.3 + 0.525, -0.6),
                        arrowprops={"arrowstyle": "-|>", "color": RED})
        r = L[k[0]]
        ax.text(0, -1.75, f"Sheds at {b.lb(r['nom'])}; band {r['lo'] / LBF:.2f} to "
                f"{r['hi'] / LBF:.2f} lbf; "
                + (f"one spring broken: {b.one_spring(k[0], 0.7) / LBF:.2f} lbf"
                   if k[0] in "CD" else
                   f"clutch lost: {b.one_left(k[0], 0.7)[0] / LBF:.2f} lbf"), fontsize=9.5)
        ax.set_title(k, loc="left", fontweight="bold", fontsize=10.5)
        ax.set(xlim=(-0.1, 6.5), ylim=(-2, 0.9))
        ax.axis("off")
    fg.suptitle("Brief S7-PAWL: what the line has to overcome to shed, servo stopped, pawl in.  "
                + STAMP, fontsize=10.5)
    fg.tight_layout()
    fg.savefig(b.FIG_DIR / "brief_s7_pawl_options.png", dpi=110)
    plt.close(fg)


def side(ax, lifted: bool) -> None:
    lift = b.engagement(F)[1] + 1.5
    poly(ax, b.ring_poly(F), BLUE, "ratchet ring, keyed to the sleeve")
    poly(ax, b.pawl_poly(F), RED, "pawl, seated")
    if lifted:
        poly(ax, b.swing(b.pawl_poly(F), lift), RED, "pawl, lifted for pay-out", 0.08, "--")
    ys = max(c[0] for c in b._arm_back())
    rect(ax, b.SOL_FACE_Y, b.SOL_FACE_Y + 24, b.SOL_Z - 6, b.SOL_Z + 6, GOLD, "solenoid envelope")
    rect(ax, ys, ys + 8.7, b.SPRING_Z - 2.29, b.SPRING_Z + 2.29, GREEN, "pawl spring")
    rect(ax, -3.5, 12, 16, 17, "k", "keeper bar", 0.6)
    rect(ax, 17.0, 19.5, b.SOL_Z - 2, b.SOL_Z + 2, "k", "pull lug, to the plunger", 0.3)
    ax.plot(b.PIVOT[0] / IN, b.PIVOT[1] / IN, "k+", ms=10)
    ax.set(aspect="equal", xlabel="aft of axle, in", ylabel="above axle, in")


def axial(ax) -> None:
    """Option C stack along the axle."""
    for x0, x1, r, c, t in (
            (-14, -11, 15, GOLD, "ring"), (-10.99, -10.21, 12.8, RED, ""),
            (-10.2, -8, 13, BLUE, ""), (-8, 6, 10, BLUE, "drum"), (6, 8, 13, BLUE, ""),
            (8, 8.5, 12, RED, ""), (8.5, 10.5, 8, GREEN, "two springs"),
            (10.5, 13.5, 9, GOLD, ""), (13.6, 18.9, 8, GOLD, "coupler")):
        for s in (1, -1):
            rect(ax, x0, x1, min(5 * s, r * s), max(5 * s, r * s), c)
        if t:
            ax.text((x0 + x1) / 2 / IN, {"ring": 16.0, "two springs": 14.0}.get(t, 11.2) / IN,
                    t, ha="center", fontsize=8)
    for s in (1, -1):
        rect(ax, -14, 13.5, min(4 * s, 5 * s), max(4 * s, 5 * s), GOLD, alpha=0.8)
    ax.annotate("clutch linings", (-10.6 / IN, -12.5 / IN), (-7 / IN, -17 / IN), fontsize=8,
                color=RED,
                arrowprops={"arrowstyle": "->", "color": RED})
    rect(ax, -28, 30, -2, 2, "k", alpha=0.2)
    rect(ax, -24, -14.5, -30, 8, GRAY, alpha=0.2)
    rect(ax, 19, 25, -30, 8, GRAY, alpha=0.2)
    ax.text(-19 / IN, -20 / IN, "pedestal", ha="center", fontsize=8)
    ax.text(22 / IN, -20 / IN, "pedestal", ha="center", fontsize=8)
    ax.annotate("", (8.2 / IN, -11.8 / IN), (3 / IN, -16.5 / IN),
                arrowprops={"arrowstyle": "->", "color": RED})
    ax.text(9.5 / IN, -11.8 / IN, "drive plate", ha="left", fontsize=8)
    ax.set(aspect="equal", xlabel="along axle, in (part frame, port +)", ylabel="in",
           xlim=(-1.15, 1.25), ylim=(-1.2, 0.8))


def layout() -> None:
    fg, (a1, a2) = plt.subplots(1, 2, figsize=(15, 7))
    side(a1, True)
    a1.legend(fontsize=7, loc="upper center", bbox_to_anchor=(0.5, -0.13), ncol=3)
    a1.set(xlim=(-0.7, 2.0), ylim=(-1.0, 0.85))
    a1.set_title("Side view: nose drops into the teeth, arm clears the tips", fontsize=10)
    axial(a2)
    a2.set_title("Along the axle: gold turns with the servo and is locked by the pawl;\n"
                 "blue is the drum; the red faces slip", fontsize=10)
    fg.suptitle("Option C layout, drawn from the checked solids.  " + STAMP, fontsize=10.5)
    fg.tight_layout()
    fg.savefig(b.FIG_DIR / "brief_s7_pawl_layout.png", dpi=110)
    plt.close(fg)


def checks() -> None:
    fg, ax = plt.subplots(2, 3, figsize=(18, 11))
    L = b.loads()
    ex, need = b.excess_lift() / LBF, b.PAYLOAD_G / 1000 * b.G0 * b.SLUNG_G / LBF
    # 1 statics: free body of the ring and pawl
    a = ax[0, 0]
    side(a, False)
    er, et = b.frame()
    c = np.array(b.uv(b.R_MID, 0.0))
    t = b.T_SHED * 1000 / b.R_MID
    arrow(a, c, c + et * 13, f"tooth on pawl {b.lb(t)}", at=(21.5, 9.5))
    p = np.array(b.PIVOT)
    arrow(a, p, p - et * 9, "", "k")
    a.annotate(f"pivot {b.lb(t)}", (p + [2.0, 2.5]) / IN, fontsize=8)
    arrow(a, (-10.3, 0), (-10.3, -20), f"line {b.lb(hw.SHED_N)}", BLUE, at=(-17.5, -23))
    a.annotate("clutch slips at\n0.73 lbf-in\n(0.082 N-m)", (-7 / IN, -2 / IN), fontsize=8)
    a.set(xlim=(-0.75, 1.95), ylim=(-1.0, 0.85))
    a.set_title("1  Statics: option C at the shed point", loc="left", fontweight="bold")
    # 2 function
    a = ax[0, 1]
    for i, k in enumerate("ABCDE"):
        r = L[k]
        lo, hi, nom = r["lo"] / LBF, r["hi"] / LBF, r["nom"] / LBF
        good = r["payout_lo"] >= need * LBF
        a.barh(4 - i, hi - lo, left=lo, alpha=0.6,
               color=RED if hi > ex else GREEN if good else GOLD)
        a.plot(nom, 4 - i, "k|", ms=18)
        a.plot(r["payout_lo"] / LBF, 4 - i - 0.32, "v", color=BLUE)
        a.plot(r["after_lo"] / LBF, 4 - i, "x", color="k")
    a.axvline(need / b.SLUNG_G, color="k", ls=":")
    a.text(need / b.SLUNG_G, 4.62, "8 oz, 1 g", fontsize=8, ha="right")
    a.axvline(need, color="k", ls="--")
    a.axvline(ex, color=RED, ls="--")
    a.axvline(hw.SHED_N / LBF, color=GRAY, ls=":")
    a.text(need, 4.62, "2.5 g", fontsize=8, ha="right")
    a.text(ex, 4.62, "excess lift", fontsize=8, color=RED)
    a.text(hw.SHED_N / LBF, 4.62, "1.80 set point", fontsize=8)
    a.set_yticks([4, 3, 2, 1, 0], list("ABCDE"))
    a.set(xlabel="shed tension, lbf.  Blue: lowest, paying out.  X: lowest drag once slipping",
          xlim=(0, 5), ylim=(-0.6, 4.85))
    a.set_title("2  Function: shed band, friction +/-30 %", loc="left", fontweight="bold")
    # 3 structure
    a = ax[0, 2]
    st = b.strength()
    fs = {f"{n}, {k}": st[k][key] for k in ("servo stall", "shed, high")
          for n, key in (("pawl arm", "arm"), ("ring tooth", "tooth"))}
    a.barh(list(fs), list(fs.values()), color=GREEN)
    a.axvline(4, color="k", ls="--")
    a.text(4.1, 0.5, "required 4", fontsize=8)
    for i, v in enumerate(fs.values()):
        a.text(v, i, f" {v:.1f}", va="center")
    a.set(xlabel="factor of safety, PA12-CF printed flat (X-Y); impact not included", xlim=(0, 30))
    a.set_title("3  Structure: servo stall reaches the tooth in C and E only",
                loc="left", fontweight="bold", fontsize=9)
    # 4 mechanism
    a = ax[1, 0]
    s = b.solids(kind="C")
    for n, col in (("pedestal", GRAY), ("drum", GRAY), ("ring", BLUE), ("solenoid", GOLD),
                   ("pawl", RED), ("coupler", GOLD), ("keeper bar", "k")):
        near, far = s[n].bounds
        rect(a, -far[0], -near[0], near[1], far[1], col, n, 0.18)
    rect(a, -15, 5, 15.5, 48.5, GREEN, "Cargo Observer envelope (Y to 65.5)", 0.25)
    rect(a, -56.9, -25, -8.2, 23.8, GOLD, None, 0.18)
    a.text(-41 / IN, 8 / IN, "servo", ha="center", fontsize=8)
    a.set(aspect="equal", xlabel="hull X, in (port +)", ylabel="aft of axle, in")
    a.set(xlim=(-2.4, 4.4), ylim=(-1.0, 2.05))
    a.legend(fontsize=7, loc="upper right")
    a.set_title("4  Mechanism: plan view, option C in the hull", loc="left", fontweight="bold")
    # 5 mass
    a = ax[1, 1]
    m = mass_table()
    names = list("ABCDE")
    a.bar(names, [m[k] / 28.3495 for k in names], color=[GRAY, GRAY, GREEN, GRAY, GRAY])
    for i, k in enumerate(names):
        a.text(i, m[k] / 28.3495, f"{m[k] / 28.3495:.2f} oz\n({m[k]:.0f} g)", ha="center",
               va="bottom", fontsize=8)
    a.set(ylabel="affected parts, oz", ylim=(0, 2.3))
    a.set_title("5  Weight: affected parts only (hardware masses ESTIMATE)", loc="left",
                fontweight="bold")
    a = ax[1, 2]
    a.axis("off")
    a.text(0.02, 0.7, "Does not apply: every part sits inside the hull on the\nbelly panel. "
           "The outer mold line does not change.", fontsize=11)
    a.set_title("6  Canonical shape", loc="left", fontweight="bold")
    fg.suptitle("Brief S7-PAWL six checks.  " + STAMP, fontsize=12)
    fg.tight_layout()
    fg.savefig(b.FIG_DIR / "brief_s7_pawl_checks.png", dpi=90)
    plt.close(fg)


def mass_table() -> dict[str, float]:
    """Grams: stbd pedestal, drum, ring, coupler, pawl set, clutch hardware, solenoid.  BOM:
    solenoid 15 g, dowel 0.3, spring 0.1, FET + diode 0.3.  Clutch spring and clips 1 g,
    second washer 0.9 g, ESTIMATE."""
    m = b.masses()
    catch = 15 + 0.3 + 0.1 + 0.3 + m["pawl"]
    clutch = m["friction washer"] + 1.0
    split = m["C ring"] + m["C drum"] + m["C dog plate"] + m["C coupler"]
    shared = m["pedestal"] + m["drum"] + m["dog plate"] + m["coupler"] + clutch + 0.9 + catch
    one = m["pedestal"] + split + clutch + catch
    return {"A": shared, "B": shared,
            "C": one, "E": one,
            "D": m["pedestal, option D"] + split - m["C ring"] + 1.0 + clutch}


def draw() -> None:
    options()
    layout()
    checks()
    print("affected mass, g:", {k: round(v, 1) for k, v in mass_table().items()})


if __name__ == "__main__":
    draw()
