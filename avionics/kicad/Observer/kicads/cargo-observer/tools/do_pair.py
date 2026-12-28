"""Route one Ethernet differential pair on work.kicad_pcb (in place).

usage: do_pair.py BOARD PAIRNAME   (PAIRNAME e.g. IN_TX, IN_RX, OUT_TX, OUT_RX)

Geometry (ETH netclass, trial_cargo_6layer_x2.kicad_pro):
  w = 0.20 mm, g = 0.25 mm  -> conductor pitch p = 0.45 mm, d = p/2 = 0.225 mm
  clearance 0.20 mm (ETH/Default netclass) -> centreline keep-off
  w + g/2 + c = 0.525 mm, + 0.04 mm grid margin.
Via pair: 0.5/0.3 mm vias (board min_via_diameter 0.5, annular 0.1) on 0.8 mm
pitch, perpendicular to travel.
"""
import sys, json, math
sys.path.insert(0, 'tools')
import numpy as np, pcbnew
import obst, pair_router as pr

W, G, C = 0.20, 0.25, 0.20
D = (W + G) / 2
VIA_D, VIA_DR, VIA_HALF = 0.5, 0.3, 0.4
GRID = 0.05
LAYERS = ['F.Cu', 'In2.Cu', 'B.Cu']   # In3 references the split In4 plane - not used for ETH
LID = {'F.Cu': pcbnew.F_Cu, 'In2.Cu': pcbnew.In2_Cu, 'In3.Cu': pcbnew.In3_Cu, 'B.Cu': pcbnew.B_Cu}

PAIRS = {
    # name: (Pnet, Nnet, U2 P pad, U2 N pad, T ref, T P pad, T N pad)
    'IN_TX':  ('ETH_IN_KSZ_TXP', 'ETH_IN_KSZ_TXN', 'T1', '1', '2'),
    'IN_RX':  ('ETH_IN_KSZ_RXP', 'ETH_IN_KSZ_RXN', 'T1', '3', '4'),
    'OUT_TX': ('ETH_OUT_KSZ_TXP', 'ETH_OUT_KSZ_TXN', 'T2', '1', '2'),
    'OUT_RX': ('ETH_OUT_KSZ_RXP', 'ETH_OUT_KSZ_RXN', 'T2', '3', '4'),
}


def pad_of(b, ref, num):
    for p in b.FindFootprintByReference(ref).Pads():
        if p.GetNumber() == num:
            return p


def u2_pad_for(b, net):
    for p in b.FindFootprintByReference('U2').Pads():
        if p.GetNetname() == net:
            return p


def mmxy(p):
    return (pcbnew.ToMM(p.GetPosition().x), pcbnew.ToMM(p.GetPosition().y))


# Slow control nets whose COPPER may be ripped and rerouted (their pads stay
# hard obstacles).  Everything else - power, ETH, RGMII, CSI-2 (MIPI D-PHY
# pairs), crystal/bias (KSZ_*), regulator feedback, isolated-domain nets - is
# hard.  Crossing soft copper costs SOFT_COST per grid cell (~ a 1 mm detour
# per 0.05 mm cell) so a rip happens only when the detour would be long.
SOFT = {"SW_RESET_N", "SW_INT_N", "SW_SPI_CS", "SW_SPI_MISO", "SW_SPI_MOSI", "SW_SPI_SCK",
        "TPM_PIRQ", "TPM_RESET_N", "TPM_SPI_CS", "TPM_SPI_MISO", "TPM_SPI_MOSI", "TPM_SPI_SCK",
        "LASER_EN", "MCU_NRST", "MCU_SWCLK", "MCU_SWDIO", "UART_A2M", "UART_M2A",
        "UART_TOF_RX", "UART_TOF_TX", "CAM_RESET_N", "CAM_SCL", "CAM_SDA",
        "RS485_DE", "RS485_RX", "RS485_TX", "RS485_FLT_N", "SOC_PORZ", "+1V2_PG", "+3V3_PG",
        "CANFD_RX", "CANFD_TX"}
SOFT_COST = 4.0      # per 0.05 mm cell inside soft (rippable) copper keep-off
B_COST = 1.0          # extra per-step cost on B.Cu (references In4 +3V3, keep the B leg short)

# Hard keep-outs for new Ethernet copper (mm, x0,y0,x1,y1):
#  * the line-side <-> chip-side gap inside each 749010012A footprint (the
#    transformer's own isolation barrier) - every layer;
#  * the In4 +1V2 island footprint - B.Cu only, so no pair crosses the
#    In4 split (kicad-highspeed pack section 2).
KEEPOUT_ALL = [(202.3, 162.755, 212.0, 170.955),   # T1 inter-row gap
               (202.3, 148.255, 212.0, 156.455)]   # T2 inter-row gap
# Rev U4c: the In4 +1V2 island follows U2 (net -0.75 mm vs Rev U3: +3, -1.5, -0.75 mm)
KEEPOUT_B = [(223.97 - 0.6, 144.33 - 0.6, 243.92 + 0.6, 164.28 + 0.6)]   # +1V2 island (In4) + margin


def apply_keepouts(free, vf):
    def box(a, x0_, y0_, x1_, y1_):
        r0 = max(0, int((y0_ - obst.Y0) / GRID)); r1 = int((y1_ - obst.Y0) / GRID) + 1
        c0 = max(0, int((x0_ - obst.X0) / GRID)); c1 = int((x1_ - obst.X0) / GRID) + 1
        a[r0:r1, c0:c1] = False
    for k in KEEPOUT_ALL:
        for f in free:
            box(f, *k)
        box(vf, *k)
    for k in KEEPOUT_B:
        box(free[LAYERS.index('B.Cu')], *k)


