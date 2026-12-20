# Cargo Observer resize for the belly panel (OBS-CARGO-RESIZE, Theme A)

**Status:** setup and feasibility, 2026-12-20. No PCB edit made. The PCB remains the 2026-10-18
state in `Observer.md`.
**Owner decisions behind it:** Brief H1 choice H1-B (the Cargo Observer mounts on the removable
belly panel, sensor views aligned with the winch fairlead); the resize shall account for
component layout and routing, not board area alone; the resize shall stay synchronized with the
Theme H cargo bay layout (`tools/cargo_duct_layout_fit.py`, PR 342).

> **Note:** Every number marked ASSUMED or ESTIMATE below needs an owner or datasheet check
> before layout starts. Nothing here is a fabrication release.

> **Update 2026-12-20 (review round 1):** a bisect run found 20 x 50 x 62 mm passes and 56 mm
> fails, so the 38 mm ceiling below is superseded. Envelope, options and recommendation now live in
> `docs/OBSERVER_RESIZE_DECISION_BRIEF.md`; sections 2 and 3 here still hold as budget and zones.

## 1. Envelope the duct tool accepts

The tool takes the Observer as an on-edge box, X across the flow, Y along the flow, Z tall
(`OBSERVER_EDGE`, currently 20 x 74 x 62 mm). Three runs of `tools/cargo_duct_layout_fit.py`
with only that box changed (2026-12-20, baseline main after PR 341):

| Envelope X x Y x Z | Result | Placement |
| --- | --- | --- |
| 0.79 x 2.91 x 2.44 in (20 x 74 x 62 mm), as built | FAIL, no station | none |
| 0.79 x 1.50 x 2.44 in (20 x 38 x 62 mm) | PASS, PROVISIONAL | X -15..5, Y 372..410, Z 94..156 mm |
| 0.79 x 1.50 x 1.97 in (20 x 38 x 50 mm) | PASS, PROVISIONAL | same X and Y, Z 94..144 mm |
| 0.79 x 1.50 x 2.91 in (20 x 38 x 74 mm) | FAIL | Observer fits, but nodes N2 and N4 lose their stations |

**The ceiling is therefore 1.50 in (38 mm) along the flow and 2.44 in (62 mm) tall.** Taller
boards cost another node its seat. The proposed station sits 33 to 70 mm aft of the fairlead
(Y 339.4 mm) and clear of the cable corridor (Y 327..352 mm).

## 2. Area budget (script: `scripts/area_budget.py`)

Pad-extent area plus 0.01 in (0.25 mm) per side, from `kicads/Observer.kicad_pcb`
(70 footprints, mounting holes excluded):

| Quantity | Value |
| --- | --- |
| Parts on the back (SoM, T1, T2, RS-485 connectors) | 1,520 mm² (2.36 in²) |
| Parts on the front | 1,352 mm² (2.10 in²) |
| Total part area | 2,872 mm² (4.45 in²); the SoM pad extent (1,202 mm²) is in the back figure |
| Current outline (six-sided trapezoid) | 2,800 mm² (4.34 in²) per side |
| Largest items | SoM, KSZ9477 (U2), two SOIC-20W isolators (U4, U6), two magnetics (T1, T2) |

The SoM is a **32 x 43 mm** module (1.26 x 1.69 in) per the PCM-071 placement footprint, which
cites PHYTEC HW manual L-1038e.A5 (courtyard 33 x 44 mm). Verify against that manual before
layout; this pass did not open the PDF.

Where the envelope leaves the board:

- The Faraday can growth recorded in the duct tool is 2 mm per side (69.85 x 58 mm grown to
  74 x 62 mm). Inside a 38 x 62 mm envelope the board is **34 x 58 mm = 1,972 mm²** (3.06 in²).
- The SoM takes 1,376 mm² of one face. The module stays whole, so the other 596 mm² of that
  face carries only low parts.
- Everything else (about 1,670 mm² of part area) shares the second face plus that 596 mm²:
  **2,568 mm² available, 65% part density before routing.** Two-sided placement at that
  density leaves no room for fan-out of the 128-pin KSZ9477, the Ethernet pairs, and the
  harness connectors.

**Finding:** a 34 x 58 mm single board does not close with the present part list. Options, each
needing an owner call:

