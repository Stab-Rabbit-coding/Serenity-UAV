# Serenity UAV — Flight Envelope Document

**Author:** Steve Griffing, PE(CSE), CISSP-ISSEP, CPP
**License:** CC BY-SA 4.0 — creativecommons.org/licenses/by-sa/4.0 (SPDX-License-Identifier: CC-BY-SA-4.0)
**Revision:** Rev U.6 (2026-12-27) — masses recomputed after the owner's cuts (EMI hardening off the PCBs, stern stack, mesh battery tray) and the nacelle pocket fixes (owner 2026-12-27, "apply all three": eight OD-17 feed ring lugs, the 0.060 in disconnect-pocket cover with its screws and inserts, the passage keep-out; +0.94 oz (26.6 g), with the tilt pivot following the nacelle CG to 4.10 in (104.25 mm)); derived sections below still carry the Rev U.4 values. The tandem factor is now the CFD value, 0.66, was 0.9 assumed (`docs/NACELLE_TANDEM_THRUST_CFD.md`). With 0.66 the aircraft cannot hover at sea level on any ledger configuration (T/W 0.91 to 0.94, below the 1.2 floor). Rev U.5 (2026-12-27) — the ledger prices printed parts at the FDM PA12-CF density, 1.08 g/cc (REF-MAT-019; was SLS 1.11; owner density fix 2026-12-26) and the tilt pivot moved onto the nacelle CG (4.12 in, owner 2026-12-27): the design-input table above is recomputed from `tools/flight_envelope_endurance.py`; the derived sections below still carry the Rev U.4 values (about 1 % heavier, so conservative) until their full refresh; by Claude (Claude Opus 5.5, Anthropic) under the direction of Stab-Rabbit-coding. Rev U.4 (2026-12-26) — every mass-dependent value recomputed from `tools/flight_envelope_endurance.py` on the current ledger (two cells + payload 15.84 lbm (7,187 g), was 16.11 lbm (7,306 g)); by Claude (Claude Opus 5.6, Anthropic) under the direction of Stab-Rabbit-coding. Rev U.3 (2026-12-15) — the ledger now carries the tail EDF, its speed controller and the RCS hardware (+11.75 oz (333.1 g); owner direction 2026-12-15, ahead of TEDF-14) and `flight_limits.json` reads the 70 A ESC of OD-3; every mass-dependent value below recomputed from `tools/flight_envelope_endurance.py`; by Claude (Claude Opus 5.5, Anthropic) under the direction of Stab-Rabbit-coding. Rev U.2 (2026-12-15) — values refreshed from `tools/flight_envelope_endurance.py` and `tools/auw_ledger.py` at `edbaead` (MASS-01 keeper-wire change, −0.10 oz (−2.9 g)); every mass in pounds-mass and ounces and every thrust in pounds-force and ounces-force, with metric in parentheses only (owner request 2026-12-15); ESC rating corrected to OD-3; by Claude (Claude Opus 5.5, Anthropic) under the direction of Stab-Rabbit-coding. Rev U.1 (2026-12-14) — regenerated from `tools/flight_envelope_endurance.py`, which now reads the AUW from `current-specification/auw_ledger.json` (`hover_twin_2200`) and applies the owner's 0.9 tandem factor to thrust (`flight_limits.json` `fan.tandem_factor`; WBS NAC-64-TANDEM-FACTOR); by Claude (Claude Opus 5.5, Anthropic) under the direction of Stab-Rabbit-coding. Rev U (2026-11-07; carried forward from Rev T-SB2, 2026-11-02) — owner corrections: zero tilt datum is horizontal, tilt range −5° to +135°, EDF is the QX QF2822-2300KV (83.60 ozf / 2,370 gf at 24 V, 57.0 A) on 80 A ESCs; every thrust-dependent figure below was recomputed from `current-specification/flight_limits.json`. Rev T-SB (2026-10-26) — numbers recomputed for the split-battery aircraft by Claude (Claude Opus 5.5, Anthropic) under the direction of Stab-Rabbit-coding, per `AGENTS.md` §3. Rev S text by the author above; recompute tool `tools/flight_envelope_endurance.py`.

