"""Seeded order search for the 12 RGMII nets: restore the ripped base, route in a
seed-dependent order with step3, two passes, keep the board with the fewest opens.

The order is a deterministic SHA-256 ranking of (seed, net name). This is not a
security function, but it uses hashlib rather than the `random` module so the
order is reproducible across Python versions and DevSkim DS148264 is not raised.

usage: rg_search.py FIRST_SEED LAST_SEED   (run from the scratch work directory)

Written by Claude Opus 5.5 (AI), 2026-12-27, for the cargo Observer Rev U4 routing.  MIT license.
"""
import hashlib
import shutil
import subprocess
import sys
from typing import List, Optional, Tuple

N = ['RGMII_K2S_C', 'RGMII_K2S_CTL', 'RGMII_K2S_D0', 'RGMII_K2S_D1', 'RGMII_K2S_D2', 'RGMII_K2S_D3',
     'RGMII_S2K_C', 'RGMII_S2K_CTL', 'RGMII_S2K_D0', 'RGMII_S2K_D1', 'RGMII_S2K_D2', 'RGMII_S2K_D3']


def order(seed: int) -> List[str]:
    """Net order for one seed: sort by SHA-256 of 'seed:name'."""
    return sorted(N, key=lambda n: hashlib.sha256(f'{seed}:{n}'.encode()).hexdigest())


def main() -> None:
    best: Tuple[int, Optional[int]] = (99, None)
    for seed in range(int(sys.argv[1]), int(sys.argv[2])):
        shutil.copy('work_rg_base.kicad_pcb', 'work.kicad_pcb')
        o = order(seed)
        fails: List[str] = []
        for _ in range(2):
            out = subprocess.run(['/usr/bin/python3', 'tools/step3.py'] + o,
                                 capture_output=True, text=True, errors='replace', check=False).stdout
            fails = [ln.split(']')[0][1:] for ln in out.splitlines() if 'NO PATH' in ln or 'REJECTED' in ln]
            o = fails
            if not fails:
                break
        print(seed, len(fails), fails, flush=True)
        if len(fails) < best[0]:
            best = (len(fails), seed)
            shutil.copy('work.kicad_pcb', 'work_rg_best.kicad_pcb')
        if not fails:
            break
    print('best', best)


if __name__ == '__main__':
    main()