| Option | Effect | Cost |
| --- | --- | --- |
| A. Cut Faraday growth from 2 mm to 1 mm per side | board 36 x 60 mm, 2,160 mm², 57% density | Shield-can design must hold at 1 mm; still tight |
| B. Drop local parts: SWD header to test pads, `DS_*` footprints if unused | saves 88 mm² (computed, pad extent) | Loses the plug-in debug port; RS-485 pair stays, because dropping one breaks the trunk daisy chain |
| C. Split into a SoM carrier and an I/O board, stacked along X inside the 20 mm across-flow dimension | each board in line with flow; carrier holds SoM + switch, I/O holds isolators, magnetics, harness | Board-to-board connector; the 20 mm stack budget needs a height check |
| D. Combine A + B | 54% density (computed) | Re-run ERC/DRC after each |

Recommendation: **D first, C as the fallback**, decided after a placement trial in KiCad. This
is a recommendation from area arithmetic only, not a verified layout.

## 3. Layout and routing zones (edge mount, panel at the bottom)

1. **Bottom edge (panel side):** the sensor connectors J_CAM1, J_CAM2, J_TOF and J_LASER, so the
   camera, ToF and laser modules look down through the belly orifices (plan R20, R25) and the
   sensor flex runs stay short. Orifice stations and the fairlead-aligned view axis come from
   the Theme H thread (open item 1).
2. **Forward edge (toward the cable corridor):** the external harness. J_PWR, J_ETH_IN,
   J_ETH_OUT, J_CANFD and the RS-485 connectors group on one short edge so the bundle leaves in
   line with the flow toward Y 327..352 mm and never crosses the stream. JST-GH connectors keep
   0.05 in (1.25 mm) pitch; allow wire bend room beyond the connector body (open item 3).
3. **Ethernet chain stays contiguous:** connector, common-mode choke, TVS, magnetics (T1, T2),
   KSZ9477 ports 2 and 3. Treat as a 100 Ω differential run; this is 10/100BASE-TX, so the
   frequency of concern is 31.25 MHz fundamental for 100BASE-TX (confirm in the KSZ9477 datasheet
   before sizing stubs).
4. **Isolation barrier:** U4 and U6 sit on the connector side of the board; keep the creepage
   gap across the barrier as the schematic's isolation rating requires (open item 4).
5. **Airflow:** the SoM and KSZ9477 face the stream. Board thin edge faces the flow; no part on
   the leading edge is taller than the 0.79 in (20 mm) across dimension.
6. **Power:** 1.2 A typical, 2.1 to 2.7 A peak at 5 V (`Observer.md`), so 6 W typical and
   10.5 to 13.5 W peak. Keep the buck inductors and the 5 V entry near J_PWR.

Owner decision relayed by Theme H, 2026-12-20: the sensor view axes converge on the line 3 ft
(914.4 mm) below the fairlead (X 0, Y 339.4 mm, belly Z 89.0 mm). Forward tilt from vertical is
atan((Y_orifice - 339.4) / 914.4): 2.0 deg at Y 372, 3.2 deg at the board center Y 391, 4.4 deg at
Y 410. Each sensor mount takes the tilt of its own Y. This closes open item 1 for the view axes;
the orifice stations sit in the panel directly under the board (Theme H proposal, pending Reep).

## 4. Open items before layout

| # | Item | Owner of answer |
| --- | --- | --- |
| 1 | Orifice stations and view axes in the belly panel; panel footprint of the Observer | Theme H (PR 342) |
| 2 | Mass of the finished board (Theme H carries 60 g ESTIMATE); none measured here | After layout |
| 3 | Harness bend and strain-relief zone at the forward edge | Theme H and this item |
| 4 | Creepage rating for the isolator barrier | `docs/` isolation notes, to cite |
| 5 | Whether the `DS_*` footprints (J_CAM_DS, J_LASER_DS, J_TOF_DS) are still needed | Reep |
| 6 | SoM dimensions and connector height against the 20 mm across dimension | PHYTEC HW manual |
| 7 | Stack-up: confirm layer count of `Observer.kicad_pro` | This item |

## 5. Next steps

1. Owner picks A/B/C/D.
2. Placement trial in KiCad. Avionics `AGENTS.md` refers every footprint move to the user, so Reep approves each placement; routing and vias proceed without confirmation. ERC and DRC per root `AGENTS.md` §7.
3. Route with the Ethernet chain first, harness edge second, sensors third.
4. Send the settled envelope, mass and connector positions to Theme H; re-run
   `tools/cargo_duct_layout_fit.py`.

## Placement trial, 2026-12-20 (Option 1, 46 x 58 mm)

