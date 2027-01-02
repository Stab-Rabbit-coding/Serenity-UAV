# Nacelle thrust optimization — results

License: CC BY-SA 4.0 — see LICENSES/CC-BY-SA-4.0 (SPDX-License-Identifier: CC-BY-SA-4.0)

**Author:** Steve Griffing, PE(CSE), CISSP-ISSEP, CPP (owner). Drafted by Claude (Anthropic, Claude Opus 5.6) under the
owner's direction, 2027-01-02. **Status:** flow screening; nothing has been bench tested. Work item: NAC-64-THRUST-OPT.
Plan: `docs/plans/2027-01-02-001-feat-nacelle-thrust-optimization-plan.md`.

> [!WARNING]
> **ENGINEERING REVIEW REQUIRED — this output is not a substitute for a
> qualified engineer.** Every result, calculation, and recommendation produced
> with this skill **must be independently reviewed and accepted by a properly
> qualified individual** — a licensed Professional Engineer or an equivalently
> qualified authority for the jurisdiction and discipline — **before it is
> applied to any system carrying risk to life or safety.**

<!-- -->

> [!CAUTION]
> **This skill informs engineering judgment; it does not replace it.** Applying
> unreviewed results to real equipment or hardware — even where no life-safety
> risk exists — carries a risk of equipment damage or property loss. It is
> reference material provided AS-IS (see LICENSE §5), is not an engineering
> service, and does not constitute a sealed, certified, or reviewed work
> product for any specific project.

## Result

Score (owner, 2027-01-02): **f = nacelle thrust ÷ (2 × 83.60 ozf)**. Weight is separate. The nozzle servo is a free trim, so
every design is scored at its own best exit radius.

**Best design: five long airfoil vanes in both stators, with everything else as built.** No front vane row, no
counter-rotating pair, no tail cone. Mass change: none (0.00 oz per stage-1 stator and cartridge, within 0.04 oz).

![Scores and stator shapes](figures/nacelle_thrust_opt.png)

| Design | f, 57 A limit | f, 44 A sustained | Nozzle exit radius, 57 A / 44 A |
| --- | --- | --- | --- |
| Today, 11 square vanes, nozzle fully open | 0.52 | 0.41 | 1.32 / 1.32 in |
| Today, nozzle trimmed | 0.60 (0.53) | 0.46 (0.41) | 1.06 / 1.06 in |
| **Chosen: 5 airfoil vanes, nozzle trimmed** | **0.72 (0.64)** | **0.60 (0.50)** | **1.11 in (28 mm) / 1.32 in (33 mm)** |
| Chosen, nozzle left fully open | 0.69 | 0.60 | 1.32 / 1.32 in |

In parentheses: fan efficiency 0.80, not the 0.97 that the maker's table implies. Values are the mean of two stand-in rotors,
which differ by about 0.01; the two fully open rows use rotor A only.

- Thrust per nacelle at the 57 A limit: 7.57 lbf (33.7 N) against 6.21 lbf (27.6 N) today. Motors draw 54 and 55 A.
- **It still does not hover with payload.** Thrust equals weight (15.6 lbm, 7.08 kg) at f = 0.746; T/W 1.20 needs 0.90.
- 44 A is the project's ESTIMATE of what the ESC holds (`docs/ESC_RATING_OD3_BRIEF.md`). The maker limits the motor to
  60 A for 10 s [REF-EDF-003]. No sustained motor rating was found, so 57 A is a short-time figure.

## The part

`airframe/openscad/nacelles/edf_stator5_64mm.scad`, a stand-test part. Same motor plate, tube, keys and lead slot as
`edf_motor_mount_64mm.scad`. The flight pods are unchanged.

| Feature | Today | Chosen |
| --- | --- | --- |
| Vanes | 11, square ends | 5, elliptic nose, thickest at 35 % of chord |
| Thickness; tail | 0.079 in (2.0 mm); square | 0.079 in; 0.031 in (0.8 mm), two printed lines |
| Axial chord | 0.71 in (18 mm) | 1.42 in (36 mm) |
| Inlet angle at r 0.904 in (22.95 mm) | 12° | 16°, steeper at the hub |
| Exit angle | axial | 4° past axial, so the air itself leaves within 1° of axial |
| Lead vane | 0.24 in (6 mm), square ends | 0.24 in, 1.57 in (40 mm) chord, rounded and tapered |
| Root | 11 joints, 0.12 in (3 mm) tall | 5 joints on a 0.47 in (12 mm) collar |
| Loss, one row, walls removed | 0.32 | 0.037, plus 0.020 for the lead vane |
| Mass, stage 1 stator / stage 2 cartridge | 0.36 / 1.44 oz | 0.36 / 1.44 oz (10.1 / 40.7 g) |

