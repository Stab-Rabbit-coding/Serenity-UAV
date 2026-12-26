# Owner Decision Brief: Cargo Observer layout for the belly panel (OBS-CARGO-RESIZE)

> [!WARNING]
> **ENGINEERING REVIEW REQUIRED.** This brief is not a substitute for a qualified engineer. A
> properly qualified individual shall review and accept every result before it is applied to any
> system carrying risk to life or safety.

> [!CAUTION]
> This brief informs engineering judgment; it does not replace it. Applying unreviewed results to
> hardware risks equipment damage or loss.

**Status: DECIDED 2026-12-20: Reep chose Option 1.** Reviews: round 1 and round 2 below.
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
  forward by orifice station (computed: atan((Y - 339.4) / 914.4); 2.0 deg at Y 372 to 5.2 deg at
  Y 422, the far end of the 50 mm envelope).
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
| SoM outline | 32.000 x 43.000 mm; mounting holes 2.800 mm from two edges, 4.0 mm plated, 2.6 mm drill | S (PHYTEC L-1038e.A5, §4.2 Fig. 3, p. 15; `avionics/datasheets/phytec/`) |
| SoM height | 6.1 mm (6.093 in Fig. 5); 5.000 mm carrier-to-module stack; mass about 9.3 g | S (same manual, Table 3 p. 22 and Fig. 5 p. 17) |
| SoM power and heat | 5 V, 324 mA idle, 651 mA under load (3.3 W, C); ambient -40 to +85 C; critical junction 105 C; PHYTEC saw thermal shutdowns above 75 C ambient with no heatsink and fan | S (Table 4 p. 22; §4.10 p. 35) |
| Board | 1.6 mm thick, four copper layers (In1.Cu present) | M (`Observer.kicad_pcb`) |
| Part area, SoM excluded | 1,670 mm² (2.59 in²), pad extent plus 0.25 mm per side | C (`scripts/area_budget.py`) |
| Electrical load at 5 V | 1.2 A typical, 2.1 to 2.7 A peak | S (`Observer.md`); 6 W typical, 10.5 to 13.5 W peak (C) |

## The six checks (avionics set), per option

Options: **1** single board 46 x 58 mm, parts unchanged (50 x 62 mm envelope). **2** two boards in
the 20 mm across-flow space, each 46 x 58 mm (SoM carrier plus I/O board). **3** single board
36 x 60 mm, SWD and `DS_*` trimmed (38 x 62 mm envelope; the old Option 1).

| Check | Option 1 (46 x 58, unchanged) | Option 2 (split) | Option 3 (36 x 60, trimmed) |
| --- | --- | --- | --- |
| **Electrical** | Same circuits and loads. 42% part density (C) leaves fan-out room for the 128-pin KSZ9477; the Ethernet chain stays contiguous. | Adds a board-to-board connector for power, RGMII and SPI. Cut at the logic side of the Ethernet magnetics, never across the analog pairs. Connector ratings REQUIRES VERIFICATION. | 54% density (C); 59% with the 33 x 44 mm SoM courtyard (reviewer sensitivity). Tight for the fan-out. |
| **Function** | Panel-edge sensor connectors, forward-edge harness, tilt 2.0 to 5.2 deg per Y. Zones assigned; fit not yet shown (four sensor connectors take about 30 mm of the edge). | Same zones; sensors on the panel-side board. | Same zones on a 36 mm edge: the four sensor connectors alone take about 30 mm. |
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

## SoM verified, and what it changes

The PHYTEC manual is in the repo and now read (figures viewed). The 32 x 43 mm outline is confirmed,
so the 33 x 44 mm courtyard sensitivity in review round 1 is moot for area: the module is 1,376 mm².
Three consequences:

1. **Across-flow stack (X).** Fig. 5 (p. 17, viewed at 220 dpi) gives 5.000 mm from the carrier
   surface to the module (NOTE 1), a 1.632 mm module board, 1.283 mm for the tallest bottom part,
   3.284 mm and 6.093 mm overall. The labels do not close exactly, so I read the height above
   the carrier three ways: 7.9 mm (5.000 + 1.632 + 1.283, round 2 reviewer), 9.9 mm (5.000 + 1.632
   + 3.284, most consistent) or 11.1 mm (5.000 + 6.093). The budget below takes the worst case, 11.1 mm
   (0.437 in), until Samtec or PHYTEC STEP data settles it. With the 1.6 mm board that is
   12.7 mm (0.50 in) on the SoM face, leaving 7.3 mm (0.29 in) of the 20 mm for the other face
   (10.5 mm if the 7.9 mm reading holds). Parts on
   that face, and the connectors, shall stay under 7.3 mm; their heights are not yet extracted.
   Option 2 adds a second 1.6 mm board: 14.3 mm used before its parts, leaving 5.7 mm.
