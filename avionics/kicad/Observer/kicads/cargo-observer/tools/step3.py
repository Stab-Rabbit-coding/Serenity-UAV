"""Step 3 - signal opens (non-Ethernet). Pad-to-pad from the live DRC
unconnected list; each job DRC-gated and rolled back if it adds copper errors."""
import sys, json, shutil
sys.path.insert(0, 'tools')
import do_net
from step2 import drc, BOARD
NETS = sys.argv[1:] or ['RGMII_S2K_D1', 'RGMII_S2K_D2', 'RGMII_S2K_D3', 'CSI_D0_N', 'SW_SPI_MOSI',
        'SW_SPI_SCK', 'SW_SPI_MISO', 'TPM_RESET_N', 'TPM_SPI_MOSI', 'MCU_SWDIO']
LAYERS = ['F.Cu', 'In2.Cu', 'In3.Cu', 'B.Cu']
def lay(desc):
    for L in LAYERS:
        if 'on ' + L in desc: return L
base_bad, base_unc, d = drc('s3_base')
print('baseline', len(base_bad), base_unc)
for net in NETS:
    its = [u['items'] for u in d['unconnected_items'] if f'[{net}]' in u['items'][0]['description']]
    if not its: print(net, 'already connected'); continue
    a, b_ = its[0]
    s = [(a['pos']['x'], a['pos']['y'], lay(a['description']))]
    g = [(b_['pos']['x'], b_['pos']['y'], lay(b_['description']))]
    shutil.copy(BOARD, BOARD + '.bak')
    for w, c, vc in ((0.15, 0.15, 30.0), (0.12, 0.15, 15.0), (0.10, 0.15, 8.0)):  # Rev U4: 0.10 mm last resort
        info = do_net.connect(BOARD, net, s, goals=g, width=w, clear=c, layers=LAYERS, via_cost=vc, min_run=2)
        if info: break
    if info is None: print(f'[{net}] NO PATH'); continue
    bad, unc, d2 = drc('s3_job')
    if len(bad) > len(base_bad):
        print(f'[{net}] REJECTED +{len(bad)-len(base_bad)}', [[i['description'][:45] for i in v['items']] for v in bad[len(base_bad):]][:3])
        shutil.copy(BOARD + '.bak', BOARD); continue
    print(f"[{net}] ok len {info['length']} vias {info['vias']} unc {base_unc}->{unc}")
    base_unc, d = unc, d2
