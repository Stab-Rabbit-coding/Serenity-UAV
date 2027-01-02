---
title: "feat: Nacelle thrust optimization, stock 64 mm rotors on 6S (Theme N)"
type: feat
status: run
date: 2027-01-02
---

# Nacelle thrust optimization plan

License: CC BY-SA 4.0 — see LICENSES/CC-BY-SA-4.0 (SPDX-License-Identifier: CC-BY-SA-4.0)

**Author:** Steve Griffing, PE(CSE), CISSP-ISSEP, CPP (owner). Drafted by Claude (Anthropic, Claude
Opus 5.6) under the owner's direction, 2027-01-02. **Status:** plan and first screening only. No part is
changed, bought or printed. Work item: NAC-64-THRUST-OPT.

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

> **Note: run 2027-01-02.** The owner approved the plan and set the score to f = thrust ÷ (2 × 83.60 ozf). Results, including one
> reversal (the front vane row is rejected), are in `docs/NACELLE_THRUST_OPT_RESULTS.md`. The text below is the plan as approved.

## Bottom line

- **The vanes are the first thing to fix.** As drawn they are flat-edged slabs. Flow simulation puts their loss at
  about four times that of an airfoil vane of the same thickness and count. Reshaping them is worth roughly 20 % more
  thrust at no added mass.
- **The second fix is a new front vane row** that turns the air against rotor 1, plus the same turn ahead of rotor 2.
  It makes the stock rotors take their rated 57 A. Today they would draw about 40 A in a clean duct, because the
  faster air unloads them.
- **Together with a small nozzle change, the model gives T/W 1.01 with payload**, or 0.89 if the fans are 80 %
  efficient and not the 97 % the maker's table implies. This misses the 1.20 floor. Closing it still needs about
  39 oz (1.1 kg) off the aircraft.
- **The booked 0.66 leaves vane loss out.** With the vanes as drawn the model gives about 0.51. Part of that gap may be
  counted twice (see Limits), so the ledger should wait for the stand test, but 0.66 is probably too high.

## Fixed by the owner

Purchased 64 mm rotors, no printed ones. QX QF2822-2300KV motors on 6S: 83.6 oz (5.22 lbf, 23.2 N) per fan at 24 V and
57 A [REF-EDF-003]. Our own vanes. Canonical outer shape. Every ounce justified.

## The owner's questions

### Can the 12-blade rotors be improved?

Not by reshaping them. Cutting, sanding or heat-twisting a blade that spins near 47,000 rpm invites the burst the owner
ruled out. Three safe things can improve them:

1. **Feed them better air.** Swirl against rotation does what a steeper blade would do. This is the main gain.
2. **Balance, and close the tip gap.** The gap is ASSUMED 0.012 in (0.3 mm); measure rotor and bore, then bore to fit.
3. **Compare stock rotors on the stand.** Same motor, same duct, no new design work.

### Are injection-molded rotors the best we can buy?

They are the best choice found at this size and budget, but which molded rotor is best is untested.

