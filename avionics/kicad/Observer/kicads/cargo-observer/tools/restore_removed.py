"""restore_removed.py OLD_BOARD BOARD NET[,NET...]

Re-insert, at their ORIGINAL positions, the segments/vias of the named nets that exist in
OLD_BOARD but were removed from BOARD (e.g. a placement rip), then iterate kicad-cli DRC and
delete any restored item that takes part in a copper error until none remains.  Restored
copper that now leads nowhere is left for prune_dangling.py.  Text-level (KiCad 9.0.2 SWIG
cannot safely add/remove many items in one session).

Written by Claude Opus 5.5 (AI), 2026-12-27.  MIT license.
"""
import json
import re
import subprocess
import sys
import uuid


def _m(pat, txt):
    """re.search that fails loudly instead of returning None (mypy union-attr)."""
    m = re.search(pat, txt)
    if m is None:
        raise ValueError(f'pattern {pat!r} not found')
    return m

old, board, nets = sys.argv[1], sys.argv[2], set(sys.argv[3].split(','))
COPPER = ('clearance', 'shorting_items', 'tracks_crossing', 'hole_clearance', 'hole_to_hole',
          'copper_edge_clearance', 'annular_width', 'items_not_allowed', 'solder_mask_bridge')
ITEM = re.compile(r'\n\t\((segment|via)\n(.*?)\n\t\)', re.S)


def netmap(txt):
    return {m[1]: m[2] for m in re.finditer(r'^\t\(net (\d+) "([^"]*)"\)', txt, re.M)}


def key(kind, body):
    pts = tuple(re.findall(r'\((?:start|end|at) ([\d.\-]+) ([\d.\-]+)\)', body))
    lay = _m(r'\(layers? ([^)]*)\)', body).group(1)
    return (kind, pts, lay)


so, sb = open(old).read(), open(board).read()
no, nb = netmap(so), netmap(sb)
rev = {v: k for k, v in nb.items()}
have = {key(m[1], m[2]) for m in ITEM.finditer(sb)}
add = []
for m in ITEM.finditer(so):
    nid = _m(r'\(net (\d+)\)', m[2]).group(1)
    if no[nid] not in nets or key(m[1], m[2]) in have:
        continue
    body = re.sub(r'\(net \d+\)', f'(net {rev[no[nid]]})', m[2])
    tag = str(uuid.uuid4())
    body = re.sub(r'\(uuid "[^"]+"\)', f'(uuid "{tag}")', body)
    add.append((tag, f'\n\t({m[1]}\n{body}\n\t)'))
k = sb.rfind('\n\t(via\n')
sb = sb[:k] + ''.join(t for _, t in add) + sb[k:]
open(board, 'w').write(sb)
print('restored', len(add))
tags = {t for t, _ in add}
for it in range(8):
    # refill first, or a restored via is judged against stale plane fills
    subprocess.run([sys.executable, 'tools/refill.py', board], capture_output=True)
    subprocess.run(['kicad-cli', 'pcb', 'drc', '--severity-all', '--format', 'json', '-o',
                    'drc_restore.json', board], capture_output=True)
    d = json.load(open('drc_restore.json'))
    bad = {i['uuid'] for v in d['violations'] if v['type'] in COPPER for i in v['items']} & tags
    print('pass', it, 'restored items in copper errors:', len(bad))
    if not bad:
        break
    sb = open(board).read()
    for m in list(ITEM.finditer(sb))[::-1]:
        u = re.search(r'\(uuid "([^"]+)"\)', m[2])
        if u and u.group(1) in bad:
            sb = sb[:m.start()] + sb[m.end():]
    open(board, 'w').write(sb)
    tags -= bad
print('kept', len(tags))
