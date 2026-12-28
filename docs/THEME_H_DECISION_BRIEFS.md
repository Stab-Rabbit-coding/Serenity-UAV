# Theme H Owner Decision Briefs

License: CC BY-SA 4.0 — see LICENSES/CC-BY-SA-4.0 (SPDX-License-Identifier: CC-BY-SA-4.0)

**Author:** Steve Griffing, PE(CSE), CISSP-ISSEP, CPP (owner). Drafted by Claude (Anthropic,
Claude Opus 5.5) under the owner's direction, 2026-12-19. Template: `docs/DOC_TEMPLATES.md`
"Owner Decision Briefs".

## Brief H1 — Mount the cargo winch on the belly panel, and where the fairlead goes (2026-12-19)

> [!WARNING]
> **ENGINEERING REVIEW REQUIRED — this output is not a substitute for a qualified engineer.** Every
> result, calculation, and recommendation produced with this skill **must be independently reviewed
> and accepted by a properly qualified individual** — a licensed Professional Engineer or an
> equivalently qualified authority for the jurisdiction and discipline — **before it is applied to
> any system carrying risk to life or safety.**

> [!CAUTION]
> **This skill informs engineering judgment; it does not replace it.** Applying unreviewed results
> to real equipment or hardware — even where no life-safety risk exists — carries a risk of
> equipment damage or property loss.

**Question.** Should the cargo winch mount to the removable belly service panel, with the fairlead
through the panel and a quick-disconnect power and signal lead, and at which station should the
fairlead sit: under the tilt pivot or at the CG?

**Trigger.** Plan S44 (TEDF-06), run first in Theme H on the owner's choice of 2026-12-19. On main
`a5f63b0`, `tools/cargo_duct_layout_fit.py` exits 1 (the Flight Engineer box fits nowhere; the
Cargo Observer tray is 0.19 reachable against 0.5; the Observer tray, N2 and N4 stand across the
stream). The owner proposed the panel-mounted winch on 2026-12-19 so that the winch comes away
with the panel when the PCBs or batteries are serviced.

**If nothing is decided.** S7 builds the winch on the hull floor with the fairlead under the
pivot (plan 002 KD7, R14), and the owner's 2026-12-19 rule "fairlead at the CG" stays in conflict
with R14.

**Bound by.** Plan 002 KD5 and R12 (one gasketed belly panel, captive quarter-turn fasteners in
metal receptacles, tethered); R14 (fairlead under the tilt pivot); R25 (the fairlead is an allowed
orifice); R26 (line kept clear of the stream); AE6 (loaded CG no farther from the pivot than
empty); KD7 (2026-11-15: the winch stays at Y 356.5 unless bench balance needs a move, and **the
fairlead under the pivot was chosen over one under the empty hover CG, because a slung load then
adds no pitching moment in hover**); the FE split plan
`docs/plans/2026-11-19-001-feat-flight-engineer-split-relayout-plan.md` (two FE modules, panel grown
to the flat bottom edge to edge, R10–R12, R16; OQ6 open); owner rules of 2026-12-19 (winch on the
cargo bay floor, fairlead at the CG, PCBs in line with the airflow; stated in the project thread,
not yet recorded in the repo). The owner's "fairlead at the CG" therefore reopens the KD7 choice.

**Owner decision (2026-12-19): H1-B chosen.**

**Bottom line.** Recommend **H1-B: winch on the belly panel, fairlead through the panel under the
tilt pivot (Y 339.4 mm), with a latched quick-disconnect lead.** It gives the service access the
owner asked for and keeps KD7, R14 and AE6 as decided. H1-C (fairlead at the CG) is a deliberate
reversal of KD7 and buys only a steeper line, which is not yet verified. Neither option fixes the
S44 Flight Engineer finding by itself; that closes through the FE split plan (see "What we
measured").

### What we measured

All runs: `tools/cargo_duct_layout_fit.py` on main `a5f63b0`, with variants made by patching the
tool's inputs in a scratch script (`/tmp/brief/v2.py`–`v5.py`; not committed; the patches are
listed so they can be repeated).

1. **The winch is not what blocks the Flight Engineer box.** With the winch stack and its guard
   removed from the bay, the 2.95 x 3.70 x 1.42 in (75 x 94 x 36 mm) FE box still fits nowhere
   (blockers: hull height 416 candidates, Observer tray 282, N4 267, N2 263). Removing the Observer
   as well still leaves it unplaced. It places only when N2 and N4 leave their present station
   (then at X −47..28, Y 318–412, Z 175–211 mm, with the winch still on the floor). So the plan 002
   fallback, KD7 (move the winch and Observer forward), does not solve the finding.
2. **In the tool's greedy floor/roof fit, the bay does not hold the one-piece FE box, N2, N4, the winch and the Observer together.**
   With N2 and N4 re-laid in line and placed by the tool, whichever goes first takes the space the
   other needs (FE first: N2 and N4 unplaced; N2/N4 first: FE unplaced), with or without the winch.
3. **The FE split plan, already owner-decided (2026-11-19), is the route.** It splits the FE into a
   power module and a logic module and grows the panel to the flat bottom edge to edge. The tool
   has not caught up: it still uses a one-piece FE box and a panel the width of the fused door field
   (X ±42.5 mm, an ASSUMED value in the tool), and it places items only on the floor or the roof
   (R10 asks for wall pockets). With the panel grown and the two modules (power 1.77 x 2.76 x
   1.77 in (45 x 70 x 45 mm) from R2; logic 2.36 x 3.15 x 0.59 in (60 x 80 x 15 mm), ASSUMED), a
   greedy floor/roof fit places the power module but not the logic module and the on-edge Observer
   together. OQ6's wall-pocket packing is still unconfirmed in the tool.
4. **The CG.** Ledger `current-specification/auw_ledger.json`: hover_twin_2200 CG Y 346.8 mm,
   0.29 in (7.4 mm) aft of the pivot (Y 339.4, `hull_datums.SPAR_Y`); hover_4000 CG Y 355.8 mm,
   0.65 in (16.4 mm) aft. "The CG" is therefore not one station: it moves 0.35 in (9.0 mm) with the
   battery fitted.
5. **The ledger carries the payload at the retired internal station** (Y 356.5 on the door crown,
   `tools/auw_ledger.py` `PAYLOAD_ST`) and the winch rows at Z 223 mm (the retired roof winch); the
   duct tool puts the winch spool at Z 119 mm. Both are stale.
6. **Line geometry.** Fairlead under the pivot: the line runs 0.96 in (24.3 mm) from the drum
   tangent (Y 347.0, Z 122.1) to the fairlead mouth (Y 339.4, Z 99.0), slanting forward, inside its
   guard (R26 PASS). Fairlead at Y 346.8: the drum's forward edge is at Y 346.5, so the line would
   drop almost vertically. This is NOT measured: the tool aims the line and guard at `PIVOT_Y`, and
   the variant run moved only the fairlead and hook boxes, so its guard pass at Y 346.8 checked the
   pivot-station line again (review finding 3).
7. **Pitching moment, the measure KD7 uses.** The 8 oz (226.8 g) payload hung under the pivot adds
   no moment about the thrust pivot. Hung at Y 346.8 its weight acts 0.29 in aft of the pivot:
   8 oz x 0.29 in = 2.3 oz-in (0.0165 N-m), tail-down, which the hover trim has to hold. Against the trim authority this is unchecked. With the twin 2200 battery
   and the fairlead at the CG, the loaded CG equals the empty CG, so AE6 is met with zero margin.

### Options

- **H1-A Floor winch, fairlead under the pivot (as planned).** Winch stack on its plinth on the
  hull floor at Y 356.5; fairlead boss and hook recess in the hull belly at Y 339.4.
- **H1-B Panel winch, fairlead under the pivot.** The same stack and plinth bolted to the inner
  face of the belly panel (the panel spans Y 296–424, so it covers the winch footprint Y 342–392
  and both fairlead stations); fairlead and hook recess moulded into the panel at Y 339.4; one
  latched connector for the winch servo, catch solenoid and gateway lead.
- **H1-C Panel winch, fairlead at the CG (owner's proposal).** As H1-B, with the fairlead and hook
  recess at Y 346.8 (hover_twin_2200 CG). This reverses the KD7 choice of 2026-11-15 and rewords
  R14; the CG also moves 0.35 in with the battery, so "at the CG" holds for one battery only.
- **H1-D KD7 fallback: move the winch and the Observer forward.** Rejected by measurement 1: it
  does not let the FE box fit.

### Six checks

![Brief H1 six checks](figures/brief_h1_six_checks.png)

Figure: `tools/brief_h1_fig.py` (every number a sourced constant in the script).

| Check | H1-A floor, pivot | H1-B panel, pivot | H1-C panel, CG |
| --- | --- | --- | --- |
| Statics and dynamics | Line load at the shed point 1.80 lbf (8.0 N) (slip clutch, `docs/CARGO_WINCH_SPECIFICATION.md`), x 2.0 snatch (ASSUMED) = 3.60 lbf (16.0 N); winch 0.29 lbm (130.5 g) x 3.0 g (ASSUMED) = 0.86 lbf (3.84 N). Into the hull floor. | Same 4.46 lbf (19.8 N) total, into the panel and then its fasteners: 0.45 lbf (2.0 N) each if 10 share, 2.23 lbf (9.9 N) each if 2 carry it all. | As H1-B. Vertical line: no fore-aft line component on the panel. |
| Function | Winch stays in the bay when the panel is off; in one FE split packing the power module sits over 0.51 of its plan footprint above the winch, so the winch is in the way of it. | Winch, fairlead and hook come out with the panel; the bay floor is clear for PCB and battery work. Needs a connector that is mated every time the panel closes. | As H1-B. |
| Structural integrity | Plinth on the 0.060 in PA12-CF20 skin with 0.5 in of foam; local boss needed. | Panel must take the winch load and stay flat to seal; doubler under the pedestals; fastener allowable unknown (part unsourced, R12). | As H1-B. |
| Mechanism and component interactions | Line 0.96 in, slanted, inside guard (PASS). | As H1-A. Connector lead needs a service loop that clears the stream and the line. | Line near-vertical (geometry); guard fit NOT measured. Fairlead and hook against the panel gasket line not checked. |
| Weight and balance | Baseline. Payload adds no pitching moment (under the pivot). Loaded CG: twin 2200 0.28 in aft of pivot; 4000 0.63 in aft. | +0.03 lbm (14 g) ESTIMATE (connector 4 g, panel doubler 10 g) at Y 356; CG shift 0.001 in (0.02 mm); heaviest_4000_payload T/W 1.199 to 1.197 (already under the 1.2 floor). Payload moment as H1-A: none. | Payload adds 2.3 oz-in (0.0165 N-m) tail-down about the pivot; loaded CG twin 2200 0.29 in (AE6 met, zero margin), 4000 0.64 in aft. Mass as H1-B. |
| Canonical shape | Internal. | Internal; the fairlead and hook recess stay on the flush belly. | Internal; they move 0.29 in aft on the flush belly. |

**Plain words.** Mounting the winch to the panel does not change how much room the winch takes in
flight; it changes what you can reach when the panel is off. In hover the lift acts at the tilt
pivot, so a load hung right under the pivot pulls straight down and adds no tipping moment; that
is why KD7 put the fairlead there. Hung 0.29 in aft at the CG, the load tips the tail down a little
and the trim has to hold it. The CG shift is tiny (about 0.01 in), but the moment, not the shift,
is what the trim sees. Separately, the empty CG already sits 0.29–0.65 in aft of the pivot,
depending on the battery.

> [!CAUTION]
> A quick-disconnect lead that comes apart in flight cuts power to the winch servo and catch
> solenoid. Whether the geared servo holds the line unpowered is not verified (the winch spec says
> such servos "typically" resist back-drive). An unlatched lead can therefore drop or pay out the
> load and damage the aircraft. Use a positively latched connector and add a connector-mated check
> to the pre-flight list.

> [!WARNING]
> A load dropped from the line can injure people below. Keep the existing rule of no slung-load
> flight over people, and treat the connector latch and back-drive hold as flight-safety items
> until they are tested.

### Recommendation

**H1-B**, conditional on two closures in S7: a sourced, latched connector, and a bench test that
the panel and its fasteners carry 4.46 lbf (19.8 N), including peel about the hinge and latch line,
without losing their seal. It does everything the owner's proposal asked for (winch and lead come
away with the panel) and keeps KD7, R14 and AE6. Choose H1-C only if the owner means to reverse
KD7; then the line geometry and the trim cost of 2.3 oz-in get measured first.
Separately, record that the S44 FE finding closes through the FE split plan (OQ6 and tool items
R10–R12), not through KD7.

### Adversarial review

