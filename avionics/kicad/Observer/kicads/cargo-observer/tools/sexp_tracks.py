"""Pure-text access to (segment ...) / (via ...) blocks of a .kicad_pcb (KiCad 9 format)."""
import re
SEG = re.compile(r'\n\t\(segment\n.*?\n\t\)', re.S)
VIA = re.compile(r'\n\t\(via\n.*?\n\t\)', re.S)
def parse_seg(blk):
    s = re.search(r'\(start ([-\d.]+) ([-\d.]+)\)', blk); e = re.search(r'\(end ([-\d.]+) ([-\d.]+)\)', blk)
    w = re.search(r'\(width ([\d.]+)\)', blk); L = re.search(r'\(layer "([^"]+)"\)', blk); n = re.search(r'\(net (\d+)\)', blk)
    return dict(s=(float(s[1]), float(s[2])), e=(float(e[1]), float(e[2])), w=float(w[1]), layer=L[1], net=int(n[1]), blk=blk)
def netcodes(txt):
    return {m[2]: int(m[1]) for m in re.finditer(r'\n\t\(net (\d+) "([^"]*)"\)', txt)}
