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
O, B, P, T, R = "#d9480f", "#1c4fd8", "#c2107a", "#00705f", "#b00020"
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
        ("4  SiK 915 in port skid", (44, 625, 107), (0.80, 0.93), O),
        ("2  2.4 GHz, Shepherd", (26, 20, 196.7), (0.12, 0.62), B),
        ("3  5 GHz, Shepherd", (30, 17, 207), (0.10, 0.17), P),
        ("8  49 MHz wire", (88, 390, 169), (0.62, 0.07), T),
        ("1  915 MHz, Shepherd", (42.6, 112, 250), (0.30, 0.07), O)])
    panel(ax[1], "ship_stbd", "Starboard side", [
        ("8  49 MHz wire", (-88, 390, 169), (0.38, 0.07), T)])
    panel(ax[2], "ship_top", "From above (nose to the right, port up)", [
        ("8  49 MHz, port", (88, 390, 169), (0.50, 0.05), T),
        ("8  49 MHz, starboard", (-88, 390, 169), (0.50, 0.95), T)])
    panel(ax[3], "ship_belly", "From below (nose to the right, port down)", [
        ("4  SiK 915, port skid", (45, 605, 100), (0.10, 0.94), O),
        ("5  915 MHz, River", (-30, 621, 95), (0.10, 0.06), O),
        ("6  2.4 GHz, River", (5.3, 575, 92), (0.30, 0.94), B),
        ("7  5 GHz, River", (-5.3, 578, 92), (0.30, 0.06), P),
        ("2 and 3  nose probes", (28, 20, 197), (0.90, 0.93), B)])
    save(fig, "overview", STAMP + " Wires drawn thick. Wings and nacelles not shown.")


def spines():
    fig, ax = plt.subplots(3, 2, figsize=(12, 12.2), width_ratios=(1, 1.25))
    tip = (42.6, 105, 249.8)
    for i, (k, t) in enumerate((("now", "Today: the canonical spine row"),
                                ("half", "Short: 1.6 in (41 mm), 0.7 in (18 mm) past today's tip"),
                                ("full", "Full quarter wave: 3.2 in (82 mm), 2.3 in past"))):
        end = {"now": 105, "half": 123, "full": 164}[k]
        lab = [("fifth spine, port", tip, (0.75, 0.80), "#555")] if k == "now" else [
            ("Shepherd 915 MHz", (42.6, end - 3, 249.8), (0.80, 0.82), O)]
        panel(ax[i, 0], f"spine_{k}", t, lab)
        panel(ax[i, 1], f"side_{k}", "", [("tip", (42.6, end, 249.8), (0.80, 0.14), O)])
    save(fig, "spines")


def nose():
    fig, ax = plt.subplots(2, 1, figsize=(9.5, 11.5))
    panel(ax[0], "nose_now", "Today: the two port nose probes")
    panel(ax[1], "nose_new", "Antennas inside the same probe shapes (probes drawn see-through)", [
        ("5 GHz fork, about 0.73 in (18.6 mm) of wire", (30.4, 19, 206), (0.55, 0.12), P),
        ("2.4 GHz, 1.2 in (31 mm) of wire", (26, 22, 196.7), (0.40, 0.88), B)])
    save(fig, "nose")


def stern():
    fig, ax = plt.subplots(3, 1, figsize=(10.5, 17.5))
    panel(ax[0], "tail_now", "Today: belly of the rear cone, from below (nose to the right)")
    panel(ax[1], "tail_new", "Antennas in the port skid, the crossbar and the two belly pipes", [
        ("SiK 915 MHz in port skid, 5.5 in (140 mm)", (44, 625, 107), (0.24, 0.94), O),
        ("River 915 MHz in crossbar, 3.9 in (100 mm)", (-38, 621, 96), (0.24, 0.06), O),
        ("2.4 GHz pipe", (5.3, 575, 92), (0.80, 0.70), B),
        ("5 GHz pipe", (-5.3, 578, 92), (0.80, 0.30), P)])
    panel(ax[2], "skid_port", "Port skid from the side (skid drawn see-through)", [
        ("SiK 915 MHz dipole", (45.7, 605, 104), (0.30, 0.90), O)])
    save(fig, "stern")