IC_BODY_F = ('U2', 'U3', 'U5')   # no pair copper under QFP/QFN bodies (between pin rows / EP)


def masks(b, excl, soft_nets=SOFT, start=None):
    step = int(round(GRID / obst.RES))
    lay = {k: LID[k] for k in ['F.Cu', 'In2.Cu', 'In3.Cu', 'B.Cu']}
    sig = {k: LID[k] for k in LAYERS}
    hard = lambda n: n not in soft_nets
    softf = lambda n: n in soft_nets
    r_cl = W + G / 2 + C + 0.04
    r_vi = VIA_D / 2 + C + 0.03
    cl = obst.build(b, excl, r_cl, sig, track_ok=hard)
    near = obst.build(b, excl, r_cl + 0.30, sig, track_ok=hard)
    scl = obst.build(b, excl, r_cl, sig, track_ok=softf, pads=False, edge=False)
    vi = obst.build(b, excl, r_vi, lay, track_ok=hard)
    svi = obst.build(b, excl, r_vi, lay, track_ok=softf, pads=False, edge=False)
    free = [~cl[k][::step, ::step] for k in LAYERS]
    soft = [np.where(near[k][::step, ::step], 0.6, 0.0) + np.where(scl[k][::step, ::step], SOFT_COST, 0.0)
            for k in LAYERS]
    vf = np.ones_like(free[0]); vs = np.zeros_like(free[0])
    for k in lay:
        vf &= ~vi[k][::step, ::step]
        vs |= svi[k][::step, ::step]
    soft[LAYERS.index('B.Cu')] = soft[LAYERS.index('B.Cu')] + B_COST
    apply_keepouts(free, vf)
    fi = LAYERS.index('F.Cu')
    for ref in IC_BODY_F:
        f = b.FindFootprintByReference(ref)
        # these footprints carry no courtyard -> use the pad envelope
        xs, ys = [], []
        for p in f.Pads():
            pb = p.GetBoundingBox()
            xs += [pcbnew.ToMM(pb.GetLeft()), pcbnew.ToMM(pb.GetRight())]
            ys += [pcbnew.ToMM(pb.GetTop()), pcbnew.ToMM(pb.GetBottom())]
        x0_, y0_, x1_, y1_ = min(xs), min(ys), max(xs), max(ys)
        r0 = max(0, int((y0_ - obst.Y0) / GRID)); r1 = int((y1_ - obst.Y0) / GRID) + 1
        c0 = max(0, int((x0_ - obst.X0) / GRID)); c1 = int((x1_ - obst.X0) / GRID) + 1
        keep = free[fi].copy()
        free[fi][r0:r1, c0:c1] = False
        if start is not None:   # re-open the escape window right at the start point
            sr = int(round((start[1] - obst.Y0) / GRID)); sc = int(round((start[0] - obst.X0) / GRID))
            w_ = int(0.6 / GRID)
            free[fi][sr - 2:sr + 3, sc - w_:sc + 3] = keep[sr - 2:sr + 3, sc - w_:sc + 3]
    return free, vf, soft, vs


def build(board, name, out_json):
    b = pcbnew.LoadBoard(board)
    Pn, Nn, tref, tp, tn = PAIRS[name]
    up, un = u2_pad_for(b, Pn), u2_pad_for(b, Nn)
    (upx, upy), (unx, uny) = mmxy(up), mmxy(un)
    TP, TN = pad_of(b, tref, tp), pad_of(b, tref, tn)
    (tpx, tpy), (tnx, tny) = mmxy(TP), mmxy(TN)
    assert TP.GetNetname() == Pn and TN.GetNetname() == Nn, (TP.GetNetname(), TN.GetNetname())
    cy = (upy + uny) / 2
    sx = upx - 0.50 - 0.45          # pad half-length 0.5 + short straight escape
    cx = (tpx + tnx) / 2
    ytop = tpy - 1.86               # split 45-deg: 1.045 lateral -> lands inside pad
    ybot = tpy + 1.86
    free, vf, soft, vs = masks(b, {Pn, Nn}, start=(sx, cy))
    # Arrive from the chip side only (south), heading N on B.Cu, P on the right (east).
    goals = [(cx, ybot, 'B.Cu', 6, +1)]
    # sanity: P pad east of N pad at transformer; P north of N at U2
    assert tpx > tnx and upy < uny
    path, n = pr.route_cpp(free, vf, soft, (sx, cy), goals, GRID, obst.X0, obst.Y0, LAYERS,
                       start_layer='F.Cu', start_dir=4, start_side=+1, min_run=6, viasoft=vs,
                       viasoft_cost=60.0,
                       window=(min(sx, cx) - 6, min(cy, ybot) - 6, max(sx, cx) + 6, max(cy, ybot) + 6))
    print(name, 'expanded', n, 'found' if path else 'NO PATH')
    if not path:
        return None
    # snap the start/end exactly
    json.dump({'name': name, 'P': Pn, 'N': Nn, 'path': path,
               'u2': [[upx, upy], [unx, uny]], 't': [[tpx, tpy], [tnx, tny]],
               'start': [sx, cy], 'cx': cx, 'ytop': ytop, 'ybot': ybot}, open(out_json, 'w'))
    return path


if __name__ == '__main__':
    build(sys.argv[1], sys.argv[2], sys.argv[3])
