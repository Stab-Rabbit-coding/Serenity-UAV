#!/usr/bin/env python3
"""brief_h6_antenna_fig.py -- label the Brief H6 renders and draw coverage, link and ground figures.

Run brief_h6_render.py and brief_h6_coverage.py first (same OUT_DIR), then:
    python3 tools/brief_h6_antenna_fig.py OUT_DIR
Writes docs/figures/brief_h6_*.png and prints the link-margin table.
"""
import json
import math
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

FIG = Path(__file__).resolve().parent.parent / "docs" / "figures"
SRC = Path(sys.argv[1])
VIEWS = json.loads((SRC / "views.json").read_text())
COV = json.loads((SRC / "coverage.json").read_text())
O, B, P, T, R, G = "#d9480f", "#1c4fd8", "#c2107a", "#00705f", "#b00020", "#2b7a0b"
STAMP = "ENGINEERING REVIEW REQUIRED. Real hull mesh; antenna wires are envelopes, not parts."


def panel(ax, view, title, labels=()):
    """Show a render; labels = (text, xyz, (dx, dy) as image fractions, color)."""
    img = plt.imread(SRC / f"{view}.png")
    h, w = img.shape[:2]
    v = VIEWS[view]
    s = max(w, h) / v["w"]
    ax.imshow(img)
    ax.set_title(title, fontsize=11, loc="left", fontweight="bold")
    ax.axis("off")
    for text, p, (dx, dy), color in labels:
        d = np.array(p, float) - np.array(v["at"])
        x, y = w / 2 + s * d @ np.array(v["x"]), h / 2 - s * d @ np.array(v["y"])
        ax.annotate(text, (x, y), (dx * w, dy * h), fontsize=9.5, color="white", ha="center",
                    va="center", bbox=dict(boxstyle="round,pad=0.3", fc=color, ec="none"),
                    arrowprops=dict(arrowstyle="-|>", color=color, lw=1.6))


def save(fig, name, note=STAMP):
    fig.text(0.01, 0.006, note, fontsize=8, color="#444")
    fig.tight_layout(rect=(0, 0.025, 1, 1))
    fig.savefig(FIG / f"brief_h6_{name}.png", dpi=130)
    plt.close(fig)
    path = FIG / f"brief_h6_{name}.png"
    Image.open(path).convert("RGB").quantize(200).save(path)      # keep the repo small


def overview():
    fig, ax = plt.subplots(4, 1, figsize=(11, 14.6))
    panel(ax[0], "ship_port", "Port side", [
        ("1  915 MHz spine", (42.6, 112, 250), (0.30, 0.07), O),
        ("3  2.4 GHz lower probe", (26, 20, 196.7), (0.12, 0.62), B),
        ("4  5 GHz fork probe", (30, 17, 207), (0.10, 0.17), P),
        ("5  2.4 GHz in port skid tip", (38, 655, 115), (0.80, 0.93), B),
        ("2  49 MHz wire on the skin", (50, 350, 231), (0.52, 0.07), T)])
    panel(ax[1], "ship_stbd", "Starboard side", [
        ("1  915 MHz spine", (-42.6, 112, 250), (0.72, 0.07), O),
        ("6  5 GHz in starboard skid tip", (-34, 670, 119.7), (0.17, 0.93), P),
        ("spare: nose dish spike", (-35.7, 14, 213), (0.90, 0.66), G),
        ("2  49 MHz wire on the skin", (-50, 350, 231), (0.45, 0.07), T)])
    panel(ax[2], "ship_top", "From above (nose to the right, port up)", [
        ("1  915 MHz, port", (42.6, 112, 250), (0.90, 0.07), O),
        ("1  915 MHz, starboard", (-42.6, 112, 250), (0.90, 0.93), O),
        ("2  49 MHz, port", (50, 350, 231), (0.50, 0.05), T),
        ("2  49 MHz, starboard", (-50, 350, 231), (0.50, 0.95), T)])
    panel(ax[3], "ship_belly", "From below (nose to the right, port down)", [
        ("5  2.4 GHz", (38, 655, 100), (0.10, 0.93), B),
        ("6  5 GHz", (-34, 670, 100), (0.10, 0.07), P),
        ("3 and 4  nose probes", (28, 20, 197), (0.90, 0.93), B)])
    save(fig, "overview", STAMP + " Wires drawn thick. Wings and nacelles not shown.")