Resolves `TODO.md` Phase 0 pre-print documentation gate item "Flight Envelope
Document." All measurements are imperial-primary with metric in parentheses
per `AGENTS.md`. Airspeed in knots (kt) with m/s in parentheses.

**Baseline used (Rev T-SB):** the split main pack, two Tattu 6S 2200 95C cells
(cargo cradle + head), with the 8.0 oz (226.8 g) mission payload aboard. The
optional third cell is **unavailable on a payload mission**, because it occupies
the payload hooks (plan `docs/plans/2026-10-26-001-feat-split-battery-head-rail-plan.md`
R10). The three-cell case is given in §6 only as the maximum hover endurance with
no payload.

**Design inputs (traced to source, not re-derived here):**

| Quantity | Value | Source |
| --- | --- | --- |
| AUW, two cells + payload (governing) | 15.21 lbm (6,900 g); weight 15.21 lbf (67.7 N) | ledger `hover_twin_2200` 14.71 lbm + 8.0 oz payload (`README.md`) |
| AUW, two cells, no payload | 14.71 lbm (6,673 g); weight 14.71 lbf (65.4 N) | `current-specification/auw_ledger.json` `hover_twin_2200` |
| AUW, three cells, no payload | 15.24 lbm (6,913 g); weight 15.24 lbf (67.8 N) | `hover_twin_2200` + 8.47 oz (240 g) third cell (`docs/BATTERY_SPLIT_OPTIONS.md` §3); not a ledger configuration |
| Other ledger configurations | `hover_4000` 14.67 lbm (6,655 g), T/W 0.940; `cargo_2800_payload` 14.95 lbm (6,783 g), T/W 0.922; `heaviest_4000_payload` 15.17 lbm (6,882 g), T/W 0.909; V_min at 0° 102.9–104.6 kt in the tool output | `auw_ledger.json`; `tools/flight_envelope_endurance.py` |
| Nacelle count / layout | 2 (port + starboard), each 2× 64 mm QX QF2822-2300KV EDF in tandem, co-rotating | `tools/auw_ledger.py`; `docs/NACELLE_64MM_VERIFICATION.md` |
| Rated thrust per fan | 5.23 lbf = 83.60 ozf (2,370 gf, 23.2 N) at 57.0 A, 1,368 W, 24 V, 100 % throttle; 70 A Open-Secure-ESC | [REF-EDF-003] second sheet, QF2822-2300KV; ESC per OD-3 (2026-11-12), which superseded the 80 A of owner 2026-11-02 (`flight_limits.json` `fan.esc_a` = 70 since 2026-12-15) |
| Total nacelle thrust | 13.79 lbf (6,257 gf, 61.4 N) | 4 × 83.60 ozf × **0.66 tandem factor** (CFD, owner 2026-12-27: the ledger states what is generated; not yet confirmed on a thrust stand; `flight_limits.json` `fan.tandem_factor`, `tools/auw_ledger.py`) |
| T/W, two cells + payload | 0.907 (below the 1.2 floor; cannot hover at sea level) | computed (13.79 lbf / 15.21 lbf) |
| T/W, two cells, no payload | 0.938 | computed (13.79 lbf / 14.71 lbf) |
| Nacelle tilt range | −5° to +135°; **0° = horizontal (cruise)**, 90° = hover | owner 2026-11-02; `current-specification/flight_limits.json` |
| Wing area (both wings) | 0.2048 ft² = 29.49 in² (19,025 mm²) — planform unchanged | `airframe/openscad/wings/wings_s1223_revo.scad` |
| Airfoil | **S1223/t17.7 (root) / S1223/t26.7 (tip)** — S1223 camber line, thickness envelope scaled ×1.46 / ×2.20. **NOT an S1223.** | `wings_s1223_revo.scad`; `docs/WING_ATTACH_INTERFACE.md` §4A |
| CL_max | **UNKNOWN for the built section** — see the banner below; 2.0 (true-S1223) is used only so the numbers stay reproducible | Selig & Guglielmo, for the *unmodified* S1223 |
| Root/tip chord, semi-span | 5.08 in / 3.66 in (129 mm / 93 mm), 3.37 in (85.7 mm) | `wings_s1223_revo.scad` |
| Battery | 6S, 22.2 V nominal; pair 4.4 Ah; third cell 1.6 Ah; RTL trigger 3.30 V/cell | `docs/POWER_DISTRIBUTION.md` §2; `docs/failsafe_thresholds.md` |
| Air density (ISA sea level) | ρ = 0.002377 slug/ft³ = 0.0765 lbm/ft³ (1.225 kg/m³) | Standard atmosphere |