| Rotor, 64 mm | What the seller states | Open |
| --- | --- | --- |
| [QX 12-blade fan](https://qx-motor.co/product/2365/), the baseline | CW and CCW, about $24 without motor | Material, burst speed, mass |
| [Changesun 12-blade](https://www.turbines-rc.com/en/rotors/1129-changesun-12-blade-64mm-edf-ducted-fan-rotor.html) | Fiber-reinforced nylon, CCW, 0.39 oz (11 g) | Fit to the 3.0 mm shaft |
| [RC Blog 12-blade](https://www.turbines-rc.com/en/rotors/1130-rc-blog-12-blade-64mm-edf-ducted-fan-rotor.html) | Listed as a 64 mm rotor | Fit, hand |

No machined aluminum 64 mm rotor was found; the ones found start at 80 mm. Fiber-filled nylon is the one to
prefer. Any rotor on the stand shall have a seller-stated speed rating or a guarded overspeed run first.

### What shape should the stators be?

An airfoil: rounded nose, thickest near the front third, thin tail of 0.016 in (0.4 mm, one printed line), twisted so
the angle is steeper at the hub than at the wall. The twist is already right. The edges are not: the vane is a constant
0.079 in (2.0 mm) thick with square ends, and the wire vane is 0.24 in (6 mm) thick.

| Vane, 0.71 in (18 mm) chord | Loss, 7 vanes | Loss, 11 vanes | Loss, 13 vanes |
| --- | --- | --- | --- |
| Square, 0.079 in (2.0 mm), **as drawn with 11** | 0.19 | **0.33** | 0.44 |
| Airfoil, 0.079 in (2.0 mm) | **0.06** | 0.08 | 0.09 |
| Airfoil, 0.102 in (2.6 mm) | 0.07 | 0.10 | 0.14 |
| Airfoil, 0.047 in (1.2 mm), too thin to print as structure | 0.05 | 0.06 | 0.07 |

Loss is the fraction of the flow's dynamic pressure lost in one row, walls included (walls alone 0.02). On a mesh with
60 % more cells the four rows repeated came out within 0.003. The thickest 13-vane case was still drifting and is the
weakest number here. The wire vane is not in these runs; it will add loss.

### Would 13 vanes beat 11?

No. 13 is worse than 11 in every shape tried, and 7 is better than both. Seven, 11 and 13 all share no factor with 12,
so that rule does not choose between them. Two things do:

- **Drag.** The turn needed is small, about 12°. Seven vanes can carry it: the Lieblein loading number is 0.1 to 0.3 by my
  hand check, and trouble usually starts nearer 0.5 to 0.6 (from memory, source to be verified).
- **Side shake.** Blade and vane counts one apart make a pressure pattern with a single lobe, which pushes the rotor
  sideways. Pattern order is blades minus a multiple of vanes [REF-NOISE-001]: 12 − 11 = 1 and 12 − 13 = −1. Seven gives
  5 and −2, which cancel round the shaft. So 11 and 13 share the same fault.

Five is also coprime and had the lowest loss, but left the most swirl. The search covers 5, 7, 11 and 13.

### Can the thrust tube profile be improved?

Yes, but for only a few percent with the outside shape fixed. Eight flow cases:

| Nozzle exit radius | Tail cone behind motor 2 | Share of ideal jet thrust |
| --- | --- | --- |
| 1.316 in (33.4 mm), open, as built | none | 0.88 |
| 1.316 in | 1.77 in (45 mm) | 0.89 |
| 1.260 in (32.0 mm) | 1.77 in | 0.92 |
| 1.181 in (30.0 mm) | none | 0.92 |
| 1.181 in | 1.77 in | 0.94 |
| 1.417 in (36.0 mm), past the present stop | none, then 1.77 in | 0.83, then 0.84 |

The best exit depends on loading. With the rotors loaded to 57 A it is near 1.26 in (32.0 mm), not the 1.06 in (27 mm)
suggested for today's unloaded rotors. Opening wider loses. The tail cone is worth 1 to 2 % and has to let motor
cooling air out. Still to try: hub shape between the fans, intake lip and motor-plate steps.

## Ranking so far

`python3 tools/nacelle_thrust_rank.py --table` prints this. 24 V, full throttle, 0.5 lbm payload, no mass change.

| Design | Thrust per nacelle | Tandem factor | T/W at 0.97 fan efficiency | T/W at 0.80 |
| --- | --- | --- | --- | --- |
| Booked today, vanes left out | 6.92 lbf (30.8 N) | 0.66 | 0.89 | 0.82 |
| As drawn: 11 square vanes | 5.37 lbf (23.9 N) | 0.51 | 0.69 | 0.63 |
| 13 square vanes | 5.00 lbf (22.2 N) | 0.48 | 0.64 | 0.58 |
| 11 airfoil vanes, same thickness | 6.53 lbf (29.0 N) | 0.62 | 0.84 | 0.77 |
| 7 airfoil vanes, 0.102 in | 6.63 lbf (29.5 N) | 0.63 | 0.85 | 0.79 |
| … with 1.18 in nozzle and tail cone | 7.15 lbf (31.8 N) | 0.68 | 0.92 | 0.84 |
| **… with front vane row, swirl, 1.26 in nozzle, tail cone** | **7.92 lbf (35.2 N)** | **0.76** | **1.01** | **0.89** |
| Same with 11 vanes | 7.37 lbf (32.8 N) | 0.71 | 0.94 | 0.83 |
| Same with 13 vanes | 6.84 lbf (30.4 N) | 0.65 | 0.88 | 0.77 |

**Hard ceiling.** Two motors at 57 A with no vane or duct loss at all give about 9.8 lbf (44 N) and T/W 1.26 at 0.97 fan
efficiency, or 8.6 lbf (38 N) and 1.10 at 0.80. So if the stand shows 80 %, no vane or tube design reaches 1.20 at today's
15.6 lbm (7.08 kg).

**Independent check.** Energy balance by hand on the best row (shaft power × efficiency, less vane loss, through the exit
area) gives 7.9 lbf against the tool's 7.92. This checks the arithmetic, not the physics.

> [!CAUTION]
> The maker limits this motor to 60 A for 10 s [REF-EDF-003]. At T/W near 1.0, hover itself takes about 56 A per motor,
> against the 44 A the ESC was checked for (`docs/ESC_RATING_OD3_BRIEF.md`), and four motors draw 228 A against a 150 A main
> fuse (NAC-64-BUS-248A). More thrust helps hover only after mass comes off.

## How the optimization runs

**Score.** T/W with payload, with any added mass charged. Thrust alone would reward heavy parts. The tandem factor is
reported next to it. A change counts only if it beats the best by more than 0.01, about twice the spread seen between meshes.

**Automatic rejects.** Over 57 A on either motor; unsettled or unbalanced flow solution; any change to the outer shape;
any clash, including taking rotor 1 out through the intake; vanes under 0.079 in; rotor inlet angle over 5° from its rated
value. The draft spec is `2027-01-02-001-feat-nacelle-thrust-optimization-spec.yaml`.

**Order of work.** Claude's compute time is about 10 min per design, so 40 designs fit in a day.

| Step | What | Stop or go |
| --- | --- | --- |
| 1. Harness | One command from design file to score. Move the vane flow tool into the repo and add the front row and wire vane.  | Repeats the table above within 0.01 |
| 2. Baseline | Score today's nacelle on two meshes | **Owner approves the baseline** (a ce-optimize rule) |
| 3. Batch A: vane section | Nose, thickness position, tail, chord 0.71 to 1.0 in, count 5, 7, 11, 13; wire vane faired | Keep the best |
| 4. Batch B: swirl | Turn ahead of rotor 1 and rotor 2 separately, 0 to −15°; last row with little or no turn | Keep only if the gain survives the front row's own loss |
| 5. Batch C: tube | Exit 1.18 to 1.32 in, tail cone 1.2 to 1.8 in, hub line between fans, intake lip inside the canonical face | Keep the best |
| 6. Batch D: together | Best of A, B and C re-tuned; CW and CCW pair as the rival layout | Top 2 go to print |
| 7. Resolved rotor | Scan a real QX rotor and run rotor, vanes and tube together, three meshes | The gain holds within half |
| 8. Stand test | `docs/TANDEM_FAN_STAND_TEST.md`, with the two winners added | Ledger takes the measured number |

**One physical step should start now: stand test 0**, one stock fan in its own shroud. It needs no printed part. If it
makes under 90 % of 83.6 oz, the search continues but 1.20 is not in reach at this mass.

**Printing the vanes.** PA12-CF, printed with the duct axis vertical, so the vanes stand up and need no support. A nose
radius under about 0.02 in (0.5 mm) will not form with a 0.016 in nozzle, hence the thicker airfoil. Lines run across the flow:
smooth the nose and front third. The vanes also hold the motor (4.9 oz, 140 g) and its torque. Seven vanes instead of 11
need a stress and vibration check before printing for flight; the free-standing load-bearing wall rule is 0.104 in (2.64 mm)
[`docs/FDM_U6_MARGIN_RECHECK.md`].

**Mass.** Thinner-edged, fewer vanes save a little. The front row and tail cone add mass: ESTIMATE 0.7 oz (20 g) for the
aircraft, which costs 0.003 T/W. Each addition goes in its pull request.

## Limits

- Screening results. No rotor blade is resolved, the rotor's shape is not measured, and nothing has been on a stand.
- The maker's fan already had its own stators, so the 0.97 includes some vane loss. Adding our full vane loss counts part of it
  twice. Comparisons between vane shapes are not affected; the absolute thrusts are low by an unknown amount.
- Each new row is given the loss computed for the straightening row. The front row and the swirl ahead of rotor 2 have not
  been simulated. That a stock rotor accepts −10° of swirl without losing efficiency is an assumption until step 7.
- The flow is incompressible and steady, and the vane passage is smooth-walled.
- 24 V at the motor is optimistic for a loaded 6S pack (22.2 V nominal).
- [REF-NOISE-001] was confirmed by its publisher's record; its full text has not been read.

## Inputs

`docs/NACELLE_TANDEM_THRUST_CFD.md`; `docs/figures/nacelle_thrust_rank.json` (the 8 tube and 14 vane results with settings);
`tools/nacelle_thrust_rank.py`; `airframe/openscad/nacelles/edf_motor_mount_64mm.scad`; [REF-EDF-003]; [REF-NOISE-001].
The scratch flow scripts are outside the repo until step 1.

## Changelog

- 2027-01-02 — steps 1 to 6 run; results moved to their own document.
- 2027-01-02 — first issue.
