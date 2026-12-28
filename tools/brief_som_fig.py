"""Figures for the AM62A7 vs PCM-071 Observer brief. Inputs are in the brief's fact table.
Run: python3 -I brief_som_fig.py <outdir>"""

import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Polygon, Rectangle  # noqa: E402

out = sys.argv[1] if len(sys.argv) > 1 else "."
# Nose outline: avionics/kicad/Observer/kicads/Observer.kicad_pcb Edge.Cuts (KiCad mm, y down)
NOSE = [
    (187.743246, 179.009093),
    (177.743246, 174.309093),
    (177.743246, 128.309093),
    (187.743246, 123.609093),
    (243.743246, 138.059093),
    (243.743246, 164.559093),
]
# Cargo: trial_cargo_6layer_x2_revU4.kicad_pcb Edge.Cuts x200-250, y130-188 (2.2 mm corner radius);
# tab 10 mm above top edge over x205-232 (trial_cargo_6layer_x2_revU4.md, owner decision 2026-12-28)
CARGO = [
    (200, 188),
    (250, 188),
    (250, 130),
    (232, 130),
    (232, 120),
    (205, 120),
    (205, 130),
    (200, 130),
]


def area(p):
    return (
        abs(
            sum(
                p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1]
                for i in range(len(p))
            )
        )
        / 2
    )


def width_at(x):  # nose width (y extent) at board x, from the outline
    if x <= 177.743246:
        return 46.0
    if x <= 187.743246:
        return 46.0 + (x - 177.743246) * (55.4 - 46.0) / 10
    return 55.4 - (x - 187.743246) * (55.4 - 26.5) / 56.0


def inside(poly, x, y):
    c = False
    for i in range(len(poly)):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % len(poly)]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c


def rect_ok(poly, x0, y0, w, h):
    return all(inside(poly, x0 + dx * w, y0 + dy * h) for dx in (0, 1) for dy in (0, 1))


A_CY = (
    33.0,
    44.0,
)  # PCM-071 courtyard 33 x 44 (placement footprint; module 32 x 43, PHYTEC L-1038e.A5)
B_SQ = 40.0  # phyCORE-AM62A 40 x 40 (TI tool page PHYTC-3P-PHYCORE-AM62A)
# bare-chip cluster, illustrative: bodies from datasheets, gaps ASSUMED
C_BLOCKS = [
    ("AM62A7\n18x18", 18, 18),
    ("LPDDR4\n10x14.5", 10, 14.5),
    ("eMMC\n11.5x13", 11.5, 13),
    ("PMIC+3L\n~12x10", 12, 10),
]


def draw(ax, poly, title, kind, rot=False):
    ax.add_patch(Polygon(poly, closed=True, fc="#e8f0e8", ec="k", lw=1.2))
    xs = [p[0] for p in poly]
    ys = [p[1] for p in poly]
    ax.set_xlim(min(xs) - 3, max(xs) + 3)
    ax.set_ylim(max(ys) + 3, min(ys) - 3)
    ax.set_aspect("equal")
    ax.set_title(title, fontsize=8.5)
    ax.tick_params(labelsize=6)
    return min(xs), max(xs), min(ys), max(ys)


def draw_c(ax, x, y):
    """Bare-chip cluster, one face: datasheet bodies, 1 mm gaps ASSUMED (37 x 35 mm)."""
    ax.add_patch(Rectangle((x, y), 37, 35, fc="#d9d9d9", ec="gray", ls="--", lw=0.8))
    for dx, dy, w, h, lab, rot in [
        (1, 1, 18, 18, "AM62A7\n18x18", 0),
        (21, 1, 10, 14.5, "LPDDR4 10x14.5", 90),
        (1, 21, 11.5, 13, "eMMC 11.5x13", 0),
        (21, 17.5, 12, 10, "PMIC+3L\n~12x10", 0),
    ]:
        ax.add_patch(Rectangle((x + dx, y + dy), w, h, fc="#bcbddc", ec="purple"))
        ax.text(
            x + dx + w / 2,
            y + dy + h / 2,
            lab,
            ha="center",
            va="center",
            fontsize=5.5,
            rotation=rot,
        )


def nose_panel(ax, opt):
    x0, x1, y0, y1 = draw(ax, NOSE, "", "n")
    cy = 151.0
    if opt == "A":
        w, h = A_CY[1], A_CY[0]  # rotated 90: 44 along x
        x = 200 - w / 2
        y = cy - h / 2
        ok = rect_ok(NOSE, x, y, w, h)
        ax.add_patch(Rectangle((x, y), w, h, fc="#9ecae1", ec="b", lw=1.2))
        ax.text(200, cy, "PCM-071\n32 x 43", ha="center", va="center", fontsize=7)
        t = f"A  PCM-071 as drawn: courtyard {A_CY[0]:.0f} x {A_CY[1]:.0f} mm, fits={ok}"
    elif opt == "B":
        x = 177.743 + 1.0
        y = cy - B_SQ / 2
        ok = rect_ok(NOSE, x, y, B_SQ, B_SQ)
        ax.add_patch(Rectangle((x, y), B_SQ, B_SQ, fc="#fdae6b", ec="r", lw=1.2))
        ax.text(x + B_SQ / 2, cy, "phyCORE-AM62A\n40 x 40", ha="center", va="center", fontsize=7)
        over = max(0, (B_SQ - width_at(x + B_SQ)) / 2)
        t = f"B  PCL-075 40 x 40: fits={ok}; corners {over:.1f} mm/side outside"
    else:
        draw_c(ax, 181.0, cy - 17.5)
        t = "C  bare AM62A7 cluster (illustrative, 37 x 35 mm envelope)"
    ax.set_title(t, fontsize=7.5)


