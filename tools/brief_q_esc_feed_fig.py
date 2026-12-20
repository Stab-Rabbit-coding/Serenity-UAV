#!/usr/bin/env python3
"""brief_q_esc_feed_fig.py -- the check sheet for Brief Q (how ESC power reaches the ESC bays).

Reads the JSON and route polylines written by tools/nacelle64_esc_feed_options.py, and the
exact-mesh margins written by tools/nacelle64_esc_feed_exact.py, and draws one panel per check of
the avionics / power-electrical check set (docs/DOC_TEMPLATES.md), plus the airframe Canonical
shape check because several options change the outer mould line.

Usage:   /usr/bin/python3 tools/brief_q_esc_feed_fig.py JSON EXACT_JSON PATHS_NPZ OUT_PNG
Example: /usr/bin/python3 tools/brief_q_esc_feed_fig.py \\
             docs/figures/brief_q_esc_feed_options.json docs/figures/brief_q_esc_feed_exact.json \\
             /tmp/briefq_paths.npz docs/figures/brief_q_esc_feed_checks.png
         (options and exact JSON as merged in the brief; the route npz is the corridor tool's
         --paths output, Q1/Q2/Q4/Q5 and Q6 runs merged)
Needs:   numpy, matplotlib.

Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP (GitHub Stab-Rabbit-coding) -- owner request
         2026-12-20.
AI note: Figure tool by Claude (Claude Opus 5.5, Anthropic), 2026-12-20, per AGENTS.md sec. 3.
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

STAMP = "Analytical, unreviewed - ENGINEERING REVIEW REQUIRED"
MM = 25.4
# bay table ESC_BAYS (nacelle_pod_64mm_tandem.scad): az, z0, z1; panel span drawn +/- 25 deg
BAYS = {"A power": (210, 111.1, 157.4), "A logic": (268, 67.4, 105.4),
        "B power": (78, 73.4, 133.7), "B logic": (136, 135.4, 157.4)}
DISC = (0.0, 61.09 - 7.0, 61.09 + 7.0)          # disconnect bay (ESC_DISC_Z +/- H/2), pylon face
COL = {"Q1": "#1f77b4", "Q2": "#d62728", "Q3": "#9467bd", "Q4": "#ff7f0e", "Q5": "#2ca02c",
       "Q6": "#17becf", "Q4e": "#bcbd22"}
# routing order shown per option: the order with the better exact result (Brief Q)
ORD = {"Q1": "B first", "Q4": "B first", "Q5": "B first", "Q6": "A first", "Q4e": "A first"}
W4 = ("ESC A +", "ESC A -", "ESC B +", "ESC B -")


def bars(ax, labels, vals, limit=None, unit="", fmt="{:.3f}", higher_ok=True, colors=None):
    y = np.arange(len(vals))
    c = colors or ["#3a9a5a" if (limit is None or (v >= limit if higher_ok else v <= limit))
                   else "#d03030" for v in vals]
    ax.barh(y, vals, color=c)
    if limit is not None:
        ax.axvline(limit, color="k", ls="--", lw=1)
    ax.set_yticks(y, labels, fontsize=8)
    for i, v in enumerate(vals):
        ax.text(v, i, " " + fmt.format(v) + " " + unit, va="center", fontsize=7.5)
    ax.invert_yaxis()


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("json", type=Path)
    ap.add_argument("exact", type=Path)
    ap.add_argument("paths", type=Path)
    ap.add_argument("out", type=Path)
    a = ap.parse_args(argv)
    R = json.loads(a.json.read_text())
    E = json.loads(a.exact.read_text())
    P = dict(np.load(a.paths))
    ru = R["rules"]
    gpm, opm, amp = ru["g_per_m"], ru["ohm_per_m"], ru["i_sustained_a"]
    jg, jo = ru["q6_g_per_m"], ru["q6_ohm_per_m"]

    fig, ax = plt.subplots(2, 4, figsize=(24, 12.5))
    titles = ["1  Electrical engineering", "2  Function: routes (starboard), better routing order",
              "3  Structural integrity: worst skin and dam margin, exact mesh",
              "4  Mechanism and component interactions", "5  Weight and balance: pod copper",
              "6  Harness, fastener and mounting fit", "7  Thermal load",
              "8  Canonical shape: outward departure"]
    for x, ttl in zip(ax.flat, titles):
        x.set_title(ttl, loc="left", fontsize=10, fontweight="bold")
    fig.suptitle("Brief Q - how the 10 AWG ESC power reaches the ESC power bays (64 mm nacelle).  "
                 + STAMP, fontsize=12)

    # copper per nacelle (mm): silicone feeds as built + jumpers (order per ORD)
    feeds = sum(R["Q2"][k]["old_length_mm"] for k in R["Q2"] if k != "depth")

    def ln(opt, names):
        return sum(R[opt][ORD[opt]][n].get("length_lb_mm", float("nan")) for n in names)
    sil = {"Q1": feeds + ln("Q1", W4), "Q2": sum(R["Q2"][k]["length_mm"] for k in W4),
           "Q4": feeds + ln("Q4", W4), "Q4e": feeds, "Q5": ln("Q5", W4), "Q6": feeds}
    etfe = {"Q6": ln("Q6", W4), "Q4e": ln("Q4e", W4)}
    ks = list(sil)
    lab = {"Q1": "Q1 keep bay,\nsilicone jumpers", "Q2": "Q2 C1 flank\n(jumpers not routed)",
           "Q4": "Q4 swap A boards\n(motor-2 leads not drawn)",
           "Q5": "Q5 direct from chamber\n(3 of 4 wires: no route)",
           "Q4e": "Q4e swap A boards,\nETFE jumpers",
           "Q6": "Q6 keep bay,\nthin-wall ETFE jumpers"}
    loss = {k: sil[k] / 1000 * opm * amp ** 2 + etfe.get(k, 0) / 1000 * jo * amp ** 2 for k in ks}
    mass = {k: sil[k] / 1000 * gpm + etfe.get(k, 0) / 1000 * jg for k in ks}

    # 1 electrical
    bars(ax[0, 0], [lab[k] for k in ks], [loss[k] for k in ks], unit="W", fmt="{:.1f}",
         colors=[COL[k] for k in ks])
    ax[0, 0].set_xlabel(f"I^2 R in one pod at {amp:g} A per conductor (W)\n"
                        f"silicone {opm * 1000:.2f} mohm/m nominal (Daburn 2617/10); ETFE "
                        f"{jo * 1000:.2f} mohm/m max (GS22759-34-10)")

    # 2 function: route map
    f = ax[0, 1]

    def wrap(az):
        az = np.asarray(az, float) % 360
        return np.where(az > 190, az - 360, az)
    for nm, (az, z0, z1) in BAYS.items():
        c = float(wrap(az))
        f.add_patch(Rectangle((c - 25, z0), 50, z1 - z0, fc="#dddddd", ec="k", lw=0.6))
        f.text(c, (z0 + z1) / 2, nm, ha="center", fontsize=7)
    f.add_patch(Rectangle((-18, DISC[1]), 36, DISC[2] - DISC[1], fc="#ffe9a8", ec="k", lw=0.6))
    f.text(0, DISC[2] + 1, "disconnect bay", ha="center", fontsize=7)
    f.add_patch(Rectangle((-15, 86), 30, 42, fc="none", ec="#555", ls=":", lw=0.8))
    f.text(0, 130, "bend chamber", ha="center", fontsize=7)
    seen = set()
    for key, p in P.items():
        opt = key.split("_")[0]
        if opt in ("Q2", "Q4e") or (ORD[opt].replace(" ", "_") not in key):
            continue
        azs = wrap(np.degrees(np.arctan2(p[:, 1], p[:, 0])))
        f.plot(azs, p[:, 2], color=COL[opt], lw=2.2 if opt == "Q6" else 1.1,
               ls="-" if "_A_" in key else "--", label=None if opt in seen else lab[opt].replace(
                   "\n", " "))
        seen.add(opt)
    f.set_xlim(-175, 195)
    f.set_ylim(0, 165)
    f.set_xlabel("azimuth (deg): 0 pylon face, +90 ventral, 180 outboard, -90 dorsal\n"
                 "solid = ESC A wires, dashed = ESC B wires")
    f.set_ylabel("Z station from the intake (mm)")
    f.legend(fontsize=6.5, loc="lower left")

    # 3 structural: exact-mesh worst margin per option (B pair first), skin and dam
    st = ax[0, 2]
    opts = ["Q1", "Q4", "Q4e", "Q5", "Q6"]
    xs = np.arange(len(opts))
    for j, (rule, col) in enumerate((("skin", "#555"), ("dam", "#bbb"))):
        v = []
        for o in opts:
            od = ORD[o].replace(" ", "_")
            ks_ = [f"{o}_{od}_{n.replace(' ', '_')}" for n in W4]
            if o in ("Q4", "Q4e") and rule == "dam":    # A pair enters the housing (slot)
                ks_ = ks_[2:]
            v.append(min(E[k][rule]["min_mm"] for k in ks_) / MM
                     if all(k in E for k in ks_) else float("nan"))
        st.bar(xs + (j - 0.5) * 0.38, v, 0.36, color=col, label=f"{rule} margin")
        for x_, y_ in zip(xs + (j - 0.5) * 0.38, v):
            if np.isnan(y_):
                st.text(x_, 0, "no route", ha="center", va="top", fontsize=7, rotation=90)
                continue
            st.text(x_, y_, f"{y_:+.3f}", ha="center", va="bottom" if y_ >= 0 else "top",
                    fontsize=7)
    st.axhline(0, color="k", lw=0.8)
    st.set_xticks(xs, opts)
    st.set_ylabel("worst margin over the 4 wires (in); < 0 = short of the rule")
    st.legend(fontsize=7, loc="upper right")
    st.set_xlabel("rules: skin 0.060 in, dam 0.071 in to other service paths\n"
                  "Q4/Q4e dam: B pair only (the A pair is meant to cut into the housing)")

    # 4 mechanism
    m = ax[0, 3]
    m.axis("off")
    m.text(0, 1, "\n".join([
        "The dorsal gap behind the H1 housing holds the servo stub and lune leads:",
        "no A wire may use it. Every A pair wraps the forward ring.",
        "Q1  A- has no legal route (best 0.070 in channel r vs 0.128 in rule)",
        "Q2  four feeds round the forward ring; new outboard pocket and cover;",
        "    reopens the decided OD-17 feed path in the ring",
        "Q3  H1 housing raised 0.10 in; power over the A logic board (not re-measured)",
        "Q4  A power board to the az 268 slot (+0.31 in), stator vane 210 -> 268",
        "    (NAC-64-LEAD-AZ), motor-2 slot, housing reshaped; A pair wraps",
        "Q4e as Q4 with ETFE jumpers: A- 1.0 in into the slot, A+ wraps",
        "Q5  only B+ routes; disconnect bay retired (NAC-64-ASM-03)",
        "Q6  as Q1 hardware; jumpers 0.134 in ETFE: B+ 1.5 in, B- 2.6 in ventral;",
        "    A pair ventral round the forward ring and up the outboard flank",
        "    (7.0 in each). Static wire: no twist. Second wire type in the pod"]),
        va="top", fontsize=7, family="monospace")

    # 5 weight
    bars(ax[1, 0], [lab[k] for k in ks], [mass[k] for k in ks], unit="g", fmt="{:.0f}",
         colors=[COL[k] for k in ks])
    ax[1, 0].set_xlabel(f"10 AWG in one pod (g): silicone {gpm} g/m, ETFE {jg} g/m max\n"
                        "lengths are lower bounds (string-pulled, not bend-smoothed)")

    # 6 harness fit: C1 pocket stack vs skin
    dep = R["Q2"]["depth"]
    h = ax[1, 1]
    need, smin, smax = dep["stack_needed_r_mm"], dep["skin_r_min_mm"], dep["skin_r_max_mm"]
    h.barh([0], [need / MM], color="#d62728")
    h.barh([1], [smax / MM], color="#7f7f7f")
    h.barh([2], [smin / MM], color="#bbbbbb")
    h.set_yticks([0, 1, 2], ["Q2 C1 stack: bore wall + insert +\nlug + wire + cover",
                             "skin radius (max over pocket)", "skin radius (min over pocket)"],
                 fontsize=8)
    for i, val in enumerate([need, smax, smin]):
        h.text(val / MM, i, f" {val / MM:.3f} in", va="center", fontsize=8)
    h.set_xlim(1.5, 2.0)
    h.invert_yaxis()
    h.set_xlabel(f"radius from duct axis (in): C1 cover stands {dep['cover_proud_in'][0]:.3f}-"
                 f"{dep['cover_proud_in'][1]:.3f} in proud.  Q1/Q6 keep the built bay and studs")

    # 7 thermal
    t = ax[1, 2]
    for amps, ls in ((amp, "-"), (63.0, "--")):
        t.plot([0, 1000], [0, opm * amps ** 2], ls, color="k",
               label=f"silicone, {amps:g} A ({'design' if amps == amp else 'short-time'})")
    t.plot([0, 1000], [0, jo * amp ** 2], ":", color=COL["Q6"], label=f"ETFE, {amp:g} A")
    for k in ks:
        L = sil[k] + etfe.get(k, 0)
        t.plot(L, loss[k], "o", color=COL[k], label=lab[k].replace("\n", " "))
    t.set_xlabel("10 AWG length in the pod (mm)")
    t.set_ylabel("I^2 R (W)")
    t.legend(fontsize=6.3)
    t.text(20, opm * 63 ** 2 * 0.62, "wire temperature in a foam-walled channel: NOT computed\n"
           "(NAC-64-FEED-THERM tests the spar run only)", fontsize=7)

    # 8 canonical shape: outward departure = a pad that restores the 0.060 in skin, or the part
    pad = {}
    for o in ("Q1", "Q4", "Q4e", "Q6"):
        pad[o] = max(0.0, -min(E[f"{o}_{ORD[o].replace(' ', '_')}_{n.replace(' ', '_')}"]
                               ["skin"]["min_mm"]
                               for n in W4)) / MM
    oml = [("Q1 skin pad", pad["Q1"]), ("Q2 cover, max", dep["cover_proud_in"][1]),
           ("Q3 housing top", 0.100), ("Q4 skin pad", pad["Q4"]),
           ("Q4e skin pad", pad["Q4e"]), ("Q6 skin pad", pad["Q6"])]
    bars(ax[1, 3], [o[0] for o in oml], [o[1] for o in oml], limit=0.038, unit="in",
         higher_ok=False)
    ax[1, 3].set_xlabel("outward departure from today's mould line (in); a pad restores the\n"
                        "0.060 in skin over the worst exact-mesh point.  Dashed = 0.038 in, the\n"
                        "largest accepted (Brief I X3, owner 2026-11-28)")

    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(a.out, dpi=90)
    print(f"wrote {a.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