2. **Mounting.** The SoM carries two 4.0 mm plated pads at opposite corners, 2.8 mm in. The
   carrier needs two M2.5 holes there, and PHYTEC specifies 5 mm standoffs.
3. **Thermal.** The SoM alone draws about 3.3 W under load and PHYTEC measured shutdowns above 75 C
   ambient without a heatsink and fan. The tail-EDF air temperature at the Observer station is not
   known to me; it is the open question that can flip every option.

## Placement plan, front and back (pad-extent level)

Script: `avionics/kicad/Observer/scripts/placement_plan.py W H`. Frame: u along the flow from
the forward edge, v up from the panel edge. Rule: SoM on the back, aft; sensor connectors on the
panel edge; harness on the forward edge; Ethernet magnetics on the back directly behind the
Ethernet connectors; switch (U2) on the front opposite the SoM so RGMII crosses one via set.
Results (every footprint rectangle is pad extent plus 0.25 mm per side, 0.5 mm board-edge keepout;
four 3.2 mm board mounting keep-outs ASSUMED at the corners; two 5 mm SoM hole keep-outs on the front):

| Board | Front | Back | Outcome |
| --- | --- | --- | --- |
| 46 x 58 mm | 54% | 65% | all footprints, the four board mounting keep-outs and both SoM hole keep-outs placed |
| 36 x 60 mm | 62% | 80% | **SoM hole keep-out does not place** (untrimmed) |
| 34 x 58 mm | 79% | 77% | **SoM hole keep-out does not place** |

Option 1 placement (u, v in mm): back: SoM 13.5, 7.0 (32 x 43); T1 1.0, 19.5 and T2 4.0, 29.0
(Ethernet magnetics, forward of the SoM, behind J_ETH_IN and J_ETH_OUT); RS-485 pair 0.5, 1.5 and
0.5, 8.0. Front: J_ETH_IN 0.5, 8.0; J_ETH_OUT 0.5, 18.8; J_PWR 0.5, 29.5; J_CANFD 0.5, 36.8
(forward edge column); J_CAM1 6.0, J_CAM2 16.0, J_TOF 26.0, J_LASER 35.8, all at v 0.5 (panel
edge row); U2 (KSZ9477) 23.0, 29.0; U4 11.0, 29.0; U6 23.0, 17.0; U3 23.0, 45.5; U5 23.0, 10.5.
The packer places small parts first-fit, so passive placement by function is still to be done by
hand. This shows a placement exists at the pad-extent level; it is not a courtyard-level layout,
routing, or a KiCad edit (avionics `AGENTS.md`: footprint moves go to the owner).

**Harness finding.** J_PWR, J_CANFD, both RS-485 connectors and the four sensor connectors
(J_CAM1, J_CAM2, J_TOF, J_LASER) are vertical (top-entry) JST-GH
types (`BM..B-GHS-TBT`), so their wires leave across the board face, into the 20 mm across-flow
space. The Ethernet connectors are side-entry (`SM05B-GHS-TB`), so those leave along the board.
Using side-entry housings for the others would keep the bundle in the board plane; that is a
part change through the sourcing gate and is not made here.

## Owner decision and part heights (2026-12-20)

**Decision (Reep, 2026-12-20):** Option 1. The Observer sits in the intake duct of the aft EDF
and outside air is forced around it, which keeps it cool (owner statement; no airspeed or
temperature number yet). Reep directed that the remaining answers come from the existing board's
specifications and STEP files.

Heights measured from `avionics/kicad/Observer/step/Observer.step` (OpenCascade bounding boxes,
board top at Z 1.59 mm), and from the datasheets in `avionics/datasheets/`:

| Part | Height above its board face | Source |
| --- | --- | --- |
| JST-GH vertical BM02B/BM03B/BM04B | 4.21 mm (0.166 in) | STEP (M) |
| JST-GH side-entry SM05B (Ethernet) | 4.25 mm (0.167 in) | STEP (M) |
| SOIC-20W isolators U4, U6 | 2.76 mm | STEP (M) |
| TQFP-128 KSZ9477 | 1.11 mm | STEP (M) |
| SOT-143, SOT-23, QFN, 0402 parts | 1.2 mm or less | STEP (M) |
| Wurth 749010012A magnetics, T1 and T2 | 5.4 +/- 0.25 mm, body 12.2 x 7.0 mm | datasheet p. 1 (S) |
| Bourns SRF2012A common-mode choke | 1.2 +/- 0.2 mm | datasheet p. 1 (S) |
| PHYTEC SoM, above the carrier | 7.9 to 11.1 mm (three readings, Fig. 5) | S |

