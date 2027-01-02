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
| Panel removal | 24 deg tilt | 24 deg tilt, same fastener places (2027-01-02: 30 deg past the real hull walls, tipping while lowering, panel flush with the canonical belly, `tools/belly_panel_way_out.py`) |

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

## Brief H6 — Where the antennas go (2026-12-28, revised 14:00Z)

> [!WARNING]
> **ENGINEERING REVIEW REQUIRED.** This brief is not a substitute for a qualified engineer. A qualified person shall review every result before it is applied to a system that carries risk to life or safety.

**Status: DRAFT — UNDER REVIEW.** The fresh-context adversarial review has not run. This text replaces the earlier H6 drafts, which had errors listed at the end.

**Question (BAYA-FWD-11).** Where do the 915 MHz, 2.4 GHz, 5 GHz and 49 MHz antennas go without changing the look of the ship? Until this is settled the coax leads cannot be cut.

**Bottom line.** Fit two arrays, each beside its own radio. The forward array (port head spine and the two port nose probes) goes to Shepherd. The aft array (skid crossbar and the two belly pipes) goes to River. The SiK radio moves to the port skid. The second array adds under 1 oz (28 g). The tail ESC is a credible noise source: 49 MHz is most at risk, then 915 MHz.

**Owner direction (2026-12-28 13:51Z):** both arrays, as long as weight allows; forward to Shepherd, aft to River; evaluate the ESC as the likeliest radiator. This replaces the 13:41Z choice of the head spines for SiK, because Shepherd now uses them.

**Already decided by the owner (2026-12-28).** No dorsal fin. The aft skids, the crossbars and the exposed belly piping are the preferred homes, for their view of the ground; the head spines (level, pointing aft) were the earlier choice. The starboard nose probe and dish belong to the pitot tube. The 49 MHz wire runs along the skin below the wings, for its view of the ground (14:22Z; this replaces the 14:00Z route above the wings). The ground side turns to match. The 2.4 and 5 GHz spots shall not break canon. Earlier rule: no antenna on either roof hatch.

![All antenna stations on the hull](figures/brief_h6_overview.png)

### The plan

| No. | Radio | Band | Station (hull frame) | Size | Change to the eye |
|---|---|---|---|---|---|
| 1 | Shepherd | 915 MHz mLRS | Fifth head spine, port | 1.6 in (41 mm) | Spine 0.7 in (18 mm) longer |
| 2 | Shepherd | 2.4 GHz | Lower port nose probe | 1.2 in (31 mm) | None |
| 3 | Shepherd | 5 GHz | Fork-shaped port nose probe | 0.73 in (18.6 mm), needs tuning | None |
| 4 | Commo | 915 MHz SiK | Inside the port skid, Y 21.5–26.8 in (545–680 mm) | 5.5 in (140 mm), half wave | None |
| 5 | River | 915 MHz mLRS | Bore along the crossbar, Y 24.4 in (621 mm) | 3.9 in (100 mm), shortened half wave | None |
| 6 | River | 2.4 GHz | Port belly pipe, Y 21.6–24.0 in (549–609 mm) | 2.4 in (61 mm), half wave | Pipe becomes antenna |
| 7 | River | 5 GHz | Starboard belly pipe | 1.1 in (27 mm), half wave | Pipe becomes antenna |
| 8 | Commo | 49 MHz | Both flanks below the wings, Y 5.1–19.1 in (130–485 mm), Z 4.3–7.3 in (108–186 mm) | 17.4 in (442 mm) each along the skin | A thin wire line |

**Why this order.** Each TACCO has three coax leads, so it gets one antenna a band. The two mLRS antennas are 21 in (530 mm) apart and at right angles, so one always sees what the other misses. SiK cannot share the head with Shepherd: two spines are 3.4 in (85 mm) apart and parallel, which would put about +24 dBm into Shepherd's receiver. In the port skid it is square to River's crossbar.