def cargo_panel(ax, opt):
    draw(ax, CARGO, "", "c")
    if opt == "A":
        x, y, w, h = 228.895 - 16.5, 158.855 - 22, 33, 44
        ax.add_patch(Rectangle((x, y), w, h, fc="#9ecae1", ec="b", lw=1.2))
        ax.text(x + w / 2, y + h / 2, "PCM-071\n32 x 43", ha="center", va="center", fontsize=7)
        t = f"A  PCM-071 as drawn (courtyard 33 x 44), fits={rect_ok(CARGO, x, y, w, h)}"
    elif opt == "B":
        x, y, w, h = 207, 136, 40, 40
        ax.add_patch(Rectangle((x, y), w, h, fc="#fdae6b", ec="r", lw=1.2))
        ax.text(
            x + w / 2, y + h / 2, "phyCORE-AM62A\n40 x 40", ha="center", va="center", fontsize=7
        )
        t = f"B  PCL-075 40 x 40, fits={rect_ok(CARGO, x, y, w, h)}; leaves 50 x 10 strip"
    else:
        draw_c(ax, 205, 138)
        t = "C  bare AM62A7 cluster (illustrative)"
    ax.set_title(t, fontsize=7.5)


fig, axs = plt.subplots(2, 3, figsize=(12, 7.2))
for i, o in enumerate("ABC"):
    nose_panel(axs[0, i], o)
    cargo_panel(axs[1, i], o)
axs[0, 0].set_ylabel("NOSE trapezoid (2,800 mm2 / 4.34 in2)", fontsize=8)
axs[1, 0].set_ylabel("CARGO 50x58 + tab (3,170 mm2 / 4.91 in2)", fontsize=8)
fig.suptitle(
    "Observer SoM options on the two boards, to scale (mm). Illustrative; not a layout.",
    fontsize=10,
)
fig.text(
    0.5,
    0.005,
    "ENGINEERING REVIEW REQUIRED. Option C: bodies from datasheets, gaps ASSUMED.",
    ha="center",
    fontsize=7,
)
fig.tight_layout(rect=(0, 0.02, 1, 0.96))
fig.savefig(f"{out}/som_fit.png", dpi=150)

# Fig 2: area, power, thermal
fig, ax = plt.subplots(1, 3, figsize=(13, 4.2))
names = ["A PCM-071", "B PCL-075", "C bare chip"]
lo = [1376, 1600, 770]
hi = [1376, 1600, 1300]
ax[0].bar(names, hi, color=["#6baed6", "#fd8d3c", "#9e9ac8"])
ax[0].bar(names, lo, color=["#2171b5", "#d94801", "#6a51a3"])
ax[0].set_ylabel("one-face area, mm2")
ax[0].set_title("Body area, one face (C = ESTIMATE range)", fontsize=9)
for i, (lw, h) in enumerate(zip(lo, hi)):
    ax[0].text(i, h + 20, f"{lw}" if lw == h else f"{lw}-{h}", ha="center", fontsize=8)
ax[1].bar(
    [
        "A idle\n(PHYTEC)",
        "A load\n(PHYTEC)",
        "repo budget\ntyp (AM62A7)",
        "repo budget\npeak (AM62A7)",
    ],
    [1.62, 3.26, 2.85, 5.1],
    color=["#6baed6", "#2171b5", "#9e9ac8", "#6a51a3"],
)
ax[1].set_ylabel("W at 5 V board input")
ax[1].set_title("Power: measured SoM vs repo AM62A7 budget", fontsize=9)
ax[1].tick_params(labelsize=7)
for i, v in enumerate([1.62, 3.26, 2.85, 5.1]):
    ax[1].text(i, v + 0.08, f"{v:.2f}", ha="center", fontsize=8)
air = [0, 1, 2, 3]
rja = [12.5, 8.6, 7.6, 7.0]
for P, c in [(1.43, "g"), (1.78, "orange"), (3.0, "r")]:
    ax[2].plot(
        [a * 1.944 for a in air], [40 + P * r for r in rja], marker="o", color=c, label=f"SoC {P} W"
    )
ax[2].axhline(105, color="k", ls="--")
ax[2].text(0.1, 106, "Tj max 105 C (TI Table 6.5, ext. industrial)", fontsize=7)
ax[2].set_xlabel("airspeed over package, kn")
ax[2].set_ylabel("Tj, C")
ax[2].set_ylim(30, 115)
ax[2].set_title("AM62A7 (AMB) Tj at 104 F (40 C) ambient, JEDEC 2S2P RthJA", fontsize=9)
ax[2].legend(fontsize=7)
fig.tight_layout()
fig.savefig(f"{out}/som_numbers.png", dpi=150)
print("nose area", area(NOSE), "cargo area", area(CARGO))
for x0 in (177.743 + 0.0, 177.743 + 1.0, 177.743 + 2.0):
    print(
        "B nose aft-edge offset",
        x0 - 177.743,
        "fwd-edge width",
        round(width_at(x0 + 40), 2),
        "need>=40",
    )
