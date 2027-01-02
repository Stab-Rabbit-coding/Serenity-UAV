# Tandem nacelle hover thrust: OpenFOAM and fan matching

License: CC BY-SA 4.0 — see LICENSES/CC-BY-SA-4.0 (SPDX-License-Identifier: CC-BY-SA-4.0)

**Author:** Steve Griffing, PE(CSE), CISSP-ISSEP, CPP (owner). Drafted by Claude (Anthropic, Claude
Opus 5.6) under the owner's direction, 2026-12-27. **Status:** screening result, booked in the
ledger (owner, 2026-12-27).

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

> [!WARNING]
> **The CFD does not support hover.** It gives a thrust-to-weight ratio of 0.91 to 1.01 with payload,
> against the 1.20 floor. Do not attempt flight until a thrust fix is chosen and a thrust stand has
> measured the tandem nacelle.

**Question.** What fraction of its rated thrust does each fan give when two QF2822-2300KV fans sit in
series in the 64 mm pod? The ledger assumed 0.9 (`tools/auw_ledger.py` TANDEM_FACTOR; WBS
NAC-64-TANDEM-FACTOR).

**Answer.** About **0.66** at the present hover nozzle setting and at most about **0.73** with the
nozzle partly closed. The assumed 0.9 is not reachable at the fans' rated power.

## Results

24 V, full throttle on both fans, sea level. Rated thrust per fan is 5.23 lbf (2,370 gf, 23.2 N)
[REF-EDF-003]. Mass with payload is 15.15 lbm (6,874 g); without, 14.65 lbm (6,647 g).

| Nozzle exit radius | Thrust per nacelle | Factor | Ceiling | Current per fan | T/W, payload | T/W, no payload |
| --- | --- | --- | --- | --- | --- | --- |
| 1.316 in (33.43 mm), open, hover setting | 6.87 lbf (30.6 N) | 0.657 | 0.826 | 38.6 A | 0.91 | 0.94 |
| 1.181 in (30.00 mm) | 7.36 lbf (32.7 N) | 0.704 | 0.809 | 44.7 A | 0.97 | 1.00 |
| 1.063 in (27.00 mm) | 7.62 lbf (33.9 N) | 0.729 | 0.768 | 52.0 A | 1.01 | 1.04 |
| 0.945 in (24.01 mm), closed, cruise setting | 7.61 lbf (33.8 N) | 0.728 | 0.716 | 58.7 A | 1.00 | 1.04 |
| Ledger before 2026-12-27 (assumed) | 9.41 lbf (41.8 N) | 0.900 | — | 57.0 A | 1.24 | 1.28 |

*Ceiling* is the factor if both fans kept the air power they had on the maker's stand, whatever their
blades did. A row may pass its ceiling only by drawing more current than the maker's 57.0 A, as the
closed nozzle does.

**Why.** Both fans push the same air. The second fan adds pressure, not a second stream. With equal
air power, equal jet area and no losses, momentum theory gives at most 2^(2/3) / 2 = 0.794. The pod's
wider nozzle raises that a little. The extra flow also unloads the blades: the fans run fast and draw
only 38.6 A of the 57.0 A they could take. Closing the nozzle loads them again.

**What the floor needs.** T/W 1.20 with payload needs a factor of 0.87. Even the best ceiling, 0.826,
gives 1.14. A better aft fan alone therefore cannot reach the floor at today's mass.

## Method

`tools/nacelle_tandem_thrust_cfd.py` holds the method, inputs and commands.

1. OpenFOAM v1912, `simpleFoam`, k-ω SST, 5° axisymmetric wedge, open still-air far field. Each fan is
   a disc with a uniform pressure jump. This gives each duct's thrust and flow against pressure.
2. The motor resistance and no-load current are fitted to the maker's six full-throttle rows, 11.1 to
   24 V [REF-EDF-003].
3. The fan is calibrated in a CFD model of the maker's own shroud at the 24 V row.
4. The tandem point is where two such fans, one motor each, meet the pod's duct curve.

## Checks