Fresh-context reviewer, 1 cycle, verdict: **does not stand** as first drafted (H1-C); stands
with changes as re-issued (H1-B recommended, H1-C as a KD7 reversal). A second review cycle on the
re-issued brief has not run. **Strongest case against the first draft:** the owner had already
decided this on the record. KD7 chose the fairlead under the pivot over one under the empty hover
CG so that a slung load adds no pitching moment in hover. The draft called the change a wording
fix, measured CG shift instead of moment about the thrust pivot, and supported its one geometric
benefit with a guard pass that could not fail.

| # | Challenge | Class | Response |
| --- | --- | --- | --- |
| 1 | KD7 already rejected the fairlead at the CG | fixed | KD7 quoted in "Bound by"; H1-C named a reversal; recommendation changed to H1-B. |
| 2 | Balance judged by CG shift, not pitching moment; AE6 zero margin | fixed | Measurement 7 and the W&B row give the moment; trim authority check is in "Still unverified". |
| 3 | Guard pass at Y 346.8 true by construction (line still aimed at `PIVOT_Y`) | fixed | Claim withdrawn; marked NOT measured. |
| 4 | 4000 loaded CG at the CG is 0.64 in, not 0.65 | fixed | Table corrected. |
| 6 | H1-B under-argued | fixed | Now the recommendation. |
| 7 | Panel span Y 296–424 is the tool's panel field, width ASSUMED | open | Stated as the tool's field; grown panel per FE plan R12 still to model. |
| 8 | Measurements 2–3 are greedy floor/roof fits | fixed | Stated below; it does not affect the H1 choice. |
| 9 | Uniform fastener share optimistic; panel peels | open | Peel added to the bench test; allowable unsourced. |
| 10 | "Fairlead at the CG" not recorded in the repo | fixed | Called an owner statement in the project thread, 2026-12-19. |
| 11 | Connector CAUTION could be WARNING | rebutted | People-injury path is in the WARNING; the CAUTION covers aircraft and load damage. |
| 12 | Fairlead and hook vs gasket line not checked | open | Added to "Still unverified". |

### Still unverified

- Fastener allowable and the panel's stiffness under the winch load: source the quarter-turn
  part (R12), then a bench pull test.
- Snatch factor 2.0 and vertical load factor 3.0 are ASSUMED; check against the V-n diagram.
- Whether the unpowered servo holds the line (back-drive test).
- Measurements 2 and 3 are greedy floor/roof fits (tool limit, FE plan R10); a wall-pocket packing
  may differ.
- H1-C only: the line and guard at Y 346.8 (patch `line_geometry`, the guard and the `belly_z`
  probe, not `PIVOT_Y`, which also moves the spar plug), and the 2.3 oz-in against the hover trim.
- The fairlead and hook recess against the panel gasket line and edges.
- Logic module envelope (ASSUMED 60 x 80 x 15 mm) and the OQ6 packing in the tool.
- The connector and lead masses (ESTIMATE).

### If chosen

1. S7: winch, plinth, fairlead and hook recess on the panel; source the latched connector
   (fuselage-mid WBS, TEDF-06).
2. H1-C only: record the KD7 reversal, reword plan 002 R14, and give the duct tool a fairlead station separate from `PIVOT_Y`.
3. Ledger: put the payload at the fairlead station below the belly and the winch rows at their
   real Z (auw_ledger.py `PAYLOAD_ST`, winch rows).
4. Duct tool: implement the FE split plan's R10–R12 and confirm OQ6.
5. Pre-flight check: connector mated and latched; build guide panel procedure.

### Changelog

- 2026-12-19 — Brief H1 drafted (owner request); re-issued after the adversarial review:
  recommendation H1-C to H1-B.
- 2026-12-19 — Owner chose H1-B (decision card in the project thread).

## Brief H2 — How thick the foam must be behind a 0.060 in fuselage skin (2026-12-27)

> [!WARNING]
> **ENGINEERING REVIEW REQUIRED — this output is not a substitute for a qualified engineer.** Every
> result, calculation, and recommendation produced with this skill **must be independently reviewed
> and accepted by a properly qualified individual** — a licensed Professional Engineer or an
> equivalently qualified authority for the jurisdiction and discipline — **before it is applied to
> any system carrying risk to life or safety.**

> [!CAUTION]
> **This skill informs engineering judgment; it does not replace it.** Applying unreviewed results
> to real equipment or hardware — even where no life-safety risk exists — carries a risk of
> equipment damage or property loss.

**Owner decision (2026-12-27): X1 chosen.** Keep 0.079 in with no foam, and press-test the bare 0.060 in
skin (`docs/HULL_SKIN_PRESS_TEST.md`).

**Question.** With a 0.060 in (1.52 mm) PA12-CF fuselage skin, how thick must the 2 lb/ft³ pour foam
behind it be to give enough stiffness, and is that skin better than today's 0.079 in (2.0 mm) wall?

**Trigger.** Owner request, 2026-12-27: "Model with the 0.006\" plus foam. How thick does the foam
need to be to provide enough stiffness?" 0.006 in is read as **0.060 in**, the owner's skin rule. At
0.006 in (0.15 mm) the wall is thinner than one printed bead and cannot be printed watertight.

**If nothing is decided.** The published hulls keep the 0.079 in wall, as an open exception to the
skin rule (root `AGENTS.md` §7) with no recorded basis. WBS HULL-FDM-SKIN stays open.

**Bound by.** Owner skin rule of 2026-12-19 (0.060 in skin + 0.5 in foam wherever possible; a thicker
wall needs its load basis); the 8,000 mm² cargo-bay stream floor (owner, 2026-11-19); T/W of at least
1.20; the outer mold line; the hull interior is the tail EDF's air passage (plan
`2026-11-15-002`, §1.1.1.4.0). The parts catalog says not to foam the open cargo bay (`FOAM-PU-2LB`
in `bom_revU.csv`), so any foam there reopens that note.

**Bottom line.** **The foam needs to be about 0.45 in (11.4 mm) thick** to match today's wall, if it is
as stiff as a maker's data sheet says. If ours is half as stiff, it needs 0.46 to 0.91 in. At 0.45 in it
changes the aircraft by only **-0.4 to +0.1 oz (-12 to +2 g)**, so foam is not worth its risks.
Recommend **X1: keep the 0.079 in wall for now, use no foam, and press-test a curved coupon of the bare
0.060 in skin.** On the curved hull the bare skin may be stiff enough by itself, and it saves 2.5 oz
(71 g).

### What "enough stiffness" means here

No standard sets a stiffness for the skin. This brief uses: **no more deflection than today's
0.079 in wall under the same press**, 10 lbf (44.5 N) on a 0.5 in (12.7 mm) circle, on a 2 in and a
4 in (51 and 102 mm) panel. The 10 lbf is the handling load ASSUMED in `tools/sls_min_wall.py`. That study also ASSUMES a limit of
0.040 in (1.0 mm). Today's wall meets it on the 2 in panel (0.024 in) and not on the 4 in panel
(0.099 in), so the table answers for both.
Flight and crash loads are not covered here. `docs/AFT_SKIN_THINNING_STUDY.md` found crash bending
margins of at least +5.1 even at 0.8 mm (0.031 in), but only for the section aft of Y 436 mm and in the
older SLS material. That study used a harder press, 20 lbf (89 N); at that load today's wall falls to a
factor of 2.1 and the bare 0.060 in skin to 1.2 on a flat 4 in panel.

### What we measured

1. **Foam properties.** The project's foam kit has no data sheet, so a comparable product stands in:
   flexural modulus 690 psi (4.8 MPa), shear modulus 362 psi (2.5 MPa), free-rise density 2.3 lb/ft³
   [REF-MAT-020 Typical Properties]. That is about five times stiffer than the 145 psi (1.0 MPa)
   ASSUMED in earlier work. **This replaces the 2026-12-27 finding that 0.50 in of foam gives 0.86 of
   today's stiffness; that figure was wrong because of the assumed modulus.**
2. **Skin.** SUNLU PA12-CF at 1.08 g/cm³ (0.0390 lbm/in³) [REF-MAT-019], flexural modulus 5,800 MPa
   (841,000 psi) and strength 160 MPa (23,200 psi), both halved because the print direction across the
   skin is not controlled (ASSUMED).
3. **Foam needed** (`tools/hull_foam_skin.py`, a finite-element disc that includes foam shear; the bare
   wall agrees with the plate formula within 7 %):

   | Case | 2 in (51 mm) panel | 4 in (102 mm) panel |
   | --- | --- | --- |
   | Foam as on the data sheet | **0.42 in (10.8 mm)** | **0.35 in (8.8 mm)** |
   | Foam at 75 % of that stiffness | 0.52 in (13.2 mm) | 0.39 in (9.9 mm) |
   | Foam at half | 0.91 in (23 mm) | 0.46 in (11.7 mm) |
   | Meeting the 0.040 in limit instead, foam as on the sheet | 0.22 in (5.6 mm) | 0.63 in (16 mm) |
   | Skin at full printed stiffness, foam as on the sheet | 0.91 in (23 mm) | 0.46 in (11.7 mm) |
   | Skin at full printed stiffness, foam at 75 % or less | no practical thickness | 0.52 to 0.63 in (13 to 16 mm) |