Checked on the rendered solids: watertight, one piece, both hands render, 0.015 in (0.4 mm) clear of the motor can, rotor 2 zone
clear, lead slot opening in the same place as today's part.

## What the loops found

More than 100 flow runs; the vane rows, tubes and rotor points used are in `docs/figures/nacelle_thrust_opt.json`.

**A. Vanes.** Fewer and longer wins. Five vanes of 0.71 in chord lose little but leave 9° of swirl; at 1.42 in they take it out.
Four vanes scored the same as five but 4 shares a factor with 12 blades. Nose position, camber shape and chord past 1.4 in
changed loss by less than 0.004. Thirteen was worst again. Five against 12 blades gives pattern orders 2 and −3 at blade
passing, not the single lobe of 11 or 13 [REF-NOISE-001].

**B. Swirl. This reverses the plan.** The plan expected a front vane row, turning the air about 10° against each rotor, to
be the largest gain. Running a 12-blade stand-in rotor showed two things the plan had assumed away:

1. Rotor efficiency (pressure rise over work) falls: 0.69 with straight air, 0.60 at −8°, 0.52 at −12°, 0.48 at −16°.
2. A rotor in faster air turns it more than the plan's fixed exit angle allowed, so the motors already load to about 54 A
   with straight air and a trimmed nozzle.

A front row at −5° (scored with a tail cone, and with its own loss assumed from a similar row) adds 0.03 to f at 57 A, but takes 0.03 off at 44 A, takes 0.03 off at 57 A if fans are 80 % efficient, adds mass, and
blocks rotor 1. A counter-rotating pair would put about −17° into rotor 2, so it is out.

**C. Tube.** The built tube is already at 93 to 97 % of ideal jet velocity. A tail cone adds under 0.01 and needs its own
support. Moving the nose, or making the lip longer or shorter, changed thrust by 0.5 % or less. Filling the hub step at rotor 2 adds 1.6 %
but the purchased rotor's hub is there.

**D. Combined.** Turning the vane exit 6° past axial gives +0.006 at 57 A and −0.025 at 44 A, so 4° was kept.

## Checks

- Finer mesh (about 70 % more cells): chosen vane section 0.0677 against 0.067; square vane 0.347 against 0.342. Rotor work within 3 %.
- Two stand-in rotors with different chord agree within 0.02 on every f above.
- Rotor blade inlet angle stays within 5° of the maker's duty.

## Limits

- **The purchased rotor's blades have not been measured.** The stand-ins match its duty, not its shape. Loop B rests on them.
- The lead vane's flow separates and never settled (0.005 to 0.020 per row on two meshes; 0.020 used). Today's square lead vane is NOT
  charged in the "today" rows, so the gain is understated there.
- The maker's fan already contains vane loss, so absolute f may be low. Ranking is not affected by this.
- Steady, incompressible, smooth walls. Printed roughness will add loss. 24 V at the motor is optimistic for a loaded 6S pack.
- No stress or vibration analysis of the stator has been run. The vane is thinner than the 0.104 in (2.64 mm) free-standing load-bearing
  wall rule (`docs/FDM_U6_MARGIN_RECHECK.md`), as today's is; 0.094 in (2.4 mm) costs about 0.003 of loss per row.

> [!CAUTION]
> The stator shall not go on a powered stand until its root stress and first bending frequency have been checked. A failed
> vane goes into rotor 2.

## Next

Stand test, `docs/TANDEM_FAN_STAND_TEST.md`: one stock fan, then today's stator against this one, with a nozzle sweep at 44 A and 57 A.
The ledger's 0.66 stays until then. It lies inside this design's range, and above today's stator.

## Reproduce

`python3 tools/nacelle_thrust_eval.py` scores `tools/nacelle_thrust_design.json`. New rows: `tools/nacelle_vane_cfd.py`. New
tubes: `tools/nacelle_tube_cfd.py`.

## Changelog

- 2027-01-02 — first issue.
