"""Brief S7-FM5 figure: winch slip shed point vs pawl-spring set-screw drift.

Shed tension scales linearly with spring force (CARGO_WINCH_SPECIFICATION.md 3.4).
Spring rate k is ASSUMED (no spring sourced); M3 coarse pitch 0.5 mm (ISO 261).
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

SHED_N, SPRING_N, PITCH = 8.0, 1.0, 0.5
turns = np.linspace(-2, 2, 81)
fig, ax = plt.subplots(figsize=(7, 4.2))
for k in (0.1, 0.2, 0.4):  # N/mm, ASSUMED range for a soft 1 N spring
    f = np.clip(SPRING_N + k * turns * PITCH, 0, None)
    lbl = f"k = {k} N/mm ({k * 25.4 / 4.448:.2f} lbf/in) ASSUMED"
    ax.plot(turns, SHED_N * f / SPRING_N / 4.448, label=lbl)
ax.axhline(SHED_N / 4.448, color="k", lw=0.8, ls="--", label="set point 1.80 lbf (8.0 N)")
ax.axhline(2.5 * 1.11 / 4.448, color="r", lw=0.8, label="8 oz payload at 2.5 g, 0.62 lbf")
ax.set_xlabel("set-screw drift, turns (+ = tighter)")
ax.set_ylabel("line tension at shed, lbf")
ax.set_title("FM5: shed point drift if the set screw turns")
ax.legend(fontsize=7); ax.grid(alpha=.3)
fig.text(0.01, 0.01, "ENGINEERING REVIEW REQUIRED", fontsize=7, color="gray")
fig.tight_layout(); fig.savefig("docs/figures/brief_s7_fm5_shed_drift.png", dpi=150)
