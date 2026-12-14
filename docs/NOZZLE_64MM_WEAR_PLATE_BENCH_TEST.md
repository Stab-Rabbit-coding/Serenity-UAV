# 64 mm Nozzle Cam-Slot Wear Plate — Bench Wear Test Plan (Brief N1) — DRAFT, not run

License: CC BY-SA 4.0 — see LICENSES/CC-BY-SA-4.0 (SPDX-License-Identifier: CC-BY-SA-4.0)

**Author:** Steve Griffing, PE(CSE), CISSP-ISSEP, CPP (GitHub `Stab-Rabbit-coding`), owner direction
2026-12-13 (Brief N decided N1; "the bench wear test remains open").
**Drafted by:** Claude (Claude Opus 5.5, Anthropic), 2026-12-13, per AGENTS.md section 3.
**Owning items:** `airframe/wings-nacelles/WBS.md` NAC-64-NOZ-WEARTEST (this plan),
NAC-64-NOZ-WEARPLATE (the part), NAC-64-NOZ-LIFE (the requirement).
**Basis:** `docs/THEME_N_DECISION_BRIEFS.md` Brief N ("N1 vs N2, in detail");
`docs/NOZZLE_64MM_LOAD_STUDY.md` section 8.

> **WARNING** — This plan is unreviewed and is not a substitute for a qualified engineer. A
> licensed Professional Engineer or an equivalently qualified authority shall review and accept it,
> and its results, before they release the wear plate for flight. A worn cam slot lets the flaps
> drift from the commanded exit area; a broken slot can free a flap.

## 1. Objective

Measure the dry sliding wear and friction of the as-built cam-slot pair, a stainless follower pin
on a C51000 phosphor-bronze slot flank, over the nozzle's actuation life. Run the original printed
DuraForm PA CF slot under the same conditions as the baseline. The test answers three questions:

1. Does the bronze slot stay inside the 0.008 in (0.2 mm) per-side pin clearance over
   100,000 strokes? (NAC-64-NOZ-LIFE)
2. What friction coefficient does the pair run at? The F1 cam friction estimate assumes μ 0.2
   (ASSUMED; WBS NAC-64-SERVO-F1B, iris flaps item), and the servo hold margin depends on it.
3. Is there galling, material transfer, or debris that the open nozzle would shed?

No dry wear rate or PV limit for C51000 against stainless has been found in any source reached
(REF-MAT-018 gives none; Brief N). The baseline also checks the rig: the measured PA CF wear rate
should land near the published neat SLS PA12 range on stainless (Nar, Majewski, Lewis, Wear 522
(2023) 204873, Table 5: 3.2 to 4.8 × 10⁻⁴ mm³/N·m; Brief N, content-checked), or 15 to 40 % below
it for the carbon grade.

## 2. Test conditions (from Brief N)

| Parameter | Value | Basis |
| --- | --- | --- |
| Normal load on the pin | **5.0 lbf (22 N)**, constant | Design pin force after the 2.0 N spring: (189 − 15.5) N·mm / 7.84 mm (load study section 8). Constant over the stroke: conservative, because the real gas load falls to zero at open |
| Stroke | **0.60 in (15.3 mm)** | 23.75° of ring rotation at about 1.46 in (37 mm) pin radius (Brief N) |
| Mean sliding speed | **0.26 ft/s (0.08 m/s)** | 0.2 s full stroke, ESTIMATE (servo travel time not measured; Brief N) |
| Reciprocating frequency | 2.6 Hz (one cycle = two strokes) | 0.08 m/s ÷ (2 × 15.3 mm) |
| Sliding distance, 1 × life | **0.95 mi (1.53 km)** = 100,000 strokes = 50,000 cycles, about 5.3 h | NAC-64-NOZ-LIFE (OWNER SPECIFICATION, not a standard) |
| Sliding distance, run to | 1.90 mi (3.06 km) = 200,000 strokes, about 10.6 h | PROPOSED: 2 × life, see section 8 question 1 |
| Lubrication | None (dry), as built | Build guide step 2B-1 fits the plate dry |
| Environment | Laboratory air, 73 ± 5 °F (23 ± 3 °C); record relative humidity | Polyamide wear varies with moisture; record, do not control |

Projected contact pressure on the flank (load ÷ pin diameter × engaged depth):

| Slot | Engaged depth | Pressure | PV |
| --- | --- | --- | --- |
| C51000 plate (as built) | 1/16 in (1.59 mm) | 1,000 psi (6.9 MPa) | 0.55 MPa·m/s |
| PA CF baseline (no plate) | 0.118 in (3.0 mm) | 530 psi (3.7 MPa) | 0.29 MPa·m/s |