Reep approved the trial ("Yes"). `scripts/placement_trial.py` writes a trial copy of the
board (never `Observer.kicad_pcb`) with a 46 x 58 mm outline, 66 footprints placed from
`scripts/placement_plan.py` using courtyard sizes, mounting-hole keep-outs and the SoM hole
keep-outs. The trial file is not committed because CI runs a hard DRC on changed KiCad files.

DRC of the trial against the original board baseline (`kicad-cli pcb drc`):

- No courtyard overlaps, hole-clearance violations, shorting items, copper-to-edge
  violations or invalid-outline findings.
- Fine-pitch clearance class unchanged at 363 (accepted in the baseline).
- Soft findings: silk_edge_clearance 11 (baseline 5), silk_over_copper 52 (46),
  silk_overlap 115 (80).
- 311 unconnected items: nothing is routed.

Not done: routing, grouping passives by function, plug swing and bend room, finished-board
mass, Faraday can height, ERC.

### Support parts placed by function, 2026-12-20 (Reep)

`scripts/placement_by_function.py` re-places 42 support parts (decoupling, regulator
inductors and feedback dividers, crystal, reset and bias resistors, TVS, chokes, laser gate,
RS-485 termination) beside the pad each one serves. Each part names its anchor part and net
in a table; the script searches outward for the nearest legal spot on the anchor's face and
picks the rotation that puts its own pad closest to the anchor pad. `placement_trial.py` now
leaves a small halo round the large ICs and the Ethernet connectors so the parts fit.

Result on the 46 x 58 mm trial (pad-to-pad, center to center): median 1.6 mm, 31 of 41
within 3 mm, 7 beyond 4 mm (Ethernet TVS on the output connector, crystal Y1, the RS-485
jumper SJ_485, and a few more). Those need hand placement. Distances are straight line;
nothing is routed. DRC adds no courtyard, hole or copper-edge findings over the baseline.

### Optimization run, 2026-12-20 (ce-optimize, 6 experiments)

Metric: sum of support-part distance beyond 1 mm from its pin (lower is better); gates: every
part placed, no courtyard, hole or copper-edge DRC findings. Baseline 75.5 mm.
Kept: worst-first second pass (70.2), Ethernet connector halo 3.0 mm (54.6), U2 halo 3.2 mm
with U4 at 1.0 mm (48.8), 0.1 mm search grid (46.0). Reverted: extra re-order passes (no gain),
5.0 mm connector halo (two courtyard overlaps). Final: median 1.55 mm, worst 5.9 mm, 5 parts
over 4 mm, all Ethernet/CAN TVS diodes 4.0 to 5.9 mm from their connector pins.

### Distance tolerances by function, 2026-12-20 (Reep)

The placement score now weights each part by how much its job suffers with distance, and
measures the copper gap between the part's pad and the pin it serves (not center to center).
Tiers live in `placement_by_function.py` (`TIER`, `TIER_OF`) with their sources:

| Tier | Gap target | Weight | Parts | Source |
| --- | --- | --- | --- | --- |
| A | 0.039 in (1.0 mm) | 4 | isolated-converter bypass (C_VISO, C_ADM1/2), buck in/out caps and inductors, MCU VCORE tank | ISOW1044 p36 and ISOW1412 (< 1 mm); TLV62569 sec 10.1 p13; MSPM0G3519-Q1 p100 |
| B | 0.079 in (2.0 mm) | 3 | LDO caps, 25 MHz crystal | TLV757P p21; crystal 90 mil guidance is from an Intel 82575 guide (general, not Microchip) |
| C | 0.118 in (3.0 mm) | 2 | feedback dividers, KSZ ISET/REXT, connector TVS and chokes | PRTR5V0U2X p6, ESD2CAN p13 ("as close to connector as possible"); FB/ISET figures are engineering judgment |
| D | 0.197 in (5.0 mm) | 1 | pull-ups, PG, reset, laser gate, termination, shield/chassis | engineering judgment |

Not verified: Microchip KSZ9477 hardware design checklist DS00004151A sec 4-5 (crystal, ISET) was
found online but not read; no distance figure is claimed from it.

Result (gap metric, regulator halo 2.6 mm): 9 of 10 tier A parts within 1 mm (U_REG_1V2_L at
1.29 mm); every tier B part within 2 mm; the four Ethernet TVS arrays sit 4.25 to 4.61 mm from
the connector pins because the pin row faces the board edge, so the TVS must sit beside the
connector. Weighted score 11.45 (lower is better). No courtyard, hole or edge DRC findings.

### ERC/DRC gate, first autoroute, corner radius, 2026-12-20 (Reep)

