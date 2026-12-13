#!/usr/bin/env python3
"""nozzle64_cfd/beam.py -- flap bending from a distributed wall pressure (CFD or 1-D).

Per-flap line load q(s) = p(s) * 2 pi r(s) / 8 on a cantilever clamped at the hinge (s = 0).
Prints, for unit flexural rigidity scaled to EI = E b t^3 / 12, the tip deflection, the largest
|deflection| along the flap and the root bending moment.  Positive = outward (opening).
Usage: python3 beam.py POST_JSON [POST_JSON ...]   License: MIT.
"""
import json
import math
import sys

import numpy as np


def bend(s, q):
    M = np.array([np.trapezoid(q[i:] * (s[i:] - s[i]), s[i:]) if i < len(s) - 1 else 0.0
                  for i in range(len(s))])
    th = np.concatenate([[0.0], np.cumsum(0.5 * (M[1:] + M[:-1]) * np.diff(s))])
    w = np.concatenate([[0.0], np.cumsum(0.5 * (th[1:] + th[:-1]) * np.diff(s))])
    return M, w


for f in sys.argv[1:]:
    d = json.load(open(f))
    s = np.array(d["s_mm"]) / 1000
    r = np.array(d["r_mm"]) / 1000
    for key in ("p_cfd_Pa", "p_1d_Pa"):
        q = np.array(d[key]) * 2 * math.pi * r / 8
        M, w = bend(s, q)          # w in m * (N m^2)/EI -> divide by EI later
        i = int(np.argmax(np.abs(w)))
        print(json.dumps({"case": f.split("/")[-1], "load": key, "M_root_Nmm": M[0] * 1000,
                          "w_tip_per_EI": w[-1], "w_maxabs_per_EI": w[i],
                          "s_at_max_mm": s[i] * 1000,
                          "M_maxabs_Nmm": float(M[np.argmax(np.abs(M))] * 1000)}))