## 3. Method

**Motion: linear reciprocating, pin side on slot flank.** The service motion is a short
reciprocating slide (one stroke out, one back), so the test reciprocates rather than runs a
continuous rotary track. The setup follows the linearly reciprocating sliding-wear method of
ASTM G133 [REF-ASTM-004], with the pin-on-disk method ASTM G99 [REF-ASTM-005] as the reporting model
for wear volume and friction if a rotary machine is all a laboratory has. **Both standards are
"requires verification":** neither could be fetched from this session (astm.org blocked), so no
edition year or section number is cited here, and the procedure below does not claim compliance
with either. It is a component-representative test, because the service contact is a **cylinder
side on a flat flank (line contact)**, not the ball-on-flat or pin-tip-on-disk contact either
standard specifies.

**Rig.** Either an outside laboratory's reciprocating tribometer with a custom pin holder, or an
in-house crank-slider rig. Either one shall provide:

- a stroke set to 0.60 in (15.3 mm) ± 0.02 in, measured with a dial indicator before each run;
- a dead-weight or spring normal load of 5.0 lbf (22 N) ± 2 %, checked on a scale, acting normal to
  the flank and in the plane of the slot (the pin bears on **one** flank, as in service);
- a tangential load cell (friction), logged at ≥ 100 samples per second;
- a cycle counter;
- a stop that removes the load at the commanded cycle count.

**Pin.** The production follower pin: 2.0 mm × 4 mm stainless dowel (BOM `PIN-2X4`), from the
same lot as the flight pins. Press it into a holder so it cannot turn, as it is held in the flap
tab, with the full 1/16 in (1.59 mm) plate thickness engaged. Use a new pin for every specimen.

**Specimens.** Three per material (n = 3), each a flat coupon with one straight slot 0.094 in
(+0.001 / −0 in) wide (the `SPIRAL_SLOT_W` drawing value) and at least 1.0 in (25 mm) long. The slot
is straight for the fixture; in service it is a spiral of about 1.46 in (37 mm) radius, whose
curvature over a 0.60 in stroke is not expected to change the flank contact.

| Set | Material and process | Thickness | Edge preparation |
| --- | --- | --- | --- |
| **B (bronze, test)** | C51000 sheet, 1/16 in, cut in the **same job and by the same process** (laser or waterjet) as the flight plates `HW-NOZ64-WEARPLATE` | 1/16 in (1.59 mm) | As the flight plates: size the slot to the go/no-go pin, no other finishing |
| **P (PA CF, baseline)** | DuraForm PA CF, built in the **same orientation** as the unison ring, slot printed (not machined) | ≥ 0.118 in (3.0 mm) engaged | As printed; remove loose powder only |

Before the run, record per specimen: lot or build ID, slot width at five stations along the stroke
(see section 4), flank surface roughness Ra (if a profilometer is available), and the pin diameter
at the contact band (micrometer, 0.0001 in).

## 4. Procedure

> **WARNING** — The rig's crank, slider and dead weight are pinch and crush points while the drive
> is powered. Guard the moving parts, keep hands clear while it runs, and remove power before you
> touch the specimen, the weight or the pin holder.

Run every specimen through the same steps; change only the specimen and the pin.

> **CAUTION** — Bronze and carbon-fiber wear debris is fine and abrasive. Wear gloves and eye
> protection when handling specimens, collect the debris on a clean sheet, and keep it out of the
> rig's slides and of any electronics.

1. Clean each specimen and pin with isopropyl alcohol, dry it, and weigh the specimen
   (0.1 mg balance) and the pin.
2. Measure the slot width with gauge pins in 0.0001 in steps, or with a measuring microscope, at
   five stations spaced evenly over the 0.60 in (15.3 mm) stroke. Mark the loaded flank.
3. Mount the specimen and pin. Set the stroke and centre it on the five stations.
4. Apply the 5.0 lbf (22 N) load and start the drive at 2.6 Hz. Log friction force, cycle count,
   temperature and humidity.
5. **Stop at each checkpoint:** 5,000, 25,000, 50,000 (1 × life), 75,000 and 100,000 cycles
   (10,000, 50,000, 100,000, 150,000 and 200,000 strokes). At each stop, remove power, clean off
   loose debris (collect it), and repeat steps 1–2 without demounting the pin from its holder
   (record the holder position so the pin returns to the same contact band).
