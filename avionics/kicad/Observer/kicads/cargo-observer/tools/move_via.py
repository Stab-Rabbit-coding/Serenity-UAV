"""move_via.py BOARD X Y NEWX NEWY [STUB_LAYER STUB_FROM_X STUB_FROM_Y WIDTH]

Text-level via move (KiCad 9.0.2 SWIG cannot reliably edit locked vias).
Moves the via whose (at X Y) matches exactly, then optionally adds a stub
segment on STUB_LAYER from (STUB_FROM_X, STUB_FROM_Y) to the new position on
the via's net, so a via that was connected by overlapping a pad stays
connected.  Prints the net id.  Gate the result with kicad-cli DRC.

Written by Claude Opus 5.5 (AI), 2026-12-27.  MIT license.
"""
import re
import sys
import uuid


def _m(pat, txt):
    """re.search that fails loudly instead of returning None (mypy union-attr)."""
    m = re.search(pat, txt)
    if m is None:
        raise ValueError(f'pattern {pat!r} not found')
    return m

board, x, y, nx, ny = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5]
s = open(board).read()
pat = re.compile(r'(\(via\s*\(at )' + re.escape(x) + ' ' + re.escape(y) + r'(\))')
hits = pat.findall(s)
if len(hits) != 1:
    sys.exit(f'expected exactly one via at {x} {y}, found {len(hits)}')
m = pat.search(s)
if m is None:
    sys.exit('via pattern vanished')
net = _m(r'\(net (\d+)\)', s[m.end():m.end() + 300]).group(1)
s = s[:m.start()] + m.group(1) + f'{nx} {ny}' + m.group(2) + s[m.end():]
if len(sys.argv) > 6:
    layer, fx, fy, w = sys.argv[6], sys.argv[7], sys.argv[8], sys.argv[9]
    seg = (f'\t(segment\n\t\t(start {fx} {fy})\n\t\t(end {nx} {ny})\n\t\t(width {w})\n'
           f'\t\t(layer "{layer}")\n\t\t(net {net})\n\t\t(uuid "{uuid.uuid4()}")\n\t)\n')
    k = s.rfind('\n\t(via\n') + 1
    s = s[:k] + seg + s[k:]
open(board, 'w').write(s)
print('moved via net', net)
