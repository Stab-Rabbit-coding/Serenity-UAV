"""Length-tune one conductor of an emitted pair with rectangular bumps.

usage: tune_pair.py BOARD PATH_JSON LINE(P|N) LAYER X0 Y0 X1 Y1 OUT_DX OUT_DY Y_START [N_BUMPS]
The segment (X0,Y0)-(X1,Y1) of LINE on LAYER (axis-aligned) gets N_BUMPS
rectangular bumps pushed toward (OUT_DX,OUT_DY) - away from the partner
conductor - starting at Y_START (or X_START for a horizontal segment), each
0.5 mm wide with 0.5 mm between bumps.  Bump height = |skew| / (2 * N_BUMPS),
so the added length (2h per bump) cancels the pair's skew exactly.  The pair's
copper is ripped and re-emitted; run DRC afterwards.  Bumps decouple the pair
locally - keep them next to the turn that caused the mismatch."""
import sys, json, math
sys.path.insert(0, 'tools')
import pcbnew, emit_pair as ep
B, pj, which, layer = sys.argv[1:5]
x0, y0, x1, y1, odx, ody, s0 = map(float, sys.argv[5:12]); nb = int(sys.argv[12]) if len(sys.argv) > 12 else 3
J = json.load(open(pj)); lines, vias = ep.build_lines(J)
lp, ln = ep.length(lines['P']), ep.length(lines['N']); skew = lp - ln
assert (skew > 0) == (which == 'N'), f'{which} is not the short conductor (skew {skew:+.3f})'
h = abs(skew) / (2 * nb)
vert = abs(x1 - x0) < 1e-6
sgn = 1 if (y1 > y0 if vert else x1 > x0) else -1
for i, (L, pts) in enumerate(lines[which]):
    if L != layer: continue
    for j, (a, c) in enumerate(zip(pts, pts[1:])):
        if math.hypot(a[0] - x0, a[1] - y0) < 0.02 and math.hypot(c[0] - x1, c[1] - y1) < 0.02:
            new = [a]
            for k in range(nb):
                t0 = s0 + sgn * k * 1.0; t1 = t0 + sgn * 0.5
                if vert:
                    new += [(x0, t0), (x0 + odx * h, t0), (x0 + odx * h, t1), (x0, t1)]
                else:
                    new += [(t0, y0), (t0, y0 + ody * h), (t1, y0 + ody * h), (t1, y0)]
            new.append(c)
            lines[which][i] = (L, pts[:j] + new + pts[j + 2:])
            break
    else:
        continue
    break
else:
    sys.exit('segment not found')
lp2, ln2 = ep.length(lines['P']), ep.length(lines['N'])
# rip in a separate process (KiCad 9.0.2 SWIG is unstable after Remove() in-session)
import subprocess
subprocess.run([sys.executable, 'tools/rip_nets.py', B, J['P'], J['N']], check=True, capture_output=True)
ep.emit(B, J, lines, vias)
json.dump({'h': h, 'before': [lp, ln], 'after': [lp2, ln2]}, open(pj.replace('.json', '_tune.json'), 'w'))
print(f'bump h {h:.3f} mm x{nb}: P {lp2:.3f}  N {ln2:.3f}  skew {lp2 - ln2:+.3f} mm')