| Check | Result |
| --- | --- |
| Single-fan model against the maker's six voltage rows | thrust within 1.5 %, current within 1.7 A |
| Far-field momentum against disc plus wall pressure thrust | 0.4 % (maker's shroud), 1.6 to 2.6 % (pod) |
| Mesh: wall cell 0.8, 0.566 and 0.4 mm | open 0.661, 0.657, 0.658; best 0.727, 0.729, 0.727 |
| Pressure jump at 0.6 × (Reynolds number effect) | thrust per unit jump moves 0.6 % |
| Last-iteration drift | 0.2 % or less |

| Assumption changed | Open nozzle | Best nozzle |
| --- | --- | --- |
| Base | 0.657 | 0.729 |
| Fan work falls 20 % less, or 20 % more, steeply with flow | 0.686, 0.636 | 0.738, 0.731 |
| Motor speed 5 % lower, or higher, at the same power | 0.676, 0.641 | 0.735, 0.730 |
| 10 % of shaft power never reaches the air | 0.640 | 0.730 |
| 30 % of the first fan's swirl reaches the second | 0.638 | 0.700 |
| Fan efficiency 5 points lower in the pod | 0.645 | 0.711 |

## Levers inside the present duct

Same model at mesh 0.566 mm (wide nozzles at 0.8 mm). Screening values, not designs.

| Change | Nozzle exit radius | Factor | Current per fan |
| --- | --- | --- | --- |
| Stock fans | 1.063 in (27 mm) | 0.73 | 52 A |
| First stator over-turned: counter-swirl at 50 % of the first rotor's swirl | 1.181 in (30 mm) | 0.74 | 49 A mean, 54 A on motor 2 |
| Counter-rotating second rotor, no stator between, throttled to motor 2's 60 A limit | 1.181 in (30 mm) | 0.72 | 49 A mean, 60 A on motor 2 |
| Custom rotors, relative exit angle about 39° (stock model 46°), 57 A | 1.316 in (33.4 mm) | 0.83 | 57 A |
| Custom rotors at the motor's 60 A, 10 s limit [REF-EDF-003] | 1.316 in (33.4 mm) | 0.85 | 60 A |
| Nozzle opened past the present stop, stock fans | 1.417 to 1.496 in (36 to 38 mm) | 0.64 to 0.65 | 37 to 39 A |

Thrust goes as power to the 2/3, so a factor of 0.90 needs about 14 % more shaft power than the QX motor's
57 A row. Options and choice: `docs/THEME_N_DECISION_BRIEFS.md` Brief H3.

## Limits

- **Vane loss is not in these figures (found 2027-01-02).** With the square-edged vanes as drawn, screening
  gives a factor near 0.51, not 0.66. Part may be counted twice, because the maker's fan has its own stators. See
  `docs/plans/2027-01-02-001-feat-nacelle-thrust-optimization-plan.md`; the stand test decides.
- No blades are resolved. The off-design fan curve comes from one calibration point and an assumed
  constant blade exit angle.
- The calibration needs a fan pressure efficiency of 0.97, which is implausibly high. The maker's
  thrust table may be optimistic; if so, the real thrust of either layout is lower still.
- The maker's shroud is modeled from its outline drawing. The flow is incompressible.
- 24 V at full throttle is optimistic for a loaded 6S pack (22.2 V nominal), so thrust in flight is
  lower than in the table. The ledger uses the same 24 V basis.
- No published measurement of a tandem ducted fan was found to compare against (requires
  verification).

## What this leads to

- **Ledger:** it carries 0.66, the open hover setting (owner, 2026-12-27: the ledger states what is
  generated). T/W is below 1.0, so the operators manual says the aircraft cannot hover.
- **Owner decision:** study thrust fixes first; the bench test follows.
- **Bench test:** two fans in one printed pod duct on a thrust stand, one voltage, nozzle exit radius
  1.32, 1.18 and 1.06 in (33.4, 30.0 and 27.0 mm), plus one fan alone in the maker's shroud. Record
  thrust, current, voltage and speed for each motor. The single fan checks the maker's table.
- **Nozzle:** the hover setting should move from fully open to an exit radius near 1.06 in (27 mm).
  That gains 11 % of thrust at no mass, if the bench agrees.