> [!WARNING]
> **The aircraft cannot hover at the computed thrust: T/W 0.91 with payload, 0.94 without**
> (`docs/NACELLE_TANDEM_THRUST_CFD.md`). The table above carries the CFD tandem factor, 0.66. Every
> hover, tilt and endurance result in the sections below was derived at the retired 0.9 and is void
> until a thrust fix is chosen. Do not attempt flight.

---

> ## ⚠ EVERY AERODYNAMIC RESULT IN THIS DOCUMENT IS UNVERIFIED AS OF REV S1e
>
> **The wing section changed on 2026-08-29 and this document has not been
> re-derived against it.** The Rev S1e spar migration scales the thickness
> envelope ×1.46 at the root and ×2.20 at the tip to swallow a 0.803 in (Ø20.4 mm) spar, so
> the built sections are **S1223/t17.7** and **S1223/t26.7** — not S1223.
>
> The **camber line is preserved exactly** (8.67 % at 49.0 % chord), which is
> the reason to expect the change to be less severe than the thickness numbers
> alone suggest: thin-airfoil theory makes zero-lift angle and lift-curve slope
> depend on the camber line and not on thickness. But that theory is valid for
> *thin* sections, and at 26.71 % t/c the tip is far outside its range.
>
> **`CL_max ≈ 2.0` does not carry over.** `c_l,max` depends on the thickness
> distribution, the leading-edge radius (now 2.1× the baseline at the root and
> 4.8× at the tip), and the laminar separation bubble — all three changed. It
> can only come from measurement or computation at the actual Re, never from
> theory and never from a different section.
>
> Every V_min, stall-speed, and lift figure below therefore rests on an input
> that no longer describes the aircraft. They are retained unchanged so the
> derivations stay reproducible and so re-running them is a substitution rather
> than a rewrite. **Do not fly to these numbers.**
>
> Closing this needs XFOIL or a transition-sensitive RANS run at
> Re 1.3–1.8 × 10⁵ (the operating range — a fully-turbulent model will
> misrepresent the bubble), or a bench/tunnel result. Tracked in `TODO.md` §0.8.
>
> **2026-12-15:** 2-D RANS (UNVERIFIED, single mesh) gives root Cl 1.64 at 8°,
> stalled by 12°; the tip section separates at every angle run
> (`docs/WING_SECTION_RANS_2026-12-15.md`). Not yet substituted below.

## 1. V_min — Minimum Control Airspeed vs. Nacelle Tilt Angle

This is a tilt-rotor, not a fixed-wing aircraft: weight is supported by a
combination of wing lift and the vertical component of nacelle thrust. At
tilt angle θ (0° = horizontal/cruise, 90° = vertical/hover):

```text
T_vertical(θ) = T_total × sin(θ)
L_required(θ) = W − T_vertical(θ)          [wing lift needed, if any]
V_min(θ)      = sqrt( 2 × L_required(θ) / (ρ × S × CL_max) )   if L_required(θ) > 0
V_min(θ)      = 0  (thrust alone supports weight — no minimum airspeed)   otherwise
```

**Critical tilt angle** — above which nacelle thrust alone supports weight
with zero forward airspeed (θ_hover, solving sin(θ) = W/T):

- Two cells + payload: **θ_hover ≈ 57.4°**
- Two cells, no payload: θ_hover ≈ 54.7°

### V_min table

