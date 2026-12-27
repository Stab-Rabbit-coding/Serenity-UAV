#!/usr/bin/env python3
"""brief_h2_fig.py -- six-check sheet for Brief H2 (fuselage skin with foam).

Reads docs/figures/brief_h2_foam.json (tools/hull_foam_skin.py), brief_h2_fit.json
(tools/hull_foam_fit.py) and brief_h2_sections.json (hull sections at Y 570 before and after
tools/hull_skin_thin.py) and draws docs/figures/brief_h2_six_checks.png.

Run:  python3 tools/brief_h2_fig.py

Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP
AI note: Written by Claude (Anthropic, Claude Opus 5.6) under the author's direction, 2026-12-27.
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""

import json
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

FIG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "docs", "figures")
IN = 25.4
RED, GRN, BLU, GRY = "#b03a2e", "#2e7d4f", "#2b5c8a", "#777777"


def load(name):
    with open(os.path.join(FIG, name), encoding="utf-8") as fh:
        return json.load(fh)


def main() -> None:
    foam, fit, sec = (load(f"brief_h2_{n}.json") for n in ("foam", "fit", "sections"))
    fig, ax = plt.subplots(2, 3, figsize=(19, 11.5))
    titles = ("1  Statics and dynamics: the press test",
              "2  Function: air duct stream area at the pinch points",
              "3  Structural integrity: foam thickness against deflection",
              "4  Interactions: share of the thinned skin with room for foam",
              "5  Weight and balance: change from today",
              "6  Canonical shape: section at Y 22.4 in (570 mm)")
    for a, t in zip(ax.flat, titles):
        a.set_title(t, loc="left", fontsize=11, fontweight="bold")
    # 1 free body
    a = ax[0, 0]
    a.fill_between([0, 4], 0, 0.30, color="#444444")
    a.fill_between([0, 4], -1.5, 0, color="#f0d9a0")
    a.text(2, -0.75, "pour foam, inner face free (open air duct)", ha="center", fontsize=10)
    a.text(0.08, 0.36, "0.060 in skin", fontsize=9)
    a.annotate("", (2, 0.32), (2, 1.6), arrowprops={"arrowstyle": "-|>", "color": RED, "lw": 3})
    a.text(2.08, 1.35, "10 lbf (44.5 N) press\non a 0.5 in circle", color=RED, fontsize=10)
    for x, ha in ((0.03, "left"), (3.97, "right")):
        a.annotate("", (x, 0.0), (x, -2.5),
                   arrowprops={"arrowstyle": "-|>", "color": BLU, "lw": 2.5})
        a.text(x, -2.75, "rim reaction, 10 lbf in all", color=BLU, fontsize=9, ha=ha)
    r = foam["options"]
    a.text(0.0, -3.6, "4 in panel, skin stress and factor of safety:\n" + "\n".join(
        f"{n}: {r[k]['4in']['skin'] / 0.00689476:,.0f} psi, FS {r[k]['4in']['fs_skin']:.1f}"
        for n, k in (("X1 today", "X1"), ("X2 0.45 in foam", "X2"), ("X3 0.50 in foam", "X3"),
                     ("X4 0.25 in foam + glass", "X4"),
                     ("X5 bare 0.060 in", "bare"))), fontsize=9.5, va="top")
    a.set_xlim(-0.3, 4.3)
    a.set_ylim(-6.8, 2)
    a.axis("off")
    # 2 duct
    a = ax[0, 1]
    neck = {k: v for k, v in fit["neck"].items() if 484 < float(k) < 512}
    bay = {k: v for k, v in fit["duct"].items() if float(k) < 300}
    rows = list(bay.items()) + list(neck.items())
    bars = (("none", "no foam", GRY), ("6.35", "0.25 in", GRN), ("11.43", "0.45 in", BLU),
            ("12.7", "0.50 in", RED))
    for k, (key, lab, col) in enumerate(bars):
        a.bar([i + 0.2 * (k - 1.5) for i in range(len(rows))],
              [v[key] / 645.16 for _, v in rows], 0.19, color=col, label=lab)
    a.set_xticks(range(len(rows)), [f"Y {float(y) / IN:.1f} in\n({y} mm)" for y, _ in rows])
    a.plot([-0.5, 1.5], [8000 / 645.16] * 2, "k--", lw=1)
    a.text(1.6, 8000 / 645.16 - 0.4, "cargo bay floor\n12.4 in² (8,000 mm²)", fontsize=9)
    a.plot([1.5, len(rows) - 0.5], [3217 / 645.16] * 2, "k:", lw=1.5)
    a.text(2.55, 9.3, "dotted: disc of the 64 mm\ntail rotor, 5.0 in².\n"
           "The skin at these stations keeps its full wall", fontsize=9)
    a.set_ylabel("open stream area, in²")
    a.set_ylim(0, 20)
    a.set_xlabel("cargo bay entry                    middle neck", fontsize=10)
    a.legend(title="foam on the wall", fontsize=9)
    # 3 deflection
    a = ax[0, 2]
    for kf, ls, lab in (("1.0", "-", "data sheet stiffness"), ("0.5", ":", "half of it")):
        s = foam["sweep"][kf]
        a.plot([x[0] / IN for x in s], [x[1] / IN for x in s], ls, color=BLU,
               label=f"4 in panel, {lab}")
        a.plot([x[0] / IN for x in s], [x[2] / IN for x in s], ls, color=GRN,
               label=f"2 in panel, {lab}")
    a.axhline(r["X1"]["4in"]["w"] / IN, color=BLU, lw=1, ls="--")
    a.axhline(r["X1"]["2in"]["w"] / IN, color=GRN, lw=1, ls="--")
    a.text(1.0, r["X1"]["4in"]["w"] / IN + 0.003, "today's wall, 4 in", color=BLU, fontsize=9,
           ha="right")
    a.text(1.0, r["X1"]["2in"]["w"] / IN + 0.003, "today's wall, 2 in", color=GRN, fontsize=9,
           ha="right")
    a.axhline(0.0394, color="k", lw=1, ls="-.")
    a.text(0.62, 0.062, "0.040 in limit (wall study)", fontsize=9, ha="left",
           bbox={"fc": "white", "ec": "none", "pad": 1})
    a.set_xlabel("foam thickness behind the 0.060 in skin, in")
    a.set_ylabel("deflection under the press, in")
    a.set_ylim(0, 0.23)
    a.legend(fontsize=9)
    # 4 room
    a = ax[1, 0]

    def station(item):
        return int(item[0].split("Y ")[1].split("-")[0])

    z = dict(sorted(fit["zones"].items(), key=station))
    for k, (key, lab, col) in enumerate((("6.35", "0.25 in", GRN), ("11.43", "0.45 in", BLU),
                                         ("12.7", "0.50 in", RED))):
        a.barh([i + 0.26 * (k - 1) for i in range(len(z))],
               [100 * v["share"][key] for v in z.values()], 0.25, color=col, label=lab)
    a.set_yticks(range(len(z)), [f"{n}\n{v['area_cm2'] / 6.4516:.0f} in²" for n, v in z.items()])
    a.invert_yaxis()
    a.set_xlabel("percent of the area")
    a.set_xlim(0, 135)
    a.legend(title="foam depth", fontsize=9, loc="lower right", framealpha=1)
    # 5 weight
    a = ax[1, 1]
    names = (("X2", "X2: 0.45 in foam"), ("X3", "X3: 0.50 in foam"),
             ("X4", "X4: 0.25 in + glass"))
    for i, (opt, _) in enumerate(names):
        for j, (case, col) in enumerate((("patch", GRN), ("blanket", RED))):
            lo, hi = sorted((r[opt][f"net_g_{case}_2.0"], r[opt][f"net_g_{case}_2.3"]))
            y = i + 0.2 * (2 * j - 1)
            a.plot([lo / 28.3495, hi / 28.3495], [y, y], color=col, lw=11, solid_capstyle="butt",
                   label=("foam only on the thinned patches" if j == 0 else
                          "foam poured across whole areas") if i == 0 else None)
            a.text(hi / 28.3495 + 0.05, y, f"{lo:+.0f} to {hi:+.0f} g", va="center", fontsize=9,
                   bbox={"fc": "white", "ec": "none", "pad": 1})
    a.plot([-71.4 / 28.3495], [3], "D", color=BLU, ms=9)
    a.text(-71.4 / 28.3495 + 0.12, 3, "-71 g", va="center", fontsize=9)
    a.axvline(0, color="k", lw=1)
    a.set_yticks(range(4), [n for _, n in names] + ["X5: bare 0.060 in"])
    a.set_ylim(3.6, -1.2)
    a.set_xlim(-3, 1.4)
    a.set_xlabel("oz against today, only where foam fits (foam 2.0 to 2.3 lb/ft³)")
    a.legend(fontsize=9, loc="upper left")
    # 6 section
    a = ax[1, 2]
    for tag, col, lw, lab in (("now", GRY, 2.6, "today"), ("thin", RED, 0.8, "thinned inside")):
        for i, p in enumerate(sec[f"aft_{tag}"]):
            a.plot([q[0] / IN for q in p], [q[1] / IN for q in p], color=col, lw=lw,
                   label=lab if i == 0 else None)
    a.set_aspect("equal")
    a.set_xlabel("X, in")
    a.set_ylabel("Z, in")
    a.legend(fontsize=9, loc="upper right")
    a.text(0.02, 0.02, "outer face identical in every option", transform=a.transAxes, fontsize=9)
    fig.suptitle("Brief H2: 0.060 in fuselage skin with foam.  Analytical, unreviewed: "
                 "ENGINEERING REVIEW REQUIRED", fontsize=13)
    fig.tight_layout(rect=(0, 0, 1, 0.96))
    fig.savefig(os.path.join(FIG, "brief_h2_six_checks.png"), dpi=80)


if __name__ == "__main__":
    main()
