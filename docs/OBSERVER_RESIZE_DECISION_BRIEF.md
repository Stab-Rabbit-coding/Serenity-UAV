# Owner Decision Brief: Cargo Observer layout for the belly panel (OBS-CARGO-RESIZE)

> [!WARNING]
> **ENGINEERING REVIEW REQUIRED.** This brief is not a substitute for a qualified engineer. A
> properly qualified individual shall review and accept every result before it is applied to any
> system carrying risk to life or safety.

> [!CAUTION]
> This brief informs engineering judgment; it does not replace it. Applying unreviewed results to
> hardware risks equipment damage or loss.

**Status: RE-ISSUED after review round 1** (round 2 pending; see the last section).
**Date:** 2026-12-20. **WBS item:** `avionics/WBS.md` OBS-CARGO-RESIZE. **Setup note:**
`avionics/kicad/Observer/OBSERVER_CARGO_RESIZE.md`. **Figure tool:** `tools/brief_observer_fig.py`.

## The question

The Cargo Observer shall mount on the removable belly panel, its sensors shall look through the
panel, and the board shall lie in line with the flow. The duct tool passes a 20 x 50 x 62 mm on-edge Observer (1.97 in along the flow, 2.44 in tall) and
fails at 56 mm; the cliff lies between 50 and 56 mm. The present board is 74 mm long and does not
fit. **Which layout do we take?** If nothing is decided, Theme H keeps the Observer
as a 60 g ESTIMATE placeholder and the board stays at 2.91 in (74 mm), which the duct tool rejects
(no station found).

**Bottom line (recommendation):** Option 1, one board of 1.81 x 2.28 in (46 x 58 mm) in a
1.97 x 2.44 in (50 x 62 mm) envelope, parts unchanged, no trimming. Round 1 of the review showed
that my first recommendation (36 x 60 mm, trimmed) rested on a 38 mm limit that was only two test
points; the bisect moved the limit to at least 50 mm.

## Decisions already in force

- Brief H1 choice H1-B: panel-mounted winch, fairlead under the pivot; Cargo Observer on the panel.
- Owner 2026-12-20: view axes converge 3 ft (914.4 mm) below the fairlead, tilt 2.0 to 4.4 deg
  forward by orifice station (computed: atan((Y - 339.4) / 914.4) for Y 372 to 410 mm).
- Owner: resize accounts for layout and routing, not area alone; stays in step with Theme H.
- Avionics `AGENTS.md`: boards in line with the flow, stream floor 12.4 in² (8,000 mm²), every
  footprint move referred to the owner, clearance floor 0.012 in (0.3 mm).

## Facts (label: M measured, C computed, S sourced, A assumed)

| Fact | Value | Label |
| --- | --- | --- |
| Duct tool, 20 x 74 x 62 mm | FAIL, no station | M (`tools/cargo_duct_layout_fit.py`, main after PR 341) |
| 20 x 38 x 62 mm | PASS, provisional, X -15..5, Y 372..410, Z 94..156 mm | M |
| 20 x 50 x 62 mm | PASS, provisional, Y 372..422, Z 94..156 mm | M |
| 20 x 56 x 62 mm | FAIL: node N4 has no station and the R34 aft allowance drops to 1.87 mm against 2 mm | M |
| 20 x 38 x 74 mm | FAIL, nodes N2 and N4 lose seats | M |
| Faraday growth in the tool | 2 mm per side (69.85 x 58 to 74 x 62) | A (tool comment, "ASSUMED") |
| SoM | 32 x 43 mm, 5 mm connector stack | S (PCM-071 placement footprint note citing PHYTEC L-1038e.A5; PDF not opened) |
| Part area, SoM excluded | 1,670 mm² (2.59 in²), pad extent plus 0.25 mm per side | C (`scripts/area_budget.py`) |
| Electrical load at 5 V | 1.2 A typical, 2.1 to 2.7 A peak | S (`Observer.md`); 6 W typical, 10.5 to 13.5 W peak (C) |

## The six checks (avionics set), per option

Options: **1** single board 46 x 58 mm, parts unchanged (50 x 62 mm envelope). **2** two boards in
the 20 mm across-flow space, each 46 x 58 mm (SoM carrier plus I/O board). **3** single board
36 x 60 mm, SWD and `DS_*` trimmed (38 x 62 mm envelope; the old Option 1).

