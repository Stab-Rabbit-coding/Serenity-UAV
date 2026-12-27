"""Courtyard boxes (board coords) parsed from the .kicad_pcb text.
The KiCad 9.0.2 SWIG GetCourtyard() / GraphicalItems() crash here, so the
fp_line/fp_rect/fp_circle CrtYd primitives are read directly and rotated
by the footprint angle (any angle; bbox of rotated corners)."""
import re, math
def _fps(t):
    for m in re.finditer(r'\n\t\(footprint ', t):
        s = m.start() + 1; d = 0; j = s
        while True:
            c = t[j]
            if c == '(': d += 1
            elif c == ')':
                d -= 1
                if d == 0: break
            j += 1
        yield t[s:j + 1]
def boxes(path):
    t = open(path).read(); out = {}
    for fp in _fps(t):
        ref = re.search(r'\(property "Reference" "([^"]+)"', fp).group(1)
        at = re.search(r'\n\t\t\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)', fp)
        x0, y0, a = float(at[1]), float(at[2]), float(at[3] or 0)
        side = 'B' if '(layer "B.Cu")' in fp[:300] else 'F'
        pts = []
        for m in re.finditer(r'\(fp_(?:line|rect)\s*\(start ([-\d.]+) ([-\d.]+)\)\s*\(end ([-\d.]+) ([-\d.]+)\)[\s\S]*?\(layer "([^"]+)"\)', fp):
            if 'CrtYd' in m[5]: pts += [(float(m[1]), float(m[2])), (float(m[3]), float(m[4])), (float(m[1]), float(m[4])), (float(m[3]), float(m[2]))]
        for m in re.finditer(r'\(fp_circle\s*\(center ([-\d.]+) ([-\d.]+)\)\s*\(end ([-\d.]+) ([-\d.]+)\)[\s\S]*?\(layer "([^"]+)"\)', fp):
            if 'CrtYd' in m[5]:
                cx, cy = float(m[1]), float(m[2]); r = math.hypot(float(m[3]) - cx, float(m[4]) - cy)
                pts += [(cx - r, cy - r), (cx + r, cy + r), (cx - r, cy + r), (cx + r, cy - r)]
        if not pts: continue
        th = math.radians(-a)   # KiCad: +angle is CCW on screen (y down)
        P = [(x0 + px * math.cos(th) - py * math.sin(th), y0 + px * math.sin(th) + py * math.cos(th)) for px, py in pts]
        out[ref] = (side, min(p[0] for p in P), min(p[1] for p in P), max(p[0] for p in P), max(p[1] for p in P))
    return out