4. **The hull is curved, and that changes the ranking.** Over most of the thinned skin the tighter radius
   is about 1.5 to 2.3 in (39 to 58 mm, reviewer's surface fit, approximate). Center deflection of a square
   panel curved one way (same tool, `panel()`; edges simply supported, ASSUMED), against the 0.040 in limit:

   | Panel and radius | X1 today | X5 bare 0.060 in | X2, 0.45 in foam |
   | --- | --- | --- | --- |
   | 2 in, radius 2.5 in (64 mm) | 0.007 in (0.2 mm) | 0.011 in (0.3 mm) | 0.008 in (0.2 mm) |
   | 4 in, radius 2.5 in (64 mm) | 0.008 in (0.2 mm) | 0.015 in (0.4 mm) | 0.009 in (0.2 mm) |
   | 4 in, radius 5.9 in (150 mm) | 0.017 in (0.4 mm) | 0.029 in (0.7 mm) | 0.019 in (0.5 mm) |
   | 4 in, radius 11.8 in (300 mm) | 0.037 in (0.9 mm) | 0.062 in (1.6 mm), over the limit | 0.036 in (0.9 mm) |

   So 0.45 in of foam still comes close to today's wall on curved skin, but the bare 0.060 in skin already
   meets the limit there. Only flat or nearly flat skin needs help.
5. **Where it fits** (`tools/hull_foam_fit.py`). Only the 215 in² (1,389 cm²) of plain skin that
   `tools/hull_skin_thin.py` can thin is in play. Between 68 % and 72 % of the head and cargo-bay
   skin has room for 0.45 to 0.50 in of foam, and 37 % or less of the exhaust section. Skin without
   room must keep the full wall.
6. **The middle neck is the choke point.** At Y 496 to 504 mm (19.5 to 19.8 in), behind the board
   pouches, the open area is 7.9 in² (5,123 mm²). Foam of 0.25 in leaves 5.7 in² (3,650 mm²); 0.45 in
   leaves 3.6 in² (2,343 mm²), less than the 5.0 in² (3,217 mm²) disc of the 64 mm tail rotor. So every
   foam option leaves the skin at Y 484 to 512 mm alone. Foam over 0.25 in also takes the cargo-bay
   entry (Y 288 to 296 mm) below the 8,000 mm² floor, so that skin stays full too.

### Options

| | X1 (recommended) | X2 | X3 | X4 | X5 |
| --- | --- | --- | --- | --- | --- |
| Skin | 0.079 in (2.0 mm), as today | 0.060 in | 0.060 in | 0.060 in | 0.060 in, bare |
| Foam | none | 0.45 in (11.4 mm) | 0.50 in (12.7 mm), the owner's rule | 0.25 in (6.4 mm) | none |
| Inner face | none | bare foam | bare foam | one ply of 1 oz/yd² glass cloth in epoxy | none |

**Considered and dropped: printed ribs** (owner's pick earlier on 2026-12-27). The trial build netted
-4.9 g forward and +2.1 to +3.6 g aft, about zero (WBS HULL-FDM-SKIN).

### Six checks

![Brief H2: the six checks](figures/brief_h2_six_checks.png)

Panels are numbered as the rows below. In panel 2, the skin at those stations keeps its full wall in
X2 and X3 for the reason shown.

| Check | X1 | X2 | X3 | X4 | X5 |
| --- | --- | --- | --- | --- | --- |
| **1 Statics and dynamics** (10 lbf press, flat 4 in panel; the rim carries 10 lbf) | 0.099 in (2.52 mm) | 0.067 in (1.71 mm) | 0.057 in (1.45 mm) | 0.033 in (0.83 mm) | 0.224 in (5.69 mm), 2.3 times today |
| flat 2 in panel | 0.024 in (0.60 mm) | 0.023 in (0.57 mm) | 0.021 in (0.53 mm) | 0.018 in (0.46 mm) | 0.053 in (1.35 mm) |
| **2 Function** (tail EDF air) | no change | meets the bay floor only with the entry skin left alone; bare foam faces the fan | as X2 | meets the bay floor; the glass seals the foam | no change |
| **3 Structural integrity** (lowest factor of safety under the press; 2.25 wanted) | skin 4.3 | foam bending **1.4**, skin 5.4 | foam bending **1.6**, skin 5.8 | foam shear 4.0, skin 6.7 | skin 2.5 |
| **4 Interactions** | none | foam fits about 70 % of the skin; formers needed around every board, lead and mount | as X2 | foam fits 60 to 100 % by zone; glass laid by hand inside a closed hull | none |
| **5 Weight and balance** | 0; T/W 1.203 | -0.4 to +0.1 oz (-12 to +2 g); T/W 1.203 to 1.205 | -0.3 to +0.2 oz (-7 to +7 g); T/W 1.202 to 1.205 | -0.9 to -0.5 oz (-27 to -13 g); T/W 1.206 to 1.208 | -2.5 oz (-71 g); T/W 1.215 |
| **6 Canonical shape** | no change | drawn shape unchanged; foam swelling or shrinking could move a 0.060 in skin (not computed) | as X2 | as X2 | no change |

Weight ranges run from foam placed only on the thinned patches at 2.0 lb/ft³ to foam poured across
whole areas at 2.3 lb/ft³. The CG moves 0.004 in (0.1 mm) or less for X2 to X4 (X5 not computed). The ledger already carries
22 g of hull foam (`tools/auw_ledger.py` `FOAM-PU-2LB`, "chin/head/flank pours"); if that is the same foam,
X2 to X4 weigh up to 0.8 oz (22 g) less than shown. The glass figures in
X4 (0.0018 in thick, 12 GPa, 68 g/m²) are ESTIMATES with no source.

> [!WARNING]
> Bare foam in X2 and X3 lies in the air the tail EDF draws. A piece that breaks loose goes into the
> fan, and losing the tail EDF takes away hover pitch trim, which can destroy the aircraft.

> [!WARNING]
> Pouring two-part polyurethane foam exposes people to isocyanate. Inhaling it can cause lasting
> breathing injury. The foam maker requires its safety data sheet to be read before use [REF-MAT-020].

### Recommendation

**X1, keep the 0.079 in wall, with no foam.** Foam can make the 0.060 in skin as stiff as today's wall, but the
foam needed gives back 71 to 82 % of the plastic it replaces (0.45 in of foam against 0.019 in
(0.48 mm) of PA12-CF), and foam across the relief lines takes the rest. The gain is under half an ounce. In return the build
takes on a pour inside a closed hull around boards and leads, foam in the fan's air, a tighter duct and
a foam with no data sheet. The foam's own bending strength is also short of the 2.25 factor.

This is a waiver of the skin rule because foam gains little, not a load basis for a thicker wall. It
should be **interim**: the bare 0.060 in skin (X5) is the option with real weight in it, and one curved
coupon of each wall, pressed with 10 and 20 lbf, shows whether curved skin can go bare.

**X4** is the stiffest on ESTIMATED glass data and saves up to 0.9 oz. It
needs a glass data sheet, a test panel and hand layup, so it is a development job, not a print change.

### Adversarial review

Fresh-context reviewer, 1 cycle, verdict: **stands with changes**. It reproduced the numbers and found
the faults in the assumptions. **Strongest case against X1:** the hull is curved, and on curved skin the
bare 0.060 in wall already meets the 0.040 in limit, passes 2.25 on strength and saves 2.5 oz with no
foam in the duct. Keeping 0.079 in everywhere pays 71 g for stiffness that no requirement asks for.
A second cycle on the revised brief has not run.

| # | Challenge | Class | Response |
| --- | --- | --- | --- |
| 1 | 0.45 in holds only for flat, simply supported discs; on a spherical cap no foam thickness matches | fixed, part rebutted | Curved-panel table added. The hull curves mainly one way, and there 0.45 in comes within 0.002 in of today's wall. |
| 2 | Bare 0.060 in rejected on a flat-plate result | fixed | Curved results shown; coupon test added to the recommendation. |
| 3 | X1 passes its own yardstick by construction and has no load basis | fixed | 0.040 in limit added; X1 called an interim waiver. |
| 4 | The owner's rule (X3) is stiffer than X1 on flat panels | fixed | Shown in row 1; the case against foam is strength, air, pour and data, not stiffness. |
| 5 | Foam strength should be 32 psi flexural, not 50 psi tensile | fixed | Factors now 1.4 and 1.6, both short of 2.25. |
| 6 | Ledger already holds 22 g of hull foam | open | Stated under the table; what it covers must be settled before any foam option is built. |
| 7 | Ribs missing | fixed | Listed as dropped, with the evidence. |
| 8 | Thinning masks hold back skin that might be thinned (about 1,860 cm² by the reviewer's filter) | open | Would raise the X4 and X5 savings. Recheck the masks if X5 passes the coupon test. |
| 9 | Aft study covers one section, an older material and a 20 lbf press | fixed | Stated, with factors at 20 lbf. |
| 10 | Case with no practical foam thickness left out | fixed | Row added. |
| 11 | Foam swelling and isocyanate hazard missing | fixed | Row 6 and a WARNING. |
| 12 | Small mass and area mismatch (215 against 229 in²), figure omissions | fixed, part open | X5 added to the figure; foam mass may read about 6 % (2 to 3 g) high. |

### Still unverified

- The project's own foam: maker, stiffness, density as hand-mixed, and its bond to PA12-CF.
- The PA12-CF stiffness across layers (0.5 factor ASSUMED). A stiffer skin needs *more* foam to match.
- The real free panel sizes, edge support and curvature, zone by zone. Any flat, free panel near 4 in
  across is over the 0.040 in limit in every option except X4, today's wall included.
- The duct loss from foam elsewhere in the hull (`tools/tail_edf_flow.py` was not rerun).
- Foam near the tail motor: the sheet reports up to 15 % dimensional change at 200 °F (93 °C).
- Glass-face data and whether it can be laid in the closed hull (X4).
- Buckling and crash loads of a 0.060 in head and cargo bay in PA12-CF.
- Weight growth: X1 leaves about 20 g (0.7 oz) above the 1.20 T/W floor.

### If chosen

- **X1:** record the interim exception in root `AGENTS.md` §7, and add a WBS item for the coupon test: one
  0.060 in and one 0.079 in PA12-CF panel at about 2.5 in radius and 4 in square, plus a flat pair, pressed
  with 10 and 20 lbf. No mesh changes until it is read.
- **X2 or X3:** identify the foam kit and get its data sheet, print and press a test panel, design the
  formers, thin and republish three hull tarballs, and update the ledger.
- **X4:** as X2, plus source the glass and epoxy, and a layup procedure.
- **X5:** needs the owner to accept 1.5 to 2.3 times today's flex; `tools/sls_min_wall.py` (flat plate) fails
  a bare 0.060 in skin above about a 1.5 in (38 mm) span.

### Changelog

- 2026-12-27: drafted; one fresh-context review, changes made.
- 2026-12-27: owner chose X1; test panels, frames and steps added.

Regenerate: `tools/hull_skin_thin.py`, `tools/hull_foam_fit.py`, `tools/hull_foam_skin.py`, then
`tools/brief_h2_fig.py`.

## Brief H3 — moved to Theme N (2026-12-27)

The tandem fan thrust brief is parked in Theme N (owner, 2026-12-27): `docs/THEME_N_DECISION_BRIEFS.md`, Brief H3.

## Brief H5 — How the battery packs get in (2026-12-27)

> [!WARNING]
> **ENGINEERING REVIEW REQUIRED — this output is not a substitute for a qualified engineer.** Every
> result, calculation, and recommendation produced with this skill **must be independently reviewed
> and accepted by a properly qualified individual** — a licensed Professional Engineer or an
> equivalently qualified authority for the jurisdiction and discipline — **before it is applied to
> any system carrying risk to life or safety.**

> [!CAUTION]
> **This skill informs engineering judgment; it does not replace it.** Applying unreviewed results
> to real equipment or hardware — even where no life-safety risk exists — carries a risk of
> equipment damage or property loss.

**OWNER DECISION 2026-12-27: X1, roof hatch one pack wide, port side.** Drawn the same day
(`tools/generate_pack_hatch.py`; figure below). Four things changed from the brief while drawing it:

- **The tray lid is gone.** A lid bolted across the port half does not close the hoops again (factor of safety 1.1 to 1.4). A
  fixed plate at each end of the tray stops the sway instead, and two straps hold the port pack: 3.27 or better against 3.0.
- **The quarter turns sit on two ears along the starboard edge,** at Y 7.8 and 10.0 in (198 and 254 mm). At the aft edge the tray is
  only 0.04 in (1 mm) under the roof. The hatch tilts up on its port tongues and draws off to starboard.
- **The frame is two rails and an aft bar.** It was two rails until 2026-12-28, when a check of the way in
  (`tools/pack_bay_way_in.py`) found that they could not go in with the tray, in either order. The rails go in first and meet on
  the arming socket's aft wall; the tray slides in from the open aft end; the aft bar closes the frame behind it. The tray's front
  corners also touched the hull skin by up to 0.05 in (1.3 mm) and are now beveled: 3.23 or better against 3.0.
- **The arming plug** went to Y 6.4 in (163 mm), and is slimmer fore and aft to clear the nose wiring.

Bay stress with the drawn parts (same method as check 3, hatch and plug carrying nothing): 2,845 / 3,168 psi (20 / 22 MPa) down and
side, 9,373 psi (65 MPa) nose-on, each a little below the X1 column. The nose-on case is still over the limit, as it is for the closed hull.
Mass: rails, straps, fasteners, seal and the hatch's rim 1.6 oz (47 g), less the retired sleds and gate and a lighter plug. The hover CG takes a
0.14 oz (4 g) tail weight, now in the ledger. The text below is the brief as decided.

![Pack hatch as drawn](figures/pack_hatch.png)

**OWNER DECISION 2026-12-27: hidden soft gasket** for both roof hatches, instead of tape over the seams or dry weather only.
Drawn for the pack hatch. The picture above predates it.

- **Gasket:** soft closed-cell silicone strip, 1/16 x 3/32 in (1.6 x 2.4 mm), 13.1 in (333 mm) long [REF-MAT-021], bonded to a
  ledge on the rails. The ledge now runs all the way round. The quarter turns are outside the seal, and their pads set the squeeze.
- **Squeeze:** 18 to 31 % with the hatch bowed by its own gasket (`tools/hatch_seal_fe.py`), against 10 to 50 % ASSUMED. The
  gasket pushes with 11.8 lbf (52 N). A rib 0.3 in (8 mm) wide over the pack holds the aft end down; without it that corner let go.
- **Roof groove:** the published hull has a groove at Y 10.4 to 10.5 in (264 to 267 mm) that left the hatch 0.004 in (0.1 mm)
  thick. It is filled in the hatch; the hull itself waits for HULL-JOIN-Y260.
- **Tongues** reach 0.07 in (1.8 mm) under the port sill, so that the hatch draws off without dragging on the forward ledge.
- **Open:** a water test (no leak limit is set and none is claimed), the adhesive, the gasket's 29 % compression set, and the
  arming plug's own seal.

![Pack hatch gasket in section](figures/pack_hatch_seal.png)

**Question.** How do the two packs get into the head, and what does that do to the roof antennas and
to the belly panel's fasteners?

**Trigger.** WBS PACK-LOAD (2026-12-27, build-blocking): the Flight Engineer power box leaves 1.0 in
(26 mm) behind the tray, and a pack is 1.34 in (34 mm) at its thinnest.

**If nothing is decided.** The aircraft cannot be loaded. The hatch seal, the chin node shelf and the
build guide wait too.

**Bound by.** Canonical outer shape kept; roof arming plug (owner, 2026-12-27); winch and Cargo Observer
on the belly panel (H1-B); 0.079 in (2.0 mm) wall, no foam (H2); 79.4 g crash load in every direction
(plan `2026-10-26-001` R7); SAE fasteners; hover CG window.

**Bottom line.** Recommend **X1, a roof hatch one pack wide**, port side, with a
bonded frame. The first pack lifts out, then the second slides across and follows it. The belly panel then
opens only for maintenance and should change from quarter turns to **screws**. No hull is cut until
a fit gauge, the tray lid check and a load test pass.

### What we measured

1. **The belly is not a real way in.** A search over position and tilt finds no path with only the power box out,
   so a quick-release power box does not solve it. The least that has to come out, besides the panel and winch, is
   **four things: the Flight Engineer power and logic boxes, the RCS gateway and one aft flight-control node**.
   The model uses plain boxes, tilts the pack but does not roll it, and counts no wires.
2. **The packs lift straight out of the roof.** One pack needs a seam 1.6 x 4.9 in (41.5 x 125 mm), Y 6.7 to
   11.7 in (171 to 296 mm), X 0.14 in (3.5 mm) starboard to 1.5 in (38 mm) port. The gap between the lips is 1.40 in
   (35.5 mm) for a 1.34 in (34 mm) pack, and against the tray wall that leaves 0.02 in (0.6 mm) a side. Lengthwise
   there is 0.12 in (3 mm) in all, after the pack moves 0.04 in (1 mm) aft. Leads need room too, so the seam will
   likely have to grow. A printed gauge with real packs and leads settles it.
   The tray has no wall between the packs, so the second one can slide over.
3. **The hull is narrower than the seam at the neck.** At Y 7.2 to 7.8 in (182 to 199 mm) the port seam runs
   out through the shoulder, so the hatch wraps over it. X1 does this on one side, X2 on both.
4. **The arming plug as drawn is in the way** of the front 0.7 in (17 mm) of the packs, and no tilt gets a pack past
   it. It has to move 0.45 in (11.5 mm) forward, with its four contacts in one row.

### What about the antennas and other devices on top?

Nothing is fixed over the packs yet, but two old bookings are:

| Roof item | Station | With a roof hatch |
| --- | --- | --- |
| Bay A hatch | Y 2.4 to 5.4 in (60 to 137 mm) | clear |
| Arming plug | drawn Y 6.3 to 7.6 in (159 to 193 mm) | moves forward, next to the hatch |
| 49 MHz wire | ledger: roof centerline; WBS 2026-06-22: both flanks | keep the flank route |
| Antenna fin | ledger ESTIMATE Y 12.0 in (306 mm), never placed | place it aft of Y 12.6 in (320 mm) |
| GNSS cups | Y 15.5 to 17.0 in (393 to 431 mm); a move forward is planned (TEDF-07) | clear either way |
| TACCO antennas (3) | not placed (BAYA-FWD-11) | keep off the hatch; X1 leaves starboard roof free |
| Tail-end SMA stations | aft of Y 17 in (436 mm) | clear |

Rule for all: **no antenna, wire or device mounts on the hatch**, so it comes off with no lead attached. The unplaced
antennas are not proven to fit elsewhere; that check comes with BAYA-FWD-11.

### Options

- **X1 Roof hatch, one pack wide** — the roof surface itself becomes the panel. Tongues along the sides, two
  quarter turns at the aft edge. A bonded frame, up to 0.20 in (5 mm) deep square to the skin and 0.35 in (9 mm) wide,
  runs round the opening; it thins over the aft end of the tray. The hatch is counted as carrying no load.
  The tray keeps a removable lid over the port pack.
- **X2 Roof hatch, both packs wide, keyed** — 3.0 x 4.9 in (76 x 125 mm). The hatch has to carry hull load through close-fitting
  teeth, about 200 lbf (900 N) a side, or the hull is much weaker.
- **X3 Boxes come out through the belly** — quick disconnects on the four items in finding 1. No hull change.
- **X4 Packs stay in** — fitted at build, charged in place through the arming socket and a balance lead.
- **Dropped:** moving the power box (the layout tool finds no other place); a shorter hatch aft of the present plug (a pack
  cannot tilt out); the Bay A hatch (2.1 x 3.0 in (54 x 77 mm), two nodes under it); no arming plug at all (the last
  connector would be joined with the hatch open and the fans live).

### Six checks

![Brief H5: the six checks](figures/brief_h5_six_checks.png)

| Check | X1 one pack wide | X2 both wide, keyed | X3 boxes out | X4 packs stay in |
| --- | --- | --- | --- | --- |
| **1 Statics and dynamics** (79.4 g x 1.5) | At Y 9.9 in (252 mm): shear 271 lbf (1,205 N), bending 891 lbf-in (101 N-m), side twist 993 lbf-in (112 N-m) | same | same loads, closed roof | as X3 |
| **2 Function** (pack change) | Plug, 2 fasteners, hatch, tray lid, unplug, lift, slide, lift | Plug, 4 fasteners, hatch, tray lid, unplug, lift both | Plug, belly panel with winch, four boxes and their leads, then the packs | None in the field; wait for the charge |
| **3 Structure**, down / side, against 6,237 psi (43 MPa) | 2,958 / 3,257 psi (20 / 22 MPa) | 2,305 / 2,480 psi (16 / 17 MPa); if the teeth are loose 2,953 / 3,367 psi | 3,359 / 3,108 psi (23 / 21 MPa) | as X3 |
| **3 Structure**, nose-on, no bow crush counted | 10,494 psi (72 MPa), **over** | 10,824 psi (75 MPa), **over**; loose 16,231 psi | 7,792 psi (54 MPa), **over** | as X3 |
| **4 Interactions** | Plug and fin move, rain seal | same, and every roof antenna loses more room | High-current joints opened at every flight | Damaged or swollen pack means the X3 teardown |
| **4 Reaching the chin node** (Theme A, under the tray) | Driver through the tray floor reaches the port screws only | Reaches both sides | Under the tray, from aft | as X3 |
| **5 Weight** | +0.7 oz (+20 g) | +1.1 oz (+32 g) | +2.8 oz (+80 g) ESTIMATE | +0.7 oz (+20 g) ESTIMATE |
| **5 CG aft of pivot**, now / with Theme A cuts; window starts at 0.050 in (1.27 mm) | 0.040 / 0.044 in (1.02 / 1.13 mm), **outside**; 0.3 / 0.2 oz (9 / 6 g) at the tail fixes it | 0.033 / 0.037 in (0.84 / 0.95 mm), **outside**; 0.5 / 0.4 oz (13 / 10 g) | 0.071 / 0.075 in (1.80 / 1.91 mm), inside at 80 to 100 % throttle, past the 60 % edge | 0.038 / 0.042 in (0.96 / 1.07 mm), **outside**; 0.4 / 0.3 oz (10 / 8 g) |
| **6 Canonical shape** | Surface unchanged; one seam, two flush heads | one longer seam, four heads | none | none |

**How to read check 3.** The stress is the level that 99.5 % of the material beside the opening stays under, from a finite
element model of 1 x 2 x 1 mm bricks. Without a frame the wide opening goes to 6,701 psi (46 MPa) in a side crash. With a
frame, X1 comes out level with today's closed roof. If its hatch is given teeth as well, X1 drops to
2,414 / 2,354 psi (17 / 16 MPa), as good as X2; worth drawing, but not counted on. A few single bricks at corners read higher, up to 13,500 psi (93 MPa) in
X1 and 12,500 psi (86 MPa) in the closed hull; the brick steps make those unreliable. So this **compares** the options well
but does **not** prove any of them.

**Nose-on.** Even today's closed hull is over the limit if the nose is taken as rigid and the whole aircraft piles up behind
it. A real bow crushes first and lowers that load. That is an existing question for the hull, but X1 makes it worse: by about a
third over the whole bay, and **nearly double** beside the opening forward of Y 9.8 in (250 mm), 11,283 against 5,857 psi (78 against
40 MPa). The test piece has to cover it.

**Holding the packs down.** Each pack pulls up with 57 lbf (254 N) at 79.4 g, 86 lbf (382 N) with the 1.5 factor. Today's tray
works because its hoops are closed. Cut the port half of its ceiling away and the factor of safety falls from 3.06 to **1.38** sideways,
and 1.80 upward on the starboard half, against the 3.0 the tray is designed to. So the port half has to become a **removable lid that
bolts back across the hoops**. It holds the pack and closes the tray again. It is not designed; 0.35 oz (10 g) is booked.

> [!WARNING]
> A pack that breaks loose in a crash can injure people and can burn. The hatch and its fasteners shall not be the only
> thing that holds a pack.

**The chin node.** Its four screws sit under the tray. In X1 the starboard pair cannot be reached from above, so the shelf needs
tongues on the starboard side and screws on the port side, lined up with holes in the tray's mesh floor. The board itself
leaves aft and down through the belly in every option, because the tray is wider than either opening. That last path has not been
checked against the power box.

### Does the belly panel change to screws?

**Yes, if X1 or X2 is chosen.** The quarter turns were picked for a panel opened at every pack change. With a roof hatch it
opens only to reach fuses, the winch or a board.

| Belly panel, 10 fasteners | Quarter turn (Camloc 5F) | #4-40 screws into trapped steel locknuts |
| --- | --- | --- |
| Load if the winch line breaks, each | 21.9 lbf (97.5 N) against 100 lbf working [REF-STD-BOLT-003] | 21.9 lbf (97.5 N); nut and screw rating requires verification |
| Frame width at each fastener | 0.62 in (15.7 mm) | 0.52 in (13.3 mm) |
| Frame thickness needed | 0.143 in (3.6 mm) | 0.152 in (3.9 mm); 0.157 in (4.0 mm) planned |
| Mass of ten, neither yet in the ledger | 1.1 oz (30 g), stud ASSUMED | 0.5 oz (13 g) ESTIMATE |
| Panel removal | 24 deg tilt | 24 deg tilt, same fastener places |

Steel nuts, not heat-set inserts, because a dropped load or a broken line pulls straight on them. The winch,
fairlead and gasket do not change. The engraved text on the panel changes from fasteners to screws, and line 1,
"PULL ROOF ARMING PLUG", stays.

> [!WARNING]
> The belly panel shall not be opened until the roof arming plug is out. With the plug in, the bus bars
> behind the panel are live and the tail fan can start. The plug breaks both pack positives. X1 and X2
> also let the packs be lifted out first; X3 and X4 do not.

### Printing

The frame prints on its own, flat side down, so its layers run along the sills, and bonds under the roof. The check above still uses
the weaker build-axis strength. The hatch comes from the same roof surface and prints standing on its forward edge. Nothing
needs the hull split. The opening should be drawn into the hull model, not sawn by hand.

### Found on the way: the head barely joins the cargo bay

Between Y 10.0 and 10.7 in (254 and 272 mm) the published hull has gaps of 0.05 to 0.13 in (1.2 to 3.3 mm) between the roof
shell and the floor and gear housings. The roof shell alone carries the head there. The model as published moves the nose 8.5 in (216 mm)
under the 79.4 g drop load; with the gaps closed it moves 0.17 in (4 mm). This is there **whatever is chosen here**. The numbers above assume the
gaps are closed at the S48 re-cut.

> [!WARNING]
> The published forward hull shall not be printed for flight until these gaps are closed. The head carries the flight packs and could
> break away, which would destroy the aircraft and could injure people below.

### Recommendation

**X1.** It changes packs without taking the aircraft apart, keeps half the roof, and matches the closed roof in a drop or side crash without
needing the hatch to carry load. It costs 0.7 oz (20 g) plus about 0.3 oz (9 g) at the tail.

**Strongest case against it.** It cuts both the narrowest part of the hull and the tray's closed hoops, and nearly doubles the nose-on
stress beside the opening in a hull already over its limit. The second pack is worked sideways with 0.12 in (3 mm) to spare for leads, and the
tray lid is not designed. X4 avoids all of that, at the price of no field pack change
and of charging packs inside a plastic hull, where the Operators Manual asks for a fire-resistant container.

### Still unverified

- Strength in absolute terms: no mesh refinement, buckling, bond line or crash dynamics; build-axis strength factor 0.5 ASSUMED.
- Nose-on load with a crushing bow.
- Tray lid and its joints, hatch tongues, rain seal, and the frame bond.
- The plug in one row at Y 6.5 in (164.5 mm): contact sleeve sizes ASSUMED; it trims the avionics trunk by about 0.04 in (1 mm). Not drawn.
- Quarter-turn stud mass, locknut choice and rating; room for the unplaced antennas.

### If chosen

- **X1 or X2:** draw frame, hatch, tray lid and moved plug; **three gates before the hull is cut** (S48): a gauge with real
  packs and leads, the tray check with its lid, and a load test of a printed bay;
  chin shelf with Theme A; masses in the ledger and tail trim; belly panel to screws (HATCH-FAST-1); antennas off the hatch (BAYA-FWD-11);
  one seal design for both roof hatches (BAYA-FWD-10).
- **X3:** quick disconnects on every heavy lead, repeat-use belly fasteners.
- **X4:** a charging procedure with a fire plan.

### Adversarial review

Two cycles, each by an independent reader with fresh context.

- **Cycle 1** upheld top access and rejected the first hatch (both packs wide, not keyed). Its findings (seam wider than the neck, frame
  thickness on the slope, plug well and hatch acting as one opening, a guessed corner factor, no nose-on case, no pack hold-down, CG on the edge,
  missing narrower and keyed hatches, belly route tested without tilt) led to X1 as it now stands.
- **Cycle 2: X1 stands with changes.** It reran the finite element cases and got the same numbers.

| Cycle 2 finding | Answer |
| --- | --- |
| Cutting the tray ceiling breaks its closed hoops, unchecked | **Fixed**: computed, 1.38 against 3.0; removable lid added; its design is **open** |
| Frame overlapped the aft end of the tray | **Fixed**: frame trimmed clear, all cases rerun |
| Lift is tighter than stated; lead room not counted | **Fixed** in the text; fit with leads is **open** (gauge) |
| Nose-on increase understated | **Fixed**: both regions given |
| X1 with a keyed hatch not mentioned; "as strong as X2" wrong | **Fixed** |
| "Least" belly teardown holds only inside the model | **Fixed**: limits stated |
| Fastener station differed between figure and balance | **Fixed**: Y 11.4 in (290 mm) |
| Hull gap needs a callout and a repeatable source | **Fixed**: WARNING; published hull added to the result file |


### Changelog

- 2026-12-27: owner chose X1; drawn result and four changes added at the top.
- 2026-12-27: owner chose a hidden soft gasket; pack hatch, rails and bay stress redone.
- 2026-12-27: drafted as "H4", renamed H5 (Theme N's motor brief already holds H4); hatch redesigned to one pack wide after the first independent review.

Regenerate: `tools/brief_h5_fe.py closed closed+ full+ full_frame+ full_keyed+ one_frame+ one_keyed+`, then
`tools/brief_h5_pack_access.py`, then `tools/brief_h5_fig.py`.

## Brief H6 — Where the TACCO and 49 MHz antennas go (2026-12-28)

> [!WARNING]
> **ENGINEERING REVIEW REQUIRED.** This brief is not a substitute for a qualified engineer. A qualified person shall review every result before it is applied to a system that carries risk to life or safety.

**Status: DRAFT — UNDER REVIEW.** The fresh-context adversarial review has not run (no reviewer was authorized in this thread). Treat every recommendation below as unreviewed.

**Question (BAYA-FWD-11).** Where do the 915 MHz (mLRS), 2.4 GHz (ZigBee) and 5 GHz (Wi-Fi) TACCO antennas go, and where does the 49 MHz wire run? No airborne antenna part is in `current-specification/bom_revU.csv`. If nothing is decided, the three MMCX leads cannot be cut to length and the hull cannot be closed.

**Already in force.** No antenna on either roof hatch (Reep). Skin stays 0.079 in (2.0 mm) interim (2026-12-27). Brief H5 rule: place any fin aft of Y 12.6 in (320 mm). Look for canonical spots first (Reep 2026-12-28 11:57Z). 49 MHz wire runs on the flanks (WBS 2026-06-22).

![Antenna stations rendered on the forward hull](figures/brief_h6_antennas.png)

*Figure: top and port views of `head_cargo_shell24_2mm_merged_hatch.stl`. Regenerate with `python3 tools/brief_h6_antenna_fig.py` (needs the hull tarballs unpacked). Envelopes only.*

### Canonical spots examined

| Spot | Where (measured on the hull mesh) | Verdict |
|---|---|---|
| S, spine row on the back of the head | Y 11.6–12.4 in (295–315 mm), arc over X ±1.8 in (±45 mm), about 0.16 in (4 mm) tall (height-scan heuristic, unverified) | Too small to carry an antenna; keep as the canonical landmark and place the fin aft of it |
| H, spines beside the pack hatch | Y 3.3–4.3 in (84–110 mm), about 0.55 in (14 mm) rise | Beside the hatch and a short ground plane; not used |
| Existing dorsal fin A | 0.79 × 0.16 × 1.38 in (20 × 4 × 35 mm), Y about 13.0 in (330 mm) | Unplaced until now; aft of the spines and past the Brief H5 limit |

### Options

- **A — all three outside on the dorsal fin.** 2.4/5 GHz on the fin as it is. 915 MHz needs a longer fin (A2, 3.5 in (90 mm) long, 0.16 in thick) to carry a flat patch; the Ezurio FlexPIFA EFB9020A3S-15MHF1 is 3.5 × 1.6 × 0.24 in (88 × 40 × 6.2 mm).
- **B — 915 MHz inside the roof, 2.4/5 GHz on the fin.** Patch under the roof at Y about 12.9 in (328 mm). Clearance against the N2/N4 hangers and feeds is NOT checked.
- **C — 915 MHz at a tail-end station** aft of Y 17.2 in (436 mm), 2.4/5 GHz on the fin. Adds a long coax run past the GNSS cups.
- **D — measure a PA12-CF20 coupon first**, then choose A, B or C. Delays the hull close until the coupon is printed and measured.

### Checks (avionics set plus canonical shape)

| Check | A | B | C | D |
|---|---|---|---|---|
| Electrical (RF) | Clear air path; no skin loss | Skin loss unquantified (see below) | Clear air path; longer coax, loss not computed | Closes the unknown |
| Function | 88 mm patch does not fit the 20 mm fin, so A2 is required | Patch fits under the roof by envelope | Fits by envelope | As chosen |
| Structural | Longer fin is a new bonded cantilever; not analyzed | None added | New station mount; not analyzed | None until chosen |
| Interactions | Fin sits aft of S and forward of the GNSS cups (Y 393–431 mm) | Hangers/feeds unchecked | Near tail SMA stations | n/a |
| Weight and balance | Not computed | Not computed | Not computed | Not computed |
| Harness/mounting fit | Three MMCX jacks, short leads | Short lead for 915 | Longest lead | n/a |
| Thermal | No effect expected (ASSUMED) | Patch in the closed roof; not assessed | No effect expected (ASSUMED) | n/a |
| Canonical shape | A: none. A2: changes the fin outline | None outside | Adds an external station | n/a |

**RF through the skin (cited).** The only source found is Polymers 2023 (PMC10748082): a 2 mm printed Markforged Onyx (chopped carbon nylon) sample, 0.03–3 GHz, with no continuous fiber. It reports loss "below 10 dB" over the full range and gives no figure at 915 MHz or 2.4 GHz and nothing at 5 GHz. PA12-CF20 was not measured. Range scales as 10^(loss/20): 3 dB leaves 0.71 of range, 6 dB leaves 0.50, 10 dB leaves 0.32. The 10 dB figure is an upper bound, not a measurement of our skin.

**Verified part data.** Ezurio FlexPIFA: 902–928 MHz, peak gain −0.1 dBi, efficiency better than −3.6 dB, characterized on 1.5 mm polycarbonate. Abracon ACAR0301-SW2: chip antenna, 2.4/5 GHz, needs a matched PCB. Taoglas GW.71.5153: external hinged dipole, 2.4 GHz efficiency 72.7–77.6 %, 5 GHz up to 82.3 %. Shortlist: `/mnt/project-files/theme-h/antennas/BAYA-FWD-11-antenna-shortlist.md`. Nothing is ordered.

### 49 MHz wire (shown as E, not part of the choice)

Per the WBS, two flank wires with posts at 4.7 in (120 mm) and 22.8 in (580 mm) from the nose. The shoulder height is still unset (`rcrs49_wire_post.scad` header), so E is drawn at the widest point, Z 8.6 in (217 mm), as an ASSUMPTION. The WBS recommends Z of at least 2.6 in (65 mm) in the door span; that door is retired, so the rule needs recheck. A 455–620 mm bar or wire is about λ/10 at 49 MHz (λ = 20.1 ft (6.12 m)); the antenna is electrically short and its range is not computed here. Counterpoise (copper wire versus carbon keel) is still the open WBS Step 4 decision.

### Added 2026-12-28 (owner suggestions, not yet drawn on the figure)

- **F — socket antennas in place of spines.** Two spines become short antennas on sockets. Which spines is open: the back-of-head row S (about 0.16 in (4 mm) tall, Y 11.6–12.4 in (295–315 mm)) or the longer port-side spines at Y 3.1–4.4 in (78–112 mm), Z 9.4–10.2 in (240–258 mm), which are beside the pack hatch (measured by hull point scan). The second set sits next to a roof hatch, so it breaks the no-antenna-near-the-hatch rule unless the owner waives it.
- **G — replace one or both port nose probes.** The mesh shows two thin probes on the port side only: upper at Z 8.0 in (203 mm), lower at Z 7.8 in (197 mm), each reaching from the nose to about Y 2.0 in (52 mm) (measured by hull point scan; the starboard side has one short pod). They sit forward of the pack bay, away from the hatch, in clear air. They are thin (not yet measured), so an antenna there must match the probe outline to keep the canonical shape. This is the best canonical fit found so far; the part (a 2.4/5 GHz whip or a 915 MHz loaded whip) is not selected.
- **E revised — 49 MHz wire run along the skin.** Owner prefers the wire along the skin. A groove or surface-bonded wire on each flank removes the posts and the door-swing rule; it is still short against λ and its range is not computed. Shoulder height and counterpoise remain open.

### Owner placements 2026-12-28 12:39Z, checked against the hull mesh

- **Probes (G):** confirmed. Mesh points at X 0.6–1.4 in (15–35 mm), Y 0.2–2.4 in (5–60 mm), Z 7.6–8.3 in (192–212 mm). The owner also notes they have a clear view from below; the dorsal fin is shadowed by the hull from the ground station, so the fin stays withdrawn.
- **Center spines near X 0, Y 110, Z 260 (F):** not found at that point. On the published hull with the hatch (`head_cargo_shell24_2mm_merged_hatch.stl`) the roof at X 0, Y 110 is the open pack-hatch cut (top at Z 7.4 in (187 mm)). On the hull without the hatch the roof there is Z 11.0 in (280 mm), not 260. X 0, Y 110 also lies inside the pack hatch (Y 60–137, X ±27), which the "no antenna on a hatch" rule excludes. Whether the spines are on the hatch lid, and whether the rule is waived, is open.

### Spine clearance and polarization of the horizontal 915 MHz spines (2026-12-28)

**Clearance (height scan of the hatch hull only, not a solid-model check).** Roof heights beside the hatch at Y 3.3–4.1 in (84–105 mm): port |X| 1.4 in (36 mm) reaches Z 10.2 in (259 mm), and |X| 1.9 in (48 mm) reaches Z 9.6 in (243 mm). The starboard side has a feature at |X| 1.9–2.1 in (48–54 mm) reaching Z 10.1 in (256 mm) that the port side lacks, so the spines are not mirror images. The scan cannot give each spine's true length or tip. A horizontal 3.2 in (82 mm) element starting at Y 3.8 in (97 mm) ends near Y 7.0 in (179 mm), inside the roof strakes' Y span (165–230 mm) and 0.5 in (13 mm) inboard of their X ±63 mm. Strake and hatch-frame clearance stay unmeasured.

**Polarization.** A horizontal element is horizontally polarized. Against a vertical ground antenna the two are cross-polarized. Cited: loss follows 20·log(cos θ), 45° off costs up to 3 dB, near 90° costs more than 20 dB ([Interference Technology, antenna polarization measurements](https://interferencetechnology.com/antenna-polarization-measurements/)); the loss factor is |ê₁·ê₂|² ([University of Toronto ECE422 notes](https://www.waves.utoronto.ca/prof/svhum/ece422/notes/12-friiseffects.pdf)). A dipole-type element also has a null along its own axis (textbook result; no source verified here), so an aft-pointing spine is weak dead astern and strong abeam. Simplest fixes: tilt the ground antenna 45° (up to 3 dB against either polarization, per the first source) or use a circularly polarized ground antenna (about 3 dB against a linear one, per a patent description, not a standard; verify). Aircraft bank also changes θ in flight; not computed. The 915 MHz link margin with the ground antenna is not computed here.

### Antenna root mounting (owner direction 12:48Z)

The root of each antenna may sit partly in a slot cut into the skin, covered by an epoxy. The skin is 0.079 in (2.0 mm), so the slot leaves less than that under the root; slot depth, remaining wall, bond strength and the epoxy are not yet chosen or tested. Open items: an epoxy near the feed point shifts the tuning (dielectric loading, not computed); a rigid whip in a shallow slot is a peel and bending load on a printed skin; and the spine socket idea (removable) differs from a bonded root (not removable). Needs a bond coupon, like the open 99 psi bay-A bond item, before it is accepted.

### Solid clearance check and ground reference (2026-12-28, measured on the hatch hull)

**Clearance (measured).** A 0.12 in (3 mm) rod (diameter ASSUMED), 3.2 in (82 mm) long, flat and pointing aft from a root at X ±2.0 in (±50 mm), Y 3.8 in (97 mm), one radius above the roof surface there, against 4 million surface samples of `head_cargo_shell24_2mm_merged_hatch.stl`: port clearance 0.03 in (0.8 mm) at the root, 0.3–0.5 in (7.5–11.6 mm) along the rest, and 0.5 in (11.6 mm) at the tip (Y 169). Starboard clearance is 0.01 in (0.3 mm) at the root and 0.06 in (1.5 mm) at Y 109, then 0.4–0.8 in (11–20 mm). The roof falls away aft, so the rod does not meet the roof strakes (X ±63, Y 165–230) at X ±50. Starboard's higher spine (roof Z 10.1 in (256 mm) to Y 108) crowds the first 0.5 in (12 mm). The sample method resolves about 0.04 in (1 mm), so the root contact is within its noise. The hatch edge is 0.9 in (23 mm) inboard.

**Ground reference and isolation.** The skin is chopped carbon fiber in nylon, so it may conduct (resistivity unmeasured; no source verified). A quarter-wave element needs a defined ground reference. Do not use the skin as one without measuring it: it may be a lossy, uncontrolled ground. Safer to treat the spine as a dipole, or as a monopole over its own ground, fed by coax that ends at the root. The slot lining shall isolate the root and its coax shield from the skin, with the ground defined by the feed and not by contact with the skin. The 3 mm rod, the dipole option and the lining material are open, and none is verified.

### Ground station discone idea (owner, 12:52Z)

Cited ([Wikipedia, Discone antenna](https://en.wikipedia.org/wiki/Discone_antenna); [MathWorks discone](https://www.mathworks.com/help/antenna/ref/discone.html)): a discone is omnidirectional and vertically polarized, usable over a range up to about 10:1, with cone length a quarter wave at the lowest frequency and a disc about 0.7 of a quarter wave across. Sources disagree on its transmit efficiency against a narrow-band antenna.

**Clash (computed).** 49 to 915 MHz is a ratio of 18.7:1, beyond the cited 10:1, so one discone for both bands is not supported by these sources. For 49 MHz alone, λ is 20.1 ft (6.12 m), the cone would be about 5.0 ft (1.53 m) long and the disc about 3.5 ft (1.07 m) across (computed from the rules above). A discone is vertical; the horizontal 915 MHz spines and a fuselage-run 49 MHz wire are horizontal, so each is cross-polarized to it (loss per the polarization note above, up to more than 20 dB near 90°). Correction: a vertical 49 MHz ground whip is also cross-polarized to a horizontal skin-run wire, so the earlier split did not fix it. **Recommended ground-station plan:** a circularly polarized antenna for 915 MHz (about 3 dB against linear, per a patent description, not a standard; verify), which also tolerates aircraft bank; and a horizontal 49 MHz dipole, about 10 ft (3.06 m) overall (half wave, computed), matching the horizontal wire, set broadside to the flying area because a dipole has a null along its axis (textbook result, no source verified here). Not computed: 49 MHz range, ground reflection effects, and link margin. Open: whether a discone suits the ground station at all, and the root filler. Sources found are weak (vendor listings and patents, no side-by-side RF test): absorbed water (dielectric constant about 81) detunes an antenna; silicone potting can have very small water uptake and polyurethane takes up more ([US 9,660,325](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/9660325)); polyurethane potting listings show dielectric constants of 4.1–4.3, one 6.63, and an epoxy listing 4.7 at 10 kHz (not an RF figure). A forum report recommends a low-dielectric RF-rated potting ([Low Power Lab forum](https://lowpowerlab.com/forum/rf-range-antennas-rfm69-library/915mhz-lora-moteino-and-potting/)). Candidate: a silicone filler for tuning stability, with epoxy only as the structural bond away from the feed. Silicone's bond to the skin is unknown. No ranking is verified: bench-test the real root with each filler.

### Ground station matched to horizontal aircraft elements (owner, 12:56Z)

Owner direction: the 49 MHz wire and the 915 MHz spines are both horizontal, so the ground side shall be horizontally polarized for both. This supersedes the circular-polarization suggestion above. Plan: a horizontal half-wave dipole for 49 MHz, about 10 ft (3.06 m) overall (computed), broadside to the flying area; for 915 MHz, a directional or patch-type antenna mounted rotated 90° so its polarization is horizontal, or a horizontal dipole (no part chosen). Aircraft bank costs 20·log(cos θ) by the cited formula: 15° 0.3 dB, 30° 1.3 dB, 45° 3.0 dB, 60° 6.0 dB (computed; pitch and yaw not computed). The aft-pointing spine is weak dead astern and strong abeam (textbook, unverified here), so keep the ground antenna off the aircraft's tail line. Not computed or verified: 49 MHz range, ground reflection over the site, the 915 MHz link margin, and whether the antenna can be mounted with ground-plane effects acceptable.

### 915 MHz link margin and ground antenna size (computed 2026-12-28)

No stated range exists in the repo; the operations rule is unaided visual line of sight [REF-FAA-002 §107.31] (OPERATORS_MANUAL), with no distance given. Margins are therefore shown at several distances. Inputs: receiver sensitivity −112 dBm (19 Hz mode) and −108 dBm (31 Hz) from the [mLRS repository](https://github.com/olliw42/mLRS) mode table; transmit power 20 dBm, the value the mLRS range table assumes (our bare STM32WLE5JC's actual setting is unverified; the Seeed Wio-E5 module is listed at 22 dBm); aircraft antenna 2 dBi, ground antenna 6 dBi (both ASSUMED, not part data); free-space path loss 20·log(d km) + 20·log(915) + 32.44 (computed). "Reduced" case: 3 dB skin/root loss (ASSUMED from the 10 dB upper bound found earlier), 3 dB bank/polarization, and 10 dB for the aft-pointing spine's weak side (ASSUMED).

| Distance | Path loss | Margin, 19 Hz, ideal | 19 Hz, reduced | 31 Hz, reduced |
|---|---|---|---|---|
| 0.25 nm (0.46 km) | 85 dB | 55 dB | 39 dB | 35 dB |
| 0.5 nm (0.93 km) | 91 dB | 49 dB | 33 dB | 29 dB |
| 1 nm (1.9 km) | 97 dB | 43 dB | 27 dB | 23 dB |
| 2 nm (3.7 km) | 103 dB | 37 dB | 21 dB | 17 dB |
| 5 nm (9.3 km) | 111 dB | 29 dB | 13 dB | 9 dB |

Free space only; ground reflection and terrain are not included. The mLRS table's own range figure assumes 12 dB of margin. By this arithmetic the horizontal spines keep more than 12 dB out to 5 nm at 19 Hz even in the reduced case, but the aircraft 2 dBi and skin numbers are unmeasured.

**Ground antenna size.** A half-wave dipole at 915 MHz is about 6.4 in (163 mm) long (computed: λ = 12.9 in (328 mm)). A 6 dBi horizontally polarized patch or small Yagi is on the order of one half wavelength across; no part or gain is verified. Mount it rotated so the polarization is horizontal.

### 2.4 and 5 GHz links covering the gaps (owner, 12:59Z)

The 2.4 GHz (ZigBee) and 5 GHz (Wi-Fi) links in the port nose probes can cover what the 915 MHz spines miss, but only if their pattern differs. The probes run fore-aft, so a probe-mounted element lying along Y has its null along Y too, the same dead-astern direction as the aft-pointing spines (textbook null, unverified here); and the probes are on the port side only, so the starboard side of the airframe shadows them to starboard. To cover the gaps, orient the 2.4/5 GHz elements across Y (short stubs at the probe tip, 1.2 in (31 mm) and 0.5 in (14 mm) quarter waves, computed) or vertical, and accept that a different polarization costs the matching loss on the ground side (use a ground antenna for those bands with a polarization that fits). Link margins for 2.4 and 5 GHz are not computed (higher path loss than 915 MHz: 8.5 dB and 15.6 dB more at the same distance by 20·log(f), computed). Port-side-only probes leave the starboard shadow open unless the second nose probe or a starboard spine is used.

### Provisional 2.4/5 GHz choice and margins (coordinator call, owner may change)

**PROVISIONAL:** vertical stubs at the tips of the port nose probes (2.4 GHz: 1.2 in (31 mm); 5 GHz: 0.5 in (14 mm), free-space quarter waves, computed), so these bands radiate best astern and abeam where the horizontal 915 MHz spines are weak. A vertical stub stands outside the probe outline by those lengths, a small canonical-shape departure that the owner must accept; the ground antennas for these two bands are then ordinary vertical ones. The starboard side stays shadowed.

Margins (computed): transmit 20 dBm, aircraft 2 dBi, ground 5 dBi, matched polarization, 3 dB skin and 10 dB off-axis (both ASSUMED). Receiver sensitivities −95 dBm at 2.4 GHz and −80 dBm at 5 GHz are ASSUMED typical values, not verified for our radios.

| Distance | 2.4 GHz path loss | 2.4 GHz margin | 5.5 GHz path loss | 5 GHz margin |
|---|---|---|---|---|
| 0.1 nm (0.19 km) | 86 dB | 23 dB | 93 dB | 1 dB |
| 0.25 nm (0.46 km) | 93 dB | 16 dB | 101 dB | −7 dB |
| 0.5 nm (0.93 km) | 100 dB | 9 dB | 107 dB | −13 dB |
| 1 nm (1.9 km) | 106 dB | 3 dB | 113 dB | −19 dB |

So under these assumptions the 5 GHz link closes only to about 0.1 nm (a very short gap filler) and 2.4 GHz holds 9 dB or more to 0.5 nm; 915 MHz carries the long range. Free space only.

### Canonical spots for 2.4 and 5 GHz (owner, 13:01Z) — supersedes the provisional vertical stubs

Compared the Henning model photos (internal reference only, not embedded) with the hull meshes.

- **Stern lower blades (new canonical spot).** The rear shell has two blade-like features, one each side, low and aft: Y 23.6–27.2 in (600–690 mm), outboard edge at X ±2.2 in (±56 mm) at the front tapering to ±1.5 in (±39 mm) at the tip, Z 3.7–5.9 in (93–150 mm) at the root and 4.6–5.3 in (116–135 mm) at the tip (measured by point scan of `rear_shell24_2mm_repaired.stl`; thickness unmeasured). They are canonical, on both sides, low (clear view of the ground station when it is below or beside), and aft, so they fill the astern gap left by the aft-pointing spines. A 2.4 GHz quarter wave is 1.2 in (31 mm) and a 5 GHz one 0.5 in (14 mm), so each blade can hold both inside its outline (fit not checked).
- **Belly patch (owner suggestion).** A flat patch on the belly has a good view below and adds no outside part. Open: the belly panel carries the winch, the Cargo Observer, the gasket and the 5R2 fasteners and comes off with a connector, so a patch on it needs a lead that unplugs with the panel; a patch inside the skin sees the unmeasured skin loss again; a patch outside is flush but near the winch servo and the ground. No size is given: a 2.4 GHz patch needs a ground plane about half a wavelength across, about 2.4 in (61 mm) (computed, free-space λ 4.8 in).
- **Probes:** stay a fallback for 2.4/5 GHz along the probe (inside their outline, no change to the canon).

**Provisional plan change:** put 2.4 and 5 GHz in the stern lower blades (both sides), with the belly patch as the alternative; drop the vertical probe stubs. Polarization of an element in a blade is set by its orientation there and is not yet chosen; the ground side must match it. Margins computed earlier for 2.4/5 GHz still apply as free-space estimates only.

### Recommendation (revised 2026-12-28, after the owner rejected the fin)

The owner does not want the dorsal fin: it breaks the canonical lines. A and A2 are withdrawn and kept only as the rejected baseline. Recommended: **G and F together, E along the skin, D in parallel.**

- **G first:** put the 2.4/5 GHz antennas (quarter waves of 1.2 in (31 mm) and 0.5 in (14 mm), computed free space) in the port nose probes. They are canonical, in clear air and forward of the pack bay.
- **F second (owner direction 12:46Z):** the 915 MHz antennas become the port and starboard spines beside the pack hatch (X ±2.0 in (±50 mm), Y 3.8 in (97 mm), outboard of the lid at X ±27 mm), horizontal and pointing aft, so no new vertical part. Length 3.2 in (82 mm) free-space quarter wave, computed; a shorter loaded element is possible with an unquantified efficiency cost. The mesh spine is shorter and swept; its true length, whether it can be replaced, and clearance to the roof strakes (X ±63, Y 165–230) are unmeasured. Both sides cut hull shadow.
- **E along the skin** for 49 MHz, as the owner prefers.
- **D:** print the PA12-CF20 coupon so the unmeasured skin question is closed before the hull is cut.

**Strongest case against.** G's probes are thin, so a real antenna may not fit their outline, and a 915 MHz whip on a spine socket still sticks up. If both fail, B (915 MHz inside the roof) is the fallback, and only a coupon can say how much the skin costs.

### Still unverified

- PA12-CF20 loss at 915 MHz, 2.4 GHz and 5 GHz (coupon).
- Molex 206764-0050 datasheet (download failed); jack and lead data unread.
- Inside-roof clearance for B against N2/N4 hangers and feeds.
- Spine heights (heuristic scan); fin cantilever strength; weight and CG effect of A2.
- 49 MHz shoulder height, counterpoise, and range.
- Adversarial review (pending).

### Changelog

- 2026-12-28: drafted; adversarial review pending.

### What each option commits us to

- **A:** draw A2 (or an alternate 915 part), a fin joint, coax leads to the fin.
- **B:** a clearance check inside the roof, plus the skin coupon.
- **C:** a tail station mount and the longest lead.
- **D:** print and measure a coupon, then choose.

## Brief S7-FM5 — Capture the pawl-spring preload adjuster (2026-12-20)

> **WARNING — ENGINEERING REVIEW REQUIRED.** This brief recommends; it does not decide. Every
> result here shall be reviewed by a qualified engineer before it is applied.

**Question.** How shall the pawl-spring preload, which sets the 1.80 lbf (8.0 N) slip shed point
(OD-15), be held so that it cannot drift and its adjuster cannot come loose? **Trigger.** WBS
fuselage-mid WINCH-PANEL-FIT containment check: FM5's old slip collar no longer exists; the preload
now sits on an M3 set screw in a tapped hole in printed PA12-CF (`generate_cargo_mounts.py`
`make_winch_pedestal_stbd`, tap drill Ø2.5 mm, vertical, about 0.79 in (20 mm) aft of the axle, above
the catch-solenoid saddle band). **If nothing is decided:** vibration can turn the screw and the shed
point drifts (figure); a screw that backs fully out is loose debris beside the spool and ratchet ring.

**OWNER DECISION 2026-12-21 (Reep): D, fixed seat with shim stack.**

**Bottom line.** Recommend **D: delete the set screw and set the preload with a shim stack under a
fixed seat.** No part can turn or leave. 0.004 in (0.1 mm) shims trim in steps that are finer than
one quarter turn of the screw. Second choice: **B**.

![FM5 shed drift](figures/brief_s7_fm5_shed_drift.png)

*Figure: shed tension against set-screw drift. M3 coarse pitch is 0.5 mm per turn. Shed force scales
with spring force (spec §3.4). The spring rate k is ASSUMED to be 0.10–0.40 N/mm because no spring is
sourced. Regenerate with `python3 tools/brief_s7_fm5_fig.py`.*

| Check | A: insert + nylon-patch screw | B: insert + screw + M3 jam nut | C: A + keeper-bar tab over head | **D: fixed seat, shim stack** |
|---|---|---|---|---|
| Statics and dynamics | One turn moves the shed point 0.09–0.36 lbf (0.4–1.6 N); one retention | Same, two retentions | Same, two retentions | No drift path. One 0.1 mm shim = 0.02–0.07 lbf |
| Function (bench trim) | Hex key in place | Loosen nut, trim, retighten | Lift bar, trim, refit | Remove seat, change shims, refit (access UNVERIFIED) |
| Structural integrity | Insert carries the thread | Nut preload on the insert face | As A | No threaded adjuster |
| Mechanism interactions | Screw can back fully out: debris | A loose nut is debris too | Needs a ~0.67 in (17 mm) cantilever tab from the bar (Y ±3 mm) out to the screw over the saddle: geometry not drawn | None |
| Weight and balance | < 0.04 oz (1 g) | +0.02 oz (0.5 g) | Not estimated (tab undrawn) | ≈ 0 |
| Canonical shape | Inside the hull, no effect | same | same | same |

**Why D.** A fails FM5's own rule: with its first retention gone, the part must stay captive. C
needs a long cantilever tab that has not been drawn. B works, but a nut that loosens is itself
debris. Bench trim is kept because printed-part friction is known only to about ±30 % (spec §3.4).
D keeps the trim at shim resolution and makes drift impossible. It costs a seat removal for each
trim step.

**Hazard grading.**

- **WARNING:** a shed point that falls lets the payload drop early, which can injure people under the load.
- **WARNING:** a shed point that rises means a snagged line may not shed, which can destroy the aircraft (loss of hardware, CNAF M-3710.7 grading).

For either hazard, check the shed point with a hanging test load after every trim.

**Still unverified.**

- The spring rate (no spring is sourced).
- How the seat is reached for re-shimming (D), and the seat-retention design.
- The heat-set insert size for M3 in PA12-CF (A–C).

**Commits us to.**

- Seat and shim pocket geometry in the generator.
- A shim kit BOM row.
- The FMEA FM5 row rewritten (it still names the retired slip collar).
- A preflight inspection item for the hanging-load shed check.

## Brief S7-BUS — Wire the STS3032 to the winch gateway `J_FLEX` (2026-12-20)

> **WARNING — ENGINEERING REVIEW REQUIRED.** This brief recommends; it does not decide.

**Question.** How shall the STS3032's single-wire half-duplex TTL bus connect to the winch gateway
(CAN-PERIPH-GW-1, MCU TI MSPM0G3507)? **Trigger.** Owner choice of the standard STS3032
(2026-12-20) retires the LibreServo RS-485 path; spec §5.1.1 was left "to confirm".
**If nothing is decided:** the winch has no command path.

**Facts.**

- **Servo bus** [REF-SENSOR-071 §7]: half-duplex asynchronous serial, no parity, 38,400 bps to 1 Mbps. Input high 2–5 V, low 0–0.45 V; default rate 1 Mbps.
- **Free pins:** On the winch gateway `J_FLEX` (spec §5.1), `FLEX_UART_TX/RX` (PA0/PA1, UART0) are free now that the load-cell ADC uses `FLEX_TTL_GPIO`. `FLEX_PWM_IO` drives the catch solenoid. No spare pin is confirmed for a direction line; spec open item 20 already asks for the ADC's second pin.
- **Pin type:** The MSPM0G3507 datasheet (TI SLASEX6C, Table 6-2) lists PA0 (UART0_TX) and PA1 (UART0_RX) as 5 V-tolerant open-drain (ODIO, 1.62–5.5 V). For UART these pins need an external pullup to output high (datasheet §"ODIO" design note). UART0 also supports ISO 7816 smart-card mode (feature table). *(SLASEX6C is held at SecureControllers/datasheets/mspm0g3507.pdf; no REF-ID has been filed yet.)*

| Check | **A: wired-AND bus, one pullup** | B: buffer pigtail with direction pin | C: reopen servo choice (RS-485 servo) |
|---|---|---|---|
| Electrical | PA0 and PA1 tied to the servo line with one pullup to +3V3 only (≥ 1 kΩ, ≤ 3 mA) and a 100–220 Ω series resistor in case the servo's (likely push-pull) driver collides with the MCU low; firmware discards its own echo. No 5 V pullup: nothing shows the servo line tolerates 5 V unpowered | 74LVC1G125-class tri-state, direction from a GPIO | Native differential bus, needs a transceiver |
| Function | Servo default is 1 Mbps [REF-SENSOR-071 §7-4], at the ODIO pins' 1 MHz limit: first set the servo to a lower stored rate (115.2k–500k) on a bench rig, then run there | Clean edges at 1 Mbps | Works, but no such fit exists today |
| Harness / mounting | No gateway board change; one resistor in the pigtail | Small pigtail board; needs a pin `J_FLEX` may not have | New servo envelope, new fit run |
| Thermal | Negligible | Negligible | — |
| Weight | < 0.04 oz (1 g) | ~0.07 oz (2 g) ESTIMATE | unknown |
| Statics / canonical shape | Do not apply: signal wiring only | same | reopens packaging |

**OWNER DECISION 2026-12-21 (Reep): A, wired-AND with one 3.3 V pullup.** Reep first chose B, then
re-chose A after `J_FLEX` was found to have no free pin for a direction line (5 signal pins, winch needs 6
with B).

**Recommend A.** It uses free pins and changes no board. The open-drain pins make a single-wire bus
without a direction line. Re-rate the servo below 1 Mbps on the bench and confirm the pullup value
before the harness is built.

**Still unverified.**

- The servo's line output stage and pullup (not in its spec).
- The edge quality on the harness length.
- Whether ISO 7816 mode or plain echo-discard is used in firmware.
- File SLASEX6C as a REF entry.

**Commits us to.**

- An update to the spec §5.1 table and §5.1.1 (UART0 drives the STS3032, single-wire).
- A gateway doc `J_FLEX` note.
- A harness drawing row.
- A bench test item.

## Brief S7-PAWL — How the winch holds, sheds and releases (2026-12-26)

> [!WARNING]
> **ENGINEERING REVIEW REQUIRED — this output is not a substitute for a qualified engineer.** Every
> result, calculation, and recommendation here **must be independently reviewed and accepted by a
> properly qualified individual** before it is applied to any system carrying risk to life or safety.

<!-- -->

> [!CAUTION]
> **This brief informs engineering judgment; it does not replace it.** Applying unreviewed results to
> real hardware carries a risk of equipment damage or property loss.

**OWNER DECISION 2026-12-26: C, one clutch, two springs.** Built the same day: see `docs/CARGO_WINCH_SPECIFICATION.md` §3.2 to §3.8. Three
things changed while drawing it. A turning steel tube replaces the fixed axle, because the servo bore had cut away the axle's port
clamp. Trapped cross pins replace the clips. Two nested pairs of springs replace the two springs, so one broken washer
leaves 67 % of the force, not 50 %. The figures and numbers below are the brief as decided.

**Question.** How shall the cargo winch hold its load with no power, shed a snagged line at 1.80 lbf
(8.0 N, OD-15), and let the line out on command?

**Trigger.** WBS WINCH-PAWL-REDESIGN: as drawn, the pawl never engages the ratchet
(`tools/winch_hardware_sizing.py`). **If nothing is decided,** the winch cannot be printed.

**Bottom line.** Recommend **C: one greased clutch, pressed by two springs, sets the shed load, and the
pawl only locks.** A stuck servo command cannot drive the line out past the pawl, and one broken spring does not drop
the 8 oz load in steady flight unless friction has also fallen by more than 43 %.

**Bound by.** OD-15 (1.80 lbf shed, slung flight to 2.5 g); normally engaged catch that needs power to
pay out (spec R2, R4); shed with no power and no entanglement (R5, owner 2026-12-20); a printed part,
not the servo, takes the overload (R8); containment (R10); root `AGENTS.md`: redundancy where feasible, shims, no adjusting screw (Brief S7-FM5 D).

### What we found

1. **The specified pawl and clutch add up.** Spec §3.8 puts a 0.53 lbf-in (0.060 N·m) clutch between
   the servo and the drum, and says the servo's drag then drops out of the shed load. The clutch's own
   drag does not. A shedding drum must push the pawl out **and** slip the clutch, so the line sheds
   at 3.11 lbf (13.8 N), not 1.80 lbf (8.0 N). Computed: (0.0824 + 0.060) N·m / 10.3 mm.
2. **That is nearly all the spare lift.** The heaviest payload case has 3.24 lbf (14.4 N) of thrust
   above its weight (computed from `auw_ledger.json`).
3. **No solenoid was found that meets the specification** (0.56 lbf (2.5 N) at 0.12 in (3 mm), 0.2 A).
   The nearest small 5 V part found pulls about 0.18 lbf (0.8 N; 80 gf) at 3 mm and draws 1.1 A
   (Adafruit 2776, search excerpt, UNVERIFIED).
4. **Two more overlaps in the committed parts** (measured, mesh boolean): the solenoid saddle cuts the
   ratchet ring by 7.3 mm³, and the coupler pins run 0.04 in (1 mm) past the drum slots.

### Options

![Torque path of each option](figures/brief_s7_pawl_options.png)

- **A — As specified.** Redraw the pawl so it engages, with a 25° face so it can cam out; add the §3.8 clutch.
- **B — Shared.** Same parts as A, with the clutch at 0.44 lbf-in (0.050 N·m) and the pawl at 0.29 lbf-in
  (0.032 N·m). The two add to 1.80 lbf (8.0 N) at the line.
- **C — One flat clutch, two springs.** The servo coupler and the ratchet ring are both keyed to the steel hub sleeve. The
  drum turns on that sleeve and is held by two greased friction faces, pressed by two nested springs that each carry about half the force.
  The pawl locks the ring and never slips.
- **D — No pawl, no solenoid (reopens R2 and R4).** C's clutch alone; the unpowered servo gears must hold the load.
- **E — One toothed clutch.** C's layout, with 24 face teeth (30° ramps) in place of the lining. The drum clicks round at the shed load.

![Option C layout](figures/brief_s7_pawl_layout.png)

### Hazards

> **WARNING:** Keep people clear of a slung load. A shed drops it by design, and a clutch or pawl that slips
> early lets it run down. A clutch that sticks, or line caught in it, lets a snag hold the aircraft and can
> destroy it. Check the shed load with a hanging weight after assembly, after any trim, and before each slung flight.

### Six checks

![Six checks](figures/brief_s7_pawl_checks.png)

Each option is trimmed with a hanging weight, then friction drifts by ±30 % (ASSUMED, the spec §3.4 figure).
Trim friction is 0.25 for printed faces and 0.10 for C and D's greased lining (both ASSUMED). The g values use the 8 oz (227 g) payload.

| Check | A: as specified | B: shared | **C: one clutch, two springs** | D: no pawl | E: toothed clutch |
|---|---|---|---|---|---|
| **Statics:** shed load and band | 3.11 lbf (13.8 N); 2.21–4.54 lbf (9.8–20.2 N). **Fails OD-15** | 1.80 lbf (8.0 N); 1.27–2.54 lbf (5.7–11.3 N) | 1.80 lbf (8.0 N); 1.24–2.38 lbf (5.5–10.6 N) | As C | 1.80 lbf (8.0 N); 1.33–2.52 lbf (5.9–11.2 N) |
| **Statics:** friction change it can take before it slips at 2.5 g / exceeds the spare lift | −73 % / +3 % | −31 % / +47 % | −29 % / +73 % | As C | −36 % / +50 % |
| **Statics:** one part lost, friction 30 % down (a steady load needs 1 g) | Holds 2.6 g on the pawl, 1.8 g on the clutch† | Holds 1.0 g on the pawl, 1.5 g on the clutch†. **A lone pawl that skips once averages 0.3 g, so the load runs out** | **Whole clutch lost: drops the load.** One spring broken: holds 1.2 g (1.8 g at trim friction) | As C | Clutch lost: drops the load |
| **Function:** servo commanded out by mistake, pawl still engaged (R4) | Pawl holds an empty line; an 8 oz load is at its limit | **The clutch overpowers the pawl: the load goes down** | **Locked** | No lock | Locked |
| **Function:** servo gears free-wheel with power off | Holds 2.6 g low on the pawl | Holds only 1.0 g low | **No effect; the pawl holds the ring** | Drops the load | No effect |
| **Function:** drag once slipping, nominal / low (the load weighs 0.50 lbf (2.2 N)) | 1.31 / 0.92 lbf (5.8 / 4.1 N) | 1.09 / 0.76 lbf (4.9 / 3.4 N) | 1.80 / 1.24 lbf (8.0 / 5.5 N) | As C | 0.70 / 0.47 lbf (3.1 / 2.1 N): **can run away** |
| **Function:** low end, held / paying out | 4.4 g / 1.8 g | 2.55 g† / 1.53 g | 2.48 g / 2.48 g | 2.48 g, servo powered | 2.7 g / 2.7 g |
| **Structural integrity** (required 4) | Not drawn | Not computed for its own tooth; the clutch keeps servo stall off it | Servo stalled on a seated pawl: ring tooth FS 7.1, pawl arm FS 6.8 | Load path ends in the servo gears | As C; face teeth wear at each click |
| **Mechanism interactions** | Not drawn; clutch has no space allotted | Drawn, no overlaps, but its pawl spring seat must move 0.07 in (1.8 mm) to reach its setting | Drawn: no overlaps with the pawl seated, half or fully lifted. Hull and cargo items clear by 0.04 in (1 mm) or more | Fewest parts | Drawn; needs spring travel in a 0.08 in (2 mm) space |
| **Weight and balance** (affected parts, ESTIMATE) | 1.66 oz (47 g) | 1.66 oz (47 g) | 1.59 oz (45 g) | 0.77 oz (22 g) | 1.59 oz (45 g) |
| **Canonical shape** | Does not apply: inside the hull | same | same | same | same |

† Only if the unpowered servo resists the clutch torque: UNVERIFIED.

The overlap check leaves out the bearings, keys, wound line, C's retaining clips at both sleeve ends, magnet and sensor, and the link from pawl to
solenoid. **C has only 0.004 in (0.1 mm) for a clip at the coupler end and 0.02 in (0.5 mm) at the ring end, so the parts must be re-spaced along the axle.**

CG: the parts sit within 1.6 in (40 mm) of the aircraft CG, so even D's saving of 0.9 oz (25 g) moves it by less than 0.006 in (0.15 mm).

**How C works.** A snag pulls the drum round against the linings, so the line runs out under a steady drag and then
leaves the drum. If the snag lets go first, the clutch stops the load. To pay out, the servo winds in about 1.5° to
unload the pawl, the solenoid lifts it, and the servo lowers the load. The servo is stronger than the clutch, so at its rated torque it can unload the pawl.

### Recommendation

**C.** You asked for a controlled shed, not a catastrophic one. C's computed drag stays at the shed load while the line runs out. Its pawl is a
true lock, so neither a stuck command nor a free-wheeling servo lets the load down while the pawl is seated.
It holds the same paying out as held (2.48 g at the low end, just under the 2.5 g limit), and it has one setting to trim.
Your shims move to the clutch springs, and the solenoid needs only 0.09 lbf (0.4 N).

**The strongest case against C.** Everything hangs on one clutch. Two springs cover a broken spring, but not a lost retaining clip, a sheared key or a
missing lining: any of those drops the load, and the pawl cannot stop it. The clips therefore need a positive backstop, which is not yet drawn.
A broken spring is silent: the shed load halves to 0.90 lbf (4.0 N), a maneuver above 1.2 to 1.8 g drops the load, and only the weight check before flight reveals it.
With both springs sound and friction down 60 %, C still holds 1.4 g; with one broken it does not hold (0.7 g).

**B is the closest rival.** It keeps some hold if the whole clutch fails, but only in perfectly steady flight. It needs you to relax R4, because the servo can drive
the line out past its pawl. It also depends on the unpowered servo's drag, needs two trims, and its pawl locks solid if its friction rises about 87 %.

### Adversarial review

Fresh-context reviews tried to break each recommendation. Every one returned "stands with changes".

| Finding | Answer |
|---|---|
| 1 (on C, dry): friction alone drops the load if oiled | **Fixed:** lining greased from the start; one-part-lost row and second spring added |
| 1: stalled servo loads the ratchet tooth; sleeve friction left out; roller and toothed clutches missing | **Fixed:** both computed; E added. Roller pawl **open** |
| 1: fit check covered part of the assembly | **Open:** see "Not yet drawn or sized" |
| 1: no hazard callout; CG shift missing | **Fixed** |
| 2 (on E): drag after a click is too low, so the load runs away; spring space and small printed teeth doubtful | **Fixed:** E no longer recommended |
| 2: line can enter the clutch gap | **Open:** shroud not drawn |
| 3 (on C, greased): a lost spring drops the load; a rebalanced B not considered | **Fixed:** B rebalanced, drawn and recommended for review 4; C given a second spring |
| 3: steady drag assumes sliding friction equals static friction; stopping distance and heat not computed | **Open:** listed below |
| 4 (on B): the servo can drive the line out past the engaged pawl, against R4; a lone pawl runs away after one skip; B leans on unmeasured servo drag | **Fixed:** three rows added; recommendation returned to C |
| 4: B's spring seat is drawn for the wrong force; overlap check leaves parts out | **Fixed** in the table; B's seat not redrawn |
| 4: the "friction fit alone" rule in `AGENTS.md` covers printed joints, not clutches | **Fixed:** no longer held against C |
| 5 (on C, two springs): the one-spring hold is conditional; no room drawn for the clips; 2.5 g while paying out overclaimed; a broken spring is silent | **Fixed** in the text and table; clip space, spring split and trim step **open** below |

### Still unverified

- **Clutch parts:** no lining, grease or spring is selected. The two springs together must press with about 10 lbf (45 N) in a 0.08 in (2 mm) space; if no pair fits, the drum gets narrower or the winch wider. Each spring must carry 40 to 60 % of the force, or losing the stronger one drops the load. Only one spring envelope is modeled, and a broken piece jamming the gap is not assessed. US 5,964,334 (search excerpt) gives 0.05–0.14 for wet friction materials; C uses 0.10.
- **Sliding friction** is taken equal to static friction. With one spring broken and friction 30 % down, the load runs away if sliding friction is below about 81 % of static. Stopping distance after a slip, and clutch heat, are not computed.
- **Sticking after months at rest.** If friction doubles, B's pawl locks; C sheds at 3.79 lbf (16.9 N), above the 3.24 lbf (14.4 N) of spare lift.
- **Low end:** B holds 2.55 g and C 2.48 g at −30 % friction, against the 2.5 g limit. Neither has real margin.
- **Trim step and wear:** one 0.004 in (0.1 mm) shim, or that much lining wear, could shift the shed load by about 10 % (ESTIMATE). Creep of a greased clutch under vibration is not tested.
- **Line in the clutch:** the 0.02 in (0.5 mm) line must not reach the lining. A shroud is not yet drawn.
- **Impact:** the pawl dropping onto a turning ring.
- **Solenoid:** pull, current, size and duty cycle. It would draw 1.1 A against 0.2 A in the power budget.
- **Servo drag when unpowered:** not published. A, B and D depend on it; C does not while the pawl is seated.
- **Not yet drawn or sized:** sleeve and washer keys, clips, bearings, a positive stop for the pawl pin, the spool-angle magnet and sensor, and the assembly order. The dog plate and coupler are not sized for servo stall.
- **Print orientation:** the strength values need the ring and pawl printed flat; this must go on the drawings.
- **2.5 g while paying out:** OD-15 does not say whether it applies then. It matters most for A and B.
- **Payload:** OD-15 uses 8 oz (227 g); spec §4.1 still says 14 oz (400 g). At 14 oz, C's low end is 1.4 g.

### What each option commits us to

- **A:** a reversal of OD-15, plus the pawl redraw and a clutch design.
- **B:** a similar rebuild, two bench trims, a servo-drag test, R4 relaxed, and a lower g limit while paying out.
- **C:** new drum, ring, coupler, pawl and starboard pedestal; spec §3.3–§3.8 rewritten; lining, grease and two springs sourced; a longer keyed sleeve (1.08 in (27.5 mm) drawn, 0.98 in (25 mm) specified) with a backstopped clip at each end;
  a bench test of the shed load new, worn, oily, after a rest and with one spring removed; a hanging-weight check before each slung flight.
- **D:** a bench test of the unpowered servo first; R2 and R4 withdrawn; servo powered the whole time a load is slung.
- **E:** as C, plus a spring with travel, a wear test, and a drop test to show the load stops after a click.

Regenerate: `python3 tools/brief_winch_pawl.py --hull --fig` at commit 8a29f9b (PR 352). The tool was removed when the parts it
compared were replaced; `tools/winch_hardware_sizing.py` checks the built design.

## FM4 keeper bar — clearance measured; seats still to add (2026-12-20)

A 1 mm aluminum keeper strap over the spool (Y 353.5–359.5 mm, Z 135–136 mm, about 0.04 in (1 mm)
above the ratchet ring tip at R 15) clears the hull (`tools/winch_packaging_fit.py`, element "keeper
bar", PASS; that tool checks hull clearance only). By geometry it also clears the dog coupler (R 8),
the flanges (R 13), the servo and the solenoid (Z ±6 mm). It clears the R11 cable corridor
(Y 327–352) by 0.06 in (1.5 mm) in Y only, a thin margin for a hand-bent strap.

The pedestal tops are at axle +15 mm, so the bar floats 0.04 in (1 mm) above them. Raise both
pedestal tops to +16 mm, or add 1 mm standoffs, so the bar bolts down at both ends (FMEA FM4). This
is design work, not an owner decision.

**Adversarial review (S7 briefs, two fresh-context rounds, 2026-12-20).** Round 1 flipped the bus
brief (PA0/PA1 are 5 V-tolerant open-drain, so series-resistor half-duplex could not drive high),
doubled the FM5 drift numbers, regraded aircraft loss to WARNING, moved FM5 from C to D (C's tab was
undrawn), and found the keeper bar floating above the pedestals. Round 2 found no flip; it fixed the
1 Mbps default, removed the 5 V pullup option, and added the series resistor. Strongest case against
D: each trim step needs the seat removed, and seat access is not yet designed.
