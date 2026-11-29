# Owner Decision Brief OD-17 — How the 4 × 10 AWG feed crosses the tilt joint (WA-R10)

**Revision:** Rev U, 2026-11-16 (Sprint 2, plan `docs/plans/2026-11-07-001-…`)
**Author:** Steve Griffing, PE(CSE), CISSP-ISSEP, CPP (owner) — analysis and brief by Claude
(Anthropic, Claude Opus 5.5) under the author's direction.
**License:** CC BY-SA 4.0 — see LICENSES/CC-BY-SA-4.0 (SPDX-License-Identifier: CC-BY-SA-4.0)
**Format:** Owner Decision Brief (`docs/DOC_TEMPLATES.md`). Units: inches first, millimetres in parentheses.

## The problem in one paragraph

The four 10 AWG power conductors run from the wing to the nacelle inside the fixed Ø0.79 in (Ø20 mm)
CF spar, as the design intended (`docs/WING_ATTACH_INTERFACE.md` §2.3, WA-R11). The spar's open end is
inside the pod and **0.05 in (1.3 mm) from the duct wall** (measured 2026-11-07/08 on both live renders,
`tools/nacelle64_assembly_check.py --stage cable`). The two 6804 trunnion bearings ride directly on the
spar from X 1.49 to 2.04 in (37.8 to 51.8 mm), so the tube wall cannot be slotted there either. There is
**no path** for the wires out of the spar inside the current joint, at any wire size. The disconnect
bay they have to reach is now built (NAC-64-ASM-03). It sits 1.91 in (48.6 mm) forward of the tilt
axis and is open to the joint gap, and it travels 4.68 in (119 mm) along an arc as the nacelle tilts
through 140°.

