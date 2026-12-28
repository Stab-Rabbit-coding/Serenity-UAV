"""Seeded order search for the 12 RGMII nets: restore the ripped base, route in a
shuffled order with step3, two passes, keep the board with the fewest opens.

Written by Claude Opus 5.5 (AI), 2026-12-27, for the cargo Observer Rev U4 routing.  MIT license.
"""
import random, subprocess, shutil
N = ['RGMII_K2S_C','RGMII_K2S_CTL','RGMII_K2S_D0','RGMII_K2S_D1','RGMII_K2S_D2','RGMII_K2S_D3',
     'RGMII_S2K_C','RGMII_S2K_CTL','RGMII_S2K_D0','RGMII_S2K_D1','RGMII_S2K_D2','RGMII_S2K_D3']
best = (99, None)
for seed in range(int(__import__("sys").argv[1]), int(__import__("sys").argv[2])):
    shutil.copy('work_rg_base.kicad_pcb', 'work.kicad_pcb')
    o = N[:]; random.Random(seed).shuffle(o)
    fails = None
    for p in range(2):
        out = subprocess.run(['/usr/bin/python3', 'tools/step3.py'] + o, capture_output=True, text=True, errors='replace').stdout
        fails = [l.split(']')[0][1:] for l in out.splitlines() if 'NO PATH' in l or 'REJECTED' in l]
        o = fails
        if not fails: break
    print(seed, len(fails), fails, flush=True)
    if len(fails) < best[0]:
        best = (len(fails), seed); shutil.copy('work.kicad_pcb', 'work_rg_best.kicad_pcb')
    if not fails: break
print('best', best)