- ERC: 5 errors were orphan power symbols beside the TVS arrays (the pins already reach
  GND/PGND by label); removed, netlist unchanged, errors now 0. 139 warnings remain: 75 symbols
  with no library nickname, 63 off-grid wire ends, and RS485_FLT_N labeled at U6 only (the
  isolator fault flag reaches no processor; owner question).
- Trial DRC with the project `Observer.kicad_dru`: 0 errors before routing; warnings are silk
  and library-table only.
- FreeRouting 1.9.0 (headless under Xvfb, single thread, 20 passes, about 8 min): with GND on
  layer 2 and layers 1, 3 and 4 as signal layers, 221 of 311 connections routed, 112 vias,
  6 copper-to-edge errors (the router does not honor the 0.5 mm edge rule). Ethernet pairs
  were routed as single tracks; they need hand routing as 100 ohm pairs.
- Trial net classes (trial only): Default 0.15 mm track and clearance (KSZ9477 0.4 mm pitch
  escape), POWER 0.5 mm for the supply rails.
- Outline corners: 2.2 mm (0.087 in) radius, concentric with the corner holes
  (`CORNER_R` in `placement_trial.py`); no new DRC findings.

## Test points and Ethernet pair routing (trial, 2026-12-20)

- `scripts/add_testpoints.py` adds 22 back-side 1.0 mm test pads: GND x2, PGND, +5V, +3V3, +1V2, +2V5,
  both isolated supplies and grounds, the power-good and reset lines (+3V3_PG, +1V2_PG, SOC_PORZ,
  MCU_NRST), CAN-FD H/L, RS-485 A/B, ToF UART TX/RX and RS485_FLT_N. They are on the trial board only;
  the schematic (`gen_observer.py`) does not carry them yet.
- `placement_by_function.py` places each test pad near its net; DRC 0 errors on the placed trial.
- Coupled-pair Ethernet routing by a scripted grid router reached 15 of 16 hops but left shorts and
  clearance errors at the diagonal CMC pins and the polarity-swap vias, so it was backed out. The
  pairs are to be routed with the KiCad interactive diff-pair router or a reworked breakout. The
  0.15 mm rule stays scoped to the U2, U_SOM and U5 courtyards only.

## Schematic build (2026-12-20)

`scripts/build_observer_sch.py` rebuilds `kicads/Observer.kicad_sch` from scripts and refuses to
write it unless ERC shows 0 errors. It runs `gen_observer_carrier_sch.py`, replays the eight
SecureControllers relinks (`tools/kicad_relink.py --rewire`, pin maps in
`scripts/observer_relink_pins.json`), and removes the five orphan power symbols. Output is
byte-identical run to run. The rebuild corrects one net: the SLB9672 TPM (U5) now takes +3V3 on its
VDD pads 1, 14 and 22 (SLB9672XU2_0_pinmap.csv; Infineon SLB 9672XU2.0 datasheet pinout). The
hand-edited board had +3V3 on pads 7 (GPIO_02) and 8 instead, leaving VDD pads 1 and 14 open.

## TVS replacement (owner decision 2026-12-20)

Both Observer builds (nose and cargo bay) take their netlist from the one `Observer.kicad_sch`, so
the change applies to both and they cannot drift.
- D5 (CAN): PRTR5V0U2X -> TI ESD2CANFD24-Q1 (SOT-23 DBZ, 24 V working, 2.5 pF typical; TI
  SLVSFW5D Fig. 4-1, Table 4-1). Pins 1/2 = CANFD_H/CANFD_L, pin 3 = CANFD_ISOGND (owner 2026-12-20: TVS on the isolated
  bus ground per TI ISOW1044 SLLSFF7A Features "ESD bus protection w.r.t GND2" and Fig. 11-1; bus
  isolation kept, CANFD_ISOGND does not leave the board).
- Ethernet line side: each PRTR5V0U2X (T1_D1, T1_D2, T2_D1, T2_D2) -> one Infineon
  ESD101-B1-02ELS per line (adds T*_D*N for the N line), line to GND, no supply rail.
- `Observer.kicad_dru` gains a scoped 0.12 mm rule for the 0201 ESD101 pad gap (0.14 mm by land
  pattern).
- The committed nose PCB is not yet re-synced: syncing it brings in the new footprints and today's
  schematic fixes (TPM VDD, R_FLT485) and also exposes 9 pre-existing connector-tab edge-clearance
  errors. That sync is the next layout task, with the cargo placement run.
