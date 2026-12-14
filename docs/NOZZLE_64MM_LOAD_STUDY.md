# 64 mm Iris Nozzle — Gas Load, Spring and Servo Study (2026-11-21)

License: CC BY-SA 4.0 — see LICENSES/CC-BY-SA-4.0 (SPDX-License-Identifier: CC-BY-SA-4.0)

**Author:** Steve Griffing, PE(CSE), CISSP-ISSEP, CPP (GitHub `Stab-Rabbit-coding`), owner direction
2026-11-21 ("resolve the load calculations to ensure the nozzles do their jobs and the servos do as
well").
**Analysis:** Claude (Claude Opus 5.5, Anthropic), with the `statics-and-dynamics` and
`mechanical-engineering` skills. **Reproduce:** `/usr/bin/python3 tools/nozzle64_flap_loads.py`
(gas loads) and `/usr/bin/python3 tools/nozzle64_linkage_ma.py` (linkage, §4).
**Owning items:** `airframe/wings-nacelles/WBS.md` NAC-64-SERVO-01, NAC-64-SERVO-HOLD,
NAC-64-NOZ-EXIT, NAC-64-NOZ-BALANCE (rejected); plan `docs/plans/2026-11-16-001-...` (D-SV-2, U2, U6, U8);
`docs/THEME_N_DECISION_BRIEFS.md` briefs D and E.

> **WARNING** — These results are analytical, unreviewed, and are not a substitute for a qualified
> engineer. A licensed Professional Engineer or an equivalently qualified authority shall review
> and accept them before they are applied to flight hardware. The nozzle is part of the hover
> thrust path; a nozzle that cannot reach or hold its scheduled position changes thrust in flight.

![Nozzle load study](figures/nozzle64_flap_loads.png)

![Linkage mechanical advantage](figures/nozzle64_linkage_ma.png)

## 1. Prior studies

None computed the gas load. The drive was fit-closed (2026-10-04) against a fail-open spring of
0.45 lbf (2.0 N) at the ring ear and an **assumed** flap allowance of 0.38 lbf (1.7 N), marked
"PENDING-U8" for a bench measurement (`tools/nozzle_servo_linkage_64.py`; plan 2026-09-28-001 U8
carries a 20 N placeholder). Its "holding" force was taken as 50 % of stall. Station pressures in
`nacelle_esc_bay.scad` (50 mm, inter-stage −2,781 Pa) are upstream of the fans' second stage and do
not describe the nozzle.

## 2. Method

- **Geometry, measured.** The eight flaps are rendered from `nacelle_nozzle_iris_64mm.scad` at seven
  angles from open (−2.54°) to closed (12.94°) and sliced for the wetted inner radius. The exit is
  read at the trailing edge of the inner face (0.7 mm short of the tip bevel), not at the minimum
  radius: open, the flaps diverge and the smallest radius is the hinge clevis lobes (§3, Finding 2).
- **Flow.** One-dimensional and incompressible (duct M 0.21): the exit is a subsonic free jet at
  ambient static pressure, and the static pressure at area A is
  Δp = q_e [1 − (A_e/A)²]. The exit dynamic pressure q_e is bounded three ways per nacelle (two
  QF2822-2300KV fans in series, 5.23 lbf (23.24 N) each at full throttle [REF-EDF-003]; stock exit
  ASSUMED equal to the bore): **constant pressure rise** (lower bound), **constant jet power**
  (nominal), **constant thrust** (upper bound, used as the design case because a fan's pressure
  rises toward shutoff as the nozzle closes). Ram at V_NE 87 kt (`flight_limits.json`) adds
  1,227 Pa in forward flight.
- **Statics.** Isolated body: the ring of eight flaps, each on its own tangential hinge pin, loaded
  by the net inner pressure (outer faces at ambient) and reacted at the hinge and the cam follower
  pin. Determinate per flap (hinge force components + pin force). Hinge moment
  M = Σ Δp · 2πr · s · ds, s along the face from the hinge station.
- **Transfer to the servo.** Virtual work through the spiral cam (pin radius linear in ring angle,
  the SCAD's `TAB_X`/`TAB_Z`, 3.185/7.163 mm): T_ring = M · |dφ/dθ| (0.63 at closed), then
  F_ear = T_ring / 39.0 mm. Frictionless; friction is a bench quantity.
- **Servo capability.** KST CM07 sheet (2026-05): stall 1.80 / 2.10 / 2.40 kgf·cm at 6.0 / 7.4 /
  8.4 V; continuous zone ends ≈ 0.45 kgf·cm (read off the 7.4 V chart); travel ±60°. (Sheet:
  `open-servo-core-secure/hardware/CM07_Technical_Specifcation.pdf`; not yet in `REFERENCES.md`,
  plan 2026-11-16-001 U2.) At the ear: by virtual work through the whole chain,
  F_ear / T = |dθ_servo/dψ_ring| / r_ear (§4). Revision 1 used the generator's 50.4 N per N·m,
  which multiplies each joint's worst cosine taken at different stroke points; the adopted drive
  actually gives 87–125 N per N·m.
- **Factor of safety.** 1.5 on the holding requirement, declared as engineering judgment (it
  equals the project's `fastener_default`, `current-specification/safety_factors.json`); no code
  sets one for this mechanism.

## 3. Results

Revision 2 (same day): the exit targets are now set on the flow surface (owner direction
2026-11-21, Finding 2). The numbers below are for that geometry at **today's hinge station**
(Z 8.43 in / 214.1 mm); revision 1's numbers (closed at 16.96°, 67.7 % exit) are in the changelog.
The owner has since directed the hinge **forward** to the canonical petal root (Z 6.90 in /
175.3 mm) with petals to the canonical tip: that change is assessed in
`docs/THEME_N_DECISION_BRIEFS.md` brief F (closed gas load × 1.28 at the ear) and is not yet built.

**Closed (cruise schedule, flow exit 75.0 % of the bore), full throttle:**

| Fan model | Flight | Exit q_e | Radial gas force, all flaps | Hinge moment, all flaps | Gas load at the ring ear |
|---|---|---|---|---|---|
| constant Δp | static | 7,225 Pa | 4.37 lbf (19.4 N) | 2.16 lbf·in (0.244 N·m) | 0.88 lbf (3.9 N) |
| constant Δp | V_NE | 8,452 Pa | 5.11 lbf (22.7 N) | 2.53 lbf·in (0.285 N·m) | 1.03 lbf (4.6 N) |
| constant power | static | 10,599 Pa | 6.41 lbf (28.5 N) | 3.17 lbf·in (0.358 N·m) | 1.29 lbf (5.8 N) |
| constant power | V_NE | 11,826 Pa | 7.15 lbf (31.8 N) | 3.53 lbf·in (0.399 N·m) | 1.44 lbf (6.4 N) |
| **constant thrust** | **V_NE** | **14,065 Pa** | **8.50 lbf (37.8 N)** | **4.20 lbf·in (0.475 N·m)** | **1.72 lbf (7.6 N)** |

The gas pushes the flaps **open** (the fail-safe direction) at every angle; the load falls to zero
as the nozzle opens.

### Finding 1 — today's drive cannot hold the nozzle closed continuously

| | At the ring ear |
|---|---|
| Required continuous hold, design (spring 2.0 + gas 7.6 N) | **2.17 lbf (9.6 N)**; × 1.5 = 3.25 lbf (14.5 N) |
| Required, nominal (spring 2.0 + gas 6.4 N) | 1.89 lbf (8.4 N) |
| CM07 **continuous** through today's drive at closed (125 N per N·m) | **1.24 lbf (5.5 N)**: × 0.38 of the design need |
| CM07 stall at 6.0 V through today's drive at closed | 4.97 lbf (22.1 N): × 1.53 over the need with its 1.5 |

Today's drive **moves** the nozzle at every point of the stroke on 6.0 V stall torque with the
1.5 factor and 45 % to spare (× 1.45 at the worst point), so closing needs no more than the 6.0 V
rail. It cannot **hold** closed continuously (× 0.38). The assumed 0.38 lbf (1.7 N) flap
allowance was 3–4 × too low, and the 50 %-of-stall holding assumption was 2.4 × the sheet's
continuous rating. Setting the exit on the flow surface cut the closed design gas load from 10.8
to 7.6 N; §4 shows that re-phasing the linkage closes the holding gap.

### Finding 2 — exit targets, now met on the flow surface

Revision 1 found the 75 % / 105 % targets applied to the flap **hinge line**, so the flow (which
sees the inner face, 2.5–3.3 mm further in) got 67.7 % closed and 97.1 % open. The SCAD now
solves the angle for the inner-face trailing edge,
r_exit = R_HINGE − L sin φ − t cos φ (L 36 mm, t 2.5 mm), and asserts it. Measured from the
rendered flaps: **closed 0.945 in (24.01 mm) = 75.0 %**; **open 1.316 in (33.43 mm) = 104.5 %**
(target 105 %; the 0.17 mm shortfall is the slice station 0.7 mm ahead of the tip and facet
error). The open nozzle now diverges (φ −2.54°), so a 0.5 mm (0.020 in) lift was added under the
lever-tab tip (`TAB_TIP_LIFT`) to keep it off the ring face.

Two root-region findings at today's hinge, recorded and **not** changed (brief F moves the hinge):

- **Clevis lobes inside the bore, open.** The flap hinge lobes stand to r 31.18 mm (0.8 mm,
  0.03 in, inside the 32.0 mm bore) over 48° of circumference at z 15.5 mm, 16° at z 17 mm, none
  by z 20 mm. A local step at the hinge, upstream of the exit; it does not set the exit area. Its
  loss is a CFD question (§5).
- **Lever tab through the housing hinge boss.** The rendered flap overlaps the housing's central
  hinge boss by about 1,600–1,800 mm³ (0.10–0.11 in³) at every angle, unchanged by this revision
  (it predates it). This is a modelling interference to resolve before print (WBS NAC-64-NOZ-EXIT).

### Finding 3 — centre of pressure; balancing rejected

The centre of pressure sits 0.49 in (12.6 mm) along the 1.39 in (35.4 mm) wetted face at every
angle and fan model. Moving the hinge about 12 mm aft would balance the flaps (revision 1), but
the owner has directed the hinge to the canonical petal root, which is the other way (forward;
brief F), so **the gas hinge moment is taken as given** and any relief has to come from the drive: the linkage
mechanical advantage (§4) or the spring. A latch that holds the nozzle closed is not
permitted: it contradicts the fail-open requirement (owner, 2026-11-21).

### Structure (one flap, design load)

Gas resultant 1.06 lbf (4.7 N) per flap; it is reacted by the hinge pin and the cam follower pin
at a 0.31 in (7.8 mm) tab, **1.70 lbf (7.6 N) at each follower pin**. Root bending in a 1.02 ×
0.098 in (26 × 2.5 mm) section: 318 psi (2.2 MPa) against the 12,180 psi (84 MPa) DuraForm PA CF
tensile strength (`allowables.json`, REF-MAT-011); not governing. **Governing and unverified:**
pin bearing in PA CF and the cam-slot wear under the 7.6 N pin load (`allowables.json` bearing
strength "requires_verification").

## 4. Linkage mechanical advantage (owner direction 2026-11-21)

**Method.** `tools/nozzle64_linkage_ma.py` keeps the ring side as adopted (ring ear ball, bellcrank
pivot, output arm and rod, from the generated `nozzle_servo_linkage_64_params.scad`) and frees the
servo side: horn length, horn angle at closed, bellcrank input-arm length and its phase on the
bellcrank. Advantage is by virtual work, rigid and frictionless. The requirement along the stroke
is spring 2.0 N + the design gas load, × 1.5. Every candidate passes an envelope screen: horn tip
r 38.0–44.0 mm (bore-wall floor to today's maximum), input-arm tip r ≤ 43.1 mm, servo sweep
≤ 115° of the CM07's 120°, and ≥ 10° from dead centre. The screen is not a fit check.

**Why a toggle is allowed here.** KTD3's ring cup is open: the rod only pushes the ball toward
closed (plan 2026-09-28-001 KTD3). A dead or seized servo releases the ball wherever the linkage
sits, and the spring opens the nozzle, so a near-toggle at closed does not cost fail-open. L1 is
**not a latch**: it stays 11° short of dead centre, so it never goes over-centre, and it can only
push. Nothing in the drive holds the ring against the spring once the servo stops pushing. The
energy bound still holds: with an ideal matched profile, continuous duty over the **whole** stroke
would need 151° of servo travel at the 2.0 N spring (120° at a 1.0 N spring), more than the CM07
has. A progressive linkage therefore buys continuous duty at the two ends, where the nozzle
dwells (closed in cruise, open in hover), and leaves mid-stroke on short-time torque.

| | Adopted drive | **L1** (recommended) | Best of search |
|---|---|---|---|
| Horn | 4.0 mm | 4.0 mm (unchanged) | 3.5 mm |
| Bellcrank input arm | 4.49 mm | 5.0 mm, phase +35° on the bellcrank | 4.49 mm, +35° |
| Horn angle at closed / link | −42° / 35.5 mm | −82° / 39.1 mm | −82° / 38.7 mm |
| Servo sweep (CM07 120°) | 90° | 109° | 112° |
| Advantage closed / minimum / open (N per N·m) | 125 / 87 / 121 | **641** / 57 / 57 | 654 / 61 / 61 |
| Continuous margin at closed (over × 1.5) | × 0.38 ✗ | **× 1.96** ✓ | × 2.00 |
| Continuous margin at open, hover (over × 1.5) | × 4.10 | **× 1.94** ✓ | × 2.06 |
| Continuous holds from closed to | — | ring 0.99° = 17° of servo | ring 1.24° = 21° |
| 6.0 V stall margin, worst point (over × 1.5) | × 1.45 | **× 2.02** | × 2.06 |
| Continuous margin, worst (mid-stroke) | × 0.36 | × 0.50 | × 0.52 |
| Dead-centre margin | 41° | 11° | 11° |
| Servo torque / link force at closed, design | 76.8 mN·m / 26.7 N | **15.0 mN·m / 19.5 N** | 14.7 mN·m / 22.0 N |
| Horn tip radius | 42.6–43.9 mm | 40.5–43.9 mm | 40.4–43.4 mm |

L1 keeps today's horn and servo position. It changes only the horn indexing, the link length and
the bellcrank's input arm. It holds the cruise-closed nozzle at full throttle on the CM07's
continuous rating with × 1.96 over the 1.5 factor. The hold covers a 17° servo window around the
closed command, so servo trim error does not lose it. Mid-stroke (ring 1–20°, the transition)
stays on short-time torque at × 2.02 over stall-with-factor; the firmware shall limit the dwell
there (the sheet's short-time limit, bench U6). These results are for today's hinge station.

**Not yet checked (before adoption):**

- the shroud crest (`dorsal_shroud_resize_64.py --eval-only`);
- the generator's joint-clearance and transmission checks with the new phasing;
- the bellcrank and link clearances against the pod in OpenSCAD;
- pin bearing at the 19.5 N link force.

The generator's force chain (worst-cosine product) shall be replaced by this virtual-work measure
so the tools agree.

## 5. Options for D and E

| | **L1 linkage** (recommended) | S1 keep drive, reduce loads | S2 bigger servo |
|---|---|---|---|
| Hinge | today's station (brief F moves it) | same | same |
| Closed hold, continuous | × 1.96 ✓ | fails (× 0.38) | needs a published continuous rating ≥ 14.5 N at the ear |
| Open hold (hover), continuous | × 1.94 ✓ | ✓ | ✓ |
| Closing on 6.0 V stall | × 2.02 ✓ | × 1.45 ✓ | per servo |
| Transition (mid-stroke) | short-time; firmware dwell limit | short-time | ok if rated |
| Fail-open | kept (open cup) | kept | kept |
| Added parts | none (re-indexed horn, longer link, new bellcrank) | throttle limit on closure (firmware) | larger pocket |
| Rail (D-SV-2) | **6.0 V** | 6.0 V | per servo |

**Rejected — S3, a closed-position latch (owner, 2026-11-21):** no latch may hold the nozzle
closed, because it would contradict the fail-open requirement. A latch that holds closed can fail
(or seize) holding closed, whatever its power logic.

**Recommendation: L1 on the 6.0 V rail (brief D, option D1).** Keep the 2.0 N spring until the U8
friction measurement re-sizes it, and add a firmware dwell limit at intermediate nozzle
positions. L1 meets both dwell positions on the continuous rating with no added parts and keeps
fail-open. Its geometry checks (above) come before adoption. If L1 fails the shroud or clearance
checks, the next candidate from the same search (§4, e.g. the 3.5 mm horn) is tried first, then S2;
S1's throttle limit is the last resort.

**Bench measurements that close the largest unknowns (plan U8):** a static-pressure tap upstream
of the closed nozzle at full throttle (selects the fan model: 3.9–7.6 N spread), the
ring-and-flap friction (sets the spring), and the CM07 holding current and case temperature.

## 6. Not checked here

Fan surge or stall with the nozzle closed at full throttle (no fan curve published); thermal
effects on PA CF at the nozzle (cold exhaust, electric fan); flap flutter; the open-position
seal-flap step (U8). The pressure loss of the clevis-lobe step at the open hinge is not computed; an axisymmetric CFD (`openfoam-cfd` skill, `tools/od17_junction_cfd/` pattern) would size it.

## 7. Flap thickness sizing (2026-12-12, F1 geometry)

**Superseded by section 8 (2026-12-13):** the stiffness limit is 0.0067 in (0.17 mm) from the repo, the load is the refined CFD, and the adopted flap is 0.115 in (2.92 mm). Kept as the record.

Source of load: `tools/nozzle64_flap_loads.py` re-run on the F1 render (46.4 mm wetted face). This study is one-dimensional and analytical; **no OpenFOAM case exists for the nozzle** (section 6). Governing gas case: constant thrust, V_NE, closed (12.94 deg): per flap hinge moment 1.03 lbf.in (116 N.mm), resultant 1.70 lbf (7.57 N) at s_cp 0.60 in (15.3 mm). Cantilever from the hinge, width 1.02 in (26 mm), FoS 1.5 (engineering judgment = `fastener_default`), PA CF typical 12,180 psi (84 MPa) / 1,015 ksi (7,000 MPa) XY, Z factors 0.44 / 0.35 (`docs/SLS_MIN_WALL_THICKNESS.md`; typical, not design allowables).

| t, in (mm) | Gas stress, psi | MS, XY / any orient. | Tip deflection, in (mm), XY / any orient. |
|---|---|---|---|
| 0.059 (1.50) | 1,725 | +3.71 / +1.07 | 0.028 (0.72) / 0.081 (2.05) |
| 0.079 (2.00) | 970 | +7.37 / +2.68 | 0.012 (0.30) / 0.034 (0.86) |
| 0.098 (2.50, today) | 621 | +12.1 / +4.76 | 0.006 (0.16) / 0.017 (0.44) |
| 0.110 (2.79) | 499 | +15.3 / +6.17 | 0.004 (0.11) / 0.013 (0.32) |

- **Gas strength does not govern** above the 0.059 in process floor.
- **Stiffness governs the gas case.** The limit is ASSUMED pending an owner number: tip deflection 0.010 in (0.25 mm) or less, about 1 % of the closed exit radius, so the exit area and the master/seal overlap do not wander with throttle. That needs about 0.083 in (2.1 mm) printed XY on the drawing, or about 0.110 in (2.8 mm) in any orientation.
- **Handling governs everything if it applies.** The wall rule's 10 lbf (44.5 N) thumb press (ASSUMED) at the flap tip gives 2,065 N.mm: at 0.098 in, 11,000 psi (76 MPa), MS -0.26 against 84 MPa / 1.5. Surviving it needs 0.115 in (2.9 mm) XY, or 0.173 in (4.4 mm) in any orientation. The alternative is to keep the flap thin and protect it (nozzle plug / transport cover, no-handle marking).
- Not checked: fan blade-pass fatigue, creep under sustained closed cruise, follower-pin bearing (section 3, still governing and unverified).
- Also found: this run reports the closed hold need at 16.9 N at the ear against the CM07's 8.9 N stall, because the tool still carries the pre-L1 drive ratio; recheck against the adopted L1 linkage (section 4) before quoting.

## 8. Flap sizing with CFD loads, fatigue and wear (2026-12-13; supersedes the section 7 assumptions)

**CFD.** Axisymmetric 5 deg wedge, simpleFoam k-omega SST, OpenFOAM v1912 (`tools/nozzle64_cfd/`: `mkcase.py`, `run.sh`, `post.py`, `beam.py`). Geometry: the F1 flap inner face measured by `nozzle64_flap_loads.flap_profile()`. Inlet mass flow set to the 1-D design case (constant thrust, V_NE, closed, q_e 16,168 Pa).
- Coarse mesh (16,480 cells): **not grid-converged**. It showed lip suction and a hinge pressure below the 1-D value (an implied discharge coefficient above 1, which is unphysical). Rejected.
- Refined mesh (65,920 cells, 6,000 iterations, steady from iteration 3,500): a smooth profile about 0.65 psi (4.5 kPa) above the 1-D model along the whole face; hinge 2.38 psi (16.4 kPa) against 1.74 psi (12.0 kPa). This is consistent with a contracting jet (discharge coefficient about 0.86).
  - Per flap: resultant 2.59 lbf (11.5 N) against 1.69 lbf (7.53 N); hinge moment 1.67 lbf.in (189 N.mm) against 1.02 (115).
  - Tip deflection is 1.74 times the 1-D value (distributed load, clamped at the hinge).
- Limits: a third mesh is needed for a formal grid-convergence index; axisymmetric (the 8 flaps, seal steps and hinge lobes are smoothed); steady RANS; exit Mach about 0.47 treated as incompressible. The fixed mass flow is the const-thrust upper bound, so a real fan delivers less flow at this back-pressure.

**Stiffness limit (from the repo, not assumed).** Tip deflection 0.0067 in (0.17 mm) or less: the exit-radius error that section 3 Finding 2 accepted as negligible.

**Thickness by material** (`tools/nozzle64_flap_sizing.py --cfd-ratio 1.74`; plain plate, 8 flaps per nozzle, FoS 1.5):

| Material | Printed flat (XY) | Any orientation | Mass, 8 flaps (XY) | Peak stress (XY) | f1 (XY) | HDT, 1.82 MPa |
|---|---|---|---|---|---|---|
| **PA12-CF (DuraForm PA CF)** | **0.115 in (2.92 mm)** | 0.163 in (4.13 mm) | **1.10 oz (31.2 g)** | 800 psi (5.5 MPa) | 549 Hz | 351 F (177 C) |
| PA12-HST (DuraForm HST) | 0.124 in (3.16 mm) | 0.177 in (4.48 mm) | 1.29 oz (36.6 g) | 680 psi (4.7 MPa) | 506 Hz | 354 F (179 C) |
| PEEK HP3 (UNVERIFIED data) | 0.135 in (3.44 mm) | 0.192 in (4.88 mm) | 1.54 oz (43.6 g) | 570 psi (3.9 MPa) | 464 Hz | 329 F (165 C) |
| PA12-AF (ProX AF+) | 0.142 in (3.60 mm) | 0.201 in (5.11 mm) | 1.61 oz (45.5 g) | 520 psi (3.6 MPa) | 454 Hz | 345 F (174 C) |
| PA12-GF (ProX GF) | 0.142 in (3.60 mm) | 0.201 in (5.10 mm) | 1.63 oz (46.1 g) | 520 psi (3.6 MPa) | 451 Hz | 264 F (129 C) |
| PA12 (PA12 Black) | 0.192 in (4.87 mm) | 0.272 in (6.91 mm) | 1.66 oz (47.0 g) | 290 psi (2.0 MPa) | 447 Hz | 183 F (84 C) |
| PA11 (PA11 Black) | 0.192 in (4.87 mm) | 0.272 in (6.91 mm) | 1.71 oz (48.4 g) | 290 psi (2.0 MPa) | 441 Hz | 136 F (58 C) |

Sources: REF-MAT-015/016/017, 3DS-30101D via `docs/SLS_MATERIAL_SELECTION_3DSYSTEMS.md`; PEEK HP3 from search summaries only (`reports/SLS flap material data.md`). Z factors 0.35 / 0.44 (CF proxy) applied to every material for "any orientation".
- **PA12-CF printed flat stays the lightest and stiffest.** The 0.098 in (2.5 mm) flap (as drawn before 2026-12-13) is 15 % short of the stiffness limit under the CFD load; 0.115 in (2.92 mm) adds about 0.15 oz (4.4 g) per nozzle. **Adopted 2026-12-13** (owner; WBS NAC-64-NOZ-FLAP-T).
- PEEK buys nothing here: lower stiffness per weight than PA12-CF, and no verified data.
- PA11 and PA12 are excluded by stiffness and by HDT (136 F (58 C) / 183 F (84 C) under load).

**Fatigue.**
- Strength: peak 800 psi (5.5 MPa) against content-checked PA12 data: 4,020 psi (27.7 MPa) peak at 1e6 cycles smooth, 2,770 psi (19.1 MPa) V-notched (MJF PA12, R about 0.05, 5 Hz; Avanzini, Battini, Pandini, Int. J. Fatigue, Univ. Brescia IRIS 11379/556537), and at least 2,610 psi (18 MPa) amplitude at 1e6 cycles for SLS PA12 at R = -1 (cited there). Margin is about 3.5x on the notched value. **No CF-PA12 S-N data exist in any source reached**, so the carbon grade needs a coupon.
- Blade pass: 12 blades at up to about 55,000 rpm (KV 2300 x 24 V, ESTIMATE) gives about 11 kHz, 20x the flap's first mode, so the response is attenuated by about 1/400. Not governing.
- **1/rev resonance:** f1 549 Hz is crossed by the shaft rate at about 33,000 rpm (roughly 35 % thrust), below hover. Do not set ground idle within about +/-15 % of that speed. A tap test of a printed flap confirms f1.
- Throttle cycles (R about 0) at 5.5 MPa: well inside the data above.

**Hinge and cam-pin wear.**
- Design cam-pin force: (189 - 15.5 spring) N.mm / 7.84 mm lever = about 5.0 lbf (22 N) on the 0.079 in (2.0 mm) steel pin in the 0.094 in (2.4 mm) printed slot; about 2.7 lbf (12 N) at the hinge pin (0.12 in (3 mm), 0.47 in (12 mm) of knuckle, about 45 psi (0.3 MPa)).
- Wear rate (content-checked, Nar, Majewski, Lewis, Wear 522 (2023) 204873): neat SLS PA12 against a stainless ball, dry, 0.35 m/s: 4.78e-4 mm3/N.m (10 N) and 3.20e-4 (30 N); friction 0.305 / 0.261. Graphite or MoS2 fill cut wear 42-78 %. CF-PA12: 15-40 % better than neat PA12 (Gadelmoula and Aldahash, Polymers 2023, 15(15):3187; relative only).
- Estimate, using the neat-PA12 bound: 1.6e-4 mm3 per stroke spread over about 0.094 in2 (61 mm2)
  of slot face; **about 0.010 in (0.26 mm) of wear in 100,000 strokes (stroke count ASSUMED)**.
  That exceeds the 0.008 in (0.2 mm) per-side slot clearance. Recommended: a steel or bronze slot
  insert in the unison ring, or an MoS2-filled ring, plus a stroke-count requirement from the
  flight software. **Decided 2026-12-13:** Brief N option N1, a 1/16 in C51000 screwed wear plate
  (build guide step 2B-1). Hinge wear is not governing.

**Also found.** The CFD moment is 1.65 times the 1-D value, which raises the servo closed-hold requirement in Finding 1 by the same factor. `tools/nozzle64_flap_loads.py` still carries F0 constants (R_HINGE 34.5, FLAP_L 36, PIN_O 38.0) and reports the F1 closed exit at 69.5 % of bore against the 75 % target; re-check both before the next drive sizing.

## 9. F1 re-check: flap-loads tool on the as-built geometry, servo hold through F1-B (2026-12-14)

**Why.** Section 8 found `tools/nozzle64_flap_loads.py` still carrying F0 constants (flap 36 mm, cam
band to 38.0 mm, flap 0.098 in). It rendered the F1 flaps (46.6 mm, 0.115 in) at F0 angles, so it read
the closed exit as 69.5 % of the bore and computed the servo need through the retired generator force
chain (50.4 N per N·m). The tool now reads every iris constant from the SCAD (OpenSCAD echo, F1) and
the ear advantage from the adopted F1-B drive by virtual work (`tools/nozzle64_f1_drive.py`).
Output: `docs/figures/nozzle64_flap_loads_f1.json` / `.png`; the F0 record
`nozzle64_flap_loads.json` is kept because `tools/nozzle64_hinge_root_brief.py` calibrates against it.

**Exit area: confirmed.** Closed (φ 9.41°): flow exit 0.946 in (24.03 mm) = **75.1 %** of the bore.
Open (φ −2.48°): 1.315 in (33.39 mm) = 104.3 % (the 0.21 mm shortfall is the slice 0.7 mm short of the
tip, as in Finding 2). The 69.5 % reading was the F0-constants error, not the geometry.

**Gas load (1-D, F1, closed, full throttle).** Constant thrust at V_NE (design): 10.57 lbf (47.0 N)
radial on all flaps, hinge moment 6.74 lbf·in (0.762 N·m), **2.14 lbf (9.5 N) at the ring ear**; centre
of pressure 0.64 in (16.2 mm) along the 1.81 in (46.1 mm) wetted face. The F1-B tool's calibrated load
(9.80 N) agrees within 3 %.

**Servo hold through F1-B** (advantage 578 N per N·m at closed, 57 minimum; CM07 continuous
0.45 kgf·cm, stall 1.80 kgf·cm at 6.0 V; spring 2.0 N; factor 1.5):

| Gas load basis | Hold need at the ear | × 1.5 | CM07 continuous via F1-B | Continuous margin, closed | 6 V stall, worst point |
| --- | --- | --- | --- | --- | --- |
| 1-D | 2.59 lbf (11.5 N) | 3.88 lbf (17.3 N) | 5.74 lbf (25.5 N) | **× 1.48** (holds to ring 0.74°) | × 1.90 |
| 1-D × 1.65 (section 8 CFD ratio) | 3.98 lbf (17.7 N) | 5.96 lbf (26.5 N) | 5.74 lbf (25.5 N) | **× 0.96** (short by 4 %) | × 1.28 |

The CFD ratio is applied only to the opening (closed-side) load, because it was measured on the
converging case. **Caution on that ratio:** the section 8 CFD profile was produced by the same
mis-set tool, so it modelled the F1 flaps at the F0 angle (exit 69.5 %, q_e 16,168 Pa), not the
as-built 75 % exit. The grid-convergence study below re-runs the CFD on the corrected profile.

**Fail-open at the open stop (1-D).** Near the open end the diverging flaps see suction toward
closed: 0.40 lbf (1.79 N) at the ear against the 0.45 lbf (2.0 N) spring, a net **0.05 lbf (0.21 N)**
toward open before friction. Fail-open there rests on the unmeasured ring-and-flap friction (bench U8)
and on the 1-D suction estimate; it is flagged for the U8 spring re-size (WBS NAC-64-SERVO-HOLD).

**Grid convergence.** Done in section 10: on the corrected profile the CFD ratio is 1.51, and
the CFD-corrected hold becomes × 1.04.

## 10. Flap CFD grid-convergence study on the as-built F1 profile (2026-12-14)

**Case.** Same axisymmetric 5° wedge, simpleFoam k-ω SST, as section 8 (`tools/nozzle64_cfd/`),
on the **corrected** F1 closed profile (flow exit 24.03 mm, 75.1 %), at the 1-D design exit dynamic
pressure for that exit (constant thrust, V_NE, 14,042 Pa). Three meshes refined by about √2 in both
directions (`mkcase.py` REFINE 2, 2.828, 4). Each was run until its flap moment changed by under
0.01 % over the last 250–500 iterations. The fine mesh was started from the medium solution
(`mapFields`), which changes only the starting guess. Result file:
`docs/figures/nozzle64_cfd_gci.json` (`tools/nozzle64_cfd/gci.py`).

| Mesh | Cells | Per-flap hinge moment | Per-flap resultant | Centre of pressure | CFD / 1-D moment |
| --- | --- | --- | --- | --- | --- |
| Coarse (REFINE 2) | 65,920 | 1.262 lbf·in (142.59 N·mm) | 1.866 lbf (8.30 N) | 0.676 in (17.18 mm) | 1.512 |
| Medium (REFINE 2.828) | 131,419 | 1.257 lbf·in (141.97 N·mm) | 1.860 lbf (8.27 N) | 0.676 in (17.16 mm) | 1.505 |
| **Fine (REFINE 4)** | 263,680 | **1.257 lbf·in (142.07 N·mm)** | 1.861 lbf (8.28 N) | 0.676 in (17.17 mm) | **1.506** |

The 1-D moment on the same faces is 0.835 lbf·in (94.3 N·mm) per flap.

**Convergence.** The changes alternate in sign (coarse to medium −0.61 N·mm, medium to fine
+0.09 N·mm): the convergence is **oscillatory**. For that case the Richardson apparent order
(5.4) and the formal GCI (0.015 %) are not reliable and are not used. The discretization band taken
here is the spread of the three solutions, **0.43 %**. The hinge moment is grid-independent to
within that band. The Roache GCI form is used as the method (Roache, J. Fluids Eng. 116 (1994)
405–413), **UNVERIFIED**: not fetched, because the publisher was unreachable from the session.

**What changes.**

- **CFD/1-D ratio: 1.51, not 1.65.** The section 8 ratio came from the profile at the F0 angle
  (69.5 % exit). `tools/nozzle64_flap_loads.py` now defaults to 1.51.
- **Servo hold through F1-B, CFD-corrected:** need 3.68 lbf (16.4 N) at the ear, × 1.5 = 5.51 lbf
  (24.5 N), against the CM07's 5.74 lbf (25.5 N) continuous through F1-B. That is **× 1.04 — it passes,
  by 4 %**, and holds continuously only to ring 0.25° from closed. The 6 V stall margin at the worst
  point is × 1.38. Friction (bench U8) is not included and would take the 4 %.
- **Flap sizing (section 8) is conservative.** The per-flap moment on the true geometry is
  142 N·mm against the 189 N·mm used to size the 0.115 in flap (−25 %). The adopted flap is kept;
  it was sized on the heavier load.
- **Cam-pin force (ESTIMATE, section 8 method):** (142.1 − 15.5) N·mm ÷ 7.59 mm F1 lever (TAB_X / TAB_Z
  2.70 / 7.09 mm) ≈ 3.75 lbf (16.7 N) per pin, against the 5.0 lbf (22 N) Brief N and the bench wear
  test plan use. The test load stays conservative.

**Limits.** Unchanged from section 8: axisymmetric (eight discrete flaps, seal steps and hinge
lobes smoothed), steady RANS, exit Mach about 0.47 treated as incompressible, fixed mass flow at the
constant-thrust bound.

## Changelog

- 2026-11-21 — first issue (Claude Opus 5.5). Closed at 16.96°: flow exit 67.7 %, open 97.1 %;
  closed design gas load 10.8 N at the ear; recommended a 10 mm aft (balanced) hinge.
- 2026-11-21 — revision 2 (Claude Opus 5.5): exit targets set on the flow surface (closed 12.94°,
  open −2.54°; measured 75.0 % / 104.5 %); design gas load 7.6 N; balanced hinge withdrawn per
  owner direction (misread here as "the hinge stays"; corrected in revision 5); open-exit read at the trailing edge;
  clevis-lobe and tab/boss findings recorded; recommendation held for the linkage study.
- 2026-11-21 — revision 3 (Claude Opus 5.5): linkage study (§4, `tools/nozzle64_linkage_ma.py`).
  Servo capability re-based on virtual work (the adopted drive gives 87–125 N per N·m, not the
  generator's worst-cosine 50.4); Finding 1 and the options re-stated; L1 near-toggle phasing
  recommended.
- 2026-11-21 — revision 4 (Claude Opus 5.5): S3 (closed-position latch) rejected by the owner as
  contrary to fail-open; removed from the options; fallback order re-stated; L1 stated not to be a
  latch (11° short of dead centre, push-only).
- 2026-11-21 — revision 5 (Claude Opus 5.5): corrects the reading of the owner's hinge direction.
  The owner wants the hinge moved forward to the canonical petal root with petals to the canonical
  tip (brief F), not held at today's station; this study's numbers stay valid for today's station.
- 2026-12-14 — section 9 (Claude Opus 5.5): flap-loads tool re-based on the F1 SCAD and the F1-B
  drive; closed exit 75.1 % confirmed; continuous hold × 1.48 (1-D) / × 0.96 (CFD × 1.65); fail-open
  net 0.21 N at the open stop; the section 8 CFD profile found to be at the F0 angle.
- 2026-12-14 — section 10 (Claude Opus 5.5): three-mesh CFD study on the corrected F1 profile;
  ratio 1.51 (oscillatory convergence, 0.43 % spread); CFD-corrected hold × 1.04; section 8 flap
  sizing shown conservative.