def spines():
    fig, ax = plt.subplots(3, 2, figsize=(12, 12.2), width_ratios=(1, 1.25))
    tip = (42.6, 105, 249.8)
    for i, (k, t) in enumerate((("now", "Today: the canonical spine row"),
                                ("half", "Short: 1.6 in (41 mm), 0.7 in (18 mm) past today's tip"),
                                ("full", "Full quarter wave: 3.2 in (82 mm), 2.3 in past"))):
        end = {"now": 105, "half": 123, "full": 164}[k]
        lab = [("fifth spine, port", tip, (0.75, 0.80), "#555")] if k == "now" else [
            ("915 MHz", (42.6, end - 3, 249.8), (0.80, 0.82), O)]
        panel(ax[i, 0], f"spine_{k}", t, lab)
        panel(ax[i, 1], f"side_{k}", "", [("tip", (42.6, end, 249.8), (0.80, 0.14), O)])
    save(fig, "spines")


def nose():
    fig, ax = plt.subplots(3, 1, figsize=(9.5, 17))
    panel(ax[0], "nose_now", "Today: the two port nose probes")
    panel(ax[1], "nose_new", "Antennas inside the same probe shapes (tan = carbon-free plastic)", [
        ("5 GHz fork, about 0.73 in (18.6 mm) of wire", (30.4, 19, 206), (0.55, 0.12), P),
        ("2.4 GHz, 1.2 in (31 mm) of wire", (26, 22, 196.7), (0.40, 0.88), B)])
    panel(ax[2], "dish", "Spare: starboard nose dish and its spike", [
        ("spike, about 0.55 in (14 mm)", (-35.7, 12, 213.1), (0.68, 0.88), G)])
    save(fig, "nose")


def stern():
    fig, ax = plt.subplots(3, 1, figsize=(9.5, 18.5))
    panel(ax[0], "stern_now", "Today: the two stern skid tips, seen from aft and below")
    panel(ax[1], "stern_new", "Antennas inside the hollow tips, shape unchanged", [
        ("2.4 GHz, port tip", (38, 655, 115.3), (0.20, 0.93), B),
        ("5 GHz, starboard tip", (-34.3, 670, 119.7), (0.86, 0.30), P)])
    panel(ax[2], "skid_port", "Port tip close up (tan = carbon-free plastic, drawn see-through)", [
        ("2.4 GHz dipole, 2.4 in (61 mm)", (40, 645, 112.5), (0.30, 0.93), B)])
    save(fig, "stern")


def others():
    fig, ax = plt.subplots(3, 1, figsize=(10.5, 16))
    panel(ax[0], "wire_port", "49 MHz wire along the skin, 21 in (537 mm) each side", [
        ("port wire", (50, 240, 213), (0.25, 0.80), T),
        ("bridges the hull joint", (45, 437, 228), (0.62, 0.10), T)])
    panel(ax[1], "belly_patch", "Alternative: 2.4 GHz patch on the fixed belly ring", [
        ("1.1 x 1.0 in (28 x 26 mm)", (0, 474, 89.8), (0.18, 0.50), R)])
    panel(ax[2], "fin", "Rejected: the dorsal fin", [
        ("breaks the roof line", (0, 330, 265), (0.80, 0.12), R)])
    save(fig, "wire_belly_fin")