def others():
    fig, ax = plt.subplots(3, 1, figsize=(10.5, 13.5))
    panel(ax[0], "wire_side", "49 MHz wire below the shuttle pods, above the wings (port side)", [
        ("port wire", (62, 215, 180), (0.22, 0.12), T),
        ("shuttle pod", (95, 380, 190), (0.70, 0.12), "#555"),
        ("wing root", (100, 370, 145), (0.70, 0.90), "#555")])
    panel(ax[1], "wire_port", "Same wire from above and astern", [
        ("bridges the hull joint", (88, 440, 169), (0.80, 0.88), T)])
    panel(ax[2], "wire_front", "Same wires from the ground, ahead of the port wing", [
        ("port wire", (88, 310, 169), (0.62, 0.10), T)])
    save(fig, "wire_route")


def aft_coverage():
    """Aft antennas alone at three look-down angles, wings and nacelles included."""
    az = np.radians(COV["az"] + [360])
    fig, axs = plt.subplots(2, 2, figsize=(11, 12.2), subplot_kw=dict(projection="polar"))
    for ax, (m, title, c) in zip(axs.flat, (
            ("915 crossbar", "River 915 MHz, skid crossbar", O),
            ("2.4 belly pipe", "River 2.4 GHz, port belly pipe", B),
            ("5 belly pipe", "River 5 GHz, starboard belly pipe", P),
            ("915 port skid", "SiK 915 MHz, port skid", O))):
        share = []
        for dep, ls, lw in ((30, ":", 1.6), (10, "-", 2.4), (5, "--", 1.6)):
            g = [(-99 if v is None else v) for v in COV["gain"][m][COV["el"].index(dep)]]
            share.append((dep, round(100 * sum(v > -10 for v in g) / len(g))))
            r = np.clip(np.array(g + g[:1]), -30, 0) + 30
            if dep == 10:
                ax.fill(az, r, color=c, alpha=0.18)
            ax.plot(az, r, color=c, ls=ls, lw=lw, label=f"{dep} deg below")
        ax.set_theta_zero_location("N")
        ax.set_theta_direction(-1)
        ax.set_xticks(np.radians([0, 90, 180, 270]), ["ahead", "stbd", "astern", "port"])
        ax.set_ylim(0, 30)
        ax.set_yticks([10, 20, 30], ["-20", "-10", "0 dB"], fontsize=8)
        ax.set_title(f"{title}\nwithin 10 dB of best: " + ", ".join(
            f"{s}% at {d}\u00b0" for d, s in reversed(share)), fontsize=10.5, fontweight="bold")
        ax.legend(fontsize=8, loc="lower left", bbox_to_anchor=(-0.12, -0.12))
    save(fig, "aft_coverage", "ENGINEERING REVIEW REQUIRED. Aft antennas alone. Ground station 5, "
         "10 or 30 degrees below, level cruise. Hull, gear, wings, nacelles; no payload. "
         "Ideal dipoles.")


def coverage():
    az = np.radians(COV["az"] + [360])
    i = COV["el"].index(10)
    sets = (("915 MHz, port spine + crossbar",
             (("915 port spine", O, "-"), ("915 crossbar", O, "--"))),
            ("2.4 GHz, nose probe + pipe", (("2.4 port probe", B, "-"),
                                            ("2.4 belly pipe", B, "--"))),
            ("5 GHz, nose fork + pipe", (("5 port fork", P, "-"), ("5 belly pipe", P, "--"))),
            ("915 MHz, one skid", (("915 port skid", O, "-"),)))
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
         "level flight. Ray-cast on the hull; gear, wings, nacelles included. Ideal dipoles.")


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
    links = (("915 skid", 915, 20, 0, 5.5, -112),
             ("915 crossbar", 915, 20, 3, 5.5, -112),
             ("2.4 ZigBee", 2440, 15, 3, 3, -85), ("5 Wi-Fi 6 Mbps", 5500, 16, 3, 14, -82))
    for name, f, tx, extra, ground_gain, sens in links:
        row = []
        for nm in (0.1, 0.25, 0.5, 1, 2):
            path = 32.44 + 20 * math.log10(nm * 1.852) + 20 * math.log10(f)
            row.append(round(tx + 2.15 - 10 - extra + ground_gain - path - sens))
        print(f"{name:16s} margin dB at 0.1/0.25/0.5/1/2 nm:", row)


for draw in (overview, spines, nose, stern, others, aft_coverage, coverage, ground, margins):
    draw()
