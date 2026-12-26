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
