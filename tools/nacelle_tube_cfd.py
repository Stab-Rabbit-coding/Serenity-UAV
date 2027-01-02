#!/usr/bin/env python3
"""nacelle_tube_cfd.py -- thrust tube variants of the 64 mm tandem nacelle (OpenFOAM).

Runs tools/nacelle_tandem_thrust_cfd.py (5 deg wedge, two pressure-jump discs) with changed inner
walls only; the canonical outer shape is never touched.  A variant is a dict:
  re     nozzle exit radius [mm]; the iris covers 24.01 to 33.43
  tail   length of a cosine tail cone behind motor 2 [mm]; 0 = none, as built
  nose   station of the spinner nose [mm]; 22.5 as built
  lip    length of the intake lip ellipse inside the duct [mm]; 16 as built
  smooth True fills the hub step at rotor 2 (NOT buildable: the purchased rotor's hub is there)

    python3 tools/nacelle_tube_cfd.py --workdir DIR '{"re": 30}' '{"re": 30, "tail": 45}'
Author: Claude (Claude Opus 5.6, Anthropic) under the direction of Stab-Rabbit-coding, 2027-01-02.
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nacelle_tandem_thrust_cfd as t  # noqa: E402

BUILT: dict[str, Any] = {"re": 33.43, "tail": 0.0, "nose": 22.5, "lip": 16.0, "smooth": False}
Z_END, R_TAIL = 171.95, 2.0                    # [mm] aft end of motor 2; blunt end of the cone


def outline(base: dict[str, Any], v: dict[str, Any]) -> dict[str, Any]:
    """Wall outlines of a variant from the built nacelle's."""
    hub = [(v["nose"], t.EPS), *t.ellipse(v["nose"], t.EPS, 32.5, t.R_HUB, True),
           (41.2, t.R_HUB), (45.2, t.R_CAN)]
    if not v["smooth"]:
        hub += [(103.2, t.R_CAN), (103.2, t.R_HUB), (114.9, t.R_HUB), (118.9, t.R_CAN)]
    hub.append((Z_END, t.R_CAN))
    if v["tail"]:
        hub += [(Z_END + v["tail"] * i / 12, R_TAIL + (t.R_CAN - R_TAIL) * 0.5
                 * (1 + math.cos(math.pi * i / 12))) for i in range(1, 13)]
        hub.append((Z_END + v["tail"], t.EPS))
    else:
        hub += [(176.9, 9.0), (176.9, t.EPS)]
    duct = base["duct"]
    k = next(i for i, p in enumerate(duct) if math.hypot(p[0] - 16.0, p[1] - t.R_BORE) < 1e-6)
    lip = t.ellipse(0.0, 40.0, v["lip"], t.R_BORE, True)
    return {**base, "hub": hub, "duct": [(0.0, 40.0), *lip, *duct[k + 1:]]}


def main() -> int:
    """Command line."""
    ap = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    ap.add_argument("variants", nargs="+", help="JSON of keys to change from BUILT")
    ap.add_argument("--workdir", type=Path, required=True)
    ap.add_argument("--h", type=float, default=0.8, help="mesh size factor")
    ap.add_argument("--iterations", type=int, default=1600)
    a = ap.parse_args()
    a.workdir.mkdir(parents=True, exist_ok=True)
    todo = {f"v{i}": {**BUILT, **json.loads(s)} for i, s in enumerate(a.variants)}
    built = t.geometry

    def geometry(case: str) -> dict[str, Any]:
        return outline(built(case), todo[case]) if case in todo else built(case)
    t.geometry = geometry
    for n, v in todo.items():
        t.EXITS[n] = v["re"]
        t.mesh(n, a.workdir / f"{n}.msh", a.h)

    def run(n: str) -> dict[str, Any]:
        t.run_case(a.workdir, n, 1.0, "", a.iterations)
        return {**todo[n], **t.post(a.workdir / n, n)}
    with ThreadPoolExecutor(4) as ex:
        for r in ex.map(run, todo):
            print(json.dumps(r), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
