# Theme N Owner Decision Briefs (2026-11-21)

License: CC BY-SA 4.0 — see LICENSES/CC-BY-SA-4.0 (SPDX-License-Identifier: CC-BY-SA-4.0)

**Author:** Steve Griffing, PE(CSE), CISSP-ISSEP, CPP (GitHub `Stab-Rabbit-coding`), owner decisions.
**Analysis:** Claude (Claude Opus 5.5, Anthropic), 2026-11-21, under the owner's direction.
**Plan:** `docs/plans/2026-11-07-001-feat-rev-u-completion-execution-plan.md`, Theme N (S2–S6),
branch `Theme-N-S2-S6`, PR #313.
**Reproduce:** `/usr/bin/python3 tools/theme_n_od_briefs.py` writes every figure and number below.

Five decisions remained open in Theme N after OD-9 closed (2026-11-21: SPAR-25-5 superseded by the servo
nozzle drive; the nozzle servo is the KST CM07). Each brief follows `docs/DOC_TEMPLATES.md` "Owner
Decision Briefs": the six checks, each with a picture and with load or motion vectors, then the
options side by side, a recommendation and what is still unverified. Brief D is an electrical part
(a motor), so it uses the avionics and power-electrical check set. A check that does not apply says
so and why.

| Brief | Decision | Owning item | Recommendation |
|---|---|---|---|
| A | ESC bays: build the OD-3 four-bay layout | NAC-64-BAYB-SHROUD, NAC-64-ESC-80A.j/.l | **A1** — **DECIDED A1** (owner 2026-11-21) |
| B | Port/starboard mirror rule for ESC features | NAC-64-LEAD-AZ | **B1** (X mirror) — **DECIDED B1** |
| C | As-built fairing drag | OD17-FAIR-BORE | **C1** (leave; release the HOLD) — **DECIDED C1** |
| D | Nozzle-servo rail voltage for the CM07 | D-SV-2 | **D1** (6.0 V), and see the holding-margin finding |
| E | CM07 pocket in the dorsal spine | NAC-64-SERVO-01, plan U4 | **E2** (shaft az 282°) |
| F | Nozzle hinge at the canonical petal root, petals to the canonical tip | NAC-64-NOZ-ROOT | **F1** — **DECIDED F1** (owner 2026-11-22); bellcrank drive first, then the B80 and lead-slot clashes |

Briefs A and B are linked: B's rule is how A's layout is placed on the starboard pod.

---

## Brief A — ESC bays: build the OD-3 four-bay layout

![Brief A figure](figures/odb_theme_n_a.png)

**The question.** ESC bay B (hinge 248°) is filled by the resized dorsal shroud on both pods: the
bay-B cover overlaps the pod by 0.23 in³ (3,700–3,800 mm³). The underlying cause is larger. OD-3
(2026-11-12) chose the 70 A Open-Secure-ESC on the strength of `tools/esc80_cooptimize.py`, which
fitted each ESC into **two** hinged bays (four per nacelle, `tools/esc70_design.json`
`bays_per_esc: 2`). The pod still cuts the earlier **two-bay** layout (one bay per ESC, at 68° and
248°). That pod change was never made (NAC-64-ESC-80A.j item 1). The OD-3 bays, port frame
(starboard by the rule of brief B):

| ESC | Bay hinge | Z, in (mm) | Azimuth | Board outline |
|---|---|---|---|---|
| A | 324° | 4.64–6.30 (117.9–159.9) | 302.7–354.1° | 2.19 in² (1,416 mm²) |
| A | 258° | 2.99–4.01 (75.9–101.9) | 236.7–288.1° | 1.29 in² (835 mm²) |
| B | 80° | 4.41–7.16 (111.9–181.9) | 58.7–110.1° | 3.63 in² (2,345 mm²) |
| B | 22° | 4.64–5.59 (117.9–141.9) | 0.7–52.1° | 1.26 in² (816 mm²) |

**Options.**

- **A1 — Build the OD-3 four-bay layout** in `nacelle_pod_64mm_tandem.scad`: four bay cuts, doublers
  and covers per pod (eight covers), discharge slots and lead routes re-sited to the new bays.
- **A2 — Keep two bays, re-site bay B** clear of the shroud.
- **A3 — Keep bay B at 248° and open the shroud** over it.
- **A4 — Move one ESC off the pod** (wing root or fuselage).

| Check | A1 four-bay | A2 two-bay re-sited | A3 open the shroud | A4 ESC off-pod |
|---|---|---|---|---|
| **Statics and dynamics** | Pod as a beam on the trunnion, axis horizontal (panel 1): bending moment peaks at the pivot, 1.85 lbf·in (209 N·mm) per g; at the governing window station Z 4.92 in (125 mm) 1.53 lbf·in (173 N·mm) per g. With the OD-3 windows open the section modulus there is 1.58 in³ (25,820 mm³), giving about **1 psi (0.007 MPa) per g**. Even at the 79.4 g level-drop deceleration (`docs/LANDING_GEAR_ANALYSIS.md`, a crash case, not a limit load) that is 77 psi (0.53 MPa) against the 12,180 psi (84 MPa) DuraForm PA CF tensile strength (`allowables.json`, REF-MAT-011). The governing structure is local: the cover M3 inserts. | As A1 for the shell. | As A1, plus the shroud loses its skin over the bay. | Pod unloaded by 0.116 lbm (52.7 g). |
| **Function** | Each ESC needs 2.94 in² (1,895 mm²) of board outline (3,790 mm² of parts over both faces, `esc80_cooptimize.needs_v2`). OD-3 gives ESC A 3.49 in² (2,250 mm²) and ESC B 4.90 in² (3,161 mm²); the optimiser's own margins are +0.13 in (+3.2 mm) and +0.71 in (+18.1 mm), channel temperature 154.6 °F (68.1 °C) against 257 °F (125 °C). **Fits.** | One bay per ESC is 2.15 in² (1,386 mm²): **73 % of what a 70 A ESC needs. Does not fit**, wherever bay B goes. | Two bays: **does not fit**, as A2. | Phase leads (3 per motor) must cross the tilt joint; the spar bore is sized for 4 × 10 AWG only (OD-17). **Reopens OD-17.** |
| **Structural integrity** | Panel 3: at Z 125 mm the windows take the section modulus to 0.77 of the closed section (0.72 at Z 175 mm). Stresses above stay three orders below the allowable; the doubler (now lapped 1 mm past each rebate), cover ledges and M3 inserts carry over per bay. Insert pull-out in PA CF **requires verification**. | As today. | The shroud is a load-free fairing; opening it is structurally minor, but see interactions. | n/a |
| **Mechanism and component interactions** | Panel 4 (port frame): all four bays honour the keep-outs the optimiser carries (servo and linkage zone 244–298° aft of Z 4.93 in (125.3 mm), trunnion/pylon, nav and disconnect bay). The CM07 pocket sits inside the servo keep-out. Bay A258 ends at Z 4.01 in (101.9 mm), ahead of the stage-2 cartridge (Z 103.7 mm). **To redo for A1:** the bay-tied cavity webs, the stage-1 lead conduit and lead vane, the stage-2 lead slot and the discharge slots of NAC-64-GEOM-02 (built 2026-11-21 for the old bays). Bay A258 overlaps the shroud's forward start by about 0.08 in (2 mm): check at implementation. | Bay B has nowhere clear to go on the same azimuth budget (the inboard skin 146–240° is too thin at any Z, NAC-64-ESC-80A.k). | Bay window over the servo cover opening (250–292°, from Z 135.3 mm): **conflicts with the CM07 pocket and its cover**. | New harness through the joint. |
| **Weight and balance** | The roll-up already places ESC A at Z 125.4 mm and ESC B at Z 136.4 mm, the OD-3 centres, and already counts four covers (0.0655 lbm (29.7 g) per nacelle, measured). OD-3 covers by area: 0.0643 lbm (29.2 g) per nacelle (estimate). **No change to the ledger AUW, CG or pivot**, beyond the cover re-measure. | Ledger unchanged; the ESC would not fit. | As A2. | Pivot CG shift; both ESCs off-pod moves the rotating CG +0.23 mm (NAC-64-ESC-80A.k). |
| **Canonical shape** | Covers are built from the measured, scaled skin and sit flush (`nacelle_esc_cover_64mm.scad`); the OML is unchanged. Panel 6: eight cover seams in place of four. | As today. | **Breaks the canonical shroud** (owner rule 2026-10-04: the shroud changes only by a uniform resize). | Unchanged. |

**Recommendation: A1.** It is the only option in which a 70 A ESC fits, and it is the layout OD-3
was decided on. A2 and A3 cannot hold the ESC OD-3 chose; A4 reopens OD-17.

**Still unverified.** M3 insert pull-out and bearing strength in PA CF (`allowables.json`
"requires_verification"). ESC mass 0.116 lbm (52.7 g) and the packing factor 0.75 (estimates in
`esc70_design.json`). The circuit loss coefficient K = 3 of the aspirated cooling path. Cover masses
for A1 are area-scaled until rendered. The A258/shroud overlap (≈ 2 mm) needs the rendered check.

---

## Brief B — Port/starboard mirror rule for the ESC bays, lead conduits and vanes

![Brief B figure](figures/odb_theme_n_b.png)

**The question.** The pod applies three different side rules today. The shell, shroud, nozzle
servo, nav light, trunnion and disconnect bay are mirrored in X (left/right, azimuth a → 180° − a).
The ESC bays are not mirrored at all (68°/248° on both pods). The motor-lead conduit, the stage-2
lead slot and the cartridge's lead vane use `PYLON_SIDE × a`, a mirror in **Y** (a → −a, top/bottom).
Result: on the port pod the stage-1 lead conduit ends in the cavity about 44° from the nearest bay.
One rule must govern all ESC features, and it decides where brief A's bays go on the starboard pod.

**Options.** **B1** X mirror (a → 180° − a); **B2** no mirror (same azimuths on both pods);
**B3** Y mirror (a → −a). Figure: the OD-3 bays placed on the **starboard** pod by each rule.

| Check | B1 X mirror | B2 no mirror | B3 Y mirror |
|---|---|---|---|
| **Statics and dynamics** | Panel 4: the ESC and cover weight vectors of the two pods are mirror images; the lateral moments cancel. | The lateral moments do not cancel. | As B2. |
| **Function** | Every OD-3 bay keeps its full board run on the starboard pod: 1.65 / 1.02 / 2.76 / 0.94 in (42 / 26 / 70 / 24 mm). The leads end in their bays. | **4 of 4 bays short:** A324 0 of 42 mm (does not fit at all), A258 14 of 26, B80 62 of 70, B22 14 of 24 mm. | **3 of 4 bays short** (A324 14 of 42, B80 26 of 70, B22 6 of 24 mm). |
| **Structural integrity** | Does not apply as a discriminator: the rule moves cut-outs, it does not size them. Under B1 the two pods are exact mirrors, so one analysis covers both (panel 5). | Two different pods to analyse. | As B2. |
| **Mechanism and component interactions** | The shell, shroud and keep-outs are already X-mirrored, so the bays meet the same neighbours on both sides (panels 1–3). Changes: bays, discharge slots, lead conduit and slot, the stage-1 lead vane in `edf_motor_mount_64mm.scad` and the **published port stage-2 cartridge** (its lead vane is at 112°, X-mirror wants 292°): re-render it. | Bays land on the other pod's shroud flank and inboard thin skin (panel 2). | Bays land under the shroud (panel 3). |
| **Weight and balance** | Aircraft lateral CG shift **0.000 in (0.000 mm)**; vertical −0.004 in (−0.09 mm), as for all rules. | Lateral CG shift +0.025 in (+0.63 mm) toward port. | +0.025 in (+0.63 mm). |
| **Canonical shape** | Cover seams symmetric about the centreline, as the canonical ship is (panel 6). | Seams asymmetric between the nacelles. | Asymmetric. |

**Recommendation: B1.** It is the rule the shell and every other feature already follow, the rule
the OD-3 optimiser documents ("port = starboard mirrored in x, a → 180 − a"), the only rule under
which all four bays fit on both pods, and it keeps the aircraft laterally balanced.

**Still unverified.** The rule must be applied in source and re-checked on both rendered pods with
`tools/nacelle64_esc_bay_check.py` and the assembly check, both sides.

---

## Brief C — OD17-FAIR-BORE: leave the as-built fairing, or fund isolating runs

![Brief C figure](figures/odb_theme_n_c.png)

**The question.** The as-built wing-fixed fairing behind the rotating collar has 23 % more drag than
the idealised end plate in the junction-strip CFD (`docs/NACELLE_64MM_POWER_CROSSING_BRIEF.md`).
The 2026-11-19 capped-bore run showed the open bore is **not** the cause (capping it raised drag
about 15 %). The rest of the excess comes from the printing allowances (thicker tail, trailing-edge
cut, fillet toe) or the real collar, trunnion and spar steps, not yet separated. The fairing's outer
shape is HELD pending this item.

**Options.** **C1** leave the as-built fairing and release the HOLD; **C2** fund isolating CFD runs
(printing allowances, then collar/trunnion/spar steps), then decide again.

| Check | C1 leave | C2 isolating runs |
|---|---|---|
| **Statics and dynamics** | Panel 1, drag on one fairing at 40 kt: idealised 0.147 lbf (0.652 N), as built 0.181 lbf (0.806 N), capped 0.208 lbf (0.925 N); spread ±0.004 lbf. The fairing is wing-fixed: the load goes into the wing tip pad, not the nacelle or the tilt drive. | Same loads until a cause is found. |
| **Function** | Panel 2: the fairing fairs the collar into the wing in every case. Both as-built fairings cost **0.069 lbf (0.31 N)** more than idealised, **6.3 W (0.0085 hp)** of drag power at 40 kt. No drag polar exists for the aircraft, so the endurance effect is not computed. | No function change; the cost is analysis effort (one OpenFOAM case per feature, 1.3–1.5 M cells each; the capped-bore case ran 2026-11-12 to 11-19) with the outer shape still HELD meanwhile. |
| **Structural integrity** | Does not apply: no part change. | Does not apply until a geometry change is proposed. |
| **Mechanism and component interactions** | Panels 4–5 (as-built velocity sections and wall shear): the excess is pressure drag (0.175 vs 0.141 lbf) at the bore pocket and the C-shaped wall; the collar's 0.04 in (1 mm) running gap was closed in the mesh. | Same. |
| **Weight and balance** | No mass change. | No mass change. |
| **Canonical shape** | Panel 3: the HELD outer shape (NACA-type tail to the wing trailing-edge line) is released as drawn. | Shape stays HELD. |

**Recommendation: C1.** The whole effect is 0.069 lbf for the aircraft and the obvious fix (a nose
cap) is already ruled out. The planned OD17-JUNC-RETEST (as-built end plate against an as-built
glove) still runs and will show any printing-allowance effect on the comparison that matters.
Releasing the HOLD unblocks the fairing for print.

**Still unverified.** Absolute drag: 15–16 % blockage with slip walls inflates it by an unquantified
amount (OD17-CFD-BLOCKAGE); one mesh per body, no grid study; cruise only.

---

## Brief D — D-SV-2: nozzle-servo rail voltage for the KST CM07

![Brief D figure](figures/odb_theme_n_d.png)

**The question.** The nozzle-servo plan's U3 gate asks for the rail voltage the servo runs at. The
CM07 is rated 7.4 V, range 3.5–8.4 V (KST CM07 Technical Specification, 2026-05,
`open-servo-core-secure/hardware/`). The plan feeds each nozzle servo from a fused, gateway-switched
`F_NOZ` branch of the Flight Engineer 6 V servo rail (plan 2026-09-28-001 KTD6).