![Joint section and the bay's path about the tilt axis](figures/nacelle64_war10_options.png)

*Left: Y = 0 section through the joint, with option paths drawn. Right: looking inboard along the tilt
axis; the red arc is the bay's path from −5° to +135°, the black arrows are its velocity direction when
tilting toward hover, and the wing-tip section is in cyan.*

## Options

- **A — Clock-spring (flat-conductor) ring in the joint gap around the trunnion flange.** The feed
  leaves the spar inside the wing, crosses the wing-tip face at r ≥ 1.15 in (29.3 mm), and wraps in a
  rolling loop inside a ring chamber at r 1.06–1.38 in (27–35 mm), 0.28 in (7 mm) long axially.
- **B — Enclosed free loop across the gap.** The feed leaves the spar inside the wing, exits a port on
  the wing-tip face near the leading edge, and runs as a flexible loop to the bay mouth inside a boot
  that spans the 0.35–0.48 in (8.8–12.3 mm) gap.
- **C — Through-bore slip ring at the tilt axis.** Four circuits of ≥ 28 A on the Ø0.79 in (Ø20 mm) spar.
- **D — Move the joint 0.91 in (23 mm) outboard** (first written as 0.71 in (18 mm); corrected 2026-11-08, see below). This opens a 0.96 in (24.3 mm) bend chamber between
  the spar mouth and the duct. The twist is intended to stay inside the spar bore, which is what the 0.06 in (1.5 mm)
  radial clearance there was sized for (twist length, torque and fatigue not yet verified; WBS
  NAC-64-WIRE-TWIST). The wires turn radially in the pod and run in the annulus to the
  bay.

## The six checks

| Check | A clock-spring | B enclosed loop | C slip ring | D joint +0.91 in (corrected) |
|---|---|---|---|---|
| **Statics and dynamics** | One conductor's 0.0082 in² (5.26 mm²) in a 0.28 in (7 mm) wide strip is 0.030 in (0.75 mm) thick. Rolled at the ~0.16 in (4 mm) radius the chamber allows, the bending strain is about 9 %, far past copper's yield, every cycle. **Fails.** | The loop is pulled through 4.68 in (119 mm) of arc per tilt cycle; port-to-bay distance 1.06 → 2.59 in (27 → 66 mm). Wire stiffness for 10 AWG silicone fine-strand is not in the repo, so the torque against the 16.0 lbf·in (1.81 N·m) tilt-drive limit **requires verification** (bench pull). | Not assessed beyond fit (below). | Hover thrust per nacelle ≈ 7.1 lbf (31.4 N). Moving it 0.91 in (23 mm) outboard adds ≈ 6.4 lbf·in (0.72 N·m) of bending at the wing spar root per side. Bearing loads unchanged. |
| **Function** | — | Works if the loop survives the flex cycles. 10 AWG fine-strand fatigue life over 140° cycles **requires verification** (cycle test). Exposed to FOD and debris in the gap unless the boot is sealed. | — | Wires bend once, statically. Twist (140°) is taken along the spar-bore length. Service is unchanged: slide the nacelle off the spar, and the bay is the junction. |
| **Structural integrity** | — | Boot attachments only; no load path change. | — | Longer spar overhang; pylon boss grows 0.91 in (23 mm); wire channels cut through the trunnion plug, collar and one bulkhead (0.42 in³ (6,907 mm³) removed in the concept); spar-root allowable not verified (`allowables.json`, SPAR-20-ALLOW). Re-check the trunnion register, collar inserts and wing-tip pad. |
| **Mechanism and component interactions** | Chamber r 27–35 mm collides with the wing-fixed pinion and its sweep (tip r 1.26 in (32.1 mm)) and the Ø0.16 in (Ø4 mm) shaft. **Fails.** | The loop must clear the pinion shaft (r 0.90–1.12 in (22.9–28.5 mm), aft of the axis), the trunnion flange, and the AK7455 encoder pad. The EMI spec asks for power-to-signal separation (`TILT_ENCODER_WIRING_EMI_SPEC` §2.3, not re-verified here). | Axial length of a 4 × 28 A slip ring is far more than the 0.35–0.48 in gap; no product verified. **Does not fit.** | The whole joint shifts together, so the gear mesh, bearings and encoder keep their relations. Every hull-frame placement of the nacelle, trunnion and pinion moves; the wing-tip pad and stub (`SPAR_TIP_PROTRUSION_64N`) change. |
| **Weight and balance** | — | +0.007–0.013 lbm (+3–6 g) per nacelle (longer feed plus boot, ESTIMATE). On the pivot station, so pitch CG barely moves. | Slip ring mass not verified. | Concept model: boss +0.076 lbm (+34.5 g) solid, channels −0.017 lbm (−7.7 g), spar +0.0083 lbm (+3.8 g): about +0.067 lbm (+30.6 g) per nacelle (ESTIMATE, boss not hollowed). Lateral CG moves outboard 0.91 in (23 mm), which raises roll inertia; pitch CG and pivot residual are unaffected because the mass sits at the pivot station. |
| **Canonical shape** | A ring fairing in the gap (inside the Ø2.76 in (Ø70 mm) collar footprint). | A boot visible in the 0.35–0.48 in gap between the pylon face and the wing tip. | — | The nacelle sits 0.91 in (23 mm) further from the wing tip, which visibly changes the wing–nacelle spacing against REF-CAD-003. Owner judgement. |

## Side by side

| | A | B | C | D |
|---|---|---|---|---|
| Feasible | No (copper strain, pinion) | Yes, if the loop passes a flex/fatigue test | No (does not fit) | Yes |
| Work | — | Wing-tip port and in-wing exit from the spar, boot, loop retention; bench flex test | — | Re-datum the joint: pod pylon, spar stub, wing pad, bake/assembly placements, re-sweep, re-converge the pivot |
| Risk | — | Fatigue; FOD; exposed in the gap | — | Canonical proportion; spar-root moment +6.4 lbf·in (0.72 N·m) |
| Mass per nacelle | — | +0.007–0.013 lbm (+3–6 g) | — | ≈ +0.067 lbm (+30.6 g) concept estimate |

## Option D, modelled (2026-11-08)

**Correction.** The 0.71 in (18 mm) shift was sized for one 0.217 in (5.5 mm) wire. The four wires
leave the spar as a 2 × 2 group, so the aft pair bends on a 0.87 in (22 mm) centreline radius when the
forward pair is at the 0.65 in (16.5 mm) minimum (3 × OD). At 18 mm the aft pair would leave the bend at
X 1.33 in (33.8 mm), inside the duct wall. **The minimum shift is 0.91 in (23 mm)**. That makes the spar
mouth X 2.39 in (60.81 mm), the bend chamber 0.96 in (24.3 mm), and both pairs clear the duct wall: they
leave the bend at X 1.53 and 1.74 in (38.8 and 44.3 mm). If the four are bound as one harness and must
bend at 3 × the bundle OD, 1.57 in (39.8 mm), the shift roughly doubles. That variant is not modelled.

Concept model (`tools/nacelle64_optD_concept.py --shift 23`, manifold3d booleans): the pod collar boss is carried 0.91 in
(23 mm) outboard; trunnion, spar, wing and pinion move with it; each wire runs from the spar bore around its
bend, forward in the annulus, fanning out to its stud; channels are cut through the pod. Results:
- The wires do not cross. Neighbours touch only where they run as the bundle; the closest non-adjacent
  pair is 0.090 in (2.27 mm) apart.
- The wires (which tilt with the pod) never touch the wing or the wing-fixed pinion from −5° to +135°.
- Channels remove 0.42 in³ (6,907 mm³) of pod material (trunnion plug, collar, one bulkhead web).
- Inside the spar the bundle is intended to take the tilt as twist. The model spreads it over 2.76 in
  (70 mm) of spar bore; the real bore is longer, so the twist rate should be lower. Twist length, wire
  torque at 140°, fatigue life and the wing-side spar exit are not yet verified or drawn (WBS
  NAC-64-WIRE-TWIST, NAC-64-WIRE-QUAL).

![Option D, nacelle horizontal: top, bottom, front, back](figures/nacelle64_od17_optD_horizontal.png)

![Option D, nacelle vertical: top, bottom, front, back](figures/nacelle64_od17_optD_vertical.png)

*Pod, cartridge, wing and spar are drawn translucent so the wires show. Red ESC A +, blue ESC A −, orange
ESC B +, magenta ESC B −; gold studs in the disconnect bay; brown the wing-fixed pinion. The view window
is about 3.5 in (88 mm) tall.*

## Option D with the airfoil extended to the nacelle (owner question, 2026-11-10)

*Can the wing's airfoil be carried outboard, ahead of and behind the pivot, to the nacelle so the joint
is not a bare cylinder?* **Partly, and the gap can be kept small at every tilt angle.**

![Option D with a wing-fixed airfoil extension, top and front, 0 and 90 deg](figures/nacelle64_od17_optD_tip_extension.png)

*Tan: the airfoil extension (wing-fixed), modelled by extruding the wing's full-chord tip section from
X 3.32 in (84.3 mm) down to X 1.93 in (49.0 mm). Dark gray: the rotating collar boss, Ø2.13 in (54 mm),
that carries the trunnion in option D. Pod translucent.*

| Check | Finding |
|---|---|
| **Statics and dynamics** | The tilt axis runs spanwise, so tilting rotates every pod point about it without changing its spanwise X. The extension's outboard face can sit 0.04 in (1 mm) off the pod's inboard face (pod max X 1.89 in (48.0 mm) for r ≥ 1.18 in (30 mm)) and that gap stays 0.04 in at every tilt from −5° to +135°. The extension is wing-fixed and carries only its own air load, cantilevered 1.39 in (35.3 mm) off the tip. |
| **Function** | The joint is covered except for the collar. The collar is Ø2.13 in (54 mm) against an airfoil that is about 1.0 in (26 mm) thick at the tip, and it spans the front 58 % of the 3.7 in (94 mm) chord. **80 % of the collar's volume, 1.52 of 1.89 in³ (24,935 of 31,031 mm³), stands outside the airfoil**, above and below the forward half of the extension. |
| **Structural integrity** | The extension has to be bored for the collar (r 1.10 in (28 mm), 0.04 in clearance). That leaves only thin slivers ahead of the collar; most of the extension sits aft of it. |
| **Mechanism and component interactions** | The wing-fixed pinion reaches r 1.26 in (32.1 mm), outside the collar, so the extension needs a pocket for it as the pod relief does now. The wires stay inside the pod and are unaffected. The disconnect bay (r 1.91 in (48.6 mm)) never passes under the extension at any tilt, because the airfoil is only about ±0.5 in (±13 mm) thick. |
| **Weight and balance** | Extension 0.42 in³ (6,867 mm³) solid, 0.017 lbm (7.6 g) per side in PA CF before hollowing; wing-fixed, so the nacelle pivot is unaffected. |
| **Canonical shape** | The gap between wing and nacelle closes to 0.04 in (1 mm) along the chord, but a round hub about twice the airfoil thickness still shows above and below the leading half. Compare it to the canonical wing–nacelle junction (REF-CAD-003) yourself; I have not checked the reference images for this. |

**Ways to fair the collar as well:**
1. A body of revolution (spinner-like) on the collar. It rotates with the nacelle but looks the same at
   every tilt, and the wing-fixed extension wraps it with a constant gap. This is the cleanest fit to the
   constant-gap geometry.
2. Thicken the wing tip locally into a pylon fairing about 2.3 in (58 mm) thick that blends into the
   airfoil. This changes the canonical shape more.
3. Neck the collar down where it passes through the extension. The trunnion's register bore is Ø1.50 in
   (38.1 mm), so the collar cannot get below about Ø1.6 in (40 mm), still about 1.5 times the airfoil.

## Option D with an aft fairing behind the collar (owner direction, 2026-11-11)

*Fairing behind the collar, trailing edge on the line of the wing's trailing edge, thickened to the
best shape for airflow.* Built with `tools/nacelle64_optD_aft_fairing.py`.

**Shape.** A NACA 4-digit symmetric section puts its maximum thickness at 30 % of chord. Here the rotating
collar's widest point falls at 29–30 % of the room between the collar front and the wing TE line, so the
collar becomes the section's round nose and the fairing is the NACA tail behind it. The fairing's
half-thickness at the axis equals the collar radius + 0.04 in (1 mm), so it meets the collar tangent with
no step. Its trailing edge lies on the wing's TE line extended outboard. That line is swept: 6.85 in
(173.9 mm) at the wing tip, 6.35 in (161.2 mm) next to the nacelle. The TE is truncated at 0.08 in (2 mm),
the `AGENTS.md` §7 minimum wall.

![Aft fairing sections with cruise airflow](figures/nacelle64_od17_aft_fairing_section.png)

![Aft fairing, nacelle horizontal: top, bottom, front, back](figures/nacelle64_od17_aft_fairing_horizontal.png)

![Aft fairing, nacelle vertical: top, bottom, front, back](figures/nacelle64_od17_aft_fairing_vertical.png)

| Check | Finding |
|---|---|
| **Statics and dynamics** | The fairing is wing-fixed, loft-bonded 0.28 in (7 mm) into the wing's full-chord section (0.042 in³ (691 mm³) of overlap). It carries only its own air load over a 1.39 in (35.3 mm) span. Tilting rotates the pod about the spanwise axis, so its 0.04 in (1 mm) face gap cannot close. |
| **Function (airflow)** | Thickness 2.21 in (56 mm). The section's t/c is 0.61 at the wing tip and 0.76 next to the nacelle, fineness (chord ÷ thickness) 1.64 and 1.31. That is the best NACA-type tail that fits between the collar and the TE line, but it is still a thick, bluff section. Carrying the tail past the TE line to a fineness of about 3 would cut pressure drag further; the TE-line constraint is what limits it. No drag figure is computed here. |
| **Structural integrity** | Solid it is 1.77 in³ (29,011 mm³). As a 0.08 in (2 mm) SLS skin it can be hollowed; not modelled. There is a pocket for the wing-fixed pinion and a stepped bore that clears the pod's own collar (X ≤ 2.04 in (51.8 mm) within r 1.18 in (30 mm)). |
| **Mechanism and component interactions** | 0 in³ against the pod, collar, trunnion and cartridge at every 5° from −5° to +135° on the starboard model. Nearest gap to the pod and collar at 0°: 0.038 in (0.96 mm). 0 in³ against the pinion. The wires and the disconnect bay are inside the pod and unaffected. |
| **Weight and balance** | 0.071 lbm (32.2 g) per side solid in PA CF, wing-fixed, so the nacelle pivot is unaffected. Hollowing would reduce it. |
| **Canonical shape** | The joint reads as a round hub with a teardrop tail running to the TE line. The fairing is 2.21 in (56 mm) thick against the wing's ~1.0 in (26 mm) at the tip, so there is a thickness step where the fairing meets the wing (front view). A short spanwise glove blending the fairing down to the wing section over 1.5–2 in (38–51 mm) of wing would remove the step; that is a wing change and is not modelled. Owner judgement against REF-CAD-003. |

## Smoothing the fairing-to-wing junction (owner question, 2026-11-11)

**Where the step comes from.** In option D the rotating bearing housing (bearings, ring gear Ø1.64 in
(41.6 mm), Hall magnet Ø1.62 in (41.2 mm)) has to sit in the gap between the nacelle and the wing. Its
fairing is 2.21 in (56 mm) thick; the wing's tip section is about 1.0 in (26 mm). At the junction each
surface steps by up to 0.65 in (16.4 mm). The only fix is a gradual thickness change. The question is how
much span the change is spread over.

**What "laminar" means here.** At 40 kt the wing tip runs at Re ≈ 131,000
(`docs/WING_ATTACH_INTERFACE.md`, "What published S1223 data still applies"). In this regime laminar
separation bubbles dominate. The practical aim is attached flow and no junction vortex; holding a long
laminar run is not a realistic goal. The built tip section is already about 26.7 % thick, "closer to a
strut-fairing nose than to a low-Reynolds high-lift section" (same document).

![No glove vs 1.50 in and 3.15 in gloves, top and front](figures/nacelle64_od17_glove_compare.png)

*Copper: a wing-fixed glove that morphs the fairing outline into the wing's own section with a smoothstep
blend. A smoothstep has zero spanwise slope at both ends, so the glove adds no crease where it starts or
ends. Built with `tools/nacelle64_optD_glove.py`.*

| | No glove (as drawn) | Glove 1.50 in (38 mm) | Glove 3.15 in (80 mm, all the usable span) |
|---|---|---|---|
| Junction | hard step | smooth, tangent at both ends | smooth, tangent at both ends |
| Peak spanwise surface slope | — (a step) | 38° | 21° |
| Material added (solid / as a 0.08 in (2 mm) skin, ESTIMATE) | — | 0.147 lbm (66.7 g) / ≈ 0.07 lbm (32 g) | 0.321 lbm (145.5 g) / ≈ 0.125 lbm (57 g) |
| Clearance to pinion, trunnion, collar | — | 0 in³ contact | 0 in³ contact |

The wing is only 3.77 in (95.7 mm) long from tip to root, and its clean section ends at X 6.5 in
(165 mm). So 3.15 in (80 mm) is the most span a glove can use, and even that leaves a 21° peak surface
slope.

**The six checks for the glove.**
- **Statics and dynamics:** wing-fixed; it adds mass at the wing tip, and its air load passes into the
  wing spar.
- **Function:** removes the step. Whether the flow stays attached over a 21–38° spanwise flare at
  Re ≈ 131,000 is **not established**. That needs a 3-D CFD run of the junction (the repo's OpenFOAM setup,
  `tools/nacelle_intake_cfd.py`, is the starting point) or a wind-tunnel check.
- **Structural integrity:** printable as a skin over the wing tip, or as part of the wing print.
- **Mechanism and component interactions:** inboard of the trunnion flange (X 3.11 in (79.0 mm)), so it
  meets nothing that tilts; no contact with the pinion.
- **Weight and balance:** 0.07–0.13 lbm (32–57 g) per side as a skin (ESTIMATE), wing-fixed; the
  nacelle pivot is unaffected.
- **Canonical shape:** the wing visibly swells toward the tip (front view). This is a larger departure
  from REF-CAD-003 than the fairing alone.

**Other ways to soften it, alone or together:**
1. **A junction fillet** (a concave radius where fairing meets wing). Small and cheap; it rounds the corner
   and helps the junction (horseshoe) vortex, but it does not remove the thickness change.
2. **A leading-edge root fillet** ahead of the collar–wing junction. It aims at the same junction vortex.
3. **A slimmer joint at the wing end.** Neck the rotating housing to about Ø1.8 in (46 mm) around the
   gear and magnet. That cuts the step by about 20 %; it is a trunnion redesign.
4. **Accept the step as an end plate,** with rounded edges. It is the lightest option and leaves the wing
   canonical.

**My recommendation:** the 3.15 in (80 mm) glove plus a junction fillet if smooth flow is the priority,
but only after a CFD check of the junction, because a 21° flare can itself separate at this Reynolds
number. If you want to keep the canonical wing, take option 4 with fillets 1 and 2.

## Junction CFD: 1.50 in glove vs rounded end plate with fillets (owner direction, 2026-11-11)

**Setup** (`tools/od17_junction_cfd/`):
- **Solver:** OpenFOAM v1912 (Ubuntu package), steady incompressible `simpleFoam`, k-ω SST with the
  Spalding wall function.
- **Flow:** 40 kt (20.58 m/s) along the chord, ν = 1.46 × 10⁻⁵ m²/s, inlet turbulence 0.5 %; tip
  Re ≈ 131,000.
- **Domain:** a spanwise strip from the nacelle flank (X 1.89 in (48 mm)) to near the wing root (X 6.50 in
  (165 mm)), with slip walls at both ends and slip far-field walls 4.7 in (120 mm) above and below the tilt axis
  (`mkcase.py`: Y ±0.12 m). Blockage (body frontal area over the domain cross-section): 15.4 % for the
  as-built body, 16.1 % capped (measured 2026-11-16 from the CFD bodies); see Limits.
- **Body:** wing + collar nose + aft fairing + the transition under test.
  - **Glove:** the 1.50 in (38 mm) smoothstep glove.
  - **End plate:** the fairing ends in a 0.24 in (6 mm) convex rounding and a short wall, and a
    0.24 in (6 mm) concave fillet runs around the whole perimeter into the wing. The fillet ahead of the
    collar is part of that same perimeter fillet.
- **Mesh:** snappyHexMesh, 1.16 M cells (glove) and 1.23 M cells (end plate), `checkMesh` OK, 3 prism
  layers; y+ median 5.0 / 4.1, 95th percentile 14.3 / 13.4.
- **Averaging:** the separated wake keeps the steady solution oscillating, so drag and reversed-flow area
  are averaged over the saved iterations 1,500–2,000 and their standard deviation is reported.
- **Post-processing:** forces and wall shear are computed from the near-wall cells (pressure +
  (ν + ν_t)·∂U/∂n). This OpenFOAM build cannot run function objects.

| | 1.50 in glove | Rounded end plate + fillets |
|---|---|---|
| Drag of the strip (wing segment + fairing + junction) | **0.171 lbf (0.759 N)**, sd 0.005 lbf (0.022 N) | **0.146 lbf (0.650 N)**, sd 0.004 lbf (0.016 N) |
| of which pressure / viscous | 0.166 / 0.005 lbf (0.737 / 0.022 N) | 0.140 / 0.006 lbf (0.624 / 0.026 N) |
| Drag area C_D·A | 4.53 in² (2,924 mm²) | 3.88 in² (2,506 mm²) |
| Reversed-flow area, junction strip X 2.95–5.12 in (75–130 mm) | 8.52 in² (5,496 mm²), sd 1.37 in² (886 mm²), of 21.3 in² | 6.86 in² (4,425 mm²), sd 1.35 in² (874 mm²), of 21.8 in² |

![Streamwise wall shear, top and bottom (blue = reversed flow)](figures/nacelle64_od17_cfd_wall_shear.png)

![Velocity sections at X 3.27, 3.74, 4.33 in with flow vectors](figures/nacelle64_od17_cfd_sections.png)

**What it shows.**
1. **The end plate has 14 % less drag than the glove:** 0.146 vs 0.171 lbf, a difference about 5 times
   the iteration-to-iteration spread. The glove carries the thick, separating section about 1.5 in
   further inboard (sections at X 3.74 in (95 mm)). The end plate keeps it to the gap, at the price of a
   trailing vortex off the end-plate edge (the disturbed region above the wing at X 3.74 in).
2. **Both lose most of their drag to separation on the fairing's upper aft surface.** That is the dark
   region in the X 3.27 in (83 mm) sections, and it reaches the trailing edge. With t/c 0.61–0.76
   (fineness 1.31–1.64) the fairing behaves as a bluff body at this Reynolds number. Pressure drag is
   96–97 % of the total in both cases. The biggest remaining lever is the fairing itself: a longer tail
   past the TE line, or a thinner collar, not the junction shape.
3. **Reversed-flow area** is lower for the end plate, but the difference is about one standard deviation,
   so on its own it is not decisive.
4. **The clean wing shows trailing-edge separation in both runs** (26 % of the reference strip is
   reversed). That is the built tip section, not the junction, and it is the same in both cases.

**Limits (read before relying on the numbers):**
- One mesh per body and no grid-convergence study. Each body has its own snappyHexMesh mesh, so the
  bodies are not compared on an identical grid.
- The ± figures are the iteration-to-iteration standard deviation of an oscillating steady solution. They
  measure how much the solution wanders, not the modelling uncertainty, which is larger and not quantified.
- Blockage is about 15–16 % with slip walls 4.7 in (120 mm) above and below. That is well above the level
  at which wind-tunnel practice applies blockage corrections, so absolute drag is inflated by an
  unquantified amount. The bodies have similar blockage, so the comparison between them is less affected.
- Fully turbulent RANS. There is no transition model, and at Re ≈ 131,000 the real flow has laminar
  separation bubbles that this does not capture. Absolute drag is therefore uncertain; the comparison
  between the two options is the useful result.
- Steady solver with an oscillating wake, averaged over 6–11 snapshots.
- Slip walls stand in for the nacelle flank and the fuselage. The rotating collar is modelled as a static
  solid with no running gaps.
- Cruise only (0° tilt, 0° incidence, 40 kt); no hover or incidence sweep.
- The CFD fairing's trailing-edge half-thickness floor was 0.024 in (0.6 mm); the printed fairing's is
  0.039 in (1.0 mm). Logged as OD17-TOOLS-01; not expected to change the A-versus-B comparison.
- The wall-shear map has speckle near the leading edge where the near-wall probe lands in a neighbouring
  cell; the integrated numbers are not sensitive to it.

**Conclusion for OD-17:** of the two, the **rounded end plate with fillets** is better: less drag, the
same or less reversed flow, no added wing mass, and the canonical wing is kept.


## Longer-tail CFD: trailing edge 22.8 deg to 11.9 deg (2026-11-11)

Same solver, mesh settings, averaging and limits as the junction CFD above. Both bodies carry the approved
rounded end plate with fillets. The longer-tail wing is the real OpenSCAD wing re-rendered with tip chord
3.66 in (93 mm) to 4.37 in (111 mm), spar-bore dihedral set to 0.025 in (0.63 mm) so the model builds; the
fairing follows the new trailing-edge line.

| | Current TE (22.8 deg) | Longer tail (11.9 deg) |
|---|---|---|
| Drag of the strip | 0.146 lbf (0.650 N), sd 0.004 lbf | **0.118 lbf (0.526 N)**, sd 0.003 lbf |
| of which pressure / viscous | 0.140 / 0.006 lbf (0.624 / 0.026 N) | 0.111 / 0.007 lbf (0.496 / 0.030 N) |
| Drag area C_D*A | 3.88 in^2 (2,506 mm^2) | 3.14 in^2 (2,028 mm^2) |
| Reversed-flow area, junction strip | 6.86 in^2 (4,425 mm^2), sd 1.35 | 6.40 in^2 (4,131 mm^2), sd 0.69 |
| Cells | 1.23 M | 1.25 M |

Drag falls 19 % (0.028 lbf (0.125 N), about 8 times the iteration spread), with the strip carrying a larger
wing. Reversed-flow area falls 7 %, within the spread. The clean-wing reference region shows 0.31 reversed
against 0.26, so the longer tail does not remove trailing-edge separation on the wing itself. Same single
mesh, fully turbulent, 0 deg, slip-wall limits as above.

![Wall shear, both cases](figures/nacelle64_od17_tail_cfd_wall_shear.png)

![Sections, both cases](figures/nacelle64_od17_tail_cfd_sections.png)

## Owner decisions on OD-17 (2026-11-11)

- **Power crossing: DECIDED 2026-11-11. Option D, tilt joint moved 0.91 in (23 mm) outboard**
  (`P64_JOINT_SHIFT` in `nacelle_64_scale.scad`). Wires routed unbound and qualified by test (OD-24
  item 3, WBS NAC-64-WIRE-QUAL).
- **Junction: DECIDED. Rounded end plate with fillets** (0.24 in (6 mm) convex rounding, short wall, 0.24 in
  (6 mm) concave fillet), not the 1.50 in glove. Basis: the junction CFD above (14 % less drag).
  *Caveat added 2026-11-16 (brief review, finding 3):* that 14 % compares two idealised zero-wall bodies.
  The as-built fairing (see the as-built CFD at the end of this brief) has an open bore and printing
  allowances the comparison did not include. The decision stands; WBS OD17-JUNC-RETEST re-runs the glove
  against the end plate on as-built geometry.
- **Longer tail: DECIDED 2026-11-11, REJECTED. Keep the 22.8 deg trailing-edge taper** (tip chord 3.66 in (93 mm), spar-bore dihedral unchanged). Owner: the improvement is real but not enough to matter for flight performance. CFD basis: 19 % less strip drag, reversed-flow area within the spread. The note below is kept as history.
- ~~Longer tail: OPEN, owner decides 2026-11-12.~~ Direction given: keep the trailing edge a straight
  linear taper, and rotate it toward (not all the way to) parallel with the leading edge. Case in
  progress: tip chord 3.66 in (93 mm) to 4.37 in (111 mm), trailing-edge angle 22.8 deg to 11.9 deg, root
  chord and leading edge unchanged, fairing following the new line (t/c 0.77-0.60 to 0.52-0.47). Needs the
  wing re-render with the spar bore dihedral changed 0.057 in (1.46 mm) to 0.025 in (0.63 mm), and a full
  wing-pod-pinion sweep, before it can be adopted. Planform:
  `figures/nacelle64_od17_tail_planform.png`.

## Recommendation

**D**, if the 0.91 in (23 mm) change in the wing–nacelle spacing is acceptable to you against the
canonical references. It keeps the 28 A conductors inside protected structure, and it is intended to take
the tilt as twist in the spar bore, which is what that bore was sized for, so that nothing flexes in
bending each cycle (twist length, torque and fatigue unverified: NAC-64-WIRE-TWIST). Otherwise **B**, gated on a bench flex test of 10 AWG fine-strand silicone through the 140° cycle
before any part is drawn.

**Still unverified:** the NASA-STD-8739.4A
bend-radius clause the repo cites; the 10 AWG loop stiffness and fatigue life; the spar-root allowable;
and every mass marked ESTIMATE.

## Sprint 2 as built (2026-11-11)

Implements the decisions above. Built, rendered and checked on both pods (the port pod rendered with
`PYLON_SIDE=-1`, mirrored into the starboard frame; every figure below is identical on both sides).
Commands: `tools/nacelle64_assembly_check.py --stage all`, `tools/nacelle64_wing_fairing.py`.

![As-built wire paths: section, tilt-axis view and top view](figures/nacelle64_od17_s2_wire_paths.png)

*Red/blue: the forward and aft wires of ESC A; orange/magenta: ESC B. Arrow: the bay's travel as the pod
tilts. Paths are built to a 0.217 in (5.5 mm) wire envelope; the selected Daburn 2617/10 is 0.207 in
(5.30 mm) nominal OD [REF-PWR-016] (SPAR-20-WIREOD, closed 2026-11-12).*

**What changed in the parts.** `P64_JOINT_SHIFT = 0.91 in (23 mm)` is one number in
`nacelle_64_scale.scad`. The pod, the trunnion SCAD, the assembly check, the hull-frame bake and the tilt
dynamics read it. In the pod the Ø2.13 in (54 mm) collar boss now runs from the old collar station out to
the moved flange rim (flange rim at X 2.95 in (74.8 mm), `COLLAR_X1`), the Ø1.68 in (42.6 mm) cavity
is continuous from the old station to the moved register and doubles as the 0.96 in (24.3 mm) bend
chamber, and four wire channels (`od17_wire_channels`) are cut to the bay studs. The wing-fixed aft
fairing and rounded end plate are a new published part, `PRINT-WING-TIP-FAIRING` (2 per aircraft).

| Check | Finding |
|---|---|
| **Statics and dynamics** | Tilting rotates the pod about the spanwise axis, so the fairing gap cannot close. The fairing is wing-fixed and carries only its own air load over a 1.39 in (35 mm) span. The wires are intended to carry the tilt as twist inside the spar bore, so that no conductor flexes in bending; twist length, torque and fatigue are unverified (NAC-64-WIRE-TWIST). Spar-root moment grows 6.4 lbf·in (0.72 N·m) (brief, option D); the spar allowable is still unverified (SPAR-20-ALLOW). |
| **Function** | Fits geometrically; qualification pending NAC-64-WIRE-QUAL (the bend basis is a declared centreline interpretation, OD-24 item 3). Four wires run from the spar mouth to their own studs, each with a tightest point of at least 0.650 in (16.50 mm), 3 × wire OD, and no two wires interpenetrate. The first drawn paths had 0.08–0.14 in (2.1–3.6 mm) kinks; the check caught them, and the aft pair's bend plane is now tilted 12° so it fans out inside the bend. Wire to duct wall at least 0.088 in (2.24 mm). The 4-wire bundle (0.32 in (8.14 mm) radius) clears the spar mouth and the bend chamber. |
| **Structural integrity** | Bay inserts keep 0.091 in (2.31 mm) minimum wall to the flow bore (minimum 0.079 in (2.0 mm)). The fairing's outer half-thickness at the tilt axis is bore radius + 0.079 in (2.0 mm) for the same minimum wall, so it is 0.08 in (2 mm) thicker per side than the CFD body (OD17-FAIR-WALL, below). The fairing is a hollow 0.059 in (1.5 mm) shell (first build was 0.079 in (2.0 mm); 1.5 mm decided under OD-25 A, OD-24 item 4) with a 2 lb/ft³ foam core (owner 2026-11-11, OD17-FAIR-HOLLOW); two Ø0.16 in (4 mm) fill/vent holes in the outboard cap are also the SLS powder-escape holes. |
| **Mechanism and component interactions** | Static overlaps at tilt 0: only the known pod/cartridge rib contact, 0.0007 in³ (12 mm³). Sweep −5…+135°: trunnion ring gear against pinion only (tooth phase, by design); pod material in the pinion sweep 0 in³ (0 mm³); wires and fairing against every wing-fixed part 0 in³ (0 mm³). Nearest gaps: fairing to pod 0.039 in (0.99 mm), to pinion 0.031 in (0.78 mm), to trunnion 0.039 in (1.00 mm). |
| **Weight and balance** | Fairing 0.046 lbm (20.7 g) PA CF shell at 1.5 mm skin [REF-MAT-015] + 0.0008 lbm (0.4 g) foam per side (first 2.0 mm build 0.051 lbm (23.2 g); 0.011 lbm (5.0 g) saved per aircraft) (0.080 lbm (36.4 g) solid before the owner's 2026-11-11 hollow-and-foam direction). Joint extension per nacelle: pod +0.046 lbm (+20.8 g) measured on the renders (369,451 → 388,178 mm³), spar +0.009 lbm (+3.9 g) ESTIMATE. Ledger at the Sprint 2 build (2.0 mm skin): hover AUW 6,403 g (14.12 lbm) → 6,500 g (14.33 lbm), T/W 1.48 → 1.46. Re-run 2026-11-16 at `main` (1.5 mm skin, plus the later Bay A / Observer changes, BAYA-FWD-08): hover_4000 AUW 6,554 g (14.45 lbm), T/W 1.45; heaviest_4000_payload 6,781 g (14.95 lbm), T/W 1.40 (`current-specification/auw_ledger.json`). The pod roll-up still uses the pre-shift published pod until NAC-64-REBAKE (S3); the ledger carries the joint extension as its own row until then. Wing-fixed fairing: the nacelle pivot is unaffected. |
| **Canonical shape** | The nacelle sits 0.91 in (23 mm) further from the wing tip (accepted 2026-11-11). Wing planform unchanged (22.8° taper kept). The fairing outer shape is **HELD** pending OD17-FAIR-BORE (OD-24 item 2; the as-built CFD at the end of this brief); a combined run on the chosen bore treatment follows that decision. Owner judgement against REF-CAD-003 stands. |

**Harness lengths (pod side, centreline, spar mouth to stud lug).** Forward pair 2.43 in (61.7 mm); aft
pair 2.78 in (70.7 mm). The wing-side run (spar bore to the wing's connection) is not drawn in this
sprint; cut length = pod-side run + wing-side run + service loop.

### OD-24 — owner decisions (decided 2026-11-11; numbered OD-18 until 2026-11-16, renumbered to clear a collision with the NoNFO OD-18)

**Decided by the owner, 2026-11-11:** item 1 — accept the `wires` check as the WA-R10 exit; item 2 — **hold** the fairing outer shape until a CFD drag re-run on the thickened shape; item 3 — wires routed **unbound**, centreline basis taken as an interpretation, qualified by the torsion-and-bend test (WBS NAC-64-WIRE-QUAL), channel enlarged only if the test fails; item 4 — skin **1.5 mm** under OD-25 option A (adopted into `AGENTS.md` §7). The original briefs follow.

1. **Cable exit criterion.** The plan wrote it as "`--stage cable` finds a route at 0.32 in (8.14 mm)
   radius", i.e. one 0.64 in (16.3 mm) corridor for the whole bundle from the spar to the bay. Option D
   cannot meet that and never meant to: after the bend the wires run in a 0.35 in (9 mm) annulus between
   the duct and the skin, so they fan out as four separate wires. The check I ran instead is `--stage wires`
   (above): bundle corridor of 0.32 in radius through the spar mouth and bend chamber, then four separate
   wire paths with bend, clearance and no-overlap tests. The old `cable` stage still runs and still
   reports no bundle route to the bay, which is expected. **Decision: accept the wires check as the WA-R10
   exit (I recommend yes), or require a single-bundle route (that means roughly doubling the shift, per
   "Option D, modelled").** **Decided 2026-11-11: wires check accepted.** The `cable` stage stays as an
   information-only check.
2. **Fairing wall.** A zero-wall fairing cannot print. I thickened it by 0.08 in (2.0 mm) per side at the
   tilt axis and truncated the trailing edge at 0.08 in (2.0 mm). Drag effect not re-run. **Decision:
   accept, or order a CFD re-run first.** **Decided 2026-11-11: CFD re-run first** (WBS OD17-FAIR-CFD);
   the outer shape is not released until it is done. *Outcome 2026-11-12/16:* re-run done (+23 % drag,
   as-built CFD at the end of this brief); the outer shape stays **HELD** pending OD17-FAIR-BORE, and a
   combined run on the chosen bore treatment follows that decision.
   *Outcome 2026-11-21 (owner, `docs/THEME_N_DECISION_BRIEFS.md` brief C, C1):* the as-built fairing
   is accepted and the outer shape is **released**; no bore treatment, no combined run.
3. **Bend-radius clause.** The repo's NASA-STD-8739.4A citation (Table 7-1, §7.2.19, `REFERENCES.md`
   REF-NASA-001) gives 3 × OD for an overall harness. I applied it to each wire. If the four are bound as
   one harness the minimum is 3 × 0.523 in = 1.57 in (39.8 mm), and the shift roughly doubles. I did not
   re-fetch the standard this session. **Decision: confirm wires are routed unbound, or reopen OD-17.**
   *Added 2026-11-11 (wire report review):* the 0.65 in channel passes 3 × OD by 0.7 mm measured on the
   centreline. Measured to the inside of the bend it fails (about 13.3-13.9 mm against 3 × OD = 15.9 mm
   (0.626 in) at the Daburn 2617/10 nominal 5.30 mm OD, or 16.5 mm (0.650 in) at the 5.5 mm envelope), and the
   105/30 silicone class carries a 10 × OD maker limit (Alpha 391000). Confirm the Table 7-1 basis; the
   torsion test now includes the installed channel bend (`reports/UAV ESC wire market survey.md`).
   **Decided 2026-11-11: unbound, qualified by test.** Table 7-1 as read defines OD only as "Outside
   Diameter" and does not state a centreline or inside-radius basis, and it has no single-wire row, so
   applying the harness row per wire on the centreline is a declared interpretation. The installed
   bend is qualified by WBS NAC-64-WIRE-QUAL; the channel is redrawn to about 0.73 in (18.5 mm)
   centreline only if that test fails.
4. **Fairing skin.** You directed a hollow, foam-filled fairing with the minimum skin that holds its shape.
   I built it at 0.079 in (2.0 mm), the `AGENTS.md` §7 exterior-shell skin. *Corrected 2026-11-11:* the
   earlier 0.039 in (1.0 mm) "SLS process minimum" mis-cited REF-MFG-001 p. 15 (a tank wall). The interim
   floor for PA CF is **0.059 in (1.5 mm)** (`docs/SLS_MIN_WALL_THICKNESS.md`, foam-backed
   non-load-bearing row), which needs OD-25 or a §7 waiver. Rebuild with
   `tools/nacelle64_wing_fairing.py --skin 1.5` for the mesh mass. Neither skin is load-checked; the
   part carries only its own air load. **Decision: 2.0 mm (as built) or 1.5 mm under OD-25.**
   **Decided 2026-11-11: 1.5 mm under OD-25 option A.** Rebuilt: 0.046 lbm (20.7 g) shell + 0.5 g foam
   per side (was 23.2 g), 0.011 lbm (5.0 g) saved per aircraft. Ray-cast check: shell body median
   1.50 mm; readings below 1.4 mm are in the bonded fillet toe (within 6 mm of the wing) or within
   2 mm of a sharp edge (hole lips, bore edge, trailing-edge cut), i.e. ray artefacts.

## As-built fairing CFD (OD17-FAIR-CFD, owner OD-24 item 2; run 2026-11-12)

**Question.** Does the fairing as thickened for printing (2.0 mm wall at the tilt axis, 2.0 mm trailing-edge
cut, 94 % fillet toe) cost drag against the zero-wall body of the junction CFD above?

**Method.** Same solver, flow, domain, averaging and post-processing as the junction CFD
(`tools/od17_junction_cfd/`). The end-plate case was re-run in this container and reproduces the earlier
result. The as-built body is built from the real parts by `geom_asbuilt.py`: the printed fairing with its bore
cut, the pod collar as a solid r 1.10 in (28 mm) cylinder to X 2.94 in (74.8 mm) (the 0.04 in (1 mm)
running gap closed, as this mesh cannot resolve it), and the actual trunnion, spar, pinion and wing. The foam
cavity is not modelled. Mesh 1.51 M cells, y+ median 3.2, 95th percentile 12.1.

| | Zero-wall end plate (idealised) | As-built fairing assembly |
|---|---|---|
| Drag of the strip | **0.147 lbf (0.652 N)**, sd 0.003 lbf (0.015 N) | **0.181 lbf (0.806 N)**, sd 0.004 lbf (0.016 N) |
| of which pressure / viscous | 0.141 / 0.006 lbf (0.626 / 0.027 N) | 0.175 / 0.006 lbf (0.778 / 0.028 N) |
| Drag area C_D·A | 3.90 in² (2,514 mm²) | 4.81 in² (3,105 mm²) |
| Reversed-flow share of the junction strip | 30 % | 31 % |

![As-built velocity sections, end plate above, as-built below](figures/nacelle64_od17_asbuilt_cfd_sections.png)

![As-built streamwise wall shear](figures/nacelle64_od17_asbuilt_cfd_wall_shear.png)

**What it shows.**
1. **The as-built assembly has 23 % more drag than the idealised end plate:** 0.181 vs 0.147 lbf, a
   difference of about seven times the combined iteration-to-iteration spread. A comparison with the
   1.50 in glove (0.171 lbf) is not meaningful: the glove was an idealised zero-wall body and no as-built
   glove exists. For the two fairings on the aircraft that is about 0.069 lbf (0.31 N)
   more than the idealised shape at 40 kt; the aircraft's total drag was not computed here.
2. **The cause is not the open bore** (hypothesis tested and refuted by the capped-bore run below:
   capping it raised drag). Beyond the collar end (X 2.94 in
   (74.8 mm)) and the trunnion (X 3.11 in (79.0 mm)) the fairing's 2.20 in (56 mm) bore holds only the wing
   and a spar tube out to the fairing's end at X 3.71 in (94.3 mm). The section at X 3.27 in (83 mm)
   shows the airflow meeting the wing nose, then a C-shaped wall with an open pocket and a wide separated
   wake behind it. The idealised body, like the glove, had a solid nose through this zone, so neither earlier
   case tested the printed surface.
3. **What is not separated:** the thicker tail, the trailing-edge cut and the fillet toe are mixed in with
   the open bore and the real collar, trunnion and spar steps; no run isolates them. The two bodies also
   differ in the collar and trunnion detail, so the 23 % is a bound on the combined effect, not on one feature.
4. **Reversed-flow share:** 31 % against 30 %. The two shares are taken over different wetted areas
   (the as-built body's junction strip includes the bore pocket), and the difference is inside the
   spread, so no conclusion about the junction is drawn from them. The extra drag is pressure drag
   (0.175 vs 0.141 lbf pressure; viscous unchanged at 0.006 lbf).

**Limits.** All the junction-CFD limits apply (one mesh per body, no grid study, fully turbulent with no
transition model, steady solver on an oscillating wake averaged over iterations 1,500–2,000, spread is
not uncertainty, cruise only, 15–16 % blockage). In addition: the two bodies here are on different
meshes (1.23 M and 1.51 M cells); the collar is a static solid with its 0.04 in (1 mm) running gap
closed, which also closes the leak paths that could change the pressure in the bore; the foam cavity is
not modelled; the strip has slip walls, not the aircraft.

**Retraction.** A first as-built run on 2026-11-12 gave 0.243 lbf. Its body had been built without the
bore (a solid flat-faced tail block where the part is open); that number is withdrawn and is not used here.

### Capped-bore isolation run (brief review finding 1, 2026-11-16)

Run 2026-11-12 to 11-19 in this repository's CFD setup (`geom_asbuilt.py S --cap`, the pocket filled
from the collar end to the fairing end, nothing else changed; 1.27 M cells, iterations 1,500–2,000
averaged over 11 saved snapshots, same machine as the plain as-built run).

| Body | Drag at 40 kt | sd (11 iterations) | Reversed-flow area in strip |
|---|---|---|---|
| Idealised end plate | 0.147 lbf (0.652 N) | 0.003 lbf (0.015 N) | 6.55 in² (4,229 mm²) of 21.8 in² |
| As built, bore open | 0.181 lbf (0.806 N) | 0.004 lbf (0.016 N) | 9.51 in² (6,135 mm²) of 30.7 in² |
| As built, bore capped | **0.208 lbf (0.925 N)** | 0.004 lbf (0.019 N) | 7.20 in² (4,644 mm²) of 23.8 in² |

**Result: the hypothesis is refuted.** Filling the pocket *raised* drag by about 15 % (0.027 lbf
(0.12 N)), about five times the combined spread. The open bore is therefore not the cause of the +23 %
over the idealised shape; the excess comes from the rest of the as-built body: the printing allowances
(thicker tail, trailing-edge cut, fillet toe) or the real collar, trunnion and spar steps, which are
still not separated. A plausible reading is that the open pocket vents the nose stagnation region while
a closed blunt face carries full stagnation pressure, but no run tests that. **A nose cap is ruled out
as a drag fix.**

Limits: as above, plus the capped and open bodies are on different meshes (1.27 M and 1.51 M cells) and
the difference is a single pair of runs with no grid study; the sign is the robust finding, the 15 % is
not.

### Blockage sensitivity and the as-built glove retest (OD17-CFD-BLOCKAGE, OD17-JUNC-RETEST; run 2026-11-28/29)

Same setup as above (`tools/od17_junction_cfd/`, iterations 1,500–2,000 averaged over 11 saved
snapshots). Blockage cases: `mkcase.py S <body> 0.24`, far-field slip walls moved from 4.7 in (120 mm)
to 9.4 in (240 mm) above and below the tilt axis, which halves the blockage to about 8 %. The glove case
is `geom_asbuilt.py S --glove` at the original far field (Y ±0.12 m), so it compares with the as-built
end plate at 0.806 N.

| Case | Far field | Drag at 40 kt | sd | Cells |
|---|---|---|---|---|
| Idealised end plate | ±4.7 in | 0.147 lbf (0.652 N) | 0.003 lbf | 1.23 M |
| Idealised end plate | ±9.4 in | **0.141 lbf (0.626 N)** | 0.006 lbf (0.025 N) | 1.34 M |
| As-built end plate | ±4.7 in | 0.181 lbf (0.806 N) | 0.004 lbf | 1.51 M |
| As-built end plate | ±9.4 in | **0.167 lbf (0.743 N)** | 0.005 lbf (0.022 N) | 1.60 M |
| As-built glove (approximation) | ±4.7 in | **0.257 lbf (1.145 N)** | 0.009 lbf (0.042 N) | 1.59 M |

**Blockage (OD17-CFD-BLOCKAGE).** Doubling the far field lowers strip drag by 4 % (idealised) and 8 %
(as-built): the absolute numbers at ±4.7 in are inflated by that much. The as-built/idealised ratio
falls from 1.24 to 1.19, so the as-built excess is real and not a blockage artefact; about a fifth of it
was. The spreads also grew (sd 0.022–0.025 N against 0.015–0.016 N), so the ±9.4 in runs are noisier.
Conclusions above that rest on ratios between bodies at the same far field stand; absolute drag figures
from the ±4.7 in runs should be read as up to 8 % high.

**Glove retest (OD17-JUNC-RETEST).** On as-built geometry the glove has **42 % more drag** than the end
plate (1.145 against 0.806 N, about eight times the combined spread). Almost all of it is pressure drag
(1.134 N against 0.778 N), and the reversed-flow share of the junction strip rises to 57 % (13,446 of
23,423 mm²) against 31 %. **The glove does not win; the end-plate decision (OD-17) stands and does not
return to the owner.** The earlier 14 % idealised advantage of the end plate is confirmed in sign and
grows on the printed parts.

**Limits.** All the limits above apply. In addition, the as-built glove is an APPROXIMATION: the glove
is widened from a 1.10 in (28 mm) to a 1.18 in (30 mm) half-width to stand in for a printed 0.08 in
(2 mm) wall and then bored like the fairing; no printable glove part was designed. The glove case was
not re-run at ±9.4 in; with the end-plate sensitivity at 8 %, a 42 % gap cannot close from blockage.
