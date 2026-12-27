# Tandem fan stand test: purchased 64 mm fans, 64 mm nacelle

License: CC BY-SA 4.0 — see LICENSES/CC-BY-SA-4.0 (SPDX-License-Identifier: CC-BY-SA-4.0)

**Author:** Steve Griffing, PE(CSE), CISSP-ISSEP, CPP (owner). Drafted by Claude (Anthropic, Claude
Sonnet 5.5) under the owner's direction, 2026-12-27. **Status:** plan only; no part bought, printed or run.
Replaces the printed-rotor draft, which the owner ruled out (2026-12-27: burst risk near 50,000 rpm; SLS too
costly).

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

**Purpose.** Measure what one and then two purchased 64 mm fans really make, so the ledger's tandem factor
rests on thrust-stand data and not on the maker's table or on CFD. Basis: Brief H3 and
`docs/NACELLE_TANDEM_THRUST_CFD.md`. Work item: NAC-64-TANDEM-FACTOR.

**Rules (owner, 2026-12-27).** Rotors shall be purchased 64 mm rotors; no printed or SLS rotors. Stators and
ducts are ours to design and print. CW and CCW both serve (port and starboard). 8S is a last resort. Voltage
or motor changes move total thrust, not the tandem factor, so report the two separately.

## Why test 0 comes first

The model and the maker disagree. The maker's table implies a fan efficiency of 0.97; blade CFD gives about
0.66 after the vanes. Thrust goes as efficiency to the 2/3 power, so every later figure inherits this error.
One stock fan in its own shroud, measured, calibrates all of it. It needs no custom part.

## Parts

| Part | Source | Note |
| --- | --- | --- |
| Stock QF2822-2300KV fan, same hand as flown | Purchase; maker data [REF-EDF-003] | Test 0 and 1 |
| Second fan, opposite hand, complete | Purchase; availability **UNVERIFIED** (seller listings only) | Test 3. Confirm shaft, mount and rotor fit before buying |
| Duct body, vanes as built; nozzle open and 1.06 in (27 mm) | Print: `edf_test_duct_64mm_body_built.stl`, `_nozzle_r27.stl` | Drafts in `/mnt/project-files/theme-n/parked-fan-work/` |
| Duct body and cartridge, 7 slim swirl-aligned vanes | Print: `..._pair.stl` | Test 3 |

Printed duct parts hold no spinning energy, but a purchased rotor can still shed a blade.

## Test order

> [!WARNING]
> A rotor that sheds a blade at about 50,000 rpm throws fragments that can injure or blind. Run every test
> behind a closed steel guard with nobody in the plane of the rotors. The printed duct does not contain a
> burst. Keep every motor at or below 60 A and every run at or below 10 s, the maker's limit [REF-EDF-003].

0. **One stock fan in its own shroud**, 22.2 V and 24 V, full throttle. The maker claims 4.56 lbf (2,070 gf)
   at 50 A and 5.22 lbf (2,370 gf) at 57 A. *Under 90 % of that, stop and re-base the ledger first.*
1. **Stock same-hand pair in the printed duct, vanes as built**, nozzle open, then 1.06 in. CFD predicts
   factors 0.66 and 0.73. *Under 0.62 open, stop and re-plan.*
2. **Same pair, 7 slim vanes.** The gain over test 1 is what the square-edged vanes cost.
3. **CW and CCW pair, 7 slim swirl-aligned vanes**, nozzle open, then 1.06 in and 1.18 in. This is the
   current leading candidate (about T/W 1.03 on paper). Check each motor stays at or below 60 A; the
   same-hand-in-series bench loss reported in [REF-EDF-005] is a risk to watch here.

**Record at every step:** thrust, volts at the motor, amps on each motor, rotor speed, four-tap pressure, air
temperature and pressure, motor temperature after the run.

**Instruments:** load cell to at least 15 lbf (67 N); supply or pack good for 150 A; two current sensors;
optical tachometer; manometer to 30 inH2O (7.5 kPa). Tare with the leads in place.

## What the result decides

Factor = nacelle thrust ÷ (2 × 5.22 lbf (23.24 N)). Allowed mass at T/W 1.20 is factor × 17.4 lbm (7.90 kg).

| Best factor measured | Mass allowed, with payload | Next |
| --- | --- | --- |
| 0.87 or more | 15.15 lbm (6,874 g) | Clears the floor as it stands |
| 0.75 | 13.1 lbm (5,925 g) | Find 33 oz (950 g): back to the owner |
| under 0.75 | less | Purchased parts do not close it: owner chooses again (more fans power, 8S, or mass) |

## Open

- Whether a CW fan or rotor fitting the QF2822 shaft can be bought, and its bore and material: **UNVERIFIED**.
- Test 0 sets the efficiency; until then every thrust figure here is a model result.