**A finding that frames the choice.** On the sheet's performance chart (at 7.4 V) the **continuous**
zone ends at about **0.45 kgf·cm (6.25 ozf·in, 0.044 N·m)**; up to about 2.0 kgf·cm is "short time,
< 10 s". Holding the nozzle closed against the 0.45 lbf (2.0 N) fail-open spring is continuous duty
for the whole of forward flight and needs about 5.66 ozf·in (0.040 N·m). By the linkage tool's
linear scaling that leaves **+0.05 lbf (+0.21 N), +10 %, at the ring ear with no flap load**, at any
rail voltage: continuous torque is thermal, so voltage does not raise it. The plan's KTD3 lists the
levers (lower the spring force within the 1.5 × friction floor, or change the lever ratio); both
reopen fit-closed geometry and are a separate owner decision. (The earlier ~19 % estimate assumed the
X06H's continuous-to-stall ratio; the CM07 chart replaces it.)

**Options.** **D1** 6.0 V, the existing servo rail; **D2** 7.4 V, the rated voltage, on a new rail;
**D3** 8.4 V, the top of the range.

| Check | D1 6.0 V | D2 7.4 V | D3 8.4 V |
|---|---|---|---|
| **Electrical engineering** | Stall 25.0 ozf·in (1.80 kgf·cm), 0.67 A; holding 0.15 A. On the 6 V rail (§3.3, BEC 5 A continuous / 7 A burst ≤ 100 ms): running 1.09 A; **all servos stalled at once 5.53 A**, over the 5 A continuous rating, inside the 7 A burst. | Stall 29.2 ozf·in (2.10 kgf·cm), 0.78 A. Needs a new regulated rail (none exists at 7.4 V; the tilt controllers' 6.5 V buck is the nearest). | Stall 33.3 ozf·in (2.40 kgf·cm), 0.89 A. At the top of the servo's range: a regulator tolerance above 8.4 V exceeds it. |
| **Function** | Ear force at stall 1.98 lbf (8.8 N); continuous 0.50 lbf (2.21 N) against the 0.45 lbf spring. Speed 0.08 s per 60°. | Stall 2.31 lbf (10.3 N); **continuous unchanged**; 0.07 s per 60°. | Stall 2.65 lbf (11.8 N); continuous unchanged; 0.06 s per 60°. |
| **Structural integrity** | Panel: stall reacted as a couple on the lugs (24.5 mm centres): 1.62 lbf (7.2 N) per lug. | 1.89 lbf (8.4 N). | 2.16 lbf (9.6 N). M2 insert pull-out in PA CF requires verification in every case. |
| **Mechanism and component interactions** | Panel (power path): FE PDB 6 V rail → `F_NOZ` fuse and high-side switch → tilt joint → CM07. No new part. | Adds a regulator branch (red path in the panel), a fuse and a harness branch. | As D2. |
| **Weight and balance** | 0 g. | About 0.015 lbm (7 g) per aircraft for two regulators (ESTIMATE, no part chosen). | As D2. |
| **Wire harness, fastener and mounting fit** | Panel: supply drop at stall over an ASSUMED 0.6 m one-way run, 1.8 % (26 AWG) or 1.1 % (24 AWG). The servo pair is **not yet in the spar-bore census** (4 × 10 AWG + signal + nav): open in every option. | 1.7 % / 1.1 %. | 1.7 % / 1.1 %. |
| **Thermal load** | Holding dissipation, upper bound I × V: 0.91 W per servo, in a sealed SLS pocket under the cover; case limit +149 °F (+65 °C). Pocket thermal resistance unmeasured. | 1.12 W. | 1.27 W. |

**Recommendation: D1 (6.0 V).** Raising the rail buys stall force and speed but not the continuous
holding margin, which is the binding limit, and it costs a new regulator, fuse and harness branch per
nacelle. Two follow-ups whichever option is chosen: (1) the all-stalled total on the 6 V rail
(5.53 A) exceeds the BEC's 5 A continuous rating; size the `F_NOZ` fuses and confirm the burst window
(the §3.3 note already asks this); (2) the thin holding margin (+10 %) needs a KTD3 decision.

**Still unverified.** Every CM07 figure above is from the KST sheet; the continuous zone and the
current slope are read off its chart. Holding current and case temperature are bench items (plan U6).
The ear-force scaling is linear from the linkage tool (analytical). The 0.6 m harness length is
assumed.

---

## Brief E — KST CM07 pocket integration in the dorsal spine

![Brief E figure](figures/odb_theme_n_e.png)

**The question.** The CM07 is 0.020 in (0.5 mm) longer, 0.020 in (0.5 mm) wider and **0.094 in
(2.4 mm) taller** than the X06 the pocket was fit-closed around; height runs tangentially in this
mounting. Two facts frame it:

1. **The pod has no working servo pocket today for either servo.** The resized shroud is added in
   Zone C after the pocket is cut (`nsv_pod_adds()` subtracts only the moving-linkage sweep), so 98 %
   of the servo body volume is solid material in the published pod (panel 6 shows it). The pocket
   has to be cut through the shroud add-back in any option (WBS "Servo mount, pod pocket, flush
   cover + fit check", plan U4).
2. **Cover screw 1** (252.5°, Z 138.3 mm) is cut by the pocket of either servo (X06H −0.03 in
   (−0.70 mm), CM07 −0.047 in (−1.20 mm)), so it moves in any option. Forward has no room (the pocket
   starts 3.4 mm inside the cover opening); aft at (252.5°, Z 6.50 in (165 mm)) it clears the CM07
   pocket by 0.119 in (3.03 mm) with today's edge distance.

**Options.** **E1** CM07 at the designed shaft azimuth 280°; **E2** shaft at 282° (toward the shroud
crest); **E3** grow the shroud (uniform resize) for more cover clearance.

| Check | E1 az 280° | E2 az 282° | E3 shroud resize |
|---|---|---|---|
| **Statics and dynamics** | Panel 1: stall torque 25.0 ozf·in at 6 V reacted as a couple on the lugs, 1.62 lbf (7.2 N) each. | Same. | Same. |
| **Function** | Linkage re-solved with the CM07: **PASS**, ear stall 2.00 lbf (8.9 N). | **PASS**, 1.98 lbf (8.8 N), −1 %. (At 284° it still passes; at 286° it fails.) | As E1. |
| **Structural integrity** | Panel 3: servo body to cover inner face **0.028 in (0.72 mm)** at the pocket's aft end (the 0.063 in (1.6 mm) cover is the skin there); X06H had 0.091 in (2.32 mm). | **0.035 in (0.89 mm)**. | Not evaluated numerically: needs a K_H search in `tools/dorsal_shroud_resize_64.py`. |
| **Mechanism and component interactions** | Panel 4: screw 1 moved to Z 165 mm clears by 3.03 mm; screw 2 (289.5°) 5.68 mm; screw 3 33.7 mm; linkage sweep unchanged. The pocket stays inside brief A's servo keep-out. | Screw 2 clearance 4.35 mm; others as E1. | As E1. |
| **Weight and balance** | +0.0022 lbm (1 g) per servo, +0.0044 lbm (2 g) per aircraft; pivot residual +0.0019 in (+0.048 mm), inside the 0.25 mm gate; re-converge at plan U7. | Same. | Plus shroud mass. |
| **Canonical shape** | Panel 6: both bodies inside the unchanged OML; shroud resize result identical to the X06's (K_H 1.006, K_Z 4.20, crest +0.036 in (+0.92 mm)). Internal only. | Same. | **Raises the canonical shroud** further. |

**Recommendation: E2.** It adds 24 % to the tightest clearance (0.89 against 0.72 mm) for a 1 % force
cost. The linkage is re-solved for the CM07 in plan U2 in any case, so the azimuth change costs
nothing extra. Fix the pocket through the shroud add-back and move cover screw 1 aft to Z 6.50 in
(165 mm) with it. E3 grows the canonical shroud for a fraction of a millimetre.

**Still unverified.** CM07 dimensions on a physical unit (sheet ±0.2 mm), M2 insert pull-out in PA
CF, SLS dimensional tolerance against the 0.89 mm gap, and the linkage force scaling (analytical
until the U6 bench).

---

## Brief F — Nozzle hinge at the canonical petal root, petals to the canonical tip

![Brief F figure](figures/odb_theme_n_f.png)

**Reproduce:** `/usr/bin/python3 tools/nozzle64_hinge_root_brief.py` (figure and every number below).

**The direction.** Owner, 2026-11-21: the nozzle petals were to be lengthened so that the hinge
aligns with the canonical roots of the exhaust petals, seen on the sides and ventral surface of the
nacelle below the cowl that extends aft on the dorsal surface. Owner choices the same day: petal
tips at the **canonical** tip, and this brief before any geometry changes. (An earlier reading of
the owner's "keep the nozzle hinges aligned to the root of the canonical nozzle petals" as "do not
move the hinge" was wrong; the records that carried it are corrected in this revision.)

**Measured on the canonical shell** (starboard, placed as `nsv_shell()` places it, ray-probed every
5°):

- **Petal root:** the skin steps inward by 0.12–0.42 in (3–11 mm) at a mean Z of **6.90 in
  (175.3 mm)** from the intake face, Z 6.83–7.01 in (173.5–178 mm) over the sides and ventral
  surface.
- **Dorsal cowl:** the step runs aft to Z 7.76 in (197 mm) over az 250–290°; this is the cowl that
  extends aft over the petals.
- **Tail:** Z **8.71 in (221.1 mm)**. Canonical petal outer radius is 1.42–1.65 in (36–42 mm) at the
  root and 1.35–1.50 in (34.3–38 mm) at the tail: the canonical petals are drawn **open**.
- **Today (F0):** hinge at Z 8.43 in (214.1 mm), 1.53 in (38.9 mm) aft of the canonical root; the
  open flaps end 1.14 in (29.0 mm) past the canonical tail, and the 1.677 in (42.6 mm) housing stands
  proud of the canonical skin at every azimuth, by up to 0.278 in (7.06 mm).

**Options.** **F0** as built. **F1** hinge at the canonical root (Z 6.90 in / 175.25 mm, hinge circle
unchanged at r 1.358 in / 34.5 mm), flaps 1.83 in (46.6 mm) long so the closed tip lands on the
canonical tail; exit targets unchanged and set on the flow surface (closed 9.93°, open −1.97°). The
nozzle module (throat, unison ring, housing) moves forward with the hinge; the stage-2 cartridge's
plain liner tube (Z 136–196 mm, no structure) is trimmed to the housing face.

| Check | F0 as built | F1 hinge at the canonical root |
|---|---|---|
| **Statics and dynamics** | Panel 1. Design load (full throttle, V_NE 87 kt, constant-thrust fan, `docs/NOZZLE_64MM_LOAD_STUDY.md`): hinge moment 4.20 lbf·in (0.475 N·m); gas at the ring ear 1.72 lbf (7.6 N); hold × 1.5 = 3.25 lbf (14.5 N), so the CM07 needs 327 N per N·m at closed; cam pin 1.71 lbf (7.6 N) per flap; flap root 318 psi (2.2 MPa). | Same 1-D model, calibrated to the measured F0 (factor 0.91–0.95). Hinge moment **7.03 lbf·in (0.794 N·m), × 1.67**; gas at the ear **2.20 lbf (9.8 N), × 1.28** (the flatter cam recovers part of the longer flap's moment); hold × 1.5 = 3.98 lbf (17.7 N), needs **401 N per N·m**; cam pin 2.86 lbf (12.7 N); root 531 psi (3.7 MPa) against 12,180 psi (84 MPa) PA CF. |
| **Function** | Panel 2. Exit 75 % / 105 % on the flow surface (met, load study rev 2). Convergence half-angle 12.9° closed. | Exit 75 % / 105 % met by construction; gentler convergence (9.9° closed). The motor-2 can tail (Z 176.9 mm) sits 0.07 in (1.6 mm) aft of the hinge, inside the petal zone: the pod's R11 fit-gate assert (`EDF2_Z_EXIT <= NOZZLE_RING_Z`) has to be restated, since the can stays 0.69 in (17.6 mm) inside the petals' inner face. Nozzle still slides off aft under the dorsal cowl tongue (housing OD 3.35 in (85.2 mm) under a tongue of outer radius 1.85–1.89 in (47–48 mm)). |
| **Structural integrity** | Today's ring + housing stack is 0.417 in (10.6 mm) radial outside the bore. | Panel 3. At the new station the canonical skin leaves **0.298 in (7.6 mm)** from the bore to the outer mould line at its tightest (r 1.558 in / 39.58 mm, az 345°). Today's stack does not fit inside it. With the 0.079 in (2.0 mm) minimum walls (`AGENTS.md` §7) no stack fits fully inside canon there; a compact ring and housing reduces the proud band but does not remove it (estimate, not modelled). Cam pin load × 1.67: pin bearing in PA CF already "requires verification". |
| **Mechanism and component interactions** | Clash check (2026-11-21, 25 stroke points): no hard clash; the CM07 issues sit at the servo, not the nozzle. | Panel 4. **A1 bay B80 overlaps the new housing zone by 0.248 in³ (4,060 mm³)** and its aft end touches the petals (0.07 mm): B80 (Z 112–182 mm) would have to end near Z 158 mm, 46 of its 70 mm board run, or be re-sited (re-run the OD-3 optimiser with the new aft limit). A1 bay A324 ends 0.40 mm from the housing; the CM07 at today's position 0.48 mm from it (no room for a wall; the servo moves forward about 2 mm, which the A1 layout allows). The motor-2 lead slot crosses the housing (392 mm³) and is re-routed. Brief E's new home for cover screw 1 (Z 165 mm) lands in the ring zone and is re-sited. The ring ear moves to Z ≈ 6.47 in (164.3 mm), about 0.18 in (4.5 mm) aft of the servo: the drive becomes a short direct link (no long rod), re-solved from scratch; the L1 near-toggle result (641 N per N·m at closed) would give ×1.60 over the 1.5 factor against F1's 401 if a similar profile is reached. |
| **Weight and balance** | Tilting group 2.453 lbm (1,112.5 g), CG and pivot Z 4.68 in (118.9 mm), converged. Hover: pivot to open tip 5.17 in (131.2 mm); clearance +0.61 in (+15.6 mm) on the 3.0 in flight gear. | Panel 5. **−0.175 lbm (−79.5 g) per nacelle, −0.350 lbm (−159 g) AUW**: pod skin aft of the root, the housing pocket and 1.42 in (36 mm) of cartridge liner go; flaps +6.4 g. Tilting (off-axis) CG moves **−0.283 in (−7.2 mm)** *(corrected 2026-11-22 from −6.8 mm: off-axis mass basis)*: PIVOT_Z re-converges forward (or 0.190 lbm (86 g) of ballast at Z 200 mm per nacelle holds it). Hover reach 4.34 in (110.1 mm): clearance +1.45 in (+36.7 mm) on the 3.0 in flight gear. Ledger picks it up at the re-bake. |
| **Canonical shape** | Panel 6. Housing proud at 72 of 72 azimuths, up to 0.278 in (7.06 mm); petals 1.14 in (29.0 mm) past the canonical tail. | Hinge on the canonical root; open petals end 0.03 in (0.7 mm) past the canonical tail. Housing proud at 26 of 72 azimuths, up to 0.119 in (3.02 mm), around az 345° and the ventral side (less with a compact stack). The axisymmetric petals sit inside the non-round canonical petal skin; matching it exactly would need a shaped outer fairing on each flap (not evaluated). |

### F1-B — the bellcrank drive for F1 (2026-11-22)

![F1-B drive](figures/nozzle64_f1_drive.png)

**Reproduce:** `/usr/bin/python3 tools/nozzle64_f1_drive.py` (re-solves and re-checks the design; exits
2 on any failed check).

**Why a bellcrank and not a gear.** A gear is a fixed ratio: the CM07's 120° over the ring's 23.75°
caps it at 5.05:1, about 130 N at the ear per N·m, against the 401 N per N·m the CM07 needs to hold
the closed F1 nozzle on its continuous rating. A meshed gear also holds the ring if the servo seizes,
which breaks the KTD3 fail-open. A bellcrank phased near toggle reaches the hold torque and keeps
the push-only rod into the ring's open cup.

**F1-B** (chosen from a two-stage search and a penalised hill climb; constants in the tool):

| | |
|---|---|
| Chain | CM07 → 0.296 in (7.5 mm) horn → 0.548 in (13.9 mm) link → bellcrank on a radial Ø2 pin at az 268.2°, Z 5.75 in (146.0 mm), r 1.673 in (42.5 mm); input arm 0.426 in (10.8 mm), output arm 0.387 in (9.8 mm) → 0.647 in (16.4 mm) push rod → ring ear ball (Z 164.25 mm) |
| Servo | shaft at az 275.9°, Z 5.41 in (137.35 mm): **0.71 in (17.9 mm) forward of today's**; aft face 0.72 in (18.4 mm) ahead of the nozzle housing |
| Stroke | servo 114.9° of the CM07's 120°; bellcrank 88.2°; monotonic |
| Advantage at the ear | 736 N per N·m closed, 51 open (virtual work) |
| Continuous margin over × 1.5 | **closed × 1.83** (× 1.66 on the coarser search grid), **open × 2.46**; holds continuously for the last 1.2° of ring travel, a 26° servo window round the closed command |
| 6.0 V stall margin over × 1.5 | **× 1.70** at the worst point |
| Mid-stroke | short-time duty (worst × 0.43 of continuous); the firmware dwell limit stands |
| Dead-centre margins | output arm 20.1°, input arm 28.0°, horn 24.2°; push rod at most 57° off the ear's tangent |
| Forces at closed, design load | ear push 2.65 lbf (11.8 N), rod 3.28 lbf (14.6 N), link 1.03 lbf (4.6 N), servo 2.3 ozf·in (16 mN·m); peak link 2.18 lbf (9.7 N) mid-stroke |
| Envelope | inside the skin and cover with ≥ 0.124 in (3.15 mm) margin, outside the 36.4 mm pocket floor, forward of the housing face; only the rod enters the ear window |

**Mesh verification** (F1 assembly, 25 stroke points, hardware-size parts: Ø4.6 mm ball links,
Ø4.2 mm bellcrank arms, Ø6 mm horn hub, Ø1.6 mm link, Ø2.0 mm rod):

- **No clash with anything that stays.** Every drive part stays inside the outer mould line.
- **Retires with A1:** the horn and link sweep the as-built ESC bay at az 248° (34 and 7 mm³). That
  bay is replaced by the A1 four-bay layout; F1-B clears every A1 bay by ≥ 6 mm.
- **Re-cut:** the ring's rod-clearance cut moves to the new rod path (0.4 mm³ against today's cut);
  the pod's servo pocket, drive sweep and cover opening move forward with the servo (the CM07 at its
  new position overlaps 2,921 mm³ of today's pod, inside the skin).
- **Tight, to confirm on hardware:** the horn-end ball link rides 0.41 mm over the CM07 case top
  (set by the real horn's standoff); the bellcrank passes the case at 1.04 mm.
- **Next, per the owner:** the relocated CM07 sits 0.72 mm from the motor-2 lead slot and over
  cover screw 1 (both being re-sited); then the A1 bay B80 clash.

**Still unverified.** F1 loads are the calibrated ratio estimate (the rendered-flap load run is
pending); real CM07 horn geometry and standoff; pin bearing in PA CF at the 14.6 N rod load; the
drive is not yet built into `nozzle_servo_linkage_64.py` / the SCAD (WBS NAC-64-SERVO-F1B).

**F1 × A1, the B80 clash (2026-11-22).** Re-running the OD-3 optimiser (`tools/esc80_cooptimize.py
tools/esc70_design_f1.json`) with F1's aft limit (bays and harness loops end at Z 6.23 in /
158.25 mm, 2 mm ahead of the housing face) and the servo keep-out moved forward with F1-B: **the
70 A ESC no longer fits.** ESC A is 0.563 in (14.3 mm) short (logic board; its power board is
4.7 mm short), ESC B 1.013 in (25.7 mm) short (logic board, a bay only 0.472 in (12.0 mm) long between
the pivot keep-out and the housing); today's limit gives +3.2 / +18.1 mm. Letting the bays run
forward to Z 60 mm recovers ESC A to −4.7 mm but not ESC B (−25.7 mm). **Owner decision
(2026-11-22): option 2, a shorter 70 A board**; the space requirement is raised as
Stab-Rabbit-coding/Open-Secure-ESC issue #23. The motor-2 lead slot follows ESC B: its vane and slot move to the ESC-B bay azimuth under
A1 anyway, and under F1 the slot ends at the new pocket face, Z 160.25 mm.

**Forward room, with the pivot at the CG (2026-11-22, owner direction).** `tools/esc_f1_pivot_iter.py`
runs the bay optimiser and the off-axis CG to a fixed point. The pivot stays at the CG, and the
pivot-tied keep-outs (the inboard trunnion keep-out, 25.3 mm aft of the pivot, and the outboard nav
channel, 2.3 mm forward of it) move with it.

| Forward limit | Converged pivot | ESC A margin | ESC B margin | Hotter ESC, est. |
|---|---|---|---|---|
| today's, Z 75.85 mm | Z 4.338 in (110.19 mm) | −14.3 mm (logic) | −15.7 mm (logic) | 173.3 °F (78.5 °C) |
| Z 47.9 mm web (aft face Z 49.41) | **Z 4.320 in (109.73 mm)** | **−0.94 mm (logic)**; power +3.3 | **−15.7 mm (logic)**; power +14.8 | 164.8 °F (73.8 °C) |

*Corrected 2026-11-22 (code review): the first run of this table started from an F1 pivot of
112.10 mm, which mixed the total mass with the off-axis CG. The pivot is the CG of the off-axis mass
only; on that basis F1 alone moves it to 111.68 mm (−7.18 mm, not −6.76). The values above are the
re-run on the corrected basis. Full option comparison: brief G.*

**Per ESC** at the converged forward case (fitted board area per face, against 2,802 mm² per face needed):

- **ESC A:** 2,883 mm², +81. It fits if some logic area moves to the power board.
- **ESC B:** 2,773 mm², −29 (1.0 % short).

The shortfall is now mostly partitioning. B's logic bay sits between the trunnion keep-out and the
housing and cannot grow forward.

**What the pivot move costs:**

- **Size:** the pivot moves −0.360 in (−9.1 mm) from today: F1's −7.18 mm plus −1.95 mm from the
  ESCs moving forward.
- **Hover:** reach from the pivot to the open tip is 4.413 in (112.1 mm). Ground clearance on the
  3.0 in flight gear is +1.37 in (+34.8 mm) (today +0.61 in).
- **What moves with it:** the trunnion, the cavity trunnion bore and the nav channel end, all
  through the single-sourced PIVOT_Z (PIVOT-RC procedure and a hull re-bake).
- **Checks to re-run:** the tilt-sweep clearances and the OD-17 fairing, with the nacelle sitting
  9.1 mm further aft on the wing. The 10 AWG disconnect bay stays clear of the trunnion.

**What F1 changes, if chosen** (each is a work item, none is done):

1. `nacelle_nozzle_iris_64mm.scad`: flap length 46.6 mm; cam re-derived for the 9.93° / −1.97°
   schedule over the same 23.75° ring stroke.
2. `nacelle_64_scale.scad` `P64_Z_NOZ` 199.13 → 160.25 mm; pod nozzle pocket, dorsal tongue and
   R11 assert reworked; stage-2 cartridge liner trimmed to the housing face.
3. Nozzle drive re-solved for the ear at Z ≈ 164 mm (short direct link), CM07 pocket moved forward
   about 2 mm, cover screw 1 re-sited, motor-2 lead slot re-routed.
4. A1 bay B80 re-sited or shortened (OD-3 optimiser re-run with Z_MAX ≈ 158 mm), A324 checked for a
   2.0 mm wall to the housing.
5. PIVOT_Z re-converged (−7.2 mm; −9.1 mm with the ESC bays forward, brief G) with the tilt-joint gates; hull re-bake; AUW ledger.
6. Load study and servo margins re-run on the rendered F1 flaps (replacing the ratio estimate).

**Decision (owner, 2026-11-22): F1.** Owner direction with it: add a bellcrank (or gear) to the servo
linkage for more mechanical advantage; design the bellcrank first, then settle the A1 bay B80 and
motor-2 lead-slot clashes.

**Recommendation: F1**, as the owner directed, built in the order above. It puts the hinge on the
canonical root and the tail on the canonical tail, removes 0.350 lbm (159 g) from the aircraft and
gives 0.83 in (21.1 mm) more hover ground clearance. Its costs are a 28 % higher closed gas load at
the ear, a drive and pocket rework, and a conflict with A1's bay B80 that has to be resolved before
the bays are built.

**Still unverified.** F1 loads are a ratio estimate on an idealised flat flap (calibrated to F0),
not rendered flaps; flap and module masses are scaled, not rendered; the A1 bay envelopes are
optimiser outlines, not boards; the B80 re-site is not run; the drive at the new station is not
solved; pin bearing in PA CF; CFD of the longer petal zone with the motor tail inside it.

---

## Brief G — 70 A ESC fit and the tilt pivot under F1 (2026-11-22)

> **Note** — The ESC bay numbers in this brief (and in brief A's OD-3 layout and Open-Secure-ESC
> issue #23) were computed with a skin model that read the ventral skin as the dorsal one
> (WBS NAC-64-ESC-SKIN-RAY, found 2026-11-22). With the skin corrected, no bay of the 70 A
> design fits in the ventral half of the pod, where ESC B's bays sit. The G1 decision stands
> for the pivot rule, but its board areas are **invalid** until the bays are re-planned. Do not
> build or lay out a board to these envelopes.

**Question for the owner.** Under F1 the pod ends at the new housing face (Z 160.25 mm), so the
OD-3 bays (A1) lose their aft end and the 70 A ESC does not fit. Where do the bays go, and what
does the pivot do? The pivot is an output: it is the CG of the off-axis mass, so moving the ESCs
moves the pivot, and the pivot-tied keep-outs (inboard trunnion, outboard nav channel) move with it.

**Checked by** (owner direction 2026-11-22): `/ce-code-review` on the F1 tools, plus the
statics-and-dynamics, aeronautical-engineering, 3d-print-design and openscad skills. The review
found that brief F's F1 CG used the total mass against the off-axis CG; the corrected F1 pivot is
Z 111.68 mm (−7.18 mm), and every number below uses the corrected basis.

![Brief G six checks](figures/brief_g_esc_pivot.png)

*Figure: `tools/brief_g_esc_pivot_fig.py`; numbers from `tools/esc_f1_pivot_iter.py`,
`tools/nozzle64_hinge_root_brief.py --json` and `tools/nozzle64_f1_drive.py`. Analytical,
unreviewed.*

**Options.**

- **G1:** move the bays forward to the Z 47.9 mm web (aft face Z 49.41 mm). The pivot re-converges
  to **Z 4.320 in (109.73 mm)**, −0.360 in (−9.1 mm) from today. The ESC board is re-partitioned
  through Open-Secure-ESC issue #23.
- **G2:** keep today's forward limit (aft face of the Z 74.3 mm web, Z 75.85 mm). The pivot
  converges at Z 4.338 in (110.19 mm). The board must shrink much more.
- **G3:** hold the pivot at today's Z 4.68 in (118.86 mm) with ballast. This takes at least 0.190 lbm
  (86 g) per nacelle at Z 200 mm, +0.38 lbm (172 g) AUW. The bays are run forward as in G1.

| Check | G1 forward to the Z 47.9 web | G2 today's forward limit | G3 hold the pivot with ballast |
|---|---|---|---|
| **Statics and dynamics** (panel 1) | The weight acts at the pivot by construction: zero tilt moment in hover. The F1-B chain loads are unchanged by G (see the drive checks below). | Same. | Same. The ballast puts 172 g more weight on the tilt bearings and the wing. |
| **Function** (panel 2): ESC logic-section length margin | ESC A −0.94 mm, ESC B −15.7 mm. Per ESC (per face): A +81 mm², B −29 mm² (1.0 % short). This is a partitioning fix. Hotter ESC 164.8 °F (73.8 °C). | ESC A −14.3 mm, ESC B −15.7 mm. Per ESC −373 / −480 mm². This needs a much smaller board. 173.3 °F (78.5 °C). | ESC A −4.7 mm, ESC B −25.7 mm. The keep-outs stay aft, so the bays are **worse** than in G1. |
| **Structural integrity** (panel 3) | Same F1 / F1-B parts for all three options. Two walls fail the 0.079 in (2.0 mm) SLS PA CF minimum (`AGENTS.md` §7). The bellcrank bosses are 1.1–1.5 mm: make them Ø6 mm. The CM07 pocket-to-liner wall is 1.33 mm: move the pocket 0.7 mm outboard (OML clearance not yet checked), or carry the liner as the wall and get an engineering waiver. The flaps (2.5 mm) pass. | Same. | Same. Add a ballast pocket. |
| **Mechanism and component interactions** (panel 4) | B80 × F1 housing (2,938 mm³) and the lead slot × housing (411 mm³) clear once the bays and the slot move forward (task NAC-64-NOZ-ROOT-ESC). Still open for every option: F1 flaps × unison ring, 81–115 mm³, so the cam must be re-derived for F1. Also open: flaps × throat, 1,717–1,875 mm³ (the existing TABBOSS item). The trunnion, cavity bore and nav channel move with PIVOT_Z, so re-run the tilt sweep (−5…+135°). | Same; the bays move less. | Keep-outs unchanged, but the ballast pocket at Z 200 must clear the CM07, the bellcrank and the motor-2 leads (not checked). |
| **Weight and balance** (panel 5) | −0.175 lbm (−79.5 g) per nacelle and −0.350 lbm (−159 g) AUW from F1. The ESCs moving forward add no mass. Pivot −9.1 mm. Hover reach 4.41 in (112.1 mm). Clearance on the 3.0 in flight gear +1.37 in (+34.8 mm) (today +0.61 in). | Pivot −8.7 mm; clearance +1.39 in (+35.2 mm). | Pivot unchanged; clearance +1.73 in (+43.9 mm). F1's AUW saving is all but erased (−159 + 172 = +13 g). |
| **Canonical shape** (panel 6) | Nacelle OML is the F1 shell, unchanged. The pivot is fixed on the wing spar, so the nacelle sits 0.36 in (9.1 mm) further aft relative to the wing; check against the canonical placement (REQUIRES VERIFICATION). The OD-17 fairing re-check is part of this. | 0.34 in (8.7 mm) aft. | No change. |

**The F1 / F1-B checks behind the table.** These are the same for every G option.

- **Statics:**
  - A free-body equilibrium solve of the chain matches virtual work within 0.2 % mid-stroke.
  - At the closed end, virtual work overstates the servo torque by about 13 % (14.2 against
    16.1 mN·m), so the published closed margin is conservative.
  - The link is in tension at every position.
  - The rod is at most 3.28 lbf (14.6 N) in compression. That is far below its Euler limit of
    about 1,280 lbf (5.7 kN) for Ø0.079 in (2 mm) steel, 0.65 in (16.4 mm) long.
  - The bellcrank pin peak is 4.33 lbf (19.3 N), about 465 psi (3.2 MPa) bearing. The PA CF bearing
    allowable is not in `allowables.json` (requires verification).
- **Aeronautical:**
  - Closed exit at M 0.445 (295 kt): the 1-D incompressible model under-reads the gas load by
    4.6–5.1 %.
  - With that correction the F1 gas load at the ear is about 2.32 lbf (10.3 N).
  - The F1-B continuous margin over ×1.5 is then about 1.74 closed (about 1.97 by the equilibrium
    torque). Open stays 2.46.
  - The lateral CG (the off-axis CG's offset across the tilt axis) is not checked: the roll-up
    carries axial stations only.
- **3-D print:**
  - The walls are as in the Structural row.
  - The horn ball link clears the CM07 case by 0.41 mm, below the 0.5 mm SLS clearance. These are
    bought parts; confirm on hardware.
  - State the flap print orientation and a warp allowance in the build guide.
- **OpenSCAD:**
  - `nacelle_nozzle_iris_64mm.scad` builds F1 at FLAP_LENGTH 46.6 mm. The asserts pass and the PHI
    solve echoes 9.93° / −1.97°. Meshes are watertight.
  - Single-sourced parameters to change: P64_Z_NOZ, then PIVOT_Z_64 (after this decision).
  - P64_Z_NOZ consumers: edf_motor_mount, nacelle_64_scale, nozzle_servo, servo_options_context, the
    pod SCAD, and five tools.

**Decision (owner, 2026-11-22): G1**, with Open-Secure-ESC issue #23 updated to the G1 envelope.

**Recommendation: G1.** It gives the most ESC room: B's shortfall falls to 1.0 % of board area,
which is a partitioning job for issue #23 rather than a new board. It keeps all of F1's mass saving.
Its hover clearance is within 0.02 in (0.4 mm) of G2's. G3 costs 172 g and fits the ESCs **worse**,
because holding the pivot aft also holds the trunnion keep-out aft. G2 needs a board about 15 %
smaller for the same pivot move.

**G1 work items** (tracked in `airframe/wings-nacelles/WBS.md` NAC-64-NOZ-ROOT-ESC; none is done):

1. ~~Update issue #23 with the G1 envelope~~ — done 2026-11-22: per face, ESC A 2,883 mm² and ESC B
   2,773 mm² fitted, against 2,802 mm² needed. ESC B's logic section is the constraint.
2. Re-site the motor-2 lead slot to the ESC-B bay azimuth, ending at Z 160.25 mm. Re-check B80.
3. PIVOT_Z_64 → 109.73 mm through the PIVOT-RC procedure. Hull re-bake, tilt-sweep and OD-17
   re-checks, and the AUW ledger.
4. F1-B fixes from the review: Ø6 mm bellcrank bosses, the pocket wall, and the cam re-derived to
   clear the ring.
5. A lateral-CG check added to the roll-up.

**Still unverified.**

- The ESC bays are optimiser envelopes, not boards.
- The cover mass is moved, not re-sized.
- The gas load is a 1-D model, calibrated to F0, with a compressibility correction.
- The PA CF pin bearing allowable.
- The canonical nacelle-to-wing placement after the pivot move.
- The lateral CG.
- The output-arm dead-centre margin is 20.08° against a 20.0° gate.

---

## Brief H — The 70 A ESC on the corrected skin (2026-11-22)

**Question for the owner.** With the skin read correctly (WBS NAC-64-ESC-SKIN-RAY), the 70 A ESC
does not fit inside the canonical 64 mm pod. ESC B's two bays sit in the ventral half, where the skin
is only r 1.57–1.73 in (40–44 mm). A board panel needs r ≥ 1.85 in (46.9 mm) at its corner. How
should the ESCs be housed?

**How the options were measured.**

- **Inside the skin:** the bay optimiser (`tools/esc80_cooptimize.py`, `tools/esc70_design_f1.json`)
  was re-run on the corrected skin with the G1 keep-outs (pivot Z 109.73 mm). Variants tried:
  - two bays per ESC, as G1;
  - one bay per ESC;
  - wider panels;
  - narrower 16/12 mm panels.
- **Blister:** the height a blister needs was measured from the G1 board panels against the
  corrected skin.
- **As-built covers:** the published cover meshes were measured against the scaled canonical OML.
- **Air load:** taken at V_NE 87 kt (`current-specification/flight_limits.json`, REF-FAA-002
  §107.51).

![Brief H six checks](figures/brief_h_esc_skin.png)

*Figure: `tools/brief_h_esc_skin_fig.py`. Analytical, unreviewed.*

![Brief H X-ray: canon, H1, H2, H3](figures/brief_h_xray.png)

*X-ray, owner request 2026-11-22: the canonical skin translucent, with the G1 (or H2) boards, the
duct and stage-2 cartridge, the aft motor, the F1 nozzle, the CM07 and the F1-B drive. Red is board
through the canonical skin; orange is the H1 blister or the H3 grown skin; magenta is a clash.
Measured on the meshes:*

- *Canon: 0.200 in³ (3,284 mm³) of board through the skin.*
- *H1: blisters 0.676 in³ (11,077 mm³), at most 0.22 in (5.5 mm) proud on the mesh (the grid
  estimate above is 6.2 mm), with no board left outside.*
- *H2: no departure, but 32 / 57 % of the board area.*
- *H3: 39.6 in³ (648,683 mm³) of grown skin.*
- *Clash in every G1 option: ESC B's logic board against a stage-2 cartridge feature, 0.0012 in³
  (19.1 mm³) at Z 135–157 mm; to re-site. H2: 0.0004 in³ (7.3 mm³).*

*The renders come from the session's assembly meshes (scratch), not from a committed tool.*

**Options.**

- **H1:** keep the G1 bays and pivot and give ESC B's two bays a ventral blister,
  0.10–0.24 in (2.6–6.2 mm) proud. Trim the few corners of ESC A's panels that touch the skin.
- **H2:** keep inside the canonical skin and shrink the ESC. The best layout found fits 32 % (ESC A)
  and 57 % (ESC B) of the board area per face. The boards would run at about 270 °F (132 °C), past
  the 185 °F (85 °C) thermal cut-back.
- **H3:** grow the nacelle so the skin clears the G1 bays with its 1.9 mm wall. That takes radial
  ×1.22 on top of today's ×1.06, about ×1.29 if the scale is uniform. This was measured on the
  meshes (X-ray below); it replaces the first estimate of ×1.22 overall.
- **H4:** move the ESCs off the tilting nacelle, into the wing root or the fuselage, and run the
  phase leads across the tilt joint. This needs its own study.

| Check | H1 G1 bays + blister | H2 inside the skin | H3 bigger nacelle | H4 ESCs off the pod |
|---|---|---|---|---|
| **Statics and dynamics** (panel 1) | Suction on the largest cover at V_NE: q 0.178 psi (1.23 kPa), Cp −1 (ASSUMED), ×1.5 → 0.85 lbf (3.8 N), reacted by the cover screws. Drag of a 0.24 in blister at 87 kt is negligible (about 0.02 lbf / 0.08 N each, Cd 0.3 ASSUMED). | Same covers, flush. | Pod loads grow with size; tilt-joint moments re-run. | 12 phase leads (2 motors × 3, both nacelles) cross the tilt joint and flex through −5…+135° on every tilt cycle. |
| **Function** (panel 2) | ESC A 103 %, ESC B 99 % of the area needed per face, as in G1. ESC B's 1 % is a partitioning fix (issue #23). Board 165 °F (74 °C). | 32 / 57 % at best. Does not fit. | Expected to fit as H1 does (not run). | Fits wherever the new bay is put (not designed). |
| **Structural integrity** (panel 3) | Blister walls 1.5 mm (SLS material study, non-load-bearing cover; was 2.0 mm, §7 fallback); the cover seats move out with the blister. | — | All walls scale; the pod needs re-checking. | Pod bays closed; a new bay elsewhere. |
| **Mechanism and component interactions** (panel 4) | The G1 lead-slot plan stands: motor 2's slot goes into ESC B's power bay. The blister must clear the ground on landing and in hover (belly; not yet checked). | — | Everything that references pod stations moves. | Tilt-joint harness: bend radius, wear and cycle life (OD-17 route already carries 10 AWG). |
| **Weight and balance** (panel 5) | About +0.004–0.009 lbm (2–4 g) per nacelle (ESTIMATE); pivot moves < 0.1 mm. | — | Pod skin mass about +65 % (area ~ scale², ×1.29/×1.06); pivot and hover reach re-converge. | −0.21 lbm (−95 g) per nacelle from the tilting group; the pivot moves forward. |
| **Canonical shape** (panel 6) | Two belly blisters per nacelle, departing from REF-CAD-003. They are smaller than the bulge the as-built ventral ESC cover already has: up to 0.45 in (11.5 mm), which the faulty skin model hid. | None. | Silhouette kept, size grows. | None on the nacelle. |

**Decision (owner, 2026-11-22): H1.** Owner direction with it: use the QMx blueprints (REF-CAD-003)
and the Nick Henning renders (REF-CAD-002) to make the blister look canonical.

**H1 canonical styling (2026-11-22).**

![H1 ESC housing styled to the canonical nacelle](figures/h1_esc_housing_canonical.png)

The styling takes its cues from two canonical sources, used for internal reference only:

- **QMx blueprints (REF-CAD-003):** Sheet 5, the ventral surface plan view, and Sheet 3, the stern
  elevation. The nacelle mid-body carries raised rectangular machinery housings standing off the
  round body ("Cooling Drive", "Engine Locking Clamp").
- **Nick Henning engine renders (REF-CAD-002):** the cowl is built from overlapping plates with
  stepped lips, panel lines and small louvre groups.

Each of ESC B's bays is covered by a faceted housing:

- its two outer faces run parallel to the hinged power and logic board panels, at the 1.9 mm wall;
- 45° side chamfers, a 30° fairing ramp forward and a 60° aft face;
- the logic housing is square-cut at Z 159.3 mm, where it abuts the F1 nozzle housing (concept;
  the generator keeps 159.3 mm with a full 1.9 mm aft wall, see the update below);
- panel-line grooves every 0.79 in (20 mm), lined up with the canonical rib band;
- four louvres, 0.10 × 0.37 in (2.5 × 9.5 mm), on the power face. They are the ESC cooling outlets,
  with the same 0.147 in² (95 mm²) as the design's four Ø5.5 mm bleed holes.

Measured on the meshes:

- 0.936 in³ (15,332 mm³) outside the canonical skin;
- at most 0.27 in (6.9 mm) proud, against 0.22 in (5.5 mm) for the plain blister: a constant-height
  plate is the cost of the canonical look;
- Z 58–159 mm;
- no clash with the duct and cartridge, motor, F1 nozzle, ring, petals, CM07, F1-B drive or servo
  cover;
- ESC B's boards fully covered;
- ESC A's panel corners still 0.014 in³ (232 mm³) outside the skin, to be trimmed (not housed).

Still to verify:

- the louvre position in the thermal model;
- ground clearance on the belly;
- the cover seats and screws.

**Update 2026-11-22 (owner: "make it so"):** the housing is now generated in the repo by
`tools/nacelle64_esc_housing.py` (with tests).

- **Plate:** 0.059 in (1.5 mm) plus 0.016 in (0.4 mm) clearance, from the SLS material study
  (owner direction 2026-11-22: "use the thicknesses derived from the material studies"):
  `docs/SLS_MIN_WALL_THICKNESS.md` (OD-25 option A, AGENTS.md §7) via `tools/sls_min_wall.py`,
  non-load-bearing free-standing PA CF, orientation not fixed, at the widest face span
  0.82 in (20.8 mm). The handling load needs 0.93 mm (rupture) / 1.01 mm (deflection), so the
  study's 1.5 mm process floor governs -- the bay design's 1.5 mm cover. (A 2.0 mm plate was used
  briefly on 22 Nov from §7's fallback for an unstated category; withdrawn.)
- **Size:** 1.083 in³ (17,748 mm³), at most 0.27 in (6.8 mm) proud, Z 2.26–6.27 in (57.3–159.3 mm).
  The outer plate carries the 0.45 mm panel-line depth, so it keeps the full 1.5 mm under a
  groove; the logic housing has a full aft wall; no groove crosses a louvre.
- **Clashes:** none. The nearest approach is 0.037 in (0.94 mm) to the F1 nozzle housing and
  unison ring.
- **Mass:** about 11.0 g as a 1.5 mm shell (ESTIMATE). The housings replace ESC B's two covers.

With the hollow-cavity fix (NAC-64-HOLLOW-SKIN), the as-built tilting group is 1,144.6 g, with its
CG at Z 118.23 mm. **The H1 pivot is Z 109.25 mm** (1.5 mm study plate; 109.30 with a 2.0 mm shell), against G1's 109.73 on the pre-fix pod; the
same tool reproduces 109.70 on the pre-fix basis. Pod SCAD integration waits for the G1 bays to
be built (S4).

**Recommendation: H1.** It keeps everything already decided: the G1 bays and pivot, the lead-slot
plan, and issue #23's envelope (now with the blister stated as a condition). Its shape cost is
smaller than the bulge the as-built pod already has. H2 cannot fit or cool the 70 A ESC. H3 changes
the whole nacelle to fix one local problem. H4 trades a bay problem for a tilt-joint harness problem
that needs its own study.

**If H1 is chosen** (each is a work item, none is done):

1. Design the blisters: G1 ESC B bays (port 78° and 136°), 1.5 mm walls (SLS study), faired leading and trailing
   edges. Trim ESC A's panel corners.
2. Fix the hollow cavity first (NAC-64-HOLLOW-SKIN). Then re-export the pods, re-run the mass
   roll-up and the pivot fixed point, and re-issue issue #23's envelope with the blister condition.
3. Re-site the motor-2 lead slot into ESC B's power bay (the paused task).
4. Ground-clearance and tilt-sweep check of the blisters.

**Still unverified.**

- The H3 scale factor is an estimate, and H4 is not studied.
- The blister mass is an estimate.
- The cover Cp is assumed.
- The thermal figures are from the aspirated-lane bay model.
- The as-built cover bulge was measured on meshes only.

---

## Brief I — Close the OD-17 wire-channel skin breach (2026-11-23)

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

**Question.** How should the inboard skin over the four OD-17 10 AWG feed-wire channels be closed?

**Trigger.** WBS NAC-64-OD17-BREACH (found 2026-11-22, S4.3): the channels drawn in S2 (OD-17 option D,
owner 2026-11-11) break through the 64 mm pod's inboard skin near Z 3.2–3.4 in (82–86 mm). The S2 exit
check proved bend radius and duct clearance but never the skin.

**If nothing is decided.** At the decided pivot the ESC A + feed runs 0.29 in (7.4 mm) through open
air in a socket in the canonical shell, and ESC B − runs under 0.021 in (0.54 mm) of skin beside the
disconnect bay. CAUTION: chafe or airflow damage to the feed insulation can short a fan's power
(aircraft loss; a WARNING only if people are under the hover).

**Bound by.** OD-17 option D and its channel paths (owner 2026-11-11); the H1 pivot at Z 4.302 in
(109.27 mm) (owner 2026-11-22, built at S4.5); OD-25 option A SLS wall rule
(`docs/SLS_MIN_WALL_THICKNESS.md`, owner 2026-11-11) and the owner's 2026-11-22 direction to use the
material study's thicknesses.

**Bottom line.** Recommend **X3: fill the vestigial socket in the canonical shell back to its
neighbours' contour, plus a continuous pad over ESC B − from Z 68.1 to 81 mm**. Every channel then has
at least the study's 0.059 in (1.5 mm) floor. It costs about 0.002 lbm (0.9 g) per nacelle, with the
fill box as an upper bound of 1.1 g, and departs at most 0.038 in (0.96 mm) outward along one
0.42 in (10.5 mm) wide, 0.50 in (12.7 mm) long strip. Re-issued 2026-11-23 after two adversarial review cycles: cycle 1 verdict
"does not stand", cycle 2 "stands with changes" (see below).

### What we measured

`tools/brief_od17_breach_fig.py` samples each wire's drawn path (`nacelle64_optD_concept.pod_side_path`,
the path the SCAD cuts) every ~0.1 in, on renders with the cavity and the channels removed. At each
sample it first tests whether the channel centre is inside the pod (**containment**); if not, the
channel runs in air and the skin is reported negative. Otherwise the skin is the distance from the
channel's outer edge to the **first** outward surface crossing. Only the bend chamber and the SCAD
disconnect bay (Z 54.1–68.1 mm, `ESC_DISC_Z` ± `ESC_DISC_H`/2) are left out.

The first issue of this brief used the **outermost** hit and left out everything below r 40 mm as "the
bay mouth (Z 65–77)". That hid the socket below. The reviewer caught it (finding 1).

![Skin over each channel, today's and the decided pivot](figures/brief_od17_breach_skin.png)

| Wire (Y at Z 74) | Min skin, pivot 4.654 in (118.2 mm) | Min skin, H1 pivot 4.302 in (109.27 mm) | Open length at H1 |
| --- | --- | --- | --- |
| ESC A + (Y −3.7 mm) | open, −0.275 in (−6.98 mm) in the socket | open, −0.275 in (−6.98 mm) at Z 75.5 | 0.29 in (7.4 mm) |
| ESC B + (Y +3.7 mm) | 0.056 in (1.41 mm) | 0.068 in (1.72 mm) | 0 |
| ESC A − (Y −9.5 mm) | 0.026 in (0.65 mm) | 0.066 in (1.67 mm) | 0 |
| ESC B − (Y +9.5 mm) | open, −0.041 in (−1.04 mm) at Z 83.6 | **0.021 in (0.54 mm)** at Z 70.0 | 0 |

**The socket.** The canonical imported shell (`nacelle_shell_imported()` on its own, clipped to the
region) has a rectangular socket on the inboard face. It spans Y −6.5 to +2.5 mm and Z 69–77.5 mm,
with its floor at X 37.3–37.9 mm; the surrounding face is at X 47.3–47.6 mm. Cycle 2 confirmed it on
the raw `eng_left_shell24_50mm_repaired.stl` and found the right shell has the same socket, to within
0.3 mm. Only the "repaired" STL exists, so whether the repair made the socket is not known. None of our cuts makes it. Rendering every
subtractive module alone in that box gave empty geometry for all but `hollow_cavity()`, which is
removed from the measured render. It is a second vestigial feature like the boss socket that
`smooth_boss_fill()` already fills at Z 87–101 (Rev R2). Only ESC A + passes through it. The other
three wires pass beside it, on solid skin.

**The 0.54 vs 1.59 mm cross-check (finding 2).** 0.54 mm is real. It is the ESC B − skin at Z 69–70,
where the wire leaves the bay lip. The containment method and the first method agree on it, and the
coarse exploratory run that read 1.59 mm stepped over it. It is not on the socket edge: ESC B − is at
Y +9.5 mm, outside the socket's Y −6.5 to +2.5.

![Inboard face, X-ray, decided pivot: channels in red from the spar mouth (top) to the four bay studs (bottom)](figures/brief_od17_breach_xray.png)

**What the material study asks of this skin.** Over the channel the skin spans 0.256 in (6.5 mm). The
study's handling load (10 lbf (44.5 N) on a 0.25 in radius) needs 0.028 in (0.72 mm) to avoid rupture
and 0.018 in (0.46 mm) for deflection as a non-load-bearing panel. As load-bearing it needs 0.035 in
(0.88 mm) and 0.018 in (0.46 mm). Both come from `tools/sls_min_wall.py`, for any print orientation.
The study's 0.059 in (1.5 mm) process floor governs either way and is this brief's target. If the
owner classes this skin as load-bearing, the study's stiffness-parity rule applies on top: 0.110 in
(2.8 mm) in any orientation, or 0.079 in (2.0 mm) with XY fixed.

### Options

- **X0. Accept the decided pivot move only.** No geometry change beyond S4.5.
- **X1. Local pad over every channel, no fill.** Thicken the skin outward to 1.5 mm over each channel.
  Over the socket this means a pad standing up to 0.33 in (8.5 mm) proud. Kept only to show why the
  fill is needed.
- **X2. Service slot with a flush cover.** Open the channel run from Z 66 to 82 mm and close it with a
  1.5 mm flush cover and two screws, built like the ESC covers. The cover also gives access to thread
  the 10 AWG wires through the bends.
- **X3. Fill the socket, plus a pad over ESC B −** (new; reviewer finding 7).
  - Add a `smooth_socket_fill()` beside `smooth_boss_fill()` that fills the socket to the
    neighbouring face contour. This restores the shape the canonical model was meant to have.
  - Add a continuous 0.42 in (10.5 mm) wide pad over ESC B − only, from the bay edge at Z 68.1 to
    Z 81 mm, adding up to 0.038 in (0.96 mm) of skin. Without it ESC B − is below the floor over that
    whole run: 0.54 → 0.63 → 0.81 → 1.03 → 1.27 → 0.75 mm.
- Considered and not carried:
  - **Re-routing** the fan-out to where the skin is deeper. An exploratory run found no path that
    keeps the 3 × OD bend radius and the stud landing. REQUIRES VERIFICATION.
  - **A smaller conductor.** The 44–47 A feed already sits at the 10 AWG thermal limit
    (NAC-64-FEED-THERM).

### Six checks

![Six checks](figures/brief_od17_breach_six_checks.png)

| Check | X0 accept at H1 | X1 pad, no fill | X2 service cover | X3 fill + B − pad |
| --- | --- | --- | --- | --- |
| **Statics and dynamics** | ESC A + is open. ESC B − has 0.54 mm against the 0.72 mm the 44.5 N handling load needs. **Fails.** | 1.5 mm everywhere, more than the 0.88 mm needed. **Passes.** | 1.5 mm cover; the screws carry it. **Passes.** | Measured on a boolean-filled mesh: ESC A + 1.72 mm (at Z 80.8, past the socket; 2.2–3.6 mm through it); 1.5 mm over ESC B − once padded. **Passes.** |
| **Function** | Route, bends and studs unchanged. One wire runs 7.4 mm in air. **Fails.** | Route unchanged; closed. **Passes.** | Route unchanged; adds install access to the bends. **Passes**, best for assembly. | Route unchanged; closed. **Passes.** |
| **Structural integrity** | Below the floor (0.54 mm) and open. **Fails.** | Meets the floor. The 8.5 mm pad is a thick local boss. **Passes**, but poor. | Breaks the skin for 16 mm under the junction-fairing footprint (Z ≥ 74.3 at H1). **Marginal**: no one has shown whether that skin is in the load path. | Integral; restores solid skin where the socket was. **Passes.** |
| **Mechanism and component interactions** | No change. | An 8.5 mm pad at Z 70–78 sits forward of the fairing (Z ≥ 74.3) and overlaps it in Z. **Open.** | Screw bosses must clear the channels and the bay; not yet laid out. **Open.** | The fill stops at X 46.8, short of the neighbouring face (47.3), so it adds no outward departure. The ESC B − pad starts at the bay opening edge (Z 68.1); its clearance from the bay closure and stud access is not checked. Its aft end (Z 74–81) sits inside the fairing footprint. **Open:** clash check against the bay and the fairing. |
| **Weight and balance** | 0. | +0.0017 lbm (0.76 g) per nacelle (ESTIMATE). | +0.004 lbm (1.8 g) per nacelle (ESTIMATE). | About +0.002 lbm (0.9 g) per nacelle (ESTIMATE). Upper bound 1.1 g: the 10 × 9.5 × 9.4 mm fill box plus the 88 mm³ pad, PA CF 1.11 g/cm³. CG effect nil. |
| **Canonical shape** | Keeps the socket, a canonical-model artifact. | An 8.5 mm boss on the inboard face. **Poor.** | Flush; one panel line. | The fill restores the intended face. One 10.5 mm wide, 12.7 mm long strip up to 0.96 mm proud at ESC B −. |

### Recommendation

**X3: fill the socket and pad ESC B −.**

- It closes every channel to the study's floor.
- It removes a canonical-model artifact rather than building over it. This is the treatment the
  inboard boss socket got in Rev R2.
- It departs from the outer surface by under 1 mm on one 10.5 × 12.7 mm strip.
- It costs about 1 g per nacelle and adds no part.

The margin over X2 is smaller than the first re-issue implied. X2 spans the whole thin ESC B − run,
gives access to the bends and departs nowhere. X3 wins on mass and part count.

X2 stays the fallback if threading the 10 AWG wires through the closed bends proves impractical on the
first build. X2 also fixes that threading risk.

### Adversarial review

Fresh-context reviewers, 2 cycles. Cycle 1, on the first issue (X1, a 2.0 mm pad): **does not
stand**. Cycle 2, on the re-issue (X3): **stands with changes**; the changes are made below. Cycle 3
was not run: cycle 2 kept the recommendation and corrected its pad extent.

**Strongest case against the first issue:** an open trough at Z 71–77 was hidden by the r < 40 mm
"bay mouth" exclusion, so the pad as sized did not cover the worst stretch.

| # | Challenge | Class | Response |
| --- | --- | --- | --- |
| 1 | An open trough at Z 71–77 was hidden by the mouth exclusion, and the bay mouth was misstated. | fixed | Traced to a vestigial socket in the canonical shell, not to any of our cuts. The tool now uses containment and first-crossing, and excludes only the SCAD bay (Z 54.1–68.1). X3 added. |
| 2 | The 0.54 vs 1.59 mm discrepancy: both are artifacts, and the true minimum is negative on all four wires. | partly rebutted | Only ESC A + is in the socket (Y −3.7). The other wires are at Y +3.7 and ±9.5, outside Y −6.5 to +2.5, and containment finds no open length on them. 0.54 mm on ESC B − is real; the coarse run missed it. |
| 3 | Fairing coverage aft of Z 88 was asserted, not measured. | fixed (pod) / open (wing side) | With first-crossing plus containment, no open length aft of Z 81 at H1. The pod's own collar and fairing are in the measured render. The wing-fixed fairing is not needed for closure. |
| 4 | The bottom line understated the pad (2.4 mm). | fixed | The target is now the study floor (1.5 mm, not 2.0). X3's maximum departure, 0.96 mm, is stated in the bottom line. |
| 5 | The mechanism check passed by construction (one gap only). | open | Assembled clash check of the ESC B − pad at Z 78–81 against the junction fairing at H1, at S4.5. |
| 6 | X2 was under-credited. | fixed | X2 is re-rated and kept as the fallback for the threading risk. Its load-path doubt is stated as unknown, not as a fault. |
| 7 | Missing option: fix the feature that cuts the trough. | fixed | Added as X3 and recommended. |
| 8 | Port side not measured. | open | Re-run this tool on the port render at S4.5. The socket may be mirrored differently on the other canonical shell. |
| 9 | Study walls at the 6.5 mm span. | rebutted | Reviewer re-derived 0.72 / 0.46 mm; the 1.5 mm floor governs. |
| 10 | Units given in mm only; "open at one point" wording. | fixed | Tables are imperial-first; the open length is stated. |
| C2-1 | The X3 fill override ignored Y, so ESC B − took fill credit it does not get. ESC B − is below 1.5 mm over Z 68.2–81, not in two short strips. | fixed | The tool now boolean-unions the fill box and measures the real solid. The pad is continuous over Z 68.1–81 (88 mm³). Mass restated. |
| C2-2 | The X3 fill is sound for ESC A +; the socket extents were mis-stated. | fixed | Measured, not estimated: 1.72 mm minimum on ESC A +. Extents corrected to Y −6.5..+2.5, Z 69–77.5. |
| C2-3 | ESC B − 0.54 mm is real; pad feasibility at the bay edge is unproven. | open | Lay out the pad against the bay closure and stud access at S4.5. |
| C2-4 | The socket is canonical and present on both shells (within 0.3 mm). The repair step cannot be ruled out. | fixed (shell) / open (port channel paths) | Recorded in "What we measured". |
| C2-5 | A single radial ray can over-read skin at a sloping face; minima at exclusion edges are not reported. | open | Minimum-distance check from the channel surface on the built mesh, at S4.5. |
| C2-6 | Steelman X2: it spans the whole thin run and helps threading. | fixed | The recommendation now states that the margin over X2 is small. |
| C2-7 | Pre-mortem: padding only the strips leaves ESC B − at 0.6–1.3 mm. | fixed | Same fix as C2-1. |
| C2-8 | Presentation: the 1.67 mm was misattributed; extents differed between prose and code. | fixed | The table cites ESC A + 1.72 mm; extents match the code. |

### Owner decision (2026-11-28)

**X3 chosen**, recorded as an amendment to OD-17. The fill and pad are built at S4.5 (eefc73a). The pivot move to Z 4.302 in (109.27 mm), H1,
converges after S5 (owner 2026-11-28; plan S4/S5 status).

**Skin load category: non-load-bearing.** The owner asked what loads the skin carries; the answer
below uses the statics-and-dynamics and mechanical-engineering skills.

- **Load path.** Thrust, fan weight and rotor gyroscopic loads go from the motor spider (Z 87.75) aft
  to the trunnion collar. None of them crosses the channel section at Z 68–81.
- **What does cross it:**
  - inlet-lip suction, 5.2 lbf (23.2 N): half of 10.45 lbf (46.5 N) thrust per nacelle; the lip
    share is ASSUMED as an upper bound;
  - the intake section's inertia: 0.45 lbm (202 g) at a load factor of 10 (ASSUMED), giving 4.5 lbf
    (19.8 N) of shear and 6.2 lbf·in (0.70 N·m) of bending.
- **Stress.** On a skin-only ring (1.5 mm at r 45 mm; duct wall ignored): axial 8 psi, bending 11 psi,
  shear 13 psi. Combined von Mises 30 psi (0.21 MPa).
- **Margin.** About 130 against 8,930 psi (61.6 MPa), the Z-direction strength in
  `sls_min_wall.props("any")`, even with the 2.25 load-bearing factor. The margin is about 70 if the
  ledger's thrust is per nacelle.
- **What governs.** The local handling press does (0.72 mm needed), so the study's 1.5 mm floor
  applies.

### Still unverified

- ~~**The load category of this skin.**~~ Decided 2026-11-28: non-load-bearing (see above). The owner's call: non-load-bearing means the 1.5 mm floor;
  load-bearing means the parity rule, 2.0 mm with XY fixed or 2.8 mm in any orientation. Under parity,
  X3's ESC B − pad grows to about 1.5 mm and the filled socket needs 2.0 mm over ESC A +; it gives
  1.70 mm (ESTIMATE).
- **The fill and the ESC B − pad as built in the SCAD.** Re-measure on the H1 pod at the single re-bake after S5 by
  minimum distance from the channel surface, not by radial rays (C2-5).
- **ESC B − pad against the bay closure and stud access** (C2-3).
- **The port pod.** Not measured separately (finding 8).
- **The ESC B − pad against the junction fairing at H1** (finding 5).
- **Threading** the four 10 AWG wires through closed 3 × OD bends, at the first build.
- **The re-route search result.** Exploratory; not repeated here.

### If chosen

1. Add `smooth_socket_fill()` to `nacelle_pod_64mm_tandem.scad`, next to `smooth_boss_fill()` in Zone A,
   and the ESC B − pad. Re-render, re-run this tool on both sides at H1, then the single re-bake after S5.
   Pass on each side: minimum skin >= 1.5 mm by minimum distance from the channel surface, and no open
   length on any wire.
   WBS NAC-64-OD17-BREACH.
2. Record the owner's classification of the skin in NAC-64-OD17-BREACH.

## Brief J — Retaining the KST CM07's aft lug in the F1-B drive (2026-11-29)

> [!CAUTION]
> **ENGINEERING REVIEW REQUIRED.** These checks inform engineering judgment; they do not replace a
> qualified engineer. Applying unreviewed results to the aircraft can cause equipment damage or loss
> of the aircraft.

**Status: DECIDED — J1a** (owner, 2026-12-06: "Go with j1a. See if a heat set threaded insert can
mitigate the screw hole failure, or increase the boss around it."). The pilot-wall FAIL stays open;
see "Owner decision (2026-12-06)" at the end of this brief.

**Question.** How is the aft end of the KST CM07 servo held in the F1-B nozzle drive?

**Trigger.** The CM07 drawing [REF-ACT-006] has mounting lugs 1.12 in (28.5 mm) over, reaching
0.16 in (4 mm) past each body end, with Ø0.08 in (Ø2 mm) holes on 0.96 in (24.5 mm). The F1-B drive
was searched with the body only (2026-11-22). Once the shroud stopped refilling the F1 pocket
(2026-11-29, `111e4f65`), there was no pod material at the aft lug hole. A pedestal under that hole
clashes with the bellcrank's sweep (444 samples). Owner, 2026-11-29: "Give me a full
/decision-brief for this. It hits multiple engineering disciplines", after checking the updated
70 A ESC size.

**Why re-issued (2026-12-05).** The first two issues measured against the owner's 10 mm buffer. Brief
K and the standoff audit (2026-11-30) retired that buffer. Every servo-cut to ESC-cut web is now
held to 0.102 in (2.6 mm): a 2.0 mm land plus 2 × 0.3 mm SLS tolerance (K1). Three other things
changed:
- The moving-part-to-cover clearance (`CLR`) is now 0.024 in (0.6 mm), down from 1.0 mm.
- The drive tool's keep-out was an azimuth band. It is now a distance to the rendered ESC bay cut,
  and it includes the pedestals (code review P1-2 / P2-1).
- The servo cover now has a forward tongue (owner decision 2026-11-30).

Every number below was re-run on the current pod.

**If nothing is decided:** the S5 pocket, the cover and the F1 flip stay blocked, and the aft lug has
no fixing.

**Bounds in force.**
- F1 and F1-B (owner 2026-11-22); G1 ESC bays (owner 2026-11-22).
- Brief K K1 (owner direction 2026-11-30, standoff audit):
  - forward lug at Z ≥ 4.591 in (116.6 mm);
  - every servo-to-ESC cut web ≥ 0.102 in (2.6 mm).
- Walls ≥ 0.079 in (2.0 mm) [`AGENTS.md` §7]. **Neither option meets this at the lug pilot holes**
  (0.6 mm to the servo pocket; see Structural integrity). This is a FAIL against the bound, held
  open for a test or a waiver, not a pass.
- Servo cover: a forward tongue under a skin lip, with every screw aft or on the sides
  (owner 2026-11-30).
- Every F1-B drive gate in `tools/nozzle64_f1_drive.py`, at `CLR` 0.6 mm:
  - the lugs, and lug to housing;
  - the servo-to-ESC web, as a distance (`esc_webs`, `WEB_ESC` 2.6 mm);
  - a floor-anchored pedestal under each fitted lug hole (`--pedestals`).

**The 70 A ESC, checked first (owner request).** Open-Secure-ESC moved the phase runs to 16 AWG bus
wire (owner choice, Open-Secure-ESC repository commit 6b85302; BW-1 later chose a 1.3 × 1 mm bar on the same land). The power
need fell from 4.71 to **3.71 in² (3,041 to 2,396 mm²) both faces, −21 %**
(Open-Secure-ESC `builds/6s/70A/CAN_485_faraday_faceted/README.md` §4.2). Logic is unchanged at 1.99 in² (1,282 mm²)
per face (issue #23). The table compares these with ESC A's rigid-panel areas, measured on the
printed covers (WBS NAC-64-ESC-OUTLINE). Per face:

| ESC A | Available | Need (now) | Margin |
|---|---|---|---|
| Power bay (az 210) | 2.232 in² (1,440 mm²) | 1.857 in² (1,198 mm²) | +0.375 in² (+242 mm²) |
| Logic bay (az 268) | 1.604 in² (1,035 mm²) | 1.987 in² (1,282 mm²) | −0.383 in² (−247 mm²) |
| **Total** | **3.836 in² (2,475 mm²)** | **3.844 in² (2,480 mm²)** | **−0.008 in² (−5 mm²), −0.2 %** |

Before the bus wire, ESC A was 0.507 in² (327 mm²) per face short. It is now 0.008 in² (5 mm²,
0.2 %) short on total area: it fits only if some logic moves onto the power board, which is not
yet shown. The BW-1 bar's need was not re-run in the ESC repo:
UNVERIFIED, expected close to the wire's. **Neither option below changes the bays, and issue #23
stands.**

**Options.** Each one is measured on the F1 pod render:
- walls: `tools/brief_j_measure.py`, output in `docs/figures/brief_j/measure_*.json`;
- drive gates: `tools/nozzle64_f1_drive.py --json`, output in `docs/figures/brief_j/drive_*.json`.

- **J1a — Re-solved drive, floor pedestals under both lugs.**
  - Solved with `tools/nozzle64_f1b_search.py --lug-z-min 117.4 --keepout-extra 2.5 --seed 2`
    (2026-11-29; `docs/figures/brief_j/design_J1a.json`). Those are the retired proxies for K1; J1a
    was not re-searched under K1 natively. It was re-checked: it passes every K1 gate as found.
  - Pivot az 270.1 / Z 150.6 / r 39.3; arms 7.89 / 7.88; horn 7.12; servo az 281.8; shaft Z 136.9;
    forward lug Z 117.4.
  - Both lug holes are Ø0.063 in (Ø1.6 mm) pilots for a thread-forming M2, 4 mm deep, in pedestals
    anchored to the pocket floor (`NSV_PEDESTALS [1,1]`).
- **J2 — Committed drive (b55ce29c), forward pedestal only; a pad on the inside of the servo cover
  holds the aft end down** (`NSV_PEDESTALS [1,0]`). Forward lug Z 119.4.
  - **As committed, J2 fails K1.** Its thinnest web is 0.088 in (2.23–2.25 mm) against 2.6 mm.
  - That web is at the servo pocket itself (r 41.6, az 250.1, Z 134.7), not at the cover opening's
    edge. So Brief K's suggested fix does not work: moving the opening edge about 0.5° leaves this
    web unchanged.
  - J2 passes only if the servo body moves at least 0.37 mm away from ESC A, about +0.5° of servo
    azimuth at r 41.6. That changes the horn plane, so the chain must be re-solved. A re-solved J2 is
    no longer "the committed drive", which was its main advantage.

**Dropped, with the reason.**
- **Short screw in a partial boss.** There is no pod material at the aft hole.
- **Shorter ESC A logic bay (old J1b).** Not needed: J1a meets K1 without it.
- **Trimming ESC A's power-bay cover rebate by about 0.4 mm to pass J2.**
  - It reopens the G1 bays (owner decision 2026-11-22).
  - It narrows ESC A's cover landing band below `ESC_LEDGE_W` 8.0 mm along the servo side.
  - Not offered unless the owner wants to reopen G1.
- **Printed hook or clip on the aft lug.** It needs pod material at the aft lug, which is exactly
  where the bellcrank sweeps under the committed drive. That is the J2 geometry.
- **Adhesive or a strap.**
  - The servo would stop being a line-replaceable item (D-SV-1 / OD-9 service intent).
  - No cited adhesive allowable on SLS PA CF.
- **A K1-native re-solve (call it J1b′).** Re-run the search with lug Z ≥ 116.6, the distance web
  gate in the objective and a margin target on ear transmission. It could buy web and transmission
  margin over J1a, but it costs another search and review cycle, and J1a already passes every gate.
  Offered under "If chosen" as an optional refinement, not as a separate option. The orphan
  `design_J1c.json` (a re-solve at Z 119.4, servo az 280.98) is an earlier attempt toward a passing
  J2. Estimated web about 2.47 mm (+0.34° ≈ +0.25 mm), so it would fail K1. Not measured.
- **Flipping the servo end for end.** That puts the shaft forward and changes the whole chain. It is
  a new F1-B search, not a retention choice, and the body-only search had already settled the
  orientation.

![Brief J six checks](figures/brief_j_aft_lug.png)

| Check | J1a | J2 (as committed) |
|---|---|---|
| **Statics and dynamics** (panel 1) | Free body in the lug plane: peak link force 2.19 lbf (9.74 N) at the horn, plus the 6 V stall couple 1.56 lbf·in (0.177 N·m); the two screws are 0.96 in (24.5 mm) apart. Worst screw: **2.71 lbf (12.1 N)**. This is a scalar upper bound: it adds the link force and the couple as if parallel, and it pairs stall with the peak gas load (conservative). Inertia at n = 10 (ASSUMED): 7 g → 0.15 lbf (0.69 N). | One screw takes the link force (2.27 lbf, 10.1 N) plus the couple, with the aft end on the pocket wall: **3.89 lbf (17.3 N)**, ×1.43. The cover pad and the cover's screws carry the radial load. |
| **Function** (panel 2), drive tool at `CLR` 0.6 | **PASS**. Sweep 108.9° (≤ 115); worst joint 26.1° from dead centre (≥ 20); ear transmission 59.9° (≤ 60); continuous margin 1.30 at closed and 2.32 at open; 6 V stall 1.81. Mid-stroke continuous 0.45, as in every F1-B. | **FAIL**, on the web gate only. Sweep 109.1°; 25.9°; 60.0°; 1.30 / 2.55; 1.78. |
| **Structural integrity** (panel 3) | Servo cuts to ESC A's bay cuts: **0.119 in (3.01 mm)** at r 1.64 in / az 251.3° / Z 5.29 in (r 41.6 / Z 134.4 mm), exact closest-point solve by the cycle-3 reviewer, segment wholly in pod material (≥ 2.6, **passes K1**; the 60,000-sample tool reads 3.03). The drive tool's distance gate gives 3.01 mm raw, +0.16 mm after subtracting its method error. Next webs: opening aft-lower corner 3.08 mm, forward face 3.40 mm. **Port pod:** 3.03 mm with ESC A mirrored per Brief B (proxy; see below). Pedestals connected; no loose bodies; main body watertight. | **0.088 in (2.23 mm)** at r 1.64 in / az 250.1° / Z 5.29 in (r 41.6 / Z 134.4 mm), exact solve (**fails K1** by 0.37 mm). Forward land 0.21 in (5.4 mm). No loose bodies. |
| | **Both:** each CM07 hole sits 0.08 in (2.0 mm) past the body end. With the 0.6 mm case clearance, an M2 heat-set insert (Ø3.2) would break 0.2 mm into the servo pocket. So the holes are Ø1.6 pilots for a thread-forming M2, leaving 0.024 in (0.6 mm) of wall to the pocket. **FAIL against the 2.0 mm wall bound** at both J1a holes and at J2's one fitted hole. A thread-former spreads the pilot outward, so splitting into the pocket is the likeliest way a lug comes loose. Close it by a pull-out and split test of an M2 thread-former in a 0.6 mm SLS PA CF wall (loads 2.7–3.9 lbf, 12–17 N), or by an owner waiver. | |
| **Mechanism** (panel 4) | Pedestals clear every moving part at its clearance: 0 samples. | No aft pedestal. With the 0.024 in (0.6 mm) case clearance the body can turn atan(0.6 / 24.5) = **1.40°** about the forward screw. That moves the shaft 0.017 in (0.43 mm) sideways. Re-solving the chain with the link set at closed, the ring is **1.29° off at open** (5.4 % of the 23.75° stroke). The rod only pushes (`push_only`), so the servo should sit against one wall and the offset can be calibrated. The 1.29° applies only if vibration shifts it to the other wall. The 0.5° line in panel 4 is ASSUMED. |
| **Weight and balance** (panel 5) | **+0.0005 lbm (+0.24 g)** per nacelle, measured; +0.001 lbm (+0.49 g) per aircraft. CG shift: under 0.001 in (0.03 mm) at the nacelle; not rolled up to the aircraft (the pivot converges after S5, owner). The panel's 1 g line is ASSUMED. | +0.0002 lbm (+0.10 g): the pad, ESTIMATE. The forward pedestal adds no measurable volume (its hole lands in solid pod). |
| **Canonical shape / ESC fit** (panel 6) | OML unchanged. ESC A −5 mm² per face (bays unchanged). | Same. |

**Shared by both options: the cover's screw bosses do not fit in the opening as drawn.**
- **Done 2026-12-05 (F1 only):**
  - The forward tongue and skin lip are built. The lip is kept inside the opening's footprint, so
    the forward web is unchanged (WBS NAC-64-SERVO-COVER).
  - The two forward cover screws were removed.
  - **Open (cycle 3):** the lip is offset radially, not along the skin normal. Where J1a's lip sits
    (Z 116.8–119.3, skin up to about 43° off radial), the lip measures 0.062–0.079 in
    (1.58–2.0 mm) normal over 26 % of its length, and the tongue and cover skin about 0.051 in
    (1.3 mm) against 1.5 mm minimum. Fix before release: offset along the normal, or thicken
    `NSV_LIP_T`/`NSV_TG_T`. J2's lip sits 2 mm aft, on flatter skin. It does not change the choice.
- **The search.** `tools/servo_cover_bosses.py` scanned the render for floor-anchored M2 boss sites:
  - a Ø0.28 in (Ø7.2 mm) boss round a Ø3.2 insert;
  - insert to ESC A's cut ≥ 2.6 mm;
  - screw centre ≥ 3.6 mm from each opening edge.
- **Result, on both J1a and J2: no site inside the opening passes.** The best margins are −1.7 to
  −2.3 mm.
- **Where a boss does fit:**
  - above the opening's upper edge, az ≈ 297–306°, Z ≈ 117–148;
  - at the aft-upper corner, where the edge rule fails it.
- **The lower side cannot take a screw.** Below az ≈ 251° an insert fails the web to ESC A's power
  bay.
- So the cover needs an owner decision that neither J option makes. It is listed under "If chosen"
  and in the WBS, and the choice between J1a and J2 does not depend on it.

**Port side.** The servo drive mirrors, but on today's port pod the ESC bays do not: Brief B's B1
(X mirror) is decided but not yet built (WBS NAC-64-LEAD-AZ). So the port render puts the servo
cuts into an ESC bay (−3.27 mm, `measure_J1a_port.json`). That is a NAC-64-LEAD-AZ defect, not a
Brief J one. With ESC A mirrored per B1 in a scratch copy, using the port's own skin grid
(`tools/brief_j_port_b1_proxy.py`), J1a's port web is **3.03 mm** at az 288.7, the mirror of the
starboard site (`measure_J1a_port_b1proxy.json`). The skin-grid asymmetry does not move it.
Re-measure once NAC-64-LEAD-AZ is built.

**Bottom line.** Recommend **J1a**.
- Under K1 it is the only option that passes the web as drawn: 3.01 mm against 2.6 (margin 0.41),
  both sides, and every drive gate passes at `CLR` 0.6.
- It does **not** meet every bound: the 0.6 mm pilot walls fail the 2.0 mm rule (as in J2), and are
  held open for a test or a waiver.
- It screws both lugs into pod material.
- Its drive margins match the committed design's.

J2 fails K1 at the servo pocket. Fixing that needs a drive re-solve, which removes J2's reason to
exist ("keep the reviewed drive"). Even then, J2 holds the servo partly by its cover:
- one screw carries 1.43× the load;
- the ring can be up to 1.29° off at open if the servo shifts across its clearance.

**Still unverified.**
- The M2 thread-forming pull-out and split in the 0.6 mm pilot wall (both options; FAIL against
  §7 until tested or waived).
- Servo heat: the pocket is 0.12 in (3 mm) from ESC A's bays; CM07 case limit 149 °F (65 °C)
  (Brief K; WBS NAC-64-SERVO-THERMAL).
- Lip and tongue normal thickness (shared finding above).
- Ear-transmission tolerance: 59.9° against 60°, no sensitivity run.
- Independence: the pedestal clash count and the drive tool's pocket box share the SCAD's envelope;
  Brief K's "SCAD asserts every web ≥ 2.6 mm" is not yet coded.
- The J2 pad mass and the 0.5° acceptance line (ESTIMATE / ASSUMED).
- The ESC bar need (BW-1).
- The cover retention: boss sites, and whether the lower edge can go unscrewed (above).
- The aft cover screw (253 / 156) still renders as a sealed void (−42 mm³ cavity, WBS fact 4). Its
  site is superseded by the boss decision.
- The port side as built: proxy only until NAC-64-LEAD-AZ mirrors the bays.

**If chosen.**
- **J1a:**
  - adopt `docs/figures/brief_j/design_J1a.json` as the `nozzle64_f1_drive.py` DESIGN;
  - regenerate `nozzle_servo_f1b_params.scad`;
  - keep `NSV_PEDESTALS [1,1]`;
  - re-run `brief_j_measure.py` (both sides) and `servo_cover_bosses.py`;
  - optional: a K1-native re-search for transmission and web margin (see Dropped).
- **J2:**
  - re-solve the drive with the servo at least 0.5° further from ESC A, and re-measure;
  - `NSV_PEDESTALS [1,0]`;
  - add the cover pad;
  - record the calibration offset against the nozzle schedule.
- **Either:** the cover boss decision (see the shared finding above).

**Adversarial review.**
- **Cycle 1** (fresh-context reviewer, 2026-11-29): *stands with changes at best*.
  - **1** (would flip; the pedestal was sized for the rejected Ø3.2 insert): **fixed**. The gate
    and SCAD follow the Ø1.6 pilot.
  - **2** (fastener, mass and gate out of sync): **fixed**. Masses were re-measured with the pilot
    pedestals.
  - **3** (walls not reproducible; r < 46 mask): **fixed**.
    - `tools/brief_j_measure.py` samples inside the OML.
    - That exposed two skin webs, which were fixed in the pod.
  - **4** (J2 under-steelmanned; ring estimate unmethoded): **fixed**. The ring error is computed
    through the chain (1.29°).
  - **5** (missing hook, clip or adhesive option): **fixed**. Dropped, with reasons.
  - **6** (J1b cost text): option **dropped**.
  - **7** (screw loads): **fixed**. The bound and the lever are stated.
  - **8** (gate and SCAD agree by construction): **partly fixed 2026-12-05.**
    - The web gate is now an independent distance on the rendered ESC cut.
    - It agrees with the render measurement: 3.01 against 3.03 mm.
    - The pedestal clash check is still built from the same envelope as the SCAD.
  - **9** (units): **fixed** in the text. The figure keeps metric-only axis units.
- **Cycle 2** (fresh-context reviewer, 2026-11-29/30): the recommendation turned on where the 10 mm
  buffer was measured to. That became Brief K (K1 applied under the owner's standoff-audit direction
  of 2026-11-30).
  - Its cover-screw findings (J-M1 / J-M2) became Brief K's 3.6 mm screw-edge rule. They are now
    the cover work above.
  - Its lift-out note (about 2° spare at J2's opening edge) is moot: J2's governing web is at the
    pocket.
  - The cycle-2 text was not kept beyond what Brief K records.
- **Strongest case against J1a.** It changes the whole drive late, on a search result. Its
  ear-transmission angle sits at the 60° limit (59.9°), and its holes depend on a thread-forming M2
  in a 0.6 mm wall with no cited pull-out value. Its web margin under K1 is 0.41 mm (3.01 against
  2.6), which is about the size of the SLS tolerance stack it is meant to cover.
- **Cycle 3** (fresh-context reviewer, 2026-12-05): *recommendation stands, with changes*. J1a
  passes K1 and J2 fails, confirmed by an independent exact solve.
  - **1** (webs over-read): **fixed**. Quoted as 3.01 / 2.23 mm, margin 0.41.
  - **2** (0.6 mm pilot wall not counted as a fail): **fixed**. Shown as a FAIL against §7, open.
  - **3** (lip and tongue thin along the normal): **open**, listed; geometry fix before release.
  - **4** (port side unknown): **fixed in part**. Found that the port ESC bays are not yet mirrored
    (NAC-64-LEAD-AZ); with a B1 proxy, port web 3.03 mm.
  - **5** (K1-native re-solve missing; J1c orphan): **fixed**. Added under Dropped and If chosen.
  - **6** (J2 steelman): agrees; no change.
  - **7** (`drive_J1a.json` from older code): **fixed**. Regenerated; same gates, CAP groups `null`.
  - **8** (checks by construction; no SCAD assert): **open**, listed under Still unverified.
  - **9** (thermal missing from the pre-mortem): **fixed**. Added.
  - **10** (presentation): callout regraded to CAUTION; ESC claim softened; source repo named;
    web coordinates in inches; W&B per aircraft. Figure panel fixes (4 label overlap, 2 J2 web
    FAIL, 5 limit source) **open**: cosmetic, the table carries the values.

### Owner decision (2026-12-06)

**J1a.** The owner asked whether a heat-set insert or a larger boss fixes the 0.6 mm pilot wall.
Neither does, because the thin side is set by the servo itself:
- The CM07 hole centre is 0.079 in (2.0 mm) past the case end [REF-ACT-006]. The pocket clears the
  case end by `NSV_CLR` 0.6 mm, and the hole runs 4 mm down beside the case. So the wall is
  2.0 − clearance − hole radius.
- **Heat-set insert (Ø3.2, repo convention for M2):** 2.0 − 0.6 − 1.6 = **−0.2 mm**. It breaks
  through. Not viable at this hole position.
- **Larger boss:** the pedestal can grow on its other three sides, but not toward the case end,
  which is where the wall is thin. It adds no wall there.

What can help (owner choice pending):
- **Close the clearance at the case ends, below the lugs only.**
  - At 0.3 mm (SLS tolerance only), the wall is 0.9 mm.
  - At zero (the case bears on the pedestal), the wall is 1.2 mm and the servo case backs it, so it
    cannot split into the pocket. Fit is by light sanding.
  - Both are still under 2.0 mm, so a waiver is needed.
- **Test the thread-former as drawn:** pull-out and split of an M2 thread-former in a 0.6 mm SLS PA CF
  wall, against 2.7 lbf (12.1 N).

## Brief L — The wall between the CM07 lug holes and the servo pocket (J1a) (2026-12-06)

> [!WARNING]
> **ENGINEERING REVIEW REQUIRED — this output is not a substitute for a qualified engineer.** Every
> result, calculation, and recommendation here must be independently reviewed and accepted by a
> properly qualified individual before it is applied to any system carrying risk to life or safety.

> [!CAUTION]
> A lug screw that splits its wall lets the nozzle servo shift or come loose. An unpositioned nozzle
> can cause loss of the aircraft.

**Status: DECIDED — Option 1** (owner, 2026-12-06: "Option 1 for brief L. A rectangular nut, such
as those found in server racks, (but smaller) would work."). Aft lug: a steel rectangular nut in a slot
under the lug seat. Forward lug: held in its slot by a preloaded hold-down (design open, see "Owner
decision" below). The earlier options L0–L4 are kept for the record.

**Question.** In the adopted J1a drive, each CM07 lug screw threads into a pedestal with only 0.024 in
(0.6 mm) of wall between the hole and the servo case pocket. How should that joint be built?

**Trigger.** Brief J cycle 3 showed the 0.6 mm wall as a FAIL against the 2.0 mm rule. Owner,
2026-12-06: "Go with j1a. See if a heat set threaded insert can mitigate the screw hole failure, or
increase the boss around it." Offered three fixes, the owner asked: "Show me the full decision brief
for this".

**If nothing is decided:** the J1a pod prints with an unqualified 0.6 mm wall, and the S5 pocket
stays open.

**Why the wall is thin: the servo sets it.** The CM07 lug hole centre sits 0.079 in (2.0 mm) past
the end of the case [REF-ACT-006]. The screw runs down into the pedestal right beside the case end.
So everywhere along the hole:

wall = 2.0 mm + (pilot shift away from the case) − (clearance at the case end) − (pilot radius).

- A larger boss grows only on the three sides away from the case, so it adds nothing to this
  wall.
- The top 0.024 in (0.6 mm) of each pilot runs through the lug's own clearance slot. The threads
  engage only the lower 0.134 in (3.4 mm).
- No option reaches the wall rules:
  - 2.0 mm for inserts and walls [`AGENTS.md` §7; `docs/MATSPEC_SLS_PA_CF.md` §5];
  - the 0.059 in (1.5 mm) printable floor for PA CF [`MATSPEC` §5].
- Every option therefore needs an owner waiver at the lug holes, backed by a coupon test.

**Bounds in force.**
- Brief J J1a, adopted 2026-12-06: the `tools/nozzle64_f1_drive.py` DESIGN and the regenerated
  `nozzle_servo_f1b_params.scad`.
- Brief K K1: every servo-to-ESC cut web ≥ 0.102 in (2.6 mm).
- `MATSPEC`:
  - FS 2.25;
  - brittle behaviour (3.8 % elongation);
  - ±0.012 in (±0.3 mm) tolerance;
  - bearing joints and insert pull-out "shall be qualified by test" (`allowables.json` SLS-PA-CF:
    `insert_pullout` and `bearing_strength` are both `requires_verification`).
- The servo stays a line-replaceable item (D-SV-1 / OD-9).

**Options.** All of them keep J1a's floor-anchored pedestals under both lugs. "Wall" is the nominal
value; the range is after ±0.3 mm on the printed pedestal face, and after sanding to fit.

- **L0 — As drawn.**
  - M2 thread-former in a Ø0.063 in (Ø1.6 mm) pilot.
  - 0.024 in (0.6 mm) clearance at the case end.
  - **Wall 0.024 in (0.6 mm), range 0.3–0.9 mm, never backed by the case.**
- **L1 — Case-backed M2.**
  - Same pilot.
  - The pedestals close the case-end clearance to zero under the lugs only (`NSV_LUG_END_CLR = 0`).
  - Fitted by sanding the pedestal face until the case drops in.
  - **Wall 0.047 in (1.2 mm), range 0.9–1.2 mm.** It is backed by the case only where the face
    ends up touching.
  - The M2 fills the Ø2 lug hole, so the screw is located twice, by the pilot and by the case end.
    A pilot that is 0.2 mm off loads the wall sideways as the screw goes in.
- **L2 — Case-backed heat-set insert (the owner's insert, with the larger boss).**
  - M2 heat-set insert in a Ø0.126 in (Ø3.2 mm) × 4 mm bore.
  - Boss Ø0.28 in (Ø7.2 mm).
  - Zero end clearance.
  - **Wall 0.016 in (0.4 mm), range 0.1–0.4 mm.** It is softened by the hot install.
- **L3 — M1.6 thread-former, pilot shifted outboard, slip fit (added after review).**
  - An M1.6 thread-former in a Ø0.051 in (Ø1.3 mm) pilot (ESTIMATE, pending the screw maker's
    pilot data).
  - The CM07's Ø2 lug hole gives an M1.6 0.2 mm of radial slack. The pilot is shifted 0.004 in
    (0.1 mm) outboard of the lug hole centre (`NSV_LUG_PILOT_SHIFT = 0.1`), and ±0.1 mm of slack
    is kept, so the screw is not located twice.
  - Case-end clearance 0.012 in (0.3 mm), a slip fit with no sanding.
  - **Wall 0.045 in (1.15 mm), range 0.85–1.45 mm.** Not backed by the case.
- **L4 — Clamp the lugs from the cover, with no screw in the pedestal.** The cover's lug tab bears
  down on each lug, through an elastomer pad. **Not recommended:**
  - It holds the servo by its cover, which is the objection that rejected Brief J's J2.
  - The cover itself has no fixing yet (Brief J shared finding: no screw boss fits inside the
    opening).

**Dropped, with the reason.**
- **Heat-set insert at today's clearance:** 2.0 − 0.6 − 1.6 = −0.2 mm. The bore breaks into the
  pocket.
- **A larger boss alone:** it adds no wall on the case side (above).
- **Deep insert or captive nut below the case base:** the case base faces ESC A, at the K1 web's
  governing site (az 251°). It would eat the 3.01 mm web.
- **Crush ribs on the pedestal face:** PA CF breaks at 3.8 % strain, so ribs would fracture rather
  than crush.
- **A metal nut plate on the pedestal's outer face:** the screw axis runs tangentially, so it never
  reaches that face.
- **Moving the hole:** it is the servo's lug.
- **Adhesive:** it ends line-replaceability, and there is no allowable.

![Brief L six checks](figures/brief_l_lug_wall.png)

Measured with `tools/brief_l_lug_wall.py`, output in `docs/figures/brief_l/lug_wall.json`. Each
option is rendered on the starboard F1 pod, and the wall is read along rays from each hole axis at
seven depths. The mesh value equals the formula on both holes at every depth. That only confirms
OpenSCAD built what was drawn; it is not independent evidence. The ranges above come from the
`MATSPEC` tolerance, not from the render.

| Check | L0 | L1 | L2 | L3 |
|---|---|---|---|---|
| **Statics and dynamics** (panel 1) | Tear-out toward the case, at nominal / thinnest wall: 17.0 / 8.5 lbf (75 / 38 N); MS +1.8 / **+0.4** | 33.9 / 25.4 lbf (151 / 113 N); MS +4.5 / +3.2 | 11.3 / 2.8 lbf (50 / 13 N); MS +0.9 / **−0.5** | 32.5 / 24.0 lbf (145 / 107 N); MS +4.3 / +2.9 |
| | **All options:** <ul><li>Design load 6.1 lbf (27.2 N) = Brief J's worst screw load, 2.72 lbf (12.1 N), × 2.25. Brief J's figure is a scalar bound in the lug plane, so here it is applied in the worst direction: toward the case.</li><li>Two shear planes, each wall × 3.4 mm engaged.</li><li>Shear allowable ASSUMED: 0.5 × 12,200 psi (84 MPa) × 0.44 Z knockdown = 2,680 psi (18.5 MPa); the 0.5 factor has no source.</li><li>These margins are indicative only. The governing modes are thread-forming hoop burst, thread strip, and loss of preload under vibration, and none of them has an allowable. The coupon decides.</li></ul> | | | |
| **Function** (panel 2) | Drops in; no fitting. | Sand to fit at each end. Every 0.1 mm sanded comes off the wall. Remove-and-refit is a sliding fit that wears. | As L1, plus a hot insert install against a fixture block. | Drops in with 0.3 mm slip; no fitting. M1.6 screw, not the M2 size. |
| **Structural integrity** (panel 3) | 0.6 mm; FAILS 1.5 and 2.0 | 1.2 mm (0.9–1.2); FAILS both | 0.4 mm (0.1–0.4); FAILS both, worst | 1.15 mm (0.85–1.45); FAILS 2.0; meets 1.5 only at the top of its range |
| | **All:** the thread interference (about 0.2 mm) is 33 % of L0's wall, 17 % of L1's and about 15 % of L3's. The wall's normal is the nacelle axis, the build Z if the pod prints intake-face-down, so forming pressure acts across layers. | | | |
| **Mechanism** (panel 4) | **No option changes the drive cuts** except the pilot or insert bore. The servo-to-ESC web is 0.118–0.121 in (3.03–3.08 mm) on the render; the spread is sampling noise, and the governing K1 web is 3.01 mm (Brief J). | Same | Same on the render. The drive tool's pedestal-material gate reads −0.45 mm. That gate is a conservative proxy: pedestal material near the ESC cut is itself wall. Not the reason L2 is rejected. | Same |
| **Weight and balance** (panel 5) | 0.0005 lbm (0.24 g) per nacelle | 0.0008 lbm (0.36 g) per nacelle; +0.24 g per aircraft over L0 | 0.0009 lbm (0.39 g) plus two inserts | 0.0007 lbm (0.30 g) per nacelle |
| | **All:** CG shift under 0.001 in (0.03 mm) at the nacelle. | | | |
| **Canonical shape** (panel 6) | Internal only; OML unchanged. | Same | Same | Same |

**Recommendation.** **L3, with L1 tested alongside it in the same coupon run.**
- L3 nearly doubles the wall (0.85–1.45 against L0's 0.3–0.9).
- It needs no sanding.
- It keeps 0.1 mm of slack, so the screw is not located twice.
- It keeps the servo a drop-in, line-replaceable part.
- It still fails the 2.0 mm rule, and meets the 1.5 mm floor only at the top of its range. An owner
  waiver at the lug holes is required for any option.

L1's case backing is real only where the sanded face ends up touching, and sanding takes the wall
back down toward 0.9 mm. Test it alongside L3, and adopt L1 instead only if L3's smaller screw fails
the coupon.

L2 is rejected on its wall: 0.4 mm nominal, and as little as 0.1 mm at tolerance, softened by the
hot install. That is the owner's insert, and the honest answer is that it does not fit beside this
servo.

**Strongest case against L3.**
- It swaps the screw KST supplies for an M1.6 thread-former that must be sourced.
- Its Ø1.3 pilot is an estimate.
- An M1.6 has less pull-out than an M2 in the same plastic.
- Nothing backs the wall, so a lateral load goes into 0.85–1.45 mm of brittle, layered material.

**Coupon that closes it.** Print the pedestal-and-pocket detail in DuraForm PA CF, in the flight
build orientation, in nominal, +0.3 mm and −0.3 mm variants. Make L3 and L1 specimens; for L1 the
sanding limit is "stop at 0.035 in (0.9 mm) wall", gauged. Then, for each specimen:
1. Drive and remove the screw five times (service count ASSUMED), and remove and refit the case
   each time.
2. After each cycle, inspect the wall for splitting at ×10.
3. Vibrate at the nozzle-drive spectrum, and check the screw for back-out.
4. Pull out to failure, and record the load and the failure mode against 6.1 lbf (27.2 N).

`MATSPEC` §8 ASTM D953 pin-bearing coupons cover the bearing side.

**Still unverified.**
- The coupon above: pull-out, split, back-out.
- The screw KST supplies with the CM07, and the M1.6 thread-former's pilot size from its maker.
- The CM07 case-length tolerance (not on REF-ACT-006 as read).
- Preload loss and creep of PA under the screw head, and a thread-locking method that is safe on PA.
- Fatigue (no PA CF data, `MATSPEC` §2.5).
- The port side (NAC-64-LEAD-AZ).
- PA moisture and temperature growth on the fit.

**If chosen.**
- **L3:**
  - set `NSV_M2_INSERT = [1.3, 4.0]`, `NSV_LUG_END_CLR = 0.3` and `NSV_LUG_PILOT_SHIFT = 0.1`
    (rename `NSV_M2_INSERT` to `NSV_LUG_HOLE`);
  - set the drive tool's `PILOT_D` to 1.3;
  - source the M1.6 thread-former;
  - run the coupon;
  - record the waiver.
- **L1:**
  - set `NSV_LUG_END_CLR = 0`;
  - add the sanding fit and gauge to the build guide, with a CAUTION;
  - run the coupon;
  - record the waiver.
- **L0:** the coupon and the waiver alone.

**Adversarial review.**
- **Cycle 1** (fresh-context reviewer, 2026-12-06): *L1 stands only with changes*.
  - **Wall overstated; tolerance and sanding ignored:** **fixed**. Every wall is now given as a
    range, and L1's backing holds only where the face is in contact.
  - **Thread engagement 3.4 mm, not 4:** **fixed**. Tear-out recomputed at the thinnest wall; L2
    goes negative.
  - **Load direction unstated:** **fixed**. Applied toward the case.
  - **ESC web differences are noise:** **fixed**. Stated as unchanged; the spread is sampling.
  - **L2 rejected on a proxy gate:** **fixed**. Now rejected on its wall.
  - **Missing options (smaller screw, cover clamp, crush rib, nut plate):** **fixed**.
    - L3 (smaller screw) added and measured.
    - L4 (cover clamp) assessed.
    - Crush rib and nut plate dropped, with reasons.
    - The recommendation changed from L1 to L3.
  - **L1 screw located twice:** **fixed**. Stated; L3 avoids it.
  - **KST screw unconfirmed; preload loss; sanding loss; build orientation:** **open**. Listed and
    covered by the coupon.
  - **Measurement by construction; hand-edited JSON; "eight depths":** **fixed**. Stated; the tool
    was corrected and re-run.
  - **Units and figure:** **fixed**. Inches first in the text, and the callouts are graded as in
    the other briefs. The figure's axes stay metric, as in Briefs J and K.
- **Cycle 2:** the recommendation changed in cycle 1, so a second cycle reviews the re-issue.
  **Pending.**

### Owner decision (2026-12-06) — Option 1, rectangular nut

**Why the scheme changed.** The forward lug screw cannot be installed in J1a: pod material sits
0.024 in (0.6 mm) over the forward lug top, and runs about 1.4 in (36 mm) out to the skin. The aft
lug has 0.43 in (11 mm) clear above it (`docs/ideation/2026-12-06-cm07-lug-retention-ideation.md`).

**Built (`NSV_LUG_RETENTION = "nut"`, `nacelle_nozzle_servo_64mm.scad`).**
- **Aft lug.**
  - An M2 steel rectangular nut, 0.157 × 0.118 × 0.047 in (4.0 radial × 3.0 axial × 1.2 thick mm),
    with its thread offset 1.4 mm from the case-side face (`NSV_NUT`).
  - Source: a custom plate, or a 4 × 4 mm square nut ground to 3.0 mm on the case side. The
    dimensions REQUIRE VERIFICATION against a supplier drawing.
  - The nut slides into a slot under the lug seat from the empty pocket. The slot is open on the
    case side, and the nut's case-side face is flush with the pocket's end face.
  - M2 screw from above, through a Ø0.087 in (Ø2.2 mm) clearance hole, driven with a short-arm hex
    key in the 0.43 in (11 mm) well. M2 × 5 mm.
  - **No thread is formed in the PA.**
  - The aft pedestal grows 0.024 in (0.6 mm) outboard (`NSV_NUT_PED_EXT`), away from the case and
    from ESC A.
- **Forward lug.** No screw and no hole. The lug sits in its slot: held tangentially and axially,
  with the floor stopping it radially inward. The radial hold-down is **not yet designed** (below).

**Measured on the starboard J1a render.** Rays were cast from inside the slot outward
(`/tmp/.../n1.py`).

| Wall around the nut slot | mm | Rule |
|---|---|---|
| Ceiling (pedestal top to nut) | 1.50 | meets the 1.5 floor, under the 2.0 rule |
| Outboard end wall | 1.65 | meets the 1.5 floor, under the 2.0 rule |
| Radial outer wall | 1.60 | meets the 1.5 floor, under the 2.0 rule |
| Radial inner wall | 5.17 | passes |
| Floor | about 17 | passes |
| Clearance-hole ligament on the case side | 0.3 | compression only; carries no thread |

- Servo-to-ESC A web 0.121 in (3.07 mm) ≥ 2.6 (`docs/figures/brief_l/measure_option1_nut.json`).
- Pedestals 0.0006 lbm (0.25 g) per nacelle.
- No loose bodies; main body watertight.

**Load screen (indicative; ENGINEERING REVIEW REQUIRED).**
- **Preload.** At 0.44 lbf·in (0.05 N·m, ASSUMED) and K = 0.2 (ASSUMED), preload is 28 lbf (125 N).
- **Bearing.** The nut bears on the ceiling over about 0.019 in² (12.2 mm²): 1,490 psi (10.3 MPa).
  Against 5,370 psi (37 MPa) (MATSPEC: compression = tensile, × 0.44 Z), MS +2.6 static.
- **Lug-plane load.** Friction gives about 25 N against the 27.2 N design load. Past slip, the nut
  bears on the slot's 1.65 mm outboard end wall when pulled outboard. When pushed toward the case,
  the nut's flush face meets the case end after 0.024 in (0.6 mm) of travel.
- **Thread.** Steel, inside the 1–3 mm normal engagement for an M2 6H thread (BFirst "Nuts_M",
  DIN 13).

**Aft nut, resized; compression sleeve added (owner, 2026-12-06).** "The rectangular shape would
counteract creepage better than a hex nut"; the owner then chose "Nut + compression sleeve".

The 4 × 3 nut had less bearing area than a hex nut, so it was enlarged. That surfaced a geometry
problem:
- **What went wrong.** A 4 × 4 nut left a 0.042 in (1.06 mm) end wall. Scanning the slot's full
  width showed it breaking into the drive cut on the floor side.
- **Why.** The pocket cut `nsv_sweep()` hulls the whole mechanism (horn, link, bellcrank, rod)
  between stroke steps. That convex block trims the pedestals far from any moving part.
- **Clearance to the moving parts themselves** (25 stroke positions): nut 0.151 in (3.83 mm), screw
  head 0.091 in (2.3 mm), aft lug 0.099 in (2.52 mm).
- **Fix.** The pedestals are now cut by `nsv_sweep_tight()`: each moving part hulled on its own
  over 28 steps. Padding is 2 × `NSV_CLR` + 1.45 mm, so the r 2.3 mm ball links in the drive tool
  are covered. The pocket cut is unchanged.

As built:
- **Nut.** M2 rectangular, 0.165 × 0.157 × 0.047 in (4.2 radial × 4.0 axial × 1.2 thick mm). The
  thread is offset 1.9 mm from the case-side face, which stops 0.1 mm short of the case end.
  - Bearing 0.0202 in² (13.0 mm²) against 10.1 mm² for an M2 hex nut.
  - Its flats cannot turn. Custom plate; dimensions REQUIRE VERIFICATION.
- **Sleeve.** Steel or brass compression sleeve, Ø0.110 / Ø0.083 in (Ø2.8 / Ø2.1 mm) × 2.1 mm,
  from the lug underside to the nut (`NSV_NUT_SLEEVE`, ESTIMATE).
  - The clamp runs lug, sleeve, nut: steel to steel. The PA ceiling carries no preload, so it
    cannot creep under it.
  - The bore is Ø2.9 (slip fit).
- **Slot walls.**

  | Wall | Thickness |
  |---|---|
  | Ceiling | 1.5 mm |
  | Outboard end | 1.82–2.15 mm across the width |
  | Radial outer | 1.5 mm |
  | Radial inner | 5.07 mm |

- **ESC web.** Servo-to-ESC A web 0.120 in (3.04 mm) ≥ 2.6; pedestals 0.0008 lbm (0.37 g) per nacelle (`docs/figures/brief_l/measure_nut_sleeve.json`).
- **Mesh.** No loose bodies; main body watertight. Two pre-existing touching edges near r 37,
  az 271–276, Z 144–150 (older renders had eight) are logged in the WBS.

**Print-shop data check (2026-12-06; owner-supplied datasheets, MATSPEC §8a).** Indicative only;
ENGINEERING REVIEW REQUIRED.

- **Strength holds.**
  - The aft lug's in-plane design load is 5.26 lbf (23.4 N): 2.25 × the 10.4 N peak from the
    servo free body.
  - The sleeve bears on the PA bore at 810 psi (5.6 MPa), MS +5.6. The nut bears on the slot end
    wall at 670 psi (4.6 MPa), MS +7.0. Both are against the §2 Z compression proxy of 5,370 psi
    (37 MPa).
  - The new upright data, ZX tensile 7,500 psi (51 MPa), sits above that proxy.
  - The sleeve sees 6,730 psi (46.4 MPa) at the assumed preload. Steel or brass, so not
    governing.
- **Friction is marginal.** Clamp friction, μ 0.2 × 28 lbf (125 N) preload, carries 25.0 N against
  the 23.4 N design load: MS +0.07. Past slip, the sleeve and nut bear on the PA (above). On the
  case side, the nut face meets the servo case end after 0.1 mm.
- **Fits fail under the bureau tolerance.** At Stratasys Direct's ±0.4 mm:
  - **Nut slot.** 0.15 mm per face binds a 4.2 mm nut (4.5 − 0.4 = 4.1). It needs 0.3 mm per face,
    which leaves the radial outer wall at 1.35 mm: buildable (bureau minimum 1.0) but under the
    1.5 mm floor, so a waiver. The alternative is to print it tight and file to fit.
  - **Sleeve bore.** Ø2.9 can print as small as Ø2.5. Ream to size after printing; it is a press
    or slip fit.
  - **Cover tongue slot.** Tongue 1.6 + 2 × 0.3 can interfere by 0.2 mm at worst. Fit the cover
    by hand, or open the slot and thin the lip.
- **Inserts.** Stratasys Direct recommends bonded stainless Keensert KNCA inserts with 3M 2216 over
  heat-set inserts in SLS. The cover bosses (2.25 × the insert diameter) meet its 2–3 × rule.
- **Powder removal.** The M2 clearance hole runs 2 mm blind below the nut slot. 3D Systems asks for
  a ≥ 2 mm through-hole at the base of any blind boss, so this one needs a check.

**Aft screw: SAE socket head cap screw (owner, 2026-12-06: "Use a hex screw. And since I'm specifying
it, I'd rather have an sae instead of metric").** The owner chose #1-72 UNF and a hex socket drive.

- **Screw.** #1-72 UNF socket head cap screw, 3/16 in long: lug 1.2 + sleeve 2.1 + plate 1.2 mm,
  with about 0.26 mm protruding into the Ø2.2 hole below. A 1/4 in screw also fits, protruding
  1.85 mm into the 2 mm hole.
- **Fit.** Major diameter 0.073 in (1.85 mm) in the CM07's Ø2.0 mm lug hole.
  - #0-80 (0.060 in) was offered as the alternative.
  - #2-56 (0.086 in) does not pass the lug hole.
- **Plate.** The 3.8 mm square steel plate is drilled #53 (0.0595 in) and tapped #1-72: about
  3.4 threads in 1.2 mm.
- **Driver.** 1/16 in short-arm hex key in the 11 mm well.
- **Head.** About 0.118 in diameter × 0.073 in tall (3.0 × 1.85 mm). It clears the moving parts by
  0.087 in (2.21 mm) over 25 stroke positions.
- **Unverified.** Head size, tap drill and key size are standard proportions, not yet checked
  against a catalogue page.
- **Sleeve.** The Ø2.1 mm ID still clears the screw.

**Aft screw part, verified (owner-supplied drawings, 2026-12-06).** Fastenere #1-72 socket head cap
screws; drawings are stored as `airframe/datasheets/Fastenere-8421761013xx-SHCS-1-72x*.jpg`.

| Part number | Length | Head (Ø × height) | Thread / major diameter | Drive |
|---|---|---|---|---|
| **842176101361** (selected) | 0.188 in (3/16) | 0.118 × 0.073 in (3.0 × 1.85 mm) | 1-72, 0.073 in | 1/16 in hex |
| 842176101378 (alternate) | 0.250 in (1/4) | same | same | same |
| 842176101354 | 0.125 in (1/8) | same | same | same |

- **Matches.** The head and key sizes match those used in the access and clearance checks above, so
  those results stand.
- **842176101354 is too short.** It cannot reach the plate: the lug and sleeve stack is 3.3 mm, and
  1/8 in is 3.18 mm.
- **Tap drill, verified.** No. 53 (0.0595 in) for 1-72 UNF: American Fastener Technologies Corp., Tap & Drill Size Chart (americanfastener.com, owner-saved page 2026-12-06). Socket depth: not published; **accepted as unknown** (owner, 2026-12-06: "Accept that unknown and move on").

**Drive tool updated to the as-built lug scheme (2026-12-06; `tools/nozzle64_f1_drive.py`, output
`docs/figures/brief_l/drive_nut.json`).**

- **Modelled now.**
  - Forward lug: no hole.
  - Aft lug: the plate slot, the Ø2.9 sleeve bore and the Ø2.2 hole. These replace the Ø1.6 pilots
    in the ESC web groups.
  - The aft pedestal is 1.6 mm longer outboard.
- **Gate.** Pedestal clearance is gated on the pedestals without that extension. The SCAD trims the
  extension with `nsv_sweep_tight()`. Its 232 samples inside the bellcrank arms' and hub's path are
  reported as `aft_pedestal_extension_trimmed_samples`: cut away, not clashes.
- **Did the trim close the slot?** No: the render-measured slot end wall is 1.88–2.2 mm.
- **Result: PASS.** ESC web margin +0.16 mm (unchanged; the aft cuts are more than 6 mm from ESC A),
  pedestal violations 0, every drive gate as before.

**Cover bosses re-checked as built (2026-12-06; `tools/servo_cover_bosses.py`, output
`docs/figures/brief_l/cover_bosses_optionA.json`).**

- **First result was wrong.** The first run read the az 300 bosses at −5.04 mm (Z 127.5) and
  −0.18 mm (Z 146). Its keep-out used `nsv_drive_cuts()`, whose `nsv_sweep()` hulls the whole
  mechanism per stroke step. That is the same over-sized block that trimmed the nut pedestal.
- **Direct check.** Against the moving parts (25 poses), both bosses clear by 0.094 in (2.40 mm).
  The servo and lug lift-out paths and the bellcrank well are more than 6 mm away.
- **Tool fixed.** The keep-out now uses `nsv_sweep_tight()` plus the other drive cuts, listed
  explicitly. Re-run margins at both sites:

  | Gate | Z 127.5 | Z 146 |
  |---|---|---|
  | Keep-out | +2.32 mm | +2.32 mm |
  | Insert to ESC A web | +1.73 mm | +1.73 mm |
  | Screw-to-edge rule | +1.52 mm | +1.50 mm |

  **Both pass.**

**Socket cap access checked (owner, 2026-12-06: "Swap for an external hex only if the socket cap is
too proud and can't be turned").** It is neither, so the socket cap stays. Rays from the screw axis on
the J1a render, with the moving parts at five stroke positions:

- **Not too proud.** The head clears the moving parts by 0.087 in (2.21 mm) over the whole stroke.
- **Room above the head.**
  - 0.375 in (9.52 mm) to the pod.
  - The moving parts pass 0.16 in (4.1 mm) above it only near full closed and full open. From 25 %
    to 75 % stroke they are clear.
- **Room to turn.** With the drive at mid-stroke, a key's long arm sitting 1 mm above the head is
  clear out through the cover opening from −15° to +45° of radial-out: a 60° swing. Every direction
  out to ±60° has at least 9.8 mm.
- **Procedure.**
  1. Set the nozzle to mid-stroke.
  2. Use a 1/16 in hex L-key with the short arm cut to ≤ 0.35 in (9 mm).
  3. Turn about 1/6 of a turn per swing.
- **Unverified.** Key engagement depth in the #1 socket. An external hex is not needed.

**Cover inserts: heat-set (owner, 2026-12-06: "Go with heat set").**
- **Insert.** M2 brass heat-set inserts in the two cover bosses, as drawn: Ø3.2 × 4.3 mm bore,
  Ø7.2 mm boss.
- **Boss rule.** The wall is 2.0 mm (`AGENTS.md` §7). The boss is 2.25 × the insert diameter, inside
  the Stratasys Direct 2–3 × rule.
- **Not chosen.** Keensert KNCA with 3M 2216 epoxy, which Stratasys Direct recommends for SLS, was
  not chosen; it stays the fallback.
- **Open.** A pull-out and torque-out coupon in DuraForm PA CF (`allowables.json`: `insert_pullout`
  requires verification). Carbon fibre reduces melt flow into the knurls, so check the install
  temperature and whether the boss wall distorts.

**Aft nut simplified to a shop-made plate (owner, 2026-12-06).** Owner: "Don't overcomplicate the nut.
A simple steel shim with a tapped 6-32 or m2 threaded hole might be easier to make on my drill press
than to procure."

- **Size.** M2 only. A 6-32 thread (Ø0.138 in, 3.5 mm) and a #2-56 (Ø0.086 in, 2.2 mm) do not pass
  the CM07's Ø0.079 in (2.0 mm) lug hole.
- **Plate.** Steel, 0.150 × 0.150 × 0.047 in (3.8 × 3.8 × 1.2 mm), with the hole in the centre
  (marked from the diagonals). Drill 1.6 mm, tap M2 × 0.4, for about 3 threads. That is inside the
  1–3 mm normal engagement for an M2 6H thread (BFirst "Nuts_M", DIN 13).
- **Fit.** The case-side face stops 0.1 mm short of the case end. Slot clearance is 0.3 mm per face,
  so a hand-cut plate drops into a slot printed to ±0.4 mm.
- **Slot walls** (measured on the render): ceiling 1.5, radial outer 1.55, end wall 1.88–2.2 mm.
  All meet the 1.5 mm floor; no new waiver. No loose bodies.
- **Clamp.** The compression sleeve carries the clamp load, so the plate's bearing area no longer
  governs creep.
- **Sleeve candidate.** Hobby brass tube about 7/64 in (2.78 mm) OD might serve as the Ø2.8/Ø2.1
  sleeve. Dimensions UNVERIFIED; check that its ID is ≥ 2.05 mm.

**Forward-lug spring tab, sized (2026-12-06; `tools/brief_l_spring_tab.py`).** Indicative only;
ENGINEERING REVIEW REQUIRED.

- **Material.** 301 stainless, ASTM A666 Full Hard: tensile 185 ksi (1,275 MPa) min, 0.2 % proof
  140 ksi (965 MPa) min, E 28,000 ksi (193 GPa). Source: Atlas Steels 301/301L/301LN Grade Data Sheet,
  rev. 23/04/2021 (owner-supplied; `airframe/datasheets/AtlasSteels-301-301L-301LN-Grade-Data-Sheet-2021.pdf`).
- **Model.** A straight cantilever, clamped on the forward boss and loaded at its tip by the lug. The
  real tab bends along its route, so the straight model is an ESTIMATE.
- **Loads.**
  - Limit: 0.44 lbf (1.94 N), the peak outward reaction plus inertia.
  - Design: 0.98 lbf (4.37 N), × 2.25.
- **Criteria** (declared judgement):
  - preload stays at or above the limit load at the worst print stack (installed deflection
    − 0.4 mm);
  - stress at the design load ≤ the proof stress;
  - stress at preload ≤ 0.5 × the minimum tensile, against relaxation and fatigue (no fatigue data
    held).
- **Recommended:** **0.015 in (0.381 mm) × 0.236 in (6 mm)** strip, 0.79 in (20 mm) free length,
  installed with 0.059 in (1.5 mm) deflection.

  | Result | Value |
  |---|---|
  | Rate | 11.4 lbf/in (2.0 N/mm) |
  | Preload | 0.67 lbf (3.0 N); worst case 0.49 lbf (2.2 N) ≥ 1.94 N limit |
  | Stress at preload | 60 ksi (414 MPa) |
  | Stress at design load | 87 ksi (601 MPa); MS +0.61 to proof |

  19 of the 128 combinations searched pass.
- **Strip route, re-checked full width (2026-12-06).** The 6 × 0.381 mm strip, checked over its whole
  width against the option A pod and cover, clears both by ≥ 0.026 in (0.66 mm), above the 0.6 mm
  running clearance. Its contact moves to the lug's outer edge at Z 125; at Z 124 the wide strip
  came closer. `tools/brief_l_cover_options_fig.py` draws this route.
- **Still open.**
  - Fatigue and stress relaxation of 301 Full Hard under nacelle vibration: TEST.
  - Stock source. The owner's Trinity Brand 301 Full Hard shim link (item 1-8301120-5) is behind a
    Cloudflare check and could not be read here.

**Cover and forward hold-down: option A adopted (owner, 2026-12-06: "Go with option A").** Options
A–C were rendered with force vectors, part interactions and exterior views
(`docs/figures/brief_l_cover_options_{A,B,C}.png`, `tools/brief_l_cover_options_fig.py`). Owner
follow-up the same day: the tongue's corner bridges went from 5° to 8°.

As built (`nacelle_nozzle_servo_64mm.scad`):
- **Opening.** The upper edge moves from az 292 to 306 (`NSV_SPINE_AZ`).
- **Bosses.** Two floor-anchored M2 bosses, Ø0.28 in (Ø7.2 mm), at az 300, Z 127.5 and 146
  (`NSV_F1_COVER_SCREWS`). Each takes an M2 heat-set insert, Ø3.2 × 4.3 mm.
  - The forward boss moved from Z 124 to 127.5, because at Z 124 the tongue's end bridge
    overlapped it by 28.4 mm³.
  - The cover has a clearance pocket round each boss below its skin.
- **Old screw.** The aft-lower screw (253 / 156), which rendered as a sealed void, is gone.
- **Forward hold-down.** A 0.012 in (0.3 mm) stainless spring tab, clamped on the forward boss
  under the cover. It presses the forward lug's outer edge at Z 124.
  - The route was searched against both the pod and the cover; it clears both by at least
    0.031 in (0.79 mm).
  - Design load 0.98 lbf (4.4 N): 2.25 × (peak radial 0.36 lbf (1.59 N) + inertia).
  - The tab still needs a 0.3 mm recess in the cover underside at the boss.

Checks on the render:
- cover in one body; zero cover/pod overlap;
- bosses unclipped by the drive keep-out;
- only the pre-existing 0.76 mm³ void remains;
- servo-to-ESC A web 0.119 in (3.02 mm) ≥ 2.6 (`docs/figures/brief_l/measure_cover_optionA.json`).

**Still open.**
1. **Forward hold-down detail.** Strip width and rate, its relaxation, the boss-top recess, and the
   cover's aero load (REQUIRES VERIFICATION).
2. **Bosses, verified.** The boss-site zone came from the J1a boss search. Re-run
   `servo_cover_bosses.py` on the as-built geometry.
3. **Superseded.** The original open item, kept for the record: A preloaded stainless spring tab, or the cover's lug tab with an elastomer
   pad, pressing the forward lug onto the floor. It anchors on the upper-edge boss row
   (az about 297–306°) that the cover screws need, so it waits on the **cover-boss decision** from
   Brief J. The peak outward reaction at the forward lug must come from the drive's force set
   (REQUIRES VERIFICATION).
2. **The 1.5 mm walls around the slot** meet the printable floor but not the 2.0 mm rule. Owner
   waiver, or grow the pedestal radially.
3. **Coupon:** nut-slot print in flight orientation; five servo remove/refit cycles; preload loss
   (PA creep); vibration back-out; pull-out at 6.1 lbf (27.2 N).
4. **Drive tool** `nozzle64_f1_drive.py` still models pilots at both lugs and the old pedestal; it
   needs updating to the nut scheme.
5. **Port side,** after NAC-64-LEAD-AZ.

## Brief N — Wear of the unison-ring cam slot under the nozzle flap pins (2026-12-13)

> [!WARNING]
> **ENGINEERING REVIEW REQUIRED — this output is not a substitute for a qualified engineer.** Every
> result, calculation, and recommendation here must be independently reviewed and accepted by a
> properly qualified individual before it is applied to any system carrying risk to life or safety.

> [!CAUTION]
> A worn cam slot lets the flaps rattle and drift from the commanded exit area. A badly worn or
> broken slot can leave a flap free to swing, with loss of nozzle control.

**Status: DECIDED — N1, screwed** (owner, 2026-12-13: "Go with N1 screwed. Rebake the cg."). Built
2026-12-13: a 1/16 in C51000 plate (`nacelle_nozzle_wear_plate_64mm_{stbd,port}.{stl,dxf}`) with
2 × 1/16 in dowels and 3 × #0-80 SHCS inserted from the ring's inboard face into threads tapped in
the bronze. Heat-set inserts were not used: the 0.18 in (4.6 mm) radial band of the ring cannot hold a 0.079 in (2.0 mm) boss
wall. The pivot was re-converged and every 64 mm part re-baked. The bench wear test remains open.

> **Nozzle actuation life: 100,000 full strokes per nozzle. OWNER SPECIFICATION (2026-12-13).**
> This number is the owner's requirement for this aircraft. It is **not** taken from any standard,
> regulation or published practice. One stroke = closed to open, or open to closed. Revisit it when
> flight logs give a measured stroke rate.

**Question.** Each flap's 0.079 in (2.0 mm) stainless follower pin slides in a spiral slot cut into
the printed DuraForm PA CF unison ring. How should the slot be protected against wear?

**Trigger.** `docs/NOZZLE_64MM_LOAD_STUDY.md` section 8 (refined CFD). The slot carries 5.0 lbf (22 N) per pin at the design
load, after the 2.0 N return spring. The hinge moment is 1.65 times the earlier 1-D estimate; the pin force after the spring is about 1.74 times. Owner, 2026-12-13:
"Give me a /decision-brief for the cam slot."

**What we know.**

| Item | Value | Basis |
|---|---|---|
| Pin / slot | Pin Ø0.079 in (2.0 mm), slot 0.094 in (2.4 mm): 0.008 in (0.2 mm) clearance per side, slot depth 0.118 in (3.0 mm) | `nacelle_nozzle_iris_64mm.scad` (FOLLOWER_PIN_D, SPIRAL_SLOT_W, SPIRAL_SLOT_DEPTH) |
| Pin force, design | 5.0 lbf (22 N) per pin | Section 8: (189 - 15.5) N·mm / 7.84 mm lever |
| Contact pressure | about 530 psi (3.7 MPa), projected over 0.079 × 0.118 in | Calculated |
| Slide per stroke | about 0.60 in (15.3 mm): 23.75° of ring rotation at about 1.46 in (37 mm) radius | SCAD THETA_RING_REF_OPEN, PIN_R |
| Wear rate, neat SLS PA12 on stainless, dry | 3.2 to 4.8 × 10⁻⁴ mm³/N·m | Nar, Majewski, Lewis, Wear 522 (2023) 204873, Table 5 (content-checked) |
| Wear rate, CF-PA12 | 15 to 40 % lower than neat PA12 (relative only) | Gadelmoula and Aldahash, Polymers 15(15):3187 (2023) |
| Estimated wear, ring slot, no fix | about 0.010 in (0.26 mm) over the 100,000-stroke life, against 0.008 in (0.2 mm) clearance | Neat-PA12 bound spread over the slot face |
| Life requirement | **100,000 full strokes per nozzle: OWNER SPECIFICATION 2026-12-13, not from a standard** | Owner |

The estimate is a bound: it uses the neat PA12 rate, the design (V_NE, full-thrust) load on every
stroke, and a guessed stroke count. It could be 3 to 10 times pessimistic. Even so, it lands at the
clearance budget, so doing nothing is not a safe default.

**Options.**

| | N0 Leave as is, inspect | **N1 Bronze wear plate** | N2 Tribo-grade ring material | N3 Rolling follower | N4 Lower the pin load |
|---|---|---|---|---|---|
| What | PA CF slot as drawn; measure slot width at a set interval; replace the ring when worn | Laser-cut phosphor-bronze plate, about 0.040 in (1.0 mm), carrying the spiral slots, bonded and pinned to the ring's cam face; the printed slot widened as relief | Print the ring in a self-lubricating SLS powder (MoS2- or PTFE-filled PA12) | A miniature ball bearing on each flap pin runs in a wider slot | Lengthen the flap lever tab or re-phase the cam, so each pin carries less |
| Wear | Bound 0.26 mm per 1e5 strokes | Metal pair; no polymer wear in the slot | Lab blends cut wear 42–78 % (Nar 2023), **but no commercial SLS grade is verified** | Rolling: sliding wear removed | Wear falls with load; even halving it leaves 0.13 mm per 1e5 strokes |
| Mass, per nozzle | 0 | +0.27 to +0.41 oz (+7.7 to +11.5 g) ESTIMATE; see the N1 vs N2 comparison | About 0 | About +0.2 oz (+5 g), and a larger ring | About 0 |
| Change | None | Ring cam face recess; one new flat part (cheap to cut) | Second material and machine; supplier unknown | Ring and flap tab redesign; slot width 0.20 in (5 mm) for an MR52-size bearing (ASSUMED) | Kinematics, clash and servo travel all re-run |
| Risk | Unknown life; relies on inspection discipline | Bond line under impact; galling if the pin is also bronze (use stainless pin on bronze) | Unverified material; stiffness unknown | Most redesign, envelope growth | Biggest analysis load; the servo already lacks hold margin (section 8) |
| Evidence needed | Stroke count | Bench wear run against the PA CF baseline | Datasheet and coupon | Fit study | Full kinematics re-run |

**Recommendation:** see the N1 vs N2 comparison below. N0, N3 and N4 are dropped: N0 fails the
100,000-stroke life on the bound estimate, N3 is the largest redesign, and N4 still wears and costs
servo margin the drive does not have.

### N1 vs N2, in detail

**Load and motion at the slot (both options).** 5.0 lbf (22 N) per pin at the design point; 0.60 in
(15.3 mm) of slide per stroke; 100,000 strokes = 0.95 mi (1.53 km) of sliding per pin over the life.
Sliding speed about 0.25 ft/s (0.08 m/s), from a 0.2 s full stroke (ESTIMATE: the servo travel time
is not measured).

| Item | **N1 — bronze wear plate** | **N2 — tribo-grade SLS ring (igus iglidur i3)** |
| --- | --- | --- |
| What changes | A laser-cut C51000 phosphor-bronze plate carries the eight spiral slots and is bonded and dowelled into a recess in the ring's cam face. The pins run on bronze. The plate takes the bearing over its thickness; the printed slot below it is relieved so the pin's extra length runs in clearance. Options considered: 0.040 in (1.0 mm) or 0.060 in (1.5 mm); **built at 1/16 in (1.59 mm)**, relieved 0.016 in (0.4 mm) per side | The whole unison ring is printed in a self-lubricating SLS powder instead of DuraForm PA CF. Geometry unchanged |
| Bearing pressure on the slot | 1.0 mm plate: 1,600 psi (11 MPa); 1.5 mm: 1,060 psi (7.3 MPa); **as built, 1/16 in: 1,000 psi (6.9 MPa)** | 530 psi (3.7 MPa), the 3.0 mm slot depth unchanged |
| PV at the slot | 0.9 / 0.6 MPa·m/s; as built 0.55 MPa·m/s | 0.3 MPa·m/s |
| Dry-wear data | **None found for C51000 against stainless.** The nearest dry figure is ToughMet, a Cu-Ni-Sn alloy, dry PV limit 0.56–0.63 MPa·m/s (search result, not fetched). On that guide the 1.0 mm plate is over the limit and the 1.5 mm plate at it | **Manufacturer claims only:** "at least 3 times" the wear resistance of conventional SLS materials in igus's own tests (igus.com product 719 and blog, search results, not fetched; igus.com is not reachable from this session). No independent wear rate |
| Predicted wear over 100,000 strokes | Cannot be computed without a wear rate; low if the PV guide holds | About 0.0034 in (0.087 mm), if the 3× claim holds against the neat-PA12 bound: inside the 0.008 in (0.2 mm) clearance |
| Mass, per nozzle | Pre-build estimate +0.27 to +0.41 oz (annulus about 1,000 mm², slots not deducted). **As built: +0.31 oz (8.7 g)**, measured: the slots and holes remove about 30 % of the annulus (`tools/nacelle_mass_cg_64.py`) | About 0 (ring density not verified) |
| Ring stiffness | Unchanged PA CF ring (1,230 ksi / 8,500 MPa), plus the plate | **Unknown.** Tribo powders are usually unfilled polyamide, so expect PA12-class stiffness, about 1/5 of PA CF (inferred, not sourced). The ring also carries the servo ear load and the stop lugs |
| Temperature | PA CF ring: HDT 351 °F (177 °C) at 1.82 MPa | 230 °F (110 °C) stated by igus (not fetched) |
| Supply | Any laser or waterjet shop; C51000 sheet is a common stock | igus print service or a bureau licensed for the powder; US source not confirmed |
| New risks | Bond line under impact and thermal cycling (bronze vs PA CF expansion mismatch); galvanic couple bronze / stainless in salt air (small) | Ring creep and cam accuracy if the modulus is low; a second material and supplier; the claims are unverified |
| Evidence needed before flight | A bench wear run: stainless pin on C5100000 at 22 N, 0.08 m/s, 1.5 km | A datasheet (modulus, strength, density), a ring stiffness check, and the same bench wear run |

**Verdict.** On data alone, neither option is proven. N1 keeps the stiff, hot-rated PA CF ring and
turns the slot into a metal bearing, at a 0.5–0.8 oz aircraft mass cost and with no dry wear rate for
the pair. N2 costs no mass and, if igus's claim holds, meets the life with margin, but it trades the
ring's stiffness and temperature rating for a material nobody has verified.

**Recommendation (pre-decision): N1 at 0.060 in (1.5 mm), stainless pin on C51000.** Decided as N1, screwed, at 1/16 in (see Status); N0, N2, N3 and N4 were not selected, because a stiffness or creep
shortfall in the ring (N2's risk) moves every flap at once, while a wear shortfall in N1 is a
replaceable plate that inspection catches. Run the same bench wear test on both before committing,
which also gives N2 a fair hearing. Keep a stroke counter in the flight software either way, so the
100,000-stroke owner specification can be checked against real use.

**Sources and status.** Nar, Majewski, Lewis, Wear 522 (2023) 204873, Table 5 (content-checked:
neat SLS PA12 3.2–4.8 × 10⁻⁴ mm³/N·m on stainless). igus iglidur i3 claims: search results only,
UNVERIFIED. ToughMet dry PV: search result only, UNVERIFIED. C51000 density, modulus and expansion: REF-MAT-018 (verified 2026-12-13); it gives no dry wear rate. Bronze, igus and ToughMet values must be
confirmed from the makers' datasheets before either option is released.

**What the owner decided (2026-12-13):** N1, C51000, 1/16 in, screwed; life 100,000 strokes per nozzle (owner specification). The questions as originally posed:
1. Option N0–N4.
2. A nozzle-actuation life requirement (strokes, or flight hours with a stroke rate), so the slot can
   be sized against something real.
3. If N1: phosphor bronze C51000 (the default here) or another plate alloy, and bonded-and-pinned or
   screwed (#0-80 SAE) attachment.

## Brief O — The wing spar's open items: actuator record, CF allowable, airfoil data (2026-12-13)

> [!WARNING]
> **ENGINEERING REVIEW REQUIRED — this output is not a substitute for a qualified engineer.** Every
> result, calculation, and recommendation here must be independently reviewed and accepted by a
> properly qualified individual before it is applied to any system carrying risk to life or safety.

<!-- -->

> [!CAUTION]
> The spar carries the whole wing and nacelle load. A spar failure in flight drops a wing, and the
> aircraft is lost. Do not release the spar for flight on the 300 MPa stand-in allowable below.

**Status: DECIDED (owner, 2026-12-14: "yes, close by reference. Accept your recommendation.").**
O-1: SPAR-02 and SPAR-25-6 closed against D5. O-2: named tube with the maker's data, then the D7264
coupon (waiting on procurement). O-3: 2-D CFD on the root and tip sections.

**Question.** Four spar items keep S6 open. Which can close now, and what does each remaining one
need?

**Trigger.** The S6 exit review on 2026-12-13 found that two of the four items disagree with each
other, and that the disagreement was already settled in another document.

### What we know (spars)

| Item | What the WBS says | What is actually built | Finding |
| --- | --- | --- | --- |
| **SPAR-02** (bulkhead servo mounts) | "DS3225 stands"; bolt pattern open (DS3218MG + LibreServo_v4, Rev S1d) | BOM `SERVO-TILT` quantity **0**; `GM-TILT-20D` quantity 2 | **Stale.** The servo it sizes a pad for is not on the aircraft. |
| **SPAR-25-6** (actuator re-select) | "Continuous-rotation gearmotor or stepper closed on the AK7455" | Decision D5, `docs/TILT_ACTUATOR_SELECTION.md`, owner 2026-09-15, re-cut 2026-09-16 (Option 4): Pololu 20D 25:1 gearmotor, six-start m1 worm, 40T wheel, 14T/50T tip stage, 23.8:1 overall, spring-applied pin brake; AK7455 feedback | **The re-select is done.** The WBS line was never closed against D5. The trunnion is now in `serenity_assembly.py` (line ~801, `Nacelle_*_Trunnion`). |
| **SPAR-20-ALLOW** | No verified CF tube flexural allowable; FOS 9.1 uses a 300 MPa cross-ply stand-in | `SPAR-CF-20X16`, 0.787 × 0.642 in (20 × 16.3 mm) roll-wrapped CF tube, no named maker | **Tube chosen 2026-12-28 (owner):** Easy Composites 20 × 18 mm woven finish [REF-MAT-022]. FOS 4.5 on the stand-in. No published bending figure: coupon still owed. |
| **SPAR-20-AERO** | Section is no longer S1223 (t/c 17.7 % root, 26.7 % tip, `wing_airfoil_integrity.py`) | Re-lofted wing; `tools/wing_airfoil_integrity.py` PASS (sections valid and closed) | **Open; needs data.** Geometry is valid; lift and drag of the thickened section are not known. |

The D5 actuator still drives the same spar kinematics (SPAR-25-1, frozen 2026-08-29). The 17×
oversize note against the DS3225 no longer applies: the 20D's torque limit at the nacelle is
1.81 N·m (16.0 in·lbf) against the 0.143 N·m (1.27 in·lbf) shaft demand, D5 §1.

### Spar options

| Option | O-1: close the actuator conflict | O-2: CF allowable | O-3: airfoil data |
| --- | --- | --- | --- |
| **a** | **Close SPAR-25-6 and SPAR-02 by reference to D5.** Retire the DS3225 pad and bolt-pattern task. Carry D5's own open items (brake BRK-1..3, TILT-CTL-06 aero moment) in D5, not here. | **Name the tube and cite its maker's data.** Buy from a maker who publishes flexural strength and modulus for the exact layup. Add a REF-MAT entry. | **Run the existing CFD chain** (`tools/nozzle64_cfd` pattern, OpenFOAM v1912) on the root and tip sections at the cruise Reynolds number. |
| **b** | Keep both items open until the tilt bracket is bench-fit. | **Coupon test**: three-point bend (ASTM D7264) on cut lengths of the procured tube. Gives a lot-specific value. | Wind-tunnel or flight-derived lift curve. Slower; needs a flying airframe. |
| **c** | Re-open the actuator choice (servo again). Not supported: D5 §1a shows the alternatives cannot be built. | Keep the 300 MPa stand-in and accept the risk. **Not recommended** (see CAUTION). | Use S1223 data with a thickness correction. **Not recommended:** S1223 data does not cover 25 % t/c. |

| Criterion | O-1 a | O-2 a | O-2 b | O-3 a |
| --- | --- | --- | --- | --- |
| Cost | none | tube price difference | about 3 tube lengths plus lab time | compute time only |
| Time | today | one order | weeks | about a day per section |
| Evidence quality | decision already made | maker's typical value | measured, this lot | model; needs bench check |

### Spar recommendation

1. **O-1 a.** Close SPAR-25-6 and SPAR-02 against D5 today; it is bookkeeping, not a design change.
2. **O-2 a, then O-2 b before flight.** A named tube with published data removes the stand-in. The
   bend coupon confirms the lot.
3. **O-3 a.** Run 2-D CFD on both sections and mark every lift figure for this wing
   requires-verification until it is done.

S6's exit then depends only on O-2 and O-3, both of which need data from outside this session.

**Owner decides:** O-1 (close by reference: yes or no); the tube maker for O-2; whether O-3 CFD is
run in Theme N or moved to the aero theme.

---

## Brief P — Tear-out risk at the wear-plate screw counterbores in the unison ring (2026-12-13)

> [!WARNING]
> **ENGINEERING REVIEW REQUIRED — this output is not a substitute for a qualified engineer.** Every
> result, calculation, and recommendation here must be independently reviewed and accepted by a
> properly qualified individual before it is applied to any system carrying risk to life or safety.

<!-- -->

> [!CAUTION]
> If the ring cracks at a screw or dowel, the bronze plate can shift or lift. A shifted plate
> binds the flap pins, and the nozzle can jam at one exit area. A loose screw sits downstream of the
> fan, but it can still foul the flaps.

**Status: DECIDED — P1, P2, P3** (owner, 2026-12-14: "adopt all three no-cost recommendations").
Built 2026-12-14: dowel bores in the ring are slip fit (WP_DOWEL_PRESS = dowel + 0.05 mm), the
bronze dowel holes are 0.010 in radial slots (WP_DOWEL_SLOT), and build-guide step 2B-1 sets
0.25 in·lbf with blue threadlocker. P4 (move the cord groove) and P5 not adopted. Builds on Brief N.

**Question.** Can the three #0-80 counterbores and the two dowel bores in the printed DuraForm
PA CF ring tear out or crack in service or at assembly?

**Trigger.** Owner request 2026-12-13. The counterbore leaves a thin wall, and the cord groove sits
in the same band.

### Geometry (measured on `nacelle_nozzle_ring_64mm_stbd_print.stl`)

All holes are on r 1.488 in (37.8 mm), mid-way across the cam flange (r 35.5 to 40.1 mm).

| Feature | Z (mm above inboard face) | Size | Thinnest wall | To what |
| --- | --- | --- | --- | --- |
| Counterbore (screw head) | 0 to 1.6 | Ø0.116 in (2.94 mm) | **0.032 in (0.81 mm)** | inner flange face; 0.84 mm to the rim |
| Screw clearance hole | 1.6 to 6.4 | Ø0.069 in (1.76 mm) | **0.016 in (0.40 mm)** | cord groove root, Z 2.4 to 3.6 |
| Dowel press bore | 3.1 to 6.4 | Ø0.060 in (1.52 mm) | **0.021 in (0.54 mm)** | cord groove root, Z 3.1 to 3.6 |
| Floor under screw head | 1.6 to 6.4 | 0.189 in (4.81 mm) thick | — | plate pocket |

SLS PA walls under about 0.03 in (0.8 mm) are commonly treated as minimum printable; the provider's
figure is UNVERIFIED.

### Loads

- **In plane, service.** The flap-pin forces are mostly radial and cancel by symmetry. The
  tangential part is about 0.47 lbf (2.1 N) per pin, ring torque about 5.8 in·lbf (650 N·mm). The
  two dowels carry it: about 1.9 lbf (8.6 N) each, bearing stress about 240 psi (1.65 MPa). If the
  dowels were absent the screws would carry about 1.3 lbf (5.7 N) each; shear-out of the 0.81 mm
  wall at that load is about 100 psi (0.7 MPa). **Not a concern.**
- **Axial, service.** Only the plate's own mass under vibration: 0.31 oz (8.7 g). **Negligible.**
- **Assembly preload (governs).** Preload F = T / (K d), with d = 0.060 in and nut factor
  K = 0.2 (ASSUMED; `allowables.json` K is requires_verification). Head bearing annulus 0.0034 in²
  (2.19 mm²).

| Torque | Preload | Head bearing stress on PA CF |
| --- | --- | --- |
| 0.25 in·lbf (0.028 N·m) | 21 lbf (93 N) | 6,150 psi (42 MPa) |
| 0.5 in·lbf (0.056 N·m) | 42 lbf (185 N) | 12,300 psi (85 MPa) |
| 1.0 in·lbf (0.113 N·m) | 83 lbf (371 N) | 24,600 psi (170 MPa) |

Allowable used: 84 MPa tensile (DuraForm PA CF datasheet, XY) / 1.5 FoS / 1.15 fitting factor =
7,060 psi (48.7 MPa), ASSUMED (tensile stand-in); the P1 torque is provisional until the 48 h coupon check passes. The compressive bearing value is **requires_verification**; the tensile value
is a stand-in. That limits torque to **about 0.29 in·lbf (0.032 N·m)**. Punch-through of the 4.81 mm
floor is not a concern: 83 lbf over 0.057 in² (36.9 mm²) is about 1,450 psi (10 MPa) in shear.

- **Thermal mismatch.** C51000 bronze 17.8 × 10⁻⁶ /K (REF-MAT-018); PA CF CTE **UNVERIFIED**. For a
  CTE difference of 40 × 10⁻⁶ /K (ASSUMED) and a 90 °F (50 K) swing from assembly temperature, the
  distance between the two dowels (2.75 in / 69.8 mm apart) changes by **0.0055 in (0.14 mm)**. The
  bronze slip holes allow 0.001 in (0.025 mm) per side. The dowels must then push on their press
  bores, which have the 0.54 mm wall next to the groove.

### Failure modes

| Mode | Where | Driver | Rating |
| --- | --- | --- | --- |
| Head crush and creep (preload lost) | counterbore floor | over-torque; sustained preload | **High** above 0.5 in·lbf; medium at 0.25 (PA creeps) |
| Wall split from the counterbore | 0.81 mm walls | head bearing pushes material out sideways at high torque | Medium; follows from head crush |
| **Wall split into the cord groove** | 0.40 mm next to the clearance hole | screw shank pressed sideways by thermal mismatch; print porosity | **Medium-high** |
| **Dowel bore split into the groove** | 0.54 mm next to the press bore | press-fit hoop stress plus thermal push | **High** |
| Shear-out by service load | all walls | 0.47 lbf per pin | Low |
| Thread strip in bronze | plate | about 4.9 engaged threads in 1/16 in C51000 | Low; the screw yields first |
| Screw backs out | — | low preload plus vibration | Medium without a locker |

### Counterbore options

| Option | What changes | Effect | Cost |
| --- | --- | --- | --- |
| **P1** Torque limit + threadlocker | Specify 0.25 in·lbf (0.028 N·m) max, a calibrated micro-driver, and medium-strength threadlocker in the bronze threads | Keeps head stress at 42 MPa, under the 48.7 MPa limit; the locker holds the screw without preload | none; check the locker is compatible with PA (UNVERIFIED) |
| **P2** Slot both dowel holes radially in the bronze | DXF change: each slip hole becomes a 0.010 in (0.25 mm) radial slot | Thermal growth goes radial and free; the dowels only key rotation. The plate stays centred by its 0.004 in (0.1 mm) pocket fit | none (laser/waterjet) |
| **P3** Dowel slip fit in the ring, not press | Ring bore = dowel + 0.002 in (0.05 mm); retain the dowel by the plate | Removes press-fit hoop stress from the 0.54 mm wall | none; the dowel can fall out before the plate goes on |
| **P4** Move the cord groove to Z 5.0 or narrow it | Re-cut groove; re-check flap-spring cord travel | Restores a full wall beside the holes | re-bake; cord path re-check |
| **P5** Smaller counterbore (+0.25 mm, not +0.5) | Wall 0.81 → 0.96 mm | Small gain; SLS hole tolerance may stop the head seating (UNVERIFIED) | re-bake |

### Counterbore recommendation

**P1 + P2 + P3 now; P4 at the next ring re-bake.** P1 removes the governing assembly mode. P2 and P3
remove the thermal and press-fit loads from the two thinnest walls, at no cost. P4 removes the
0.40 mm and 0.54 mm ligaments themselves. Hold P5: it gains little and may cause a fit problem.

Bench check before release: torque three ring coupons to 0.25, 0.5 and 1.0 in·lbf and section
them; hold one at 0.25 in·lbf for 48 h at 140 °F (60 °C) and re-check breakaway torque.

**Owner decides:** adopt P1–P3 (yes or no); move or narrow the cord groove (P4); the torque value.

## Brief K — The servo-cover-to-ESC-A standoff: what the 10 mm buffer was, and what replaces it (2026-11-30)

> [!WARNING]
> **ENGINEERING REVIEW REQUIRED — this output is not a substitute for a qualified engineer.** Every
> result, calculation, and recommendation here must be independently reviewed and accepted by a
> properly qualified individual before it is applied to any system carrying risk to life or safety.

> [!CAUTION]
> These checks inform engineering judgment; they do not replace it. Applying unreviewed results to
> the aircraft can cause equipment damage or loss of the aircraft.

**Status: for owner decision.** Adversarial review cycle 1 is closed; see the end of this brief.

**Question.** What standoff must separate the CM07 servo's cover opening from ESC A, and on what
grounds?

**Trigger.** The Brief J cycle-2 review found that the recommendation turns on where the 10 mm
buffer is measured to. Owner, 2026-11-29: "I can't remember the reason for the 10mm buffer. Is there
a first principles reason for it or is it arbitrary? Use /decision-brief and give me solid grounding
for the spacing and standoff."

**Where the 10 mm came from.** It was a design-maturity reserve, not a physical standoff. On
2026-10-04 the owner asked for a "Z buffer for unfinished linkage". The servo keep-out became "from
Z 128 (pocket 138, minus a 10 mm buffer)" (`airframe/wings-nacelles/WBS.md`, 2026-10-04 follow-up;
`CLAUDE-MEMORY.md`). A search of the docs, plans, handoffs, tools and commit messages found **no
other stated reason** (no EMI, heat, service or wiring reason).

Its meaning has already changed once:
- It began as a reserve measured **forward from the servo pocket**, to protect ESC planning.
- It was later restated as "cover 4 mm ahead, 10 mm owner buffer -> Z 107.35"
  (`tools/esc70_design_f1.json`).
- In Brief J it became 10 mm **aft of the ESC board end**.

**What it reserved for is now mostly designed.** F1-B exists with its lugs, sweep and clearances,
and it grows *aft* of the servo (bellcrank pivot Z 5.95 in / 151 mm). Not everything is finished:
- Brief J (lug retention and station) is still open.
- The CM07 lead exit and harness route are undesigned.

So retiring the reserve is a judgment that nothing unfinished needs room *ahead* of the servo. It is
not a proven fact.

**What the spacing has to provide.** Each term is sourced in `tools/brief_k_buffer_fig.py`.

| Term | Value | Source | Basis |
|---|---|---|---|
| ESC A logic board end | Z 4.150 in (105.4 mm) | `ESC_BAYS` (G1) | Datum. |
| ESC A cover rebate past the board | 0.315 in (8.0 mm) | `ESC_LEDGE_W`; rebate edge Z 4.465 in (113.4 mm) at az 245–296, measured from `esc_bay_footprint` by the reviewer | ESC A's cover lands and screws on this band. |
| Land between the two rebates | 0.079 in (2.0 mm) | `AGENTS.md` §7, the default where the load category is unstated | **Convention, not a derived load requirement.** Both openings are rebates 0.06 in (1.5–1.6 mm) deep over continuous skin. The land carries no screw load. It keeps the two covers' edges separate and printable. |
| Print tolerance, **both edges** | 2 × 0.012 in (2 × 0.3 mm) | `docs/MATSPEC_SLS_PA_CF.md` (a design value until the bureau states its own; the row there is uncited; ±0.3 % gives ±0.35 mm at Z 116) | Each rebate edge can move toward the other. |
| Running clearance, opening to lug | 0.024 in (0.6 mm) | `NSV_CLR` | The servo lifts out through its own opening. |
| **Forward lug** | **Z ≥ 4.591 in (116.6 mm)** | sum | |

**The rule applies to every web, not one.** The same land + tolerance applies to every edge where a
servo cut meets an ESC cut. That includes the servo opening's lower edge against ESC A's *power*
bay rebate, which runs beside the servo. The lower edge was moved to az 251.5° ad hoc, after a
measured 1.7 mm web.

Measured on the F1 render (Brief J, `tools/brief_j_measure.py`), servo cuts to ESC A's cuts:
- **J1a: 0.120 in (3.04 mm). Passes** the 2.6 mm rule.
- **J2: 0.089 in (2.25 mm). Fails** by 0.014 in (0.35 mm).

**Other proximity effects.**
- **Thermal (the real proximity risk, and not axial).** ESC A's power bay (az 210, Z 111.1–157.4)
  sits *beside* the servo pocket, 2.25–3.04 mm away. The logic bay, which is ahead of the servo,
  dissipates little. The estimates disagree and none is measured:
  - Issue #23 gives the hotter ESC's channel as 160 °F (71.3 °C), G1, analytical.
  - The repo's optimiser gives 154.6 °F (68.1 °C) (Brief G).
  - The CM07 is rated 14–149 °F (−10 to +65 °C) [REF-ACT-006]. The servo also holds the nozzle at
    0.91–1.27 W in a sealed pocket (Brief D).
  - A channel-air figure is not a case temperature. The combined estimate (ESC A's bay plus the
    servo's own heating) is in the standoff audit below.
  - Result: spacing barely matters; a thermal pad to the duct-cooled floor is what's needed
    (ESTIMATE).
- **Electrical.**
  - The ESC's 0.295 in (7.5 mm) creepage applies inside the ESC (issue #23), not between the ESC
    and the servo.
  - The servo signal is a 3.3–5 V, 333 Hz pulse (KST_CM07.json).
  - No cited requirement sets a board-to-servo spacing. The coupling path is the harness, which is
    still undesigned.
- **The servo cover's own screws.** An M2 insert (Ø0.126 in / Ø3.2 mm) needs its centre at least
  0.142 in (3.6 mm) from any cut edge (1.6 + 2.0), stated as a rule the way `ESC_BOSS_INSET` is for
  the ESC. This fixes the Brief J cycle-2 review's cover-screw issues (J-M1/J-M2).

**Options.**
- **K1 — Retire the reserve; every servo-to-ESC cut web ≥ 2.0 mm (convention) + 2 × 0.3 mm
  tolerance.** Forward lug Z ≥ 4.591 in (116.6 mm). Keyed to `ESC_LEDGE_W`, so it tracks a change to
  ESC A's cover band. Includes the combined thermal check.
- **K2 — Keep "10 mm", measured from ESC A's board end.** Forward lug Z ≥ 4.567 in (116.0 mm).
  - Within 0.6 mm of K1, but with no reason attached and no side-web rule.
  - It does not follow the ESC band: a 6 mm band would leave a 4 mm land, and a 12 mm band would
    make the rebates overlap.
- **K3 — Keep "10 mm", measured from the optimiser line Z 107.35.** Forward lug Z ≥ 4.644 in
  (117.95 mm). This builds in the optimiser's 0.077 in (1.95 mm) of slack.
- **K4 — Abut or merge the two rebates.** The skin under them is continuous, so a shared land or
  one stepped rebate is buildable, and the lug could then move forward freely.
  - It gives up cover independence: one cover edge would seal against the other, and removing one
    cover disturbs the other.
  - It needs a cover-edge design that does not exist.

![Brief K](figures/brief_k_buffer.png)

| Check | K1 | K2 | K3 | K4 |
|---|---|---|---|---|
| **Statics and dynamics** | The land carries no screw load; both covers land on their own rebates. The real failure modes are edge chipping and cover-edge bearing during removal. Neither is computed: no cited allowable for a 0.06 in (1.5 mm) SLS land edge. | Same. | Same. | One shared edge takes both covers' removal loads. Not computed. |
| **Function** | The servo lifts out 0.6 mm clear of the lug; covers independent. | Same. | Same. | Removing one cover disturbs the other. |
| **Structural integrity** | Every web ≥ 2.6 mm after worst-case tolerance on both edges. | Forward land 2.0 mm only while the ESC band stays 8.0 mm; no tolerance; no side web. | Forward land 3.95 mm; no side web. | No land. |
| **Mechanism** | Not affected: moving parts never cross a web. | Same. | Same. | Same. |
| **Weight and balance** | No material moves. | Same. | Same. | Same. |
| **Canonical shape** | OML unchanged. | Same. | Same. | Same. |
| **Effect on Brief J** | J1a passes: forward land 3.4 mm, side wall 3.04 mm. **J2 fails its side wall (2.25 against 2.6)**. Moving its opening edge about 0.5° would fix it, at the cost of the servo's lift-out margin (cycle-2 review: about 2° spare). | J1a and J2 pass (side web unchecked). | **J1a fails by 0.55 mm.** J2 passes. | Both pass. |

**Bottom line.** Recommend **K1**.
- **The 10 mm was arbitrary.** It reserved room for a linkage that has since been designed.
- **The spacing between the two covers is a convention.** It is a 2.0 mm land between two cover
  rebates, with tolerance on both edges. It is not a first-principles load requirement, and K1 says
  so. It should apply to every web between the servo and ESC A, not only the forward one.
- **For J1a the choice is nearly moot.** K1, K2 and K4 all pass it; only K3 fails it. The real
  effects of choosing K1 are rejecting K3, catching J2's 2.25 mm side wall, and keying the rule to
  ESC A's cover band.
- **The real proximity risk is thermal.** ESC A's power bay sits beside the servo, and the servo
  heats itself while holding the nozzle. That needs a combined thermal check, which no spacing rule
  provides.

**Still unverified.**
- The thermal figures: two analytical estimates that disagree (154.6 and 160 °F), none measured; and
  the servo's case temperature.
- The SLS tolerance (bureau to state it).
- Edge-chipping strength of a 0.06 in (1.5 mm) land.
- Whether a hollow-skin cavity sits under the servo rebate floor in this Z band. If it does, the
  rebate floor governs.
- The CM07 lead and harness route.

**If chosen (K1).**
- Replace "10 mm owner buffer" in both `tools/esc70_design*.json` with the stack, keyed to
  `ESC_LEDGE_W`.
- Search default `--lug-z-min 116.6`: **done (pre-applied 2026-11-30 with the standoff audit;
  revert if K2, K3 or K4 is chosen)**.
- SCAD asserts: every servo-to-ESC cut web ≥ 2.6 mm.
- Cover-screw centres ≥ 3.6 mm from any cut edge.
- Open WBS NAC-64-SERVO-THERMAL (ESC A power bay plus the servo's own heating).
- Brief J then compares J1a and J2 under K1. J2 needs its side web fixed.

**Adversarial review.**
- **Cycle 1** (fresh-context reviewer, 2026-11-30): **stands with changes**; no finding flips K1
  against K2 for J1a.
  - **M1** (the rule was applied to one web only; J2's side wall fails it): **fixed** (above).
  - **M2** (tolerance on one edge only): **fixed** (2 × 0.3 mm; lug Z ≥ 116.6).
  - **M3** (2.0 mm is a convention for a land, not a wall): **fixed**, stated plainly.
  - **M4** (missing option, merged rebates): **fixed** (K4).
  - **M5** (its meaning changed; unfinished work remains): **fixed** (above).
  - **M6** (thermal source and comparison): **fixed**. Both estimates are given, it is labelled a
    screening flag, and the servo's own heating is added.
  - **m1** (cover-screw rule): **fixed**.
  - **m2** (units): **fixed** in the text; the figure axes stay metric.
  - **m3** (callout grade): **rebutted**. The WARNING is the engineering-review banner every brief
    carries (DOC_TEMPLATES); the hazard callout is the CAUTION.
  - **m4** (statics borrowed from the skin case): **fixed**. The real failure modes are named and
    left open.
  - **m5** (the choice is moot for J1a): **fixed**. Stated in the bottom line.
- **Strongest case against K1** (the reviewer's). K1 replaces an unexplained number with a
  convention applied to a 0.06 in (1.5 mm) land. The thermal risk, which matters more, is left as
  an open item. Part of what the reserve was protecting (Brief J, the harness route) is still
  unfinished.

### Standoff audit — servo and ESC A (owner direction 2026-11-30)

Owner: "Remove unnecessary standoff limitations. Verify that only legitimately required spacing is
reserved. This includes best estimate thermal requirements. But they must be labeled appropriately."

Every spacing between the CM07 servo, its drive and ESC A was traced to a basis and then kept or
removed.

| Spacing | Where | Was | Disposition | Basis now |
|---|---|---|---|---|
| Servo to ESC "owner buffer" | `esc70_design*.json`, `--lug-z-min` | 10 mm | **Removed** | Reserve for the undesigned linkage (2026-10-04). Replaced by the K1 stack: land 2.0 + 2 × 0.3 + `ESC_LEDGE_W` 8.0 = 10.6 mm from ESC A's board end to the servo opening; lug Z ≥ 116.6. The optimiser's numeric keep-out stays until Brief J sets the servo station; the bays can then only grow. |
| Moving parts to the inside of the cover | `nozzle64_f1_drive.py` `CLR` | 1.0 mm | **Reduced to 0.6 mm** | No stated basis. 0.6 mm = 2 × the SLS ±0.3 mm design tolerance, the running clearance used everywhere else in the drive. |
| Running clearance, servo case and moving parts | `NSV_CLR`, drive case groups | 0.6 mm | Kept | 2 × the SLS ±0.3 mm tolerance (MATSPEC, design value). |
| Every servo-cut to ESC-cut web | measured by `brief_j_measure.py` (`web_pass`) | ad hoc (az 249 proxy, edge moved to 251.5) | **Kept, as a measured gate** | Land 2.0 mm (§7, convention) + 2 × 0.3 mm = 2.6 mm. The az 249° keep-out in the drive tool is only a search proxy; the measured web is the gate. |
| Bays to the nozzle housing | `ESC_BAYS` assert | 2.0 mm | Kept | §7 wall. |
| Search margin beyond the keep-out | `--keepout-extra` | 2.5° used for J1a | **Default 0** | It was a search aid. The measured web decides. |
| **Thermal: ESC A power bay to the servo** | new, `tools/servo_thermal_standoff.py` | none | **No spacing reserved; a heat path is required instead (ESTIMATE)** | See below. |

**Thermal requirement (ESTIMATE).** `tools/servo_thermal_standoff.py` uses a one-node model of the
CM07 case with three paths: to ESC A's power-bay air, through the duct-cooled floor, and through the
cover. Inputs:
- hot day 104 °F (40 °C, ASSUMED);
- bay air 188 °F (86.3 °C), from issue #23 scaled with ambient (ESTIMATE);
- servo holding heat 1.27 W (ESTIMATE);
- PA CF k swept 0.15–1.2 W/m·K (not published).

Results:
- **Spacing does almost nothing.** Going from a 2 mm to a 3 mm wall to the bay changes the case
  temperature by 0.1–1.6 K, and a thicker wall is slightly *hotter*: it insulates the case from
  the duct-cooled floor. No wall thickness up to 0.79 in (20 mm) brings the case under 149 °F
  (65 °C) while the servo floats in its 0.6 mm air gaps: 226–262 °F (108–128 °C) in hover.
- **What works is seating the case on the duct-cooled floor through a 0.020 in (0.5 mm) thermal pad
  (k 3, typical).** This assumes the fan runs whenever the servo is powered and heavily loaded, and
  the model takes the duct film coefficient from the hover duct velocity. With the pad, the case is
  137–141 °F (58.6–60.8 °C) for k 0.8–1.2: within the rating, with little margin. At k 0.45 it is
  150 °F (65.6 °C), just over the 149 °F (65 °C) rating. At k ≤ 0.25 it is 165–185 °F (73.9–85.2 °C).

**The legitimate thermal requirement is therefore a heat path, not a standoff.** It is:
- the case seated on the pocket floor through a thermal pad;
- a measured PA CF k, or a bench test.

It is open as WBS NAC-64-SERVO-THERMAL. All figures are ESTIMATE: the bay air temperature is
analytical, the ambient is ASSUMED, and k is not published.

## Brief Q — How the 10 AWG power reaches ESC A's power bay (2026-12-20)

> [!WARNING]
> **ENGINEERING REVIEW REQUIRED — this output is not a substitute for a qualified engineer.** Every
> result, calculation, and recommendation here must be independently reviewed and accepted by a
> properly qualified individual before it is applied to any system carrying risk to life or safety.

<!-- -->

> [!CAUTION]
> A 10 AWG feed that runs under a skin thinner than the rule, or rubs another service path, can
> chafe through its insulation. A shorted feed stops one fan and, fed by the battery, can start
> an insulation fire in the nacelle (aircraft loss; a WARNING only if people are under the hover
> or near the aircraft). A wrong choice here also costs a re-print of both pods.

**Status: DECIDED — Q6** (owner, 2026-12-21, decision card: "Go back to Q6"). The owner first chose
Q4e (2026-12-20). Building it found two faults the brief had missed: the motor-2 lead vane cannot
move to az 268, because its aft escape slot (r 1.37–1.56 in) would run through the nozzle servo
pocket (az 252–298, r ≥ 1.42 in, Z 4.80–6.30 in); and the power board's phase pads (J4) sit at its
forward end. With the vane kept at az 210 (owner card, 2026-12-20), the motor-2 leads need a
2.5 in run to the pads. The best smooth route found had 0.19 in bends against the 0.34 in (3 × OD)
rule, and it ran 0.035 in into the nav lead's dam
(`tools/nacelle64_motor2_phase_route.py`, reverted with the swap). The owner then returned to the
recommended Q6. The analysis below is kept as issued. Adversarial review: cycle 1
"does not stand", cycle 2 "stands with changes"; both reconciled below.

**Question.** How should each nacelle's four 10 AWG power conductors get from the tilt joint to the
two ESC power boards (A power at az 210, Z 4.37–6.20 in (111.1–157.4 mm); B power at az 78,
Z 2.89–5.26 in (73.4–133.7 mm))?

**Trigger.** The ESC A logic-bay fit check (owner request, 2026-12-20) found that ESC A's two power
jumpers have no legal path from the disconnect bay: the only open way runs through the forward ring
(0.157 in (4.0 mm) throat after the owner's option A passage, commit 26112fa) and over the A logic
board (0.205 in (5.2 mm) including the cooling lane), both under the 0.207 in (5.3 mm) nominal OD
of Daburn 2617/10 [REF-PWR-016]. The owner then chose to re-site the disconnect bay aft (option C) at the
outboard flank, az 156 (site C1). The next check showed C1 does not fit as described, and the owner
asked for this brief: "Do a full /decision-brief taking everything into consideration."

**If nothing is decided.** ESC A has no buildable power path; the pods cannot be printed with the
70 A ESCs installed, and the 26112fa passage stays in the pod without a purpose.

**Bound by.**

- OD-17 option D (owner 2026-11-11): the four feeds cross the tilt joint in the spar bore and bend
  chamber; their pod channels end at the disconnect-bay studs.
- NAC-64-ASM-03 (owner 2026-11-08): the disconnect bay and its 0.138 in (3.5 mm) stud insert at
  Z 2.41 in (61.09 mm), pylon face.
- Owner cards 2026-12-20: option C (re-site the disconnect bay aft) and site C1 (az 156). **Q1, Q4
  and Q6 below reopen both;** they were chosen before the C1 fit check.
- NAC-64-SERVO-PAIR (owner option A, 2026-12-20): the lune leads and the 0.197 in (5.0 mm) servo
  stub from the A logic bay to the servo pocket. Every option here keeps them where they are.
- Brief B option B1 / NAC-64-LEAD-AZ (built 2026-12-06): bay azimuths and the stator lead vanes.
- Skin 0.060 in (1.524 mm) PA12-CF over channels, non-load-bearing (owner 2026-12-19, 2026-12-20);
  dam 0.071 in (1.8 mm) between service paths (NAC_DAM_R); duct wall 0.100 in (2.54 mm).
- Bend ≥ 3 × OD on the centreline for 10 AWG and smaller [REF-NASA-001 Table 7-1].
- Brief I X3 (owner 2026-11-28): the largest outward pad accepted so far is 0.038 in (0.96 mm).
- NAC-64-DESIGN-AMPS: 44 A sustained per fan (ESTIMATE), 57–63 A short-time.

**Bottom line.** Recommend **Q6: keep the built disconnect bay and studs, and make the four in-pod
jumpers thin-wall 10 AWG ETFE (GS22759-34-10, per AS22759/34, 0.134 ± 0.004 in (3.40 ± 0.10 mm)
OD)** instead of silicone. A 0.134 in wire needs a 0.177 in (4.5 mm) channel instead of 0.256 in
(6.5 mm), and with that all four jumpers route with margin on every rule on the exact mesh (skin
+0.013 in (+0.32 mm) worst, dam +0.024 in (+0.61 mm)), with **no outward pad and no rework of a
decided part**. The B pair goes in ventrally (1.5 and 2.6 in (37 and 66 mm)); the A pair cannot use
the gap behind the H1 housing (the servo stub and lune leads are there), so it runs ventrally round
the forward ring and up the outboard flank (7.0 in (177 mm) each). The same wire in the swapped
layout (Q4e) also fits, 3 g (0.12 oz) lighter per nacelle, but needs the ESC A slot, the motor-2
lead vane and the H1 housing redrawn. Silicone jumpers fit only with a pad (Q4, 0.029 in) or not
at all (Q1, Q5); Q2 and Q3 change the mould line by 0.100–0.143 in (2.5–3.6 mm).

### Brief Q: what we measured

Three tools, all committed, all run on today's pod (`nacelle_pod_64mm_tandem.scad` at 26112fa plus
the lune leads of f05fb1b):

- `tools/nacelle64_esc_feed_options.py` voxelises every service path at 0.020 in (0.5 mm),
  including the lune-lead channels and the servo stub. For each option it routes **every wire in
  turn**, each blocking the next within one OD, in both orders (A pair first, B pair first). A
  jumper starts in the open pocket within 0.20 in (5 mm) of its own stud (the ring lug turns about
  the stud) and ends in the forward 0.47 in (12 mm) of its power bay, end or side (the battery pads
  J5A/J5B sit 0.18 in (4.6 mm) behind the board's forward edge). It reports the largest channel
  that connects and the shortest centreline at that radius (string-pulled: a length lower bound).
  Every option, Q6 included, is routed at the largest radius that connects (the widest clearance);
  the exact check below is what tests the rules.
- `tools/nacelle64_esc_feed_exact.py` re-measures each centreline every 0.010 in (0.25 mm) against
  the rendered **meshes** (exact point-to-triangle distance). The voxel margins were optimistic by
  up to 0.03 in (0.7 mm) where a taut path cuts a corner, so the verdicts use the exact numbers.
- `tools/brief_q_esc_feed_fig.py` draws the sheet.

Exemptions, and why: points inside the open disconnect pocket are not checked (the lugs sit on
their studs there); the target bay's wall is exempt within 0.32 in (8.05 mm) of the path's end (the
wire enters its bay); Q4's A pair may cut the H1 housing wall at the az 268 slot (that is the
option); the feed galleries are **not** obstacles (they were drawn for the feeds; the loose signal
leads laid in them are not modelled). In Q6 the B pair runs 1.2–1.5 in (31–37 mm) in the
disconnect-to-B gallery and the A pair only its first 0.4–0.5 in (10–12 mm) at the pocket mouth.

![Brief Q check sheet](figures/brief_q_esc_feed_checks.png)

### Brief Q: the options

| | Q1 Keep the bay, silicone jumpers | Q2 C1: bay at the outboard flank, az 160 | Q3 Raise the H1 housing 0.10 in | Q4 Swap ESC A's power and logic bays | Q4e Q4 with ETFE jumpers | Q5 No disconnect bay: feeds straight to the boards | **Q6 Keep the bay, thin-wall ETFE jumpers** |
| --- | --- | --- | --- | --- | --- | --- | --- |
| What changes | jumper channels only | new outboard pocket, insert, cover; all 4 feeds round the forward ring | housing top +0.10 in (2.5 mm); power laid over the A logic board | A power board to the az 268 slot; vane 210 → 268; motor-2 slot; housing | as Q4, plus a new BOM wire row | feeds run on from the bend chamber; NAC-64-ASM-03 bay retired | jumper channels; new BOM wire row |

### Brief Q: the checks

| Check | Q1 | Q2 | Q3 | Q4 | Q4e | Q5 | Q6 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **Electrical** (I²R in one pod at 44 A, all 4 conductors) | 5.2 W | 6.2 W (jumpers not routed) | not measured | 5.5 W | 4.9 W | no route | **5.4 W** |
| **Function** (all 4 wires reach their pads) | **no**: A− best channel r 0.070 in (1.77 mm, B first) or 0.117 in (2.96 mm, A first) vs 0.128 in (3.25 mm) rule | yes, all 4 round the ring, 7.6–10.9 in (192–278 mm) vs 2.3–2.7 in (59–68 mm) today | not re-measured | yes; 3 of 4 wrap, 6.1–7.3 in (155–184 mm) | yes; A− 1.0 in (26 mm) into the slot, A+ and B− wrap | **no**: only B+ routes | **yes**: B 1.5, 2.6 in; A 7.0 in each |
| **Structural integrity** (worst exact margin; skin 0.060 in, dam 0.071 in) | skin −0.060 in (−1.53 mm), dam −0.074 in (−1.87 mm), duct −0.056 in (−1.42 mm) | ring skin −0.062 in (−1.57 mm, voxel) | not measured | skin −0.029 in (−0.73 mm) over 0.72 in (18 mm); B dam +0.008 in | skin +0.017 in (+0.43 mm); B dam +0.039 in; A+/B− spacing −0.004 in (−0.10 mm) at one point | — | **skin +0.013 in (+0.32 mm), dam +0.024 in (+0.61 mm), duct +0.019 in (+0.47 mm)** |
| **Mechanism / interactions** | — | crosses the ring webs, motor-1 conduit, nav light at az 180 | power over a live logic board | stator vane and motor-2 lead (NAC-64-LEAD-AZ) reopened; slot +0.31 in (7.9 mm) | as Q4 | — | none reopened; A pair passes forward of B power and up the outboard flank |
| **Weight** (10 AWG in one pod) | 53 g (1.86 oz) | 63 g (2.23 oz) | not measured | 55 g (1.95 oz) | 37 g (1.29 oz) | — | **40 g (1.40 oz)** |
| **Harness, fastener, mounting fit** | built studs | stack needs r 1.875 in (47.6 mm); skin r 1.732–1.831 in (44.0–46.5 mm) | not re-measured | built studs | built studs | 4 new disconnects (no part chosen) | built studs; lug crimped in the pocket after threading (sequence UNVERIFIED) |
| **Thermal** | wire temperature in a foam-walled channel NOT computed for any option; NAC-64-FEED-THERM tests only the spar run | | | | | | ETFE rated 150 °C (302 °F) [verified_feed_wire.md Q2], as the silicone [REF-PWR-016] |
| **Canonical shape** (outward pad to restore 0.060 in skin, or the part) | 0.060 in (1.53 mm), and still no A− route | 0.143 in (3.6 mm) cover | 0.100 in (2.5 mm) housing | 0.029 in (0.73 mm) pad | none | — | **none** |

Copper lengths are string-pulled lower bounds from the stud, not bend-smoothed, with the better
routing order (B pair first for Q1, Q4 and Q5; A pair first for Q4e and Q6, whose B-first routes
also pass every rule, with skin +0.007 in (+0.17 mm) worst). Q4 and Q4e dam margins are for the B
pair only, because their A pair is meant to cut the housing at the slot. Port pods are the X-mirror (NAC-64-LEAD-AZ), so each number is per nacelle. Masses use
69.5 g/m for Daburn 2617/10 (BOM WIRE-10AWG) and the Glenair maximum 32.4 lbm/1000 ft (48.2 g/m)
for GS22759-34-10; resistances 1.08 Ω/1000 ft nominal and 1.26 Ω/1000 ft maximum (mixing nominal
and maximum is conservative for Q6). The Glenair values are from
[`research_notes/UAV ESC wire market survey/verified_feed_wire.md`](../research_notes/UAV%20ESC%20wire%20market%20survey/verified_feed_wire.md)
Q2, read on the manufacturer's sheet on 2026-11-11.

### Brief Q: each option in plain words

- **The gap behind the H1 housing is taken.** Between the housing's aft edge (Z 4.43 in (112.5 mm))
  and A power's forward end (Z 4.37 in (111.1 mm)) runs the servo stub that carries both servo
  leads, plus the lune leads near it. With them counted as obstacles, no A wire of any gauge used
  here passes there. Every option's A pair therefore wraps the forward ring to reach A power from
  the outboard side, and the ring at Z 2.1–3.4 in (54–87 mm) is where the skin runs thin.
- **Q1 (keep the bay, silicone).** B+ goes straight in. The second A wire has no legal route at
  all: the widest channel it gets is 0.070 in (1.77 mm) radius against the 0.128 in (3.25 mm) rule.
- **Q2 (C1).** The pocket stack (bore wall, insert, lug, wire, cover) needs r 1.875 in where the
  skin is r 1.732–1.831 in, so the cover stands 0.045–0.143 in (1.1–3.6 mm) proud; the four-feed
  ribbon in the ring is 0.062 in short of skin (B−) and adds about 25.7 in (652 mm) of 10 AWG per
  nacelle.
- **Q3 (raise the housing).** From the card-2 study: a 0.30 in (7.6 mm) cableway over the board if
  the housing rises 0.10 in. Not re-measured; the power would lie on a live logic board, and the
  0.100 in rise is 2.6 × the largest pad the owner has accepted.
- **Q4 (swap).** All four silicone wires route, three of them round the ring, with a 0.029 in pad.
  The power board (1.81 in (46 mm) long) does not fit the 1.50 in (38 mm) logic slot, so the slot
  grows 0.31 in, the motor-2 lead vane moves 210 → 268 (reopening NAC-64-LEAD-AZ) and the housing is
  reshaped and cut for the entry; none of that is drawn.
- **Q4e (swap, ETFE).** The thin wire lets A− drop straight into the slot (1.0 in) and removes the
  pad; the same rework as Q4 remains, and A+ and B− touch at one point (0.004 in under the one-OD
  spacing, inside the grid's error).
- **Q5 (no disconnect bay).** From the crowded bend chamber only B+ finds a legal route. It would
  also retire NAC-64-ASM-03 and need four unchosen in-line disconnects.
- **Q6 (keep the bay, thin-wall ETFE).** The studs already split the twisting spar run (silicone,
  OD-17) from the pod run, which never twists, so the pod run can use a different wire. The B pair
  goes straight in ventrally. The A pair leaves the pocket mouth ventrally, crosses the forward ring
  at Z 1.6–1.9 in (40–47 mm), forward of the B power bay, rises up the outboard flank at az 155–157
  to Z 3.6 in (92 mm), and enters A power from its outboard side at az 188, Z 4.4 in (111 mm). Its
  tightest points are skin +0.013 in at az 134, Z 3.39 in (86 mm), and dam +0.024 in at az 173, Z 3.99 in
  (101 mm). It stays clear of the A logic bay, the H1 housing, its cover
  rebate and the 26112fa passage.

### Brief Q: recommendation

**Q6**, because it routes all four conductors with margin on every rule, needs no outward pad, and
reworks no decided part (OD-17, NAC-64-LEAD-AZ, NAC-64-ASM-03, the lune leads, the H1 housing). It
is 15 g (0.55 oz) per nacelle, 62 g (2.19 oz) per aircraft, lighter than the silicone swap (Q4). It
reopens the owner's 2026-12-20 option C / C1 choice, which was made before C1 was checked.

Second choice: **Q4e**, if the owner would rather have ESC A's power board in the dorsal slot; it is
3 g (0.12 oz) lighter per nacelle than Q6 but costs the bay, vane and housing rework.

### Brief Q: adversarial review

**Cycle 1** (fresh-context reviewer, verdict "does not stand"). Findings and answers:

| # | Finding | Class | Response |
| --- | --- | --- | --- |
| 1 | The dorsal gap the first draft used for the A pair holds the servo stub and lune leads, which the tools never saw | **fixed** | lune channels and stub added to the obstacle set; every option re-run. The gap is closed; the A pairs wrap the ring. Ranking changed: Q1 and Q5 now fail outright |
| 2 | Taut routes at the rule radius cannot be smoothed to 3 × OD in place | **open** | listed below; the channel design must smooth the bends and re-run the exact check, which may grow the pad |
| 3 | Routes could start anywhere in the pocket; lug direction and install not modelled | **fixed / open** | each wire now starts within 0.20 in of its own stud; lug install sequence open |
| 4 | Q6 margins inside the method's error; an A+ dam shortfall was unreported | **fixed** | all shortfalls now reported with their target; the A pair now has a 0.020 in pad, not "zero margin" |
| 5 | "B first is better for every option" was false | **fixed** | both orders run; the table states which order it shows |
| 6 | Q1 with a pad beats Q4 as second choice | **superseded** | with the stub counted Q1 has no A− route |
| 7 | Options measured on unequal terms (entry windows, Q4 exemption, Q2 exact) | **fixed** | same 12 mm entry window for every jumper option; Q4's housing exemption stated; Q2 quoted from the ring-only check (the exact tool does not model the new C1 pocket) |
| 8 | Missing options: re-route the servo stub; ETFE through the 26112fa passage; side entry | **rebutted / open** | side entry now allowed. Passage: 0.157 in throat against a 0.138 in maximum ETFE OD leaves 0.010 in (0.24 mm) a side, under the rule, and then lies on the live A logic board as in Q3. Moving the stub reopens the gap only for a stub that still has to cross the A jumpers; not measured (open) |
| 11 | Missing metric conversions | **fixed** | |

**Cycle 2** (fresh-context reviewer, verdict "stands with changes"). Findings and answers:

| # | Finding | Class | Response |
| --- | --- | --- | --- |
| 1 | The 0.020 in pad came from routing Q6 at the rule radius; a widest-clearance route needs no pad | **fixed** | Q6 now routed like the others; every rule passes with margin, no pad |
| 2 | The A+ "own bay wall" shortfall was really the A logic cover's rebate at Z 2.3 in | **fixed** | the new A route stays clear of the rebate (dam +0.024 in worst) |
| 3 | The at-rule A+ lay in the signal gallery and the 26112fa passage | **fixed** | the new A pair uses only 0.4–0.5 in of gallery at the pocket mouth; the passage stays for signal leads |
| 4 | Unreported shortfalls (pocket-mouth skin, nav pocket) | **fixed** | the new routes have none; every margin in the table is the worst of its rule |
| 5 | Q4 with ETFE is missing; the weight comparison mixed wire types | **fixed** | Q4e added and measured |
| 6 | The B pair's smallest margins are duct and spacing, under one voxel | **fixed** | the worst of every rule is now quoted (duct +0.019 in) |
| 7 | Bends not smoothed | **open** | below |
| 8 | Lug start and install not modelled; galleries free; pocket not checked | **open** | below |
| 9 | Q1 quoted from one order only; ETFE over the A logic board not measured | **fixed / rebutted** | both Q1 orders now quoted; Q6 no longer needs the board lane, and a power wire over a live logic board is the same objection as Q3 |
| 10 | Conversion, stale comment, uncited rating, CAUTION scope | **fixed** | |

Strongest case against Q6: it adds a second, stiffer wire type in the pod (37 × 26 strands against
the silicone's 105 × 30) whose lugs and solder joints need strain relief that is not designed, and
its A pair is a long 7.0 in run whose bends are not yet smoothed; smoothing moves the wire by up to
0.05 in (1.3 mm) at the corners, more than some of the margins.

### Brief Q: still unverified

- Bends: every route is a taut polyline; none is checked against 3 × OD (0.40 in (10.2 mm) for the
  ETFE, 0.65 in (16.5 mm) for the silicone). Smoothing shifts corners 0.02–0.05 in (0.45–1.3 mm).
- The lug's own length (0.35 in (9 mm) barrel) and direction inside the 0.55 in (14 mm) pocket are
  not modelled; points inside the pocket are not checked.
- The loose signal leads in the feed galleries share space with the B pair (ASSUMED to fit).
- Lug install: a 10 AWG lug cannot pass a 0.177 in channel, so it is crimped in the 0.55 in (14 mm)
  pocket after threading; tool access UNVERIFIED.
- GS22759-34-10 values are Glenair's maximums for its "made in accordance with AS22759/34" part, not
  the SAE slash sheet [verified_feed_wire.md Q2]; supplier, stock and price UNVERIFIED.
- No flex-life or cut-through figure for either wire; vibration at the solder joints is untested.
- Wire temperature in a foam-walled channel at 44 A is not computed for any option.
- Q3 and the Q4 rework were not drawn; moving the servo stub was not measured.

### Brief Q: if chosen

- **Q6:** draw the four 0.177 in jumper channels from the Q6 routes, smooth them to ≥ 0.40 in bend,
  run the exact and bend checks (a pad only if smoothing needs one), re-bake both pods; BOM row
  WIRE-10AWG-ETFE-JMP, lugs and heat-shrink strain relief; decide whether the 26112fa passage is
  filled or kept for signal leads; close NAC-64-ESC-A-FEED; update the assembly check.
- **Q4 / Q4e:** redraw the A slots, vane and motor-2 lead (NAC-64-LEAD-AZ) and the housing (and, for
  Q4, the pad); then the channel work above.
- **Q2, Q3:** an OML change past the 0.038 in precedent and a CFD drag check (as for OD-17 item 2).

Regenerate (VOX is written by the first run):

```bash
/usr/bin/python3 tools/nacelle64_esc_feed_options.py --cache VOX.npz --only Q1,Q2,Q4,Q5 --json A.json --paths A.npz
/usr/bin/python3 tools/nacelle64_esc_feed_options.py --cache VOX.npz --only Q4e,Q6 --json B.json --paths B.npz
/usr/bin/python3 tools/nacelle64_esc_feed_exact.py --paths A.npz --cache VOX.npz --od 5.5 --json EA.json
/usr/bin/python3 tools/nacelle64_esc_feed_exact.py --paths B.npz --cache VOX.npz --od 3.5 --json EB.json
```

Merge A/B and EA/EB into the two committed JSON files, then run `tools/brief_q_esc_feed_fig.py`.

## Brief H3 — How to get more thrust from the tandem nacelle (2026-12-27)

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

**Status: PARKED in Theme N (owner, 2026-12-27).** The brief was written in Theme H and keeps its number. The owner
chose X3, custom rotors, then ruled printed rotors out the same day. **None of X1 to X5 is approved.** The limits now
in force, the reworked numbers and what comes next are under "Brief H3: where it stands" below.

**Question.** Which change gives the most thrust per nacelle inside the canonical shape: the stator and
nozzle, a counter-rotating second rotor, custom rotors, or custom rotors with a stronger motor?

**Trigger.** CFD puts the tandem factor at 0.66, not the assumed 0.9 (`docs/NACELLE_TANDEM_THRUST_CFD.md`,
WBS NAC-64-TANDEM-FACTOR). Owner, 2026-12-27: "90% was a starting point. If I could beat it, and still
maintain a canonical shape, and otherwise maximize thrust per nacelle, I'll go for it."

**If nothing is decided.** The aircraft cannot hover: T/W is 0.91 with payload.

**Bound by.** The canonical outer shape; T/W of at least 1.20 (WA-R18); the Open-Secure-ESC, 70 A peak and
44 A sustained (OD-3); HET motors rejected on 6S (owner, 2026-10-05, REF-EDF-004). That entry says to revisit
"only with an 8S power system". **X4 reopens it on 6S.** The rejection rested on a gain of at most 7 %, on the
2W-30 being voltage-limited on 6S with the stock rotor (about 0.86 of the thrust), and on the 4 mm shaft and
unpublished bolt pattern. A custom rotor removes the voltage limit and takes the shaft. The gain is now worth
having because the factor is 0.66, not 0.9. At the recorded 7 %, X4 gives T/W 1.23; the model here gives 9 %.

**Bottom line.** Go for **X4**, custom rotors on HET 2W-30 motors on the present 6S bus, as the leading candidate,
and release only its first two gates now. X4 reaches T/W 1.25 and 0.90 at 24 V. **That is not proof it clears
the floor:** a sagged pack or a 10 % less efficient fan puts it at 1.08 to 1.19.

### Brief H3: what we measured

- **The duct.** OpenFOAM gives thrust and flow against fan pressure at four nozzle settings. Two mesh
  sizes agree within 0.004 in the factor.
- **The stock fans run unloaded in tandem.** Each draws 38.6 A of its 57 A. The faster air meets the blades
  at a flatter angle, so they do less work.
- **Power sets the ceiling.** In one duct, thrust goes as power to the 2/3. At the maker's 57 A row the
  open nozzle allows 0.826. No blade, stator or nozzle can pass that without more power.
- **Counter-swirl overloads the second motor.** It gives all the extra work to rotor 2. At 24 V in X2, motor 2
  wants 63 A against its 60 A, 10 s limit. X2 is therefore throttled back.
- **The fan efficiency behind every option is 0.97,** the value that fits the maker's table. It is implausibly
  high. Thrust goes as efficiency to the 2/3, so X4 loses its margin at about 0.91.
- **A published bench test warns the other way.** Two same-hand fans in series needed 204 W against 135 W
  for one, at the same 0.44 lbf (0.2 kgf) of thrust [REF-EDF-005]. Our model shows no such loss, so every
  same-hand option here (X1, X3, X4, X5) may be optimistic. Those fans were small, printed and
  lightly loaded, and we read the figures from a summary of the paper, not its tables.

### Brief H3: the options

- **X1 — nozzle and stator.** Stock rotors and motors. Hover nozzle at 1.18 in (30 mm) exit radius. Stator 1
  re-cambered to turn the air past straight, against rotor 2, by half of rotor 1's swirl. Our own printed
  part; no purchase.
- **X2 — counter-rotating rotor 2.** The maker's other-hand rotor, motor 2 reversed, plain struts in place of
  stator 1, nozzle at 1.18 in (30 mm).
- **X3 — custom rotors.** Present motors, nozzle open. Both rotors turn the air more (relative exit angle about
  39° at the RMS radius; the stock model reads 46°), so each motor draws 57 A.
- **X4 — custom rotors and HET 2W-30 motors on 6S.** 2,200 KV, 80 A maximum, 4.6 oz (130 g) [REF-EDF-004],
  run at 62 A. Rotor exit angle about 40°. The rotor takes the motor's 4 mm shaft.
- **X5 — as X4, on 8S.** The maker's 1,600 W at 54 A, with a blade that turns the air less and spins faster.

Not offered: side-by-side or larger fans (they change the outer shape); a nozzle wider than the present stop
(CFD: 0.64 to 0.65, worse); nozzle at 1.06 in (27 mm) alone (0.73, T/W 1.01, free, but not enough to fly);
the HET 2W-25 (T/W 1.27 at 62 A on paper, but that is 1,488 W on a motor rated 1,100 W on 6S; 1.04 at its rating).

### Brief H3: six checks

![Brief H3 six checks](figures/brief_h3_six_checks.png)

T/W is with payload, 15.15 lbm (6,874 g), at **24 V on the motor**, the ledger's basis. A loaded pack sags;
the 22.2 V row shows how much that costs. Values: `python3 tools/brief_h3_thrust.py`.

| Check | X1 | X2 | X3 | X4 | X5 |
| --- | --- | --- | --- | --- | --- |
| Statics: thrust of both nacelles against 15.2 lbf (67.4 N) | 15.4 lbf (68.6 N) | 15.1 lbf (67.1 N) | 17.3 lbf (76.8 N) | 18.8 lbf (83.8 N) | 19.8 lbf (88.0 N) |
| T/W at 24 V; at 22.2 V | 1.02; 0.89 | 0.99; 0.92 | 1.14; 0.99 | **1.25; 1.08** | **1.31; 1.13** |
| Function: factor; highest motor current; hover current per fan from the pack (ESC: 44 A sustained) | 0.74; 54 A; 47 A | 0.72; 60 A; cannot hover | 0.83; 57 A; 47 A | 0.90; 62 A; 44.3 A | 0.95; 54 A; 36 A |
| Structural integrity: printed rotor root stress, static margin in plane | Stock rotor. Stator 1 carries motor 1: check the vanes | Stock rotor. Struts carry motor 1 | 1,900 psi (13.1 MPa), FOS 6.6 | 2,220 psi (15.3 MPa), FOS 5.6 | 3,280 psi (22.6 MPa), FOS 3.8 |
| Mechanism and interactions | Flap load changes; same envelope | Motor 2 reversed, stage 2 stator mirrored; spin and torque partly cancel | New hub on the 3 mm shaft, 1.0 mm above the motor plate | New hub, motor plate and bolt pattern; can 2.05 in (52 mm) long against 2.28 in (58 mm) | X4, plus battery, ESC, Flight Engineer and tail fan voltage |
| Weight: mass over the T/W 1.20 limit | 36.9 oz (1,047 g) over | 41.5 oz (1,177 g) over | 12.3 oz (349 g) over | 10.2 oz (290 g) in hand; motors save 1.4 oz (40 g) | 22.7 oz (643 g) in hand, before 8S parts |
| Balance | none | none | none expected | 0.7 oz (20 g) lighter per pod; pivot to re-check | as X4, plus the pack |
| Canonical shape | Internal only | Internal only | Internal only | Internal only | Internal only |

**Endurance stays about one minute** in every option that can hover (62 to 66 s on the two 2,200 mAh cells,
before the tail fan and avionics). None of these changes fixes that.

**The ESC limit is broken in hover.** The table gives current from the pack. In the motor windings, X3 and X4 both
need about 50 A to hover, over the ESC's 44 A sustained rating. The ESC needs a thermal test at 50 A or more.

**Pack current.** X4 at full throttle draws 248 A, 56 times the pack's capacity per hour. Today's design draws up to
228 A by rating. The parts list carries a 150 A main fuse (FUSE-MAIN-150A), so the fuse, connector and feed
wires need a check in any option.

**8S reaches past the nacelle.** Full charge is 33.6 V against 40 V transistors in the ESC (TPHR8504PL). The
tail fan would overspeed without a throttle cap. The rotor turns at about 63,000 rpm and its stress passes
the 3,120 psi (21.5 MPa) line in the figure.

### Brief H3: recommendation

**X4, with only gates 1 and 2 released now.** They need printed parts and a thrust stand, and no new motors.

1. **Stock pair in one printed duct.** The model predicts 0.66 with the nozzle open and 0.73 at 1.06 in. Stop and
   re-plan if the open figure is under 0.62, or if the pair needs over 10 % more power than the model says.
2. **Custom rotors on the present motors (X3), with shaft power measured.** The model predicts 0.83. Pass is
   **0.82**: that carries X4 to T/W 1.20 even with an 83 % efficient motor. A 0.90 factor then needs 0.82 with an
   87 % motor or 0.85 with an 83 % one.
3. **Two HET 2W-30 motors with their own rotors.** The owner decides this purchase after gate 2. Measure one motor's
   resistance, efficiency and temperature at 62 A first.

The X4 rotor is not the X3 rotor: speed, blade angle and bore all differ. The design method, print process and
spin-test rig carry over. If gate 2 or 3 falls short, the fallback is X3 with at least 12.3 oz (349 g) more mass
off.

### Brief H3: adversarial review

Two fresh-context reviewers, 2 cycles, final verdict: **stands with changes** (made). Cycle 1 overturned the first
draft, which recommended 8S.

**Strongest case against X4:** it clears the floor by 4 % only if five unmeasured things hold together: 24 V at 248 A,
a borrowed 87 % motor efficiency, a 97 % efficient printed fan, no loss from running in series, and an ESC carrying
about 50 A in hover against 44 A sustained. Any modest miss puts it under 1.20. Hover still lasts about a minute.

| # | Challenge | Class | Response |
| --- | --- | --- | --- |
| 1 | The strong motor was never tried on 6S; 8S was not needed | fixed | X4 is now 6S; 8S moved to X5 |
| 2 | 8S point was scaled, not solved; true speed about 63,000 rpm | fixed | X5 solved; its stress passes the line |
| 3 | X1 and X2 hid an overloaded second motor behind an average | fixed | Held to 60 A; both fell to about T/W 1.0 |
| 4 | T/W 1.20 needs 24 V at the motor; 1.19 at best at 22.2 V and 62 A | open | In the table and the bottom line; measure pack voltage |
| 5 | The 0.97 fan efficiency was not disclosed | fixed | Stated; measured at gate 2 |
| 6 | Gate 2 at 0.79 was too easy | fixed | Raised to 0.82 |
| 7 | Hover current understated against the ESC | open | Stated as over the limit; needs an ESC thermal test |
| 8 | The HET rejection was only partly quoted | fixed | Quoted in full; the owner is asked to reopen it |
| 9 | 2W-25 not listed; main fuse and wiring at 248 A not checked | fixed / open | Listed with its reason; WBS NAC-64-BUS-248A |
| 10 | Gate 1 had no stop value; spin-test speed was X3's | fixed | Both stated |

### Brief H3: still unverified

- **Every thrust figure** — no blades resolved and no bench data.
- **The HET 2W-30** — its resistance and no-load current are unpublished; the 2W-25's values and its 87 %
  efficiency stand in. At 83 %, X4 gives T/W 1.21. Its bolt pattern, continuous rating, cooling and present
  availability are unknown.
- **ESC** — 62 A is inside its 70 A rating but above the 57 A it was checked at; hover exceeds its 44 A sustained
  limit.
- **Pack sag** — at 22.2 V on the motor, X4 drops to 1.08. The real voltage at about 250 A is not measured.
- **Blade design** — the exit angles are targets at one radius. Stall margin and tip gap are not done.
- **Printed rotor life** — the data sheet has no fatigue, creep or hot strength; its glass transition is
  210 °F (99 °C) [REF-MAT-019]. The shaft bore's stress concentration is not included. A machined aluminum
  rotor is the alternative.
- **TPS54620 input rating, a separate finding** — TI states 4.5 to 17 V operating and 20 V absolute maximum
  [REF-PWR-006]. `FlightEngineer.md` calls it a 28 V part and feeds it from the 25.2 V bus. WBS FE-BEC-VIN.

> [!WARNING]
> A printed rotor that bursts at about 50,000 rpm throws fragments that can injure or blind. Spin-test every
> custom rotor to at least 15 % over its top no-load speed (about 55,000 rpm for X4 at 25.2 V, so 64,000 rpm), inside a closed steel guard, with nobody in the plane of the rotor.

### Brief H3: if chosen

- **X1 or X2:** new stator 1, duct CFD with swirl, nozzle hover setting, bench test. Neither clears the floor.
- **X3:** gates 1 and 2: test duct, blade design, structural check, guarded spin test, stand test.
- **X4:** gates 1 to 3; then motor plate, bolt pattern, ledger and pivot; ESC re-check at 62 A.
- **X5:** as X4, plus an 8S review of the pack, ESC, Flight Engineer and tail fan.

### Brief H3: changelog

- 2026-12-27: drafted; two fresh-context reviews; the first moved the recommendation from 8S to 6S.

Regenerate: `python3 tools/brief_h3_thrust.py --fig docs/figures/brief_h3_six_checks.png`.

### Brief H3: where it stands (parked 2026-12-27)

**Owner limits.** Rotors shall be commercially available, purchased 64 mm parts. No printed rotors: a printed rotor
bursting near 50,000 rpm is not an acceptable risk, and SLS costs too much. The stators are ours to design. CW and CCW
rotors are both available; both hands are already planned. 8S is a last resort, because it reworks the power
distribution. The canonical outer shape is kept. X3, X4 and X5 as written need custom rotors, so they are out.

**Correction.** The "factor" in the table above divides by one fixed stand figure, so a stronger motor appears to
raise it. Voltage and motor power change thrust; they hardly change how well two fans work in series. The model gives
0.65 at 22.2 V and 0.66 at 24 V for the stock pair.

**Reworked with stock rotors on 6S** (24 V, each motor held to 60 A, maker's fan data):

| Pair | Nozzle exit radius | Factor | T/W with payload |
| --- | --- | --- | --- |
| Same hand, as built | open | 0.66 | 0.91 |
| Same hand, stator 1 turns the air past straight by 0.75 of rotor 1's swirl | 1.18 in (30 mm) | 0.75 | 1.04 |
| One CW and one CCW, vanes lying along the swirl, motor 2 throttled 4 % | 1.18 in (30 mm) | 0.74 | 1.03 |

- These leave out vane drag. A draft vane CFD, not mesh-converged, gives the CW/CCW vanes the lower loss, so that pair
  is the **leading candidate**. It also cancels part of the torque and gyroscopic load.
- **No purchased-rotor option reaches T/W 1.20 on 6S.** The best needs about 33 oz (0.9 kg) off the aircraft.
- **The maker's thrust may be optimistic.** The draft blade CFD puts rotor and stator efficiency near 0.66, against the
  0.97 its table implies. At 0.80 the best pair gives a T/W of about 0.94.

**First step when this resumes:** run one stock fan in its own shroud on a thrust stand. Under 90 % of 5.22 lbf
(2,370 gf) at 24 V, re-base the ledger before choosing anything.

## Brief H4 — HET 2W-30 against the QX QF2822, on 6S and on 8S (2026-12-27)

**Decided (owner, 2026-12-28): stay with the QX QF2822 motors on 6S.** No HET motors and no 8S. The
2026-10-05 HET rejection (REF-EDF-004) stands. The stand test (`docs/TANDEM_FAN_STAND_TEST.md`, test 0 first) and
the mass program are the way to the T/W 1.20 floor. A higher-KV QX winding on 6S stays an open option, not chosen.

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

**Question.** With the purchased QX 12-blade rotor kept, does the HET 2W-30 motor give more hover thrust than the
QX QF2822-2300KV, and does that change on 8S? Owner, 2026-12-27: "Include the HET motor in the analysis. Give me
a full decision-brief comparison between it and the QX-Motor at 6S and 8S."

**Trigger.** Brief H3 puts T/W with payload at 0.91 against the 1.20 floor (WA-R18). The owner's limits since:
purchased 64 mm rotors only, no printed or SLS rotors; own stators; 8S last resort. This brief re-runs
Brief H3's X4 and X5 with a purchased rotor instead of a custom one.

**If nothing is decided.** The aircraft cannot hover: 59.3 oz (1,681 g) over the mass T/W 1.20 allows.

**Bound by.** Canonical outer shape; the Open-Secure-ESC at 70 A peak and 44 A sustained (OD-3); the QX motor at
60 A for 10 s and 3 to 6S [REF-EDF-003]; HET's 2W-30 at 80 A and 1,600 W on 8S [REF-EDF-004]. **This brief
deliberately reopens the 2026-10-05 HET rejection and the 6S-only power system.**

**Bottom line.** The motor brand is not the lever. **Power into the purchased rotor is.** The tandem duct holds
each fan to 926 W of the maker's 1,368 W on 6S. No 6S option hovers: HET-6S needs 43.9 oz (1,245 g) off (but
0.86 to 0.98 T/W, see below), QX-6S 59.3 oz (1,681 g). 8S at each motor's own rating can hover: HET-8S 1.31,
QX-8S 1.17, **but only if fan efficiency is near the model's 0.97.** At 0.85 HET-8S is 1.19, at 0.80 it is 1.15,
and at the blade CFD's 0.66 it is 1.01. **Recommend: stay on 6S with the QX and measure first; the stand test
is the gate for any 8S spend.** Name HET-8S the fallback, not a decision. Do not buy HET motors for 6S.

### Brief H4: what we measured

- **Method.** `python3 tools/brief_het_vs_qx.py` reuses Brief H3's fan model and duct curves
  (`tools/brief_h3_thrust.py`, `docs/figures/nacelle_tandem_thrust_cfd.json`). The rotor keeps its purchased
  blade angle. Each motor is throttled until it meets its current limit and, where marked *rated*, its
  power rating. Voltage basis is 4.0 V per cell: 24.0 V on 6S and 32.0 V on 8S.
- **Cross-check, a second method.** Thrust goes as power to the 2/3 in one duct. From QX-6S (926 W per fan,
  6.87 lbf per pod) the rule gives 8.88 lbf at 1,362 W and 9.84 lbf at 1,587 W. The model gives 8.85 and 9.84.
- **Why 6S is stuck.** In the tandem duct the CFD loads each fan to only 38.6 A at 24 V, not the 57 A it draws
  on the maker's stand. Only more rotor speed loads it further, and the 6S bus caps the speed at 49,429 rpm.
  More voltage, not a better motor, adds rotor speed and power.
- **HET on 6S rests on an assumption.** HET does not publish the 2W-30's resistance. The 2W-25's 0.016 ohm is
  ASSUMED. At 0.016 ohm HET-6S gives 7.39 lbf per pod, T/W 0.98. At 0.030 ohm it gives 0.94, at 0.045 ohm 0.90,
  and at 0.065 ohm (the fitted QX figure) 0.86, which matches the 0.86 recorded in REF-EDF-004. **Read HET-6S
  as 0.86 to 0.98.** The 8S rated rows do not move with resistance (1.31 at every value tried), because
  power sets them. At the 4.0 V per cell basis; at 3.7 V per cell (22.2 V) the 6S rows fall to 0.79 (QX) and 0.84 (HET).
- **Fan efficiency scales everything** (`sensitivity()` in the tool; the fan efficiency is scaled, not refitted,
  so these are bounds). T/W, with oz over (+) or under (−) the limit:

  | Fan efficiency | QX-6S | HET-6S | QX-8S rated | HET-8S rated |
  | --- | --- | --- | --- | --- |
  | 0.97 (model) | 0.91 (+59) | 0.98 (+44) | 1.17 (+7) | 1.31 (−21) |
  | 0.85 | 0.86 (+68) | 0.94 (+52) | 1.07 (+27) | 1.19 (+1) |
  | 0.80 | 0.84 (+72) | 0.93 (+55) | 1.02 (+36) | 1.15 (+9) |
  | 0.66 (blade CFD) | 0.78 (+86) | 0.87 (+67) | 0.90 (+61) | 1.01 (+38) |

  HET-8S clears the floor only if fan efficiency is about 0.85 or better. The 0.97 comes from fitting the
  maker's table; the blade CFD gives 0.66; neither is measured.

### Brief H4: the options

All use the purchased QX 12-blade rotor, the same duct, nozzle open, mass as the ledger (15.15 lbm (6,874 g)
with payload; HET saves 1.4 oz (40 g)). No 8S pack, ESC or regulator mass is counted.

- **QX-6S.** Today's motor and bus. 926 W, 39 A per fan.
- **HET-6S.** 2W-30 at 24 V; resistance ASSUMED. 1,037 W, 43 A per fan.
- **QX-8S rated.** QX motor throttled to its maker's top row, 1,368 W. **Outside the maker's 3 to 6S rating** [REF-EDF-003].
- **HET-8S rated.** 2W-30 throttled to HET's 1,600 W on 8S.
- **QX winding of higher KV on 6S** (not in the table). With resistance and no-load current held at the 2300 KV
  fit, which is crude: 2400 KV gives T/W 0.96 (+48 oz); 3300 KV 0.99 (+43 oz) but draws 59.6 A and is throttled;
  3500 KV 0.93 (+54 oz). Better than HET-6S's low end, no 8S rework, still no hover. The maker lists 2100, 2300,
  3300 and 4300 KV on its store and 2200, 2400, 3500, 3800 and 4300 KV on the manual [REF-EDF-003]; no 2500 to
  3000 KV winding is listed. Its real resistance and no-load current are UNVERIFIED.
- **QX-8S over and HET-8S over.** Same motors, current limit only (60 A and 70 A). Shown to bound what the
  motor can do; both pass their power rating (1,843 W against 1,368 W; 2,157 W against 1,600 W) and are **not recommended**.

### Brief H4: checks

Check set: avionics and power-electrical (`docs/DOC_TEMPLATES.md`), as a motor is the subject.

![Brief H4 six checks](figures/brief_h4_het_vs_qx.png)

| Check | QX-6S | HET-6S | QX-8S rated | HET-8S rated |
| --- | --- | --- | --- | --- |
| Electrical: power and current per fan; limit | 926 W, 38.6 A; inside | 1,037 W, 43.2 A; inside | 1,362 W, 49.4 A; at rating, **motor not rated for 8S** | 1,587 W, 57.1 A; at rating, ESC 70 A peak |
| Function: thrust per pod; T/W with payload (fan efficiency 0.97) | 6.87 lbf (30.6 N); **0.91** | 7.39 lbf (32.9 N); **0.98** (0.86 to 0.98) | 8.85 lbf (39.4 N); **1.17** | 9.84 lbf (43.8 N); **1.31** |
| Hover current per fan, solved at T/W 1 (ESC 44 A sustained) | cannot hover | cannot hover | 42.4 A at 25.3 V; 1.6 A margin | 44.0 A at 24.2 V; **no margin** |
| Structural integrity: rotor speed; stress and burst energy vs today | 49,429 rpm; 1.00 | 51,278 rpm; 1.08 | 56,094 rpm; 1.29 | 59,150 rpm; 1.43 |
| Mechanism and interactions | none | 4 mm shaft, adapter to the rotor bore; mount pattern unpublished | as QX-6S, plus 8S bus | as HET-6S, plus 8S bus |
| Weight and balance: mass over (+) or under (−) the T/W 1.20 limit | +59.3 oz (1,681 g) | +43.9 oz (1,245 g) | +6.6 oz (187 g) | −21.3 oz (−604 g) |
| Wire harness, fastener, mounting fit | same | HET pattern UNVERIFIED | same 10 AWG feeders | as HET-6S |
| Thermal: motor loss at rated power, 13 % ASSUMED | ~120 W | ~135 W | ~177 W | ~206 W |
| Canonical shape | Internal only | Internal only | Internal only | Internal only |

The *rated* rows are set at their power ratings by construction, and the 6S rows pass their current limits
because the limit is applied to the same row. These show where each motor sits, not that it passes an
independent test. The power-to-the-2/3 cross-check shares the model's duct constants, so it confirms
internal consistency, not the physics.

Statics: the free-body vectors are Brief H3's (thrust of both nacelles against the weight); T/W is the ratio.
**Not counted here:** an 8S pack, ESC and regulator mass, and the weight of the changes in the list below.

**Rotor load rises on 8S.** The purchased rotor turns 13 to 20 % faster, so its stress goes up 29 to 43 %
(speed squared). Its material and burst speed are not published in anything read. The one vendor page read
lists a similar 64 mm rotor as fiber-reinforced nylon, 11 g, not as a rated part
([Turbines RC](https://www.turbines-rc.com/en/rotors/1129-changesun-12-blade-64mm-edf-ducted-fan-rotor.html)).

> [!WARNING]
> A rotor that bursts at 56,000 to 59,000 rpm throws fragments that can injure or blind. Test each 8S
> motor and rotor pair behind a closed steel guard, to at least 15 % over its top no-load speed, with nobody
> in the plane of the rotor.

> [!CAUTION]
> 8S puts a 33.6 V full-charge bus on ESC transistors rated 40 V (TPHR8504PL), and on Flight Engineer
> regulators already over their 20 V absolute maximum at 25.2 V [REF-PWR-006, WBS FE-BEC-VIN]. Both need a rework before any 8S run.

### Brief H4: recommendation

1. **Do not buy HET motors for 6S.** The gain (T/W 0.91 to 0.86–0.98) depends on a resistance HET does not
   publish, and still leaves 43.9 oz to find. A higher-KV QX winding (2400 KV, T/W about 0.96) does about as
   well for the price of a part you already buy, and is also unverified.
2. **Run the stand test first** (`docs/TANDEM_FAN_STAND_TEST.md`, test 0 on one stock fan). It sets the real fan
   efficiency, which scales every figure here.
3. **Name HET-8S rated the fallback,** not a decision. At fan efficiency 0.97 it alone clears the floor inside
   every motor rating (T/W 1.31, 21.3 oz in hand), but only if efficiency measures about 0.85 or better. Its hover
   current sits at the ESC's 44 A sustained limit, and its price is the 8S rework you weighed heavily against.
4. **QX-8S is not a safe shortcut:** 1.17 needs 6.6 oz more off, and the motor is outside the maker's 3 to 6S rating.

### Brief H4: adversarial review

One fresh-context reviewer, one round: **the recommendation stands with changes**, made above.

**Strongest case against it:** "HET-8S is the fallback because it clears the floor" holds only at the fitted fan
efficiency of 0.97; at the blade CFD's 0.66 it is 1.01, and the stand test could show that after the 8S rework is
paid for. The recommendation already sends the owner to the stand test first, and now names that gate.

| # | Finding | Class | Response |
| --- | --- | --- | --- |
| 1 | Fan efficiency 0.66 removes the 8S hover | fixed | Sensitivity table; HET-8S needs about 0.85 |
| 2 | Hover current scaled by power, not solved | fixed | Solved: 42.4 A and 44.0 A, margin 1.6 A and none |
| 3 | Higher-KV QX winding on 6S not examined | fixed | Option added: 0.93 to 0.99, no hover |
| 4 | HET-6S 0.98 is the optimistic end | fixed | Shown as 0.86 to 0.98 |
| 5 | 8S pack, ESC and regulator mass not counted | open | In the unverified list |
| 6 | "Bus cannot push the fan to 57 A" was wrong | fixed | Duct loading, reworded |
| 7 | Sag basis and cap applied to the harder-worked fan | fixed | 3.7 V per cell 6S rows stated |
| 8 | REF-EDF-004 and REF-EDF-005 support little | open | The 87 % efficiency is the 2W-25's; REF-EDF-005 is a summary read |
| 9 | Rated rows pass by construction | fixed | Stated plainly |

### Brief H4: still unverified

- HET 2W-30 resistance, no-load current and efficiency (2W-25 values stand in); its 6S power rating.
- Mount pattern, and whether a QX rotor fits the 4 mm shaft by an adapter; HET availability today.
- The QX rotor's material, burst speed and balance at 56,000 to 66,000 rpm.
- Fan efficiency (0.97 fitted to the maker's table; blade CFD says 0.66) and any loss from two same-hand fans in series [REF-EDF-005].
- The model holds the purchased blade angle fixed; stall at higher speed is not checked.
- Pack, ESC, regulator and fuse changes for 8S, and their mass. None is in the weight row; the 21.3 oz of HET-8S
  margin is the allowance for them.
- The real resistance and no-load current of a higher-KV QX winding.

### Brief H4: changelog

- 2026-12-27: drafted; one fresh-context review changed the bottom line (8S hover depends on fan efficiency),
  corrected the hover currents and added the higher-KV QX option.
- 2026-12-28: owner decided to stay with the QX QF2822 on 6S; HET and 8S dropped.

Regenerate: `python3 tools/brief_het_vs_qx.py --fig docs/figures/brief_h4_het_vs_qx.png`.

## Changelog

- 2026-11-21 — first issue: briefs A–E (Claude Opus 5.5).
- 2026-11-21 — owner decisions: A1, B1, C1. D and E: owner directed the nozzle load
  calculations to be resolved first (`docs/NOZZLE_64MM_LOAD_STUDY.md`).
- 2026-11-21 — load study done: the gas load overturns the premise of briefs D and E (the CM07
  cannot hold the closed nozzle; the exit misses its targets). Options and recommendation are in
  the study, section 4; D and E are re-opened for an owner decision on that basis.
- 2026-11-21 — brief F added (owner direction: hinge at the canonical petal root, canonical tip;
  brief before geometry). Corrects the earlier misreading that the hinge stays where it is.
- 2026-11-22 — owner decision: F1. Drive with a bellcrank first; B80 and the lead slot after.
- 2026-11-22 — F1-B bellcrank drive designed and checked (`tools/nozzle64_f1_drive.py`).
- 2026-11-22 — F1 × A1: the 70 A ESC no longer fits the OD-3 bays under F1's aft limit. Owner: shorter
  board (option 2); space requirements raised in Open-Secure-ESC.
- 2026-11-22 — forward room with the pivot at the CG (`tools/esc_f1_pivot_iter.py`): pivot Z 110.19,
  ESC A −0.94 mm, ESC B −17.7 mm (logic); per-ESC totals +81 / −97 mm² per face. *Superseded the
  same day (CG basis corrected): pivot Z 109.73, ESC B −15.7 mm, per ESC +81 / −29 mm².*
- 2026-11-22 — Brief G added (ESC fit and pivot under F1; options G1/G2/G3, recommendation G1)
  after `/ce-code-review` and the statics, aeronautical, 3-D print and OpenSCAD checks. The brief F
  CG basis is corrected: F1 pivot 111.68 mm (−7.18 mm), not 112.10 mm (−6.76 mm).
- 2026-11-22 — owner decision: G1. Issue #23 updated to the G1 per-bay envelope. Per-ESC area labels
  corrected to "per face" (the optimiser's `fitted_area_mm2` is one face).
- 2026-11-22 — Note added (first issued as a WARNING; re-graded 2026-11-22 per AGENTS.md §6, no hazard to people): the bay tools' skin ray cast kept the far-side hit (NAC-64-ESC-SKIN-RAY);
  the G1 bay envelopes and issue #23's areas are invalid until re-planned.
- 2026-11-22 — Brief H added (70 A ESC on the corrected skin; options H1 blister / H2 shrink / H3 bigger
  nacelle / H4 off-pod; recommendation H1).
- 2026-11-22 — Brief H X-ray added (canon / H1 / H2 / H3, clashes and mould-line departures); H3 corrected
  to radial ×1.22 on ×1.06 (≈ ×1.29 uniform); ESC B logic × cartridge clash found (19.1 mm³).
- 2026-11-22 — owner decision: H1, with the blister styled to the QMx blueprints and Henning renders.
- 2026-11-22 — H1 ESC B housing styled to REF-CAD-003 / REF-CAD-002 (faceted cowl housing, panel lines,
  louvres = cooling outlets); figure `docs/figures/h1_esc_housing_canonical.png`.
- 2026-11-22 — H1 housing generator committed (2.0 mm plate); hollow-cavity fix moves the as-built tilting
  group to 1,144.6 g / CG Z 118.23; H1 pivot Z 109.30 mm.
- 2026-11-22 — Retired 1.5 in landing gear removed from the briefs' hover-clearance figures and text: the
  3.0 in flight gear (hull_datums GROUND_Z_3IN; LANDING_GEAR_ANALYSIS §4.8) is the only configuration cited.
- 2026-11-22 — S4 code-review fixes to the H1 housing generator: full 2.0 mm plate under the
  panel lines, full logic aft wall (Z 159.8 mm), louvres checked open to air, wall measured on the
  built solid; housing 1.344 in³, 0.31 in proud, H1 pivot 109.31 mm.  Hollow-skin gate widened to
  every cavity cell: the S3 "0 open / 0 thin" result is withdrawn (WBS NAC-64-HOLLOW-SKIN-2).
- 2026-11-22 — Owner: "use the thicknesses derived from the material studies". H1 housing plate
  1.5 mm from `docs/SLS_MIN_WALL_THICKNESS.md` via `tools/sls_min_wall.py` (non-load-bearing cover);
  housing 1.083 in³, 0.27 in proud, nearest 0.94 mm to the nozzle housing; H1 pivot 109.25 mm.
  The 2.0 mm plate in the two entries above is withdrawn.
- 2026-11-22 — S4.1 keep-out frame fix (WBS NAC-64-ESC-KEEPOUT-FRAME): the inboard / nav keep-outs were
  mirrored, so G1's ESC A power bay (az 336) sat in the trunnion gear cavity (2,229 mm³). ESC A re-sited to
  az 210 / 268 (margin −1.78 mm, was −0.94); ESC B (H1) unchanged; H1 pivot Z 109.27 mm. G1 and H1 stand.
- 2026-11-28 — Brief I: owner chose X3 (OD-17 amendment); skin classed non-load-bearing
  (statics: margin ~130); built at S4.5.
- 2026-11-23 — Brief I: cycle-2 review applied
  (real filled mesh; continuous ESC B − pad; ~0.9 g).
- 2026-11-23 — Brief I re-issued after the adversarial review: containment measurement,
  canonical-shell socket found, X3 recommended.
- 2026-11-23 — Brief I added (NAC-64-OD17-BREACH: close the OD-17
  wire-channel skin breach),
  written with the decision-brief skill.
- 2026-11-29 — Brief J added (CM07 aft-lug retention; J1a / J1b / J2), DRAFT under adversarial review.
- 2026-11-29 — Brief J re-issued after review cycle 1: buffer restated (lug ≥ 116.0), pilot-sized pedestals, measured walls; options J1a / J2.
- 2026-11-30 — Brief K added (servo-cover-to-ESC-A standoff: origin of the 10 mm, grounded rule; K1/K2/K3), DRAFT under adversarial review. Brief J waits on it.
- 2026-11-30 — Brief K revised after review cycle 1 (two-edge tolerance, every-web rule, convention stated, K4 added, thermal reconciled); for owner decision.
- 2026-11-30 — Standoff audit (owner): 10 mm buffer removed (K1 stack), cover clearance 1.0 → 0.6 mm, measured web gate, thermal requirement estimated (heat path, not spacing).
- 2026-12-05 — Brief J re-issued under Brief K K1 at `CLR` 0.6 with the distance web gate: J1a passes (web 3.03 mm), J2 as committed fails (2.25 mm, at the servo pocket; a fix needs a drive re-solve). Shared finding: the servo cover's screw bosses do not fit in the opening as drawn (owner decision). DRAFT; review cycle 3 pending.
- 2026-12-05 — Brief J cycle 3 reconciled: webs 3.01 / 2.23 mm; pilot walls shown as a FAIL against §7 (open); port ESC bays found not yet mirrored (NAC-64-LEAD-AZ), J1a port web 3.03 mm with a B1 proxy; thermal, lip normal thickness and a K1-native re-solve added. Ready for owner decision.
- 2026-12-06 — Owner chose Brief J **J1a**. A heat-set insert (−0.2 mm, breaks through) or a larger boss does not fix the lug pilot wall; options recorded.
- 2026-12-06 — Brief L drafted (CM07 lug-hole wall: L0 as drawn, L1 case-backed pilot, L2 case-backed insert); recommends L1 with a coupon test. DRAFT; adversarial review pending.
- 2026-12-06 — Owner chose Brief L Option 1 (rectangular nut). Built as `NSV_LUG_RETENTION = "nut"`: aft nut slot walls 1.50–1.65 mm, ESC web 3.07 mm, no loose bodies; the forward hold-down waits on the cover-boss decision.
- 2026-12-06 — Brief L reopened: the forward lug screw has no tool access in J1a (0.6 mm over the lug top); ideation survivors recorded in docs/ideation/2026-12-06-cm07-lug-retention-ideation.md.
- 2026-12-06 — Brief L cycle 1 reconciled: walls given as ranges, L3 (M1.6, pilot shifted, slip fit) added and measured at 1.15 mm, L4 cover clamp assessed; recommendation changed to L3 with L1 in the same coupon. Cycle 2 pending.
- 2026-12-20 — Brief Q drafted (how the 10 AWG power reaches ESC A's power bay; Q1–Q6, every wire routed in turn and checked on the exact mesh). Recommends Q6, thin-wall ETFE jumpers from the built disconnect bay. DRAFT; adversarial review pending.
- 2026-12-20 — Brief Q review cycle 1 ("does not stand": the servo stub and lune leads fill the gap the A pair used) reconciled: lune leads added as obstacles, every option re-run. Q1 and Q5 no longer route ESC A; Q6 still recommended, now with the A pair round the forward ring and a 0.020 in skin pad. Cycle 2 pending.
- 2026-12-20 — Brief Q review cycle 2 ("stands with changes") reconciled: Q6 routed at the widest clearance passes every rule with no pad; Q4e (swap with ETFE jumpers) added. Q6 recommended; owner decision pending.
- 2026-12-20 — Owner chose Brief Q **Q4e** (swap ESC A's boards, ETFE jumpers). Build tracked in NAC-64-ESC-A-FEED.
- 2026-12-21 — Q4e build stopped (vane at az 268 blocked by the servo pocket; motor-2 phase leads fail bend and dam with the vane at az 210); owner returned to **Q6**. Swap reverted.
- 2026-12-27 — Brief H3 (tandem fan thrust) moved here from Theme H and parked; purchased rotors only (owner).