def coverage():
    az = np.radians(COV["az"] + [360])
    i = COV["el"].index(10)
    sets = (("915 MHz, both spines", (("915 port spine", O, "-"), ("915 stbd spine", O, "--"))),
            ("2.4 GHz, nose probe + port skid", (("2.4 port probe", B, "-"),
                                                 ("2.4 port skid", B, "--"))),
            ("5 GHz, nose fork + starboard skid", (("5 port fork", P, "-"),
                                                   ("5 stbd skid", P, "--"))),
            ("belly patch", (("belly patch", R, "-"),)))
    fig, axs = plt.subplots(2, 2, figsize=(11, 11.6), subplot_kw=dict(projection="polar"))
    for ax, (name, members) in zip(axs.flat, sets):
        for m, c, ls in members:
            g = [(-99 if v is None else v) for v in COV["gain"][m][i]]
            r = np.clip(np.array(g + g[:1]), -30, 0) + 30
            ax.fill(az, r, color=c, alpha=0.16)
            ax.plot(az, r, color=c, ls=ls, lw=2, label=m)
        ax.set_theta_zero_location("N")
        ax.set_theta_direction(-1)
        ax.set_xticks(np.radians([0, 90, 180, 270]), ["ahead", "stbd", "astern", "port"])
        ax.set_ylim(0, 30)
        ax.set_yticks([10, 20, 30], ["-20", "-10", "0 dB"], fontsize=8)
        ax.plot(np.radians(range(361)), [20] * 361, color="k", lw=0.8, ls=":")
        ax.set_title(f"{name}\n{COV['share'][name][i]}% of headings within 10 dB of best",
                     fontsize=11, fontweight="bold")
        ax.legend(fontsize=8, loc="lower left", bbox_to_anchor=(-0.12, -0.12))
    save(fig, "coverage", "ENGINEERING REVIEW REQUIRED. Ground station 10 degrees below the ship, "
         "level flight. Ray-cast on the hull; no wings, nacelles or reflections. Ideal dipoles.")


def ground():
    fig, ax = plt.subplots(figsize=(11, 6.2))
    ax.set_xlim(0, 110)
    ax.set_ylim(0, 62)
    ax.axis("off")
    ax.plot([0, 110], [6, 6], color="#888", lw=2)
    ax.plot([24, 24], [6, 40], color="#333", lw=4)
    ax.plot([6, 42], [40, 40], color=T, lw=4)
    ax.text(24, 43, "49 MHz: wire dipole, level, about 9.4 ft (2.9 m) tip to tip",
            ha="center", color=T, fontsize=10.5)
    ax.text(24, 2, "broadside to the flying area", ha="center", fontsize=9)
    ax.plot([72, 72], [6, 30], color="#333", lw=4)
    ax.plot([58, 88], [30, 30], color="#333", lw=3)
    for x, hl in ((60, 5.5), (65, 5), (70, 4.6), (75, 4.4), (80, 4.2), (85, 4)):
        ax.plot([x - hl * 0.55, x + hl * 0.55], [30 - hl * 0.55, 30 + hl * 0.55], color=O, lw=3)
    ax.text(72, 38, "915 MHz: the 9 dBi Yagi already in the BOM,\nrolled 90 degrees so its rods "
            "lie level", ha="center", color=O, fontsize=10.5)
    ax.add_patch(plt.Rectangle((92, 22), 9, 9, angle=45, fc=P, ec="none", alpha=0.85))
    ax.plot([92, 92], [6, 24], color="#333", lw=3)
    ax.text(95, 47, "2.4 and 5 GHz: turned 45 degrees\n(3 dB loss, never a full mismatch)",
            ha="center", color=P, fontsize=10.5)
    ax.set_title("Ground side, matched to level antennas on the ship (sketch, not to scale)",
                 loc="left", fontweight="bold")
    save(fig, "ground", "ENGINEERING REVIEW REQUIRED. Lengths computed from wavelength: 49.86 MHz "
         "half wave x 0.95 for wire end effect (ASSUMED).")


def margins():
    """Margin = tx + 2.15 ship - 10 heading allowance - extra + ground - path - sensitivity."""
    links = (("915 full spine", 915, 20, 0, 5.5, -112),
             ("915 short spine", 915, 20, 10, 5.5, -112),
             ("2.4 ZigBee", 2440, 15, 3, 3, -85), ("5 Wi-Fi 6 Mbps", 5500, 16, 3, 14, -82))
    for name, f, tx, extra, ground_gain, sens in links:
        row = []
        for nm in (0.1, 0.25, 0.5, 1, 2):
            path = 32.44 + 20 * math.log10(nm * 1.852) + 20 * math.log10(f)
            row.append(round(tx + 2.15 - 10 - extra + ground_gain - path - sens))
        print(f"{name:16s} margin dB at 0.1/0.25/0.5/1/2 nm:", row)


for draw in (overview, spines, nose, stern, others, coverage, ground, margins):
    draw()