| Tilt θ | V_min, two cells + payload | V_min, two cells, no payload | Note |
| --- | --- | --- | --- |
| −5° (soft limit; mechanical stop −6°) | 112.3 kt (57.8 m/s) | 110.7 kt (56.9 m/s) | Above V_NE (87 kt) |
| 0° (cruise) | 106.9 kt (55.0 m/s) | 105.2 kt (54.1 m/s) | Wings alone carry the weight; **above V_NE** |
| 10° | 95.2 kt (49.0 m/s) | 93.3 kt (48.0 m/s) | **Above V_NE** |
| 20° | 82.4 kt (42.4 m/s) | 80.2 kt (41.2 m/s) | Just below V_NE |
| 30° | 68.1 kt (35.1 m/s) | 65.5 kt (33.7 m/s) | |
| 40° | 52.0 kt (26.8 m/s) | 48.4 kt (24.9 m/s) | |
| 57.4° / 54.7° (θ_hover) | 0 kt | 0 kt | Thrust alone equals weight |
| 60°–90° | 0 kt | 0 kt | Fully thrust-borne |
| 120° (backing thrust) | 0 kt (vertical T/W 1.03) | 0 kt (1.06) | |
| 130° | 0 kt (vertical T/W 0.91) | 0 kt (0.94) | **Thrust alone no longer supports weight** |
| 135° (`flight_limits.json` tilt max) | 0 kt (vertical T/W 0.84) | 0 kt (0.87) | Below 1.0: the aircraft sinks unless airspeed adds wing lift; hold only briefly |

**Important caveat on CL_max — strengthened at Rev S1e.** The 2.0 figure is
wind-tunnel data at Re ≈ 100,000 for the **unmodified** S1223. This airframe's
cruise Reynolds number at the wing root is ≈ 182,000 at 40 kt (ISA SL;
≈ 177,000 at 68 °F (20 °C)), and for a *true* S1223 the higher Re would make the
lower-Re figure conservative.
**That argument no longer applies**, because the built section is not an S1223
(see the banner at the top of this document). The Re comparison is still valid;
the section comparison is not, and the section change is the larger effect.
Treat CL_max as UNKNOWN rather than conservative. No wind-tunnel or CFD validation at the actual
operating Re has been performed for this specific planform; treat the table
above as a design estimate pending flight test, not a flight-tested limit.

**Design implication (Rev U.2):** at 0° tilt, V_min (105 kt) exceeds
the 87 kt Part 107 ceiling (§2), so wing-borne flight at 0° is not available
legally at any weight in this document; below about 20° tilt it is not
available at all. V_min also exceeds the 40 kt reference speed used for the wing's Reynolds-number
citation elsewhere in this repository — this airframe's tiny high-wing-loading
planform cannot sustain level flight at 40 kt on wing lift alone. This is
expected and consistent with the design intent: Serenity UAV is a
hover-centric VTOL platform (root `AGENTS.md` design mission profile) where
wings are a lift *assist* during transition, not the primary lift source.
Sustained forward flight below θ_hover ≈ 55° therefore requires either
airspeed at or above the table value for that angle, or a higher tilt angle.

---

## 2. V_max — Never-Exceed Speed vs. Structural Load Limit and EDF RPM Ceiling

Three independent candidate limits were evaluated; the **binding (lowest)
limit governs**.

### 2.1 Regulatory ceiling

[REF-FAA-002] 14 CFR §107.51(a): maximum groundspeed ≤ 87 kt (100 mph) for
all Part 107 small UAS operations, regardless of airframe performance. This
is a hard legal ceiling independent of the aircraft's actual capability.

### 2.2 EDF RPM ceiling

**No redline is defined for the 64 mm QF2822 fan.** `avionics/firmware/fc/src/governor_config.h`
defines software redlines only for the retired 50 mm fans and the 55 mm fan;
the 50 mm value is kept below as a reference point only, and a 64 mm redline
is an open item:

```text
EDF_RPM_MAX_50MM = 35,000 RPM   (software redline; ESC over-speed protection is the hardware backstop above this)
```