The STEP file has no SoM, magnetics, choke, crystal or NR inductor models; those come from the
datasheets above (the crystal and NR inductor are small SMD parts, height not extracted).

**Across-flow stack (X), Option 1, worst case:** SoM face 11.1 mm + board 1.6 mm + front-face
tallest part 4.25 mm = **16.95 mm (0.667 in) against 20 mm, margin 3.05 mm (0.12 in)**. With the
7.9 mm SoM reading it is 13.75 mm, margin 6.25 mm. The back-face magnetics (5.4 mm) and RS-485
connectors (4.2 mm) sit under the SoM's height and add nothing. A mated JST-GH plug and its
wire bend are **not** in these numbers (plug height is not in the repo); vertical plugs would
spend most of the 3.05 mm margin, so the front-face harness shall use the side-entry housings
(the Ethernet connectors already do), through the sourcing gate. That closes review round 2's
finding 3 for the 20 mm limit, with that condition.

**Thermal, Option 1:** design ambient 104 F (40 C) is ASSUMED in `docs/BAY_A_FWD_THERMAL.md`.
The SoM draws 1.62 W idle and about 3.3 W under load (PHYTEC Table 4) and is rated to 85 C ambient
with a 105 C critical junction; PHYTEC saw shutdowns above 75 C ambient with no heatsink and fan.
At 40 C ambient that leaves 35 C of room even in still air. Forced intake air only improves it.
Duct airspeed at the Observer station is not computed here; `tools/tail_edf_flow.py` is where it
would come from (open).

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
2. (Closed: SoM size and height verified in the PHYTEC manual.) Whether Fig. 5's 6.093 mm is
   measured from the module underside (assumed; Table 3 says 6.1 mm).
3. Whether the nose accepts a 46 x 58 mm (or 36 x 60 mm) board; role of the `DS_*` footprints.
4. Shield can growth (the tool's 2 mm is ASSUMED); mounting holes and edge keepouts are not in the
   area budget.
5. Intake-duct airspeed at the Observer station (owner says outside air is forced around it); no thermal run yet. `REFERENCES.md` has no PHYTEC entry yet (owed). Connector ratings against peak current.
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

**Round 2 (fresh reviewer, SoM verified, 2026-12-20).** Verdict: stands with changes; nothing in the
repo flips Option 1 over 2 or 3.

| # | Finding | Answer |
| --- | --- | --- |
| 1 | The 11.093 mm stack was not a demonstrated reading of Fig. 5 | **Fixed**: three readings stated (7.9, 9.9, 11.1 mm), worst case budgeted. |
| 2 | Placement script ignored mounting holes, SoM hole pads, heights, mating clearance | **Partly fixed**: board and SoM hole keep-outs added (Option 1 still places, 36 x 60 and 34 x 58 now fail). Heights and plug swing **open** (no 3D data). |
| 3 | Vertical sensor connectors send wires across the face too | **Fixed** in the harness finding. |
| 4 | Tilt range quoted for the 38 mm case | **Fixed**: 2.0 to 5.2 deg for Y 372..422. |
| 5 | No air temperature at the Observer station in the repo | **Open** (item 5); `docs/POWER_DISTRIBUTION.md` has only a nacelle bay figure of 45 to 55 C in hover. It cannot separate the options. |
| 6 | Duct-tool "in line with flow" row passes by construction; 50 mm pass is provisional | **Open**, restated. |
| 7 | Pad extent is not courtyard; shield can height undefined | **Open**; Option 1's 65% back density is the number to watch. |
| 8 | PDF page cites unchecked for Fig. 3 and Tables 3 and 4 | **Fixed**: Fig. 3 viewed (32.000 x 43.000, 2.800 hole offsets, Ø4.000 / Ø2.600); Tables 3 and 4 read in the extracted text. |

**Strongest case against Option 1:** it spends most of the remaining bay margin, and the back face
is already 65% before courtyards, so a late courtyard-level failure sends the project to Option 2
after layout work is sunk. If Theme H later needs that space, the Observer gives it back first.
