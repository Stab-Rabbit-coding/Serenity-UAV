# Serenity UAV — Airframe Wings and Nacelles Work Breakdown Structure (Detail)

**Author:** Steve Griffing, PE(CSE), CISSP-ISSEP, CPP
**License:** CC BY-SA 4.0 — creativecommons.org/licenses/by-sa/4.0 (SPDX-License-Identifier: CC-BY-SA-4.0)
**Current design revision:** Rev U (2026-11-03, see `docs/WBS.md` §6.5 for changelog)

> **Detail-holder for the root WBS.** The repository-root [`TODO.md`](../../TODO.md)
> is a compact index — headings, subheadings, and short (<=70-char) checkbox items
> only, per root `AGENTS.md`. This file carries the full task detail for the WBS
> branches the root indexes below. Close an item here first, then check it off in
> the root index as a commit prerequisite (root `AGENTS.md` "Revisions and Version
> Control").

*"Curse your sudden but inevitable betrayal."*

---

## §1.1.2 — Wings
*(root `WBS.md` §1.1.2)*


**Wing pylon (OpenSCAD — Rev S integrated design; carried fwd from Rev O):**

- [x] **wing_nacelle_pylon_revo.stl** — `openscad -o ... serenity/stl/wing_nacelle_pylon_revo.scad` [SUPERSEDED]
    - Verify WING_SLOT_W and WING_SLOT_H against tip chord 93 mm (Rev R1 planform) before printing — pocket 50×40 mm uses 54 % of tip chord; confirm pylon block clears airfoil walls
    - Verify WING_BOLT_R (16 mm) does not exceed S1223 half-thickness at 50 % tip chord (≈ 9.6 mm above chord line at 93 mm chord); reduce to ≤ 12 mm if pylon block geometry requires it
- [x] **wings_s1223_revo.stl** — Rev R1 planform (2026-06-14): root 129 mm, tip 93 mm, zero LE sweep; STLs regenerated and baked ✓
    - **[x]** Verify cargo-section wing-root mortise dimensions against new root chord 129 mm (was 161 mm); `cargo_sect_shell24.scad` mortise slot (currently 30.8×20.8×15 mm) may need resizing and re-centering
    - **[x]** Re-check root-tab center position: with 129 mm chord the tab centers at hull Y ≈ +57.5 mm (was +73.5 mm); confirm mortise center in cargo SCAD matches
    - **[x]** Verify wing TE position (hull Y≈+122 mm port, +117 mm stbd) clears cargo-section aft interior features; cargo aft boundary is hull Y≈+132 mm — 10 mm clearance

- [x] **SPAR-01 — spars do NOT carry through the fuselage; adopt the two-bearing
    overhung shaft + CF thwart pair. CLOSED 2026-08-25 (U3/U4).** *(owner direction 2026-08-23: the 8 mm steel
    spars rotate **independently**, driven by the nacelle servos, on a wingtip
    bearing and a fuselage-side bearing.  Verified by
    `tools/wing_spar_carrythrough.py`.)*  **Resolves CARGO-01.**

    Relationship to `docs/TILT_SPAR_ANALYSIS.md` §1: the drive servo stays **inside
    the fuselage** as §1 has it — what changes is that there are now **two
    independent servos, one per side, mounted on the port and starboard bulkheads**
    (owner, 2026-08-23), and that the root bearing moves from "inside the cargo bay"
    to **in the fuselage side wall**.  §1's single spar running "cargo bay → wing →
    nacelle" and its single cargo-bay root bearing are superseded; its servo
    *location* is not.  Servo mount deconfliction is **SPAR-02** below.

    **1. Carry-through is not required, and independent rotation forbids it.**
    Two coaxial shafts cannot be one rigid beam and still rotate independently, so
    a continuous carry-through spar is ruled out by the mechanism before any
    structural argument.  It is also not needed.  Per side the spar is a
    determinate **overhung shaft** — fuselage-side bearing and wingtip bearing,
    with the nacelle on the overhang — so its statics never reach the far side.
    Measured from the baked STLs (hull frame, port; X positive = port):

    | Station | X |
    | --- | --- |
    | fuselage wall skin at the spar station | −81.33 |
    | spar bearing seat (existing boss mid-span) | −80.00 |
    | spar inboard end if it stops at the boss | −100.00 |
    | wing tip face (wingtip bearing) | +6.70 |
    | nacelle duct axis (load line) | +45.00 |

    → span **L = 86.7 mm**, overhang **a = 38.3 mm**, wall-to-load arm
    **d = 126.3 mm**.  Loads per side from AUW 3.911 kg (8.62 lbm, `README.md`
    Phase 5–10) over 2 nacelles, at the `docs/structural_analysis.md` §3 factors
    (4 g limit = 3 g gust + 1 g maneuver, ×1.5 ultimate).  Spar section 8 mm OD ×
    1.5 mm wall 4130, **I = 170 mm⁴, Z = 42.6 mm³**:

    | Case | Load | R_tip | R_fus | M_spar | σ | FOS on yield |
    | --- | --- | --- | --- | --- | --- | --- |
    | 1 g | 19.2 N (4.31 lbf) | 27.6 N | −8.5 N | 0.73 N·m | 17.2 MPa | 26.7 |
    | limit (4 g) | 76.7 N (17.24 lbf) | 110.6 N | −33.9 N | 2.94 N·m | 69.0 MPa | 6.7 |
    | ultimate | 115.1 N (25.87 lbf) | 165.9 N | −50.8 N | 4.41 N·m | 103.5 MPa | **4.4** |

    The fuselage-side bearing sees only **50.8 N (11.4 lbf)** at ultimate, and it
    acts *downward* (the nacelle overhang levers the inboard end down).  Note the
    4130 yield used is the 460 MPa "typical" figure — MMPDS verification is still
    open as root `TODO.md` §0.8.

    **2. What DOES have to cross the ship is the couple, not the spar.** Each side
    hands its wall **V = 115.1 N with M = 14.54 N·m (128.7 lbf·in)** at ultimate,
    and in symmetric flight the port and starboard couples are equal and opposite.
    A carry-through spar would short-circuit that pair through a straight member;
    with the spar stopping at the wall the **section** must close it instead.

    **3. The stiffener the design already assumes is not closed.** The
    `CF-PLATE-2MM` ring at cargo Y +30 is specified as a "full closed ring —
    anti-ovalisation at spar pin load introduction" (`docs/structural_analysis.md`
    §5), but its **bottom chord (Z +1.5…+3.0, X −256.1…−82.6) is cut away by the
    clamshell aperture**; only the top and two side chords survive.  It is a
    three-sided frame, not a ring, and a three-sided frame is exactly the wrong
    shape for a spreading couple.  It is also now **8.15 mm forward of the Rev S1b
    spar station** and its DXF is still flagged PROVISIONAL in `bom_revS.csv`.
    **No closed ring is possible anywhere between Y +2 and +108** — that is the
    door.

    **4. Therefore: CF thwarts fore and aft of the bay, as the owner proposed.**
    Sited on measured-intact structure (belly and both flanks present; the fore
    gear bays open the flanks ≈ Y −26…+18 and the aft bays ≈ Y +86…+106, so the
    only clear bands are **Y −66…−32**, **Y +56…+86** and **Y +110…+125**).
    Recommend **Y −40 fore** and **Y +118 aft**, which straddle the spar station
    almost evenly:

    | Thwart | Share of the couple | M | σ | FOS |
    | --- | --- | --- | --- | --- |
    | fore, Y −40 | 0.51 | 7.35 N·m | 35.3 MPa | **8.5** |
    | aft, Y +118 | 0.49 | 7.19 N·m | 34.5 MPa | **8.7** |

    Section: **2 mm × 25 mm CF plate** (existing `CF-PLATE-2MM` stock, Z = 208 mm³).
    The FOS column above uses a deliberately conservative **300 MPa** cross-ply
    bending stand-in — a factor of 5 below the only CF figure this repository
    carries (`docs/structural_analysis.md` §1, ≈1 500 MPa **unidirectional**
    pultruded, itself marked as needing supplier certificates).  Against that
    unidirectional figure the FOS would be 42.5.  **Neither is a verified allowable
    for a plate in bending**; logged in `REFERENCES.md` "requires verification" with
    an ASTM D3039/D695 action before the thwarts are cut (root `TODO.md` §0.8).
    Even at the conservative end the margin is 8.5, so the *sizing conclusion* does
    not hinge on which figure is right — only the final certification does.
    Mass ≈ 2 × 25 × 175 mm ×
    1.6 g/cm³ ≈ **14 g (0.031 lbm) each, 28 g (0.062 lbm) the pair** — against the
    ≈78 g the provisional Y +30 ring would have cost, so this is a **net saving of
    ≈50 g (0.11 lbm)** as well as a stiffer load path.

    **5. Consequences to carry.**
    - **CARGO-01 is resolved by this.** With the spar terminating at the boss
      (X −100 port, −240 starboard) the bay clear span is **X −240…−100 = 140 mm**
      and the full bay height is available — the 4 × 3 × 3 in payload fits.
      Re-run `tools/cargo_bay_envelope.py` once the shell is re-cut; it will still
      fail until then, which is the intended behaviour.
    - **CARGO-02** (shell bores Ø12.3 for the retired 12 mm tube) must be closed in
      the same shell edit: the bore becomes a **bearing seat**, not a clearance
      hole, and it no longer runs the full lateral span.
    - `docs/TILT_SPAR_ANALYSIS.md` §1 still describes a **cargo-bay servo** driving
      the spar and a **root bearing inside the cargo bay**; both are superseded by
      the nacelle-servo drive and the in-wall bearing.  Update it, and re-check §3.2
      torsion — the torque path is now short (nacelle servo to nacelle) instead of
      running the length of the spar, which can only reduce wind-up.
    - Retire or re-scope the Y +30 cargo ring in `bom_revS.csv` and
      `docs/structural_analysis.md` §5 rather than finalising its PROVISIONAL DXF.

    **CLOSED 2026-08-25 (U3/U4).** Owner confirmed the Y −40/+118 stations
    (KTD2). The shell's spar interface is re-cut to an F688ZZ bearing seat
    terminating at the wall (U3, `7bfccd3`). The two CF thwart locating
    pockets are authored in `add_structural_features.py` `RING_POCKETS`
    (`cargo_Yn40`, `cargo_Y118`, same 4-slab groove pattern as the existing
    ring frames — a bonded CF-PLATE-2MM part, not a printed solid) and wired
    into `merge_cargo_interior.py`'s negatives; the superseded `cargo_Y30`
    pocket is gated off (`RING_Y30_ENABLED = False`), not deleted, per this
    repo's KTD1-style "keep documented" convention. Re-merged and
    re-verified against the published shell:

    | Gate | Result |
    | --- | --- |
    | `merge_cargo_interior.py` | watertight, 1 body, 910,470 faces, 306,626 mm³ |
    | `tools/validate_stls.py` | 62/62 PASS |
    | `tools/cargo_bay_envelope.py` | PASS — 4×3×3 in payload fits |
    | `tools/wing_spar_carrythrough.py` | fore FOS 8.5, aft FOS 8.7 (unchanged from the analysis above) |
    | `tools/wing_root_deconflict.py` | CLEAR |
    | `tools/landing_gear_wing_clearance.py --proud` | CLEAR (4/4); LG-25 proud-material finding closed (`airframe/landing-gear/WBS.md`) |

    `docs/TILT_SPAR_ANALYSIS.md` §1/§3.2 and `docs/structural_analysis.md` §5
    updated to point at the two-thwart closure instead of the single Y+30
    ring (see those files' own changelog).

    **Open sub-step, unchanged from before this closure:**
    - [ ] ASTM D3039/D695 coupon test for the CF-PLATE-2MM bending allowable
        (root `TODO.md` §0.8) — the FOS 8.5/8.7 above stands on the
        conservative 300 MPa stand-in, not a certified figure.

- [x] **SPAR-02 — bulkhead servo mounts: deconflicted, but the pad is undersized.**
    **CLOSED 2026-12-14 by reference (owner, Brief O, O-1):** superseded by decision D5 (`docs/TILT_ACTUATOR_SELECTION.md`: Pololu 20D + six-start worm + pin brake; BOM `SERVO-TILT` quantity 0, `GM-TILT-20D` quantity 2). The servo pad and its bolt pattern are no longer built; the sub-steps below are retired with it. Text kept as history.
    **2026-08-25 status: torque re-derivation and current-rail resizing sub-items
    are CLOSED (see item 1/2 below) — DS3225 stands, no part change; remaining
    open work is the mounting bolt-pattern verification (item further below),
    unrelated to load/power sizing.**
    *(owner direction 2026-08-23: 25 kgf·cm+ servos inside the fuselage, against the
    port and starboard bulkheads, each driving one spar and its nacelle.  Checked by
    `tools/nacelle_servo_deconflict.py`, which pulls every neighbour live from
    `merge_cargo_interior.py` so it cannot drift from the shell it checks.)*

    **Deconfliction result — all four named conflicts CLEAR.**  Servo body envelope
    (SPT5425LV 40.5 × 20 × 40.5 mm, 57 g, 26 kgf·cm @ 6 V, [REF-SENSOR-013], plus a
    6 mm/end ear allowance) seated on the pad's inboard face at
    X −100 (port) / −220 (starboard), spanning Y +25.20…+77.70, Z +78.67…+119.17;
    horn swing taken as R22 for the −5°…140° throw:

    | Neighbour | Body gap | Horn gap |
    | --- | --- | --- |
    | spar bearing seat | flush at the mounting plane (0 mm³ overlap) | 20.00 mm |
    | wing root mortise | 5.77 mm | 20.40 mm |
    | LG bay fore (port / stbd) | 4.55 / 4.36 mm | 27.20 / 27.02 mm |
    | LG bay aft (port / stbd) | 8.06 / 7.89 mm | 30.49 / 30.31 mm |
    | avionics bay Inara / River | 25.83 mm | 24.87 mm |

    The zero gap to the spar bearing seat is a **coplanar face-touch, not a
    collision** — the pad and the spar boss are both placed off the same
    `PORT_INB`/`STBD_INB` datum, so meeting exactly at that plane is by
    construction, and the boolean overlap is 0.0 mm³.  The tool distinguishes the
    two cases explicitly so this is not re-raised as a defect later.

    **RESOLVED 2026-08-23 (Rev S1d, owner): pads rebuilt for LibreServo_v4.**  The
    tilt servos are now **DS3218MG bodies fitted with the LibreServo_v4 PCB**.
    That fork does not change the envelope — its README states no bottom-cover
    change is needed, and its only mechanical part (`3D/LS_body.stl`,
    13 × 13 × 8.45 mm) replaces the potentiometer *inside* the case — so the pad
    sizes to the bare servo body, and Findings 1 and 2 below are what had to change.

    Rebuilt in `merge_cargo_interior.py`:

    | Constant | Was | Now | Why |
    | --- | --- | --- | --- |
    | `NSVMT_PAD_W` (Y) | 52.0 | **61.5** | 40.5 body + 2 × 7.0 ear allowance + 2 × 3.5 relief |
    | `NSVMT_PAD_H` (Z) | 30.0 | **47.5** | 40.5 body + 2 × 3.5 relief |
    | `NSVMT_DZ` | 30.5 | **40.72** | floor datumed off the gear-bay tops — see below |
    | `NSVMT_Z` | +98.92 | **+109.14** | derived |
    | `NSVMT_HOLES_ENABLED` | (always cut) | **False** | ear pattern still unverified |

    **The floor datum was wrong, and not in the way Finding 1 assumed.**  My first
    pass said to grow upward off the spar boss crown (Z +79.42).  Measured, the
    **Rev R6 landing-gear bay seats top out at Z +82.39 — 2.97 mm above the boss**
    — and the pad overlaps both bays in Y (pad Y +20.70…+82.20 against the fore bay
    to +25.87 and the aft bay from +68.89), so Z separation is the entire margin.
    Datuming off the boss left only **1.53 mm** over the bays.  The floor is now set
    from the bay tops plus the 3.0 mm budget: floor Z +85.39, crown Z +132.89.

    Result — every clearance now passes, and most improved:

    | Neighbour | Servo body | Servo **pad** |
    | --- | --- | --- |
    | spar bearing seat | 9.47 mm (was flush) | 5.97 mm |
    | wing root mortise | 15.99 mm | 12.49 mm |
    | wing root tenon | 20.88 mm | 17.38 mm |
    | LG bay fore | 8.45 mm (was 4.55) | **3.00 mm** |
    | LG bay aft | 11.09 mm | **3.00 mm** |
    | avionics bay | 15.61 mm | 12.11 mm |

    Pad fit is now **+9.0 mm in Y and +7.0 mm in Z** (was −0.5 and −10.5).  The
    gate's servo-pad findings are gone; what remains in its output is all
    shell-side (CARGO-03/03b/04).

    `tools/wing_root_deconflict.py` gained a **`servo PAD`** probe in the same
    edit — it previously checked only the servo body and its horn, which would have
    missed this entirely, since the pad is wider than the servo by design and it is
    the pad, not the servo, that reaches toward the gear bays.

    **UPDATE 2026-08-23 — the datasheet arrived, and it corrected the mounting
    orientation as well as the numbers.**  Sized on
    `avionics/datasheets/DS3218 datasheet.pdf`, then confirmed unchanged against
    `DS3225 datasheet.pdf` when the part moved for torque (same drawing, same
    size).  Authoritative figures: **40 × 20 × 40.5 mm, 60 g, 54.5 mm flange span,
    49.5 × 10 mm bolt pattern**, flange 27.7 mm above the body base.

    The correction that mattered: a standard servo's four screws run **parallel to
    the output shaft**, through a flange perpendicular to it.  The tilt drive needs
    the shaft along hull X, so the **flange** lies in the Y-Z plane on the bulkhead
    and the **40.5 mm height is the inboard depth, not the footprint**.  The pad
    footprint is therefore **54.5 (Y) × 20 (Z)**, not 54.5 × 40.5 — my
    standard-size-class estimate had the wrong face on the wall and oversized the
    pad in Z by 20.5 mm.  Rebuilt again:

    | Constant | Class estimate | Datasheet |
    | --- | --- | --- |
    | `NSVMT_PAD_H` (Z) | 47.5 | **27.0** |
    | `NSVMT_DZ` | 40.72 | **30.47** |
    | `NSVMT_Z` | +109.14 | **+98.89** |
    | bolt pattern | 35 × 16 (unverified) | **49.5 × 10** |
    | `NSVMT_HOLES_ENABLED` | False | **True** |

    Pad fit is **+7.0 mm on both axes**; the floor still holds the 3.00 mm budget
    over the landing-gear bay tops.  The bores are now live, because the pattern is
    sourced.

    **Two things the datasheet exposed that are NOT geometry:**

    1. **Torque — part changed to DS3225 the same day; still marginal.**  The
       owner supplied the 25 kg variant's datasheet after the DS3218 shortfall was
       raised.  **DS3225 is dimensionally identical** (same drawing, same §2-1
       size), so **the pads above are unchanged by the swap** — a useful property:
       the pad is common to this whole body family.  Torque against the
       **≥ 25 kgf·cm (2.45 N·m)** requirement (`docs/TILT_SPAR_ANALYSIS.md` §2,
       from `serenity-rev-r.jsx` L383):

       | Rail | DS3218 | DS3225 | % of requirement |
       | --- | --- | --- | --- |
       | 5.0 V | 18.0 kgf·cm | 21.0 kgf·cm | 84 % |
       | 6.0 V (interp.) | ~19.7 | ~22.9 | 92 % |
       | 6.8 V | 21.5 | **24.5** | **98 %** |

       The "25kg" in the product name is the marketing figure; the spec table maxes
       at 24.5.  So DS3225 nearly clears it and DS3218 did not, but neither clears
       it on datasheet figures alone.  LibreServo_v4 re-drives from 4.5–18 V and
       may close the last 2 %, though no converted-unit figure exists.

       **Before buying a larger servo, re-derive the requirement.**  ≥ 25 kgf·cm is
       cited to `serenity-rev-r.jsx` L383 as a spec pick, not a derivation, and
       §2 of the same analysis records the pivot as being **at the nacelle CG** —
       which nulls the gravity moment by design and leaves only aero and inertia.
       A 2 % gap against a possibly-stale requirement is not worth a part change.

       **Re-derived 2026-08-25 (`docs/TILT_SPAR_ANALYSIS.md` §2.1) — DONE, DS3225
       STANDS.**  Gravity is nulled to within a 0.00185 N·m (0.019 kgf·cm) bound
       on the two asymmetric off-axis parts (spar crank + pushrod; the axial CG
       coordinate is exact by construction, `PIVOT_Z` was set equal to the
       computed CG_Z).  Inertia, from the mass table's own 11-item moment of
       inertia about the pivot (I = 7.189e-4 kg·m²) and the repo's *only* cited
       tilt-transition figure (stale Phase-3 145°/500 ms slew test, triangular-
       profile bound, ×6 for the 4 g/1.5× ultimate convention) is ≈ 0.175 N·m
       (1.78 kgf·cm).  **Grounded total ≈ 1.80 kgf·cm — 7.3 % of DS3225's cited
       24.5 kgf·cm at 6.8 V**, a wide margin.  Aero moment about the tilt axis
       could not be grounded (no nacelle Cd/frontal-area/dynamic-pressure figure
       exists anywhere in the repo) and is left an explicit open item, not
       assumed zero — but it would need to be roughly an order of magnitude
       larger than the wing's own cited lift/thrust figures to threaten this
       margin.  **DS3225 clears the actual (aero+inertia) requirement by a wide
       margin; the old ≥25 kgf·cm figure was itself the stale artifact.  No
       servo change on load grounds.**
    2. **Stall current is now cited, and it is higher than the budget — but not
       RAIL-2's budget.**  1.9 A @ 5 V / **2.3 A @ 6.8 V** (DS3225).  **Correction,
       2026-08-25:** the "1.2 A placeholder RAIL-2 was sized on" language here and
       in `REFERENCES.md`/`current-specification/bom_revS.csv` was a citation
       error — `RAIL-2` (`5V_OBS`, `docs/POWER_DISTRIBUTION.md` §3.2.1/§11.1) is
       the Flight Engineer payload rail feeding the **Observer vision boards and
       the cargo-winch servo** (`docs/CARGO_WINCH_SPECIFICATION.md` §5.4); its
       1.2 A figure is the STS3215/SPT5425LV-era **winch-servo** placeholder, not
       a tilt-servo budget.  The nacelle tilt servos are powered from the
       separate **6 V servo bus** (`docs/POWER_DISTRIBUTION.md` §3.3, "PDB 6 V
       BEC output" in §4) which carried forward a DS3218MG-era 1.5 A stall
       figure per servo.  That 6 V rail — not RAIL-2 — is the one resized here
       to DS3225's cited 2.3 A stall (see `docs/POWER_DISTRIBUTION.md` §3.3/§3.4
       for the corrected figures).  RAIL-2 itself is unaffected by the DS3225
       swap and is left at its existing winch-servo-driven 1.2 A placeholder.

    Original open item, now partly closed:

    **Still open — the bolt pattern, and now the body dimensions too.**  DS3218MG
    has *no* cited dimensional source in this repository (the BOM recorded it as
    "(uncited)" when it was superseded on 2026-08-02).  The pad is therefore sized
    to the **standard-size servo class** off REF-SENSOR-013's 40.5 × 20 × 40.5 mm,
    which the BOM itself says is interchangeable, and the four M3 bores are
    **gated off** (`NSVMT_HOLES_ENABLED = False`, the same gate pattern as
    `LG_BAY_ENABLED`).  A pad that is 9 mm oversized is harmless; four bores on a
    guessed pattern are not, and a wrong hole cannot be un-drilled.  Logged in
    `REFERENCES.md` "requires verification".

    Original findings, retained for the record:

    **Finding 1 — the pad does not fit the servo.**  `NSVMT_PAD_W` × `NSVMT_PAD_H`
    is 52 × 30 mm against a servo footprint of 52.5 × 40.5 mm:

    | Axis | Servo needs | Pad has | Margin |
    | --- | --- | --- | --- |
    | Y | 52.5 mm | 52.0 mm | **−0.5 mm** |
    | Z | 40.5 mm | 30.0 mm | **−10.5 mm** |

    A servo overhanging its pad lands on raw 2 mm skin, which is not a mounting
    surface for a 2.55 N·m actuator.  **Grow the pad upward, not downward:** the
    spar boss crown is at Z +79.42 and the pad floor is at +83.92 (the documented
    4.5 mm boss clearance), so downward growth eats that gap, while upward growth
    is unobstructed to Inara/River at Z +145 — 20.6 mm of room after a 40.5 mm pad.
    That means `NSVMT_PAD_H` 30 → ≈46 and `NSVMT_Z` +98.92 → ≈+104.17
    (`NSVMT_DZ` 30.5 → 35.75).  **Consequence to carry:** raising the servo 5.25 mm
    changes the horn/pushrod geometry, so it re-opens the open §1.1.3 item "Tune
    servo→spar horn/pushrod linkage throw (−5°…140°)" — settle the pad first, then
    the linkage, not the other way round.

    In Y the shortfall is 0.5 mm and rests entirely on the 6 mm/end **ear
    allowance**, which is this tool's own conservative number, not a datasheet
    figure — see Finding 2.  Do not grow the pad in Y on the strength of it: the
    fore landing-gear bay is only 4.4 mm away, and that is the tightest real
    clearance on the whole mount.

    **Finding 2 — the bolt pattern is unvalidated.**  The shell drills
    `2 × NSVMT_HOLE_S_Y` × `2 × NSVMT_HOLE_S_Z` = **35 × 16 mm**.  [REF-SENSOR-013]
    publishes the SPT5425LV body as 40.5 × 20 × 40.5 mm but **does not publish the
    ear span or the hole spacing**, and root `AGENTS.md` §4 forbids guessing one.
    The 35 × 16 pattern predates this servo — it was drawn for the uncited DS3218MG
    the BOM replaced on 2026-08-02 — so it is very unlikely to be right and must not
    be cut on faith.  Logged in `REFERENCES.md` "requires verification".

    **Finding 3 — the cableways are clear of the servo, but not of everything.**
    Owner requirement: the nacelle ESC and nav-light cableways must not be blocked.
    Against the servo they are — the EDF ESC conduit, the Hall/encoder conduit and
    the spar bore all clear the servo body and its horn swing entirely.  Two are
    blocked by *other* things, tracked in `airframe/fuselage-mid/WBS.md` §1.1.1.2
    as **CARGO-03** (the wing root mortise never penetrates the bulkhead, so the
    aft ESC conduit has no path) and **CARGO-04** (the Hall conduit at 0.33 c lies
    inside the rotating spar at 0.35 c — a Rev S1b regression).  The nav light is
    satisfied as the owner expected: it rides the spar's ~5 mm ID and that bore is
    verified THROUGH.

    **Finding 4 — the wing root tenon is on a different datum from its mortise,
    and it is 0.23 mm from the spar bearing seat.**  `fuselage_root_tab()` centres
    the tenon on the wing **chord line** (hull Z +58.01); the shell centres the
    mortise on **`WING_ROOT_Z`** (hull Z +62.50).  4.49 mm apart against a 0.4 mm
    design clearance, so the tenon's lower 4.09 mm lands on solid wall — the sizes
    are right (30.0 × 20.0 in 30.8 × 20.8), only the datum is wrong.  Separately,
    the tenon's forward face (49.5 mm chordwise) now sits **0.226 mm** from the
    Rev S1b spar bore and 0.376 mm from the spar tube; before S1b that gap was
    ~23 mm.  Both are tracked with the fix in `airframe/fuselage-mid/WBS.md`
    §1.1.1.2 **CARGO-03b**, because the mortise and the tenon are one joint and
    must be re-datumed in a single coordinated edit across the two files.

    **Correction to the first pass:** the tenon depth is *not* simply "fine".  It
    clears geometrically — 12 mm insertion into a ~16 mm wall, 10.66 mm from the
    servo — but the owner has since established (2026-08-23) that the mortise/tenon
    joint **carries structural load**, because the wings do not rotate with the
    nacelles and, under SPAR-01, spanwise load now terminates at the wall.  The
    tenon therefore takes **165.9 N shear and 14.60 N·m at ultimate**, developing
    10.14 MPa bearing on its mortise faces, and it has never been sized against
    any of that.  `fuselage_root_tab()`'s comment ("The tab provides radial
    restraint; the CF spar carries spanwise load") is now wrong and must be
    corrected with the datum fix.  Full sizing, and the missing CF-PETG bearing
    allowable that blocks it, are **CARGO-03c**.

    **Open sub-steps:**
    - [x] RETIRED (SPAR-02 closed 2026-12-14) -- Measure ear span + hole spacing on a real SPT5425LV, or obtain a
        dimensioned drawing; add it to [REF-SENSOR-013].
    - [x] RETIRED (SPAR-02 closed 2026-12-14) -- Resize the pad (Z first) and re-site `NSVMT_Z`; re-run
        `tools/nacelle_servo_deconflict.py` — it must reach CLEAR.
    - [x] RETIRED (SPAR-02 closed 2026-12-14) -- Re-tune the horn/pushrod throw against the new servo height (§1.1.3).
    - [x] RETIRED (SPAR-02 closed 2026-12-14) -- Confirm the 4.4 mm fore-gear-bay gap survives the final pad outline.

- [x] **SPAR-04 — the Hall cable's wingtip jog runs straight through the spar
    bore. CLOSED 2026-08-23 by the Rev S1c merge — see the closure note below.** *(found 2026-08-23 while applying the Rev S1c Hall station; measured
    from the SCAD constants.)*  **BLOCKS the tilt-encoder harness.**

    `hall_sensor_cableway()` ends with a chordwise jog at the tip, from the
    spanwise conduit across to the sensor pocket at `SPAR_BORE_STATION +
    HALL_SENS_R`.  The sensor reads a diametric magnet **off-axis**, 11 mm aft of
    the spar axis, so the pocket is at chordwise **56.15 mm** — and the spar bore
    spans **41.00…49.30 mm**.  The jog therefore crosses the bore:

    | Hall station | Tip conduit x | Sensor pocket x | Jog length | Crosses the spar bore? |
    | --- | --- | --- | --- | --- |
    | 0.33 c (before Rev S1c) | 30.69 mm | 56.15 mm | 25.46 mm | **yes** |
    | 0.23256 c (Rev S1c) | 21.63 mm | 56.15 mm | 34.52 mm | **yes** |

    **This is pre-existing, not caused by the Rev S1c move** — the jog crossed the
    bore at the old station too.  What the move changes is its length, 25.46 →
    34.52 mm, so it crosses over a longer run.  Both the jog and the bore are cut
    as voids, which is why no boolean ever complained: two voids simply merge.  The
    physical consequence is what matters — at that station the **rotating spar
    occupies the bore**, and a cable cannot pass through a turning shaft.

    Note this is the same defect class as CARGO-04's: a route checked against
    *material* looks fine, because the thing blocking it is another moving part
    rather than plastic.  `tools/wing_root_deconflict.py` catches that at the root
    (it carries an explicit `rotating spar tube` obstruction); it does **not** yet
    model the tip jog.  Extend it before this is called closed.

    **CLOSED 2026-08-23 — fixed as a side effect of the Rev S1c reroute.**  None of
    the three options below was needed.  `feat/wing-spar-s1c-cableway-reroute`
    converted the Hall conduit from a chord FRACTION to a **constant 54.0 mm
    station**, so its tip end no longer walks forward as the chord tapers: it stays
    at 54.0 mm, against a sensor pocket at 56.15 mm.  The jog is now **2.15 mm**
    (was 34.52), and it **does not reach the spar bore at all** (41.00…49.30 mm) —
    the conduit already emerges aft of it.

    Worth keeping as a lesson: the jog was long only because the conduit's law
    (chord fraction) differed from the spar's (constant mm), so the two diverged
    outboard.  Putting both on the same law removed the divergence and the jog with
    it.  The same mismatch is what caused the original conduit-in-spar collisions.

    Fix options as originally tabled, retained for the record:
    1. Route the jog **around** the spar in thickness, over or under the bore.  The
        tip section is thin (t/c 19.47 % of a 93 mm chord after Rev S1b), so check
        the skin wall before assuming there is room.
    2. Move the sensor pocket so the jog no longer has to cross — but
        `HALL_SENS_R` = 11 mm is set by the magnet ring's mean radius, so this
        means re-siting the magnet, not just the pocket.
    3. Take the lead out through the **nacelle** side instead of back down the
        wing, if the encoder can be read from a harness that stays outboard.

- [x] **★ WING-01 — the tabulated S1223 section is not a valid airfoil: the
    surfaces cross at x/c 0.742 and the outline self-intersects. CLOSED
    2026-08-25 (U1/U2/U6).**
    *(owner asked 2026-08-23: "verify that the airfoil doesn't create a zero
    thickness point that would cause a gap partway toward the trailing edge, as
    some of the drawings show."  It does.  Gated by
    `tools/wing_airfoil_integrity.py`, which fails closed.)*
    **BLOCKS wing fabrication, the mass budget, and any aero claim.**

    `S1223_UPPER` falls below `S1223_LOWER` over the aft quarter of the chord, so
    section thickness goes **negative from x/c ≈ 0.742**, bottoming at
    **t/c −0.0152 (−1.96 mm root / −2.05 mm tip) at x/c 0.90**, before both
    surfaces return to zero at the TE.  Shapely reports the outline invalid with a
    self-intersection at (0.7417, 0.0235).  A drawing that renders the outline
    shows exactly what the owner saw: the surfaces pinch to zero partway back and
    cross into a bowtie.

    **Why nothing caught it.**  Two independent reasons, and both are worth
    fixing as process:

    1. `wing_spar_station_fit.py` and `wing_internal_clearance.py` both ask "does
        a **bore** fit inside this section?".  Neither asks whether the section is
        a valid simple polygon to begin with.
    2. `wing_solid()` lofts with OpenSCAD **`hull()`**, which takes the CONVEX
        HULL of each section.  The convex hull of a self-intersecting outline is
        still a clean convex region, so the exported STL is watertight, single-
        bodied, and passes `tools/validate_stls.py`.  **The exported STL is not
        evidence here** — measured on the built wing, thickness runs a healthy
        12.7 mm at 0.60 c down to 1.5 mm at 0.975 c with no gap at all.

    **The masking is not free.**  Convex hull area is **1.647×** the tabulated
    outline's — it fills the airfoil's concavity *and* swallows the bowtie — so
    **39.3 % of the built section's area is material the section does not call
    for**.  The built wing is therefore materially not an S1223, which propagates
    into wing mass, into every aero figure, and into the Rev S1b camber-
    preservation work (thickness-only scaling preserves a camber line that
    `hull()` then discards).

    **What is NOT affected.**  Internal-clearance results are *conservative*, not
    wrong: the hull is strictly larger than the outline, so a bore that clears
    inside the tabulated section has at least as much material around it in the
    built part.  `wing_internal_clearance.py`'s PASS and the Rev S1c conduit
    stations stand as lower bounds.

    **Comparison against published Selig S1223** — the aft upper surface is the
    part that is wrong, by a roughly constant offset that grows from x/c 0.8:

    | x/c | repo `S1223_UPPER` | Selig S1223 | delta |
    | --- | --- | --- | --- |
    | 0.80 | +0.0082 | +0.0431 | −0.0349 |
    | 0.85 | −0.0020 | +0.0318 | −0.0338 |
    | 0.90 | −0.0089 | +0.0210 | −0.0299 |
    | 0.95 | −0.0109 | +0.0109 | −0.0218 |
    | 1.00 | 0.0000 | 0.0000 | 0.0000 |

    **CLOSED 2026-08-25 (U1/U2/U6).** `S1223_UPPER`/`S1223_LOWER` replaced
    with validated UIUC Airfoil Coordinates Database (Selig) coordinates,
    cited as **REF-CAD-006** in `REFERENCES.md` (`39d8b9e`).
    `tools/wing_airfoil_integrity.py` now **PASSES** all 3 checks: positive
    thickness across the chord, a valid simple polygon, and — since check 3
    (KTD4) — no `hull()` masking to report a ratio for at all.

    **KTD4 resolved against a true loft, not `hull()`.** The corrected
    table's real concavity (a reflexed lower surface aft of ≈65 % chord)
    convexified at **1.612×** under `hull()`, over the gate's tolerance, so
    `wing_solid()` was rewritten to loft a manual `polyhedron()` from the
    same `s1223_scaled_pts()` list the integrity gate already validates —
    the built cross-section **is** the tabulated outline now, with no
    convex-hull approximation and no area-ratio check needed (`cd3c8db`).

    Both wings re-rendered and re-baked (U6, `a156aca`): each wing STL is
    **70,069.5 mm³**, watertight, 1 body. `tools/wing_internal_clearance.py`
    and `tools/wing_root_deconflict.py` both re-run clean against the
    corrected section (see this unit's re-verification table above and the
    U8 sweep below).

    **Not closed by this fix — carried forward, not silently dropped:**
    re-deriving wing mass from the corrected volume needs an infill %
    convention for the wing print (the existing wing STLs have no
    `bom_revS.csv` line to inherit one from, unlike the fuselage shells'
    0.20 mm/8% gyroid convention) — logged as a follow-up BOM item, not
    fabricated here. No §1.1.2 aero figure in this repo cites the old
    convex-hull volume, so none needs correcting as a consequence.

##### 1.1.2.1 *Rev R1a — spar straightened + camber-centered + EDF cableway (2026-07-07)*

- [x] **Spar bore de-skewed** — `wings_s1223_revo.scad`: replaced the constant-30%-
    chord-fraction bore (which walked 10.8 mm / 7.2° forward over span under the
    straight LE — the "swept" cutout) with a bore at a **constant chordwise station
    (`SPAR_BORE_STATION` = 22 mm)** → parallel to the LE. Bore center height now
    reads the **actual S1223 camber midline at each station** (`midline_frac()`),
    fixing the Rev R1 chord-line centering that broke out the lower surface AND the
    single-constant estimate that clipped the upper surface at the root.
- [x] **Tip thickened for spar fit** — `THICKNESS_SCALE_TIP` = 1.25 (root unchanged);
    tip t/c 12.14 % → ≈ 15.2 %. Needed because the tip section (11.3 mm max) is
    thinner than the Ø12.3 bore. Both wings re-rendered, baked, watertight ✓
    (vol 103 096 mm³, Z max +76.99 mm — within documented envelope). Min walls
    (mesh-measured): spar **1.16 mm** (root) → 1.44 mm; cableway 1.7–4.3 mm.
- [x] **EDF cableway added** — two Ø7 mm spanwise conduits at 40 % chord
    (`cableway_bore()`): 40 A EDF ESC power + ESC signal split across the two;
    nav-light 3-core routes through the hollow spar (Ø9 mm tube ID). Section
    figure: `docs/img/wing_rev_r1a_sections.png`.
- [x] **Fuselage spar-interface mismatch — RESOLVED 2026-08-16 (Rev S1b), owner
    decision: move the spar aft to 35 % root chord.** §1.1.1.3 cut the cargo-shell
    Ø12.3 spar bore + Ø22 bearing bosses at the **old** 30 %-chord line while the
    Rev R1a wing spar sat at the 22 mm station, so the spar could not pass through
    both parts. Neither original option was taken: (a) relocating the fuselage bore
    to the 22 mm line would have left the nacelle slid forward to hull Y +15 to
    reach it, and (b) keeping the fuselage bore needed a ~1.6× tip. Instead **both**
    parts moved onto one station, **45.15 mm = 35.0 % root chord**, which also
    brings the nacelle tilt axis back toward its canonical station instead of
    dragging the pod forward to meet the spar (the 2026-07-19 "slide the nacelle
    forward to Y = 15" reconciliation is hereby superseded).

    Applied:
    - `wings_s1223_revo.scad`: `SPAR_BORE_STATION` 22.0 → **45.15**;
        `THICKNESS_SCALE_TIP` 1.25 → **1.45**.
    - `merge_cargo_interior.py`: `WING_SPAR_Y` 0.30 → **0.35** of root chord
        (hull Y +31.7 → **+38.15**), and the spar bore + both bearing bosses moved
        off the mortise height onto a new `WING_SPAR_Z` = **68.42**.

    **Corrections to the original text of this item** (`AGENTS.md` §11.4 — model
    state outranks stale documentation):
    - "root ≈ hull **Z ≈ +71** (~8 mm up)" was a prose estimate and is **wrong**.
        The wing chord line sits at hull Z **58.01** — confirmed two independent
        ways: `port_tilt_spar_assembly.scad` states `SPAR_Z` is the camber
        midline plus 58, and solving this file's own recorded baked bound
        (Z max +76.99) against the root section top (+18.99 above the chord
        line) gives 58.01.
        The spar at the **old** 22 mm station was therefore at Z **66.52**,
        not 71; at the new station it is **68.42**.
    - The fuselage previously cut the spar at `WING_ROOT_Z` = 62.5, i.e. on the
        **mortise** height rather than the camber midline. That conflation is why
        the bore never lined up; the two are now separate constants.

    Verified: `tools/wing_spar_station_fit.py` (root wall 3.78 mm, tip wall
    1.17 mm ≥ the 1.16 mm the root already runs at);
    `tools/landing_gear_wing_clearance.py --proud` (all 4 checks clear).

    **Still gated on the re-bake — do not print either wing or cargo shell yet.**
    See the two open items directly below.

- [x] **[OPEN] Re-render and re-bake both wings (Rev S1b OML change).** The tip
    **CLOSED 2026-12-14 (Theme N sweep, group B):** the wing STLs were exported 2026-10-31 after the last geometry change; the only later source commit (80dd1a8) changed comments. The tip is now THICKNESS_SCALE_TIP 2.20, checked by SPAR-20-TSCALE (closed 2026-11-28). The 1.45 envelope figures below are history.
    OML changed twice over: `THICKNESS_SCALE_TIP` 1.25 → 1.45, and
    `s1223_section()` now scales **thickness only** about the camber line instead
    of scaling all of y (see §1.1.2 note below). The baked wing STLs and
    `docs/img/wing_rev_r1a_sections.png` are therefore **stale**. Re-render port
    and stbd, then `python3 tools/bake_hull_frame.py Wing_Port Wing_Stbd`, then
    `tools/validate_stls.py`. Expected envelope: Z max stays **+76.99** (set
    by the root section, which is unchanged); the tip top drops to ≈ +74.51.

- [x] **Re-merge the cargo shell.** **CLOSED 2026-08-23 — the re-merge has already
    happened; this item was stale.**  `merge_cargo_interior.py` carries the new spar
    station/height **and** the LG-10.4 wing keep-outs, and the published
    `cargo_sect_shell24_2mm_repaired.stl` now carries both.  Verified three ways
    against the published STL, not against the script:
    - **Spar station.** A Ø10 probe rod placed on each candidate axis and
        intersected with the shell: the **Rev S1b axis (Y +38.15, Z +68.42) is
        clear — 0.0 mm³**, i.e. the bore is cut there; the **pre-S1b axis
        (Y +31.70, Z +66.53) is solid — 1 500.3 mm³** of wall, i.e. the old bore is
        gone.  Controls through undisturbed 2 mm wall read 333–369 mm³, which is
        the expected 2 × π × 25 × 2 ≈ 314 mm³, so the probe is calibrated.
    - **LG-10.4 wing keep-outs.** `tools/landing_gear_wing_clearance.py` → **CLEAR**
        on all four checks (aperture/rebate vs wing material, bay material vs wing
        voids, 64 bolt-bore pairs, 128 bolt-vs-servo-pilot pairs — no intersection
        anywhere).
    - **Mesh health.** `tools/validate_stls.py` passes **62/62**; the shell is
        watertight, 0 boundary, 0 non-manifold, 1 body, 908 106 faces,
        295 931 mm³.  `tools/landing_gear_bay_seat_fit.py` also reports **CLEAR**
        (datum drift 0.00 mm both stations, 0.000 mm³ interference at all four
        corners, worst shim 1.14 mm against a 1.5 mm budget).

    **Carried forward, not closed by this:** the shell's spar bore **diameter** is
    still the retired 12.3 mm, not the wing's 8.3 mm — tracked separately as
    **CARGO-02** in `airframe/fuselage-mid/WBS.md` §1.1.1.2.

- [x] **`s1223_section()` scales THICKNESS ONLY (Rev S1b, 2026-08-16).** It
    previously did `scale([chord, chord * t_scale])`, which multiplies camber and
    thickness together, and its own comment conceded this was "acceptable for
    t_scale in [0.85, 1.0]" — a range `THICKNESS_SCALE_TIP` left at 1.25 and would
    have left far behind at 1.45. Uniform scaling at that factor drives S1223's
    camber from **8.12 % to 11.75 %**, i.e. a number chosen purely to fit a spar
    would have silently re-cambered a section whose whole value is its camber.
    Decomposing into camber + thickness and scaling only the thickness gives the
    **identical** section depth and the **identical** +1.17 mm of skin over the
    bore, with the camber line left exactly where Selig put it
    (`tools/wing_airfoil_variants.py`). Consequential fix: the bore-center
    expressions (`spar_tip_y()`, `spar_bore()`, cableway, Hall-cable) no longer
    multiply `midline_frac()` by the thickness scale — doing so would now lift
    each bore off the camber line it is meant to be centered on.

    **Not CFD-verified.** Tip t/c rises 13.45 % → 19.47 %, and the drag
    penalty of a 19.5 % t/c tip at Re ≈ 2.1 × 10⁵ is **not** quantified: the
    OpenFOAM study
    built for it (`tools/wing_cfd_openfoam.py`) is blocked on mesh generation and
    is committed WIP. The camber-preservation argument above does not depend on
    CFD; the absolute penalty of the thicker tip does.

- [x] **Canon-check `THICKNESS_SCALE_TIP` / `SPAR_BORE_STATION` against the
    Serenity wing silhouette — CLOSED 2026-08-25 (U8).** Carried over from the
    resolved item above, and made more pointed by the U6 re-derivation
    (`THICKNESS_SCALE_TIP` 1.45 → 1.56).

    **What was actually checked, and why not in FreeCAD against a 3D
    reference mesh.** Confirmed on disk before measuring anything:
    `docs/references/nick-henning/` holds nine `.jpg` renders (REF-CAD-002)
    and `docs/references/The_Official_Serenity_Blueprints_Reference_Pack.pdf`
    (REF-CAD-003) is a 20-page scanned blueprint set — **neither is a 3D
    mesh**. `REF-CAD-004` (misubisu Thingiverse) is the only 3D geometry in
    the reference hierarchy, and it is explicitly the **lowest**-authority
    source, already superseded as the hull/wing starting point. There is
    therefore no 3D reference geometry to import into FreeCAD and diff
    against — doing so would mean fabricating a comparison that did not
    happen. What follows is a code-level measurement of the built wing
    against a **visual** reading of REF-CAD-002/003, which is what the
    source material actually supports.

    **Built wing, measured (`tools/wing_airfoil_variants.py`, thickness-only
    decomposition, the strategy actually built per Rev S1b):**

    | Station | t/c | Camber max | x/c of max thickness |
    | --- | --- | --- | --- |
    | root (`THICKNESS_SCALE` = 1.0) | 12.14 % | 8.67 % | 19.8 % |
    | tip (`THICKNESS_SCALE_TIP` = 1.56, as-built) | **18.94 %** | 8.67 % (unchanged) | 19.8 % |

    `SPAR_BORE_STATION` = 45.15 mm = **35.0 % root chord / 48.5 % tip chord**
    (constant mm station, not a chord fraction — see the Rev S1b note above).

    **What REF-CAD-002/003 actually show, and the resulting scope of this
    check.** `nick-henning-uvdisplay-wing.jpg` (REF-CAD-002) and QMx Sheet 4
    "Dorsal Surface Plan View" (REF-CAD-003, PDF page 6) both depict
    Serenity's "wing" as a **flat, boxy nacelle pod** — vertical panel faces,
    hard chines, an aft engine housing — not a swept, thin aerodynamic
    airfoil. Canon defines **no internal cross-section, no thickness
    ratio, and no numeric spar station** for this feature; it is a
    production model/CGI asset with a load-bearing external shape only. The
    S1223 section, the 12.14 %/18.94 % t/c, and `SPAR_BORE_STATION` are all
    **this project's own aerodynamic engineering additions** to give the
    fictional shape a functioning lifting surface — they have no canon
    figure to be checked against, and this item does not claim one.

    **What canon DOES constrain, and was already fixed independent of this
    unit:** the wing **planform** — root chord 129 mm, tip chord 93 mm, zero
    LE sweep (Rev R1, 2026-06-14, table above, §1.1.2) — was derived from the
    QMx dorsal plan view and is unchanged by any of U1–U7's airfoil-section
    work. Visually cross-checking the current planform against
    `nick-henning-uvdisplay-wing.jpg`'s wing-pod silhouette and QMx Sheet 4:
    proportions (chord taper ratio ≈0.72, stub span, hard-edged root-to-pod
    transition) are consistent with both references. No delta is computed
    here because Rev R1's planform derivation predates and is outside this
    plan's scope (WING-01/SPAR-01/SPAR-02 are section/structure fixes, not a
    planform re-derivation) — this check confirms U1–U7 did not disturb it,
    which is the only claim R8 requires.

    **Delta, stated explicitly per R8/the plan's Test Scenarios (not
    omitted even though it is not a numeric mismatch):** delta on t/c and
    spar station vs. canon is **not quantifiable — zero reference figures
    exist to diff against**, which is itself the finding, not a PASS on a
    numeric tolerance. Delta on planform (the one canon-constrained
    quantity) is **0 mm / 0°** — unchanged from Rev R1 by this plan.

- [x] **U8 mating-verification pass and R9 gate sweep — CLOSED 2026-08-25.**
    Same substitution rationale as the canon-check above: this repo has no
    literal-FreeCAD numeric-verification precedent anywhere in its
    toolchain (`airframe/FreeCAD-scripts/serenity_assembly.py` is a hull-
    frame PLACEMENT script, not a clearance gate) — every other mating/
    interference check in this repo (`wing_root_deconflict.py`,
    `landing_gear_wing_clearance.py`, `cargo_bay_envelope.py`) is a
    trimesh-based numeric probe against the published STLs, and this unit
    follows that established pattern rather than introduce a new tool
    family. `wing_root_deconflict.py` is extended (this session) with an
    explicit probe for the U5 two-rod bores — previously unmodeled — using
    the same camber-midline convention as its existing bore checks; each
    rod's own fuselage-side embed span is used (not the wider main-spar
    span) so the probe doesn't read solid wall beyond a root-only rod's
    real embed as a false blockage.

    **Full R9 gate sweep, final geometry (2026-08-25):**

    | Gate | Result |
    | --- | --- |
    | `tools/wing_airfoil_integrity.py` | PASS — valid polygon, positive thickness, no `hull()` masking to check |
    | `tools/wing_internal_clearance.py` | PASS — all bores clear each other, the skin, and the wingtip pad |
    | `tools/wing_root_deconflict.py` | CLEAR — incl. new fwd/aft tie-rod bore probe, 0 mm³ blocked everywhere |
    | `tools/wing_spar_carrythrough.py` | fwd rod FOS 5.26, aft rod FOS 4.14 (both ≥ 4.0 target); thwart FOS 8.5/8.7 |
    | `tools/cargo_bay_envelope.py` | PASS — 101.6×76.2×76.2 mm payload fits (170.6×106.0×150.7 mm measured bay) |
    | servo pad/body/horn deconfliction | CLEAR (folded into `wing_root_deconflict.py` — no standalone `nacelle_servo_deconflict.py` exists in this repo; WBS.md's own prose elsewhere already notes the servo PAD probe living there) |
    | `tools/landing_gear_wing_clearance.py --proud` | CLEAR, 4/4 named checks, zero proud material — see **LG-25** (`airframe/landing-gear/WBS.md`) |
    | `tools/validate_stls.py` | 62/62 PASS, all watertight |

    All gates PASS/CLEAR against the final, published, re-merged geometry
    (not against source scripts alone, per this unit's own verification
    contract). The `--proud` diagnostic first found 12.0 mm of proud material
    at the fore bay corners (U5's new tie-rod boss standing into the LG bay's
    flange rebate footprint) — tracked and closed as **LG-25** in the same
    session, via a local boss relief (`ROD_FWD_BOSS_OD_RELIEF`), not silently
    re-closed without a note.


## §1.1.3 — Nacelles
*(root `WBS.md` §1.1.3)*


**Nacelle shells (Blender, Rev S geometry; carried fwd from Rev O — must run on host machine):**

- [x] **Rev R1 nacelle stator shells** — **investigated 2026-06-22: this item is
    STALE / superseded, not run.** `blender_nacelle_revo.py` (now at
    `airframe/blender-scripts/`, not `thingverse-serenity/` — that path is
    archived) targets Rev O 18 in-scale inputs
    (`files-hollowed-18in/s_eng_{left,right}_shell24_50mm.stl`) that no
    longer exist at that path (only archived copies remain, at
    `archives/stl/`). The current Rev R1 design integrates the 11-fin stator
    as its own separate printed sleeve, `edf_stator_sleeve.scad` →
    `edf_stator_sleeve.stl` (already in the Makefile's `NACELLE_STLS` list
    and already published in `airframe/stls/nacelles/`) — confirmed
    up to date by re-rendering and vertex-diffing against the published
    file (2592/2592 verts, identical). **Pre-existing finding, not caused by
    today's changes:** `edf_stator_sleeve.stl` is not 2-manifold (OpenSCAD
    itself warns "may not be a valid 2-manifold" on render) — logged here
    per CLAUDE.md's mesh-verification-finding requirement.

    **CLOSED 2026-08-25** — surfaced again as "The mesh data structure has
    some defects" (5 objects, ×2 dialogs each in the FreeCAD GUI = 10) when
    reopening `airframe/freecad/assembly/SerenityAssembly.FCStd` (the file
    still opened underneath the warnings — confirmed headless via
    `freecadcmd` and with `Gui` active under `xvfb-run`, all 34 view
    providers created — but the dialogs are a bad user experience and the
    defect is real, not cosmetic). Root cause, per-body: `edf_stator_sleeve.
    stl` and `edf_aft_spider_sleeve.stl` each carry the main sleeve body plus
    3-4 small keying-tab bodies that touch it at coincident vertices (min
    distance 0.0, confirmed) but were never welded into the same shell by
    OpenSCAD's STL export, leaving locally non-manifold/overlapping facets
    at the seams. Fixed by a `manifold3d` boolean union of the mesh's own
    split bodies (`Manifold.__add__`, the same primitive
    `merge_cargo_interior.py` already uses throughout) — this is a real
    topology fix, not a masking one: it measurably dropped 12/12 duplicate
    seam facets (stator 6490→6478, aft sleeve 2748→2736) and both files are
    now `trimesh`-watertight overall (each was already watertight per body;
    the whole file was not). The tabs remain separate solids after the fix
    (still 5/4 bodies under `mesh.split()`) — by design, not a residual
    defect: manifold3d's own validity check is on the whole set, not on
    single-body connectivity. `airframe/stls/fuselage/dorsal_antenna_fin.stl`
    (unrelated part, same symptom) is fixed alongside — see
    `dorsal_antenna_fin.stl — MESH FIX 2026-08-25` below.

##### 1.1.3.1 *Nozzle*

- **Servo drive (2026-09-28) — per-nacelle servo scheduled on measured tilt** (owner decision;
  `docs/NOZZLE_DRIVE_TRADE.md` "DECISION AMENDMENT — servo drive (2026-09-28)"; plan
  `docs/plans/2026-09-28-001-feat-nacelle-nozzle-servo-drive-plan.md`; ideation
  `docs/ideation/2026-09-28-nozzle-servo-actuation-ideation.html`). Supersedes the Rev S2 passive
  drive below. Analysis by Claude (Claude Opus 5.5, Anthropic) under the author's direction.
    - [x] **Decision recorded and passive drive retired (plan U1)** — trade-doc amendment,
        `airframe/AGENTS.md` requirement reworded ("scheduled on measured nacelle tilt",
        105 % from 90° to 135°, fail to 105 %), sync-gear/pushrod SCADs + gear-compare WIP
        archived, Makefile targets and overlay §6 retired.
    - [x] **[OPEN — IMPLEMENT] Servo linkage + schedule tool (plan U2)** —
        **CLOSED 2026-12-14 (Theme N sweep, group B):** superseded by the 64 mm nozzle drive (KST CM07, F1-B bellcrank; `tools/nozzle64_f1_drive.py`, `tools/nozzle_servo_linkage_64.py`).
        `tools/nozzle_servo_linkage.py`: ring angle vs servo angle, spring/servo margins, and a
        tilt→ring→PWM table held flat from 90° to 135°.
    - [x] **[OPEN — IMPLEMENT] Ring stops, spring seat, full-stroke slotted pull ear (plan U3)**
        **CLOSED 2026-12-14 (Theme N sweep, group B):** superseded: the 50 mm iris is retired; the 64 mm ring (`nacelle_nozzle_iris_64mm.scad`) carries its own stops, spring groove and drive.
        in `nacelle_nozzle_iris.scad`.
    - [x] **[OPEN — IMPLEMENT] Servo mount, pod pocket, flush cover + fit check (plan U4)** —
        **CLOSED 2026-12-14 (Theme N sweep, group B):** superseded: BMS-101DMG replaced by the KST CM07 (D-SV-1); pocket and cover built under F1 (NAC-64-SERVO-COVER).
        BMS-101DMG (8 mm case) forward of the ring inside the canonical shell; faired blister
        only with owner sign-off.
    - [x] **[OPEN — DECISION D-NZ-1] Gateway variant (plan U6)** — V1: the AK7455 encoder lane's
        **CLOSED 2026-12-14 (Theme N sweep, group B):** decided V2 by the owner 2026-10-03; tracked as NAC-64-GW-V2.
        spare `FLEX_PWM_IO`. V2: a dedicated N_STACKS=1 gateway. Mounting, wiring, weight and
        CG are compared in `docs/NACELLE_NOZZLE_SERVO_SPEC.md` (to be written).
    - [x] **[OPEN — IMPLEMENT] BOM + REFERENCES (plan U7)** — `SERVO-NOZZLE`, spring, pull link,
        **CLOSED 2026-12-14 (Theme N sweep, group B):** superseded: BOM carries SERVO-KST-CM07 and its #1-72 screws, nut plates and tab; PUSHROD-BALL-M3 and PRINT-PUSHROD-CRANK are quantity 0. BALLSTUD-M3 stays (iris ball stud, held at M3 by the owner, NAC-64-SAE). F_NOZ fusing is NAC-64-SERVO-RAIL.
        mount, `FUSE-F_NOZ`, `SW-F_NOZ`, contingent level shifter. Retire `PUSHROD-BALL-M3`,
        `BALLSTUD-M3`, `PRINT-PUSHROD-CRANK`.
    - [ ] **[OPEN — BENCH] Servo-drive verification (plan U8)**:
        - flap hinge moment at the lever ear (fan off and at hover);
        - servo sweep and µs map;
        - BMS-101DMG at 6 V, and 3.3 V PWM input;
        - stall current, to size `F_NOZ`;
        - spring rate;
        - **fail-open with the servo unpowered and with it seized at 75/90/105 %** (stop
          condition);
        - signal-loss behaviour;
        - cruise penalty at 105 %, and debounce/re-arm tuning.
    - [x] **[OPEN — FOLLOW-UP] `airframe/FreeCAD-scripts/Makefile` still has a rule for the
        **CLOSED 2026-12-14 (Theme N sweep, group A):** the rule is already gone; `make -n stls` runs clean.
        deleted `wing_nacelle_pylon_revo.scad`** (found 2026-09-28; pre-existing, unrelated).
        `make -n` stops on it.

- **Rev S3 (2026-08-09) — flap SHINGLE implemented (master/seal)** (user decision
  2026-08-09; found by CI "STL Validation", not by inspection).
    - [x] **Root cause** — `N_FLAPS` 8 × `FLAP_SPAN_DEG` 50° = 400° of arc on a
        360° circle, i.e. the deliberate 5° inter-flap overlap documented since
        Rev R2. But every flap was carved from the SAME radial band
        (`R_HINGE−FLAP_THICKNESS`..`R_HINGE`) at the same radius, so that overlap
        was a solid INTERPENETRATION, not a lap joint — physically unbuildable.
        Adjacent flaps therefore shared exactly coincident cylindrical surfaces,
        which exported as edges belonging to four facets (17 on the closed asm,
        12 on the open). `trimesh` reported the mesh non-watertight AND
        `mesh.split()` returned **zero** bodies, so the multi-body fallback in
        `tools/validate_stls.py` could not rescue it either. Confirmed in source,
        not inferred: re-rendering the committed SCAD reproduced the published
        mesh face-for-face (25 716).
    - [x] **Fix** — alternate flaps are now SEAL flaps lapped
        `FLAP_SHINGLE_GAP` = 0.2 mm (0.008 in) radially OUTBOARD of the MASTER
        flaps, closing the gap between adjacent masters from outside. Principle
        per REFERENCES.md **[REF-CAD-005]** (US 4,128,208, GE, expired). Both
        types keep an identical clevis on the hinge line, so all 8 still pivot on
        the same `R_HINGE` circle and straddle the same UNMODIFIED hinge bosses —
        housing, throat, ring and cam untouched.
    - [x] **Kinematics preserved** — the master band is unchanged, so
        `exit_r(φ) = R_HINGE − FLAP_LENGTH·sin φ` and the 75 %/105 % bore targets
        are numerically unaffected. Verified against the mesh: flow-boundary min
        radius 16.311 mm (0.642 in) and overall max radius 35.600 mm (1.402 in)
        identical before and after; the print-ready master STL renders
        byte-identical geometry (1 702 facets, 2 636.5722 mm³).
    - [x] **`FLAP_PHI` exposed** so each published assembly STL is reproducible
        from source instead of by hand-editing the tilt.
    - [x] **5° variant DISCARDED** (user 2026-08-09) —
        `nacelle_nozzle_iris-closed-5deg.stl` was an earlier, abandoned attempt at
        shingling the petals, exported from a source revision no longer in the
        tree (rendering the current file at φ = 5° reproduced neither its facet
        count nor its volume). Superseded by this revision; file deleted.
    - [x] **BOM/print split** — `PRINT-NACELLE-FLAP` (16) →
        `PRINT-NACELLE-FLAP-MASTER` (8) + `PRINT-NACELLE-FLAP-SEAL` (8), i.e.
        4 + 4 per nozzle. New print part `nacelle_nozzle_flap_seal.stl`. Masses
        re-measured from the rendered solids (master 2.637 cm³ → 3.4 g, seal
        2.874 cm³ → 3.7 g at 1.27 g/cm³ PETG); at 2.5 mm wall with 3 × 0.4 mm
        perimeters the section is effectively solid, so the previous 2 g/flap
        figure was an under-estimate.
    - [x] **[OPEN — VERIFY] Mass/CG impact of the shingle.** Flap-set mass rises
        **CLOSED 2026-12-14 (Theme N sweep, group B):** superseded by the 64 mm roll-up (`tools/nacelle_mass_cg_64.py`): flaps 0.115 in, pivot re-converged 2026-12-13 (residual +0.03 mm).
        32.0 g → 56.8 g (1.13 oz → 2.00 oz), i.e. **+24.8 g (+0.87 oz) total,
        +12.4 g (+0.44 oz) per nacelle**, all of it aft of and outboard of the
        tilt pivot. Re-check the Rev S2 CG band (≈109–112 mm) and the tilt-servo
        torque margin against this before flight — see §1.1.3 "VERIFY Rev S2 CG".
    - [x] **[OPEN — VERIFY] Seal-flap aerodynamic step.** The seal sits 0.2 mm
        **CLOSED 2026-12-14 (Theme N sweep, ESTIMATE; ENGINEERING REVIEW REQUIRED):** flat-plate turbulent BL at the hover bore velocity 76.8 m/s, x 0.20 m: delta about 4.7 mm, u_tau 3.3 m/s, so the 0.2 mm step is h/delta 0.04, h+ about 44 (not hydraulically smooth, but small), and its edges run streamwise. Upper bound treating all 16 seal edges (8 seals x 2 x 46.6 mm) as transverse steps with a step drag coefficient 0.2 (ASSUMED, Hoerner-type value, not cited): 0.11 N (0.024 lbf) per nacelle, <= 0.26 % of the nacelle's 41.8 N. Accepted as negligible; no scarfed seal needed. A bench check stays optional.
        proud of the masters' outer surface, so the flow boundary is no longer a
        single continuous cone: masters bound it over 4 × 50° of arc, seals over
        the intervening gaps at +2.7 mm radius. Confirm the residual step is
        acceptable for the "smooth, low-turbulence exit" goal by bench/CFD before
        flight; if not, the alternative is a scarfed (tapering-thickness) seal.
    - [x] **CLOSED 2026-08-25 — the FreeCAD assembly and its Makefile were
        importing the pre-Rev-S3 `nacelle_nozzle_iris.stl`** (2026-07-19, single
        combined render, `FLAP_PHI` not yet exposed — predates this shingle fix
        by three weeks), found while wiring per-side nozzle petal state to
        `airframe/FreeCAD-scripts/serenity_assembly.py`'s new nacelle-tilt
        config. `airframe/FreeCAD-scripts/Makefile` built only that stale
        target and never built `nacelle_nozzle_flap_seal.stl` at all.
        Fixed: the assembly now imports `nacelle_nozzle_iris-closed.stl`
        (petals shut, `FLAP_PHI = PHI_CLOSED`) for a 0°-tilt nacelle and
        `nacelle_nozzle_iris-open.stl` (petals full open, `FLAP_PHI =
        PHI_OPEN`) for 90°, picked by threshold — not a continuous
        interpolation; an intermediate tilt would need a fresh `openscad`
        render at a computed `FLAP_PHI`, which this script does not invoke.
        Both committed STLs re-verified byte-identical (face count + volume)
        against a fresh render from the current SCAD. Makefile gained rules
        for `-closed.stl`/`-open.stl`/`nacelle_nozzle_flap_seal.stl` and
        dropped the stale bare-name target.
        **Not fixed, flagged for follow-up:**
        `airframe/blender-scripts/serenity_render_views.py` still references
        the stale bare `nacelle_nozzle_iris.stl` for its overview-image
        pipeline (a different, non-FreeCAD tool) — untouched here since it
        was out of scope for the tilt-config task that surfaced this.

- **Rev S2 (2026-07-18) — Option B pushrod drive adopted** (user decision;
  `docs/NOZZLE_DRIVE_TRADE.md`). Supersedes the Rev S1 internal-ring gear drive.
    - [x] **Rev S2 bug fix** — corrected the `TAB_X`/`TAB_Z` follower-offset SIGN
        error that parked all 8 flap follower pins in the exhaust jet (pin_r
        20–24, aft of the throat) where they also could not reach the ring cam;
        restored to pin_r 31→35, bore smooth *(committed 9513086)*.
    - [x] **Cam-only unison ring** — deleted the internal ring gear; ring is now
        a plain cam disc with one pushrod lever ear. Ring Ø74→Ø66, housing
        Ø82→Ø71; follower band pulled to pin_r 29→31; drive-pinion throat relief
        removed *(nacelle_nozzle_iris.scad Rev S2)*.
    - [x] **Rev S2b — flaps doubled** 20→40 mm (user direction): swing arc halved
        (PHI 1.79→12.64° vs 3.58→25.94°); bore stays clean, exit continuous.
    - [x] **Housing aft taper** (Stage 2) toward the cowl mold line; binding
        envelope is now the hinge bosses (≈Ø69.4), not the ring.
    - [x] **Pushrod drive part** (Stage 3) — `nacelle_nozzle_pushrod.scad`
        (spar crank + COTS ball-link pushrod); Makefile target added.
    - [x] **Gear train archived** (Stage 4) — sector gear, Pinion A, bevel pair,
        bevel housing, drive pinion (+STLs) → `airframe/archive/`; Makefile,
        PROJECT_INDEX/ARCHIVE_INDEX, serenity_assembly.py updated.
    - [x] **Pod pocket** grown `NOZZLE_RING_OD` 65→72 to seat the Ø71 housing.
    - [x] **[CLOSED 2026-09-28 — NO-GO confirmed; superseded by the servo drive, owner decision 2026-09-28 — `docs/NOZZLE_DRIVE_TRADE.md` "DECISION AMENDMENT — servo drive (2026-09-28)"] Spatial RSSR linkage synthesis.**
        `tools/nozzle_linkage_check.py --search-dimensions` (2026-09-09)
        exhaustively swept CRANK_R 8.5–28 mm × PUSHROD_LEN 58–90 mm × 24 crank
        mounting phases × 8 spar mounting stations (336 combinations) and
        found **zero** that are both reachable and monotonic across the full
        0→90° tilt sweep. As-drawn (CRANK_R=8.5, PUSHROD_LEN=45) fails
        outright. **This independently re-confirms a defect the trade study
        already caught**: `docs/NOZZLE_DRIVE_TRADE.md` "DECISION AMENDMENT —
        hybrid A+B adopted (2026-07-19)" records that the pure spar-crank is
        kinematically INVALID because **the tilt spar is keyed to the nacelle**
        — a crank clamped to it shares the nacelle's rotating frame with the
        unison ring, so the two swing together with *zero relative motion* and
        the pushrod never strokes the ring. No choice of CRANK_R/PUSHROD_LEN
        can fix that, which is exactly why the sweep came back empty.
        `nacelle_nozzle_pushrod.scad` is therefore a **stale implementation of
        a superseded decision**. The adopted replacement (below) is not a new
        trade — it is already decided; do NOT reopen the trade study.
    - [x] **[CLOSED 2026-09-28 — NOT IMPLEMENTED, superseded by the servo drive, owner decision 2026-09-28 — `docs/NOZZLE_DRIVE_TRADE.md` "DECISION AMENDMENT — servo drive (2026-09-28)"] Adopted nozzle drive: wing-fixed sun + nacelle
        pinion + geared bellcrank** (`docs/NOZZLE_DRIVE_TRADE.md` amendment,
        2026-07-19). A gear fixed coaxial with the spar at the **wing tip**
        (non-tilting datum) meshes a nacelle-mounted **pinion**; as the nacelle
        tilts θ the fixed-sun/planet pair spins the pinion by θ·(N_sun/N_pinion)
        *relative to the nacelle*, restoring the relative motion the spar-crank
        lacked. At **1:1** the crank(8.5)→pushrod→cam-ring-lever(32) geometry is
        reused unchanged.
    - [x] **Linkage geometry SOLVED and verified — 2026-09-09.** The
        amendment's open kinematic parameters are now closed, and
        `tools/nozzle_linkage_check.py` (reworked to model the adopted
        nacelle-frame architecture; the superseded spar-crank model is retained
        behind `--model spar-crank-superseded` as the negative-result record)
        **passes on its default run**:
        | parameter | value | note |
        |---|---|---|
        | `CRANK_R` | 8.5 mm | **unchanged**, as the amendment predicted |
        | `CRANK_PHASE` | **206.0°** | new — crank clocking on the pinion at zero tilt |
        | `PUSHROD_LEN` | 45 → **48.0 mm** | COTS turnbuckle-adjustable rod: a spec change, not new hardware |
        | `RING_LEVER_AZ` | 22.5 → **157.5°** | inboard flap gap (gaps at 22.5 + k·45) |
        Verified over a 0→90° sweep at 1° steps: ring stroke **23.816°** vs the
        23.75° target (0.3 % error); **ψ(0) = −0.36°**, so the ring cam needs
        **no re-clocking**; **monotonic** throughout (no toggle/dead point);
        transmission angle 88.1–103.8°, worst-case min(TA, 180−TA) = **76.2°**,
        far above the ≥40–45° rule of thumb. Iris re-renders `Simple: yes`.
        Also corrected `port_tilt_spar_assembly.scad` `PIVOT_ZLOC` 111.5 →
        **107.5** (was stale against `nacelle_pod_50mm_tandem.scad:437`).
    - [x] **[CLOSED 2026-09-28 — superseded by the servo drive, owner decision 2026-09-28 — `docs/NOZZLE_DRIVE_TRADE.md` "DECISION AMENDMENT — servo drive (2026-09-28)"; `nacelle_nozzle_pushrod.scad` archived] Re-hub `spar_crank()` onto the pinion.** The linkage
        *numbers* are closed but the *part* is not printable as-is: it is still
        drawn as the Ø8 tilt-spar clamp. Needs (a) the Ø8.2 bore + Ø16 clamp hub
        replaced with a hub suited to the pinion shaft — shaft Ø, retention
        method, and whether it co-prints with the pinion are all unchosen, and
        the hub OD must clear the sun's pitch Ø26 at CD 26 — and (b) the arm
        clocked to `CRANK_PHASE` = 206°, since as drawn it is an unclocked
        local +Z arm. Carries a matching TODO/VERIFY in the SCAD module.
    - [x] **Sun/pinion gear teeth SIZED 2026-09-10 — datum-independent, carries
        over to any datum choice.** 1:1 pair, **module 0.8** (deliberately matches
        the existing tilt-drivetrain module: wing 14T pinion, trunnion 50T ring
        WA-R8, fuselage 38T/38T — no second module introduced), **33T**, PD 26.4,
        tip Ø28.0, root Ø24.4, 20° full depth, no profile shift (33T ≫ the 17T
        undercut floor), face 4.0 mm. Root Ø24.4 clears a Ø20.6 spar bore with
        1.9 mm rim (2.4 × m). Lewis bending at a generous 20 N rod force =
        10.94 MPa → FOS **7.04** vs 77 MPa (REF-MAT-002 Tbl 4, ASTM D790
        flexural, the correct test type) and **4.43** vs the conservative
        48.41 MPa proxy (REF-MAT-001); teeth are not governing on any candidate
        allowable. Backlash 0.15 mm cut into tooth thickness (not opened at the
        centre distance, which the linkage pins); 0.4 mm first-layer chamfer
        against elephant-foot. Print flat, gear axis vertical, so tooth bending
        runs in-plane. **Note:** this repo has no orientation-specific or
        interlayer CF-PETG allowable and the bearing allowable is "requires
        verification" — do not re-label either figure.
    - [x] **[CLOSED 2026-09-28 — owner decision: datum reopened; no wing-fixed home exists inside the tip
        airfoil, so the passive drive was retired for the servo drive] The
        KTD3 sync-gear datum does not package in the Rev T4 joint.** Full
        numbers and the lever-by-lever analysis are written up in
        `docs/NOZZLE_DRIVE_TRADE.md` § "PACKAGING BLOCKER — the KTD3 datum does
        not fit (2026-09-10)". Summary: the joint has **+0.0 mm axial margin in
        hand** (the OI-8 comment's "1.0 mm" was stale and was corrected
        2026-09-10); the 13.5 mm spar stub is fully consumed and terminates
        hard against the stator sleeve, so there is **zero** fixed-frame space
        for a coaxial fixed sun. Lever (a), recovering stub to the "duct bound"
        26.0, is worth **0.0 mm** — that bound was taken against the Ø50 EDF
        bore ignoring the sleeve, and reaching it would leave 1.0 mm of a 2.5 mm
        sleeve wall on the Ø50 flow boundary (R6 invariant, ID cannot move).
        Single-bearing is barred by OI-8's span argument. So honouring KTD3
        costs **either a flux re-validation (AK7455 10–70 mT window) or a
        wing-geometry change**. Choose: spend flux, spend wing geometry, or
        reopen the datum — the linkage solve, gear sizing and print work above
        are all datum-independent and carry over, so reopening is cheap.
    - [x] **[CLOSED 2026-09-28 — ARCHIVED to `archives/airframe-archives/archive/openscad/nacelles/`; superseded by the servo drive, owner decision 2026-09-28 — `docs/NOZZLE_DRIVE_TRADE.md` "DECISION AMENDMENT — servo drive (2026-09-28)"] `nacelle_nozzle_sync_gears.scad`.**
        The gear pair and the integral pinion+crank are authored and render
        manifold (sun 3741 facets, pinion 7279, both `Simple: yes`), but the
        **sun's bore and mounting are built to the superseded 2026-07-19
        wing-tip datum** (Ø8.4 bore for a rotating Ø8 spar) and are wrong under
        Rev T1's fixed Ø20 spar. Committed for the reusable half only. Fix
        depends entirely on the blocked decision above.
    - [x] **[CLOSED 2026-09-28 — superseded by the servo drive, owner decision 2026-09-28 — `docs/NOZZLE_DRIVE_TRADE.md` "DECISION AMENDMENT — servo drive (2026-09-28)"; the servo drive's own link clearance is plan U4] Pushrod clearance/interference check.** The linkage checker
        is kinematics-only by design; it does not verify the rod clears the cowl
        skin, the ESC bays, or the flap sweep across the full tilt range.
    - [x] **Re-bake the pod shells** — DONE 2026-08-31 (Rev S4). Both
        `nacelle_port_revs.stl` and `nacelle_stbd_revs.stl` re-rendered from
        current source and re-baked with `tools/bake_hull_frame.py`; the Ø72
        nozzle pocket, the Rev S1c harness changes and the whole Rev S4 trunnion
        rework are now in the published meshes. The published files had been
        stale since 2026-07-21. Both are watertight single bodies.
    - [x] **Housing outer-wall ovalization — CLOSED 2026-09-09 (plan 005 R4).**
        `tools/nacelle_housing_profile.py` station-samples the canonical shell
        (reusing `serenity_assembly.py`'s `R_BAKE`/`T_BAKE["port"]` part-local
        → hull transform) and the outer wall now tracks it: **0 proud
        violations** across 768 outer-wall samples (16 axial × 48 azimuthal),
        worst-case margin 0.5 mm at z=0.
    - [x] **[CLOSED 2026-09-28 — ACCEPTED RESIDUAL per plan 005 R7, not fixable by boss sizing] Hinge
        bosses remain proud of the canonical shell.** Wall trimmed Rev T5b
        2.5 mm/side → 1.5 mm/side (the minimum this repo's FDM practice treats
        as reliable, ≥3 perimeters at 0.4 mm nozzle), cutting the worst-case
        overshoot from 6.1 mm to **4.1 mm** — but it cannot reach zero: the
        boss's inner-fusion geometry holds its inner edge fixed at
        `R_HINGE - 1.0` regardless of wall thickness, so even a notional
        **zero-wall** bore (`HINGE_BOSS_OD = HINGE_BORE_D` = 3.2 mm) still
        reaches outer edge 29.7 mm, which already exceeds the canonical
        shell's ~28.55 mm worst-case radius at this station by 1.15 mm.
        `R_HINGE` = 27.5 mm is fixed by the flap kinematics (R2 invariant,
        changing it ripples through the whole nozzle) and itself leaves only
        ~1.05 mm clearance to the canonical mould line at this axial station.
        **Accepted per plan 005 R7**: this is a genuine hinge-circle-vs-
        mould-line geometric conflict, not an under-sized boss. Do not shrink
        the wall further chasing an unreachable zero.
    - [x] **[CLOSED 2026-09-28 — superseded by the servo drive, owner decision 2026-09-28 — `docs/NOZZLE_DRIVE_TRADE.md` "DECISION AMENDMENT — servo drive (2026-09-28)"; the assembly has placed no spar crank since 2026-07-20] Spar-crank placement** in serenity_assembly.py was first-pass
        (Y=0, Z=PIVOT_Z, X-axis clamp); confirm clock angle + pushrod routing.
    - [x] **[CLOSED 2026-09-28 — ARCHIVED] User WIP** `gear_option_compare.scad` / `gear_shell_compare.scad`
        `use<>` the now-archived gear SCADs. `gear_option_compare.scad` moved to
        `archives/airframe-archives/archive/openscad/nacelles/`; `gear_shell_compare.scad` no longer
        exists in the tree.

- [x] **nacelle_nozzle_iris.stl** — `openscad -o ... serenity/stl/nacelle_nozzle_iris.scad`
    *(rendered 2026-06-22)* — Rev R1 50 mm iris: full-circle M=1.0 ring gear
    (72T, R=36mm pitch, replaces the old partial rack), outer housing,
    8-petal geometry sized to hit 75%→105% of the 50 mm bore (18.75→26.25 mm
    tip radius) across the -5°/140° nacelle tilt range. The file's default
    render was switched from the ring-only single part to the assembly
    preview (housing + ring + 8 petals at closed position), matching what
    `serenity_assembly.py` already expected to import. Mesh-verified: 8 of
    9 split bodies fully watertight; 1 non-manifold edge (of 26,381 total)
    where adjacent petals' designed 5° angular overlap touches at the
    closed position — cosmetic/assembly-preview only (this file is not the
    print source for the ring/housing/petals, which print as separate parts
    pulled from the same SCAD modules or, for the petal, from
    `blender_nozzle_gen.py`'s `nacelle_nozzle_petal.stl`); not pursued
    further here. `IDLER_SLOT_ANG` updated 0° → 50.9° to match the resolved
    idler shaft position (see §1.1.3.3).
- [x] **nacelle_nozzle_idler.stl** + **nacelle_nozzle_idler_bracket.stl**
    *(NEW component, rendered 2026-06-22)* — compound idler gear (Idler-In
    44T/R=22mm meshes Crown Pinion; Idler-Out 15T/R=7.5mm meshes the nozzle
    ring gear) plus its two-boss mounting bracket, each now a separate STL.
    Resolves the Crown-Pinion-to-ring radius mismatch (§1.1.3.3). Both
    mesh-verified fully watertight. `nacelle_nozzle_idler.scad`'s render
    selector changed from comment-toggle to a `RENDER_PART` `-D` string
    param ("gear" | "bracket"), matching the wings' `RENDER_SIDE` convention,
    and wired into the Makefile.
- [x] **Rebuild petals using the BamJr variable nozzle [REF-CAD-001] as a guide,
    using the gear train already developed** *(done 2026-07-04)* — the Rev R2
    redesign in `nacelle_nozzle_iris.scad` already implements the smooth conical
    exit (8 overlapping tangential-hinge flaps driven by the 72T unison ring gear
    via a spiral face-cam, reusing the Crown-Pinion→idler→ring train unchanged).
    This pass: (1) cited the BamJr "Variable-area EDF nozzle" reference
    (Thingiverse Thing 2991269, CC BY 4.0) — added to `REFERENCES.md` as
    **REF-CAD-001** and cited in the iris SCAD header, replacing the placeholder
    `[REF xxx]`; (2) numerically verified the 75 %/105 % kinematics
    (exit_r = R_HINGE − FLAP_LENGTH·sin φ → φ_closed = 25.94° at 18.75 mm = 75 %
    bore, φ_open = 3.58° at 26.25 mm = 105 % bore); (3) added a `RENDER_PART`
    (`throat` | `ring` | `flap` | `asm`) selector and Makefile rules, and rendered
    the print-ready **`nacelle_nozzle_throat.stl`**, **`nacelle_nozzle_ring.stl`**,
    **`nacelle_nozzle_flap.stl`** — all mesh-verified fully watertight (1 body
    each); (4) archived the superseded flat blender petal
    `nacelle_nozzle_petal.stl`.  *(Piano-wire loose end RECONCILED to Rev S
    2026-07-04: removed the retired 0.8 mm iris link-ring everywhere active —
    `bom_revS.csv` `PIANO-WIRE-0.8` dropped and replaced by `PIN-3X18` (3×18 mm
    tangential hinge, ×16) + new `PIN-2X4` (2×4 mm spiral-cam follower, ×16);
    `PRINT-NACELLE-PETAL`→`PRINT-NACELLE-FLAP`, `PRINT-NACELLE-RING` updated to the
    72T unison ring gear, and `PRINT-NACELLE-THROAT` / `-IDLER` / `-IDLER-BKT` added;
    Crown-Pinion note updated; `gen_piano_wire_ring` + its placeholder STL +
    `serenity_placeholders_assembly.py` entry + `PROJECT_INDEX` line + the
    `components_overview.svg` / `build_guide_08_nozzle_gear.svg` / `serenity-rev-r.jsx`
    strings all updated to the Rev S spiral-cam drive.)*

##### 1.1.3.2 *Tilt Gear Train*

    **Rev S gear train (OpenSCAD — all 5 parts, M=1.0; carried fwd from Rev O):**

- [x] **nacelle_sector_gear.stl** — `openscad -o ... serenity/stl/nacelle_sector_gear.scad`
    *(rendered 2026-06-22)* — Rev R1.1: R=22mm, **58T, ≈151.3° arc** (was
    38T/≈99.1°, grown to cover the widened -5°/140° mechanical tilt range);
    fixed to tilt bracket. Mesh-verified fully watertight.
- [x] **nacelle_pinion.stl** — spec: N=12T, D-bore shaft (×4 total: drive
    pinion + crown pinion per nacelle, identical part). 2026-06-22 change
    was comment-only (Stage 3 ratio/mating-interface text); re-rendered to a
    scratch file and diffed vertex-for-vertex against the published STL —
    confirmed byte-identical geometry, so the published STL was left as-is.
- [x] **nacelle_bevel_pair.stl** — `openscad -o airframe/stls/nacelles/nozzles/nacelle_bevel_pair.stl airframe/openscad/nacelles/nacelle_bevel_pair.scad`
    *(re-rendered 2026-07-04)* — Spec: N=14T, 45° pitch cone, 1:1, 90° axis
    redirect. No spec change; the published STL (2026-06-09) predated the
    2026-06-11 SCAD edit, so it was re-rendered from current source. Mesh-verified
    fully watertight (1 body, winding-consistent).
- [x] **nacelle_bevel_housing.stl** — `openscad -o airframe/stls/nacelles/nozzles/nacelle_bevel_housing.stl airframe/openscad/nacelles/nacelle_bevel_housing.scad`
    *(re-rendered 2026-07-04)* — Spec: CF-PETG, 24×14×20 mm housing block. No spec
    change; re-rendered from current source (same stale-STL reason as the pair).
    Mesh-verified watertight (4 separate solids — housing block + bearing bosses —
    all winding-consistent).

##### 1.1.3.3 *FreeCAD Hull-Frame Placement (gear train, nozzle, sleeves)*

- [x] **Map all nacelle-internal mechanism components to hull frame for both port
    and stbd, in `airframe/FreeCAD-scripts/serenity_assembly.py`** *(done, 2026-06-21)*
    — added `R_BAKE` / `T_BAKE` / `PYLON_SIDE` constants and a `nacelle_rows()`
    composition helper (`T_hull = T_nacelle_bake ∘ T_subcomponent_local`, derived
    by hand-expanding the shared nacelle bake quaternion); placed via
    `transform_mesh()` (VERIFY tier, not `place_mesh()`) for both sides:
    Stator Sleeve, Aft Spider Sleeve, Drive Pinion A, Crown Pinion, Bevel
    Housing, Bevel Pair, Sector Gear, Nozzle Iris, and Tip Cap.
- [x] **Fix `crown_pinion_boss()` in `nacelle_pod_50mm_tandem.scad`** *(fixed
    2026-06-22)* — it copied `pinion_a_boss()`'s `rotate([0,90,0])` X-axis-bore
    pattern verbatim, but both `nacelle_pinion.scad` and
    `nacelle_bevel_housing.scad` independently document the Crown Pinion as
    Z-axis/longitudinal (no rotation). Removed the rotation; `cylinder()`'s
    default Z-axis extrusion is now the boss's bore axis, matching the
    FreeCAD placement (which already used the documented-correct identity
    rotation) and both other files' documentation.
- [x] **Resolve the unresolved Crown-Pinion-to-rack mesh radius in
    `nacelle_nozzle_iris.scad`** *(resolved 2026-06-22)* — an author
    scratch-pad had computed four candidate radii (28/37/31/38 mm) and ended
    mid-thought ("Wait —") with none ever chosen. Root cause: the Crown
    Pinion's hull-frame Y-offset is fixed at 28 mm (shaft-conduit continuity
    through the bevel pair, shared with Pinion A), but the nozzle ring's
    required pitch radius (36 mm, sized for the petal/hinge geometry) is
    incompatible with a direct mesh at that offset. **Fix: added a compound
    idler gear stage** (`nacelle_nozzle_idler.scad`, new file) between the
    Crown Pinion and the nozzle ring — Idler-In (44T, R=22mm) meshes the
    Crown Pinion at the fixed 28.1 mm center distance; Idler-Out (15T,
    R=7.5mm) meshes the new full-circle ring gear (72T, R=36mm) at a
    43.6 mm center distance. A valid idler-shaft position exists per the
    triangle inequality (|28.1-43.6|=15.5mm ≤ 28mm ≤ 28.1+43.6=71.7mm).
    Also replaced the old partial rack with a full-circle ring gear,
    eliminating the arc-coverage sizing problem entirely. Also fixed a
    latent bug found during the rework: `LINK_HOLE_R` (28 mm) exceeded
    `PETAL_LENGTH` (18 mm) — the piano-wire link hole was off the physical
    end of the petal; corrected to `LINK_HOLE_R=16mm`, `PETAL_LENGTH=20mm`.
    Updated `nacelle_pinion.scad`'s Stage 3 ratio derivation and mating
    tables to match.
- [x] **Render updated/new gear-train STLs** *(done 2026-06-22, openscad +
    trimesh now available)* — `nacelle_nozzle_iris.scad`, `nacelle_sector_gear.scad`,
    and the new `nacelle_nozzle_idler.scad` (both parts) all rendered; see
    §1.1.3.1/§1.1.3.2 above.
- [x] **Mesh-verify the regenerated nacelle gear-train STLs** *(done
    2026-06-22)* — `nacelle_nozzle_idler.stl`, `nacelle_nozzle_idler_bracket.stl`,
    and `nacelle_sector_gear.stl` are all fully watertight (single connected
    solid each). `nacelle_nozzle_iris.stl` (assembly-preview render) has one
    non-manifold edge out of 26,381 from the petals' designed overlap —
    see §1.1.3.1 finding above; not a print-file defect.
- [x] **Idler angular position about the nozzle axis** *(resolved
    2026-06-22)* — solved the two simultaneous center-distance constraints
    (28.1 mm from Crown Pinion at local (X=0, Y=PINION_A_Y=28); 43.6 mm
    from the nozzle/ring axis (0,0)): shaft position (X=+27.485, Y=33.846),
    i.e. 50.92° from the local +X axis (rounded to 50.9°). The other valid
    mirror solution is 129.08° at X=-27.485 — +X chosen arbitrarily (nothing
    else occupies that sector at this Z station). `IDLER_SLOT_ANG` in
    `nacelle_nozzle_iris.scad` updated to match; idler + bracket placed in
    `serenity_assembly.py` at this (X, Y).
- [x] **idler axial mesh-band mismatch — RESOLVED 2026-07-04** (user decision:
    offset the Crown Pinion, accounting for CG).  The idler's two gear sections
    are 10 mm apart axially (Idler-In band center at local Z=6, Idler-Out at
    Z=16), but Crown Pinion and the Nozzle Ring both sat at the same station
    (`CROWN_Z = NOZZLE_RING_Z = 166.25`), 0 mm apart — unmeshable by one idler
    shaft.  **Fix:** decoupled the two and moved the Crown Pinion 10 mm toward the
    intake — `CROWN_Z = NOZZLE_RING_Z − 10 = 156.25` (`nacelle_pod_50mm_tandem.scad`)
    — so the targets are now 10 mm apart, matching the idler band spacing.  The
    idler + bracket are placed in `serenity_assembly.py` at `Z = CROWN_Z − 6` (real
    Z, no longer a placeholder), so Idler-In meshes the Crown plane and Idler-Out
    the Ring plane; the nozzle placement now uses `NOZZLE_RING_Z` (unchanged).
    **CG re-derived** for the FULL rotating assembly (gear train + nozzle
    ring/petals/idler included, WS2812B LED rings removed, aft cowl not
    double-counted): CG_Z = 104.5 mm, so `PIVOT_Z` moved 103.75 → 104.5 mm (a
    negligible +0.75 mm) — the nacelle still pivots about its CG, per the user
    requirement.  See the pod header mass breakdown and `nacelle_nozzle_idler.scad`
    header.
- [x] **CG RE-DERIVED for Rev S2 (pushrod/cam drive + rotating 8 mm spar),
    2026-07-19 — SUPERSEDES the 104.5 mm figure above.** Deleting the gear train
    alone left the pivot ~unchanged, but the Rev S2b 40 mm flaps (CG ~198 mm), the
    discrete Ø71 throat+housing (~175 mm), the cam-only ring, and the ~19 g steel
    spar (on the pivot) net-move the rotating CG to **CG_Z = 111.5 mm** (mass
    393.4 g / 0.867 lbm).  `PIVOT_Z` propagated 104.5 → 111.5 across the pod SCAD
    (header mass table + value), `edf_stator_sleeve.scad` (`SPAR_TUNNEL_Z_L`
    14.5 → 21.5), `serenity_assembly.py`, `_export_pivot_slab.scad`,
    `port_tilt_spar_assembly.scad`, `tools/bake_hull_frame.py`, and
    `docs/TILT_SPAR_ANALYSIS.md`.  Nacelle shells + stator sleeve re-rendered and
    re-baked (66 STLs pass `validate_stls.py`); spar hub/bore verified at Z=111.5.
    FIRST-PASS (band ≈109–112 mm) — see root `TODO.md` §1.1.3 for the open VERIFY
    items (sliced-mass density check, single-straight-spar re-solve for the +7 mm
    move, stator teardrop-strut aero, and the Ø72-pocket aft-cowl-tail decision).
- [x] **Stator spar-crossing rework (Rev S2b, 2026-07-19).** Pivot at 111.5 lands
    mid-stator; kept **11 vanes** (coprime with the 12-blade EDF rotor — Tyler–
    Sofrin resonance cut-off; 12 would resonate, 13 changes thrust) and carried
    the spar across in a **streamlined teardrop strut** (round nose over the bore,
    boat-tail swept aft, TE ≈ vane-TE plane so the vanes keep the last straightening
    word into EDF2) replacing the blunt Ø13 tube.  Drilled the spar bore through
    the 0° anti-rotation key that was plugging the hole.  Aero is first-pass —
    VERIFY strut chord/tail + residual EDF2 swirl by CFD/bench.
- [x] **Confirm Sector Gear standoff distance from the nacelle face**
    *(resolved 2026-06-22)* — a tilt-bracket SCAD source DOES exist
    (`airframe/openscad/wings/wing_nacelle_pylon_revo.scad`, not found in
    the previous search), which bolts the sector gear to the pylon face at
    `PYLON_X0 = NACELLE_OD_X/2 = 30.25 mm` using that file's own simplified
    synthetic-ellipse `NACELLE_OD_X = 60.5 mm`. `serenity_assembly.py`'s
    `NACELLE_FACE_X_PYLON = 34.0 mm` instead matches
    `nacelle_pod_50mm_tandem.scad`'s own constant of the same name, which
    that file documents as "taken from the actual nacelle STL measurements
    rather than the synthetic-ellipse `NACELLE_OD_X`/2" — i.e. 34.0 mm is
    the validated, measured standoff already in use; it was not a guess.
    **Follow-up (new, not done here):** reconcile the pylon file's 30.25 mm
    ellipse approximation to the nacelle's measured 34.0 mm in a future
    pylon-model pass — out of scope for this nozzle/gear-train fix.
- [x] **`nacelle_tip_cap_port/stbd.stl` — ARCHIVED 2026-06-22**, per user
    instruction ("legacy part, no longer needed"). STLs moved to
    `airframe/archive/stls/nacelles/` (see `ARCHIVE_INDEX.md`); placement
    code and the now-unused `NACELLE_FACE_X_FAR` constant removed from
    `serenity_assembly.py`; references removed from
    `airframe/blender-scripts/serenity_render_views.py`,
    `docs/PHASED_BUILD_GUIDE.md`, and `PROJECT_INDEX.md`. Note for the
    record: `PHASED_BUILD_GUIDE.md`'s now-removed rows described this part
    as housing the RED/GREEN nav-light recess (port/stbd) — if nav-light
    mounting is still needed, it isn't currently assigned to any other
    component; flagging in case that function still needs a home.
    `current-specification/LICENSE_AND_ATTRIBUTION.md` also references this
    part in an already-stale (pre-Rev-R1 naming) file-tree snapshot — not
    touched here, pre-existing staleness unrelated to this archival.
- [x] **`cargo_sect_shell24.scad`'s port/stbd mirroring used the wrong axis
    — FIXED 2026-06-22** (adjudicated against CLAUDE.md's hull-frame
    standard, per explicit user direction). Rendered and mesh-verified after
    the fix: `openscad --hardwarnings cargo_sect_shell24.scad` compiles
    clean (no warnings), output fully watertight (14 connected solids, 0
    bad) — bounds X −204.0..−7.4, Y −415.6..−211.3, Z 0.0..163.2 mm, matching
    the file's own documented STL bounding box. Root cause confirmed: the wing
    subsystem (`wing_root_mortise()`, `wing_spar_bore()`,
    `spar_bearing_block()`, `nacelle_servo_mount_block()`) had been modeled
    using the WING's own internal pre-permutation convention
    (`wings_s1223_revo.scad`: "X: chordwise, Y: thickness, Z: spanwise")
    without ever applying that file's own `X<-Z, Y<-X, Z<-Y` permutation to
    hull-aligned axes before use here — i.e. an un-translated foreign
    coordinate system, exactly what CLAUDE.md's hull-frame standard exists
    to prevent. Added `CARGO_X_WALL_PORT`/`CARGO_X_WALL_STBD` (measured
    lateral wall positions, mapped through this file's own validated bake
    transform: `local_X=-201.5 -> hull_X=-72.9` PORT, `local_X=-7.4 ->
    hull_X=-267.0` STBD) and `WING_ROOT_Z_CEN=62.5` (fixed root height for
    both sides, from CLAUDE.md's validated baked Wing_Port/Wing_Stbd Z
    extent +48..+77 mm); re-derived all four modules to mirror across X
    with this fixed Z. Bonus fix: `wing_spar_bore()` now runs the full
    lateral span through BOTH walls (a real continuous tip-to-tip spar
    passage) — previously it was a short Z-axis bore that never reached the
    far wall at all, so the two wings were never actually structurally
    connected by a shared spar.
    **Two items deliberately left open by this fix, not resolved:**
    - The spar/mortise chordwise (Y) offset still uses the pre-existing
    `WING_ROOT_Y_CEN` value as an interim stand-in; the true offset needs
    re-deriving against the current 129 mm Rev R1 root chord (already
    tracked: TODO.md §1.1.2 "Verify cargo-section wing-root mortise
    dimensions against new root chord 129 mm").
    - **NEW, more serious — `WING_ROOT_Z_CEN`=62.5 mm overlaps River's
    avionics bay (Z 24..64 mm)**: the spar bearing boss alone (Z
    51.5..73.5) already overlaps River's upper 51.5..64 mm band. This is
    a real structural/packaging conflict, independent of the axis bug —
    it was masked before only because the old (wrong) code happened to
    place the wing hardware at the gondola's Z extremes, nowhere near
    Z=24..64. `nacelle_servo_mount_block()`'s own Z-placement
    (`NSVMT_Z_OFFSET`, +30.5 mm from `WING_ROOT_Z_CEN`) was chosen only to
    clear the wing mortise/spar boss with the same 4 mm margin the
    original code used, and was NOT checked against River's bay — it may
    also land inside or near it. **Needs a structural/packaging decision
    (move River's bay? reduce its footprint? confirm the wing spar's
    actual swept volume doesn't reach the Faraday tray?) before any of
    this geometry is considered final — not resolved here.**
    `nacelle_servo_bracket.stl` still does not exist in `airframe/stls/`
    (only the SCAD source has been authored); render it once the Z-conflict
    above is resolved.

- [x] **[CLOSED 2026-09-28 — STALE since 2026-07-18: Option B deleted the idler/ring-gear train
    that protruded; now superseded again by the in-pod servo drive] Nozzle drive protrudes ~10 mm past the nacelle OD**
    *(flagged 2026-07-07, design review)* — the compound idler shaft sits at R43.6 mm
    and its Idler-Out teeth reach R≈51 mm, ~10 mm proud of the Ø82 nozzle housing /
    nacelle OD (the "steampunk accessory"). Root cause: the external 72T ring gear
    forces the idler *outside* it, and the 17.6:1 reduction is inflated because the
    front sector/pinion stage first multiplies tilt ×4.67 then divides ×17.6.
    **Trade study authored** (`docs/NOZZLE_DRIVE_TRADE.md`,
    `docs/img/nozzle_drive_trade.png`) comparing two zero-protrusion redesigns:
    - **A — internal ring gear, re-architected reduction**: teeth on the ring bore,
        single ~13T drive pinion inside Ø82, idler deleted, front stage re-ratioed
        ~1.5×. Keeps positive gears + linear tilt→dia map. ~6 parts.
    - **B — pushrod/bellcrank linkage**: deletes the entire aft train (sector, bevel,
        shaft, crown, idler, ring gear); fixed pivot crank → pushrod → ring lever.
        ~4 parts, nonlinear map, FDM-friendly; departs from the canonical "gear
        train" wording (would need a `CLAUDE.md` spec edit).
    **User chose (2026-07-07): prototype BOTH and compare** — kinematic prototypes +
    trade table done. **AWAITING production-CAD decision** (A or B) before rebuilding
    `nacelle_nozzle_iris.scad`, `nacelle_sector_gear.scad`, removing
    `nacelle_nozzle_idler*`, and updating `serenity_assembly.py` + the ratio/BOM.

##### 1.1.3.7 *Rev S4 — fixed-spar trunnion, skewer removal, print readiness*

**2026-08-31.** Closes the nacelle side of the Rev S1e wing/nacelle joint and
takes the rotating spar out of the airflow path. Geometry and analysis by Claude
(Claude Opus 5, Anthropic) under the author's direction, per `AGENTS.md` §3.

- [x] **The "skewer" is deleted, both ends of it.** Through Rev S2b a rotating
    Ø8 mm steel spar crossed the duct spanwise at the pivot. In the pod that
    meant a full-width through-bore, a keyed hub and a plain hub on the two
    X-faces, and reinforcing collars at **both duct-wall breaches**; in
    `edf_stator_sleeve.scad` it meant a teardrop strut carrying the spar across
    the annulus, with its clearance bore drilled out through the 0° anti-rotation
    key — leaving that key in two pieces. All of it is gone. The duct pressure
    boundary is continuous again and the 11 vanes get the last word before EDF2,
    which is what the Rev S2b strut comment said the aero wanted and could not have.
- [x] **`nacelle_trunnion.scad` — NEW PART** (`PRINT-NACELLE-TRUNNION`, 7.0 g).
    Carries the 2 × 6704ZZ bearing pair, the 50T module-0.8 involute ring gear
    (PD 40.0, i = 3.571, C = 25.6 → wing chord station 53.6), the bonded ring-magnet
    seat, and the pilot spigot that sets `HALL_AIR_GAP` off the wing tip pad.
    Separate from the pod because its axis is nacelle-local **X**: printed
    integrally the teeth would be stacked overhangs and the bearing seat a bridged
    horizontal bore. Closes **WA-R7, WA-R8, WA-R9, WA-R11, WA-R12**.
- [x] **OI-8 closed, and not the way the interface document expected.**
    `WING_ATTACH_INTERFACE.md` §4.3a budgeted all 15.0 mm of the duct-bounded spar
    stub to bearings and concluded 2 × 6804 = 14.0 mm fits. **It does not** — the
    stub also pays 0.3 mm pilot clearance, 1.5 mm `HALL_AIR_GAP` and 2.5 mm of ring
    magnet first, leaving 9.0 mm. Built with 2 × **6704ZZ** (8.0 mm). Both remain
    deep-groove, so both take axial *and* radial load, which is what the
    attitude-dependent duty needs. Residual: the bearing centres are only 4.0 mm
    apart, so each race sees 254 N at ultimate — it passes, but the **span** is now
    the governing number and it is set by the duct bound.
- [x] **Vestigial gear-train hardware removed** — `pinion_a_boss()`,
    `crown_pinion_boss()` and `shaft_conduit()` had survived six weeks past the
    Rev S2 archiving of the train they served. Not merely dead mass: the conduit's
    Ø3.5 bore, blind at both ends once the gears went, exported as a **second,
    inverted body** (−25.2 mm³) — a sealed internal void inside the print. The pod
    now exports as one solid body.
- [x] **Sleeve mesh defect fixed at the source.** Both sleeves' anti-rotation keys
    met the tube on a coincident cylindrical face, which is what left the exported
    STLs locally non-manifold (the 2026-08-25 "MESH FIX" patched it downstream with
    a `manifold3d` re-union of the split bodies). The key root is now sunk 0.5 mm
    below the OD so the solids interpenetrate. Both sleeves now come out of
    OpenSCAD as **watertight single bodies with no warnings**, and the downstream
    repair pass is no longer needed for them.
- [x] **Both pods re-rendered, re-baked and validated** — watertight, single body,
    no OpenSCAD warnings, hull-frame marker verified.
- [x] **New gate** `tools/nacelle_trunnion_fit.py` (T1–T7, S1–S3, M1, P1) and new
    mass tool `tools/nacelle_mass_cg.py`.

- [x] **Rev S4b (2026-08-31) — the pods are HOLLOW, with a forward-biased wall.**
    Owner direction: take more from the forward end to move the CG aft and buy
    hover clearance. Built at 2.5 mm forward ramping to 8.0 mm over Z 100–140.
    **284.8 → 195.9 g per pod, −178.8 g for the pair** — the largest single
    weight reduction on the aircraft — and `PIVOT_Z` 105.8 → **113.8**, worth
    7.9 mm of hover clearance. The cavity is measured off the canonical shell by
    ray-casting (`tools/nacelle_hollow_profile.py` → generated
    `nacelle_hollow_profile.scad`), not offset by the fuselage voxel pipeline,
    whose 40–66 MB output OpenSCAD cannot boolean in reasonable time. Three
    **vented** webs at Z 40/62/84 carry the shear path; the first render sealed a
    −17,227 mm³ compartment before they were drilled.

- [x] **Rev S4b — the stub bound was wrong, and it was wrong about the bore.**
    `SPAR_TIP_PROTRUSION` 15.0 → **13.5 mm**, `TRUNNION_X0` 26.7 → **28.2**.
    §4.3a bounded the joint against the Ø50 EDF duct (r 25), but the pivot sits
    inside the Ø55.4 **sleeve zone**, where the stator sleeve's OD is r 27.5.
    Measured mesh against mesh: **23.3 mm³** of trunnion-into-sleeve overlap, plus
    **37.7 mm³** where the sleeve's 0° anti-rotation key ran into the starboard
    trunnion. Sleeve key clocking moved **0/120/240 → 30/150/270**, the only
    120°-spaced set that misses both +X and −X; the aft sleeve's retention screws
    pass through the keys, so its bores and the pod's retention bosses moved with
    them. The ring magnet thinned **2.5 → 2.0 mm** to pay for the 1.5 mm the stub
    lost — **flux re-validation is now load-bearing**, not a formality. New gate
    **T8** tests the two meshes against each other rather than re-deriving a
    constant, because this stub has now been mis-bounded three times (32 → 15.0
    → 13.5).

- [x] **[CLOSED 2026-11-11 — WA-R10] The 4 × 10 AWG route is drawn in the pod SCAD
    and clearance-proven on fresh renders.** *(Sprint 2. The published pod STL is the pre-shift bake
    until S3 NAC-64-REBAKE; owner confirmation OD-24 pending; see below.)* **2026-11-07 (measured, NAC-64-ASM-03, Claude Opus 5.5): on the live
    x1.06 hollowed pod the route does NOT exist.** The spar-bore mouth (X 1.489 in (37.81 mm))
    is ~0.04 in (1 mm) from the cartridge/duct wall; the largest free sphere on the mouth
    is 0.06 in (1.5 mm) radius vs 0.26 in (6.64 mm) for the bundle (0.32 in (8.14 mm)
    with the 0.06 in (1.5 mm) twist clearance); no connected free path of any width reaches the bay
    (`tools/nacelle64_assembly_check.py --stage cable`). "Unblocked" below is
    superseded.
    **2026-11-08 (Sprint 2):** there is no path for the wires in the current joint at any size. The
    bearings ride on the spar X 1.49–2.04 in (37.8–51.8 mm), so the tube wall cannot be slotted,
    and the mouth is 0.05 in (1.3 mm) from the duct. Crossing the joint is an architecture choice:
    **OD-17**, `docs/NACELLE_64MM_POWER_CROSSING_BRIEF.md` (A clock-spring fails on copper strain and
    the pinion; B enclosed loop needs a flex test; C slip ring does not fit; D joint 0.91 in (23 mm)
    outboard is recommended if the spacing change is acceptable; first written as 0.71 in (18 mm), which
    puts the aft wire pair into the duct wall, corrected the same day with the D concept model and renders). W0 has landed, so the 5–17 mm annulus plan 003 assumed now exists
    and the bundle has somewhere to run. What remains is the routing itself: a
    path out of the trunnion keep-out into the cavity, and the harness lengths to
    go with it. The bay, the studs and the EMI partition are already built.
    **2026-11-11 (owner, OD-17 DECIDED):** **option D** (joint 0.91 in (23 mm) outboard) with a
    wing-fixed aft fairing behind the rotating collar, ending in a **rounded end plate with fillets**
    (0.24 in (6 mm) convex rounding and concave fillet) at the wing junction; trailing edge keeps the
    **22.8° taper** (the longer-tail trial, 11.9°, gave 19 % less strip drag and was rejected as too small a
    flight-performance gain). CFD: `tools/od17_junction_cfd/`; brief sections "Junction CFD" and "Longer-tail
    CFD". Sprint 2 implements this; the route entry stays open until `--stage cable` passes on the moved joint
    *(superseded 2026-11-11 by the reinterpreted exit below: the `wires` stage, owner OD-24 item 1; `cable`
    still reports no single-bundle route by design -- re-checked 2026-11-23 on the G1 pod source, `wires`
    and `bay` PASS).*
    **2026-11-11 (Sprint 2, built):** `P64_JOINT_SHIFT` 0.91 in (23 mm) in `nacelle_64_scale.scad`, read by
    the pod, trunnion, assembly check, bake and tilt dynamics. Pod: collar boss to the moved rim, Ø1.68 in
    (42.6 mm) bend chamber, four wire channels (`od17_wire_channels`). New published part
    `PRINT-WING-TIP-FAIRING` ×2 (fairing + rounded end plate, `tools/nacelle64_wing_fairing.py`), BOM row,
    ledger rows, mesh-sync PASS. Results, both pods (port mirrored), `tools/nacelle64_assembly_check.py
    --stage all`: static only the known 0.0007 in³ (12 mm³) rib contact; sweep −5…+135° only ring-gear/pinion
    tooth phase, pod material in the pinion sweep 0; wires: tightest point ≥ 0.650 in (16.50 mm) (3 × the
    assumed 0.217 in (5.5 mm) OD) on all four, wire-to-wire overlap 0, wire to duct wall ≥ 0.088 in
    (2.24 mm), 0.32 in (8.14 mm) bundle corridor clear through the spar mouth and chamber, wires and fairing
    vs wing-fixed parts 0 over the sweep. Pod-side run 2.43 in (61.7 mm) forward pair, 2.78 in (70.7 mm) aft
    pair (wing-side run not drawn). **Defect found and fixed:** the first drawn paths had 0.08–0.14 in
    (2.1–3.6 mm) kinks, and the smoothed version made forward and aft wires overlap 0.051 in³ (839 mm³) per
    pair; the aft pair's bend plane is now tilted 12°. **Exit reinterpreted** (plan: one route at 0.32 in
    (8.14 mm) radius): the decided geometry fans four wires out in a 0.35 in (9 mm) annulus, so the exit is
    the `wires` stage; the old `cable` stage still reports no single-bundle route. Owner confirmation:
    OD-24 in the brief. Weight: fairing 0.080 lbm (36.4 g) per side; joint +0.046 lbm (+20.8 g) pod
    (measured) + 0.009 lbm (+3.9 g) spar (ESTIMATE) per nacelle; hover AUW 6,403 → 6,525 g, T/W 1.48 → 1.45.
    Not done here: wing-side harness run, WIREOD datasheet, pod re-bake (S3 NAC-64-REBAKE: the published
    pod STL is still the pre-shift bake). **At the re-bake, delete the `OD-17 joint extension` rows in
    `tools/auw_ledger.py nacelle_items()`**, or the pod boss is counted twice (+0.046 lbm (+20.8 g) per nacelle).
    *(Superseded reason, kept because it is why the requirement stalled:)* The bay itself is built (Z 82, 30 × 14 × 6.0 mm, 4 × M3 brass studs
    for ring terminals) and sits over the EDF1 ESC wire exit. What does not exist
    is the annulus the wing side assigned the bundle to: **the pod is solid.** The
    SCAD imports the solid canonical shell and subtracts only the duct, so a groove
    from the trunnion to the bay could be at most ~3.6 mm deep before breaching the
    Ø55.4 sleeve bore, against a 13.28 mm bundle. Unblocks when the pod is hollowed.

- [ ] **[OPEN — FLIGHT SAFETY, LG-HOVER-01] Hover ground clearance is still
    **2026-12-14 (LG-CLR-TOOL-64 ported):** the reserve budget now computes on the 64 mm built
    nozzle: the 3.0 in gear passes by +0.08 in (+2.02 mm) at 5 deg, -0.16 in (-4.05 mm) at 8 deg. Thin;
    the owner's re-confirmation of the margin and attitude case still stands.
    negative on the active gear, but by 2.55 mm rather than 10.5.**
    **2026-11-21 recompute (S3, x1.06 pod re-baked, PIVOT_Z 118.9):** static hover nozzle
    tip at hull Z +0.46 in (+11.6 mm) on the 3.0 in gear, -1.19 in (-30.3 mm) on the 1.5 in
    gear (`nacelle_mass_cg_64.py`, arm 5.32 in (135.2 mm)).  The reserve budget (attitude,
    settle, drift, build tolerance) is NOT recomputed: `tools/landing_gear_ground_clearance.py`
    still reads the 50 mm roll-up and the removed `Nacelle_Port` bake entry and crashes
    (LG-CLR-TOOL-64).  Owner re-confirmation of the margin still stands.
    - [x] **LG-CLR-TOOL-64 — port `tools/landing_gear_ground_clearance.py` to the 64 mm
        **CLOSED 2026-12-14 (Theme N sweep, group A):** the tool now reads the 64 mm roll-up from the published pods un-baked to nacelle-local (`nacelle_hw_mass_harness.unbake`) and the `Nacelle64_*` bake keys. Result on the built F1 nozzle (PIVOT_Z 107.24 mm measured, arm 113.8 mm): static tip at hull Z +33.0 mm; the active 3.0 in gear MEETS the minimum, surplus +0.08 in (+2.02 mm) over the 21.0 mm reserve at a 5 deg touchdown attitude; minimum safe belly clearance 3.07 in (77.9 mm). It goes negative above about 6 deg of attitude.
        roll-up** (`nacelle_mass_cg_64.py` pivot and nozzle reach; `Nacelle64_*` bake keys).
        Broken since the 50 mm bake entries were removed (Rev U). Rev S4b's
    forward-biased hollowing moved `PIVOT_Z` to 113.8 and recovered 7.9 mm of the
    deficit; the in-nacelle harness (22.9 g, all aft of the pivot, never counted
    in any previous roll-up) accounts for part of that. **Remaining: −2.55 mm on
    the 1.5 in gear, +39.35 mm on the 3.0 in.** [1.5 in gear RETIRED 2026-09-06 (LG-31; LANDING_GEAR_ANALYSIS.md sec. 4.8) -- the 3.0 in flight gear is the only configuration] Plan 005's already-settled
    40 → 30 mm flap trim is worth 10 mm and takes it to **+6.41 mm** — short of
    the +9.8 mm previously accepted, so the owner should re-confirm the margin
    rather than inherit it. Levers remaining: the flap trim, KD5's deferred
    stator compression (~7 mm), aft ballast (17.7 g per nacelle per 4 mm), or
    making the 3.0 in gear mandatory. `tools/nacelle_mass_cg.py` exits non-zero
    while any variant strikes. *(Original entry:)* `PIVOT_Z` is 111.5 → **105.8** once the pod is
    measured rather than estimated (the header table carried 130 g for
    shell+sleeves; they measure 339.7 g). The pivot follows the CG, so the pivot
    moved 5.7 mm **forward**, which lengthens the pivot-to-nozzle-tip arm one for
    one. With the built `SPAR_Z` 66.851 the nozzle tip sits at hull Z −48.64:
    **−10.5 mm against the 1.5 in gear's −38.1 ground plane, +31.4 mm against the
    3.0 in gear.** Plan 005 R3's owner-accepted "+9.8 mm on the 1.5 in gear" rested
    on `PIVOT_Z` 116.1 and on the pod weighing 132 g; neither holds. This is exactly
    what plan 005 **OQ5** said to re-verify rather than carry forward. Options are
    unchanged — make the 3.0 in gear mandatory, shorten the nozzle stack (plan 005
    R1, 40 → 30 mm flaps, worth ~10 mm and still ~0.5 mm short on its own), or add
    aft ballast — but the decision is now forced, not optional. Reported by
    `tools/nacelle_mass_cg.py`, which exits non-zero on it.

    **WORSE AT REV S4c, and the reason is worth stating.** Siting the ESCs where
    they actually FIT — the measured bay centroid, Z 104 — instead of where plan
    003 KTD8 assumed they could go (Z 150.6) moves `PIVOT_Z` **113.8 → 107.5**.
    KTD8 banked +3.91 mm of pivot station on a relocation to a station **no board
    can occupy**: searching for a bay lying wholly aft of Z 130 returns 23 × 30 mm
    at a 4.0 mm stack, which is not an ESC. Current figures:

    | configuration | `PIVOT_Z` | 1.5 in gear | 3.0 in gear |
    |---|---:|---:|---:|
    | as built, 40 mm flaps | 107.5 | **−8.90 mm** | +33.00 mm |
    | with plan 005's 30 mm flaps | 106.4 | **+0.07 mm** | +41.97 mm |

    +0.07 mm is not a margin. **The 1.5 in gear is not viable on any combination
    now on the table; the 3.0 in gear clears by 33 mm as built.** Moving the bay
    aft is not the answer either — it buys ~1.3 mm of CG for 14 mm of board
    length, which the earlier analysis already rejected as a bad trade.

- [x] **[OPEN — VERIFY] `serenity_assembly.py` still places the deleted parts.**
    **CLOSED 2026-12-14 (Theme N sweep, group A):** the trunnion is registered (`Nacelle_*_Trunnion`); the dead `nozzle_iris_stl()` helper that named the deleted 50 mm iris STLs is removed; the DS3225 bracket import stays gated off as history; the tilt sweep ran at 29 angles on 2026-12-13 (`nacelle64_assembly_check.py`).
    The nacelle sub-component rows and the spar-crank placement predate Rev S4;
    the trunnion is not yet registered in the assembly. Re-run the tilt sweep at
    −5/0/45/90/140° once it is.

##### 1.1.3.8 *Rev S4c — hinged ESC bays, access covers, 90° motor pattern*

**2026-09-06.** Owner direction settled two things Rev S4b had left open, and
both turned out to unlock work rather than merely constrain it. Geometry and
analysis by Claude (Claude Opus 5, Anthropic) under the author's direction, per
`AGENTS.md` §3.

- [x] **The ESC is a HINGED PAIR — 23 mm power + 10 mm signal, 33 mm folded.**
    The board could not narrow: 32 mm is the floor `isolation_envelope.py` sets
    from the ADM2582E creepage, and the annulus is ~7 mm deep. The hinge does not
    make the board smaller, it makes its **deviation from the arc** smaller,
    which is the dimension the pod was short of. Sagitta at R 33 goes 4.42 mm for
    one flat board to 2.07 (power) + 0.38 (signal).
- [x] **Both bays built and measured** — `tools/nacelle_esc_bay_fit.py`, which
    tests the OUTER CORNERS of each panel against the ray-cast skin rather than
    the panel centre. At a 4.0 mm stack: **62 × 33 mm, Z 74–134, 2046 mm² = 97 %
    of the as-built 32 × 66 board.** Hinge azimuths **69° / 249°**, seat radius
    30.2 (the sleeve-zone duct wall), fold 30.25° so the panels sit at 149.75°.
    The fold also softens the stack cliff a flat board had — 4.0 → 5.0 mm now
    costs 12 mm of length, not all of it.
- [x] **Bay azimuth is not free, and it pays for itself.** 105° and 285° are the
    pod's two deep lobes (annulus alive aft to Z 163 at 6.2–6.4 mm, against
    Z 135–147 elsewhere). Siting the bays over them puts each ESC directly above
    its own phase-lead crossing with **no circumferential run at all**, and keeps
    both clear of the nav cableway (az 0) and the trunnion and disconnect bay
    (az 180).
- [x] **`nacelle_esc_cover.scad` — NEW PART, four distinct instances.** Hollowing
    the pod is what created the annulus; it also sealed it, and a 33 mm folded
    board cannot be threaded into a sealed annulus. So each bay opens radially
    through the skin and a printed cover closes it flush. The shell is not
    axisymmetric, so port/stbd and bay A/bay B are four different shapes — they
    are not interchangeable and must not be mirrored in the slicer.
- [x] **The cover is built from the pod's own measurement.** Its outer face is
    the same ray-cast skin grid the pod's rebate is cut from
    (`nacelle_shell_grid.scad`, `nacelle_hollow_profile.scad`), so the two cannot
    disagree. Verified mesh-against-mesh: interference **0.008 mm³** on all four.
- [x] **Motor mount corrected 3 arms @ 120° → 4 arms @ 90°** in BOTH spiders, on
    owner direction. The Galaxy X5 takes four screws (REF-EDF-002); three holes
    at 120° cannot be made to coincide with four at 90°, and this was
    print-blocking. The 90° pattern is also strictly better for routing:
    285 − 105 = 180 = 2 × 90, so one set holds **both** deep lobes, which the
    120° set could not. Clocked **15/105/195/285**.

- [x] **`MOTOR_BOLT_R` MEASURED 2026-09-28 — 7.5 mm, true square (was 10.0 mm
    placeholder).** Photos of the physical Xfly Galaxy X5 EDF were reviewed
    (`docs/img/20260923_065833.jpg` center-boss/motor-mount, `_065933.jpg`
    rotor OD, `_065848.jpg` stator/duct with wiring); the analog Vernier scale
    in the photo itself was not trustworthy to read (oblique angle, not
    square to the camera), so all numeric readings below are the owner's own
    caliper reads, not photo estimates. Owner took two passes:
    - **First pass:** 14.65 mm diameter → `MOTOR_BOLT_R = 7.325 mm` (superseded).
    - **Re-measurement (final):** **15.0 mm** spanning screw-centre to
      diagonally-opposite screw-centre through the shaft boss (bolt-circle
      **diameter**), with the **4-hole pattern confirmed a true square** —
      not just visually, by caliper. `MOTOR_BOLT_R = 15.0 / 2 = 7.5 mm`, set
      in `edf_aft_spider_sleeve.scad`.
    - **Screw thread confirmed M2** (not the M3 previously assumed) off the
      same physical motor. Renamed `M3_INSERT_D`/`M3_INSERT_L` →
      `M2_INSERT_D`/`M2_INSERT_L`; `M2_INSERT_D` set to 3.0 mm using this
      repo's existing M2 heat-set precedent (`FP_INS_D` in
      `airframe/openscad/fuselage/bow_sensor_pod.scad:367`); `M2_INSERT_L`
      carried over unchanged at 6.0 mm from the old M3 value — plausible for
      a short M2 knurled insert but **not independently re-verified**.

    All motor-mount comment blocks (bench pre-assembly steps, pocket geometry,
    hardware BOM, post-print checks) updated from 3×M3/4×M3 to 4×M2 throughout
    `edf_aft_spider_sleeve.scad`, including a stale duplicate
    "PRINT-BLOCKING…THE MOTOR MOUNT INTERFACE IS WRONG" block that still
    described the already-fixed 3-arm/120° issue as open. Re-rendered after
    each value change (`openscad -o ... edf_aft_spider_sleeve.scad`): single
    manifold solid (Simple: yes), no CGAL errors throughout — the final 7.5 mm
    radius (inside the 8.0 mm `R_HUB` hub OD) still sits on continuous
    material because the hub ring (0–8 mm) and spider arm (7–26 mm) overlap
    at that azimuth, so the M2 insert pocket does not break out of the part.

    **2026-09-28 update — motor screw spec confirmed AND mounting method
    corrected: M2×12.5 mm flat-head (countersunk), no heat-set insert.**
    Owner read the screw spec directly off the physical motor's packed
    hardware, then measured the motor's own mounting flange: a 20 mm dia,
    3.5 mm thick flange carrying the four TAPPED M2 holes (the bolt circle
    already measured above), a second non-tapped 1.75 mm flange 6.5 mm
    further back, and 15 mm from the back of the tapped flange to the motor
    body. **This means the motor supplies its own female thread** — no
    heat-set insert is needed in this sleeve at all, which reverses the
    previous (wrong) assumption that the countersink belonged in the motor's
    tab. The countersink actually belongs in THIS sleeve.

    Reworked `edf_aft_spider_sleeve.scad` accordingly: the motor-mount holes
    are now a through clearance hole (`M2_CLEAR_D = 2.4 mm`, generic M2
    close-fit convention) spanning the full 8 mm spider-arm thickness, with a
    countersink (`M2_CSK_D = 4.0 mm` × `M2_CSK_DEPTH = 1.2 mm`, generic M2
    flat-head estimate — both flagged to verify against the actual screw SKU)
    cut into the arm's FORWARD face so the flat head seats flush there; the
    screw then threads directly into the motor's tapped flange beyond the
    sleeve's aft face. `M2_INSERT_D`/`M2_INSERT_L` and the blind-pocket
    geometry from the prior pass are removed — they described a fastening
    method that doesn't exist on this hardware. Stack check: 8 mm clearance
    plus up to 3.5 mm thread engagement in the motor's flange plus ~1 mm
    head recess totals 12.5 mm, matching the confirmed screw length —
    self-consistent.
    All affected comment blocks (bench pre-assembly steps, motor-mount
    header, hardware BOM, post-print checks) updated to match. Re-rendered:
    still a single manifold solid, no CGAL errors, at every stage of this
    rework.

    **2026-09-28 — access-direction flag RESOLVED, and the file's older
    "nozzle-end access" wording was simply wrong, not just stale.** Owner
    confirmed: forward/intake-face screwdriver access (as the corrected
    countersink geometry above requires) has always been the standing
    requirement — it's the only way to remove the rotor, which otherwise
    covers these screws, on any assembly stage. What that does NOT mean is
    that a technician reaches down the nacelle's OWN front air intake with
    everything installed: this EDF2 spider/motor/rotor sits buried behind
    EDF1 and the stator sleeve, so there is no in-situ path to it once the
    nacelle is assembled. Field service means pulling the 3× M3×20 SHCS
    retention screws and extracting the WHOLE aft spider sleeve out the
    nacelle's AFT (nozzle) end first — already the documented installation
    path in this file, just now explicitly tied to the reason it has to work
    that way. Once extracted, the sleeve is serviced at the bench, where its
    own forward/intake face is freely accessible. All affected comment
    blocks (bench pre-assembly, motor-mount header, nacelle installation
    sequence/retention summary, pocket-geometry comment) updated in
    `edf_aft_spider_sleeve.scad`. Re-rendered: still a single manifold solid.

    **Also captured this pass (informational, no geometry change):** the
    rotor's spinner/retainer screw — previously just "one longer spinner
    screw" in the REF-EDF-002 evidence note — is now specified as M1.5×11
    round-head, 1.5 mm Allen (hex) drive, owner-measured off the physical
    rotor. Also noted: the rotor is factory-balanced by drilling small holes
    in its face (visible in `docs/img/20260923_065933.jpg`), so it is not an
    azimuthally uniform disc — flagged in-file for any future rotor mass/CG
    or vibration work, no action needed now.
    The manufacturer datasheet (`docs/references/EDF Ducted Fan XFly Galaxy
    X5 XFLY-Model 50mm 12 blades + 6S Motor 3200KV - Xfly-Model.html`) was
    checked directly and confirms internal (bore) diameter = 50 mm (matches
    `EDF_BORE_R = 25.0 mm`, already correct in both sleeve files — no change
    needed) and motor shaft = 3 mm (matches `R_HUB_BORE = 2.0 mm`, 1 mm
    diametric clearance — also already correct); it publishes external
    diameter and bolt circle as "nc" (not confirmed by the manufacturer),
    which is why this was a physical-caliper blocker rather than a datasheet
    lookup in the first place.
- [x] **ESC bay thermal path — SIZED 2026-09-06, and the sealed bay is dead.**
    `tools/nacelle_esc_thermal.py`, built for this. Load case from
    Open-Secure-ESC's own copper sizing (6 × 1.75 W FETs + 6.67 W phase pours at
    2 oz + 4.55 W gap fill = **21.72 W at 50 A**, scaling as I²; **6.81 W at the
    28 A sustained hover** of `POWER_DISTRIBUTION.md`). FET data from the Toshiba
    datasheet itself, REF-SEMI-001.

    **The owner's proposal was right about the sink and it is not the problem.**
    The 11-vane stator sleeve has **188 cm² of wetted area** at a 71 m/s duct jet
    — `h` ≈ 197 W/m²·K, **0.27 K/W**. That is an excellent heat sink. What fails
    is the path to it:

    | path | R (K/W) | Tch at 28 A | at 50 A |
    |---|---:|---:|---:|
    | sealed bay, conduct through CF-PETG (k = 0.25) | 19.63 | 215 °C | 632 °C |
    | same path, 6061 aluminium + thermal pad | 1.86 | 94 °C | 246 °C |
    | **bleed air, 30 m/s through the bay** | **2.74** | **64 °C** | 148 °C |

    *(against a 125 °C design limit — declared judgement — on a 175 °C part)*

    **The 0.2 mm running fit between the sleeve OD and the pod bore is 5.33 K/W
    of still air on its own** — more than the pod wall, the sleeve wall and the
    stator sink combined even at a generous k = 1.2 W/m·K. It cannot be filled:
    the sleeve slides in and out on its keys, and a thermal pad across a sliding
    joint shears on every service. **Conduction to the stator is unavailable for
    a geometric reason, not a material one.**

- [x] **CORRECTION — the 0.25 W/m·K written here on 2026-09-06 was unsourced.**
    REF-MAT-002 is a mechanical-properties paper and publishes no thermal
    conductivity; nothing else in this repository does either. The figure was an
    estimate stated as though established. Retracted and recorded as
    **REF-MAT-004**, which is an entry documenting an *absence*. The analysis
    above does not depend on it: `nacelle_esc_thermal.py` **sweeps** k from 0.15
    to 1.20 W/m·K and the conduction path fails at every point (28.98 → 8.52 K/W
    against a ~4.6 K/W budget), so the decision is insensitive to the missing
    datum.

- [x] **Cooling ports built (Rev S4d).** 4 × Ø5.5 mm teardrop holes per bay at
    Z 76/80/84/88 — the only stations where the POD's own bore is the flow
    boundary, since aft of Z 90 the sleeves line the duct and a hole there would
    open into the sleeve clearance rather than the airflow. Teardrop rather than
    round because the axis is radial, i.e. a horizontal hole in the print.
    Mass-neutral (−0.08 g).

- [x] **DIRECTION CORRECTED the same day — the circuit is ASPIRATED, and the
    first version of it flowed backwards.** Owner's proposal: take the air from
    an external skin inlet and discharge it into the aft fan's low-pressure zone,
    rather than bleeding the duct and venting to the skin. Worked under
    `/aeronautical-engineering`; the station analysis is in
    `tools/nacelle_esc_thermal.py`.

    **The duct has no pressure source in it.** For a constant-area duct
    discharging as a free jet in hover, the exit is AT ambient and the inlet is a
    full dynamic head below it, so the fans' rise exactly restores the inlet
    depression and every station is at or below ambient:

    | station | | gauge |
    |---|---|---:|
    | 1 | duct inlet, pre-forward-fan | −5562 Pa |
    | 2 | **inter-stage = aft-fan inlet** | **−2781 Pa** |
    | 3 | nozzle exit (free jet) | +0 Pa |

    The original sizing used **thrust ÷ duct area as a static pressure**, which
    is wrong twice over: it has the sign inverted, and it conflates the fan's
    pressure share with inlet-lip suction — a 50/50 split here, 10.9 N each of
    21.8 N (`references/propulsion.md` §3) — so it also overstates the fan rise
    by ~2×. **The hardware is unchanged; only the arrows were wrong.**

    | | flow | thrust cost |
    |---|---:|---:|
    | discard: duct → bay → skin | **cannot flow** (duct is below ambient) | 3.95 % if forced |
    | **aspirate: skin → bay → duct** | **4.53 g/s, 28.0 m/s over the board** | **0.99 %** |

    The aspirated air is INGESTED and then pumped by the aft fan, so it leaves
    with the jet and carries its own momentum out; all it misses is the forward
    fan's work. Discarded air had already been worked on and was then thrown
    away — twice the cost, for a circuit that could not flow. It also scales the
    right way: the driving depression goes as Ve², so cooling arrives with the
    power that needs it (2781 Pa / 28.0 m/s at full throttle, 1390 Pa / 19.8 m/s
    at half).

- [ ] **[OPEN — NEW, and it is a safety item] The bay is now an unfiltered path
    from outside air INTO the EDF2 rotor.** That is the price of aspirating
    rather than bleeding, and it did not exist in the discard circuit. The cover
    louvres are the only screen: `ESC_LOUVRE_W` = 1.2 mm is now a **FOD
    criterion**, not merely a printability one, and anything passing a 1.2 mm
    slot reaches the fan. Needs a decision on whether 1.2 mm is acceptable
    unscreened, plus a drain provision — the same path admits water.

- [x] **Material substitution evaluated and REJECTED for the stator sleeve.**
    6061 in place of CF-PETG takes it 31.0 g → 79.6 g, **+97.3 g the pair**, and
    still does not carry 50 A (246 °C). It also cannot be printed on this
    project's equipment — 11 twisted vanes in aluminium is 5-axis machining or
    DMLS. The sleeve stays CF-PETG.

- [ ] **[OPEN — the flow, not the geometry] Bay velocity is not verified.** The
    28.0 m/s follows from an **ASSUMED** circuit loss coefficient K = 3 (one
    velocity head each for inlet, bay and discharge). That, and the 0.35 factor
    by which `nacelle_esc_thermal.py` scales the board's natural-convection
    resistance for forced flow, are the two weakest numbers in the analysis.
    Needs CFD or a bench flow test.
- [x] **[OPEN] 50 A sustained is not survivable on any path evaluated.** All
    **CLOSED 2026-12-14 (Theme N sweep, group B):** superseded: the 50 A board is replaced by the 70 A Open-Secure-ESC (OD-3, 2026-11-12); its thermal qualification is NAC-64-ESC70-QUAL.
    three options exceed 125 °C at 50 A. Bleed air reaches **≈ 45 A continuous**
    at the limit, against a 28 A hover and a 50 A board rating. Two omissions
    make even that optimistic: switching loss is not in the 21.72 W (those are
    conduction figures), and `RDS(on)` roughly doubles by 125 °C — a feedback the
    steady-state model does not carry. **Establish the real sustained current
    before treating 45 A as headroom.**
- [x] **[CLOSED 2026-11-07 — duplicate, superseded by measurement] The 4 × 10 AWG route now EXISTS but is not drawn.** No route exists from the
    spar-bore mouth; the open requirement is the WA-R10 entry in §1.1.3.7 (with NAC-64-ASM-03), which
    carries the work. Kept closed here so WA-R10 is counted once.
    Hollowing gave the bundle its annulus and the bays merge into it by design,
    so the blocker recorded at Rev S4 is lifted. What remains is to route and
    strain-relieve it from the disconnect bay to each ESC, which needs the
    conductor OD that `WING_ATTACH_INTERFACE.md` OI-1 still does not record.
- [x] **[OPEN] Window structural allowance.** Two 62 × 35 mm windows 180° apart
    **CLOSED 2026-12-14 (Theme N sweep, group A; ENGINEERING REVIEW REQUIRED):** computed on the published 64 mm stbd pod (G1 bays; the 62 x 35 mm two-window layout is superseded), sections rasterised at 0.1 mm, covers off (open) and on (doubler). I_min open / covered: 0.98e6 / 1.32e6 mm4 at Z 70, 1.35e6 / 1.64e6 at Z 115, 1.03e6 / 1.53e6 at Z 130 (windows cost 18-33 %). Bending from the roll-up masses about the pivot at an ASSUMED ultimate n = 5.7 (14 CFR 23 normal-category limit 3.8 x FoS 1.5, self-adopted; Part 107 sets no structural basis): M <= 0.65 N.m (5.7 lbf.in), plus the 0.39 N.m ultimate gyroscopic moment of NAC-64-TILT-01, gives <= 0.05 MPa (7 psi). Torsion, the open-window case: both stages' reaction 0.47 N.m x 1.5 as an open section (b 250 mm, t 3 mm ASSUMED) gives ~0.95 MPa (138 psi). Allowable: PA CF 84 MPa XY tensile (datasheet; Z and shear requires_verification). Margins are two orders of magnitude; the windows do not govern. Script in the sweep commit message; re-run if the bays move.
    in the pod's principal bending section, closed by bolted covers acting as
    doublers. Section modulus with and without the windows is not yet computed.

##### 1.1.3.4 *Nacelle Intake*

- [x] **Trim the intake bell to the canonical leading nacelle dome** *(done
    2026-07-04)* — the additive `inlet_bell` protruded well past the slender
    canonical dome (bell outer r ≈ 30.5 mm at Z=0 vs the ogive nose r ≈ 21 mm at
    the tip). Because the imported nacelle shell is a SOLID body (54 % bbox fill,
    airflow carved by subtraction), it was replaced with a SUBTRACTIVE cosine
    `inlet_bellmouth()` carved into the dome: r_cut(z) flares from 25 mm (aft) to
    28 mm (front) and, since it decreases monotonically in z while the dome radius
    increases, crosses the dome exactly once — so the nose forward of that crossover
    (the thin tip, thinner than the 50 mm EDF anyway) is removed and the LEADING
    EDGE = the canonical dome ∩ cosine intake, exactly as specified. Re-rendered +
    baked both nacelles; the trimmed nose shifted the baked Y extent by ≈5.8 mm
    (Port −64→−58.2, Stbd −70→−64.2 — CLAUDE.md extent tables updated). Both
    watertight. **VERIFY the exact crossover station in FreeCAD** against the
    canonical mold line.

##### 1.1.3.5 *Nacelle Lighting*

- [x] **Move the port (red) / stbd (green) nav lights INWARD→OUTWARD face** *(done
    2026-07-04)* — a red (port) / green (starboard) position light must radiate to
    its own side [REF-FAA-003 §91.209(a)]; on the inboard face the pylon/fuselage
    occludes the required outboard arc. Added `nav_light_pocket()` — a flush
    WS2812C-2020 recess cut INTO the OUTBOARD nacelle face (interior modification,
    does not protrude) + a short through-wall wire bore. Header/usage comments and
    REF-FAA-003's citation index updated. Both nacelles re-rendered + baked,
    watertight. `NAV_LIGHT_Z = 70 mm` is a VERIFY/fine-tune-in-FreeCAD station.
- [x] **Route nav-light wires through an internal cableway (not protruding)** *(done
    2026-07-04)* — removed the old EXTERNAL protruding D-section `nav_wire_conduit`;
    added `nav_wire_channel()`, an INTERNAL rib bonded to the inside of the outboard
    skin with an OPEN snap-in U-groove (no trapped/enclosed void — prints cleanly and
    is field-serviceable), running from the emitter down to the existing
    `harness_exit_port()` where the wire joins the ESC/harness bundle to the pylon
    (reuses the EDF cableway). Never breaks the exterior mold line.
- [x] **Remove the exhaust WS2812B LED rings + harnesses from the design completely**
    *(done 2026-07-04)* — all 3 (2 nacelle + 1 rear) removed across every ACTIVE
    file: `current-specification/bom_revS.csv`, `README.md`, `docs/POWER_DISTRIBUTION.md`
    (5 V subtotal 13 650→13 410 mA nom / 27 310→26 710 peak; load-shed table
    renumbered), `serenity-rev-r.jsx`, the placeholder generator + assembly + the
    `WS2812B_ring_50mm.stl` asset (deleted), both blender generators, `PROJECT_INDEX.md`,
    `components_overview.svg`, `deferred/aft-edf/README.md`, and the TODO BOM/build
    rows above. Historical revision snapshots (`bom_revP/Q/R.json`, `REVN_BUILD_GUIDE`)
    left intact per the revision-snapshot policy. The WS2812C nav lights (distinct
    part) are retained.

##### 1.1.3.6 *Tilt-Angle Feedback — Hall Sensor at the Wing/Nacelle Joint*

Closes the tilt-servo loop on the **true nacelle angle** (output side) so it is
independent of tilt-spar torsional wind-up (docs/TILT_SPAR_ANALYSIS.md §1, §3.5).
Off-axis topology (the spar is a through-shaft — no free end): a Ø22 diametric
ring magnet on the rotating nacelle hub read by an off-axis IC (**Magntek MT6701**,
I²C; **MA732**/SPI fallback) on the fixed wing-tip pad. Avionics/firmware side is
tracked in `avionics/WBS.md` §1.9.1 and `avionics/emi-hardening/WBS.md` §1.4.6.

- [x] **Wingtip bearing downsized F688ZZ → MF128ZZ** *(Rev R2d, 2026-07-19)* — the
    Ø16 F688ZZ seat radius (7.975 mm) exceeded the S1223 tip half-thickness
    (7.80 mm) and cut ~0.21 mm through **both** airfoil skins. `TIP_BRG_*` now
    MF128ZZ (Ø12, flange Ø13.5): seat clears with **+1.79 mm** margin (echo-verified).
    Reaction ≈19 N (dyn) ≪ MF128 capacity. Root bearing stays F688ZZ. BOM split.
- [x] **Wing (fixed sensor) mount modeled + relocated** *(Rev R2d)* — added
    `wing_tip_hall_sensor_pocket()` (MT6701 9×7 PCB recess + 2× M2 non-ferrous
    pilots) with the IC **relocated to HALL_SENS_R = 12 mm** (chordwise-aft, clear
    of the Ø13.5 flange keep-out — the initial R = 6 mm pocket collided with the
    bearing seat/flange). Pad OD 26→**36** to host it. Echo: clears flange 0.75 mm,
    3.79 mm under top skin. Plus `hall_sensor_cableway()` (Ø3.5 I²C conduit at
    0.30c, forward of the EDF double-D; fixed lead — no slip ring). Wired into
    `wing_one_side()`; compiles clean.
- [x] **EDF double-D drilled through the root tenon** *(Rev R2d)* — `cableway_bore()`
    root end extended Z −1 → −13 so the Ø7 EDF feeds pass through the
    `fuselage_root_tab` (was dead-ended 1 mm in). Soundness echo-verified: bores
    groove only the tenon crown; solid **15.4 mm lower spine** retained.
- [x] **Nacelle (rotating magnet) hub modeled** *(Rev R2d)* — `nacelle_hall_ring_hub()`
    (non-ferrous CF-PETG carrier, OD 24 for the Ø22 ring — Rev R2e ring downsize, keyed
    to the spar, ring ID ≥1 mm off the ferrous spar) in `_export_pivot_slab.scad`
    (dev sandbox).
- [x] **Tilt-encoder sensor SELECTED (AKM AK7455) + ENC-NACELLE-1 KiCad rebuilt**
    *(Rev S, 2026-07-19; drafted by Claude Opus 4.8)* — `avionics/kicad/ENC-NACELLE-1.md`
    and `.kicad_sch` were the Rev Q **AS5600 on-axis** design (magnet on a shaft tip,
    15×15 mm, JST-GH), invalid under the through-shaft spar. Datasheet-driven sensor
    down-select (user-supplied datasheets): **MT6701 REJECTED** — its datasheet (Rev 1.9
    §6) confirms **on-axis only** (Ø6 mm cyl magnet, off-axis misalignment ≤ 0.3 mm), so
    it cannot read the off-axis ring at R ≈ 11 mm — the same failure as the AS5600;
    **AS5200L** (on-axis I²C) likewise rejected. **SELECTED = AKM AK7455**
    (REF-SENSOR-008): datasheet 200800064-E-00 explicitly supports the **Off-Axis
    (side-of-shaft)** configuration and adds **anomaly-magnetic-field detection + dynamic
    error reduction + EEPROM INL calibration** — purpose-built for the ferromagnetic
    (4130/17-4) through-shaft. Both KiCad files rebuilt around the AK7455
    (`SKIPPER-TILT-ENC-PCB`, **QFN24 4×4**, **SPI** 4-wire + ERROR on a **7-wire** direct-
    solder pigtail; both nacelles share the SPI bus via separate **CSN** → the I²C
    fixed-address problem is gone). Pinout **verified** vs the datasheet (TEST2→VSS,
    TEST1 open, NC pins + back-tab/EP open); `kicad-cli` (9.0.2) ERC **0 errors**.
    `bom_revS.csv` (`SKIPPER-TILT-ENC-PCB` + `HALL-RING-MAG`) and `REFERENCES.md`
    (REF-SENSOR-008 + pending row) updated. (A KiCad symbol Y-inversion wiring bug —
    library Y-up vs sheet Y-down — was found and fixed during the rebuild.)
- [ ] **[OPEN — cross-subsystem, rescoped 2026-07-26] `Pilot.md` §13 / `Pilot.kicad_sch` still
    have a `J_ENC` connector row (SM04B-GHS-TB, `ENC_SDA`/`ENC_SCL`, "AS5600 nacelle tilt angle
    encoder (I2C)")** — this is now **obsolete, not merely stale**: the architecture moved to
    AK7455 read locally in-nacelle by a `CAN-PERIPH-GW-1` trust-module gateway (own
    MSPM0G3507, SPI 4-wire + ERROR direct to the gateway MCU), published as a signed message on
    isolated CAN-FD + isolated RS-485. River (primary) and Simon (failover) subscribe to the
    bus message rather than Pilot owning a dedicated I²C/SPI bus to each nacelle. **Action:**
    remove the `J_ENC` connector + `ENC_SDA`/`ENC_SCL` net from `Pilot.kicad_sch` and the §13
    table row (not a SPI reconciliation — the connector's function no longer belongs on Pilot at
    all). See `avionics/WBS.md` §1.9.1/§1.9.2 and
    `avionics/kicad/CAN-PERIPH-GW-1/CAN-PERIPH-GW-1.md` deployment mode 1.
- [x] **[CLOSED 2026-09-15 — done by SPAR-20-5, 2026-08-29] Resize the wing sensor pocket for the AK7455 QFN24 4×4**
    — pocket is now AK7455 QFN24 4×4 on a 10 × 8 board with a Ø6.5 SPI conduit at
    station 44.5 (`wings_s1223_revo.scad` L406); the remaining `MT6701` mentions in
    that file are historical rejection notes, not live geometry. Original text:
    (was sized for the MT6701 3×3) and route the **7-wire SPI** pigtail — update the
    `HALL_*` block + comments in `wings_s1223_revo.scad` (they still name MT6701) and
    `_export_pivot_slab.scad`, then re-bake.
- [x] **VERIFY `INBOARD_FACE_X` sign** in `_export_pivot_slab.scad` (which X face
    of the port nacelle is the wing side). *(CLOSED 2026-09-15 as MOOT — the pivot
    slab was a sandbox preview of the skewered Rev R2 joint; the Rev S4 trunnion
    (`nacelle_trunnion.scad`, §1.1.3.7) replaced it and carries its own wing-side
    datum via `WING_ATTACH_INTERFACE.md` §4.)*
- [x] **Migrate `nacelle_hall_ring_hub()` into `nacelle_pod_50mm_tandem.scad`** with
    the keyed spar hub (retire the sandbox preview); re-bake port/stbd shells.
    *(CLOSED 2026-09-15 as SUPERSEDED — the keyed spar hub was deleted with the
    skewer at Rev S4; the diametric ring magnet now lives in `nacelle_trunnion.scad`
    (WA-R9), which is baked and validated. `nacelle_hall_ring_hub()` survives only
    in the retired `_export_pivot_slab.scad` sandbox.)*
- [ ] **AK7455 off-axis bench validation** — confirm the ring presents **10–70 mT** at
    the IC (magnetisation diametric vs radial + gap/offset), run the **EEPROM INL
    calibration** over −5..90° (AKM app support; monotonic angle), set the sense plane
    (`R_FIELDSEL`), and confirm the **ERROR** pin drive (push-pull vs open-drain, add a
    node pull-up if open-drain). REFERENCES.md REF-SENSOR-008 / TODO §0.8; EMI WBS §1.4.6.


---

## §1.1.4 — Tilt-Spar Migration (20 mm fixed CF spar, trunnion pivot, belt drive)

**Owning plan:** `docs/plans/2026-08-29-003-feat-unified-20mm-spar-trunnion-belt-drive-plan.md`
(owner-directed architecture, `docs/plans/2026-08-27-nacelle-wiring-plan.md`;
external source conversation `docs/Tilt-Rotor 10AWG Wire Clearance Analysis.md`).

**Why this section exists.** The four 10 AWG ESC feeds have no viable path under
the Rev R2 architecture: they do not fit the two Ø7 mm wing conduits (two
Ø5.5 mm wires side by side need ≥ 11.0 mm in one round bore), and those conduits
sit 17.65 mm forward of the tilt axis, sweeping a 44.7 mm arc every transition.
The fix is not local — it forces a larger **fixed** hollow spar, a thicker
airfoil to carry it, a pivot that no longer crosses the thrust duct, and a tilt
drive that does not rely on the spar rotating. This **supersedes** the Ø8 mm
rotating-spar architecture in `docs/TILT_SPAR_ANALYSIS.md` §1–§9 and the
Rev S1b spar-station decision in §1.1.2.1 above.

**FROZEN 2026-08-29.** `SPAR_BORE_STATION` **28.0**, `THICKNESS_SCALE`
**1.456** (root t/c 17.7 %), `THICKNESS_SCALE_TIP` **2.190** (tip t/c 26.6 %),
`SPAR_Z` **66.85**, `PIVOT_Z` **116.1** (= CG after ESC1 relocates aft),
canonical offset **−31.1 mm**, hover clearance **+9.8 mm on the 1.5 in gear —
owner-accepted** [1.5 in gear RETIRED 2026-09-06 (LG-31; LANDING_GEAR_ANALYSIS.md sec. 4.8) -- the 3.0 in flight gear is the only configuration]. Trunnion ring envelope **measured**: 53.4 mm OD at X 28.

The station is a **three-way** trade (airfoil / canonical offset / hover
clearance), not the two-way one first recorded — the bore rides the camber
midline, which is lower forward, so moving the station aft improves offset AND
clearance and costs only thickness. 22.0 minimised thickness; 28.0 buys 7.2 mm
of clearance for 1.8 points of tip t/c. Holding the spar at today's *height*
instead of riding the midline is worse than either (tip t_scale → 2.711).

**`PIVOT_Z` = 116.1, AT THE CG.** An earlier draft moved it to 79.0 to keep the
nacelle canonical; **withdrawn** on two independent grounds — (1) owner-directed:
the pivot must sit at the CG so the centre of thrust does not move with tilt (an
off-CG pivot of 32.5 mm swings the *aircraft* CG ~9.2 mm through transition,
with the two nacelles at 28.4 % of AUW), and (2) hover ground clearance. The CG
itself then moves +6.0 mm when ESC1 relocates aft alongside ESC2 at zero added
mass, so 111.5 → **116.1**. (An earlier revision of this paragraph still read
"STAYS 111.5" and quoted the withdrawn station-22 pick; both are superseded by
the FROZEN block above.)

**OQ5 is RESOLVED, not reopened** (2026-08-29, on implementation): the trunnion
is concentric with the spar and the nacelle keeps its canonical station because
the pivot moved *inside* it. No tip-rib offset bracket is needed, and the tilt
axis is not decoupled from the spar axis.

Measured 2026-08-29 (`tools/wing_spar_station_fit.py`, exact 4-circle packing
R/r = 1+√2): the bundle circumscribes **13.28 mm**, so the 16 mm tube named in
the source conversation fits it only as 16 × 14 (1 mm wall, 0.72 mm total
clearance) and its stated `SPAR_BORE_D = 11.0` does not fit at all. Free twist
needs ~16.3 mm bore → **20 mm OD**. At 20 mm the spar must move forward; the
selected station is **28.0** (root `t_scale` 1.456, tip 2.190 — see the FROZEN
block), superseding an earlier 22.0 pick made before the station's effect on
hover clearance was measured. Holding 45.15 mm would cost a 40 % t/c tip.

- [x] **SPAR-20-1 (U1)** — DONE 2026-08-29. `tools/spar_bundle_fit.py` added
    (exact packing ratios, REF-MATH-001, refuses to interpolate);
    `wing_spar_station_fit.py` now solves the **root** `t_scale` too, reports
    solved scales as actual t/c, and reports the UNSCALED camber midline the
    fuselage must derive `SPAR_Z` from. `TILT_SPAR_ANALYSIS.md` §3.6 added.
    Verified: `--bore 20.4 --station 28` → root 1.456 / tip 2.190;
    regression `--bore 8.3 --station 45.15` still reproduces the as-built 1.550.
- [x] **SPAR-20-2 (U2)** — DONE 2026-08-29 (Rev S1e). Station 45.15 → **28.0**,
    bore 8.3 → **20.4**, `THICKNESS_SCALE` 1.00 → **1.46**,
    `THICKNESS_SCALE_TIP` 1.56 → **2.20** (both the solved 1.456/2.190 rounded
    UP per this file's own "not sitting on its own limit" convention — built
    walls 1.19 / 1.21 mm). `SPAR_Z` = **66.85**, derived from the UNSCALED
    camber midline. The Ø7 double-D is **retired entirely**, not re-purposed:
    it could not carry two 10 AWG conductors at any realistic wire OD, and its
    27.5 mm station now falls inside the spar bore. A Ø3.2 nav conduit at
    station 8.0 replaces it. Both wing STLs re-rendered, re-baked, watertight.
- [x] **SPAR-20-3 (U3)** — DONE 2026-08-29, **with two documented relocations.**
    Wing tip built: register pad (three-lobe hull — spar / AK7455 / drive-shaft
    bushing boss), spar through-bore corrected (the Rev R2 module carried
    `rotate([0,90,0])` and was cutting a CHORDWISE hole), bearing seat retired.
    - **The pinch clamp moves to the ROOT.** A Ø30 collar cannot exist in a
      22.83 mm section, and it would have nothing to do against a 5,492 mm²
      bond (~27 kN axial). Wing + bonded spar are one serviceable assembly that
      separates at the fuselage socket. Requirement published as WA-R3.
    - **The garage moves to the NACELLE.** A 10 AWG disconnect needs ~6 mm of
      height; aft of the spar the tip section falls 17.50 → 3.43 mm and that
      depth is already claimed. Requirement published as WA-R10. No hatch is
      needed — the nacelle is the cover.
    Both relocations are recorded in
    `docs/WING_ATTACH_INTERFACE.md` §3.4 / §4.4 with their measured causes.
- [x] **SPAR-20-4 (U4) — BUILT 2026-08-31 (Rev S4, §1.1.3.7) and re-derived at
    Rev S4c (§1.1.3.8).** Trunnion in `nacelle_trunnion.scad` (2 × 6704ZZ, integral
    50T ring gear), through-duct spar/hub/D-flat/collars deleted from pod and stator
    sleeve, 11-fin stator restored. `PIVOT_Z` moved 116.1 → 113.8 → **107.5** once
    the ESC bays were measured (no aft ESC station exists). Original text:
    `PIVOT_Z` **116.1** (pivot = CG stands; the CG itself
    moves +6.0 mm when ESC1 relocates aft alongside ESC2, at zero added mass);
    nacelle trunnion ring at ring-plane X ≈ 28 mm, measured envelope 53.4 mm OD,
    at the existing inter-EDF stator station; delete
    the through-duct spar bore, outboard hub, D-flat, and duct-wall collars;
    **restore the canonical 11-fin stator** (the spar tunnel and 2-fin re-index
    existed only to pass the shaft).
- [x] **SPAR-20-5 (U5)** — WING HALF DONE 2026-08-29; nacelle half is WA-R10/R11.
    Wing bore set, all constant-mm so taper cannot erode the webs:
    8.0 Ø3.2 nav 3-core · 28.0 Ø20.4 spar (carries the 4 × 10 AWG on the tilt
    axis) · 44.5 Ø6.5 AK7455 · 54.0 Ø4.4 tilt drive shaft.
    **Closes the open AK7455 item in §1.1.3.6**: the pocket was still 7 × 7 mm,
    dimensioned around the MT6701 3 × 3 QFN rejected on 2026-07-19, with a Ø3.5
    conduit labelled 4-wire I²C. Now AK7455 QFN24 4×4 on a 10 × 8 board;
    conduit Ø6.5 for the shielded SPI quad + shielded power pair per
    `TILT_ENCODER_WIRING_EMI_SPEC.md` §2.1; ring magnet ID 26 / OD 41.2 (ID 10
    could not pass over a Ø20 spar); `HALL_SENS_R` 11 → **16.8** so the IC still
    reads mid-annulus. §2.3's ≥ 15 mm intra-conduit separation is recorded as a
    **documented deviation** — unachievable in one printed bore, and both groups
    are 100 % braid-shielded, which is the actual mitigation.
- [~] **SPAR-20-6 (U6)** — SUPERSEDED as a *belt* drive by §1.1.5 (plan 004
    KTD1: a spanwise belt cannot reach an X-axis pivot without an added
    right-angle stage, so a shaft + spur pair does the same job with fewer
    parts). WING HALF DONE: Ø4.4 drive-shaft bore at station **53.6**.
    **THE STAGE IS A REDUCTION, NOT A STEP-UP** (owner direction 2026-08-29):
    the shaft turns **more than one revolution** to sweep the nacelle 140°.
    That inverts the ratio and dissolves the impossibility found under the
    step-up reading — plan 004 KTD4's C = 15 mm returned a ring PD of 10.5 mm,
    smaller than the Ø20 spar it must encircle. As a reduction the ring is the
    LARGER member and the geometry closes easily.
    **BUILT: module 0.8, 14T pinion (PD 11.2) / 50T ring (PD 40.0), i = 3.571,
    shaft 1.389 rev per 140°, C = 25.6 → station 53.6.** 36T is exactly one
    revolution (not "more than"); 54T pushes the bore to 55.2 and leaves 1.1 mm
    to the root tenon, under the 1.16 mm floor.
    **OQ1 (servo 180 vs 270) is CLOSED — the question is void.** A multi-turn
    output means the actuator is no longer a limited-rotation servo but a
    continuous-rotation gearmotor or stepper, closed on the AK7455's absolute
    angle. That also retires "travel is the binding constraint" (plan 004 KTD5)
    and makes the encoder load-bearing for CONTROL, not telemetry.
    **NEW OPEN ITEM: actuator re-select** — the DS3225 is ~17× oversized on
    torque and now also the wrong kind of device.
- [x] **SPAR-20-7 (U7) — BUILT 2026-08-30 (Rev S1g; `airframe/fuselage-mid/WBS.md`
    §1.1.1.5 WA-R1/R1b/R2/R4/R6).** Socket Y +21.00 / Z +66.85 / Ø20.4 × 18.5 and the
    80 × 60 bonded root flange are cut; `tools/wing_root_deconflict.py` reports
    CLEAR (re-run 2026-09-15). Original text — Fuselage/cargo-shell re-cut. **Was
    the gating item**: `tools/wing_root_deconflict.py` FAILS at Rev S1e with three
    findings, all one cause — the fuselage still carries `WING_SPAR_Y = +38.15`
    and `WING_SPAR_BORE_D = 8.3`.
    **THE JOINT SPLITS BY LOAD TYPE (revised 2026-08-29, owner: the centre of
    the cargo bay must stay clear).** An earlier revision asked for a 55 mm
    bonded socket; the bay's clear span starts at hull X −100 and the wall skin
    is at −81.33, so only **18.67 mm** of socket depth exists. At that depth the
    socket gives FOS 0.51 on the moment, and since capacity goes as 1/L² no
    socket the bay permits can recover it. So:
    - **socket Ø20.4 × 18.5 mm at hull Y +21.00 / Z +66.85 — SHEAR only**,
      σ 0.31 MPa, **FOS 16**;
    - **bonded root flange 80 (Z) × 60 (Y) mm on the inner sidewall — MOMENT**,
      σ 0.17 MPa, **FOS 29.2**, protruding only its own ~5 mm to X ≈ −86.
    This is **better** than the socket it replaces (FOS 29.2 vs 4.02), because a
    flange reacts over wall AREA instead of socket DEPTH. The bay requirement
    forced a better joint rather than a compromise, and **the bay is no longer
    intruded at all** — the owner-decision item that stood here is closed.
    F688ZZ deleted — a bearing there would let the spar spin under the pinion's
    gear reaction. The LG-11 coupon is **demoted here** from a gate to a
    packaging convenience (flange FOS 29.2 / 87.6 / 274.6 at 5 / 15 / 47 MPa).
    Full spec: `docs/WING_ATTACH_INTERFACE.md` §3, WA-R1/R1b/R2..R6.
- [x] **SPAR-20-8 (U8)** — CLOSED 2026-12-06 as SUPERSEDED: the F1-B servo nozzle drive (pod-mounted KST CM07 + bellcrank, NAC-64-SERVO-F1B) has no spar crank and no trunnion-datum drive; the S6 2026-11-28 triage marked this stale. Original: Re-datum the nozzle drive onto the fixed trunnion
    (a fixed datum is better than the retired rotating one); delete the spar
    crank; re-verify full iris travel.
- [x] **SPAR-20-9 (U9)** — Mass/CG/T-W re-derive (spar 96.2 → 67.5 g/pair, but
    **CLOSED 2026-12-14 (Theme N sweep, group A):** BOM swap finished: SPAR-TILT-4130, BRG-F688ZZ, SPAR-TILT-CF4, BRG-MF104ZZ and PRINT-HALL-HUB set to quantity 0 (the first four were already out of the ledger; the hub was still counted, 2 x 3.17 g, and is now excluded: the ring magnet bonds into the trunnion). In: SPAR-CF-20X16, BRG-6804ZZ (2 per trunnion), PRINT-NAC64-TRUNNION. The GT2 belt/pulley set was never adopted (spur drive, SPAR-25-1). Ledger re-written: AUW 14.842 lbm (6,732.0 g), T/W 1.408 (hover_twin_2200); datum drift, BOM mesh sync and ledger check PASS. The CF allowable REFERENCES entry stays with SPAR-20-ALLOW (procurement).
    thicker skins add), BOM swap (CF tube, trunnion bearings, GT2 belt/pulleys
    in; 4130 tube, F688ZZ, MF128ZZ, keyed-hub hardware out), `REFERENCES.md`
    entries for the CF allowable and belt spec, regenerate and re-bake.

**Standing flags (do not lose):**

- [ ] **NAC-MOULD-01 — nacelle mould-line conformance + nozzle shortening.**
    **2026-12-14 sweep:** (a) superseded by F1 (hinge at the canonical root, flaps 46.6 mm); (c) done by
    NAC-64-CANON-01.a (cowl faired into the canon). Still open: (b) the housing ovalising at the aft end.
    Owning plan: `docs/plans/2026-08-29-005-nacelle-mould-line-conformance-plan.md`
    (requirements-only). Three deviations from the canonical shell, one of them
    a flight-safety item: (a) flaps 40 → **30 mm** to cut the aft overhang
    36.1 → 26.1 mm and buy 10 mm of hover clearance; (b) close the **deferred**
    Stage 2 ovalising — the housing stands **3.2 mm** proud at Z 166.25 and
    **3.9 mm** at the shell's aft end, and the SCAD says so explicitly ("Fully
    ovalising the housing to the cowl mould line … deferred VERIFY"); the WBS
    `[x]` above covers only the cylindrical taper 35.6 → 33.5, **not** the
    ovalising. (c) intake fairing conformance — the additive blend stands
    **+5.3 mm** proud at Z 0 and crosses the canonical dome near Z 7, which is
    the wavy flange logged in the 08-26 plan's U5.
    **Structural finding:** the overhang cannot be deleted. The tandem stack
    fills the shell to 178.8 of 185.2, leaving **6.4 mm** for a nozzle that
    measures **58.1 mm** — a variable-area iris cannot fit inside a
    canonical-length nacelle. It is reduced and the residual documented.
    **OQ1 RESOLVED 2026-08-29 (owner-accepted):** **+9.8 mm on the 1.5 in gear**
    [1.5 in gear RETIRED 2026-09-06 (LG-31; LANDING_GEAR_ANALYSIS.md sec. 4.8) -- the 3.0 in flight gear is the only configuration],
    reached by combining the 30 mm flaps with station 28.0 and the ESC1
    relocation. ~1 cm is the accepted margin — downstream geometry changes must
    not silently trade it away. The compact gear stays viable.
- [x] **EDF-DATA-01 — back every EDF and ESC figure with a manufacturer datasheet or a
    **CLOSED 2026-12-14 (Theme N sweep, group A):** the current figures (2,370 gf, 24 V, 57.0 A, 1,368 W) trace to `current-specification/flight_limits.json` and the maker's manual [REF-EDF-003]; README thrust lines now cite it. The 50 mm figures (1240 g, 2232 g, 4464 g, 90 % factor) are marked historical in `deferred/aft-edf/README.md`: 1240 g is a seller listing [REF-EDF-001] and the 90 % tandem factor is ASSUMED. The 55 mm aft-EDF figures were already marked superseded. Finding raised from this audit: NAC-64-TANDEM-FACTOR (below).
    user-verified measurement (opened 2026-10-07, owner rule).** Root `AGENTS.md` §5 now forbids
    unsupported component measurements, and the propulsion figures that used to sit in `AGENTS.md`
    moved to the descriptive documents. Audit these and cite the source beside each, or replace
    the value: the 50 mm nacelle EDF thrust (1240 g each), unit mass (70 g), and 90% stator
    efficiency behind the 2232 g per nacelle and 4464 g total used in `README.md`,
    `airframe/README.md`, and `bom_revT`; the 64 mm QX-Motor figures in NAC-64; the 55 mm
    rear-EDF thrust and the ~15% bleed split in `deferred/aft-edf/README.md`. Flag any figure with
    only a seller listing as its source, and request a user measurement (thrust stand) where no
    datasheet exists.
- [ ] **NAC-64-SERVO-01 — radial nacelle scale-up for QX-Motor 64 mm tandem EDFs.**
    Owner decision, 2026-10-01: scale the nacelle cross-section radially relative
    to the unchanged aircraft, preserving the QMx canonical nacelle silhouette
    as closely as the larger propulsion envelope permits; do not uniformly
    scale the aircraft or nacelle length. Use a 64 mm thrust-tube flow diameter,
    two QX-Motor 64 mm EDFs in tandem with an interstage stator, and QF2822 spider
    mounts with four M3 holes on a 16 mm bolt circle. Retain the current axial
    length only if the measured EDF, motor-projection, stator, mount, and nozzle
    stack fits within it; otherwise stop for an explicit length/silhouette
    adjudication before geometry changes. The 41.53 mm EDF drawing dimension is
    provisional until its datums are confirmed against the physical assembly.
    QMx *Official Serenity Blueprints Reference Pack* (REFERENCES.md REF-CAD-003)
    governs exterior proportions; the existing repaired nacelle STL is a build
    reference, not authority for the enlarged exterior. Implement alongside
    `docs/plans/2026-09-28-001-feat-nacelle-nozzle-servo-drive-plan.md`, which is
    active work, not deferred to Phase 11b. Scope includes the servo-driven
    variable nozzle, 64 mm EDF/stator packaging, ESC and Flight Engineer PDB
    redesign for four 57 A candidate operating points, wiring/connectors/fusing,
    mass/CG and pivot re-derivation, aerodynamic and structural verification,
    BOM/reference updates, and bench acceptance. QX figures remain candidate
    inputs pending primary-source cataloguing and measurement; do not treat the
    60 A ESC recommendation or assumed 80 A ESC as a final selection.
    **Owner clarification — 2026-10-01:** retain the 50 mm nacelle's printed
    thrust-tube architecture, scaled to a nominal 64 mm flow diameter. Discard
    the supplied QX EDF thrust tube/shroud; the nacelle tube is the rotor's flow
    boundary. Keep the interstage stator sleeve and aft EDF spider sleeve as
    separate removable service parts, with the aft sleeve retaining the stator
    and carrying the aft QF2822 motor mount. Change that mount to four M3 holes
    on the motor drawing's 16 mm bolt circle. The external-shroud packaging
    alternative is rejected because it is not part of the selected airflow or
    service architecture. Measure the bare rotor running envelope, rotor-to-
    motor axial datum, and complete installed stack before accepting fit or
    releasing flight geometry; the nominal 64 mm flow diameter is not a rotor
    clearance measurement. Preserve the nacelle axial stations and length
    unless the owner separately adjudicates a failed measured fit.
    - [ ] **NAC-64-FIT-01 — U9 axial-fit gate FAILS on drawing values (2026-10-03,
        Claude Opus 5.5).** `tools/nacelle_axial_fit.py` reads the stations from
        the pod SCAD and lays two QF2822 stages from EDF1_Z_ENTRY 1.08 in (27.5 mm)
        to NOZZLE_RING_Z 6.55 in (166.25 mm). The QF2822 body is 2.28 in (58.0 mm)
        to its mount face (8-4.jpg) against about 1.06 in (27 mm) for the 50 mm
        stack's 2627 motor, and it hangs aft of the mount. Margin is −0.30 in
        (−7.7 mm) in the most favourable reading (stator front plate as the
        mount, rotor hub = 10.7 mm shaft protrusion) and −1.35 in (−34.2 mm)
        with the current separate 8 mm spiders. **STOP per plan Goal Capsule /
        R11:** no 64 mm geometry (U3 resize, U4, U11) is released until the owner
        adjudicates length, motor, or nozzle architecture. Dimensions stay
        VERIFY until a physical unit is measured (U9 step 3).
        **Owner adjudication — 2026-10-03 (Stab-Rabbit-coding):** stator-as-mount
        plus a shorter intake. Each stage's stator front plate is the QF2822 mount
        (no separate spider), and the intake bell is trimmed 0.31 in (8.0 mm), so
        EDF1_Z_ENTRY becomes 0.77 in (19.5 mm). The gate (ADOPTED case) passes by
        +0.01 in (+0.3 mm). That margin is too thin to release on drawing
        values; NAC-64-FIT-02 must confirm it.
    - [ ] **NAC-64-FIT-02 — measure a physical QF2822 and rotor.** Record rear-cap
        to mount-face length, shaft protrusion, rotor hub axial length and the
        bolt-circle datum; re-run `tools/nacelle_axial_fit.py` with the measured
        values before any adjudication is finalised.
    - [x] **NAC-64-GEOM-01 — motor mounts — BUILT 2026-10-04 (Claude Opus 5.5).**
        `edf_motor_mount_64mm.scad`. Owner 2026-10-03: stage 1 is ONE PIECE with
        the thrust tube (pod `edf1_nacelle_spider()` hook): QF2822 plate at
        Z 42.2 (4 x M3 CSK on Ø16, front-access), 11 free-vortex cambered vanes
        (Euler first pass, 12.0 deg at r_m — CFD/bench to confirm), hollow lead
        vane at the ESC-1 bay azimuth + Ø5 cavity conduit to the bay. Rotor 1
        services through the intake, motor 1 out AFT (can + removal path vs pod
        0 mm3). Stage 2 is the rear-removable cartridge (Z 103.7–187.86, 57.7 g)
        with its own lead vane and an axial lead-escape slot at the ESC-2 bay.
        Sleeve-zone start moved 42.2 -> 103.7; 50 mm lead-exit slot and
        retention bosses deleted at 64 mm. Rotating assembly 926 -> 900 g; CG
        111.25 vs PIVOT_Z 109.7 — RE-CONVERGE after nozzle + servo (NAC-64-PIVOT-RC).
        - [x] **NAC-64-PIVOT-RC — CLOSED 2026-11-21 (S3, Claude Opus 5.5).** PIVOT_Z is now
            single-sourced as `PIVOT_Z_64` in `nacelle_64_scale.scad` (it was re-typed 109.7 in six
            files) and iterated to the measured CG of the x1.06 pod with the KST X06 nozzle drive:
            **4.68 in (118.9 mm)**, residual +0.06 mm stbd / -0.02 mm port (gate 0.25 mm; S3 exit
            1.0 mm).  Rotating assembly 2.453 lbm (1,112.5 g) per nacelle.  The first pass (120.2)
            was on a render that had lost the stage-1 stator (inside-out vanes, see
            NAC-64-VANE-WIND); re-converged after the fix.  Re-converge again after D-SV-1 (S5).
        - [ ] **NAC-64-VANE-CFD** — confirm the 12 deg stator inlet angle (measured
            loaded rpm / swirl survey), both stages.
        - [ ] **NAC-64-LEAD-FOAM** — pour-foam plan must keep the stage-1 lead conduit open.
    - [ ] **NAC-64-NOZ-01 — 64 mm iris nozzle (plan U11) — GEOMETRY BUILT 2026-10-04.**
        `nacelle_nozzle_iris_64mm.scad` (include + radial-literal override; exit
        24.0 / 33.6 mm; closed flap angle held at 16.96 deg; all 4 print parts
        watertight single bodies). OPEN:
    - [ ] **★ NAC-64-PETAL-FUSE — owner rule 2026-10-19: "if the petals of the
        nacelles hit and break, they don't break the entire nacelle or wing with
        them."** The nozzle flaps are already the sacrificial level 2a in a crash
        (`docs/LANDING_GEAR_ANALYSIS.md` §6; the hover nozzle tips sit only 13.7 mm
        above the ground on the 3.0 in gear). Each flap root shall carry a
        frangible link — a printed or nylon shear pin in place of the PIN-3X18
        stainless hinge dowel, or a notched root section — whose breaking force
        F_b satisfies N_flaps × F_b × (tip-to-trunnion arm, ≈ 143.7 mm in hover)
        ≤ (capacity of the unison ring / nozzle housing / pod shell / trunnion +
        6804 bearings / wing spar stub) ÷ 1.25, with N_flaps = the number that can
        touch at once. Size it with the 64 mm iris (plan 2026-09-28-001 U11) and
        gate it the way `tools/lg_thigh_variants.py` gates the gear hierarchy.
        Replace `PIN-3X18` in the BOM when the fuse is chosen.
    - [ ] **NAC-64-SERVO-01 — nozzle servo drive.**  **D-SV-1 DECIDED 2026-11-21 (owner): KST CM07**
        (0.807 x 0.295 x 0.748 in (20.5 x 7.5 x 19 mm), plastic case, 25.0 ozf.in stall at 6.0 V),
        replacing the KST X06.  BOM, REFERENCES and the servo table move to it in the nozzle-servo
        plan's U1/U2 (S5.0/S5.1); pocket integration: `docs/THEME_N_DECISION_BRIEFS.md` brief E;
        rail voltage D-SV-2: brief D.
        - [ ] **NAC-64-SERVO-HOLD — the servo cannot hold the nozzle closed (2026-11-21, load study
            `docs/NOZZLE_64MM_LOAD_STUDY.md` rev 3).** Full-throttle gas load at the ring ear, closed
            at the flow-surface 75 % exit: 0.88-1.72 lbf (3.9-7.6 N) by fan model (design 7.6 N;
            hold 2.0 + 7.6 = 9.6 N, x 1.5 = 14.5 N).  By virtual work the adopted drive gives
            87-125 N per N.m (not the generator's worst-cosine 50.4): the CM07 closes on 6 V stall
            with x 1.45 over the 1.5 factor but holds closed continuously at only x 0.38.  At today's
            hinge station (brief F moves it to the canonical root).  Recommended: the L1 near-toggle linkage
            (NAC-64-SERVO-L1), continuous x 1.96 closed and x 1.94 open, 6.0 V rail.
            **2026-12-14 F1 re-check (load study section 9):** through the adopted F1-B drive the
            continuous closed hold is x 1.48 over the 1.5 factor on the 1-D design load (9.5 N gas at
            the ear) and **x 0.96 with the section 8 CFD ratio 1.65**; closed exit 75.1 % confirmed.
            The section 8 CFD ran on a mis-angled profile (69.5 % exit). **Three-mesh study on the
            corrected profile (section 10): ratio 1.51 (spread 0.43 %), so the CFD-corrected
            continuous hold is x 1.04 -- passes by 4 %, holds only to ring 0.25 deg, friction not
            included.** Fail-open net at the open stop 0.21 N (spring 2.0 N less 1.79 N suction),
            before friction: carry both into the U8 spring and friction measurement.
            - [x] **NAC-64-SERVO-L1 — SUPERSEDED 2026-11-22 by NAC-64-SERVO-F1B (F1 adopted; L1 was
                computed at the old hinge station).**
                `tools/nozzle64_linkage_ma.py`: horn 4.0 mm kept, re-indexed to -82 deg at closed;
                link 39.1 mm (was 35.5); bellcrank input arm 5.0 mm (was 4.49) at +35 deg on the
                bellcrank; servo sweep 109 deg of 120.  Continuous margin x 1.96 closed / x 1.94
                open, 6 V stall x 2.02 everywhere, 11 deg from dead centre; fail-open kept by the
                KTD3 open cup (L1 is not a latch: never over-centre, push-only).  No closed-position
                latch is permitted (owner 2026-11-21: it would contradict the fail-open
                requirement); fallback if L1 fails its checks: the next search candidate, then a
                larger servo.  Before adoption: parameterise the generator (horn index, input-arm
                phase), re-run its clearance and transmission checks, the shroud crest
                (`dorsal_shroud_resize_64.py --eval-only`), the OpenSCAD pod clearance, and pin
                bearing at the 19.5 N link force; firmware dwell limit at mid-stroke (short-time).
            - [x] **NAC-64-SERVO-VW — replace the generator's worst-cosine force chain.**
                **CLOSED 2026-12-14 (Theme N sweep, group A):** `nozzle_servo_linkage_64.py` now takes the ear force by virtual work along the stroke (MA 87-124 N/N.m, matching `nozzle64_linkage_ma.py` 87-125) and holds on the CM07 continuous 0.45 kgf.cm instead of 50 % of stall: stall 15.3 N, continuous hold 3.8 N at the ear (L1/F0 drive). Generated params unchanged. The built F1-B drive already used this method (`nozzle64_f1_drive.py`).
                `tools/nozzle_servo_linkage_64.py` multiplies each joint's worst cosine taken at
                different stroke points (50.4 N/N.m at the ear; real 87-125) and assumes 50 % of
                stall for holding.  Use the virtual-work measure of `nozzle64_linkage_ma.py` and
                the CM07's continuous rating, so the tools agree.
            KST CM07 sheet (2026-05) performance chart: continuous zone ends ~0.45 kgf.cm
            (6.25 ozf.in); holding the 0.45 lbf (2.0 N) fail-open spring needs ~5.66 ozf.in, so the
            ring ear keeps +0.05 lbf (+0.21 N) with NO flap load, at any rail voltage (continuous
            torque is thermal).  Plan 2026-09-28-001 KTD3 levers: lower the spring within the
            1.5 x friction floor, or change the lever ratio (both reopen fit-closed geometry):
            owner decision.  Bench the holding current and case temperature (plan U6).
        - [x] **NAC-64-NOZ-EXIT — exit targets set on the flow surface (2026-11-21, owner direction
            "set the nozzle exit target on the flow surface").** `nacelle_nozzle_iris_64mm.scad`
            solves phi for the inner-face trailing edge, r = R_HINGE - L sin(phi) - t cos(phi),
            and asserts it: closed 12.94 deg, open -2.54 deg (was 16.96 / 1.43 on the hinge line,
            flow exit 67.7 % / 97.1 %).  Measured from the rendered flaps: 0.945 in (24.01 mm) =
            75.0 % closed, 1.316 in (33.43 mm) = 104.5 % open.  `TAB_TIP_LIFT` 0.5 mm keeps the
            diverging open flap's lever tab off the ring face.  Flap STLs re-exported; hinge
            unchanged.  Root-region step: the clevis lobes stand to r 31.18 mm (0.8 mm inside the
            bore) over 48 deg at z 15.5, none by z 20 (loss not computed; CFD).
            - [ ] **NAC-64-NOZ-TABBOSS — the flap lever tab overlaps the housing hinge boss.**
                Found 2026-11-21 measuring the exit: the rendered flap and the housing's central
                hinge boss intersect by ~1,600-1,800 mm3 (0.10-0.11 in3) at every angle; predates
                the exit change.  Resolve the modelling interference (relieve the boss or route the
                tab) before print; check with a flap x housing boolean at open, mid and closed.
                **2026-12-14 sweep, re-measured on F1** (`nozzle64_iris_clash.py`, fresh renders): flap x
                throat 1,650-1,780 mm3 at every pose, still open; flap x flap 52 mm3 at closed falling to 0 by
                mid-stroke (confirm it is the intended shingle lap). Handed to the session holding the iris SCAD.
        - [x] **NAC-64-NOZ-FLAP-T — flaps 0.115 in (2.921 mm), DuraForm PA CF, printed FLAT (owner 2026-12-13).**
            Stiffness-sized to a 0.0067 in (0.17 mm) tip deflection under the refined-CFD load
            (`docs/NOZZLE_64MM_LOAD_STUDY.md` section 8). Flaps and previews re-published; pivot
            re-converged 106.3 -> 106.65 mm (residual +0.014 mm) and every 64 mm part re-baked.
        - [ ] **NAC-64-NOZ-LIFE — nozzle actuation life 100,000 full strokes per nozzle.** OWNER SPECIFICATION
            (2026-12-13), not from any standard. Drove the cam-slot wear choice (Brief N, decided N1, see NAC-64-NOZ-WEARPLATE) and a
            flight-software stroke counter. Verify by bench wear test before release.
        - [x] **NAC-64-NOZ-WEARPLATE — Brief N option N1, screwed (owner 2026-12-13): BUILT.** 1/16 in C51000
            bronze plate on the unison ring's cam face carries the 8 spiral slots; the printed slot is
            relieved 0.016 in (0.4 mm) per side below it. 2 x 1/16 in dowels + 3 x #0-80 SHCS from the inboard face
            into tapped bronze. +0.31 oz (8.7 g) per nozzle. Pivot re-converged to 107.25 mm, all 64 mm
            parts re-baked; pivot now 107.25 mm after the close-out review fixes (stop tab, cord groove,
            dowel and screw lengths). Open, UNVERIFIED: bench wear test (pin on C51000, 5.0 lbf (22 N),
            0.26 ft/s (0.08 m/s), 0.95 mi (1.53 km)), screw torque, dowel press bore.
        - [ ] **NAC-64-NOZ-WEARTEST — Brief N1 bench wear test (plan drafted 2026-12-13, not run).**
            `docs/NOZZLE_64MM_WEAR_PLATE_BENCH_TEST.md`: production stainless follower pin (`PIN-2X4`) on
            a straight slot flank in 1/16 in C51000 cut with the flight plates, PA CF printed slot as the
            baseline, n = 3 each; reciprocating 0.60 in (15.3 mm) stroke, 5.0 lbf (22 N), 0.26 ft/s
            (0.08 m/s), 2.6 Hz, checkpoints to 200,000 strokes (1.90 mi, 3.06 km). Accept at
            100,000 strokes: combined loss of clearance <= 0.008 in (0.2 mm), steady mu <= 0.2 (else
            feed back into the drive check), no galling, bronze below the PA CF baseline. Open: owner
            scatter factor on life and who runs it (plan section 8); ASTM G133 / G99 references require
            verification (REF-ASTM-004/005). Closes the wear entry of NAC-64-NOZ-WEARPLATE.
        - [ ] **Theme N build-guide review (2026-12-14, ce-doc-review; owner walk-through).** The guide
            (`graphical-build-guide/REVN_BUILD_GUIDE_24IN.md` Phases 0-3) was rewritten so each printed
            part, fit and fastener is named. These gaps were found in the DESIGN, not the guide; each is an
            OPEN step in the guide:
            - [x] **NAC-64-NOZ-RET-F1 — nozzle-to-pod retention under F1.** The housing's two radial #2-56
                  inserts (az 302/316) were reached by captive screws through the F0 spine extension, which
                  F1 removed. DONE 2026-12-14 (owner: pod ears + #2-56): `f1_nozzle_ears()` in
                  `nacelle_pod_64mm_tandem.scad` adds two 9 mm ears on the pod's aft rim over the bosses
                  (0 mm3 overlap with the housing, 0.48 mm minimum clearance, 0.48 g per pod); 2 x #2-56 x
                  3/16 in button-head (`SCREW-256-BH-NOZ64`) into `INSERT-256-BRASS-NOZ64`; joint
                  J-NOZ64-POD-EARS; guide 2B-2 step 6, card 13. Pods re-baked; pivot residual +0.058 mm
                  (was +0.031). OPEN: screw torque and insert pull-out (UNVERIFIED), first fit check.
                  MASS-01 (2026-12-14): +1.43 g per side; need: nozzle retention under F1; nylon screws (−0.5 g) rejected for creep on a gas-loaded part. AUW 6,735.0 → 6,737.8 g.
            - [x] **NAC-64-TRUN-AXIAL — axial retention of the nacelle on the spar stub.** DONE 2026-12-14
                  (owner R-E; `docs/TRUNNION_POD_INTERFACE_BRIEF.md` §11). Outer races: printed
                  1-3/8-16 UN retaining ring (PRINT-NAC64-TRUN-RETAINER). Nacelle: tangential brass
                  wire lock (KEEPER-WIRE-NAC64, J-NAC64-KEEPER-WIRE) through a groove in the pod
                  collar's keeper band and two ribs on the bonded tip fairing; inner races slip on
                  the stub, so the nacelle slides off once the wire is pulled. Verified on the meshes:
                  locks both ways, 0 mm3 clashes at rest and over -6..141 deg, 30 mm removal slide
                  clear. OPEN (bench): printed thread coupon, wire running wear.
                  MASS-01 (2026-12-14): ring +1.93 g, extension about +1.6 g, collar band about +2.0 g per side; keeper wire cut to nylon (−1.45 g per side, AUW 6,748.7 → 6,745.8 g); ring/extension shortening about −1 g per side pending the thread coupon.
            - [x] **NAC-64-TRUN-INSTALL — the trunnion could not be fitted into the pod.** DONE
                  2026-12-14 (owner I-A, then I-C): pod register opened 38.1 -> Ø42.4, trunnion
                  register band Ø42.3; enters from the wing side, ring end first (opening r 21.18 vs
                  widest trunnion part r 20.80; pod-trunnion overlap 0 mm3). Guide 2A-1 rewritten.
            - [x] **NAC-64-TRUN-BOLTS — the 3 x #4-40 flange screws could not be fitted.** DONE
                  2026-12-14 (owner I-C): 3 x #2-56 x 1/4 in brass SHCS on Ø50.34 at 175.4 / 252.5
                  / 329.6 deg; collar rim and flange Ø57.6; holes 0 % roofed; nav port pinned at
                  r 24.15. Tip fairing rescaled (bore r 29.8, outer half-thickness 31.8, +6 %);
                  pods, trunnions and fairings re-baked; nacelle 1007.4 g; pivot residual +0.051 mm.
                  MASS-01 (2026-12-14): flange and register about +1.3 g, fairing +0.33 g per side; I-C is the lightest removable option (I-B bond-only is lighter but permanent); #2-56 hardware −0.81 g per side. I-A + R-E then I-C: AUW 6,732.0 → 6,748.7 g.
            - [ ] **NAC-64-FAIR-CFD — re-run the OD-17 junction CFD for the +6 % tip fairing.** The
                  I-C rim made the fairing thicker (outer half-thickness 30.0 -> 31.8 mm); the
                  junction drag figure is stale until re-run (tools/od17_junction_cfd).
            - [ ] **NAC-64-ASM-POD-MANIFOLD — nacelle64_assembly_check.py cannot load the pod.** The
                  local pod render is not one manifold even after fix_nonmanifold (pre-existing:
                  the cff9fb4 pod fails the same way), so the tool aborts; loaded body by body,
                  the pod comes in empty and its pod-relative checks are void. The wing-fixed wire
                  check over the sweep ran and was 0 mm3 (2026-12-14).
            - [ ] **NAC-64-NAV-CROSS — the nav 3-core has no path across the tilt joint (found
                  2026-12-14).** The pod's WA-R11 nav port (az 210 deg) ends under the trunnion flange,
                  which is solid there, and no design takes the wing-fixed lead through 147 deg of
                  relative rotation. Needs a crossing design (slot or clock-spring loop in the joint
                  gap, or a route through the spar bore against the EMI separation rule).
            - [x] **NAC-64-TILT-STOPS — mechanical tilt hard stops.** DONE 2026-12-14 (owner: shaft-slot
                  ends). The wing-fixed 4 mm drive shaft is the stop pin; the trunnion flange's shaft slot
                  ends (`nacelle_trunnion_64mm.scad` SLOT_A0/A1) stop a loose brass sleeve
                  (`SLEEVE-TILT-STOP`, 3/16 in OD) at -6 / +141 deg, 1 deg beyond the -5 / +140 soft
                  limits (STOP_MARGIN ASSUMED). Contact angles checked on flange sections of the render.
                  Stall bound (efficiency 1): 3.74 N.m (33.1 lbf.in) at the trunnion, 145 N (32.7 lbf) at
                  the slot end, 12.2 MPa (1,770 psi) projected bearing; the SLS PA12-CF bearing allowable
                  is not in REFERENCES (UNVERIFIED). Joint J-TILT-HARD-STOP; guide Phase 3 steps 4 and 10;
                  card 11. Trunnions re-rendered and re-baked. The pod's pinion relief keeps the old
                  -6..151 deg sweep (larger than needed, harmless). OPEN: impact load at full slew rate.
                  MASS-01 (2026-12-14): +0.2 g per side (brass sleeve); omitting it puts steel on PA-CF at the 145 N stall bound. AUW 6,737.8 → 6,738.3 g.
            - [ ] **NAC-64-TILT-BUSH — seats for the 4 x BUSH-TILT-4MM (4 x 8 x 5 mm) bushings.** The wing and
                  hull carry only the 4.4 mm running bore; the tip-pad boss (r 5 mm) cannot hold an 8 mm
                  flanged bushing with a 2.0 mm wall.
            - [ ] **NAC-64-ESC-RETAIN — how each OSESC-NAC hinged board pair is held in its bay.** Bays and
                  covers exist; board retention is not specified.
            - [ ] **NAC-64-SPAR-LEN — overall spar cut length.** Stub protrusion is set (20.5 mm,
                  `SPAR_TIP_PROTRUSION_64N`); the overall length after the OD-17 joint shift is not stated.
            - [ ] **NAC-64-TRUN-C0 — re-run the trunnion bearing load for the 6804ZZ stack.**
                  `docs/NACELLE_64MM_VERIFICATION.md` §5b still carries the retired 6704ZZ pair (653 N per
                  bearing, 89 % of C0).
            - [ ] **NAC-64-SAE-PINS — SAE substitution review for the remaining metric pins and screws:**
                  PIN-3X18, PIN-2X4, the bellcrank and brake dowels, HALL-SCR-M2-BRASS and the pinion's
                  ISO 8752 spring pin (AGENTS.md section 5; only the QF2822 M3 and gearmotor M2.5 screws are
                  named exceptions).
            - [ ] **Stale servo item:** confirm the 2026-11-29 "AFT CM07 lug hole lands in the bellcrank
                  sweep" item (NAC-64-SERVO-F1B) is closed by Brief L option 1 (#1-72 nut plate, 2026-12-06).
        - [ ] **NAC-64-NOZ-FATIGUE — CF-PA12 flexural fatigue coupons (ASTM D7774-22, flap depth, built flat)
            commissioned 2026-12-13** (`docs/coupon-requests/` section 3a). Closes the "no CF-PA12 S-N data" gap.
        - [x] **NAC-64-NOZ-BALANCE — REJECTED 2026-11-21 (owner): "keep the nozzle hinges aligned to the
            root of the canonical nozzle petals".  Moving the hinge aft goes away from the canonical
            root; the owner wants it moved FORWARD to the root with longer petals (NAC-64-NOZ-ROOT,
            brief F).  (First recorded as "the hinge does not move": a misreading, corrected.)** Original proposal: balance the flaps (2026-11-21). Centre of pressure 0.48-0.49 in
            (12.3-12.6 mm) along the 35 mm wetted face at every angle and fan model; a hinge 10 mm
            aft cuts the closed design load at the ear 10.8 -> 2.2 N and keeps the gas opening
            (fail-open) at every angle with 2.3 mm to the c.p.  Confirm the c.p. by axisymmetric
            CFD (openfoam-cfd) before moving the hinge; >= 13 mm the gas closes the nozzle.
        - [x] **NAC-64-NOZ-ROOT — nozzle hinge at the canonical petal root, petals to the canonical
            **CLOSED 2026-12-14 (Theme N sweep, group B):** built: P64_NOZ_LAYOUT "F1" is the default since the S5 flip (2026-12-06; `nacelle_64_scale.scad`). Open follow-ons stay in their own items (ROOT-ESC, SERVO-HOLD).
            tip (owner direction 2026-11-21; brief first: `docs/THEME_N_DECISION_BRIEFS.md` brief F,
            `tools/nozzle64_hinge_root_brief.py`; DECIDED F1, owner 2026-11-22: bellcrank drive first, then
            the B80 and lead-slot clashes).** Canonical root
            Z 6.90 in (175.3 mm) on the sides and ventral surface, dorsal cowl to Z 7.76 in
            (197 mm), tail Z 8.71 in (221.1 mm); today's hinge is 1.53 in (38.9 mm) aft of the
            root.  F1: flaps 46.6 mm, P64_Z_NOZ 199.13 -> 160.25, gas at the ear x 1.28, -159 g
            AUW, pivot -7.2 mm, hover clearance +21.1 mm (corrected 2026-11-22: off-axis CG basis).  Blocking conflict: A1 bay B80 overlaps
            the new housing zone (4,060 mm3); also A324 0.40 mm, CM07 0.48 mm, motor-2 lead slot,
            brief E's cover-screw site, R11 assert.  Supersedes the drive geometry of
            NAC-64-SERVO-L1 if adopted.
        - [x] **NAC-64-SERVO-F1B — F1 nozzle drive: bellcrank design done 2026-11-22 (owner direction:
            **CLOSED 2026-12-14 (Theme N sweep, group B):** built: F1-B is in the servo SCAD and selected by P64_NOZ_LAYOUT; the hold re-check is load study sections 9-10 (NAC-64-SERVO-HOLD).
            add a bellcrank for mechanical advantage); build it into the tools and SCAD.**
            `tools/nozzle64_f1_drive.py` (PASS): CM07 shaft az 275.9 deg, Z 137.35 (17.9 mm
            forward); 7.5 mm horn, 13.9 mm link, radial-pin bellcrank at az 268.2, Z 146.0,
            r 42.5 (arms 10.8 / 9.8 mm), 16.4 mm push rod into the open cup.  Continuous x 1.83
            closed and x 2.46 open over the 1.5 factor, 6 V stall x 1.70, >= 20 deg from dead
            centre.  Mesh check: no clash with retained parts (brief F, F1-B).  To do: generator
            (`nozzle_servo_linkage_64.py`) and SCAD with the F1 station, pocket / cover / screw 1
            moved forward, ring rod-clearance cut re-made, horn standoff confirmed on hardware.
            Supersedes NAC-64-SERVO-L1.
            - [x] S5 build start (2026-11-28): the iris renders with FLAP_LENGTH 46.6 (solve 9.93 /
                **CLOSED 2026-12-14 (Theme N sweep, group B):** done in S5: cam re-derived, pocket/cover moved, generator run; pivot re-converged (107.25 mm, 2026-12-13).
                  -1.97 deg, no asserts). The pod at P64_Z_NOZ 160.25 fails R11
                  (EDF2_Z_EXIT <= NOZZLE_RING_Z) as Brief F predicted. R11 RESTATED 2026-11-28 as a
                  radial gate: at F1 the can tail is 1.65 mm aft of the hinge and the closed flaps'
                  inner face (31.7 mm) clears the Ø27.80 can by 17.8 mm (>= 2.0 required). Next: trim the pod skin aft of the root and the stage-2 liner to the housing face,
                  move the CM07 pocket / cover / screw, re-derive the cam, and run the F1-B generator.
                  Pivot converges after S5 (owner 2026-11-28).
            - [x] F1-B clash with the CM07 published shaft offset (4.99 mm) FIXED 2026-11-29: servo
                  shaft Z 137.35 -> 136.65 (-0.7 mm) and horn 7.51 -> 7.71 mm (+0.2, to hold the
                  sweep <= 115 deg). `tools/nozzle64_f1_drive.py` PASS: 0 case-clearance
                  violations (was 3, bellcrank arms), sweep 112.2 deg, dead-centre >= 20.1 deg,
                  end margins 1.80 / 2.24, 6 V stall worst 1.68. Mid-stroke continuous margin
                  stays 0.42 (unchanged; holds to ring 1.2 deg). Still open: lug envelope and
                  the two screw bosses in the pocket (SCAD pocket work).
            - [x] **S5 FLIP DONE 2026-12-06: F1 is the default** (`nacelle_64_scale.scad`, the iris and
                  the Makefile `NOZ_LAYOUT ?= F1`; `make NOZ_LAYOUT=F0` rebuilds the old layout). Every
                  64 mm nacelle part was re-rendered and hull-baked (`make -B stls`, manifold backend,
                  --hardwarnings: all NoError; bake re-read error <= 1.53e-05 mm).
                  - **Pivot converged:** PIVOT_Z_64_F1 4.19 in (106.3 mm), residual -0.01 mm
                    (S5 record; superseded 2026-12-13: 4.22 in (107.25 mm) after the 0.115 in flaps and the
                    N1 wear plate, NAC-64-NOZ-WEARPLATE)
                    (`nacelle_mass_cg_64.py` fixed point: 106.7 -> 106.3). F0 keeps 118.2. Rotating
                    assembly 2.16 lbm (980.5 g). Hover arm 114.9 mm; 3.0 in gear clearance +1.26 in
                    (+32.0 mm).
                  - **Gates:** `nacelle64_assembly_check.py --stage all` on both renders passes. Port
                    was checked X-mirrored into the tool's +1 frame and matches stbd. Results: pinion
                    pocket 0; S2 `--stage wires` OK (bend R 16.5 / 22.0 mm, wire to duct
                    3.42 / 2.24 mm, no overlaps); disconnect bay 91 % solid, mouth clear.
                    `check_nacelle_deps --strict-parts` PASS; `check_datum_drift` PASS;
                    `check_bom_mesh_sync` PASS after `--write` (pod 462.7 -> 328.8 g, cartridge
                    65.1 -> 41.8 g, flaps 3.2/3.5 -> 4.1/4.4 g, ESC cover 7.4 -> 6.4 g);
                    `auw_ledger --check` PASS: hover_twin_2200 AUW 14.64 lbm (6,642 g), T/W 1.43
                    (was 15.28 lbm / 1.37). Brief J webs pass on both sides (>= 2.6 mm).
                  - **Carried, identical on F0:** static pod x trunnion 28 mm3 and pod x cartridge
                    7 mm3; trunnion x pinion 3-26 mm3 over the sweep.
                  - **Tool version:** this OpenSCAD snapshot writes 66 zero-area faces on the throat's
                    Z 0 face (F0 too). The throat is a valid manifold after a vertex merge (manifold3d
                    NoError, genus 1, 23,683.92 mm3), so trimesh's "not watertight" is the slivers only.
                  - **Fixed in passing:** the assembly check read a non-existent
                    `nacelle_nozzle_*_64mm_stbd.stl` (now `_stbd_print.stl`); PRINT-SPAR-COLLAR was
                    classified in the AUW ledger (issue #318 gate).
                  - **Pre-existing, not this change:**
                    `test_tail_strike_requirement::test_gear_tool_regression_at_13_lbm` fails at HEAD
                    too.
            - [x] F1 build behind a switch (2026-11-29): `nacelle_64_scale.scad` P64_NOZ_LAYOUT
                  "F0" (default, as built) | "F1" (P64_Z_NOZ 199.13 -> 160.25). F0 renders
                  identical to before (volume, bounds, facets). Done under F1: pod aft trim
                  (`f1_pod_aft_trim()`, everything aft of the housing face except the dorsal
                  cowl tongue az 250-292), -66,310 mm3 (~72 g PA CF) per pod, watertight; the
                  stage-2 liner follows (Z_AFT = P64_Z_NOZ - 3). Open before the flip: the L1
                  servo SCAD is placed off P64_Z_NOZ (NSV_DZ) and slides 38.9 mm forward
                  under F1 -- replace it with F1-B (pocket, lugs, 2 bosses, cover, screws);
                  regenerate the dorsal shroud; cam; iris flaps 46.6; tools reading
                  P64_Z_NOZ as the F0 baseline (nozzle64_hinge_root_brief) -> P64_Z_NOZ_F0.
            - [x] Dorsal shroud regenerated for F1 (S5, 2026-12-06): `dorsal_shroud_resize_64.py --f1`
                  sizes the canonical shroud over the F1-B envelope (3,314 points: arms, link, rod over
                  the stroke, CM07 body + lugs) -> K_H 1.000, K_Z 1.00; least margin 0.091 in
                  (2.32 mm) beyond CLR + SKIN at r 48.45, az 256.8, Z 141.9. So under F1 no resized
                  shroud is added (`nsv_outer()` = canonical shell; `nsv_pod_adds()` F0-only shroud).
                  F1 pod: watertight, 292,406 mm3 (-12,958 mm3, about 0.5 oz (14 g) PA CF); same residual
                  0.76 mm3 void. Drive tool PASS (skin margin 3.75 mm, web margin +0.16 mm). F0
                  unchanged.
            - [x] P64_Z_NOZ_F0 (code review P2-2, 2026-12-06): `nozzle64_hinge_root_brief.py` and the
                  L1 generator `nozzle_servo_linkage_64.py` read `P64_Z_NOZ_F0`, so `P64_NOZ_LAYOUT=F1`
                  no longer shifts their F0 baseline.
            - [x] Iris flaps 46.6 mm and F1 cam (S5, 2026-12-06): `nacelle_nozzle_iris_64mm.scad` reads
                  P64_NOZ_LAYOUT (local default "F0", set by -D); F1 FLAP_LENGTH 46.6 (PHI 9.93 / -1.97,
                  asserts pass). With the F0 2.0 mm follower band the tab grew to TAB_Z 9.45 and
                  dug 115 mm3 into the unison ring face (`tools/nozzle64_iris_clash.py`); the F1 cam
                  band is re-derived to 36.0 -> 37.5 mm (TAB_Z 7.06, F0 7.16) over the same 23.75 deg
                  ring stroke: flap^ring 0 over the stroke, 0.27 mm3 at the open end (F0 1.05,
                  pin at the slot end). The ring's rod-clearance cuts now follow the F1-B rod
                  (`nsv_f1_rod_*_ring_frame`, NF1_*); a `use`d file cannot see -D. F0 ring, flap and
                  throat unchanged (volume and bounds). Frictionless ear load unchanged (9.80 N,
                  virtual work). ESTIMATE, bench item (KTD3 U8): the shallower spiral (lead about
                  5.6 deg, F0 7.4) lowers the slot's friction efficiency from about 0.40 to 0.32 at
                  mu 0.2 (ASSUMED), so friction torque rises about x1.25 -- REQUIRES the bench test.
                  Carried, same as F0: the solid hinge knuckles overlap the throat
                  (about 1,600-1,760 mm3, F0 1,620-1,815); at closed the master and seal shingles
                  overlap 65 mm3 (F0 43). Both are modelling conventions to confirm before printing.
            - [x] L1 -> F1-B swap in the servo SCAD (2026-11-29, in progress): F1-B is emitted by
                **CLOSED 2026-12-14 (Theme N sweep, group B):** done: F1-B is the built drive (S5).
                  `nozzle64_f1_drive.py --scad` (`nozzle_servo_f1b_params.scad`, NF1_*, with the
                  solved non-linear bellcrank/horn tables) and selected by P64_NOZ_LAYOUT (NV_*).
                  Under F1: CM07 lug envelope cut + 2 M2 heat-set inserts; cover span Z 115-158.25;
                  bellcrank disk sized from the longer arm. F0 pod still renders identical.
                  `tools/nacelle_64_scale.py` parses the switch (strings, ==, ternary; env override
                  P64_NOZ_LAYOUT), with tests. FINDING: the CM07 LUGS (not checked by the
                  2026-11-22 search, body box only) run through the bellcrank: 394 arm samples +
                  the pivot boss; the drive tool now checks lugs and reports FAIL. A >= 3 mm
                  forward servo shift clears it (4 mm taken for margin: all gates pass), but puts
                  the forward lug at Z 113.1 and, with the 4 mm cover and the owner's 10 mm
                  buffer, the keep-out at ~Z 99, 6 mm into ESC A logic (ends Z 105.4; hardware gap
                  7.7 mm). Also open: aft cover screw (Z 155) half in a void.
            - [x] F1-B RE-SOLVED 2026-11-29 (owner: "resolve F1-B, be ready to update issue 23"):
                  new `tools/nozzle64_f1b_search.py` (differential evolution over the 11 design
                  variables, every drive gate as a penalty). Gates added to the drive tool: CM07
                  lugs in the case model, lugs >= 2 mm from the housing face, servo + chain in the
                  servo keep-out band (lower edge 244 -> 249 deg: measured, ESC A power bay's cover
                  recess reaches az ~246.4 at r 43).
                  **CORRECTED 2026-12-05:** the 10 mm owner buffer behind this lug limit (119.4 /
                  121.35) was
                  retired on 2026-11-30 (Brief K, standoff audit); the current limit is lug Z >= 116.6
                  and every servo-to-ESC web >= 2.6 mm. This dated text is kept as the record; do not
                  cite it as current.
                  Lug-forward limit 119.4 = ESC A logic bay end
                  105.4 + owner 10 mm buffer + 4 mm cover lead (121.35 is infeasible; 119.4 keeps
                  the full buffer to the real bay). Issue #23 NOT affected. Result (seed 1): pivot
                  az 269.6 / Z 151.0 / r 39.0, arms 7.49 / 7.49, horn 7.03, servo az 280.6 shaft
                  Z 138.9; PASS: sweep 109.1, dead-centre 25.9 all joints, ear transmission 60.0
                  (at the limit), end margins 1.30 / 2.55, stall 1.78, mid-stroke continuous 0.44.
                  SCAD measured: pocket -> ESC A bay wall 2.24 mm; cover screws re-sited
                  (252.5/118, 289.5/118, 251/156) all solid to 2 mm; forward lug insert solid.
            - [x] OPEN (owner): the AFT CM07 lug hole lands in the moving link/bellcrank sweep
                **CLOSED 2026-12-14 (Theme N sweep, group B):** decided by Brief J: J1a (owner 2026-12-06).
                  (35 % of the 2 mm boss ring inside the 0.6 mm-clearance sweep; 64 % solid). The
                  CM07 holes sit 2 mm past each body end, so the boss also meets the case pocket.
                  Options: retain the aft lug by the cover (pad), a short screw with less engagement,
                  or re-run the search with an aft-boss clearance gate.
                  F1 render: main body watertight; zero-volume sliver bodies to clean at the bake.
            - [ ] **NAC-64-SERVO-THERMAL — CM07 heat path (ESTIMATE, 2026-11-30, standoff audit).**
                  `tools/servo_thermal_standoff.py`: in its 0.6 mm air gaps the CM07 case runs 108-126 C
                  in a 40 C hover whatever the wall to ESC A's power bay (2 -> 3 mm changes < 2 K), so no
                  thermal standoff is reserved. Required instead: seat the case on the duct-cooled floor
                  through a 0.5 mm thermal pad (58.6-60.8 C for PA CF k 0.8-1.2; 65.6 C at k 0.45, just
                  over the 65 C rating; 74-85 C at k <= 0.25). Close by measuring PA CF through-plane k or a bench test at the hot-day
                  case; bay air (issue #23), ambient and servo heat are ESTIMATE / ASSUMED.
            - [x] **NAC-64-SERVO-COVER — F1 servo cover retention (owner decision 2026-11-30: forward
                **CLOSED 2026-12-14 (Theme N sweep, group B):** the item's own text records it DONE 2026-12-05.
                  tongue under a skin lip; every cover screw aft or on the sides, on floor-anchored
                  bosses clear of the moving sweep).** Basis: the 2026-12-01 rim scan found no site on
                  the cover rim with a full 2.0 mm wall round an M2 insert (J1a and J2).
                  DONE 2026-12-05 (F1 only; F0 renders identical, surface deviation 0.0 mm):
                  (1) TONGUE AND LIP. The lip is the skin kept over the first 2.5 mm of the opening
                  (NSV_LIP_L), 2.0 mm thick (NSV_LIP_T, AGENTS.md sec. 7), over a 1.6 mm tongue in a
                  slot 0.6 mm taller (2 x SLS 0.3); the tongue is set in 1.5 deg from each side so the
                  lip has ends, and a bridge joins it to the cover panel aft of the lip. The lip lies
                  INSIDE the opening's footprint, so the forward web to ESC A's logic-bay rebate is
                  unchanged (Brief K K1). The lug slot runs through the lip; the cover carries a tab
                  over it. Cover and pod overlap 0.0 mm3 (render). Fit: the cover goes in tilted
                  about 2.5 deg (1.6 mm aft-end lift over its ~37 mm length), which moves the tongue
                  <= 0.11 mm inside its 0.3 mm gaps (geometry, not tested on hardware).
                  (2) BOSS-SITE SEARCH, `tools/servo_cover_bosses.py` (render, exact signed distance
                  `tools/mesh_field.py`): boss = M2 x 3 heat-set insert Ø3.2 x 4 + 2.0 mm wall
                  (Ø7.2), radial, from the pocket floor to the cover's inner face, clear of the drive
                  cut set and the servo's lift-out path; insert to ESC A's cut >= 2.6 mm (K1); screw
                  centre >= 3.6 mm from every opening edge (Brief K).
                  FINDING: on BOTH J1a and J2 no site inside the opening passes (best -1.7 mm on the
                  forward band, -1.9 mm aft-lower, -2.0 to -2.3 mm aft-upper). The drive fills the
                  opening. Bosses clear the drive only (a) above the opening's upper edge, az ~297-306,
                  Z ~117-148, and (b) at the aft-upper corner, az ~286-292, Z ~150-158, where the
                  3.6 mm edge rule fails them. The lower side cannot take a screw: below az ~251 the
                  insert fails the 2.6 mm web to ESC A's power bay. OPEN (owner): widening the opening's
                  upper edge moves a visible panel line (AGENTS.md sec. 5 canon rule), and the lower
                  edge would then be held only by the tongue and the panel. Options for the decision
                  are in Brief J's re-issue (docs/THEME_N_DECISION_BRIEFS.md).
                  The two forward F1 cover screws (Z 118; code review P1-1) are removed: no screw goes
                  forward under the owner's decision. The aft one (253 / 156) stays until the boss
                  sites are decided.
            - [x] Aft screw: #1-72 UNF socket head cap, 3/16 in (owner 2026-12-06: SAE, hex socket); plate
                  drilled #53 and tapped #1-72; 1/16 in short-arm key; head clears moving parts 2.21 mm.
                  Part: Fastenere 842176101361 (1-72 x 3/16; head 0.118 x 0.073, 1/16 hex; drawing in
                  airframe/datasheets). Tap drill No. 53 (0.0595 in) verified (American Fastener chart).
                  Socket depth unknown: accepted by the owner 2026-12-06.
            - [x] Socket-cap access checked (2026-12-06): 9.52 mm above the head to the pod, moving parts
                  clear at 25-75 % stroke; 60 deg key swing out through the opening. Install at mid-
                  stroke with a 1/16 in L-key, short arm cut to <= 9 mm. No external hex needed.
            - [x] Cover inserts: M2 heat-set in the az 300 bosses (owner 2026-12-06); Keensert KNCA + 3M 2216
                  is the fallback. Open: pull-out / torque-out coupon in DuraForm PA CF.
            - [x] Aft lug nut -> shop-made steel plate 3.8 x 3.8 x 1.2, centred hole drilled 1.6 and tapped
                  M2 x 0.4 (owner 2026-12-06); slot clearance 0.3/face; walls 1.5 / 1.55 / 1.88-2.2 mm.
            - [x] Aft lug: M2 rectangular nut 4.2 x 4.0 x 1.2 (thread offset 1.9 from the case side;
                  13.0 mm2 bearing vs 10.1 hex) + compression sleeve Ø2.8/Ø2.1 x 2.1 (owner
                  2026-12-06). Pedestals cut by nsv_sweep_tight() (per-part hull, pad 2 CLR + 1.45);
                  slot end wall 1.82-2.15 mm. Nut and sleeve dims REQUIRE VERIFICATION (source parts).
            - [ ] Two pre-existing touching (non-manifold) edges in the pod at r ~37, az 271-276,
                  Z 144-150 (eight in earlier renders); trace and remove.
            - [x] Drive tool on the as-built lug scheme (2026-12-06): no forward hole; aft plate slot, sleeve
                  and screw hole in the ESC web; aft pedestal +1.6 (trimmed samples reported). PASS,
                  web margin +0.16 mm, pedestal violations 0.
            - [x] Cover bosses re-checked as built (2026-12-06): boss +2.32, web +1.73, edge +1.50/+1.52 mm
                  at az 300 Z 127.5 / 146 (servo_cover_bosses.py keep-out now uses nsv_sweep_tight()).
            - [x] Cover option A (owner 2026-12-06, Brief L): opening upper edge az 292 -> 306; M2
                  bosses Ø7.2 at az 300, Z 127.5 / 146 with Ø3.2 x 4.3 inserts; aft-lower screw
                  (sealed void) removed; zero cover/pod overlap; ESC web 3.02 mm.
            - [x] Spring tab sized (2026-12-06, tools/brief_l_spring_tab.py): 301 Full Hard (ASTM A666)
                  0.381 x 6 mm, 20 mm free, 1.5 mm install deflection; preload 3.0 N (worst 2.2 N
                  >= 1.94 N limit), 414 / 601 MPa at preload / design. 6 mm strip route re-checked:
                  >= 0.66 mm clear of pod and cover, contact at Z 125.
            - [ ] Forward-lug spring tab (0.3 mm stainless, clamped on the Z 127.5 boss, presses the lug
                  edge at Z 124; route >= 0.79 mm clear): strip width/rate, relaxation, cover recess,
                  and the cover aero load.
            - [x] Tongue corner bridges 5 -> 8 deg (owner 2026-12-06), checked at 5 / 8 / 11 deg on
                  J1a: cover one body, zero overlap, no new loose bodies; cover +14.6 mm3.
            - [x] Tiny sealed void 0.76 mm3 in the pod at az 319, r 37, Z 148-153. FIXED 2026-12-06:
                  `hollow_cavity()`'s 48-facet grid dips within 0.18 mm of `cavity_duct_wall()`, cutting
                  a 0.78 mm3 lens off the cavity (a trapped-powder pocket). The sector is now kept solid,
                  X-mirrored for port (az 215-228). Both pods watertight, no void above 0.002 mm3.
            - [x] BRIEF J (owner 2026-11-29: "full /decision-brief, it hits multiple disciplines") --
                **CLOSED 2026-12-14 (Theme N sweep, group B):** Brief J DECIDED J1a (owner 2026-12-06), `docs/THEME_N_DECISION_BRIEFS.md`.
                  aft CM07 lug retention. IN PROGRESS. Facts so far:
                  (1) BUG FIXED: under F1 the dorsal shroud (generated round L1, added after the
                  pod cuts) refilled 2,818 mm3 = 89 % of the F1 servo pocket; it now has the drive
                  cuts removed (F0 unchanged). Every earlier F1 'solid' probe near the servo was
                  contaminated by it.
                  (2) With the pocket open there is NO pod material at the aft lug hole: a column
                  under the lug floats (135.6 mm3 loose body). A real boss is a PEDESTAL from the
                  pocket floor to the lug; `nozzle64_f1_drive.py` now gates it (in_bosses) and the
                  committed design FAILs it.
                  **CORRECTED 2026-12-05:** the 10 mm owner buffer behind this lug limit (119.4 /
                  121.35) was
                  retired on 2026-11-30 (Brief K, standoff audit); the current limit is lug Z >= 116.6
                  and every servo-to-ESC web >= 2.6 mm. This dated text is kept as the record; do not
                  cite it as current.
                  (3) Pedestal search vs forward-lug limit: Z 119.4 (owner 10 mm buffer) not found;
                  118.4 (9 mm) margin 0.233; 117.4 (8 mm) 0.302; 116.4 (7 mm) 0.327.
                  (4) NEW FINDING: the 3 cover-screw M2 inserts render as sealed voids (bore r
                  38.6-44 ends under the ledge surface); check against the ledge radius (also F0).
                  **CLOSED for F1 2026-12-06:** the F1 cover screws sit in the floor bosses (Brief L
                  option A) and the default F1 pods have no void above 0.002 mm3 (both sides, after
                  the cavity-scrap fix). F0 is the legacy layout and is not re-checked.
            - [ ] Re-check the F1 / F1-B walls against the SLS material study (owner 2026-11-22:
                  "use the thicknesses derived from the material studies"), not the 2.0 mm
                  fallback used in brief G panel 3: docs/SLS_MIN_WALL_THICKNESS.md gives
                  LOAD-BEARING free-standing PA CF 0.110 in (2.8 mm) any orientation, 0.077 in
                  (2.0 mm) with XY fixed on the drawing (stiffness parity), before each part's own
                  load check.  The 2.5 mm gas-loaded flaps pass only if the drawing fixes XY (superseded 2026-12-13: flaps
                  0.115 in, printed flat, NAC-64-NOZ-FLAP-T);
                  bellcrank bosses and the CM07 pocket-to-liner wall are joint/boss walls (the
                  study excludes them: insert wall >= 2.0 mm rule).
        - [ ] **NAC-64-NOZ-ROOT-ESC — F1 x A1: the 70 A ESC does not fit the OD-3 bays under F1
            (2026-11-22; owner decision: shorter 70 A board; space requirements in
            Stab-Rabbit-coding/Open-Secure-ESC issue #23).**
            `tools/esc80_cooptimize.py tools/esc70_design_f1.json` (bays end by Z 158.25, servo
            keep-out moved with F1-B): ESC A -14.3 mm (logic; power -4.7), ESC B -25.7 mm (logic
            bay 12 mm long); today +3.2 / +18.1.  Bays forward to Z 60 recover A to -4.7 but not B.
            Per-face envelope: A power 1,360 / A logic 796 / B power 1,574 / B logic 408 mm2 against
            1,520 (power) and 1,282 (logic incl. creepage and interconnect) needed.
            Forward room with the pivot at the CG (`tools/esc_f1_pivot_iter.py`, 2026-11-22): bays
            forward to the Z 47.9 web (skin-limited to Z 67.4) and the pivot re-converged to
            Z 109.73 (-9.1 mm from today; corrected 2026-11-22 to the off-axis CG basis) ->
            ESC A -0.94 mm, ESC B -15.7 mm (logic, between the trunnion keep-out and the
            housing); per ESC +81 / -29 mm2 per face, so the remaining gap is mostly
            power/logic partitioning.  Pivot move: hover clearance +34.8 mm on the 3.0 in
            flight gear.  **Owner decision 2026-11-22: G1** (brief G,
            docs/THEME_N_DECISION_BRIEFS.md): bays forward to the Z 47.9 web, pivot to
            Z 109.73.  Issue #23 updated to the G1 per-bay envelope (2026-11-22).
            - [ ] Lead slot re-sited to the ESC-B bay azimuth, ending at the F1 pocket face
                  (Z 160.25); B80 re-checked.
            - [x] PIVOT_Z_64 -> 109.73 via PIVOT-RC; hull re-bake; tilt-sweep (-5..+135 deg),
                **CLOSED 2026-12-14 (Theme N sweep, group B):** superseded: the pivot was re-converged on the built F1 design (PIVOT_Z_64_F1 107.25 mm, 2026-12-13; residual +0.03 mm), with tilt sweep and ledger.
                  OD-17 fairing and canonical nacelle-to-wing placement re-checks; AUW ledger.
            - [x] F1-B review fixes, 2026-12-06.
                  - **Bellcrank bosses:** Ø5.8 arm ends round the Ø1.8 M2 taps and a Ø6.1 hub
                    round the Ø2.1 pin, i.e. 2.0 mm walls (were Ø4.2 / Ø5.0, 1.2 / 1.45 mm). Ø6.0
                    ends touched the lug pedestals. Drive tool PASS with arms 2.9 + 0.6 and hub
                    3.05 + 0.6.
                  - **Bellcrank sweep:** the pocket cuts now sweep the printed plate itself
                    (`nsv_f1_bellcrank_at`: 3 mm thick, outboard of the r 39.3 pivot), not an
                    isotropic sphere sweep. The sphere sweep with the bigger ends had thinned the
                    floor to 0.93 mm.
                  - **Pocket-to-cartridge-bore wall: CLOSED 2026-12-07** (owner: "move the bellcrank
                    outboard but don't break the canonical mold line").
                    - Pivot r 39.30 -> 39.80 (+0.5 mm), output phase -0.05 rad to hold the ear
                      transmission at <= 60 deg.
                    - Drive tool PASS: sweep 113.8 deg; dead centre >= 21.5 deg; continuous margin
                      x1.44 closed / x2.64 open, worst 0.46; 6 V stall 1.84.
                    - The drive tool checks the bellcrank as the printed 3 mm plate (`plate_points`).
                      Under F1 the SCAD rod is the Ø4.6 ball link + Ø2.0 rod + Ø3.2 cup end, each
                      swept on its own.
                    - The whole-mechanism hull sweep is kept as service space only outboard of
                      r 36.7 (`NSV_F1_FLOOR_R`).
                    - Floor over the bore: 1.42 -> 1.99 mm as rendered (2.00 analytical; facet
                      resolution).
                    - Mould line: the moving envelope and the servo cover are 0 mm3 outside the
                      canonical OML; moving vs pod and cover are 0 mm3.
                    - ESC webs 3.05 / 3.05 mm. Pivot still converged at 106.3 mm.
                  - **Cam re-derived:** done 2026-12-06 (iris item above).
            - [x] Lateral (cross-axis) CG check, 2026-12-06: `nacelle_mass_cg_64.py` prints it.
                  - Stbd frame: X +1.27 mm (along the tilt axis), Y -0.90 mm (lever arm).
                  - Gravity moment on the tilt drive is at most 0.077 lbf.in (0.0086 N.m).
                  - ESTIMATE: ESC, cover and drive rows are placed at their azimuths; harness rows
                    are left out.
            - [ ] Await the shorter-board layout from Open-Secure-ESC issue #23.
        - [ ] **NAC-64-ESC-BAYS — G1 four-bay layout built into the pod SCAD (S4.1/S4.2, 2026-11-22).**
            - [x] Power-bay part height 0.079 -> 0.104 in (2.0 -> 2.64 mm), owner 2026-12-06: "The ESC
                  needs 0.104 in of height for its isolators in bay B"; ESC A follows (one board
                  design, owner). Envelope 6.00 -> 6.64 mm in `ESC_BAYS` rows 0 and 2,
                  `nacelle64_esc_housing.ENV` and `esc70_design_f1.json` h_outer_power. The H1 housing
                  was regenerated and passes (wall over boards 1.9 mm). Boards clear both pods (0 mm3).
            - [x] Outer-face part cap 0.105 in (2.67 mm) in all four bays, owner 2026-12-07, per
                  Open-Secure-ESC #23 comment 7470992385 (RW-20 isolators ADM3057E/ADM2582E are 2.65 mm
                  max, 0.009 mm over the 2.64 cap). Envelope 6.64/6.65 -> 6.67 mm in every `ESC_BAYS`
                  row, `nacelle64_esc_housing.ENV` and `esc70_design_f1.json` (h_outer, h_outer_power
                  2.667). Both H1 housings (A and B) were regenerated and pass; covers and internals
                  references re-rendered.
            - [x] **ESC A takes the H1 housing (owner 2026-12-06, answering the finding below).**
                  - `nacelle64_esc_housing.py --esc A` builds `h1_esc_housing_a_64mm_solid.stl`:
                    2,285 mm3 proud, Z 54.8-159.3 (squared one wall aft of the power board), wall
                    over the boards 1.9 mm, boards outside 0, louvres clear. The ESC B solid is
                    unchanged (same volume).
                  - `ESC_BAYS` rows 0-1 cover column -> 1. The cover SCAD picks the housed pair and
                    solid by ESC (`h1_bays()`, `H1_SOLID_A`).
                  - All 8 covers: boards 0 mm3, servo cover 0 mm3, manifold NoError. Stbd covers vs
                    pod 0 mm3; port 0-1.46 mm3, the same kind as the port ESC B logic cover at HEAD
                    (1.22 mm3, mirrored stbd housing on the port scan, shells differ up to 3.8 mm).
                  - FIXED 2026-12-06: the loose 1.4 mm3 sliver on the stbd ESC A logic cover came from
                    an isolated 11.7 mm3 proud bump in the housing. The generator now drops proud
                    pieces under 20 mm3 (`SPECK_MM3`); the boards stay enclosed and the wall stays 1.9 mm.
                    The covers now subtract the pod last, so the port covers' 0.4-1.5 mm3 overlaps are
                    gone. All 8 covers: no loose bodies, boards 0, pod 0, manifold NoError.
            - [x] (resolved above) **FINDING 2026-12-06: the ESC A flat covers cut into the board envelope at the panel
                  edges.** Power cover 85.5 mm3 (r 41.1-43.4, Z 133-157; was 43.2 at 2.0 mm parts);
                  logic cover 10.5 mm3 (r 42.5-44.0, Z 80-87), unchanged. The same holds on F0, so
                  this dates from G1, not the shroud change. Measured with the reference envelopes
                  (`nacelle_internals_ref_64mm.scad`; flat panel corners). Owner decision: H1 housing
                  for ESC A, a local blister on the flat cover, or confirm that parts keep clear of the
                  panel edges.
            `nacelle_pod_64mm_tandem.scad` `ESC_BAYS` table (same rows as
            `tools/nacelle64_esc_housing.G1_BAYS`): ESC A power az 210 Z 111.1-157.4, ESC A logic
            az 268 Z 67.4-105.4 (flat covers); ESC B power az 78 Z 73.4-133.7, ESC B logic az 136
            Z 135.4-157.4 (H1 housings).  Panels 20 / 14 mm; envelope 6.0 / 6.65 mm.  Every bay
            gets the same pod geometry (window, 1.5 mm rebate, doubler, insert bosses; two boss
            rows on bays < 30 mm).  Render: watertight, 387,647 mm3; all four boards clear of pod
            material; visual check four sides.
            - [x] Cover 1.5 mm from the SLS material study (was 2.5 FDM-era); counterbore 0 --
                  M3 button heads 0.065 in (1.65 mm) proud (deliberate, quantified deviation).
            - [x] Discharge: per power bay, two stadium slots at the inter-stage station Z 96.54
                  (6.5 x 8.70 mm, same 95 mm2 throat; panel now 20 mm).  ESC A's power bay starts
                  aft of the cartridge front, so a 5.5 x 18.9 mm (104 mm2) channel outside the
                  sleeve-zone duct wall joins it to its ports.  Logic bays: no ports, no louvres
                  (ESTIMATE: logic dissipation low; REQUIRES the thermal model per bay).
            - [x] Dorsal shroud (`nsv_pod_adds`, Zone C) refilled 2,592 mm3 of ESC A's power bay:
                  the bay is now cut through the shroud too, and the flat cover restores the shroud
                  surface (flush where the shroud is up to 1.6 mm proud).
            - [x] Fold sector added to the bay footprint (loose 2.65 mm3 strip along the az 78
                  hinge on the thin ventral skin).  Residual loose bodies: 1.17 mm3 facet sliver
                  at r 37.2, az 211, Z 158-171 (two near-coincident cylinders aft of ESC A's seat
                  keep-out) and the pre-existing 0.76 mm3 body (az 319, Z 148-153) -- to clear
                  before the re-bake gate.
            - [x] Motor leads re-clocked (`edf_motor_mount_64mm.scad` lead_az 78 / 210, pod
                  `motor_lead_routes`): motor 1 -> ESC B power via the stage-1 conduit (open
                  Z 46-77.4), motor 2 -> ESC A power via the stage-2 slot (opens into the bay at
                  Z 119+). Stage-2 cartridge STLs re-exported for port and starboard on 2026-12-01;
                  print and fit gates remain open (S4.5).
            - [x] **Rev U STL export refresh (2026-12-01):** regenerated the 64 mm pods, stage-2
                  cartridges, nozzle print/preview meshes, servo previews/linkages/covers, and
                  separate A/B power/logic ESC covers. Superseded covers and nozzle print meshes
                  are recorded in `archives/README.md` and `archives/MANIFEST.md`. All 143 STL
                  files pass `tools/validate_stls.py`; the 19-file nacelle dependency closure
                  passes. FreeCAD export includes these parts; fit and flight-qualification
                  gates remain open. SLS orientation generation remains blocked by nine
                  pre-existing missing assignments outside the nacelle outputs.
            - [x] Cavity webs: forward bay-tied web 54.4 (asserted); aft web keeps 139.85.
            - [x] ESC A flat covers (`nacelle_esc_cover_64mm.scad`, RENDER_BAY 0 / 1 into
                  ESC_BAYS): watertight, ~5.7 / 5.6 g, no clash with the pod; louvres 11 x 1.2 x
                  18 mm = 237.6 mm2 gross (power only; `nacelle_esc_thermal.py` synced); screen
                  bonded flat (mesh rebate 0: a 0.6 rebate left 0.9 mm ribs, under the study
                  floor) -- mesh thickness vs the 0.4 mm clearance REQUIRES VERIFICATION.
            - [x] ESC A board corners into the cover clearance -- resolved as an OUTLINE, not a
                  corner nick (S4.4, 2026-11-23; item NAC-64-ESC-OUTLINE below).
            - [x] Motor-2 lead slot re-sited into ESC A's power bay (S4.1, lead_az 210).
            - [x] ESC B logic x stage-2 cartridge (19.4 mm3, S4.4): the cartridge's anti-rotation
                  key (KEY_ANGLES 150, 3 x 3 mm) reaches r 37.53 under ESC B logic's power panel,
                  7.8-10.8 mm from the hinge, Z 135.4-157.4, against the 37.2 mm mount radius.  It
                  sits in the 0.3 mm mount gap and the 1.1 mm bottom-side parts zone, not the PCB
                  (r 38.6).  Requirement on the board, not the airframe: **no bottom-side parts
                  7.3-11.3 mm from the hinge** on that panel (rib + 0.5 mm each side).
        - [ ] **NAC-64-ESC-OUTLINE — the ESC board outline the G1 bays actually hold (S4.4,
            2026-11-23).**  `tools/nacelle64_esc_outline.py` (+ tests) measures each bay against
            the printed covers: rigid panels at nominal tilt, rays along the panel normal, allowed
            stack = distance to the cover's inner face - 0.4 mm clearance, usable width = the run
            from the hinge that holds the bay envelope.  Figure `docs/figures/nacelle64_esc_outline.png`.
            Per face: ESC A power (az 210) **1,440 of 1,564 mm2 (92 %)** -- signal panel tapers
            14 -> 7.35 mm over Z 132-157; ESC A logic (az 268) **1,035 of 1,292 mm2 (80 %)** --
            power panel 15.5-18 mm over Z 70-86, no board at Z 67.4-69 and on the power panel at
            Z 100-105; ESC B power and logic (H1 housings) **100 %**.
            Finding: `esc80_cooptimize.ring_width_fit` narrows a panel ring by ring by RE-TILTING
            it (tangent at its new centre); a rigid PCB keeps its tilt and loses the far edge.
            The optimiser therefore read ESC A optimistic: 1,499 / 1,223 mm2 per face vs 1,440 /
            1,035.  In its margin units that moves ESC A from power -0.65 / logic -1.78 mm to about
            **-2.4 / -7.3 mm** (ESTIMATE: area change x 2 faces / 2 (w_power + w_signal)).  ESC B
            unchanged.  The optimiser now also reports each bay's per-ring "profile".
            - [x] Fix `ring_width_fit` to the rigid-panel model (or retire it for this tool's
                **CLOSED 2026-12-14 (Theme N sweep, group A):** `ring_width_fit` now keeps the nominal tilt and cuts back the far edge (hinge corner fixed); test replaced with a rigid-panel case. Re-run on `esc70_design_f1.json`: "no usable bay span" before and after (the ESC-SKIN-RAY result stands); the as-built per-face outlines stay those of `nacelle64_esc_outline.py`, which already used the rigid model.
                  outline) and re-run the margins.
            - [ ] Re-issue Open-Secure-ESC issue #23's envelope: ESC A outline (this table), ESC B
                  full rectangles under the H1 housings, the key-rib keep-out, and the shortfall.
            - [x] H1 housings as ESC B's covers (2026-11-22, `nacelle_esc_cover_64mm.scad`
                  RENDER_BAY 2 / 3): the generator's housing solid
                  (`airframe/stls/nacelles/esc/h1_esc_housing_64mm_solid.stl`, reference input,
                  NOT_PRINT) + a 1.5 mm flange in each bay's rebate, standing 0.25 mm off the skin
                  outside the rebate; hollow = board + 0.4 mm swept 15 mm along the lift; M3
                  holes spotfaced to the skin.  TWO covers, not one: a single cover over both B
                  boards (58 deg apart) could not be lifted off in any direction (~200 mm3 board
                  interference); split radially midway between the boards.  Neighbouring covers
                  are partitioned (radial split unless panels overlap in azimuth, else Z-plane):
                  no cover overlaps another.  Louvres moved to the FOD-screen spec in the
                  generator: 1.2 x 18 mm slots, 3 mm pitch, forward field 4 + aft field 7 =
                  237.6 mm2 gross, bracketing the Z 96.5 ports (was 4 x 2.5 x 9.5 = 95 mm2,
                  mislabelled as outlets).  Checks: all four covers watertight, one body each,
                  0 mm3 into the pod; B covers 0 mm3 into board + 0.39 and lift off clean over
                  15 mm (<= 0.2 mm3); masses ~5.3 / 5.2 / 9.5 / 5.7 g (A pwr, A logic, B pwr,
                  B logic).  ESC A covers' only interference is the board corners (below).
                  The Rev-T cover pair was replaced by four per side (A/B power and logic) on
                  2026-12-01; cover fit and print-orientation gates remain open (S4.5).
            - [ ] Cavity slivers + trunnion collar wall (NAC-64-HOLLOW-SKIN-2, S4.3); re-bake and
                  gates (S4.5).
        - [ ] **NAC-64-ESC-KEEPOUT-FRAME — inboard / nav keep-outs were mirrored; G1's ESC A power
            bay sat in the trunnion gear cavity (found 2026-11-22, S4.1).**  The bay optimiser
            (`tools/esc80_cooptimize.py`) works on the LEFT shell in the pod's render frame, where
            the inboard face (trunnion, disconnect bay; PYLON_SIDE +1) is az 0 and the nav light
            az 180.  The "Inboard/nav measured" keep-outs in `tools/esc70_design_f1.json` and
            `tools/esc_f1_pivot_iter.py` were 146-214 / 350-370 deg -- the starboard pod's
            azimuths, mirrored.  The CM07 servo keep-out (244-298) is symmetric and was right.
            Consequence: G1's ESC A power bay (az 336, Z 109.4-157.4) overlaps the trunnion gear
            cavity (Ø42.6 mm, X >= 36.8, at the pivot) by 0.136 in3 (2,229 mm3); the tilt pinion
            runs there.  ESC B is unaffected (H1-housed at 78 / 136, clear of both keep-outs).
            - [x] Fixed 2026-11-22: keep-outs moved to 326-394 / 170-190 in both files.  Re-run
                  (esc80_cooptimize, z_min 49.41): **ESC A re-sited to power az 210 (Z 111.1-
                  157.4), logic az 268 (Z 67.4-105.4)**, margin -1.78 mm (power -0.65, logic
                  -1.78; G1 had -0.94), centroid Z 110.3.  No clash with the gear cavity, CM07,
                  F1-B drive or cartridge; board + 1.5 mm flat cover leaves 102 mm3 of panel
                  corner outside the canonical skin (corner trim, S4.4).  H1 pivot Z 109.27 mm.
                  Inside the canonical skin the ventral sector (az 60-160) holds no bay at all,
                  so ESC B stays H1-housed.  `nacelle64_esc_housing.G1_BAYS` and
                  `esc_f1_pivot_iter.G1_ESC_Z` updated.
            - [ ] ESC A's logic shortfall grows from 0.94 to 1.78 mm: carry into the issue #23
                  envelope re-issue (S4).
            - [x] `tools/esc70_design.json` (OD-3, brief A) carries the same mirrored keep-outs;
                **CLOSED 2026-12-14 (Theme N sweep, group B):** superseded for bay positions by G1, as the item says; brief A is not re-cited.
                  brief A's bay figures were computed with them.  Superseded for bay positions by
                  G1; re-run brief A only if OD-3 numbers are cited again.
        - [ ] **NAC-64-ESC-SKIN-RAY — BLOCKER (found 2026-11-22): the ESC bay tools read the
            skin on the wrong side of the pod.**  `esc80_cooptimize.skin64()` and
            `nacelle_esc_bay_fit.skin_grid()` cast each ray from r 250 inward, through the axis,
            and kept the LARGEST hit radius, so skin(az) = max(skin(az), skin(az + 180)): the
            thin ventral skin (port az 45-150, r 40-44 mm) was read as the thick dorsal one
            (r 47-55 mm).  Verified ray by ray (cached value = far-side hit at every sample).
            Fixed (near-side hits only).  With the fix the optimiser finds NO usable bay for
            today's design or F1/G1: a 20 mm power panel at the 37.2 mm mount radius needs skin
            r >= 46.9 mm at its corner, which only the dorsal half (port az ~195-345) and a strip
            near az 0 offer.  Invalidated: the OD-3/A1 bay envelopes, brief G's G1/G2/G3 numbers
            and Open-Secure-ESC issue #23's envelope (ESC B's bays are ventral).  The as-built
            ventral bay (local az 68) is skin-tight: boards reach r 42.8 mm against a ventral
            OML of 42.9 mm (0.041 in3 / 40.9 mm3 of board outside the OML).  Owner decisions
            needed before the lead slot (task above) can be placed.
            - [x] Re-planned 2026-11-22: no layout fits inside the canonical skin (best 32 / 57 %
                  of the area per face, 270 F / 132 C).  Options in brief H (H1 G1 bays + ventral
                  blister 2.6-6.2 mm, recommended; H2 shrink; H3 bigger nacelle; H4 off-pod).
                  **Owner decision 2026-11-22: H1**, blister styled canonical from REF-CAD-003 /
                  REF-CAD-002.
            - [ ] NAC-64-ESC-BLISTER: canonical-styled ventral blisters over ESC B's G1 bays;
                  ESC A panel corners trimmed; ESC B logic x stage-2 cartridge clash (19.1 mm3)
                  re-sited.
                  Generator 2026-11-22: `tools/nacelle64_esc_housing.py` (+ tests) -- plate
                  0.059 in (1.5 mm) + 0.4 mm clearance from the SLS material study (owner
                  2026-11-22: "use the thicknesses derived from the material studies";
                  docs/SLS_MIN_WALL_THICKNESS.md via tools/sls_min_wall.py, non-load-bearing
                  free-standing, span 20.8 mm -> process floor 1.5 mm), 1.083 in3, max 0.27 in
                  (6.8 mm) proud, Z 57.3-159.3 mm, no clash (nearest 0.94 mm to the F1 nozzle
                  housing / ring), ESC B covered.  Housings ~11.0 g (1.5 mm shell, ESTIMATE)
                  replace ESC B's two covers.
                  H1 pivot on the fixed pod (`tools/esc_f1_pivot_iter.py --basis --h1`):
                  Z 109.25 mm (109.30 with a 2.0 mm shell; pre-fix basis 109.70 = G1's 109.73).  Pod SCAD integration
                  waits for the G1 bays to be built (S4).
                  Concept done 2026-11-22 (brief H, `docs/figures/h1_esc_housing_canonical.png`):
                  faceted housings parallel to the board panels, 45/30/60 deg edges, panel lines,
                  4 louvres = 95 mm2 cooling outlets; 0.27 in max proud; no clash.  Next: repo
                  generator + pod SCAD integration, thermal check of the louvres, ground
                  clearance, cover seats/screws, ESC A corner trim.  The as-built ventral ESC cover already stands up to
                  11.5 mm proud of the canonical OML.
            - [x] Wall check of the as-built pod done 2026-11-22 -> NAC-64-HOLLOW-SKIN below.
        - [x] **NAC-64-HOLLOW-SKIN — CLOSED 2026-11-22 (S3 re-bake): source fixed, pivot
            re-converged to 118.2 mm, published pods re-baked.  (The "0 open / 0 thin" gate result is
            withdrawn: see NAC-64-HOLLOW-SKIN-2.)**
            Original finding: **the as-built 64 mm pod STLs had
            OPENINGS and thin patches in the outer skin.**  `tools/nacelle_hollow_profile.py`
            casts each ray through the axis and keeps the largest hit (same bug as
            NAC-64-ESC-SKIN-RAY), so its skin grid reads up to 0.39 in (9.8 mm) too large in
            936 of 2,304 cells and the committed cavity (`HOLLOW_R_*`, `HOLLOW_SKIN_*`) was cut
            to the opposite, fatter side's skin.  Checked on `nacelle_stbd_64mm.stl`
            (387,682 mm3, the published part): in 458 of 1,718 live cavity cells the cavity
            surface lies OUTSIDE the true skin, and 652 leave less than the 2.0 mm minimum
            (AGENTS.md sec. 7; design intent 2.5-8.0 mm).  On the real STL those 652 cells are:
            278 skin >= 2.0 mm (other keep-outs held material), 121 skin present but < 2.0 mm,
            54 open but closed by an ESC cover (the designed bay), and **199 open with nothing
            modelled closing them** (166 of them where the grid puts the cavity outside the
            skin).  Regions: ventral and flanks, Z 60-160 mm, local az 0-175 deg; forward
            dorsal, Z 25-55 mm, az 215-315 deg.  Tool `tools/nacelle64_hollow_skin_check.py`;
            map `docs/figures/nacelle64_hollow_skin_check.png`.
            Sections at Z 35 / 78 / 120 mm confirm the cavity floor (r 34.5 mm) exposed to the
            outside.  Port pod not checked separately (mirror; REQUIRES VERIFICATION).
            CAUTION: do not fly the pre-fix 64 mm pod STLs: the open belly exposes the cavity and
            wiring to the airflow and breaks the skin load path (aircraft loss; per AGENTS.md sec. 6
            a WARNING only if people are under the hover).  Note: do not print them either.
            (Issued as a WARNING 2026-11-22; re-graded the same day.)
            - [x] Source fixed 2026-11-22 (owner: "make it so"): near-side filter in
                  `nacelle_hollow_profile.py` (+ tests/test_nacelle_hollow_profile.py, red
                  before / green after); cavity regenerated (`--emit`) and swapped into the
                  flattened pod SCAD.  Render of the fixed source: skin check 0 cells < 2.0 mm,
                  0 open; exterior skin < 2.0 mm 8.25 % -> 2.48 % of samples, of which 44
                  samples (~0.3 % of the exterior, 1.34-2.0 mm, mostly Z 180-190) sit over
                  the cavity at canonical recesses finer than the 3 mm x 7.5 deg grid
                  (residual: denser grid or local margin at the re-bake).
                  Mass (nacelle_mass_cg_64): tilting group 1,112.5 -> 1,144.6 g per nacelle
                  (+0.071 lbm / +32.1 g; AUW +64 g), CG/pivot 118.86 -> 118.23 mm; hover
                  clearance, 3.0 in flight gear, +11.5 -> +10.9 mm (as-built nozzle).
            - [x] Re-baked 2026-11-22: PIVOT_Z_64 re-converged 118.9 -> 118.2 mm (residual +0.01,
                  gate 0.25); pods, trunnions and pinions re-staged (`prep_nacelle_64_bake.py`,
                  port = X-mirror of the stbd render) and re-baked (`bake_hull_frame.py`).
                  Published pods 416,815 mm3 = source render (S3 gate +/-0.1 %);
                  `validate_stls.py` 114/114 watertight; `check_datum_drift.py` PASS;
                  `check_nacelle_deps.py` PASS; `nacelle64_hollow_skin_check.py` 0 open / 0 thin;
                  assembly check unchanged except pod-side wire lengths (-0.7 mm);
                  `auw_ledger.py --write` then `--check` PASS: hover AUW 6,886.6 -> 6,951.1 g
                  (15.18 -> 15.32 lbm), T/W 1.38 -> 1.36.  The CAUTION above was lifted; the
                  print hold is carried as a Note by NAC-64-HOLLOW-SKIN-2.
        - [ ] **NAC-64-HOLLOW-SKIN-2 — S3 skin gate was a false pass (found 2026-11-22, S4
            code-review fix).**  The S3 check ray-cast only the cells the cavity GRID flagged
            (the grid is the model under test) and tested "open" against the canonical OML, so a
            pod surface recessed by another cut read as open and a real breach elsewhere went
            unprobed.  `tools/nacelle64_hollow_skin_check.py` now probes all 1,312 live cells,
            calls a cell open only when the ray leaves through the cavity, gates on cavity-
            outside-skin cells, and (with `--pod-nocavity`, the same pod rendered with
            `hollow_cavity()` commented out) separates cavity-made defects from other cuts.
            On the published (S3 re-baked) starboard pod:
            - Cavity-made, gated: 2 open cells, Z 3.25 in (82.6 mm) inboard, az 7.5 / 345 deg;
              2 slivers 0.012 in (0.31-0.32 mm), Z 82.6 mm az 180 deg (outboard, nav-light
              pocket edge, NAV_LIGHT_Z 79.1 mm, pocket Ø7 x 2.5 mm deep) and Z 86.2 mm az 7.5 deg.
            - Not made by the cavity (open or thin in the no-cavity render too): 21 designed
              openings (trunnion register bore, inboard, Z 107-130 mm; Z 61 mm inboard) and
              **34 walls below the 2.0 mm rule** -- inboard face az 345-22 deg, Z 68-130 mm,
              0.58-1.68 mm (trunnion collar / boss-shave region); ventral-inboard az 52-67 deg,
              Z 82-104 mm, 0.17-1.39 mm (ESC bay rim).
            Map: `docs/figures/nacelle64_hollow_skin_check.png`.
            Note: the S3 statement "skin check 0 open / 0 thin" above is withdrawn; do not print
            the 64 mm pods until this item closes.  (Issued as a WARNING; re-graded 2026-11-22 per
            AGENTS.md sec. 6: a print hold is not a hazard to people.)
            - [x] S4.3 2026-11-22, on the G1 pod source: **cavity gate PASS** (0 open, 0 thin
                  cells made by the cavity; 40 cells closed by the four G1 covers).
                  Attribution fixed in `nacelle64_hollow_skin_check.py`: a no-cavity ray that
                  leaves > 1.0 mm inside the canonical skin is "open" (the old test only asked
                  for solid past the duct wall, and blamed the cavity for the OD-17 breach, item
                  below); thin cells that are open without the cavity are attributed to that
                  cut; a ray meeting the outer surface > 60 deg off its normal is "grazing", not a
                  wall.  Of the original 4 "cavity" cells: the 2 inboard open cells and the Z 86.2
                  thin cell are the OD-17 breach; the outboard Z 82.6 cell was the cavity under a
                  narrow canonical recess (Z 82-87, about +/-4 deg, skin r 40.25) next to the
                  nav-light pocket -- fixed by `nav_pocket_keepout()` (recess Ø + 2 mm, 2.0 mm
                  floor, run aft to Z 90).
            - [x] Trunnion collar lip (owner "carry on" on the recommendation): the Ø42.6 gear
                  cavity ran 1.5 mm short of the flange seat face (1.0 mm along the oblique).  It
                  now ends `TRUNNION_LIP` 2.0 mm short and the register bore starts there:
                  lip 1.99 mm measured.  Trunnion clash re-check at S4.5.
            - [ ] The ray method cannot settle the remaining "< 2.0 mm walls made by another
                  cut" (44 cells): radial rays graze window edges and pocket rims, and the
                  inscribed-sphere and surface-normal measures fail at sharp edges (both read
                  ~0 on every ESC window edge).  Run a real wall-thickness analysis (voxel / SDF,
                  or the service bureau's DFM) on the re-baked pod before release.  Candidates:
                  ESC A logic window edges (az 247-307, Z 64-86), ESC B power signal-side edge
                  (az 45, Z 82-115), outboard skin over the nav channel (az 180, Z 104-122,
                  ~0.4-1.0 mm), inboard skin over the OD-17 channels (az 345-22, Z 68-100).
                **2026-12-14 sweep, voxel screen run** (`tools/nacelle64_voxel_walls.py`, stbd, 0.1 mm): real
                thin clusters, thickness = 2 x inscribed radius: ESC A logic window 0.45 mm at az 274 / r 36.6 /
                Z 68.5 (8.9 mm3) and a < 0.8 mm lip near az 254 / Z 75 (32 mm3); nav channel at Z 113, 0.4-1.0 mm
                across az 170-190 over the full radius; inboard over OD-17 0.75 mm at az 349 / Z 81 (the known
                breach, Brief I); ESC B power edge 0.40-0.60 mm at Z 90-101. Clusters on the crop azimuths and
                small rim clusters can be artifacts (see the tool's LIMITS). Still open: fix with the pod owner,
                then the service bureau's DFM as the release check.
        - [ ] **NAC-64-OD17-BREACH — the OD-17 wire channels break through the inboard skin
            (found 2026-11-22, S4.3; pre-existing since the 2026-11-11 channels).**  At Z 3.11-
            3.39 in (79-86 mm), az ~345 and ~7.5 deg, the four 10 AWG channels (Ø6.5 mm,
            `od17_wire_channels()`) run at r 40-43 mm where the canonical skin is ~43 mm: the
            channel void is open to air, with or without the cavity (point tests on no-cavity
            renders before and after G1 agree).  The annulus there is 8.5 mm (duct wall r 34.5 to
            skin r 43) against 9.5 mm needed (channel 6.5 + 1.5 mm walls).  Options: a local
            fairing on the inboard face over the run (OML departure, under the wing-root
            junction?), re-routing the fan-out where the skin is deeper (az 0 +/- 4 deg reaches
            r 45), or a smaller conductor bundle.  Owner decision (OD-17 is an owner decision).
            Owner Decision Brief I (`docs/THEME_N_DECISION_BRIEFS.md`, re-issued 2026-11-23 after
            the adversarial review): at H1 only ESC A + is open (7.4 mm, through a vestigial socket
            in the canonical shell, Y -6.5..+2.5, Z 69-77.5); ESC B - has 0.54 mm at Z 70.  Recommends
            X3, filling the socket and a continuous ESC B - pad, Z 68.1-81 (~0.9 g, <= 0.96 mm proud;
            two review cycles).  OWNER DECIDED
            2026-11-28: X3, an OD-17 amendment; skin non-load-bearing (1.5 mm floor); built at S4.5.
            - [x] X3 socket fill + ESC B - pad in the pod SCAD (eefc73a, 2026-11-28); radial skin
                  >= 1.56 mm, no open length. Parent stays open for the both-sides re-measure at the
                  re-bake after S5; the CAUTION applies to the published pods until then.
            CAUTION: as published, the inboard skin is open over the 10 AWG power feed.  Airflow
            into the open channel and chafe on its edges can damage the insulation; a short on the
            feed loses a fan (aircraft loss; per AGENTS.md sec. 6 a WARNING only if people are
            under the hover, as NAC-64-FUSE-COORD).  Do not fly until closed.  (Issued as a WARNING
            2026-11-22; re-graded the same day.)
            - [x] FRAME fix 2026-11-22: the check read the STBD cavity grid against the SCAD's
                  default render, which imports the LEFT shell and cuts HOLLOW_*_PORT (the two
                  grids differ by up to 12.7 mm unmirrored).  `--side` added (default PORT);
                  counts above are from the corrected run.  The H1 housing generator moved to
                  the same render frame (left shell, port-frame bay azimuths); geometry
                  unchanged, mirrored.
        - [ ] **NAC-64-SERVO-RAIL — 6 V rail all-stall 6.24 A with two CM07s (2026-11-21; corrected 2026-12-14).**
            `docs/POWER_DISTRIBUTION.md` section 3.3 total 4.2 A + 2 x 0.67 A exceeds the BEC's 5 A
            continuous (inside the 7 A / 100 ms burst).  Size the F_NOZ fuses and confirm the burst
            window; add the nozzle servos to the section 3.3 table.
            **2026-12-14 sweep:** table rows added (2 x CM07; all-stall 6.24 A, not 5.53: the older
            figure missed the third cargo SG90); F_NOZ sized at 1 A slow-blow
            (ESTIMATE). Still open: pick the fuse part (BOM row) and set the servo stall timeout under
            100 ms on the bench.
        - [ ] **NAC-64-SERVO-PAIR — the nozzle-servo power pair is not in the spar-bore census.**
            The F_NOZ pair (0.67 A stall) must cross the tilt joint with the 4 x 10 AWG, signal and
            nav conductors; add it to the census and the OD-17 wire checks.
            **2026-12-14 sweep, bore census (computed):** in the 0.642 in (16.3 mm) spar ID the four
            Daburn 2617/10 (0.209 in / 5.30 mm, REF-PWR-016) lie against the wall at 90 deg and leave a
            centre void 0.224 in (5.7 mm) across and four wall lunes 0.150 in (3.8 mm) across. A 24-26 AWG
            F_NOZ pair (each about 0.05 in (1.3 mm) OD, ASSUMED: no wire chosen) fits in the centre void,
            on the torsion axis, so it takes the 140 deg tilt as twist with the least strain. Still open:
            choose the wire, and draw its pod-side exit (the OD-17 channels are sized for one 10 AWG each;
            candidates are the WA-R11 nav port or a separate port), then add it to `--stage wires`.
        *Original entry:* DESIGNED + FIT-CLOSED 2026-10-04
        (Claude Opus 5.5; owner decisions: servo in the canonical dorsal spine,
        bellcrank, fixed shroud on the pod, slide-off nozzle module, KST X06,
        "any height increase must be a resizing of the canonical dorsal shroud").**
        - 2026-11-19, owner D-SV-1: the servo is the KST CM07 (REF-ACT-006; BOM SERVO-KST-CM07, replaces SERVO-KST-X06). `tools/nozzle_servo_linkage_64.py` regenerated the params on the CM07 (20.5 x 7.5 x 19 mm, 0.1765 N.m at 6.0 V): PASS; the shroud resize is unchanged. The servo pocket in `nacelle_nozzle_servo_64mm.scad` follows NSL_SERVO; re-render and re-check it before printing. Plan `docs/plans/2026-11-16-001-feat-nozzle-servo-selection-osc-integration-plan.md`.
        Drive: KST X06 [REF-ACT-005] flat in the spine (shaft Z 144, az 280,
        4 mm horn ±45°) -> link -> bellcrank on a radial Ø2 pin (az 266, Z 179,
        r 42.7; arms 4.6/14) -> 18.7 mm rod -> ring ear ball. Single source
        `tools/nozzle_servo_linkage_64.py` -> `nozzle_servo_linkage_64_params.scad`.
        Ear 7.9 N stall / 3.7 N holding vs 2.0 N spring (flap allowance 1.7 N,
        PENDING-U8). Shroud: `tools/dorsal_shroud_resize_64.py` — canonical
        dorsal shroud ×1.45 in height, tail stretched 4.3× aft of Z 174 (crest
        +2.02 mm), chosen by /ce-optimize run nds-1 (14 experiments). Fit
        (manifold3d): drive inside OML 0, shroud vs housing 0, drive vs housing
        0, ring vs linkage 0/0, stops engage, nozzle slide-off 0.
        - [x] **SERVO-01.a** — pod + nozzle + cover + bellcrank re-render, bake,
            **CLOSED 2026-12-14 (Theme N sweep, group B):** done in S5/S6: every 64 mm part re-rendered and re-baked, pivot re-converged, census and gates re-run (2026-12-13).
            mass/CG (PIVOT_Z re-converge), census re-run.
        - [x] **SERVO-01.b** — CLOSED 2026-11-28 by the published KST CM07 sheet (owner direction: use
              the published specifications; sheet 2026-05, `avionics/datasheets/kst/`, extraction
              `avionics/datasheets/extracted/KST_CM07.json`, REF-ACT-006).
              - **Confirmed:** body 20.5 x 7.5 x 19 mm; torque 1.80 kgf*cm at 6.0 V; the
                performance chart's continuous zone ends ~0.45 kgf*cm at 7.4 V.
              - **New from the drawing:** shaft 4.99 mm from the body end, on the centreline (the
                tools had 4.5); lugs 28.5 mm over x 1.2 mm thick, top 13.4 mm above the base, with
                Ø2 holes on 24.5 mm; spline 2.7 mm proud.
              - **Consequence:** `tools/nozzle64_f1_drive.py` now FAILS on 3 bellcrank-arm samples
                inside the 0.6 mm case clearance (clean at 4.5, first hit at 4.7). Fix with the
                F1-B review fixes: shift the servo or the bellcrank about 0.5 mm. The pocket
                (`nsv_servo_body`) also needs the lug envelope and 2 screw bosses.
              Original: verify KST X06 + BMS dims/torque on physical units
            (REF-ACT-004/005 are secondary sources).
        - [ ] **SERVO-01.c** — U8 bench: flap load at the ball <= 1.7 N, spring
            cam-out with servo seized (KTD3 fail-open), refit with servo at open.
        - [x] **SERVO-01.d** — plan 2026-09-28-001 KTD2/KTD5/U4 text: record KST
            **CLOSED 2026-12-14 (Theme N sweep, group A):** superseded notes added to KTD2 (CM07, not X06/BMS-101DMG), KTD5 (dorsal spine pocket, F1-B bellcrank at az 275.9 / Z 137.35) and U4 (F1 pocket, forward-tongue cover, J1a).
            X06, spine station and bellcrank (supersedes "forward of the ring").
    - [x] **NAC-64-NOZ-RET — RESOLVED 2026-10-04:** nozzle is a slide-off module:
        3 mm throat spigot in the sleeve bore, 2 key lugs (30/150), 2 captive M3
        screws through the fixed shroud into housing bosses (az 302/316);
        forward-open notch + axial-entry ball cup, so no linkage part is handled.
    - [x] **NAC-64-NOZ-MOULD — RESOLVED 2026-10-04:** the step at the joint is
        covered by the resized canonical dorsal shroud (owner rule); the lower
        housing step remains a recorded deviation vs the boat-tail skin.
    - [x] **NAC-64-NOZ-LINK — SUPERSEDED 2026-10-04** by
        `tools/nozzle_servo_linkage_64.py` (64 mm drive, single source).
    - [ ] **NAC-64-GW-V2 — dedicated nozzle-servo gateway per nacelle (owner
        2026-10-03: "give the servos their own bus gateways instead of reusing
        the tilt sensor ones" = plan D-NZ-1 -> V2).** Spec + board doc + tray
        (plan U6), placement follows NAC-64-SERVO-01.
    - [ ] **CENSUS-01 — first airframe joint census (2026-10-04,
        plan 2026-10-03-002).** 38 placed parts, 703 pairs, 56 interfaces,
        22 CLASH (to triage one by one in docs/AIRFRAME_JOINT_REGISTER.md).
        Symmetry about the measured centre plane: wings SYNC (0.00); DESYNC:
        tilt brackets 1.22 mm (= 2 x the cargo layout's X_CL -169.85 vs
        measured -169.241), cargo doors 2.25 mm, stbd tilt worm/wheel/brake
        guide ~90 mm (T5_STBD_DX copy misplaced — explains Tilt_Wheel_Stbd vs
        Wing_Stbd 2788 mm3 with no port twin). Census must export a symmetric
        tilt pose (assembly default is stbd 90 / port 0).
        **2026-12-14 sweep:** not runnable in the cloud container: `export_assembly_meshes.py` needs FreeCAD
        (`freecadcmd`), which this container's package sources do not carry. Run it where FreeCAD is
        installed (the owner's workstation), then triage here. The joint register now lives in
        `current-specification/joint_register.json` (`docs/AIRFRAME_JOINT_REGISTER.md` no longer exists).
    - [x] **NAC-64-GEOM-02 — ESC cooling ports — CLOSED 2026-11-21 (S4, Claude Opus 5.5).**
        Moved, not matched: a sleeve port would open the duct at the rotor-2 tips.  The four
        stretched axial ports (Z 94.8-106.8 + 5.5 mm apex) put the aft two on the stage-2
        cartridge wall (Z >= 103.7).  Now two round-ended slots side by side across the power
        panel at Z 96.54 mm, 0.22 x 0.39 in (5.5 x 9.82 mm), 1.5 mm web: total throat 95.0 mm2
        (= the old 4 x 5.5 mm), so the aspirated circuit in `tools/nacelle_esc_thermal.py` is
        unchanged (K = 3 still ASSUMED; bench or CFD per section 1.1.3.8).  No teardrop apex
        (SLS).  Parse-time asserts keep the slot inside the bay floor, 1.0 mm ahead of the
        cartridge and inside the panel; ray check: all four open from the duct to the bay.
    - [x] **NAC-64-GEOM-03 — ESC cover from the scaled skin — CLOSED 2026-11-21 (S4).**
        New `nacelle_esc_cover_64mm.scad` includes the pod wrapper and builds each cover from the
        pod's own `ESC_SKIN` / `hollow_zs()` / footprint, so cover and rebate share one source.
        Four handed covers published at `airframe/stls/nacelles/esc/` (baked with their pod's
        placement): watertight single bodies, 0.0164 lbm (7.43 g) each.  Roll-up row now
        MEASURED (4 per nacelle, conservative, see NAC-64-BAYB-SHROUD).  Fit gate:
        `tools/nacelle64_esc_bay_check.py` -- cover A seats with 0 mm3 overlap on both pods;
        **cover B does NOT** (NAC-64-BAYB-SHROUD below).
    - [x] **NAC-64-BAKE-F32 — baked ESC cover not watertight (CI STL validation, PR #326) — ROOT CAUSE
        FIXED 2026-12-14.** The binary STL write rounds to float32, which merged near-coincident
        vertices in `nacelle_esc_cover_64mm_stbd_b_power` (96 zero-area slivers; the render is
        watertight in float64). `tools/bake_hull_frame.py` `weld_float32()` now drops those slivers
        on every bake and refuses a write that would fail `tools/validate_stls.py`; tests in
        `tools/tests/test_bake_hull_frame_weld.py`. Full `make -B stls` re-bake (scratch worktree,
        F1): make OK, 153/153 STLs pass the validator; slivers removed from six covers, both pods and
        both nozzle previews.
    - [ ] **NAC-64-ESC-COVER-RENDER — two cover renders carry non-manifold edges in the SCAD output
        itself (found 2026-12-14).** `nacelle_esc_cover_64mm_port_a_logic_print.stl` (6 edges used
        4 times, 1 used 6 times) and `..._stbd_b_logic_print.stl` (2 used 4 times), in float64 before
        any bake: solids meeting along an edge in `nacelle_esc_cover_64mm.scad`. Both pass the CI rule
        body by body; fix the touching geometry (overlap or gap the solids) at the next cover change.
    **2026-12-14 sweep (isolated):** removing the bosses, counterbores, bay footprint, cover partition
    or the shroud union leaves the same 7 edges, so they come from `cover64_shell()` itself: the
    offset skin grid (`offset_grid(ESC_SKIN, d)` / `grid_solid`) self-touches near port r 46 mm,
    Z 72-75 and stbd r 39.5 mm, Z 140. Fix in the shared grid code with the pod (a 0.02 mm
    shroud-clip shift was tried and changed nothing).
    - [ ] **★ NAC-64-BAYB-SHROUD — DECIDED 2026-11-21 (owner, brief A option A1): build the pod to
        the 70 A ESC requirements, i.e. the OD-3 four-bay layout (two hinged bays per ESC) from
        `tools/esc80_cooptimize.py` on `tools/esc70_design.json`; implementation open (bays,
        doublers, eight covers, discharge slots, webs, lead routes).** Original finding: ESC bay B
        is filled by the resized dorsal shroud (found
        2026-11-21, S4; the measured form of NAC-64-ESC-80A.l).** Bay B (hinge az 248) lies under
        the nozzle-servo spine extension (`nsv_pod_adds()`, Zone C, added AFTER the bay cut), so
        the pod has no open window there: the bay-B cover overlaps the pod by 0.232 in3
        (3,795 mm3) port and 0.227 in3 (3,713 mm3) stbd over its whole footprint (az 221-290,
        Z 85-142.5).  ESC B has nowhere to go until bay B is re-sited or the shroud is cut for it.
        **Owner decision** (it moves an ESC bay against the canon-shroud rule of 2026-10-04).
        **Brief 2026-11-21:** `docs/THEME_N_DECISION_BRIEFS.md` brief A (recommends A1: build the
        OD-3 four-bay layout; one bay per ESC is 73 % of the outline a 70 A ESC needs).
        Related: the roll-up counts 4 covers per nacelle (70 A, two bays per ESC,
        `esc70_design.json`) while the pod cuts 2 bays (68 / 248) -- decide the bay count with it.
    - [x] **NAC-64-LEAD-AZ — BUILT 2026-12-06 (S5).** `bay_az()` and the signed half-angles
        `esc_a_pow()` / `esc_a_sig()` (pod SCAD, `esc_side()` from PYLON_SIDE) give the -1 pod
        azimuth 180 - a with every tangential offset reversed. Bays, bosses, discharge ports and
        channel, seat keep-out, lead routes (`motor_lead_routes`, no longer -a) and
        `edf_motor_mount_64mm.scad` `lead_az()` follow. In the covers, `cover_split()` works in the
        +1 frame, and the H1 housing import is mirrored on -1. Result:
        - The +1 pod is unchanged: 386,874.1 mm3 before and after.
        - The -1 F0 pod against the X-mirror of +1 differs by 1,240 / 1,098 mm3 (shell scan
          asymmetry). The old port differed by 44,917 / 54,128 mm3.
        - The -1 pod is 387,015 mm3, against 377,664 published.
        - F1 port (P2-4): watertight; differs from the mirrored stbd by 1,083 / 924 mm3, spread
          evenly in azimuth.
        Ports, covers and the port stage-2 cartridge re-publish at the S5 flip.
    - [x] (was) **NAC-64-LEAD-AZ — DECIDED 2026-11-21 (owner, brief B option B1): enforce the X-mirror
        rule (port azimuth = 180 - starboard) for every ESC feature: bays, discharge slots, lead
        conduits and slots, lead vanes and covers; re-render the port stage-2 cartridge.
        Implementation open.** Original finding: port stage-1 lead conduit misses the port bay
        (found 2026-11-21).
        `motor_lead_routes()` places the conduit at `PYLON_SIDE x 68` (port: 292 deg) and the
        lead vane in `edf_motor_mount_64mm.scad` follows it, but `ESC_BAY_AZ` = [68, 248] is NOT
        mirrored, so the port bays are cut at 68 / 248 (baked covers confirm: port cover A low
        outboard, stbd cover A low inboard).  On the port pod the conduit ends in the cavity
        ~44 deg from the nearest bay.  NAC-64-ESC-80A.l reads "248 (port 292)", i.e. mirrored
        bays were intended.  Decide the mirror rule with NAC-64-BAYB-SHROUD, then make the bays,
        lead routes, lead vanes and covers follow one convention.  **Brief 2026-11-21:** brief B
        (recommends B1, X mirror a -> 180 - a; B2 leaves A324 0 of 42 mm on the stbd pod).
    - [x] **NAC-64-VANE-WIND — stator vanes were inside-out — FIXED 2026-11-21 (S3).**
        `vane_solid()` in `edf_motor_mount_64mm.scad` listed faces opposite to OpenSCAD's
        polyhedron convention (-8,578 mm3 for the 11 vanes with the manifold backend, which
        dropped the stage-1 stator from the pod and pinched the vane roots).  CGAL silently
        re-oriented them, so the published stage-2 cartridges were already right (58,668 mm3,
        re-rendered identical).  Faces reversed; plate + vanes 10,390 mm3 in both kernels.
    - [ ] **NAC-64-SPECK — one zero-volume sliver in the stbd pod (2026-11-21).** A 4-face lens
        (0.38 mm2 surface, ~0 mm3) floats 0.1 mm inside the cavity's outer surface at nacelle-
        local (-34.3, 23.3, 86.3); it comes from the cavity grid grazing (removing
        `hollow_cavity()` removes it), wall there 0.11-0.15 in (2.8-3.8 mm).  Passes
        `validate_stls.py` (watertight).  Remove it at the next cavity edit; the ESC doubler lap
        of the same day removed 32 others like it.
    - [x] **NAC-64-GEOM-04 — hull-frame bake — DONE 2026-10-03 (Claude Opus 5.5).**
        `tools/bake_hull_frame.py` 'Nacelle64_*' / 'Trunnion64_*' / 'TiltPinion64_*'
        are DERIVED, one rule both sides: tilt axis = level spar line Y 21.000 /
        Z 66.851; pod pad seat (local ±53.84) on each wing's measured pad face
        (port +6.700 / stbd -345.182) -> Px +60.540 / -399.022, mirrored about the
        measured centre plane -169.241 (bake verified mirror-exact). Staged by
        `tools/prep_nacelle_64_bake.py`; `serenity_assembly.py` NACELLE_GEN = 64
        (PIVOT_Z 109.7, NOZZLE_RING_Z 187.86, trunnion tilts, pinion wing-fixed;
        50 mm sleeves/iris reported as COVERAGE GAPs). Re-sweep after the bake,
        both sides, tilt -5..140: pinion/shaft vs pod/trunnion all 0 mm3.
    - [x] **WING-T6-BORES — spar and shaft bores SLOPED (found by the joint
        census work 2026-10-03, PRE-EXISTING; owner chose 1 deg dihedral).**
        spar_bore() hulled root-midline to tip-midline discs: 1.458 mm slope vs a
        straight Ø20 spar in a LEVEL socket with 0.2 mm/side clearance (could not
        assemble); tilt_shaft_bore() sloped 2.66 mm (and so was not parallel to
        the tilt axis). Fix: WING_DIHEDRAL = 1.45775 (= root - tip midline,
        asserted), shaft bore level on the root datum (WING_SHAFT_Z 69.09),
        spar_tip_y() now includes the dihedral (pad/pocket/jog were 1.46 mm low),
        pad lobe C on the shaft. Re-baked wings: spar Z 66.840 / shaft 69.080
        level both sides, walls >= 0.79 / 1.69 mm. Tip centre distance 25.698
        (+0.098, ~0.07 mm backlash); pod relief/trunnion slot re-derived
        (azimuth 5.0 deg). OPEN: nav and AK7455 conduits still camber-following
        (flexible runs; walls to be confirmed by the census).
    - [x] **NAC-64-GEOM-05 — gates on the 64 mm pod — CLOSED 2026-11-21 (S3/S4).**
        Mass/CG: `nacelle_mass_cg_64.py` reads `PIVOT_Z_64` (single source; the prep, assembly
        check, tilt-joint context and FreeCAD assembly read it too).  Trunnion fit:
        `nacelle_trunnion_fit.py` no longer exists; its job is `nacelle64_assembly_check.py`
        (static: only the accepted 12 mm3 pod x cartridge rib contact; sweep -5..135 deg: pod
        in the pinion sweep 0 mm3, trunnion x pinion <= 26 mm3 = tooth phase; wires: all four
        OK, tightest bend 0.650 in (16.50 mm) = 3 x OD; bay: floor 91 % solid, mouth clear).
        ESC bay: the 50 mm siting search is settled for 64 mm by OD-3; its T9 cover gate and the
        window section modulus now live in `tools/nacelle64_esc_bay_check.py`.
    - [x] **NAC-64-ASM-01 — CLOSED 2026-11-07 (owner OD-1: option A, cartridge 0.12 in (3 mm)
        shorter; implemented by Claude Opus 5.5).** `edf_motor_mount_64mm.scad` Z_AFT =
        P64_Z_NOZ − NZ_SPIGOT_L (0.12 in (3 mm)), aft face Z 7.72 in (196.1 mm), which is what
        `nacelle_nozzle_iris_64mm.scad` already assumed ("the stage-2 cartridge ends 3 mm
        short for it"); the cartridge SCAD had never followed. Both STLs re-rendered:
        3.64 in (92.43 mm) long, watertight, 3.58 in³ (58,668 mm³), 0.144 lbm (65.1 g), was 0.147 lbm (66.9 g);
        the retention inserts move with the aft face, the throat spigot bears on it.
        Re-check: cartridge x nozzle_throat 0 in³ (0 mm³) on both pod renders. Ledger hover AUW
        14.12 lbm (6,403 g, was 6,405 g); nacelle CG 4.69 in (119.15 mm), pivot residual
        +0.372 in (+9.45 mm, was +9.58; NAC-64-PIVOT-RC open). BOM synced. Figure:
        `docs/figures/nacelle64_od1_spigot_cartridge.png`.
        *Finding as recorded:* The throat's 0.12 in (3 mm) spigot (r 1.26–1.48 in (32–37.5 mm),
        z −0.12..0 in (−3..0 mm)) occupies the same annulus as the aft 0.12 in (3 mm) of the cartridge, which ended at Z 7.84 in (199.1 mm) = P64_Z_NOZ.
        Both sides. The exit (static overlap cartridge x nozzle_throat = 0 in³ (0 mm³)) is met.
    - [x] **NAC-64-ASM-02 — RETRACTED 2026-11-07 (my sign error, Claude Opus 5.5).** The
        first assembly check reported 0.137 in³ (2,237 mm³) of pod material in the wing-pinion
        sweep, first contact at ~15° tilt. The tool tilted the exhaust up instead of down, so the
        pinion swept the wrong side of the pod. With hover = exhaust down (`tilt_matrix`), the
        pod material inside the pinion sweep is 0 in³ (0 mm³) on both pods, tilt −5…135°, and the
        pod's `tilt_drive_relief()` channel contains the whole sweep, as NAC-64-GEOM-04 / T6
        recorded ("+theta sign corrected"). Trunnion-ring vs rigid pinion overlap ≤ 0.0016 in³
        (26 mm³) at any angle is tooth phase, not a clash. Lesson:
        `docs/solutions/workflow-issues/a-recorded-route-or-clearance-goes-stale-when-its-part-changes.md`.
    - [x] **NAC-64-ASM-03 — CLOSED 2026-11-08: ESC disconnect bay floor, inserts and mouth
        (found 2026-11-07).** **DECISION 2026-11-08 (owner): bay stud insert 0.138 in (3.5 mm)
        long, bay-specific (`ESC_DISC_INSERT_L`; the shared `M3_INSERT_L` stays 6.0 mm for the
        ESC-cover and collar inserts); restore the floor as a cavity keep-out slab behind the
        pocket; open the pocket mouth through the pylon skin.** Implemented (Claude Opus 5.5):
        `esc_disc_floor_keepout()` in `hollow_cavity()`, pocket cut `ESC_DISC_SKIN_CUT` 0.24 in
        (6 mm) past the nominal face, SCAD assert on the 0.079 in (2.0 mm) minimum wall. Both pods
        re-rendered 2026-11-08 (`tools/nacelle64_assembly_check.py --stage bay`): floor 91 % solid
        (0.063 of 0.069 in³ (1,033 of 1,138 mm³); the rest is the four insert bores), 0 in³ (0 mm³)
        of material in the pocket mouth, insert-to-bore wall 0.091 in (2.31 mm) inner / 0.154 in
        (3.92 mm) outer studs, on both sides; static, sweep and pinion checks unchanged (clear).
        Pod +0.0055 lbm (+2.5 g) stbd, +0.0035 lbm (+1.6 g) port (render vs render). With the studs
        moved from the pivot to the bay in the roll-up (`STUD-M3-BRASS` now in the NACELLE set of
        `tools/auw_ledger.py`), nacelle CG 4.69 → 4.67 in (119.15 → 118.74 mm) stbd, pivot residual
        +0.372 → +0.356 in (+9.45 → +9.04 mm), hover arm +0.016 in (+0.4 mm); the published pod STL
        (and so the AUW ledger) gets the +2.5 g only at NAC-64-REBAKE (OD-4). BOM `STUD-M3-BRASS`
        updated. Insert pull-out still unverified (allowables `insert_pullout`). Figure:
        `docs/figures/nacelle64_bay_stud_after.png`. The 1.18 × 0.55 × 0.24 in (30 × 14 × 6 mm) pocket is cut
        (0.0015 in³ (24 mm³) left in it), but the 0.12 in (3.1 mm) behind its floor plane is empty (0.0009 in³ (15 mm³)), so the four M3 stud
        inserts have nothing to seat in, and ~0.042 in³ (690 mm³) of 0.04 in (1 mm) skin covers the
        pocket mouth on the pylon face. The hollowing removed what the bay module
        assumed. Exit: stud bosses present; mouth open; re-run the tool.
        *Design arithmetic, corrected 2026-11-07 (not yet fixed; figure
        `docs/figures/nacelle64_bay_stud_interaction.png`).* Pocket floor X 1.48 in (37.6 mm); duct wall
        outer r 1.36 in (34.5 mm); flow bore r 1.26 in (32 mm); studs at Y ±0.15 and ±0.44 in (±3.75 and
        ±11.25 mm). A restored floor slab is 0.12 in (3.1 mm) thick at Y = 0, so floor + duct wall is 0.22 in
        (5.6 mm). Wall left between an insert's bottom and the flow bore, inner / outer studs:
        6.0 mm (0.236 in, today's `M3_INSERT_L`): −0.007 / +0.061 in (−0.17 / +1.55 mm), so the two inner
        studs breach the bore; 4.0 mm (0.157 in): 0.072 / 0.135 in (1.82 / 3.44 mm); 3.5 mm (0.138 in):
        0.091 / 0.154 in (2.31 / 3.92 mm). **The 0.157 in (4.0 mm) insert I first proposed leaves 0.072 in
        (1.82 mm) at the inner studs, below the 0.079 in (2.0 mm) minimum wall of `AGENTS.md` §7. A 0.138 in
        (3.5 mm) insert meets it (0.091 in (2.31 mm)).** An earlier line here said "0.4 mm into the bore":
        that was the Y = 0 value, where no stud sits. Heat-set insert pull-out is not established for any
        material (`allowables.json` `insert_pullout` = requires_verification), so the margin is geometric
        only until a coupon is pulled. `M3_INSERT_L` is shared with the ESC-cover and collar inserts and
        is asserted equal to `ESC_INSERT_L`, so the bay needs its own parameter. The pylon skin over the
        pocket is partial (windows at Z 2.28–2.48 in (58–63 mm)); about a third of the pocket footprint
        volume, 0.042 in³ (690 mm³), is still skin. Both belong with the WA-R10 route (S2) because the
        route ends at this pocket.
        *Weight and balance of the floor slab and the studs (per nacelle):* the slab is 0.189 in³
        (3,101 mm³) = 0.0076 lbm (3.44 g) of PA CF at Z 2.41 in (61.1 mm), 1.91 in (48.6 mm) forward of
        the tilt axis. `STUD-M3-BRASS` (0.011 lbm (4.8 g) per nacelle) is already in the AUW ledger but is
        placed AT the pivot, not at the bay; the nacelle roll-up has no row for it. Moving it to the bay and
        adding the slab shifts the nacelle CG forward 0.032 in (0.81 mm) (4.69 → 4.66 in (119.15 → 118.34
        mm)), pivot residual +0.372 → +0.340 in (+9.45 → +8.64 mm), hover arm +0.032 in (+0.81 mm),
        nozzle tip 0.032 in (0.81 mm) lower; AUW +0.015 lbm (6.9 g) for both. The insert length itself
        moves brass by about 0.0002 lbm (0.1 g) per insert.
    - [ ] **NAC-64-ASM-04 — assembly-check coverage gaps.** PROGRESS 2026-12-06 (S5):
        - `nacelle64_assembly_check.py --extra NAME=STL` sweeps nacelle-local moving parts with the
          pod. With the iris at flaps closed and open and the F1-B servo drive preview: 0 mm3
          against the wing, spar, pinion and fairing over -5..+135 deg. The only contact is
          trunnion|pinion, 2-26 mm3 (the gear mesh as modelled, carried).
        - Port runs X-mirrored into the tool's +1 frame and matches stbd.
        - Rotors, motors and ESC boards have placed reference envelopes
          (`nacelle_internals_ref_64mm.scad`): 0 mm3 against both pods and all covers.
        - Hover ground clearance on the 3.0 in gear is +1.26 in (`nacelle_mass_cg_64.py`).
        - Still open: 6804 bearings, phase and nav leads, hull clearance at tilt (needs the hull
          in the tool's frame).
        Original: Not yet in
        `tools/nacelle64_assembly_check.py`: nozzle flaps and servo linkage
        (published placement needed), rotors, ESC boards and covers (unpublished,
        NAC-64-GEOM-03), 2 x 6804-ZZ bearings, hull and ground clearance, phase
        and nav leads. Port pod differs from the X-mirror of stbd by 2.28 in³ (37,397 mm³)
        (10 %), so every check runs on both renders.
    - [ ] **NAC-64-SAE — metric-to-SAE fastener conversion, nacelle batch (owner 2026-12-11:
          nearest size; bought parts swapped where an SAE equivalent exists, else named exceptions).**
        - [x] Single-source table `airframe/openscad/fasteners_sae.scad`, with a Python reader
              `tools/fasteners_sae.py` and tests. Only the #1-72 tap drill is verified; every other
              hole, insert and head value is ASSUMED.
        - [x] Converted 2026-12-12:
              - pod sleeve-retention and trunnion-collar inserts → #4-40;
              - trunnion bolt clearance → #4-40;
              - iris field-swap inserts and radial screws → #4-40;
              - servo-cover inserts → #2-56;
              - bellcrank taps → #2-56;
              - servo linkage rod and ball links → #2-56;
              - aft-lug screw hole → #1-72 clearance.
        - [x] Gates re-run on the converted parts: drive tool, ESC webs both sides, housings A and
              B; the pods, trunnions, pinions and covers were re-baked.
        - [x] NAMED EXCEPTION: the QF2822 motor's own M3 mount threads.
        - [ ] **Owner decision (HELD at M3):**
              - ESC bay cover screws, inserts and disconnect studs. A #4-40 insert grows the boss to
                7.54 mm and drops the servo-pocket ESC web to 2.55 mm, below 2.6 mm.
              - Stage-2 motor-mount retention inserts. 0.88 mm would remain to the bore, below the
                asserted 1.0 mm.
              - Iris ball stud: no #4-40 stud with a 3.0 mm ball has been sourced.
        - [x] 2026-12-12: fit choices replace the HELD items (owner: the best-fitting SAE size per
              joint, not the nearest size; bought parts with metric dimensions exempt).
              - ESC covers: #2-56 into a 7.0 mm boss.
              - ESC disconnect studs: #6-32.
              - Stage-2 retention and iris field-swap retention: #2-56.
              - Iris ball stud: Du-Bro #2-56 (DUB181); the ball diameter is unverified.
        - [x] 2026-12-12: inch skins (owner).
              - Pod, duct, lip-ring, ledge and trunnion walls: 0.100 in (2.54 mm).
              - ESC cover and OD-17 pad: 0.060 in (1.52 mm).
              - Servo cover: 1/16 in (1.59 mm).
              - Hollow cavity regenerated at 0.100 in forward, ramping to 0.315 in aft.
              - Housing plate: 0.060 in.
              - Gates: pivot residual −0.08 mm (CONVERGED, 106.2 mm); drive PASS; ESC webs
                3.17 / 3.18 mm; tilt sweep 0 in³ on both sides (trunnion and pinion mesh only).
        - [x] **Fuselage batch, 2026-12-12 (`f8fd0b1`, `b525bb4`).** An inventory of live
              joints found most fuselage SCADs legacy or retired. Live joints converted by fit (every
              hole equal or smaller, so no wall thins):
              - **#4-40:** hull-boss inserts (tilt feet, chin shelf, gateway tray, winch pedestal);
                tilt-bracket feet; chin and gateway trays; worm and wheel set screws; LG bay-plate
                bolts in the hull.
              - **#2-56:** Observer tray and Bay A inserts and clearances; brake guide; GPS ring and
                pilots; LG foot cross-bolt and retention set screw.
              - **Named exception:** the Pololu 20D gearmotor face is tapped M2.5. The M3 hip pin is
                a pin, not a thread.
              - **Republished:** cargo parts (the tilt bracket was stale against its SCAD since
                2026-10-26) and the hull with the new bores (M1 clamp re-probed 14/14). BOM text
                converted (Ref ids kept); BOM mesh sync PASS; AUW 6,661 g.
              - **Not regenerated:** the LG bays. Their generator fails independently of this work;
                see LG-BAYGEN-01 (Theme H). Their 3.4 mm holes pass a #4-40 bolt.
              - **VERIFY, not converted (live status unclear):** bow sensor faceplate (M2 flat
                heads), access panels (M3 / M2.5 pilot), the Observer standoff, the wing pylon bolt
                circle (pylon retired).
    - [ ] **NAC-64-SVC-01 — install/remove path (owner requirement 2026-10-03:
        motors, rotors, ESCs and harnesses must be installable and removable).**
        Adopted path, analysed by Claude Opus 5.5: rotor 1 services through the
        intake with nothing removed. Motors cannot leave forward (stator-as-mount
        plate screws from the front, body hangs aft in the stator hub), so both
        stages come out AFT as cartridges: remove the nozzle, pull the aft sleeve
        (motor 2 + rotor 2), then the stator-1 sleeve (motor 1 + rotor 1). Rotor
        tips (r ~31.6 mm, VERIFY) pass the 32 mm sleeve and nozzle-pocket bores.
        Required features: (a) phase-lead bullet connectors inside the ESC bays,
        unplugged through the hinged covers; (b) an axial lead-escape slot in the
        bore (like the key slots) so the leads slide aft with their sleeve;
        (c) motor-plate screws reachable with a 2.5 mm hex key from the intake
        (stage 1) or the sleeve's forward face (stage 2). ESC covers and the
        trunnion/disconnect-bay feed path are unchanged.
    - [x] **NAC-64-MOTOR-HET — HET Typhoon EDF motors — REJECTED 2026-10-05 (owner;
        analysis Claude Opus 5.5, aeronautical-engineering skill).** Evaluated 2W-25 fwd /
        2W-30 aft, 2W-30 x2, 2W-25 x2, the linked 1W-35 (4000 KV, 5S — not a "2W-35"), and a
        HET-matched rotor: no thrust gain over the QX QF2822 on 6S at equal current margin;
        Ø4 shafts vs the QX 3 mm hub; no published bolt pattern [REF-EDF-004]. Stages stay
        CO-ROTATING within each nacelle (port/stbd mirrored). Revisit only with 8S.
    - [ ] **OD-3 DECIDED 2026-11-12 (owner): the 70 A Open-Secure-ESC (`tools/esc70_design.json`) is
        accepted for the QF2822-2300KV; the 80 A builds below are not pursued.** Basis: independent
        assessment 2026-11-12 (electrical-engineering skill; Owner Decision Brief with the six checks
        and figures: `docs/ESC_RATING_OD3_BRIEF.md`, figures by `tools/od3_esc_figures.py`): demand is 44 A sustained (worst-loaded fan),
        57 A full throttle at 24 V, about 63 A on a fresh 25.2 V pack, and the motor's own limit is
        60 A / 10 s, so a 70 A board covers every current the motor can use. At nacelle scale 1.06 the
        80 A layout misses the bays by 0.96 in (24.5 mm), or 0.43 in (11.0 mm) with the 70 A signal width, and has the same
        loss per A² (8.7 mW/A², two FETs per leg), so it buys no thermal margin at the operating
        current. Conditions: NAC-64-ESC70-QUAL below, and the I-squared-t current limit in
        NAC-64-FUSE-COORD. The 80 A sub-items that are about bay placement (.a, .b, .j, .k) now apply
        to the 70 A board.
        **CAUTION — no other ESC without a full engineering analysis.** The 70 A rating is valid only for the Open-Secure-ESC design analysed here (`tools/esc70_design.json`). Do not substitute any other ESC (commercial, another Open-Secure-ESC build, or a changed layout) until it has been analysed for this motor and bay: current demand (44 A sustained, 57-63 A peak, 60 A / 10 s motor limit), thermal performance in the bay at hot ambient, fit, current-limit behaviour and fuse coordination. A commercial ESC's rating is an unverified label; any commercial ESC shall be rated at least the motor maker's 80 A recommendation and still be analysed. Consequence of an unanalysed ESC: overheating or cut-out in hover loses a fan and likely the aircraft (WARNING if people are under or near the aircraft; a FET that fails shorted across the 6S pack is a fire hazard, WARNING).
    - [ ] **NAC-64-ESC70-QUAL — conditions of the OD-3 70 A acceptance (2026-11-12).** (1) Bench
        thermal test of a built board at 44 A sustained in 176 deg F (80 deg C) air at hover
        airflow, thermocouple on the FETs, against the 257 deg F (125 deg C) design limit. The model
        predicts about 207 deg F (97 deg C) at 44 A and 176 deg F ambient, but uses a 77 deg F
        (25 deg C) design ambient, omits switching loss and rests on an estimated 0.35 convection
        factor. (2) Desync/stall detection and current-limit response time on the bench (cooling is
        the fan's own airflow, which drops when current rises). (3) Read the TPHR8504PL
        safe-operating-area and pulse ratings (REF-SEMI-001) against limit overshoot. (4) Bulk
        capacitor ripple-current rating at 44 A sustained and 63 A peak (with NAC-64-ESC-80A.j item 2).
        (5) Firmware limit per NAC-64-FUSE-COORD: up to 60 A for at most 10 s, folding back to the
        qualified wire rating.
        (6) Owner 2026-11-19 (FE split plan R9, option C): add a common-mode choke rated for the
        branch current at the ESC input wherever it fits the board (44 x 33 mm, OSESC-NAC; and
        OSESC-TAIL-1); the per-branch chokes leave the Flight Engineer, and the bulk ripple
        capacitance of item (4) is the ESC's own (`docs/plans/2026-11-19-001-feat-flight-engineer-split-relayout-plan.md`).
    - [x] **NAC-64-ESC-80A — 80 A Open-Secure-ESC builds (owner 2026-10-03,
        **CLOSED 2026-12-14 (Theme N sweep, group B):** superseded by OD-3 (owner 2026-11-12: 70 A accepted, 80 A builds not pursued). Sub-items closed with it, except 80A.h (Open-Secure-ESC repo follow-ups).
        Stab-Rabbit-coding: two 80 A 6S ESCs that fit against the 64 mm thrust
        tube; supersedes NAC-64-ESC-70A, the earlier 70 A placeholder).** The
        ESCs are Open-Secure-ESC builds, not purchased parts. Their other axes
        are inherited from the 50 A family: 6S, CAN-FD + RS-485, Faraday,
        sensorless FOC. The owner allows both the bay geometry and the ESC
        topology to be restacked, and both are co-optimised (ce-optimize).
        Mass rows in `tools/nacelle_mass_cg_64.py` stay at 42 g (0.093 lbm)
        ASSUMED until a placed board is weighed. Feeds plan U10 (PDB, fusing,
        conductors).
        - [x] **NAC-64-ESC-80A.a — variant A, all wires leave one end** (Open-
            **CLOSED 2026-12-14 (Theme N sweep, group B):** superseded by OD-3.
            Secure-ESC "Same-end, opposite faces" egress row; that row is still
            Open/unresolved and needs a stackup plus an inner-plane shield fix).
        - [x] **NAC-64-ESC-80A.b — variant B, phase leads leave the opposite
            **CLOSED 2026-12-14 (Theme N sweep, group B):** superseded by OD-3.
            end from pack + signal** (the "Opposite-end" row, with the signal
            connector moved to the pack end).
        - [x] **NAC-64-ESC-80A.c — fit conflict to resolve** (RESOLVED by .i, 2026-10-03). The current bay
            (23 + 10 mm = 0.91 + 0.39 in panels x 42 mm (1.65 in), 4.0 mm
            (0.16 in) stack, mount radius 37.2 mm (1.46 in)) cannot take the
            matrix's 80 A row (2 x IRFB4110 TO-220 per leg, 12 FETs; the
            31.86 mm (1.25 in) creepage width from [9] Table 6). Candidate SMD
            FET: Toshiba TPHR8504PL [Open-Secure-ESC REF 49], already owner-
            selected for the 50 A family.
        - [x] **NAC-64-ESC-80A.d — harness and metrics:** radial stack, panel
            widths, bay length, nacelle mass/CG shift (PIVOT_Z re-iterate),
            FET junction margin at 80 A, creepage, part count. Done 2026-10-03
            by Claude Opus 5.5: `tools/esc80_cooptimize.py` (ray-cast 64 mm
            skin, area model from the as-placed 50 A board, lane thermal),
            design point `tools/esc80_design.json`.
        - [x] **NAC-64-ESC-80A.g — co-optimisation result (SUPERSEDED by .i): was SHORT by 0.26 in
            (6.5 mm).** 20 experiments took the margin from −7.84 in (−199 mm)
            to −0.26 in: the ESC needs 2.38 in (60.5 mm) and the bay gives
            2.13 in (54 mm), Z 103–157 at az 72/252. Best point: 23 + 12 mm
            panels, 2 x TPHR8504PL per leg, duct-side face ≤ 1.1 mm parts,
            1.5 mm cover (structural VERIFY), packing 0.60, T_ch 120 °C (limit
            125), hover slack +3.3 mm. The power panel is binding. Owner
            decisions needed to close it: (1) two bays per ESC (declined for
            pre-approval), (2) a smaller sourced Faraday frame than WE-SHC
            3670209 (388 mm² courtyard), (3) a harness revision for an
            in-layout cooling lane. Lessons:
            `docs/solutions/design-patterns/annular-esc-bay-length-is-set-by-radial-stack-not-panel-width.md`.
        - [x] **NAC-64-ESC-80A.i — FIT CLOSED at screening level (2026-10-03,
            Claude Opus 5.5; owner approved two bays/ESC, smaller shield,
            in-layout lane, longer bay; packing 0.75 both faces with pours and
            thermal vias; harness loops).** Harness model 2
            (`tools/esc80_cooptimize.py`, point `tools/esc80_design_m2.json`):
            each ESC spans TWO neighbouring hinged bays (power bay + logic bay),
            23 + 16 mm panels. Margins: variant A (all leads fwd) +0.13 in
            (+3.2 mm) at az 232/302, Z 107–154; variant B (phases aft)
            +0.12 in (+2.96 mm) at az 38/106, Z 96–148. T_ch 72 °C (limit
            125), hover slack +0.11 in (+2.7 mm), CG +1.7 mm aft. Findings:
            both bay ends are SKIN-limited (no other system in the way); the
            forward limit is the fixed Z 70.06 bulkhead aft face (disconnect bay
            beyond, not entered); harness loops at 3 x OD minimum
            [REF-NASA-001 Table 7-1] live in the skin-thin rings beyond the
            board where possible. Rejected: WE-SHC 3670110 (2.8 mm ref breaks
            the 2.0 mm power-bay cap), 4 mm in-layout lane (T_ch 379 °C).
        - [x] **NAC-64-ESC-80A.j — open items behind that result:** (1) re-site
            **CLOSED 2026-12-14 (Theme N sweep, group B):** superseded by OD-3 (the 70 A bay work is NAC-64-ESC-BAYS / ESC-OUTLINE).
            the bay-tied webs (Z 74.35 / 139.85) and the cooling ports to the
            four new bays; (2) 1210 bulk caps sourced ≤ 2.0 mm tall (power-bay
            cap); (3) phase/pack/signal lead ODs and bullet length measured
            (VERIFY); (4) pour widths re-derived with conductor_sizing.py at
            80 A (pour area is an ESTIMATE); (5) inter-bay interconnect part;
            (6) place the boards in KiCad (facet_placement.py) to confirm the
            0.75 packing; (7) PIVOT_Z re-iteration for the CG shift; (8) variant
            A's forward power-panel end tapers to 0.77 in (19.57 mm) against a
            0.76 in (19.4 mm) pack terminal row — 0.2 mm egress margin, confirm
            in placement. Review 2026-10-03 (ce-code-review) moved thermal to
            per-ESC fitted area: T_ch 76.6 °C (hotter ESC, B), still ≤ 125.
        - [x] **NAC-64-ESC-80A.k — RE-OPENED 2026-10-04: the dorsal nozzle servo
            **CLOSED 2026-12-14 (Theme N sweep, group B):** superseded by OD-3 and the G1 bay layout.
            and shroud took variant A's space (Claude Opus 5.5).** The owner's
            spine servo (`nacelle_nozzle_servo_64mm.scad`, pocket az 250–292,
            Z 138–187, starboard frame) and the resized dorsal shroud
            (`tools/dorsal_shroud_resize_64.py`, solid to r 34.9 over az
            226–314 from Z 100) occupy the sector where variant A's two bays sat
            (az 232/302, Z 107–154). Both pods are affected (the sector is
            symmetric about 270). `esc80_cooptimize.py` now carries this as a
            default keep-out; the 2026-10-03 best point no longer passes.
            Measured, not blanket: the trunnion/disconnect/nav exclusions were
            replaced by Z-limited keep-outs, but the inboard skin (146–240) is
            too thin for a bay at any Z. **Usable annulus per pod is now ONE
            sector, az 30–114 (port frame), runs 40–70 mm (Z ≈ 84–155)** — room
            for one hinged bay pair; two 80 A ESCs need four. Owner decision
            required (options in the 2026-10-04 session report).
            **Follow-up, same day (owner: Z buffer for unfinished linkage; weigh
            CG and an ESC forward of the pivot).** Servo/linkage keep-out widened
            to az 244–298 from **Z 128** (pocket 138, minus a 10 mm buffer) to the
            nozzle. Shroud surface merged from `nacelle_dorsal_shroud_64_gen.scad`
            (option `shroud_scad`). The shroud only rises from Z 120, so bays under
            it run Z ~96–128 (24–32 mm). Best case, 23 + 12 mm panels, two bays
            per ESC: one ESC fits at +0.55 mm (az 38/98, Z 106–156, centre 124.6);
            the second, under the shroud, is −24.5 mm. **Forward of Z ~85 no bay fits
            at any width** — skin r 42–45.6 mm against the ~46 mm a hinged board at
            r 37.2 needs — so no in-pod ESC can be centred forward of the 109.7 mm
            pivot. CG (rotating assembly, ESC 52.2 g ESTIMATE): both in pod
            +1.10 mm; one in pod / one off +1.09 mm; both off-pod +0.23 mm; a
            hypothetical ESC at Z 90 would balance the servo (−0.06 mm), but there
            is no room for it.
        - [x] **NAC-64-EDF-2300KV — owner correction 2026-11-02 (supersedes the 2400 KV
            **CLOSED 2026-12-14 (Theme N sweep, group A):** (a) vane swirl re-checked by ratio at 1368 W / 46,920 rpm / tandem 41.8 N: ~11.3 deg at r_m against the 12.0 deg built, inside the first-pass uncertainty, vanes unchanged (note in `edf_motor_mount_64mm.scad`; the old mdot 0.385 kg/s does not follow from its own inputs, 0.347). Confirmation stays NAC-64-VANE-CFD. (b) hand checks recomputed: bore 149 kt (76.8 m/s), M 0.23, tip 157 m/s (M 0.46) (`NACELLE_64MM_VERIFICATION.md` §2); the stored intake-CFD runs were made at 20.9 N and are re-run with the CFD items (sweep list). (c) resolved (OD-3). (d) is NAC-64-FUSE-COORD. (e) historical.
            / 2135 gf basis recorded below and the 70 A decision).** The flight EDF is the
            QX QF2822-**2300KV**: 83.60 ozf (2,370 gf), 24 VDC, 57.0 A, 1,368 W, **80 A ESCs**
            [REF-EDF-003 second sheet]; nacelle tilt is **−5° to +135°** (0° horizontal),
            a 140° span. Machine-readable in `current-specification/flight_limits.json`.
            Sources already corrected: `docs/flight_envelope.md`, `tools/flight_envelope_endurance.py`,
            `tools/nozzle_servo_linkage.py`, `tools/tilt_actuator_options.py`, tilt-span text
            in the drive/spar docs. **Still to recompute (not done by the correction pass):**
            (a) `edf_motor_mount_64mm.scad` vane swirl/torque (was 1265.4 W, 37.6 N tandem);
            (b) `docs/NACELLE_64MM_VERIFICATION.md` §2 inlet hand checks and the stored
            `nacelle_intake_cfd.py` results (thrust input now 23.24 N); (c) ESC bays and the
            Open-Secure-ESC design (`tools/esc70_design.json`, `nacelle_64_scale.scad`) are
            sized for **70 A** — an 80 A ESC may not fit at scale 1.06 (owner decision);
            **RESOLVED 2026-11-12: owner accepted the 70 A ESC (OD-3, NAC-64-ESC70-QUAL);**
            (d) PWR-CONN-01 / fuse sizing against 57.0 A per fan; (e) the 2135 gf record below
            is historical.
        - [x] **NAC-64-ESC-80A.m — SUPERSEDED 2026-11-02 by NAC-64-EDF-2300KV (the 2400 KV basis
            **CLOSED 2026-12-14 (Theme N sweep, group B):** closed as marked.
            below was never specified or authorized). The 70 A conclusion was re-derived for the
            2300 KV and accepted by the owner on 2026-11-12 (OD-3, above). Historical:
            70 A is sufficient (2026-10-05, Claude Opus
            5.5; owner requirement 2135 gf per fan).** REF-EDF-003 2400 KV row: 22.2
            V, 57.0 A, 1265.4 W, 2135 g. Static fan laws (T ∝ n², P ∝ n³; aero
            skill propulsion §2): 2135 gf needs the same n and ≈ the same 1265 W
            at any pack voltage, so I = 1265/V. That is 57.0 A at 22.2 V nominal
            and 50.2 A at 25.2 V full. Below 22.2 V full throttle cannot reach
            2135 gf, so 57 A is the requirement's ceiling. An uncapped full
            throttle on a full pack would draw 57 × (25.2/22.2)² ≈ 73 A (≈2750 gf,
            more than needed): that is the case behind the 80 A figure, which is
            also the 2300 KV sheet's recommendation for a different winding.
            **Decision basis: 70 A continuous rating with a 70 A firmware current
            limit** (INA240 sense chain). 70/57 = 1.23 margin at the requirement.
            The 60 A suggestion leaves 5 % and is overrun on a fresh pack.
            One 0.5 mΩ shunt per phase now suffices (2.45 W < WSLP2512 3 W).
            **Fit at 70 A**, with the servo keep-out and Z buffer: unscaled pod,
            one ESC +9.4 mm, the other −15 to −20 mm. **Uniform enlargement
            (owner-authorised): s = 1.06 (P64_K 1.21→1.283, P64_A 1.13→1.198;
            duct, lip internal geometry and mount radius unchanged) passes:**
            20 + 14 mm panels, two bays per ESC, A +12.96 mm (az 324/258), B
            +18.1 mm (az 80/22), T_ch ≤ 65.6 °C, egress OK. s < 1.06 fails. The
            logic bays at az 258/264 need the dorsal shroud's solid fill pocketed
            forward of the servo buffer. HOLD on applying s to the pod:
            `nozzle_servo_linkage_64.py` (Z_NOZ 187.86 and the servo stations),
            `nacelle_mass_cg_64.py` (K/A) and the shroud generator are absolute
            and in active work. The CG shown by the harness for scaled pods is not
            valid until `nacelle_mass_cg_64.py` is re-run on a re-rendered pod.
        - [x] **NAC-64-ESC-80A.l — existing pod conflict, independent of the 80 A
            **CLOSED 2026-12-14 (Theme N sweep, group B):** resolved: the pod SCAD no longer has ESC_BAY_AZ; bays follow G1.
            boards:** `nacelle_pod_64mm_tandem.scad` still cuts an ESC bay at
            `ESC_BAY_AZ` 248 (port 292) and the stage-2 motor-lead slot at az
            248, Z 119→nozzle ring. Both lie inside the new dorsal shroud, and the
            slot runs along the edge of the servo pocket (250–292). Re-site
            both when the ESC location is decided.
        - [ ] **NAC-64-ESC-80A.h — Open-Secure-ESC follow-ups found:** the 50 A
            faceted PCB carries an LQFP-64 MCU while the schematic is RHB
            VQFN-32; the decision-matrix Amperage sheet still lists IRFB4110
            TO-220 although every build uses TPHR8504PL [OSE 49].
        - [x] **NAC-64-ESC-80A.e — re-run `tools/nacelle_esc_bay_fit.py` and the
            **CLOSED 2026-12-14 (Theme N sweep, group B):** superseded: the bay fit is G1 (NAC-64-ESC-OUTLINE).
            cooling ports (NAC-64-GEOM-02)** against the chosen bay.
        - [x] **NAC-64-ESC-80A.f — record lessons learned** (ce-compound): `docs/solutions/design-patterns/annular-esc-bay-length-is-set-by-radial-stack-not-panel-width.md`.
    - [x] **NAC-64-PROP-01 — proportions optimised (owner 2026-10-03: "minimum
        radial scale, lengthen to canon at that diameter, optimised for
        aerodynamics, thrust, weight and canonical shape").** Done by Claude Opus
        5.5, `tools/nacelle_64_proportion_trade.py`, re-calibrated on the
        rendered pod: radial 1.21 (packaging minimum), canonical axial stretch
        1.13 -> L 8.24 in (209.3 mm). Canon L/D re-measured on QMx Sheets 3/4
        [REF-CAD-003]: 2.24 plan / 2.31 side; the pod is 2.29 / 2.08 (the 50 mm
        pod was 2.46 / 2.22 — skinny in plan, as the owner saw; the 1.28 x 185.2
        mm pod was 1.92 / 1.74). Hover clearance on the 3.0 in gear is held at
        >= 0.5 in (12.7 mm), a floor Claude chose — owner may revise.
        Supersedes the 1.28 radial / fixed-length decision of 2026-10-03.
    - [x] **NAC-64-LIP-01 — rounded intake lip as a proper aerodynamic design
        (owner 2026-10-03).** CFD-selected (`tools/nacelle_intake_cfd.py`, real
        external forebody, hover): 2:1 internal ellipse 16 x 8 mm (contraction
        ratio 1.56), external ellipse with the same 4.0 mm nose radius, ring to
        42.5 mm, straight 64 mm duct to the rotor at Z 30.5 (no tip-gap growth).
        Eight variants run; this is the only one with no reversed flow and
        <= 4.2 % rotor-face loss at r/R 0.95. Lip ring hollowed and vented.
    - [ ] **NAC-64-LIP-02 — confirm the lip on a bench.** Static thrust and inlet
        wall-pressure taps on a printed lip + duct section with a QX rotor,
        against the CFD trend (plan U12). Also run a cruise-condition CFD case
        (spillage drag of the 42.5 mm ring).
    - [ ] **NAC-64-CANON-01 — exterior canon rule applied to the nacelle
        (owner 2026-11-01, `airframe/AGENTS.md` "Geometry Integrity").**
        - [x] **NAC-64-CANON-01.a — intake cowl faired into the canonical skin
            (Claude Opus 5.5, 2026-11-01).** The held-cylinder lip ring (r 1.77 in
            (45.05 mm) to Z 0.92 in (23.3 mm)) is replaced by a per-azimuth loft:
            CFD lipE nose, then a monotone Hermite meeting the measured skin with
            G1 continuity at Z 1.10-1.77 in (28-45 mm) (`tools/nacelle_cowl_fair.py`
            -> `nacelle_cowl_fair_table.scad`). Canon reference: Henning engine
            renders [REF-CAD-002], QMx Sheets 3/4 [REF-CAD-003]. Hover CFD
            (`tools/nacelle_intake_cfd.py` lipE_cowl_*): equal to lipE, no
            reversed flow; the old r 45.05 ring was 2 points better at r/R 0.95
            (2.1 % vs 4.2 %) — traded for canon. Pod shell mass -0.7 g
            (389.4 -> 388.7 g, PA CF), CG +0.09 mm.
        - [x] **NAC-64-CANON-01.b — re-bake the published pod STLs — DONE 2026-11-22** with the
            NAC-64-HOLLOW-SKIN re-bake (pivot 118.2 converged).  Original item:
            (`nacelle_{stbd,port}_64mm.stl`, `tools/prep_nacelle_64_bake.py` ->
            `tools/bake_hull_frame.py`) from the new source. Held with
            NAC-64-PIVOT-RC: the mass tool reports PIVOT_Z residual +9.1 mm at
            HEAD as well (pre-existing), so bake once after the pivot converges.
        - [ ] **NAC-64-CANON-01.c — nozzle canon check.** The 64 mm iris (8
            shingled flaps in a housing ring) matches the canonical shingled
            exhaust can [REF-CAD-002 final-backside]; the canon notched petal
            trailing edge is NOT modelled — evaluate only with the 75-105 %
            area schedule held (`airframe/AGENTS.md` "Nacelle Nozzle Drive").
        - [ ] **NAC-64-CANON-01.d — SLS powder escape for the lip-ring cavity**
            (4 x 0.12 in (3 mm) vents, ~0.6 in (15 mm) long): meets the >0.08 in
            (2 mm) hole rule of the 3D Systems SLS Design Guide (June 2019,
            p. 6) but the guide warns confined cake packs dense — confirm with
            3D Systems (`docs/SLS_MATERIAL_SELECTION_3DSYSTEMS.md` §6 item 4).
            Material stays DuraForm PA CF (HDT 351 °F (177 °C) at 1.82 MPa; PA11/
            PA12 soften at 136/184 °F (58/84 °C) near the motors and ESCs).
    - [ ] **NAC-64-TILT-01 — tilt-axis inertia and trunnion loads (owner
        2026-10-03: "recalculate the moments of inertia for the larger nacelles
        ... the trunnion, bearings, gears, driveshaft and tilt servos will have
        to take the load").** `tools/nacelle_tilt_dynamics.py` (Claude Opus
        5.5): rigid-body I_tilt 2.73e-3 kg.m^2 (9.34 lbm.in^2), x2.02 the 50 mm
        pod; the old 7.19e-4 point-mass figure (TILT_SPAR_ANALYSIS §2.1.2)
        understated even the 50 mm pod ~1.9x. At the built drive's envelope
        (144 deg/s, 52.6 rad/s^2, x1.5 ultimate): drive margin 8.4x, 50T m0.8 tip
        ring Lewis FOS 12, Ø4 shaft 5.1 MPa — all pass. **Trunnion bearings are
        the critical item:** thrust moment (2.22 N.m ult; thrust x2, arm +7.14 mm)
        plus gyroscopic moment (0.39 N.m ult; two co-rotating rotors, 0.104
        N.m.s) across the 4.0 mm 6704ZZ span = **653 N (147 lbf) per bearing = 89 % of
        C0 730 N (JTEKT 6704-ZZ, REF-BRG-001), static safety factor 1.12** at
        ultimate (50 mm pod: 42 %, s0 2.40). The ~907 N "static rating" implied by
        WING_ATTACH §4.3a is a DYNAMIC rating — corrected there. Actions:
        Actions, worked 2026-10-03 (owner: "build in the properly sized bearings and
        implement all four items"):
        (a) DONE — C0 0.730 kN confirmed on JTEKT's own 6704 ZZ page (REF-BRG-001);
            minimum fs 1.0 for an oscillating bearing with impact, from JTEKT CAT.
            B2001E Table 5-10 (REF-BRG-003); design target fs >= 2 at ultimate.
        (b) BOUNDED, not measurable here — no QX rotor mass is published (owner
            supplied qx-motor.co/product/2365; its sheet gives motor 140 g and the
            97.5 mm outline only). With the 6804 pair the gyroscopic term is ~56 N of
            ~487 N per bearing, so doubling the ASSUMED spin momentum still leaves
            fs ~4.5. Weigh/tach a rotor at first article (NAC-64-FIT-02).
        (c) 3-D crossflow CFD, `tools/nacelle_crossflow_cfd.py` — see NAC-64-TILT-02.
        (d) DONE — owner chose a longer stub + thicker pylon-side joint: spar stub
            +7.0 mm (SPAR_TIP_PROTRUSION_64N 20.5), 2 x 6804-ZZ (C0 2.45 kN,
            REF-BRG-002) in `nacelle_trunnion_64mm.scad`: fs 5.0 at ultimate
            (aero bound included). The 1 mm flange base (outer-race stop + magnet
            floor + barrel-to-flange joint) is why +7, not +6. Nacelle +33 g,
            PIVOT_Z unchanged at 109.7 mm. Wing pinion/shaft unmoved.
        **Found in the 50 mm trunnion (not repaired, superseded part):** its
        barrel-to-flange load path runs through the bonded ring magnet (mesh slice at
        z 8.5 shows only a 0.9 mm ring inside the magnet bore), and its flange plate
        reaches the wing pad face with no running clearance.
    - [x] **NAC-64-TILT-03 — tilt tip stage has no clearance through the pod — RESOLVED
        2026-10-03 (Claude Opus 5.5): owner chose option A (m0.8, 10.5 mm face) +
        relief 1. Pod `tilt_drive_relief()` cuts the swept pinion/shaft envelope
        (part-frame arc -7.2..149.8 deg); trunnion gets a shaft arc slot; collar
        inserts re-patterned about the SPAR axis at 175/255/335 deg; nav port moved
        to 210 deg, outside the sweep. Re-sweep (tilt -5..140, +theta sign
        corrected): pinion/pod 0, shaft/pod 0, shaft/trunnion 0 mm3; pinion/ring
        35-40 mm3 steady = tooth engagement (root cylinder vs trunnion 0). CG
        re-converged 109.67 vs PIVOT_Z 109.7. Wing pinion: now a released part,
        `airframe/openscad/wings/wing_tilt_pinion.scad` (BRASS, 10.5 mm face,
        ISO 8752 Ø1.5x8 spring pin; printed would be FOS 2.86 at Lewis Y 0.277);
        real-tooth roll vs the ring 0.03-0.06 mm3 over the sweep, pod 0.
        BOM PINION-TILT-14T + PIN-SPRING-1.5X8; wing stick-out 17.5 mm
        (TILT_SHAFT_STICKOUT_64N, one value both wings). Images:
        docs/images/nacelle_64mm_tilt_joint_optionA{,_cutaway}.png.
        Original finding:
        (found 2026-10-03, Claude Opus 5.5; PRE-EXISTING in the 50 mm joint).**
        `nacelle_tilt_joint_context.scad` places the real wing (spar bore and
        Ø4.4 shaft bore measured on the mesh: shaft 25.6 mm aft, 1.7 mm up of the
        spar axis) against the 64 mm pod and trunnion; a manifold3d sweep over
        tilt -5..140 deg finds, worst case: wing-fixed 14T pinion vs pod
        474-1127 mm3 (every gear variant; clear only near 85-115 deg), Ø4 drive
        shaft vs the trunnion flange 28 mm3 and vs the pod collar 18 mm3 (all
        m0.8 variants). The 50 mm joint as rendered from source: pinion/pod
        581, shaft/collar 42, shaft/flange 9 mm3. `tools/nacelle_trunnion_fit.py`
        checks module, ratio and centre distance but never the pinion's orbit.
        Tip-gear variant B (m1.0, CD 32) clears flange and collar but its shaft
        at chord station 60.0 runs into the wing root tenon (58.5). Needs an
        owner decision on the relief geometry before any variant is built
        (image: docs/images/nacelle_64mm_tilt_joint_in_position.png).
    **2026-12-13 tear-out review (Brief P):** cord groove leaves 0.40 mm beside the screw clearance
    holes and 0.54 mm beside the press-fit dowel bores. Recommended: torque limit 0.25 in·lbf
    (0.028 N·m) + threadlocker, radially slotted dowel holes in the bronze, slip-fit dowels; move the
    groove at the next re-bake. **Owner 2026-12-14: P1-P3 adopted and built** (slip bores, slotted plate
    holes, torque in build-guide step 2B-1); P4 not adopted. Torque rests on a stand-in allowable: the
    bench coupon in Brief P stays open.
- [x] **LG-HOVER-01 — hover ground clearance — RESOLVED 2026-08-29.** Closed by
    NAC-MOULD-01 + the station/pivot move: **+9.8 mm on the existing 1.5 in
    gear**, owner-accepted. No landing-gear change is forced; the 3.0 in variant
    stays a rough-field option rather than becoming mandatory. Original finding
    retained below for the record.
    **(original)** — hover ground clearance was violated in the DEFAULT
    assembly (pre-existing, found 2026-08-29). The rotating assembly reaches
    nacelle-local Z **221.3** (the iris seats at 166.25 and runs 55.1 beyond —
    36.1 mm proud of the 185.2 mm shell). In hover the tip swings to hull Z
    **−41.39** against a **−38.1 mm** ground plane on the 1.5 in gear [1.5 in gear RETIRED 2026-09-06 (LG-31; LANDING_GEAR_ANALYSIS.md sec. 4.8) -- the 3.0 in flight gear is the only configuration] that
    `serenity_assembly.py` L505-518 calls "the ACTIVE (compact, default)
    variant" — a **3.3 mm strike on every vertical takeoff and landing**. The
    3.0 in gear clears by +38.6 mm. Either make the 3.0 in gear mandatory rather
    than "kept for rough-field missions", or shorten the nozzle stack. Sets the
    floor `PIVOT_Z ≥ 92.9` (3.0 in gear, 20 mm margin). Belongs to the landing-
    gear/fuselage WBS as much as this one — cross-file item.

- [ ] **NAC-64-TANDEM-FACTOR — the ledger counts the second fan of each tandem at full rated thrust
    (found 2026-12-14, EDF-DATA-01 audit).** `auw_ledger` and README take 4 x 2,370 gf = 9,480 gf; the
    50 mm basis applied an ASSUMED 0.9 tandem factor, and the vane analysis still uses one. A rear
    rotor in the front rotor's straightened wake does not in general add its rated static thrust.
    At an illustrative 0.9 the hover T/W 1.408 becomes about 1.27 (still above the 1.2 floor, WA-R18).
    Establish by thrust stand on the built tandem stack (physical test); until then T/W carries this
    as an unverified assumption.
    **2026-12-14 owner direction: use 0.9 until CFD or a bench gives better.** Applied in
    `tools/auw_ledger.py` (TANDEM_FACTOR): 8,532 gf total; hover_twin_2200 T/W 1.27, heaviest_4000_payload
    1.23 (floor 1.2). The intake CFD cannot supply the factor (no rotor modelled); a rotor (actuator-disc)
    model or the thrust stand is needed to replace it.
    **2026-12-14 flight envelope regenerated on the factor and the ledger.**
    - `tools/flight_envelope_endurance.py` now reads the AUW from `auw_ledger.json` (`hover_twin_2200`;
      the other three configurations are tabulated) instead of the hard-coded 6,091 / 6,318 / 6,336 g.
    - `docs/flight_envelope.md` (Rev U.1) regenerated:
      - T/W 1.223 with the payload (1.264 without);
      - theta_hover 54.8 deg;
      - V_min at 0 deg 105.3 kt (103.6 without payload);
      - hover 57 s PLANNING / 68 s NOMINAL at 194 / 186 A.
    - Density altitude at the 1.2 floor is now about 650 ft with the payload: almost no margin.
    - `docs/POWER_DISTRIBUTION.md` §8.3 T/W corrected (1.61 was the 50 mm baseline). Flagged there:
      its "fixed-wing glide" at the 70 % throttle cap is not available (V_min above V_NE), and the
      ~22 A shed saving is 50 mm basis.
    - Manual synced.
- [ ] **SPAR-20-AERO** — The re-lofted section is **no longer S1223** (root
    12.1 → 17.6 % t/c, tip 18.9 → 25.5 %). Every aero figure citing this wing —
    including the 7.6 N lift figure at `wings_s1223_revo.scad` L35 — becomes
    **requires-verification** until CFD or bench data exists. Do not present the
    re-lofted wing as an S1223 performance match.
    **2026-12-14 (Brief O, O-3): 2-D XFOIL polars** (`docs/WING_SECTION_XFOIL_2026-12-14.md`): root
    section CLmax 2.13, (L/D)max 54 at Re 182,000 (S1223 reference 2.29 / 71); tip section (t_scale 2.20)
    separated over most of its range at Re 131,000, (L/D)max about 11: a warning, not a number. Still
    open: 3-D build-up, and tip data from tunnel or flight; tip-thickness option for the owner.
    **2026-12-14 (O-3, 2-D RANS tooling):** `tools/wing_section_rans/` (mkcase.py, run.sh, post.py)
    now runs: cases had diverged near iteration 200 from a gmsh boundary-layer thickness default, and
    every OpenFOAM function object aborts in the v1912 build
    (`docs/solutions/runtime-errors/gmsh-boundary-layer-thickness-ignores-nblayers.md`). No RANS polar
    yet; still open: the root/tip polar sweep, a 3-level grid study (GCI), and the LM inflow-turbulence
    sensitivity.
    **2026-12-15 (S7, 2-D RANS lean sweep, UNVERIFIED single mesh)** (`docs/WING_SECTION_RANS_2026-12-15.md`):
    root Cl 1.64 at 8 deg, stalled by 12 deg (XFOIL said CLmax 2.13); tip separated at every alpha
    (agrees with XFOIL). Still open: root 10 deg, GCI, S1223 check against verified published data, URANS tip.
- [x] **SPAR-20-TSCALE** — CLOSED 2026-11-28 (S6): `tools/wing_airfoil_integrity.py` PASS at the built scales
    (root t_scale 1.460, max t/c 17.72 %; tip 2.200, 26.70 %; both closed, valid sections).  Original:
    `s1223_section()` carries a note that `t_scale` was
    intended for 0.85–1.0 and had "left that range long ago" at 1.25. This work
    takes it past 2.0; run `tools/wing_airfoil_integrity.py` before any
    downstream gate.
- [ ] **SPAR-20-ALLOW** — No verified CF tube flexural allowable exists in
    **2026-12-14 (owner, Brief O, O-2):** buy a named tube whose maker publishes flexural data and add a
    REF-MAT entry; then an ASTM D7264 bend coupon on the procured lot before flight. Waiting on procurement.
    `REFERENCES.md`. The FOS 9.1 quoted in the plan uses a 300 MPa cross-ply
    stand-in; obtain a real coupon/mill figure before release (TODO §0.8).
- [x] **SPAR-20-WIREOD** — **CLOSED 2026-11-12 (owner): the feed wire is Daburn 2617/10**, 0.207 in
    (5.30 mm) nominal OD per its spec sheet [REF-PWR-016], UL 3212, 150 °C, 600 V, 105/30 tinned. It sits
    inside the 0.217 in (5.5 mm) envelope the OD-17 route, channels (`OD17_WIRE_D`) and checks are built
    to, so nothing is re-cut; the 3 × OD bend check at 5.5 mm is conservative for 5.30 mm. Daburn states
    no OD tolerance: measure incoming wire (receiving inspection) against the 5.5 mm envelope. BOM
    WIRE-10AWG updated. Original item: `bom_revS.csv` records no OD for `WIRE-10AWG`. The
    whole bore chain scales off the assumed 5.5 mm; measure the procured wire.
    **2026-11-11 (S2):** still open. The BOM row is a generic marketplace wire with no manufacturer, so
    no datasheet can be cited for what will be procured. The as-built paths (bend R, channel size, bundle
    corridor) all scale off 0.217 in (5.5 mm); the checks re-run in seconds if `WIRE_D` changes. Needs the
    owner's caliper reading of the procured wire, or a named product with a manufacturer datasheet.

- [ ] **WIRE-10AWG-MASS — feed-wire mass and terminations (finding 2026-11-12).** The BOM/ledger
    carry WIRE-10AWG at 80 g, the old short-pair figure: about 3.8 ft (1.15 m) of Daburn 2617/10 at
    69.5 g/m. The feed is four conductors per nacelle, eight in all, from the Flight Engineer through
    the CF spar to the disconnect bay; the pod-side runs are 2.43 / 2.78 in (61.7 / 70.7 mm) and the
    wing-side run is not drawn yet. Re-derive the length and mass when it is (likely several times
    80 g). Also: the BOM previously named XT30 connectors on this wire; XT30 class is about 30 A,
    below the 44 A design current, and the drawn route ends at M3 stud ring terminals in the bay.
    Settle the Flight Engineer-end termination with the fuse study (NAC-64-FUSE-COORD).
- [ ] **NAC-64-WIRE-QUAL** — Owner OD-24 item 3 (2026-11-11): the four feed wires run **unbound**.
    Qualify the chosen 10 AWG wire by a cycle test on the real spar length: 140 deg twist per tilt
    cycle **plus the installed 0.65 in (16.5 mm) centreline channel bend**, to the service life. Ask
    Daburn for 2617/10's minimum bend radius first. If the test fails, redraw the channel to about
    0.73 in (18.5 mm) centreline so the inside radius meets 3 x OD (check the bend chamber has room).
    **2026-11-16 (brief review finding 5, owner: "run the test"):** the brief now says the route "fits
    geometrically; qualification pending" this test. It is an owner bench test (plan §7 physical
    build block); the fallback needs about +2 mm more joint shift (OD17-FALLBACK-CLR).
- [ ] **NAC-64-FEED-THERM** — Owner decision 2026-11-11 (ESC wire report review,
    `reports/UAV ESC wire market survey.md` Decision 1): **test the current spar first.** Load-bank the
    four 10 AWG feed conductors in the spar at 44 A and 38 A sustained with a thermocouple on the spar
    wall. Pass: wall at or below the procured resin's wet Tg minus 50 deg F (28 deg C). Only on a fail,
    move to a high-temperature spar (wet Tg at least 352 deg F (178 deg C)) with an in-spar sleeve rated
    at least 302 deg F (150 deg C). Needs: the procured spar's resin datasheet (wet Tg); a catalogued
    CMH-17 edition and section for the Tg-margin rule.
- [ ] **NAC-64-DESIGN-AMPS** — Owner decision 2026-11-11: the sustained per-fan design current is the
    most heavily loaded fan at 21.0 V including control headroom, about **44 A** (ESTIMATE, 57 A x
    (21/24)^2), not the 38 A mean hover. Re-derive it from the flight-control allocation and the CG
    offset when those exist. Short-time case: 57-63 A (63 A on a fresh 25.2 V pack) unless the
    throttle is capped at 60 A.
- [ ] **NAC-64-PHASE-TEST** — Owner decision 2026-11-11 (report Decision 3): before enlarging the pod's
    lead conduit, load-bank three 200 deg C phase leads at about 38 A RMS at 176 deg F (80 deg C) on the
    real lead length. Test 12 AWG AT121925 and 14 AWG AT141927 (the latter in the existing 0.197 in
    conduit). If 14 AWG passes, no pod change; otherwise open the conduit and stage-2 slot to about
    0.28 in (7.0 mm) for AT121925.
- [ ] **[CAUTION] NAC-64-FUSE-COORD** — Owner decision 2026-11-11 (report Decision 4, option B;
    CAUTION per `AGENTS.md`: aircraft loss, WARNING only if people are under the hover): the
    BOM FUSE-ESC-40A is below the 44 A design current and the 57 A peak. Run a coordination study with
    three curves on one plot: fuse time-current, wire short-time rating, and the ESC limit. **The ESC
    current limit shall be I-squared-t / fold-back:** up to 60 A for at most 10 s, then fold back to no
    more than the qualified wire continuous rating. The fuse carries 44 A continuous and 57-63 A for
    10 s. The 297 MINI family likely tops out at 40 A (unverified), so expect a MIDI-class fuse and
    holder; check bay space. OD-3 (ESC rating) was decided 2026-11-12: 70 A, conditional on NAC-64-ESC70-QUAL (44 A
    sustained at bay temperature).

---

## §1.1.5 — Nacelle Trunnion Pivot and Tilt Drive

**Owning plan:** `docs/plans/2026-08-29-004-feat-nacelle-trunnion-pivot-tilt-drive-plan.md`
(child of §1.1.4's plan). Builds the mechanism that hangs off the fixed spar:
how the nacelle pivots on it, how tilt is driven, and how the nozzle drive
survives losing its rotating-spar datum.

**Drive trade study — decided 2026-08-29.** Four architectures evaluated; the
deciding finding is kinematic, not preference:

> The tilt axis is the spar axis, running **spanwise along hull X**. A belt
> spanning fuselage → wingtip must have its pulleys separated along X, so its
> pulley axes are **perpendicular to X** — but the driven element must rotate
> **about X**. **A spanwise toothed belt therefore cannot reach this pivot
> without an added bevel/worm stage at the tip.** It does not remove gears; it
> adds a belt in front of them. A shaft parallel to X has no such mismatch and
> meshes the ring with a plain spur pair.

| Option | Right-angle stage? | Airfoil penalty | Verdict |
|---|---|---|---|
| **A — spanwise Ø4 shaft + spur pair** | **no** | none beyond the spar | **SELECTED** |
| B — spanwise belt + bevel at tip | yes | none | rejected (dominated by A) |
| C — concentric torque sleeve over the spar | no | **severe**: tip t/c 24.8 → 31.3 % | rejected on airfoil |
| D — shaft to tip + belt final stage | no | none | fallback if spur backlash bites |

Also decided: the drive is bound by **travel, not torque**. 140° (was 145°, corrected 2026-11-02) from a 180°
servo needs a 1.24× step-**up**, so the shaft carries only 0.143 N·m against the
DS3225's 2.402 N·m — the servo is ~17× oversized (see SPAR-25-6).

- [x] **SPAR-25-1 (U1) — kinematics FROZEN 2026-08-29 (owner direction: the stage
    is a REDUCTION, not a step-up).** Module 0.8, 14T pinion / 50T ring, i = 3.571,
    shaft 1.389 rev per 140°, C = 25.6 → wing shaft station 53.6; recorded in
    `docs/WING_ATTACH_INTERFACE.md` §4 and `nacelle_trunnion.scad`. The A/B/C/D
    trade is recorded in this section and in plan 004. `tools/tilt_drive_sizing.py`
    was never written and is not needed — the built numbers supersede the sizing
    sweep it would have run. The step-up premise below is retained as history.
- [x] **SPAR-25-2 (U2) — BUILT 2026-08-31 (`nacelle_trunnion.scad`, 2 × 6704ZZ
    not 6804; stub 13.5 mm; see `WING_ATTACH_INTERFACE.md` OI-8).** Original text —
    Trunnion + bearing stack at ring-plane X ≈ 28 mm,
    OD ≤ the measured 53.4 mm envelope. **Bearing duty is attitude-dependent** —
    nacelle thrust is axial to the spar in cruise and transverse in hover, so a
    stack chosen for one attitude is wrong for the other.
- [x] **SPAR-25-3 (U3) — BUILT at station 53.6, not 43 (the reduction moved C to
    25.6; plan 004 "CORRECTION 2026-08-29").** Original text — Ø4.4 drive-shaft
    bore at station **43**, spanwise,
    between the Ø20.4 spar (station 28, occupying 17.8–38.2) and the AK7455 SPI
    conduit (station 54). Station 40 was the first pick and **overlaps the spar
    by 0.4 mm** once the spar moved to 28; minimum clear station is 41.6.
    The wing now carries **three** spanwise bores; they must not intersect.
- [x] **SPAR-25-4 (U4) — BUILT 2026-08-31: integral 50T ring on the trunnion +
    14T pinion (module 0.8).** Original text — Tilt ring gear (sector is sufficient
    — the sweep is only 145°) + pinion; mesh stays outside r = 25 mm.
- [x] **SPAR-25-5 (U5) — SUPERSEDED 2026-11-21 (owner, OD-9 closed):** the fixed sun gear it
    needed belongs to the mechanical nozzle sync drive, which the servo nozzle drive (owner
    2026-09-28, airframe `AGENTS.md` "Nacelle Nozzle Drive") replaced; the nozzle servo is the
    KST CM07 (D-SV-1, owner 2026-11-21).  Nothing in the 64 mm joint needs the sun's axial home.
    *Original entry:* **BLOCKED 2026-09-10 on an owner decision** (§1.1.3.1
    "[BLOCKED] KTD3"; `docs/NOZZLE_DRIVE_TRADE.md` "What is blocked"): the fixed
    sun has no axial home in the as-built joint (bearing-stack margin 0.0 mm).
    Choose (i) spend flux margin, (ii) spend wing geometry, or (iii) reopen the
    datum. Original text — Nozzle drive re-datum: sync gear mounts to the
    **fixed** trunnion, coaxial with and inboard of the tilt ring. A fixed spar
    is a *better* datum than the rotating one it replaces. Delete the spar crank.
- [x] **SPAR-25-6 (U6)** — **CLOSED 2026-12-14 by reference (owner, Brief O, O-1):** superseded by decision D5 (`docs/TILT_ACTUATOR_SELECTION.md`: Pololu 20D + six-start worm + pin brake; BOM `SERVO-TILT` quantity 0, `GM-TILT-20D` quantity 2). Original text: Integration, load check, mass/CG, BOM, and the
    **actuator re-select** (multi-turn reduction ⇒ continuous-rotation gearmotor or
    stepper closed on the AK7455, not a limited-rotation servo; root `TODO.md`
    §0.8). The servo down-select (0.143 N·m vs 2.402 N·m) is folded into it.
    Trunnion still not registered in `serenity_assembly.py` (§1.1.3.7 VERIFY).
    **2026-12-13:** the re-select was made by D5 (Pololu 20D + worm + brake, owner 2026-09-15/16), and
    the trunnion is now in `serenity_assembly.py`. Closed 2026-12-14 (owner).

**Blocking cross-item:** §1.1.4's reopened OQ5 (nacelle canonical offset vs
decoupling the tilt axis from the spar axis) **changes SPAR-25-2's trunnion
geometry** — if decoupled, the trunnion is no longer concentric with the spar
and the shaft/gear centre distance moves with it. Settle OQ5 before U2.

---

## Findings 2026-11-11 (code review of the OD-17 tools, Claude Opus 5.5)

- [x] **OD17-FAIR-WALL — CLOSED 2026-11-23 by reference:** its conditions are met -- the as-built
    drag re-run is done (OD17-FAIR-CFD, 2026-11-12), the outer-shape hold was released with the as-built
    fairing accepted (OD17-FAIR-BORE, owner 2026-11-21), and the skin is 1.5 mm under OD-25 option A
    (OD17-FAIR-SKIN, owner 2026-11-11).  The one-module refactor it suggested stays open as OD17-TOOLS-01.
    Original: **Fairing thickened 0.08 in (2 mm) per side** for
    the minimum wall (CFD body had zero wall at the collar bore); drag not re-run (OD-24 item 2).
    **Owner 2026-11-11: CFD re-run first** — see OD17-FAIR-CFD.
- [x] **OD17-FAIR-CFD — DONE 2026-11-12** (results in `docs/NACELLE_64MM_POWER_CROSSING_BRIEF.md`, "As-built fairing CFD": the as-built assembly is 0.181 lbf (0.806 N) against 0.147 lbf (0.652 N) for the idealised end plate, +23 %, mainly from the open 2.20 in (56 mm) bore beyond the collar; see OD17-FAIR-BORE). Original item: Owner OD-24 item 2 (2026-11-11): re-run the junction drag CFD on the as-built
    fairing** (outer half-thickness bore + 2.0 mm at the tilt axis, trailing edge cut at 2.0 mm) and
    compare with the zero-wall body that gave 14 % less drag than the 1.50 in glove
    (`od17_junction_cfd/`). Hold release of the fairing outer shape until done. If the drag penalty
    matters, reduce the thickening at the axis (it is a printability allowance, not structure) and
    re-run. Fold OD17-TOOLS-01 in first so the CFD body and the printed part come from one module.
- [x] **OD17-FAIR-HOLLOW — Fairing hollow, foam filled (owner 2026-11-11).**
    Owner direction: not a structural part, so a hollow shell with the minimum skin that holds its shape
    with a foam core. Built in `tools/nacelle64_wing_fairing.py` (`--skin`, default 2.0 mm): cavity =
    fairing section shrunk by the skin, kept a skin clear of the collar bore, pinion pocket, outboard face
    and wing pad face; 2 lb/ft³ closed-cell PU foam (FOAM-PU-2LB, `AGENTS.md` §7); two Ø0.16 in (4 mm)
    fill/vent holes in the outboard cap, which are also the SLS powder-escape holes (> 2 mm,
    REF-MFG-001 p. 6). Per side: shell 0.051 lbm (23.3 g) + foam 0.0008 lbm (0.4 g), was 0.080 lbm
    (36.4 g) solid; hover AUW 6,525 → 6,500 g, T/W 1.45 → 1.46. Ray-cast wall check: the shell body
    (X 2.08–3.04 in (52.8–77.3 mm)) is 2.0 mm; the thin readings (4 % of samples below 0.95 mm) are all
    in the end-plate fillet toe, which tapers onto the wing and is bonded. **Skin is open to the owner
    (OD17-FAIR-SKIN below).**
- [x] **OD17-FAIR-SKIN — Owner: fairing skin 2.0 mm (§7) or 1.0 mm (SLS min)?** **DECIDED 2026-11-11
    (OD-24 item 4): 1.5 mm under OD-25 option A.** Rebuilt: 20.7 g shell + 0.5 g foam per side, 5.0 g
    saved per aircraft; BOM and ledger synced. The 1.0 mm figure below was a mis-citation
    (SLS-WALL-FLOOR). Original brief:
    `AGENTS.md` §7 sets exterior shells at 2.0 mm; the SLS process minimum is 1.0 mm [REF-MFG-001 p. 15].
    1.0 mm: shell 0.039 lbm (17.5 g) + foam 0.5 g per side, saves 0.026 lbm (11.6 g) per aircraft, needs
    a §7 waiver; the outer half-thickness at the axis could then drop 1 mm toward the CFD shape
    (OD17-FAIR-WALL).
- [x] **OD17-FAIR-BORE — CLOSED 2026-11-21 (owner, brief C option C1): accept the as-built
    fairing; the outer-shape HOLD is released.** Original: the open bore beyond the collar
    (finding 2026-11-12, OD17-FAIR-CFD).
    The fairing's 2.20 in (56 mm) bore runs its whole length, but the pod collar ends at X 2.94 in
    (74.8 mm) and the trunnion at 3.11 in (79.0 mm), so out to the fairing's end at X 3.71 in (94.3 mm)
    the bore is an open forward-facing pocket. The CFD puts the as-built assembly +23 % over the idealised
    shape: 0.035 lbf (0.153 N) per fairing, 0.069 lbf (0.31 N) for two, at 40 kt (see the brief). Options for the owner: leave as is; add a nose cap that closes
    the bore past the collar (the idealised end plate approximates the result); or move the end plate
    inboard. Not decided and not changed. Needs an Owner Decision Brief with the six checks before any
    change, and a CFD run of the chosen variant.
    **2026-11-16:** the "mainly the open bore" cause is a hypothesis (brief review finding 1). An
    isolating run (`geom_asbuilt.py S --cap`: the pocket filled with a solid r 28 mm cylinder from the
    collar end to the fairing end, nothing else changed) is running with a same-machine repeat of the
    plain as-built case; their difference is the bore's share of the +23 %. The Owner Decision Brief
    waits on that result. The fairing outer shape stays HELD (finding 2).
    **2026-11-19 result:** capped 0.208 lbf (0.925 N) vs open 0.181 lbf (0.806 N): capping **raised**
    drag about 15 %. The bore is not the cause and a nose cap is ruled out (it supersedes the "nose cap"
    option above). The +23 % lies in the printing allowances or the real collar/trunnion/spar steps, not
    yet separated. Owner options now: leave as is, or fund isolating runs on those features. Outer shape
    stays HELD.  **Brief 2026-11-21:** `docs/THEME_N_DECISION_BRIEFS.md` brief C (recommends C1:
    leave as built and release the HOLD; 0.069 lbf (0.31 N), 6.3 W at 40 kt for both fairings).
- [ ] **OD17-FALLBACK-CLR — Fallback channel needs +2 mm shift (2026-11-16).**
    Finding 6 of the 2026-11-16 brief review; owner chose "study first". If NAC-64-WIRE-QUAL fails and
    the channel is redrawn to the 0.73 in (18.5 mm) centreline fallback, the aft pair's wire-to-duct gap
    falls from 0.088 in (2.24 mm) to 0.014 in (0.36 mm) at the present joint (duct outer r 34.5 mm,
    wire envelope 5.5 mm; `nacelle64_optD_concept.pod_side_path`, sweep of R and extra shift run
    2026-11-16 by Claude Opus 5.5). Restoring the as-built margin needs about +0.08 in (2 mm) more joint
    shift (25 mm total: gap 0.091 in (2.32 mm)); +1 mm gives 0.053 in (1.34 mm). At 3 x OD to the
    inside of the bend on the Daburn 5.30 mm nominal (centreline 18.65 mm) the +2 mm gap is 0.086 in.
    No minimum wire-to-duct gap is set in the repo. Not done: the bend-chamber and channel overlap
    check on a re-rendered pod at 25 mm, spar-root moment at 25 mm, the canonical-shape effect. Owner
    decides (Owner Decision Brief) only if NAC-64-WIRE-QUAL fails; until then OD-17 stands at 23 mm.
- [ ] **NAC-64-WIRE-TWIST — Verify the in-spar twist (2026-11-16).** Finding 11 of
    the brief review (owner: qualify the wording and log this item). The brief's "the bundle takes the
    tilt as twist in the spar bore" is a design intent. Not verified: the twist length available in the
    real spar bore (the model uses 2.76 in (70 mm)), the torque the four 10 AWG wires exert at the 140 deg
    stroke (it adds to the tilt-drive load), their torsional fatigue life, and the wing-side exit from
    the spar, which is not drawn. Done when each is computed or measured and cited; the fatigue part
    shares the bench rig of NAC-64-WIRE-QUAL.
    - [x] Computed 2026-11-28 (`tools/nacelle64_wire_twist.py`; C11000 G 6,400 ksi / E 17,000 ksi from
          the Copper Development Association C11000 page; 105/30 stranding from REF-PWR-016; 30 AWG
          strand dia from the standard table, REQUIRES VERIFICATION):
          - **Torque on the tilt drive:** about 2.4 lbf*in (0.27 N*m) for the four wires, with
            strands free to slide plus the jacket. The upper bound is 246 lbf*in if the strands lock.
          - **Axial slack:** the helix lengthens each off-axis wire by 0.025 in (0.64 mm), so the run
            must provide that much.
          - **Strand strain:** 0.44 % shear per 140 deg stroke over the model's 2.76 in (70 mm). That
            is plastic in soft copper, so each transition is a low-cycle fatigue cycle. Keeping it to
            0.10 % needs about 12.2 in (310 mm) of free twist length.
    - [ ] Fatigue life: needs a strain-life curve for the strand temper; none was reachable
          (copper.org's property table is on a host outside the network allowlist). Measure it on the
          NAC-64-WIRE-QUAL bench at 0.44 % strand shear.
    - [ ] Real twist length available in the spar bore, and the wing-side exit (not drawn): S6 wing
          work.
- [x] **OD17-JUNC-RETEST — End plate vs glove on as-built (2026-11-16).** DONE 2026-11-29: as-built glove
    1.145 N (0.257 lbf) vs as-built end plate 0.806 N (0.181 lbf), +42 %; the glove does not win, OD-17
    end plate stands (brief, "Blockage sensitivity and the as-built glove retest"). Was RUNNING 2026-11-28: as-built
    glove body `geom_asbuilt.py S --glove` (glove widened 28 -> 30 mm half-width, APPROXIMATION of the
    end plate's 2 mm wall; same open bore and real parts), case `glove_asbuilt`, to compare with
    `asbuilt` (0.806 N). Finding 3
    of the brief review (owner: keep the end-plate decision, add a dated caveat, retest). The 14 % drag
    advantage of the rounded end plate over the 1.50 in glove compared two idealised zero-wall bodies.
    Re-run both on as-built geometry (printed wall, bore treatment as decided under OD17-FAIR-BORE) with
    `tools/od17_junction_cfd/`. Done when the brief's OD-17 junction basis cites the as-built
    comparison; if the glove then wins, it returns to the owner.
- [x] **OD17-CFD-BLOCKAGE — Check the strip CFD for blockage (2026-11-16).** DONE 2026-11-29: far field
    doubled, strip drag -4 % idealised / -8 % as-built; as-built/idealised ratio 1.24 -> 1.19 (brief
    limits updated). Was RUNNING 2026-11-28: the
    as-built and end-plate cases at Y +-0.24 m (`mkcase.py S <body> 0.24`, cases `*_y240`). Finding
    14 (owner: correct the far field and check blockage). The domain's slip far-field walls are 4.7 in
    (120 mm) above and below the tilt axis (`mkcase.py`), not 1.8 in as the brief said. Measured
    blockage (frontal area of the body over the domain cross-section, 2026-11-16): 15.4 % as-built,
    16.1 % capped-bore. That is high for a solid-wall-like boundary, so absolute drag is inflated.
    Re-run one case with the far field doubled (Y +-0.24 m) and report the change in strip drag and in
    the as-built/idealised ratio. Done when the brief's limits state the measured sensitivity.
- [x] **OD17-TOOLS-01 — One fairing module.** The NACA section, TE line,
    **CLOSED 2026-12-14 (Theme N sweep, group A):** `tools/od17_fairing_section.py` holds the NACA section, the TE lines (baseline and measured-from-wing) and the outline; the three tools import it. Floor picked: 0.039 in (1.0 mm), the printed part (the CFD bodies were 0.6 mm; re-run the junction CFD only if its drag comparison is re-cited). Baseline volumes reproduce exactly on the un-baked stbd pod: aft fairing 1.9634 in3 (32,174 mm3), glove 4.8543 in3 (79,548 mm3).
    loft and cap code is copied in `nacelle64_optD_aft_fairing.py`, `nacelle64_optD_glove.py`
    and `od17_junction_cfd/geom.py`, and the copies differ: the TE half-thickness floor is 0.039 in (1.0 mm)
    in the first two and 0.024 in (0.6 mm) in `geom.py`; the TE line is hard-coded in two and measured from the
    wing in the third. Move it into `nacelle64_optD_concept.py` (or a new module) taking the wing as input
    and pick one floor. The CFD end-plate bodies carried the 0.024 in (0.6 mm) edge, 0.016 in (0.4 mm)
    thinner than the printed part; the effect on the drag comparison is not expected to matter but is not
    measured. Done when the three tools import one module and the baseline volumes reproduce.
- [x] **WBS-BURNDOWN-01 — Count closures by identity, not by count.**
    **CLOSED 2026-12-14 (Theme N sweep, group A):** the TOTAL row's closed+ now counts items, by bold ID or else text, that were open in the baseline and are checked now (`tools/wbs_burndown.py`, RULE bumped so old baselines are refused); tests cover an archived section, a new file and a moved item.
    `wbs_burndown.py` reports `closed+` as the difference in checked-box counts, so archiving finished
    sections lowers it and a file added since the baseline counts all its checked boxes as closures.
    Record each box's item ID (or text) in the snapshot and count IDs newly checked. Done when a test
    covers an archived section and a newly added file.