**Weight (ESTIMATE).** RG-316 coax at 10 lb per 1,000 ft (14.9 g/m) ([Belden 84316](https://www.belden.com/products/cable/coax-triax-cable/50-ohm-coax-cable/84316)); lengths scaled off the hull; 0.035 oz (1 g) per connector ASSUMED.

| Array | Coax | Coax weight | With connectors and wire |
|---|---|---|---|
| Forward, Shepherd | 1.2 ft (0.36 m) | 0.2 oz (5 g) | 0.4 oz (10 g) |
| Aft, River | 3.0 ft (0.91 m) | 0.5 oz (14 g) | 0.6 oz (18 g) |
| SiK | 1.1 ft (0.33 m) | 0.2 oz (5 g) | 0.2 oz (7 g) |

The total is about 1.2 oz (35 g), 0.5% of the 15.04 lbm (6,821 g) hover weight. Aft antennas move the CG about 0.03 in (0.7 mm) aft, the direction that adds hover margin; rerun `hover_trim_rcs.py` once the parts are chosen. Weight is therefore no reason to drop an array. It does add to an aircraft whose ledger thrust-to-weight is already 0.92 against a floor of 1.2, a separate open problem.

### The skin: evidence points both ways

- **For an insulator:** the SUNLU PA12-CF data sheet gives 1.05 × 10¹² ohm-cm (IEC 60093) [REF-MAT-019]. Onyx, a similar printed chopped-carbon nylon, shields under 10 dB at 0.08 in (2 mm) from 30 MHz to 3 GHz ([PMC10748082](https://pmc.ncbi.nlm.nih.gov/articles/PMC10748082/)).
- **For a shield:** `docs/SLS_EMI_AND_WINGS_NOTE.md` §1 cites about 50 dB at 1 GHz for a molded carbon-fiber nylon 6,6. A milled-fiber nylon starts to conduct sharply at about 7% fiber by volume ([Korea University](https://pure.korea.ac.kr/en/publications/electrical-properties-and-electromagnetic-shielding-effectiveness/)); 20% by weight is about 12% by volume (computed).
- **So** the coupon test decides. If the skin shields, stations 2 to 5 need carbon-free plastic, and the crossbar and skid are structural. The belly pipes and the exposed part of the spine do not depend on it.

Solid carbon rods and plates conduct. The skid rod bore ends at Y 21.2 in (538.7 mm), so the port antenna starts just aft of it.

### Stern: skid, crossbar and belly pipes

![Stern belly antennas](figures/brief_h6_stern.png)

- **Skid (SiK).** It is hollow from the ring to the tip, about 0.55 × 0.6 in (14 × 15 mm) inside at Y 23.2 in (590 mm). It holds two quarter waves end to end, so the antenna needs no separate counterpoise. The feed is at the middle, next to the crossbar.
- **Crossbar (River).** It runs athwartships, so it radiates ahead and astern, exactly where the head spine is weak. It also sits near the middle of the skid antenna and square to it, the arrangement in which two dipoles couple least.
- **Pipes.** The two straight pipes are 0.17 in (4.3 mm) across and stand 0.1–0.2 in (3–6 mm) off the belly.

> [!CAUTION]
> The skids and crossbar are the tail-strike structure (owner decision 2026-10-31, PA12-CF elastic U-frame) [`docs/SKID_FAILURE_MODE_STUDY.md` §9–10]. A rolled strike on one skid is already predicted to break that skid, and it can take the SiK and River 915 MHz antennas with it. Shepherd's link in the head survives.

**Crossbar: bore it, do not groove it.** The bar is solid, 0.54 × 0.38 in (13.6 × 9.6 mm) [MESH]. A 0.08 in (2 mm) bore printed along its center takes away about 0.1% of its bending stiffness (0.8 of 1,000 mm⁴) and leaves the outside unchanged. A groove would cut the most stressed fibers.

- *Two-skid strike:* the pads at X ±1.6 in (±40 mm) pass the load to the hull at the ends of the bar, so the middle of the bar is lightly loaded. The 549 lbf·in (62 N·m) quoted at 13:35Z belongs to a central strut that was not chosen.
- *Rolled strike:* the study estimates 629 lbf·in (71 N·m) of torsion, with an ASSUMED lever arm. On this solid bar that is about 36,000 psi (250 MPa) of shear, computed as T / (0.227·a·b²). The material's tensile strength is 84 MPa, so the bar would break with or without an antenna. This adds the crossbar to the parts lost in that case. Tracked as LG-34 (`airframe/landing-gear/WBS.md`).
- *Skid cavity:* the planned wall growth, up to 2.9 times near Y 24.4 in (620 mm), narrows the cavity from about 0.55 in (14 mm) to about 0.2 in (5 mm). The wire still fits; the coax and feed need checking.
- *Pad bolts:* the steel M3 pad bolts sit within about 0.2 in (5 mm) of the skid antenna's feed and will shift its tuning.

### Tail fan motor

The tail motor is at Y 21.8–24.1 in (553–611 mm), Z 6.5 in (165 mm), right above these antennas.

| Antenna | Distance to the motor body |
|---|---|
| Crossbar | 2.2 in (56 mm) |
| Belly pipes | 2.3 in (58 mm) |
| Port skid | 2.5 in (64 mm) |
| Head spines | 17 in (440 mm) |
| Nose probes | 20 in (520 mm) |

- The motor's magnetic field turns at most at 57,960 rpm, about 1 kHz times its pole pairs. That is far below 49 MHz and does not bend or detune a 915 MHz signal.
- The likelier threat is broadband switching noise from the speed controller, next section.
- The motor's metal body will shift the tuning of antennas this close. Tune them with the motor fitted.
- So the 49 MHz wire stops at Y 19.1 in (485 mm), ahead of the tail fan.

### The tail ESC as a noise source

**What the existing hardening covers.** The Open-Secure-ESC Faraday tier is a shielding can over the gate drive and switching node, plus isolated communications. It was sized to keep a 500 W/m² field *out* (`builds/6s/50A/CAN_485_faraday/README.md`, "EMI Hardening"). No emission limit or measurement was found. The three motor leads leave the can and carry the switching edges aft, from the ESC at Y 12.1–13.4 in (308–341 mm) to the motor at Y 21.8 in (553 mm), over 8 in (212 mm) of unshielded run that ends above the stern antennas. The off-board cages, ferrites and bond straps were given up on 2026-12-27.

**Estimate.** A 25.2 V square wave with straight edges, 24 kHz switching and 20–50 ns edges (both ASSUMED; the firmware sets them). Harmonic level on the lead = 2·V·f_pwm / (π²·f²·t_edge), summed over the receiver bandwidth:

| Band | Bandwidth | Noise on the motor lead | Receiver's own noise (6 dB noise figure ASSUMED) | Lead is louder by |
|---|---|---|---|---|
| 49 MHz | 10 kHz | −50 to −42 dBm | −128 dBm | 78–86 dB |
| 915 MHz | 500 kHz | −87 to −80 dBm | −111 dBm | 24–31 dB |
| 2.4 GHz | 2 MHz | −98 to −91 dBm | −105 dBm | 7–14 dB |
| 5.5 GHz | 20 MHz | −103 to −95 dBm | −95 dBm | 0 dB or less |

The last column is the isolation needed between lead and antenna for the noise to disappear. It is not the noise the radio will see: that isolation is unknown. Ringing at the switching node, and the four nacelle ESCs, are not included and make it worse.

**Reading it**

- **49 MHz is the link at risk**, wherever its wire runs, because all five ESCs and their leads are aboard and its band is where switching noise is strongest.
- **915 MHz near the stern** is at moderate risk. Shepherd's spine is 17 in (440 mm) from the motor, which is the best argument for two arrays.
- **2.4 and 5 GHz** are at low risk.

**On-board controls first, no added weight**

1. **Slow the edges.** The gate driver's drive current is set over SPI, 50–1,000 mA. Going from 20 to 50 ns cuts this noise by 8 dB. The ESC notes now advise setting it as *fast* as the voltage overshoot allows (`kicad/README.md`, "Commutation loop inductance"), which works against the radios. The tail ESC needs its own setting, checked for the extra switching heat.
2. **Keep the three motor leads short and tightly twisted together.**
3. **Keep the shielding can fitted and grounded on the tail ESC.** Its nacelle-derived board (OSESC-NAC) shall be checked for one.
4. If the bench test still fails, a clip-on ferrite over the three leads is the next step. That reopens the 2026-12-27 decision and adds weight.

**Test:** log the noise floor with the tail fan off, idling and at full throttle, at two gate-drive settings, before the parts are printed. This belongs with OSESC-TAIL-1, which already calls for a lead EMI check.

### Nose

![Nose probes](figures/brief_h6_nose.png)

The nose probes keep Shepherd's 2.4 and 5 GHz links well away from the tail motor and safe in a tail strike. The upright bar of the fork covers dead ahead.

### Shepherd's 915 MHz spine and the SiK power limit

![Spine lengths](figures/brief_h6_spines.png)

The SiK modem can transmit up to 30 dBm (RFD900ux data sheet, 1 dB steps). The mLRS receiver chip is rated for at most 0 dBm at its input (`stm32wle5jc.pdf` Table 26).

> [!CAUTION]
> From the port skid, SiK at full power would put about +8 dBm into Shepherd's spine 21 in (530 mm) away (free space, aligned), and an unknown amount into River's crossbar, which it nearly touches. The right-angle layout cuts that but no figure exists. Cap the SiK power, or add a limiter, and measure the coupling before both radios are powered.

### 49 MHz

![49 MHz wire route](figures/brief_h6_wire_route.png)

**Route (owner, 2026-12-28 14:22Z).** Along both flanks below the wings: down over the front of the gear box, along its flat side at Z 4.3 in (108 mm), up onto the hood over the aft leg at Z 5.4 in (137 mm), and across the hull joint at Y 17.1 in (435 mm). The aft leg swings no higher than about Z 5.4 in (136 mm) there, and the hood stands between it and the wire. The picture shows the published hull, whose aft gear opening has not been recut for the moved leg.

| Share of the port wire with a clear line to a ground station below by | 5° | 10° | 20° | 30° | 45° |
|---|---|---|---|---|---|
| Below the wings (chosen) | 37% | 41% | 47% | 48% | 53% |
| Above the wings, below the pods | 29% | 27% | 30% | 33% | 35% |
| Above the pods | 34% | 22% | 12% | 12% | 11% |

The table averages all headings in hover, with gear, wings and nacelles in place. Sight lines matter less at 49 MHz than at the higher bands, because the wave is 20 ft (6.1 m) long and bends round the hull. The two wires sit about 5.7 in (146 mm) apart on average.

**Power feeds.** The wire passes 1.5 in (39 mm) from the wing spar axis, which carries the nacelle feeds; above the wings it was 0.9 in (22 mm). It crosses at a right angle, the best case for pickup.

**Foil on the feeds (owner accepts a wrap that stays off the spar's bond and clamp, 14:22Z).** The four feeds are wrapped before they go into the spar, and the foil stays inside it. The hull end of the spar is all clamp, socket and bond, so nothing goes on its outside.

1. Bundle the four feeds; keep the signal leads outside the foil.
2. Wrap with polyimide tape, thin copper foil with a lengthwise overlapped seam, then polyimide tape. The outer tape shall keep the foil off the carbon tube. Copper, not aluminum: aluminum corrodes against carbon fiber.
3. Run the foil from the power module into the spar and stop it at the wing root, because the feeds twist outboard of there as the nacelle tilts.
4. Ground it at the power module end only.

The current at 49 MHz stays in the outer 0.0004 in (9 µm) of copper, so 1 oz (35 µm) foil is thick enough. Parts: `TAPE-CU-1125` and `TAPE-PI-05` in the BOM; steps: build guide 2A-5a. ESTIMATE: 0.2 oz (6 g) for both sides with tape and ground leads. The wrap grips the feeds as far as the wing root, so their free twist length in the spar falls from 4.97 in to 3.14 in (126 to 80 mm) and the strand strain rises from 0.25% to 0.39% per tilt stroke (`tools/nacelle64_wire_twist.py --length 79.7`). That is still under the 0.44% the wire cycle test is planned at (NAC-64-WIRE-QUAL). The gain is not known. The foil does not stop noise that travels along the feeds and leaves by the motor leads, so the noise test shall run with and without it. This reopens the 2026-12-27 choice to drop shielding off the boards, for this one item.

**Limits.** The wire is about 1/14 of a wavelength, so it is a weak antenna. The belly pipes are no substitute: a 4.9 in (125 mm) run is about 10 dB weaker again. 47 CFR §15.203 prohibits a standard antenna connector on this link [REF-FCC-003].

### Which way each antenna can see

![Coverage by heading](figures/brief_h6_coverage.png)

Share of headings within 10 dB of best, level flight, landing gear, wings and nacelles included, shadow counted as total loss (`tools/brief_h6_coverage.py`):

| Ground station below the ship by | 5° | 10° | 20° | 30° | 45° |
|---|---|---|---|---|---|
| **915 MHz mLRS, Shepherd spine + River crossbar** | 83% | 88% | 97% | 100% | 100% |
| Shepherd's spine alone | 40% | 36% | 28% | 38% | 35% |
| River's crossbar alone | 69% | 75% | 94% | 100% | 100% |
| **915 MHz SiK, port skid** | 74% | 78% | 89% | 97% | 100% |
| 915 MHz, both spines (earlier plan) | 69% | 62% | 47% | 65% | 50% |
| **2.4 GHz, nose probe + pipe** | 81% | 86% | 100% | 100% | 100% |
| **5 GHz, nose fork + pipe** | 92% | 96% | 100% | 100% | 100% |
| Belly patch | 0% | 0% | 94% | 92% | 100% |

**The aft array alone**, at three look-down angles:

![Aft antennas alone](figures/brief_h6_aft_coverage.png)

With the nacelles upright for hover the aft figures at 10° drop slightly: crossbar 72%, pipes 76%, port skid 75%.

The two mLRS links together beat two spines at every angle, and SiK fills most of what they miss: all three together reach 97% at 5° and 100% from 10° down. There is some shadow: the hull ring and gear legs block narrow sectors forward at shallow angles. Moving River's 2.4 GHz to the thin bar at Y 19.5 in (496 mm) would raise 2.4 GHz to 92% at 10°.

### Range

Margins use a 10 dB allowance for a poor heading. Free space only, no ground reflection. Ship antennas are taken as ideal dipoles (2.15 dBi, ASSUMED).

| Link | 0.1 nmi (0.19 km) | 0.25 nmi (0.46 km) | 0.5 nmi (0.93 km) | 1 nmi (1.9 km) | 2 nmi (3.7 km) |
|---|---|---|---|---|---|
| 915 MHz, long antenna (reference) | 53 dB | 45 dB | 39 dB | 33 dB | 27 dB |
| Shepherd's short spine (10 dB for shortening, ASSUMED) | 43 dB | 35 dB | 29 dB | 23 dB | 17 dB |
| 915 MHz, crossbar (3 dB for shortening, ASSUMED) | 50 dB | 42 dB | 36 dB | 30 dB | 24 dB |
| 2.4 GHz ZigBee | 7 dB | −1 dB | −7 dB | −13 dB | −19 dB |
| 5 GHz Wi-Fi, 6 Mbit/s | 9 dB | 1 dB | −5 dB | −11 dB | −17 dB |

So 2.4 and 5 GHz fill the gaps only within about 0.25 nmi (0.46 km) on a poor heading. On a good heading add 10 dB, which reaches about 0.7 nmi (1.3 km). Beyond that, 915 MHz is alone, and the two mLRS links and SiK cover nearly every heading. Motor noise is not in these figures and comes straight off the margin.

Inputs: mLRS 20 dBm ASSUMED (the chip allows up to 22 dBm, `stm32wle5jc.pdf`) and −112 dBm at 19 Hz ([mLRS repository](https://github.com/olliw42/mLRS)); ZigBee 15 dBm and −85 dBm, Wi-Fi 16 dBm and −82 dBm (Murata `TYPE2EL.pdf` §12, guaranteed limits, so typical units do better; the Wi-Fi module is not finally chosen); ground antennas from the BOM: 9 dBi Yagi less 3.5 dB splitter, 3 dBi, 14 dBi panel; 3 dB for the 45° ground mounting.

### Ground side

![Ground side](figures/brief_h6_ground.png)

- **915 MHz:** roll the Yagi already in the BOM (`SKIPPER-ANT-915-YAGI`) 90° so its rods lie level. Nothing to buy.
- **49 MHz:** a level wire dipole about 9.4 ft (2.9 m) long replaces the upright whip (`SKIPPER-ANT-49MHZ`). That BOM row also cites an FCC Part 95 limit, which `AGENTS.md` says does not apply; it needs correcting.
- **2.4 and 5 GHz:** mount at 45°, because the fork is upright and the rest are level. This costs 3 dB ([20·log cos 45°](https://interferencetechnology.com/antenna-polarization-measurements/)) and avoids a full mismatch.
- A single discone does not suit: it is [vertically polarized and good for about 10:1 in frequency](https://en.wikipedia.org/wiki/Discone_antenna); 49 to 915 MHz is 18:1.

### Checks

| Check | Two arrays (chosen) | Aft array only |
|---|---|---|
| Electrical | mLRS 23 dB forward and 30 dB aft at 1 nmi (1.9 km), before motor noise | 30 dB aft, before motor noise |
| Function | 88% of headings at 10° on mLRS; either link can fail | 75%; one failure ends mLRS |
| Structural | Center bore costs the crossbar about 0.1% of stiffness | Same |
| Interactions | Only River and SiK sit near the tail motor and the tail-strike zone | Everything sits there |
| Weight and balance | About 1.2 oz (35 g) in all | About 0.9 oz (25 g) in all |
| Harness and mounting | Each lead stays on its radio's end of the ship | Same |
| Thermal | Slower ESC edges add switching heat, not computed | Same |
| Canonical shape | One spine 0.7 in (18 mm) longer | No visible change |

### Recommendation

Fit both arrays. The forward one costs about 0.4 oz (10 g) and is the only 915 MHz control link away from the tail motor, its ESC leads and a tail strike.

**Strongest case against.** Shepherd's spine is the weakest antenna in the plan, short and shadowed to starboard, and it covers only 36% of headings alone at 10°. If noise blanks River's link, control over the other 64% rests on SiK, which sits just as close to the motor.

### Still unverified

- Noise floor beside the running tail motor and ESC leads; ESC switching rate and edge time.
- Radio loss through the printed PA12-CF; tuning of every antenna inside plastic and next to metal.
- Crossbar in a rolled strike (I_roll not in the ledger); coax loss from the head to the stern.
- Coupling between the SiK skid antenna and River's crossbar; SiK power cap.
- The rear cone in the figures is the published mesh, without the tail nozzle or the RCS ports (TEDF-09, S47).
  By station, the planned ventral jet (Y 635–649 mm, canted aft) starts behind the crossbar antenna (Y 621) and
  the belly pipes (Y 549–609). Check the aft array again on the new rear cone.
- Every antenna part (none is selected or ordered); 49 MHz range and its pickup from the feeds in the wing spar, with and without the foil.
- Commo's own station, which sets the SiK and 49 MHz lead lengths.
- Fresh-context adversarial review.

### Corrected from the earlier drafts

- The spine row was placed at Y 11.6–12.4 in (295–315 mm). That is a different row. The head spines are at Y 3.0–5.4 in (77–137 mm), where the owner said.
- The hatch over the spines is the Bay A hatch, not the pack hatch.
- The "stern blades" are hollow skid tips.
- The 2.4 GHz margin was given as 9 dB at 0.5 nmi, from an assumed sensitivity. With the module's datasheet it is −7 dB.

### Changelog

- 2026-12-28 14:00Z: two arrays (owner); SiK to the port skid; weight, ESC noise estimate; skin evidence corrected, since the data sheet alone was too hopeful.
- 2026-12-28 13:45Z: crossbar checked: bore instead of groove; wrong 62 N·m load withdrawn.
- 2026-12-28 13:41Z: owner chose the head spines for the SiK antenna.
- 2026-12-28 13:35Z: 915 MHz moved to the port skid and crossbar, 2.4 and 5 GHz to the belly pipes (owner direction); motor distances, SiK coupling and the skin data sheet value added; starboard nose dish released to the pitot.
- 2026-12-28 13:20Z: rewritten with new measurements, renders and coverage; earlier drafts withdrawn.
- 2026-12-28: first drafts.

Regenerate (hull tarballs unpacked): `blender -b -noaudio -P tools/brief_h6_render.py -- OUT`,
`blender -b -noaudio -P tools/brief_h6_coverage.py -- OUT`, then `python3 tools/brief_h6_antenna_fig.py OUT`.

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

---

## Brief H7: aft landing gear station (TILT-GEAR, LG-H7)

> [!WARNING]
> **ENGINEERING REVIEW REQUIRED.** A qualified engineer shall review and accept every result here before
> it is used on a system that carries risk to life or safety. No fresh-context review has been run.

> [!CAUTION]
> **Corrected 2026-12-28: the strength figures below are too high.** They used loads that were too light. At
> 15.55 lbm and a 4 ft drop the factors of safety are: aft bolts 3.2, aft tab seat 3.1, fore bolts 2.8, fore
> collar and plate 3.0, fore hull corner 2.2, against 4.0. Do not print the fore backing plates: they foul
> the gear struts. The gear is on hold until Theme G (owner); see WBS LG-THEME-G.

**Decided (owner, 2026-12-28 14:05Z): move the aft gear aft. The 40-tooth tilt wheel stays.** The wheel
overlapped the drawn gear by 0.031 in³ (503 mm³). The owner requires room for maintenance and access.

**As drawn:** 0.65 in (16.5 mm) aft, hip Y 16.62 in (422.16 mm).

![Tip-over before and after](figures/brief_h7_tip_over.png)

| Static tip angle, worst loaded case | Before | Moved |
|---|---|---|
| Over the nose | 38.0° | 38.0° |
| Over the tail | 30.8° | 35.0° |
| Skid tips touch (nose-up) | 25.8° | 27.4° |
| Over either side | 36.6° | 36.2° |
| Nozzle touches in roll, nacelles upright | 12.3° | 12.3° |

Source: `tools/gear_tip_over.py`; the nozzle figure is measured on the meshes.

**Joint.** The aft bay bolts now fall past the end of the forward hull (Y 434.7). Each side of the
forward hull gets a tab, 0.43 in (11 mm) thick and in one piece with it, that reaches Y 447 into a notch
in the middle hull. It replaces the separate aft backing plate.

![Joint](figures/brief_h7_joint.png)

| Check | Result |
|---|---|
| Statics | 610 N (137 lbf) per leg; bolt bearing FOS 4.68 against 4.0 |
| Structure (voxel model, 1.6 mm) | Tab 2,470 psi (17.0 MPa) FOS 4.7; bolt seat FOS 4.6; hull wall FOS 5.1. Peaks at bolt edges reach 27–39 MPa. Without the splice collar: about 3.1 |
| Interference | None: wheel with a 0.12 in (3 mm) running gap, bracket, swept leg, middle hull, collar, wing, driver paths |
| Weight and balance | About 0.35 oz (10 g) more, ESTIMATE. The move takes the hover balance 0.02 in (0.5 mm) aft, and then `tools/hover_trim_rcs.py` FAILS: the tail fan cannot hold trim at the end of hover (19.8 V). The stronger fore mounts below bring it back, and the 0.14 oz (4 g) tail trim weight goes: balance 0.058 in (1.5 mm) aft of the pivot, tail fan at 90% at the end of hover, PASS (91% before the move). The gear move and the fore mount fix depend on each other for balance |
| Canonical shape | A fairing carries the bay over the joint crease; the middle hull shoulder loses 0.16 in³ (2.56 cm³) of wall |

**Strongest case against.** The gear load now crosses a hull joint, and the margin leans on the splice
collar being fitted. The model does not cover pull between print layers.

**Finding.** The old aft mount (8 mm collar) reads FOS 1.5 in the same model. That model leaves out the
backing plate, the gear box skin and the bay's stiffness, so it is a warning, not a failure. The fore
mounts still use that design, so they were checked with the gear box and backing plate included
(`tools/fore_gear_mount_fe.py`): FOS 3.0 against 4.0. A collar and plate 0.2 in (5 mm) wider all round,
with the plate 0.2 in (5 mm) thick, give 4.4 or better there and 3.8 in the hull at a sharp corner of
the old opening (LG-H7).

**Unverified.** The rear cone shown is the published mesh, without the tail nozzle or RCS ports (TEDF-09,
S47); their weight is in the ledger. Re-check skid-first contact on the new cone. Layer strength; the collar fit; the fore mount fix; dynamic touchdown; the hull recut
(S48).