This bounds the propulsion system's operating point but does not, by
itself, convert to an airspeed without a validated thrust/drag model at
that RPM — no drag polar exists yet for this airframe (parasite drag
estimate is not in the repository). The RPM ceiling is therefore carried forward as a
**propulsion-system constraint**, not converted into a fabricated top-speed
number here. Actual achievable top speed is a Phase 9 WBS output ("Thrust
stand calibration," "T/W measured" pass criteria, `TODO.md` §3.0 Phase 9).

### 2.3 Wing spar structural margin (order-of-magnitude check)

Using the bonded carbon-fiber tube spar, OD 0.787 in × ID 0.642 in (20.0 mm × 16.3 mm;
`bom_revU` SPAR-CF-20X16), and the allowable-stress method of
`docs/structural_analysis.md` §3 (σ_u ≈ 217.6 ksi (1,500 N/mm²) conservative pultruded
CF estimate, FOS 4.0 design-team judgment value pending supplier test
certificates):

```text
Section modulus, tube:  Z = π(D_o⁴ − D_i⁴) / (32·D_o) = 0.0268 in³ (438.9 mm³)
Allowable moment:        M_allow = Z · σ_u / FOS = 1,457 lbf·in (164.6 N·m)
Moment arm (conservative, per-wing lift at mid-semi-span):  0.5 × 3.37 in = 1.687 in (42.85 mm)
Total wing lift capacity:  L_total = M_allow / (0.5 × arm) ≈ 1,727 lbf (7,682 N)
Solving V from L_total = 0.5·ρ·V²·S·CL (CL = 1.0, a maneuvering condition):
  V_struct ≈ 1,578 kt (812 m/s)
```

This is a rough-order-of-magnitude strength check only. It does not cover
deflection or flutter, the wing shell's share of the load, or a validated CF
modulus. **Conclusion: the spar is not the binding constraint**, by a wider
margin than the Rev S 0.47 in (12 mm) tube (811 kt) gave.

### 2.4 V_max determination

**Design never-exceed speed: V_NE = 87 kt (REF-FAA-002 §107.51(a)).** This
is the regulatory ceiling, not a validated aerodynamic or propulsive top
speed — the airframe's actual achievable maximum speed is expected to be
well below 87 kt given its small high-drag hover-centric planform, and will
be established empirically during Phase 9 performance tuning (thrust-stand
calibration + flight test) per the existing WBS, not asserted here without
flight data.

---

## 3. Altitude Operating Limits (AGL and MSL)

### 3.1 AGL — regulatory

[REF-FAA-002] §107.51(b): maximum altitude ≤ 400 ft AGL (unless within
400 ft of a structure). §107.51(c): minimum visibility 3 statute miles from
the control station. §107.51(d): minimum cloud clearance 500 ft below,
2,000 ft horizontal. These are hard Part 107 operational ceilings/floors
independent of airframe performance.

### 3.2 MSL — density-altitude margin on hover T/W

400 ft AGL itself changes air density negligibly (< 1.5%). The more
relevant question for a T/W-limited hover VTOL is **site (launch)
elevation**, since a higher-elevation operating site reduces air density
and therefore static EDF thrust for a given RPM/pitch (approximately
linear with density at fixed RPM for a static/low-speed ducted fan — a
standard first-order simplification, not a validated fan performance
curve).

```text
T/W(σ) ≈ T/W(sea level) × σ            where σ = ρ/ρ0 (density ratio)
T/W = 1.0 (bare hover floor) when σ = 1/1.187 = 0.842
```

Standard atmosphere reaches σ ≈ 0.842 at approximately **5,760 ft density
altitude** (two cells + payload; 6,810 ft without payload). Against the
WA-R18 T/W floor of 1.2 there is no margin left: σ = 1.2/1.187 = 1.011, which
standard air reaches only below sea level (the tool gives −369 ft) with the payload,
and about **740 ft density altitude** without it (ISA troposphere,
`isa_sigma_alt_ft` in the tool). **With the payload aboard the aircraft is below
the 1.2 control floor everywhere**, since the tail EDF hardware entered the ledger
(gate G2 / OD-23 and the owner's T/W decision D4 settle the response). This is a linear
first-order estimate; it does not model EDF/ESC behavior at reduced air
density in detail (motor cooling, ESC thermal derating at altitude are not
modeled here) and should not be read as validation for actual high-altitude
operation.

**MSL ceiling for this document: governed by the AGL floor at the intended
operating site plus the 400 ft AGL regulatory ceiling (§3.1)** — no separate
absolute MSL limit is imposed by aircraft performance within any elevation
range this project's mission profile (root `AGENTS.md`) contemplates.

---

## 4. Maximum Demonstrated Crosswind per Nacelle Angle Increment

**Status: not yet flight tested.** The word "demonstrated" in the
originating WBS item means flight-test data, which does not exist for an
airframe that has not flown. Fabricating specific crosswind-kt figures for
0°/30°/60°/90° without wind-tunnel, CFD, or flight data would violate
`AGENTS.md`'s prohibition on unverifiable values. What follows is the
computable engineering bound available today, plus the existing WBS
acceptance target.

### 4.1 Hover (90°) — thrust-margin bank-angle bound

In full hover, lateral station-keeping against a crosswind is achieved by
banking to vector part of the nacelle thrust laterally, at the cost of
vertical thrust margin:

```text
T·cos(φ) ≥ W  →  φ_max = arccos(W/T) = arccos(1/1.187) ≈ 32.6°   (two cells + payload)
```

This is the maximum bank angle available while still supporting weight
vertically — an **engineering control-authority bound**, not a validated
crosswind knot figure (it says nothing about achievable bank rate, gust
response time, or control-loop performance). It is provided as a sanity
check that the T/W margin leaves meaningful bank authority for gust
rejection, not as a crosswind limit.

### 4.2 Design acceptance target (existing WBS)

`TODO.md` §3.0 Phase 9 already specifies the acceptance bar: **"Cross-wind
hover — verify stable hover in ≥ 10 kt headwind; document max demonstrated
crosswind."** That flight test is the authoritative source for this
section once flown. Until then:

| Tilt θ | Status |
| --- | --- |
| 0° | Pending flight test (fixed-wing-like weathervaning expected to dominate; not computed here) |
| 30° | Pending flight test |
| 60° | Pending flight test |
| 90° | Engineering bound: φ_max ≈ 32.6° available bank authority (§4.1); design acceptance target ≥ 10 kt (Phase 9 WBS) |

This table is to be filled in with real values during Phase 9 and this
document updated at that time — do not treat the blanks as "TBD forever";
they are flight-test outputs, not omitted analysis.

---

## 5. Transition Corridor — Minimum Safe Altitude to Initiate 90°→0° Sweep

`TODO.md` §3.0 Phase 9 sets the **tuning target**: "Nacelle transition
tuning — refine tilt servo rate and cross-axis coupling compensation;
target altitude excursion ≤ 0.5 m during 90°→0° nacelle sweep." (0.5 m = 1.6 ft) That figure
is an aspirational post-tuning target, not yet flight-validated.

**Documented pre-validation operational floor: initiate a 90°→0° (or
0°→90°) nacelle sweep no lower than 20 ft (6.1 m) AGL** until Phase 9
flight test confirms the ≤ 0.5 m (1.6 ft) excursion target is met. This
gives > 12× margin over the tuning target, standard conservative practice
for an unflown transition maneuver on a design with no flight history. Once
Phase 9 flight-validates the excursion target, this floor may be revisited
and lowered — that revision is a flight-test-informed decision, not made
here.

---

## 6. Hover Endurance and the Mission Endurance Target

No endurance target was ever specified, and the `README.md` Nominal Mission
Profile gives no durations (owner, 2026-10-26). This section derives one. Every
duration is an **ASSUMED** design figure, listed so the owner can replace it.

### 6.1 Hover power and current

Only one fan operating point is cited: 83.60 ozf (2,370 gf) at 1,368 W (24 V, 57.0 A) [REF-EDF-003].
Momentum theory gives P ∝ T^1.5 for a fixed disc at constant figure of merit, so

```text
P_fan(T) = 1,368 W × (T / 83.60 ozf)^1.5         ASSUMED: FM and motor/ESC efficiency
                                                   unchanged at part throttle
                                                   (direction uncertain, est. ±15 %)
I_hover  = 4 × P_fan / V_load + 3.9 A avionics    (FlightEngineer.md "Power Budget")
t_hover  = usable × capacity / I_hover             time to the 3.30 V/cell RTL trigger
```

Two sets of assumptions are carried (doc review, 2026-10-26). **PLANNING
governs** until bench discharge and a tandem-pair thrust-stand test replace it.
Both cases now take the owner's 0.9 tandem factor in the thrust (each fan makes
75.24 ozf (2,133 gf) at full throttle), so neither applies a second stacking loss.

| Assumption | NOMINAL | **PLANNING** | Why PLANNING differs |
| --- | --- | --- | --- |
| Usable capacity to the RTL trigger | 0.80 | **0.70** | 3.30 V/cell is read under load; at about 34C the pack sags 0.2–0.3 V/cell, so the trigger fires with 20–30 % left |
| Mean loaded voltage | 22.2 V | **21.3 V** (3.55 V/cell) | Current at constant power scales as 1/V |
| Tandem stacking | 0.9 factor in thrust | **0.9 factor in thrust** | Owner 2026-12-14; was a PLANNING-only 0.90 on power, which with the thrust factor would derate twice |

| Case | Hover current, NOMINAL / **PLANNING** | C rate (PLANNING) | Hover endurance, NOMINAL / **PLANNING** |
| --- | --- | --- | --- |
| Two cells + payload | 194 A / **202 A** | 46C | 65 s / **55 s (0.91 min)** |
| Two cells, no payload | 185 A / 193 A | 44C | 68 s / 57 s |
| Three cells, no payload, all retained | 195 A / 203 A | 34C | 89 s / **75 s (1.2 min)** |
| Three cells, third drained first then jettisoned (plan 002 R13) | 195 → 185 A (NOMINAL) | **122C (NOMINAL) / 127C (PLANNING) on the 1.6 Ah cell while it runs alone** | 92 s NOMINAL / 77 s PLANNING; the usable fraction at 122–127C is unverified and lower than 0.80 |

The PLANNING 202 A exceeds the WBS PWR-CONN-01 value (≈ 150 A, set from the former 22.2 V fan row)
and governs connector and fuse sizing (plan 002 U1, U4); it supersedes the 76 A in
`avionics/kicad/FlightEngineer/FlightEngineer.md`, which was computed for 50 mm fans at a 6.10 lbm (2,768 g) AUW.

### 6.2 Mission duration budget

| Step (README profile) | Airborne | Ground | Basis (ASSUMED) |
| --- | --- | --- | --- |
| 1 Take off, climb to 20 ft (6.1 m) | 15 s | — | 1.6 ft/s (0.5 m/s) climb + settle; §5 transition floor |
| 2 Land, load and secure payload | 15 s | 60 s | landing; 60 s on the ground, propulsion idle |
| 3 Take off with payload | 15 s | — | as step 1 |
| 4 Transit into the RF environment | 30 s | — | 490 ft (150 m) at about 10 kt (5 m/s); distance not in the profile |
| 5 Lower and release payload | 30 s | — | 4.9 ft (1.5 m) line (`docs/CARGO_WINCH_SPECIFICATION.md`) at 0.33 ft/s (0.1 m/s) + release |
| 6 Identify payload on moving platform | 20 s | — | one Observer pass |
| 7 Synchronise with platform | 20 s | — | station-keeping convergence |
| 8 Attach hoist and lift | 30 s | — | lower, hook, take load |
| 9 Reel in, secure on the sling | 25 s | — | 4.9 ft (1.5 m) at 0.33 ft/s (0.1 m/s) + 10 s to secure (the tool still labels it "close clamshells"; the doors are retired) |
| 10 Exit, return, land | 45 s | — | 490 ft (150 m) + landing |
| **Total** | **245 s** | 60 s | |

Every leg is costed at steady hover power; climb, translation and station-keeping
over a moving platform take more, so the budget is optimistic. With a 30 % reserve
(ASSUMED; Part 107 sets none) held **in addition to** the RTL-trigger margin, the **derived endurance
target is 318 s (5.3 min) airborne, two cells, payload aboard.**

> **CAUTION**
>
> The aircraft as specified does **not** meet the derived target. Two cells
> with the payload give about **55 s** of hover to the RTL trigger on the
> PLANNING case (65 s NOMINAL), **17 % of the 318 s target** (20 % NOMINAL).
> Adding capacity does not close the gap: each Ah adds about 5.15 oz (146 g) (Tattu
> 6S 2200, 11.3 oz (321 g) per 2.2 Ah cell, `docs/BATTERY_SPLIT_OPTIONS.md` §3), and hover power
> rises with weight to the 1.5 power. With the mass coupled in, **no pack size
> meets 318 s before T/W falls below the 1.2 control floor** (T/W is already 1.19 with the
> payload, below the floor, so no capacity can be added at all; the tool reports
> no feasible pack in either case). Total hover current would have to fall to about 40 A
> (about 36 A for propulsion, a fifth of the computed value), which is not
> reachable at this fan disc loading. Do not plan a full
> mission profile flight on this configuration. Size first-flight hover test
> cards to the PLANNING figure, ending well before the RTL trigger.

### 6.3 What would close the gap (for owner decision; not adopted here)

- **Shorter mission legs.** Steps 4 and 10 (transit) and the ground time are the
  only budget lines the airframe does not set; a 100 ft (30 m) stand-off instead of 490 ft (150 m)
  saves about 48 s airborne (about 62 s with reserve). This does not close the gap.
- **More capacity.** Does not close it (see the CAUTION): the mass-coupled
  optimum is reached before the target.
- **Less hover power.** Thrust-stand data may show the part-throttle point is better
  or worse than the (T/T_ref)^1.5 scaling; that measurement (Phase 9) is the first
  priority, because every number in this section rests on it.
- **Wing-borne transit.** Not available: V_min at 0° tilt exceeds V_NE (§1).

---

## Summary Table

| Parameter | Value | Status |
| --- | --- | --- |
| T/W, two cells + payload | 1.187 (0.9 tandem factor applied) — **below the 1.2 floor** | Computed from the ledger |
| T/W, two cells, no payload | 1.226 | ledger `hover_twin_2200` |
| V_min at 0° (cruise) | 106.9 kt — above V_NE | Computed; CL_max unverified |
| V_min at θ_hover ≈ 57.4° and above | 0 kt (thrust-borne) | Computed from design data |
| V_NE (never-exceed) | 87 kt | Regulatory ceiling (§107.51(a)); actual top speed pending flight test (Phase 9) |
| AGL ceiling | 400 ft | Regulatory (§107.51(b)) |
| Density altitude at T/W = 1.0 / 1.2 | ≈ 5,760 ft / not reached at or above sea level (with payload); ≈ 6,810 ft / ≈ 740 ft without | Computed, first-order estimate |
| Hover current, two cells + payload | 202 A PLANNING (194 A NOMINAL) | Computed, assumptions in §6.1 |
| Hover endurance, two cells + payload | 55 s PLANNING (65 s NOMINAL) | Computed |
| Max hover endurance, three cells, no payload | 75 s PLANNING retained; 92 s NOMINAL with the third cell jettisoned | Computed |
| Derived mission endurance target | 318 s (5.3 min) airborne | **Not met, and not reachable by capacity alone** (§6.2 CAUTION); durations ASSUMED |
| V_struct (spar, ROM) | ≈ 1,578 kt | Not binding |
| Max demonstrated crosswind | Pending flight test | Phase 9 WBS acceptance target ≥ 10 kt (hover) |
| Transition corridor floor | 20 ft (6.1 m) AGL | Conservative pre-validation policy |

---

*"We're on the leading edge of a new age." Also, apparently, of a fairly
generous V_NE margin over what a 64 mm EDF tilt-rotor can actually manage.
— paraphrasing Skipper, not verifying his airspeed indicator*
