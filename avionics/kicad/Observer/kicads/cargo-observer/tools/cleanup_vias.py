"""Rev U4c fab clean-up (2026-12-27): DRC warnings that would reach the drill file.
1. holes_co_located: exact same-net duplicate vias -> keep one.
2. hole_to_hole between two vias of ONE net: drop the router's via, re-end its tracks
   on the kept via (offsets <= 0.35 mm), so no copper is lost.
3. dangling vias / stub tracks reported by DRC -> delete.
Reads the DRC JSON given as argv[2].  Text-level.  usage: BOARD DRC_JSON

Written by Claude Opus 5.5 (AI), 2026-12-27, for the cargo Observer Rev U4 routing.  MIT license.
"""
import sys, re, json


def _m(pat, txt):
    """re.search that fails loudly instead of returning None (mypy union-attr)."""
    m = re.search(pat, txt)
    if m is None:
        raise ValueError(f'pattern {pat!r} not found')
    return m
B, D = sys.argv[1], sys.argv[2]
s = open(B).read(); d = json.load(open(D))
f = lambda v: f'{v:.6g}'
blocks = [(m.start(), m.end(), m.group(1), m.group(2)) for m in re.finditer(r'\n\t\((segment|via)\n(.*?)\n\t\)', s, re.S)]
def pos(body, key):
    return [(float(a), float(b)) for a, b in re.findall(r'\(' + key + r' ([\d.\-]+) ([\d.\-]+)\)', body)]
near = lambda p, q, t=0.002: abs(p[0] - q[0]) < t and abs(p[1] - q[1]) < t
drop, seen, moves = set(), set(), []
# 1. exact duplicates
for i, (a, b_, k, body) in enumerate(blocks):
    if k != 'via': continue
    key = (pos(body, 'at')[0], _m(r'\(net (\d+)', body).group(1))
    kk = (round(key[0][0], 3), round(key[0][1], 3), key[1])
    if kk in seen: drop.add(i)
    seen.add(kk)
# 2. same-net hole_to_hole pairs: (drop pos, keep pos)
for v in d['violations']:
    if v['type'] != 'hole_to_hole': continue
    it = v['items']
    if len({i['description'].split('[')[1].split(']')[0] for i in it}) != 1: continue
    p = [(i['pos']['x'], i['pos']['y']) for i in it]
    # keep the via on a clean 0.005-grid hand position (the pre-placed one), drop the other
    keep = min(p, key=lambda q: (round(q[0] * 1000) % 5) + (round(q[1] * 1000) % 5))
    dp_ = p[1] if keep == p[0] else p[0]
    moves.append((dp_, keep))
for i, (a, b_, k, body) in enumerate(blocks):
    if k == 'via' and any(near(pos(body, 'at')[0], m[0], 0.01) for m in moves): drop.add(i)
# 3. dangling items
# +5V 'dangling' stubs carry a real connection (removing them opened +5V, 2026-12-27): skip
dang = [(i_['pos']['x'], i_['pos']['y'], v['type']) for v in d['violations'] if v['type'] in ('via_dangling', 'track_dangling') for i_ in v['items'] if '[+5V]' not in i_['description']]
for i, (a, b_, k, body) in enumerate(blocks):
    if k == 'via' and any(t == 'via_dangling' and near(pos(body, 'at')[0], (x, y), 0.01) for x, y, t in dang): drop.add(i)
    if k == 'segment':
        se = pos(body, 'start') + pos(body, 'end')
        mid = ((se[0][0] + se[1][0]) / 2, (se[0][1] + se[1][1]) / 2)
        if any(t == 'track_dangling' and (near(mid, (x, y), 0.05) or any(near(q, (x, y), 0.05) for q in se)) for x, y, t in dang):
            drop.add(i)
out, last = [], 0
for i, (a, b_, k, body) in enumerate(blocks):
    seg_txt = s[a:b_]
    if i in drop:
        out.append(s[last:a]); last = b_; continue
    if k == 'segment':
        for dp_, kp in moves:
            for end in ('start', 'end'):
                for q in pos(body, end):
                    if near(q, dp_, 0.01):
                        seg_txt = re.sub(r'\(' + end + r' [\d.\-]+ [\d.\-]+\)', f'({end} {f(kp[0])} {f(kp[1])})', seg_txt, count=1)
        out.append(s[last:a] + seg_txt); last = b_
out.append(s[last:])
s = ''.join(out)
# S2K_D2: the re-ended pre-placed stub became a diagonal into GND pad A29; the
# router's parallel stub (241.1,159.1)->(242.25,159.1)->(242.6,159.45) already connects it
m = re.search(r'\n\t\(segment\n\t\t\(start 241.088 159.105\)\n\t\t\(end 242.6 159.45\)\n.*?\n\t\)', s, re.S)
if m:
    s = s[:m.start()] + s[m.end():]; print('removed S2K_D2 diagonal stub')
open(B, 'w').write(s)
print('dropped', len(drop), 'items; re-ended tracks for', len(moves), 'via pairs')
