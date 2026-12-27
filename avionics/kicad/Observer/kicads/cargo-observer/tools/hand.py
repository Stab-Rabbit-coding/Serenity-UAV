"""Place hand-designed tracks/vias, keep them only if DRC adds no copper errors.
usage: hand.py BOARD JSON   JSON = {"name":..., "net":..., "width":w, "tracks":[[layer,[[x,y],...]],...], "vias":[[x,y],...]}"""
import sys, json, math, shutil, subprocess
import pcbnew
LID = {'F.Cu': pcbnew.F_Cu, 'In2.Cu': pcbnew.In2_Cu, 'In3.Cu': pcbnew.In3_Cu, 'B.Cu': pcbnew.B_Cu}
COPPER = ('clearance', 'shorting_items', 'tracks_crossing', 'hole_clearance', 'hole_to_hole', 'copper_edge_clearance',
          'via_dangling', 'track_dangling', 'solder_mask_bridge', 'annular_width', 'items_not_allowed')
def drc(board):
    subprocess.run(['kicad-cli', 'pcb', 'drc', '--severity-all', '--format', 'json', '-o', 'drc_hand.json', board], capture_output=True)
    d = json.load(open('drc_hand.json'))
    return [v for v in d['violations'] if v['type'] in COPPER], len(d['unconnected_items'])
def place(board, job):
    bad0, unc0 = drc(board)
    shutil.copy(board, board + '.bak')
    b = pcbnew.LoadBoard(board); nt = b.FindNet(job['net'])
    V = lambda x, y: pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y))
    for L, pts in job.get('tracks', []):
        for a, c in zip(pts, pts[1:]):
            t = pcbnew.PCB_TRACK(b); t.SetStart(V(*a)); t.SetEnd(V(*c)); t.SetWidth(pcbnew.FromMM(job['width']))
            t.SetLayer(LID[L]); t.SetNet(nt); b.Add(t)
    for x, y in job.get('vias', []):
        v = pcbnew.PCB_VIA(b); v.SetPosition(V(x, y)); v.SetDrill(pcbnew.FromMM(0.3)); v.SetWidth(pcbnew.FromMM(0.5), pcbnew.F_Cu)
        v.SetViaType(pcbnew.VIATYPE_THROUGH); v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu); v.SetNet(nt); b.Add(v)
    pcbnew.ZONE_FILLER(b).Fill(b.Zones()); pcbnew.SaveBoard(board, b)
    # KiCad 9.0.2 SWIG: PCB_VIA.SetWidth() does not take -> patch size-~0 vias to 0.5 mm
    import re
    t = open(board).read()
    t = re.sub(r'(\(via\s*\n\s*\(at [^)]*\)\s*\n\s*)\(size ([0-9.e-]+)\)',
               lambda m: m.group(1) + ('(size 0.5)' if float(m.group(2)) < 0.1 else f'(size {m.group(2)})'), t)
    open(board, 'w').write(t)
    bad, unc = drc(board)
    if len(bad) > len(bad0):
        shutil.copy(board + '.bak', board)
        return False, [[i['description'][:60] for i in v['items']] for v in bad if v not in bad0][:6], unc0
    return True, None, (unc0, unc)
if __name__ == '__main__':
    job = json.load(open(sys.argv[2]))
    ok, why, unc = place(sys.argv[1], job)
    print(job['name'], 'KEPT' if ok else 'REJECTED', why if why else '', 'unconnected', unc)