| Check | Option 1 (46 x 58, unchanged) | Option 2 (split) | Option 3 (36 x 60, trimmed) |
| --- | --- | --- | --- |
| **Electrical** | Same circuits and loads. 42% part density (C) leaves fan-out room for the 128-pin KSZ9477; the Ethernet chain stays contiguous. | Adds a board-to-board connector for power, RGMII and SPI. Cut at the logic side of the Ethernet magnetics, never across the analog pairs. Connector ratings REQUIRES VERIFICATION. | 54% density (C); 59% with the 33 x 44 mm SoM courtyard (reviewer sensitivity). Tight for the fan-out. |
| **Function** | Panel-edge sensor connectors, forward-edge harness, tilt 2.0 to 4.4 deg per Y. Zones assigned; fit not yet shown (four sensor connectors take about 30 mm of the edge). | Same zones; sensors on the panel-side board. | Same zones on a 36 mm edge: the four sensor connectors alone take about 30 mm. |
| **Structural** | One board, four mounting holes; panel vibration load not computed (OPEN). | Standoff stack of two boards plus SoM; height against 20 mm unverified, plausible (1.6 mm board, 5 mm SoM stack, second board) but not computed. | As Option 1. |
| **Mechanism and interactions** | Clear of the winch line guard and the corridor X -55..55, Y 327..352 mm. Margin to the duct-tool cliff: 56 mm fails, 50 mm passes, so at most 6 mm (0.24 in). | Same bays. | 12 mm more margin than Option 1 to the cliff. |
| **Weight and balance** | Mass not measured (60 g ESTIMATE in Theme H); fasteners, connectors and harness carried as separate ledger lines. | More mass: second board, connector, standoffs; not computed. | Least mass of the single boards. |
| **Harness, fastener, mounting fit** | Six forward-edge connectors; bend room unverified, and the harness may not fit inside the 50 mm box (reviewer finding 6). | Same, on the I/O board; service access needs the stack apart. | Same, with less edge. |
| **Thermal** | 6 W typical, up to 13.5 W peak in the stream (C); component limits not extracted. OPEN. | Spreads heat; stack traps air, not computed. | Hottest. |
| **Shared nose design** | Closest to today's outline (66 x 55 mm hex); does the nose accept it? OPEN. | Needs a split nose design too. | Trim of `DS_*` forks the shared design unless the nose can live without them (`Observer.md` lines 51 and 220). |

No check was skipped. Thermal and structural are not closed for any option; what would close them:
datasheet limits for the SoM and KSZ9477 plus a run of `tools/cfd_internal_air_domain.py`, and a
panel vibration case in `tools/belly_panel_fastener_load.py` (PR 342).

![Area budget and Option 1 zones](figures/observer_resize_options.png)

## Options side by side

| | Option 1 | Option 2 | Option 3 |
| --- | --- | --- | --- |
| Envelope | 1.97 x 2.44 in (50 x 62 mm) | same | 1.50 x 2.44 in (38 x 62 mm) |
| Board | 1.81 x 2.28 in (46 x 58 mm) | two of 1.81 x 2.28 in | 1.42 x 2.36 in (36 x 60 mm) |
| Part density | 42% (C) | spread over two boards | 54% (C) |
| Costs | Uses 12 mm of the 18 mm headroom to the duct-tool cliff; Theme H neighbours (N4, R34 allowance) stay near their limit | New interface, mass, Ethernet-pair risk; 20 mm stack unverified | Owner OK for 1 mm shield growth; SWD to test pads; nose fork risk |
| Work items | Placement trial, ERC/DRC, rerun duct tool at 50 mm | Netlist split, new connector through the sourcing gate | Same as Option 1 plus shield-can redesign |

## Recommendation

Option 1. It keeps the present parts, the shared nose design and the full service access at 42%
density. The cost is envelope margin: the duct tool fails by 56 mm, so the Observer takes most of
what the bay has left, and Theme H neighbours (node N4, the R34 aft allowance) have little room
behind it. Option 3 is the fallback if Theme H needs that margin back; it needs the shield-can
decision and the nose answer. Option 2 stays on the shelf.

## Still unverified

1. The cliff between 50 and 56 mm (one more run at about 53 mm would place it).
2. SoM size and thickness from the PHYTEC manual (PDF not opened); a 33 x 44 mm courtyard pushes
   Option 3 to about 59%.
3. Whether the nose accepts a 46 x 58 mm (or 36 x 60 mm) board; role of the `DS_*` footprints.
4. Shield can growth (the tool's 2 mm is ASSUMED); mounting holes and edge keepouts are not in the
   area budget.
5. Datasheet temperature limits; thermal runs. Connector ratings against peak current.
6. Mass of the finished board. Harness bend room inside the 50 mm box.
7. Duct-tool results are PROVISIONAL (assumed gaps and envelopes in the tool).

## What each option commits us to

Option 1: a placement trial (the owner approves each footprint move), ERC and DRC, then a rerun of
the duct tool and a message to Theme H with the final mass and connector positions. Option 2: a
split netlist and a new board-to-board part through the sourcing gate. Option 3: a shield-can
redesign, the nose answer, and the trims.

## Adversarial review

**Round 1 (fresh-context reviewer, 2026-12-20).** The reviewer re-derived the area numbers
(1,670 mm², 54%, 65%, 26%) and found them correct. Findings and answers:

| # | Finding | Answer |
| --- | --- | --- |
| 1 | The 38 mm "ceiling" rested on two points (38 pass, 74 fail) and could flip the choice | **Fixed.** Bisect: 50 mm passes, 56 mm fails. The recommendation changed to Option 1 at 46 x 58 mm. |
| 2 | Trimming `DS_*` forks the shared nose design | **Fixed** by dropping the trim from the lead option; the nose question is open item 3. |
| 4, 8, 9 | Courtyard, mounting-hole and fan-out sensitivity | **Open**, items 2 and 4; Option 1's 42% has the most margin. |
| 5 | 26% for Option 2 not comparable | **Fixed**: Option 2 now shown only as spread over two boards. |
| 6 | Harness may not fit in the box | **Open**, item 6. |
| 7 | Option 2 under-steelmanned | **Partly fixed**: stack described as plausible, not computed; remains the fallback class. |
| 10 to 12 | Function and electrical pass by construction; duct tool provisional | **Open**, restated honestly in the table. |
| 13, 15 | Document drift; 1 mm shield growth unbacked | **Open**: item 4. |

**Strongest case against Option 1:** it spends most of the remaining bay margin. If Theme H later
needs that space, the Observer is the first to give it back, and Option 3 then costs a redesign.
Round 2 (a fresh reviewer on this re-issued brief) is still to run.