6. Inspect the flank and pin at 10× magnification at each stop. Photograph both. Record scoring,
   galling, transferred bronze or polymer, and any change in the debris colour.
7. Stop a specimen early, and record why, if the friction coefficient exceeds 0.6 for more than
   60 s, or if the slot width at any station grows by more than 0.008 in (0.2 mm). Either one
   already fails the criteria in section 6.
8. Run all three B specimens and all three P specimens. Change only the specimen and pin between
   runs.

## 5. Data reduction

For each specimen and checkpoint:

- **Flank wear depth**, in: the slot-width increase at each station (the pin loads one flank,
  so the width increase is the loaded-flank wear plus any unloaded-flank contact). Report the
  maximum and the mean of the five stations.
- **Pin wear**, in: the decrease in pin diameter at the contact band, halved (radius loss).
- **Combined loss of clearance** = flank wear depth (maximum) + pin radius loss.
- **Wear volume**, mm³: from the specimen mass loss divided by density (C51000 8.86 g/cm³,
  REF-MAT-018; PA CF from `tools/sls_materials.py`). Where the mass loss is below the balance's
  resolution, compute the volume from the flank-wear profile instead and say so.
- **Specific wear rate** k = V / (F × s), mm³/N·m, with F = 22 N and s = sliding distance to the
  checkpoint.
- **Friction coefficient** μ = tangential force / normal force: the mean of the steady part of
  each stroke (exclude the reversal zones) over the last 1,000 cycles before each checkpoint.

Plot flank wear depth and μ against strokes for all six specimens on one figure, with the
0.008 in (0.2 mm) per-side clearance drawn as a line.

## 6. Acceptance criteria (bronze set B)

All three B specimens shall meet every criterion at 100,000 strokes (1 × life):

| # | Criterion | Limit | Source |
| --- | --- | --- | --- |
| A1 | Combined loss of clearance | **≤ 0.008 in (0.2 mm)** | The per-side pin clearance (`SPIRAL_SLOT_W` − `FOLLOWER_PIN_D`)/2; Brief N's wear budget |
| A2 | Steady friction coefficient | **≤ 0.2** | The μ assumed in the F1 cam friction ESTIMATE (WBS NAC-64-SERVO-F1B). A higher μ does not fail the plate; it is fed back into the drive check before release |
| A3 | Surface condition | No galling, no seizure, no bronze transferred to the pin that raises its diameter | Brief N risk "galling if the pin is also bronze" |
| A4 | Flank wear below the PA CF baseline | Mean B flank wear < mean P flank wear at every checkpoint | Brief N: N1 was chosen to remove polymer wear from the slot |

The P set has no pass/fail. It records the baseline and the rig check in section 1.

**If B fails A1:** do not release the plate. Report the measured k and the stroke count at which
it reached the clearance, and return to Brief N (options N2, N3, or a stroke-limited inspection
interval) for an owner decision.

## 7. Report

Record the results in `airframe/wings-nacelles/WBS.md` NAC-64-NOZ-WEARPLATE (replace the
UNVERIFIED wear entry with the measured k and μ, and cite this plan and the data). Store the raw
logs, photographs and the figure under `docs/figures/wear_plate_bench/`. Name the laboratory,
rig, operator, dates and specimen lots. Update the hold check (`tools/nozzle64_flap_loads.py`
and `tools/nozzle64_f1_drive.py`) if μ exceeds 0.2.

## 8. Open questions for the owner

1. **Scatter factor on life.** This plan accepts at 1 × life (100,000 strokes) and runs to
   2 × to show the trend. Should acceptance require 2 × life (or another factor) for an unverified
   material pair with n = 3? No standard sets this here; it is an owner decision.
2. **Who runs it.** An outside laboratory with a reciprocating tribometer, or an in-house
   crank-slider rig. The plan works for either; the rig check in section 1 matters more in-house.

## Not covered by this plan (separate open items in NAC-64-NOZ-WEARPLATE)

- the #0-80 SHCS torque into the tapped bronze;
- the dowel press bore in the printed ring (trial fit);
- the screwed plate joint under impact and thermal cycling;
- galvanic behaviour of bronze on stainless in salt air (Brief N: "small", not tested);
- wear under the real, falling load profile and with exhaust-borne dust (the constant design load
  used here is the conservative case).

## Changelog

- 2026-12-13 — first draft (Claude Opus 5.5): conditions from Brief N; ASTM G133 / G99 named as
  method models, both "requires verification" (astm.org not reachable from this session).
