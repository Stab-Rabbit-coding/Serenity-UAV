# Theme N open-item sweep (2026-12-14)

Scope: every unchecked box in `airframe/wings-nacelles/WBS.md` (108 lines) and the Theme N section of
`docs/plans/2026-11-07-001-feat-rev-u-completion-execution-plan.md`. Line numbers are WBS lines at
commit time. Classification is from each item's own text; items marked **(verify)** were not
re-measured in this sweep.

Owner question: are there open Theme N items that are **not** waiting on physical components,
outside organisations or an owner decision? **Yes: groups A and B below.**

## A. Doable now, no parts, data or decision (work)

| Line | Item | What closes it |
| --- | --- | --- |
| 853 | Makefile rule for deleted `wing_nacelle_pylon_revo.scad` | remove the rule; `make -n` clean |
| 1492 | LG-CLR-TOOL-64 | port `landing_gear_ground_clearance.py` to the 64 mm roll-up (then re-run 1484's reserve budget) |
| 1535 | `serenity_assembly.py` places deleted parts | trunnion is now registered; remove stale rows, re-run tilt sweep |
| 1796 | Pod window structural allowance | section modulus with and without the ESC windows (verify the windows still exist under G1) |
| 2089 | SPAR-20-9 | mass/CG/T-W and BOM swap (GT2 belt items are superseded by the spur drive) |
| 2117 | EDF-DATA-01 | citation audit of EDF/ESC figures (documents only) |
| 2210 | NAC-64-PETAL-FUSE | size the frangible flap link against the load hierarchy |
| 2257 | NAC-64-SERVO-VW | make `nozzle_servo_linkage_64.py` use the virtual-work measure |
| 2277 | NAC-64-NOZ-TABBOSS | re-run flap x housing boolean on the F1 parts (may already be resolved) |
| 2508 | Two non-manifold edges in the pod (az 271-276) | trace and remove |
| 2522 | Forward-lug spring tab | strip width, rate, relaxation, recess |
| 2553 | F1 / F1-B walls vs the SLS material study | wall check per part |
| 2714 | `ring_width_fit` rigid-panel fix | tool fix + re-run margins |
| 2884 | Voxel/SDF wall-thickness analysis of the pod | run it |
| 2922 | NAC-64-SERVO-RAIL | add the CM07s to POWER_DISTRIBUTION §3.3; F_NOZ fuse size |
| 2926 | NAC-64-SERVO-PAIR | add the F_NOZ pair to the spar-bore census and wire checks |
| 2962 | SERVO-01.d | plan 2026-09-28-001 text: record CM07, F1-B bellcrank |
| 2977 | CENSUS-01 | triage the 22 clashes; fix the stbd tilt-worm copy offset |
| 3011 | NAC-64-ESC-COVER-RENDER | overlap/gap the touching solids in the cover SCAD |
| 3063 | NAC-64-SPECK | remove the cavity sliver |
| 3171 | NAC-64-ASM-04 remainder | add 6804 bearings, phase/nav leads, hull-at-tilt to the check |
| 3387 | NAC-64-EDF-2300KV (a)(b) | recompute vane swirl/torque and inlet hand checks at 2300 KV |
| 3824 | In-spar twist length and wing-side exit | draw the wing-side exit; measure the bore length in the model |
| 3847 | OD17-TOOLS-01 | one fairing module |
| 3855 | WBS-BURNDOWN-01 | count closures by ID; add test |

Analysis that needs only compute (CFD), no hardware:

| Line | Item |
| --- | --- |
| 3587 | SPAR-20-AERO: 2-D CFD on root and tip sections (Brief O, O-3, accepted) |
| 903 | Seal-flap 0.2 mm step: CFD (bench is the alternative) |
| 1776 | ESC bay velocity: CFD of the bay circuit (bench is the alternative) |
| 3463 | NAC-64-LIP-02 cruise spillage CFD (the bench half needs hardware) |
| 3486 | NAC-64-CANON-01.c nozzle canon check (geometry evaluation) |

## B. Probably already done or superseded: verify, then close by reference

| Line | Item | Why |
| --- | --- | --- |
| 615 | Re-render/re-bake both wings (S1b OML) | S6 records the wings watertight and re-baked (verify the tip envelope) |
| 829, 832, 834, 840 | 50 mm nozzle-servo plan U2/U3/U4/U7 (BMS-101DMG) | replaced by the 64 mm CM07 + F1-B drive; PUSHROD-BALL-M3 already quantity 0 |
| 837 | D-NZ-1 gateway variant | decided V2 by the owner (line 2973) |
| 898 | 50 mm shingle mass/CG | superseded by the 64 mm roll-up (`nacelle_mass_cg_64.py`) |
| 1782 | 50 A sustained not survivable | the 50 A board is superseded by OD-3 (70 A) |
| 2096 | NAC-MOULD-01 (50 mm flaps 40 -> 30 mm) | 64 mm F1 moved the hinge to the canonical root (verify items b and c) |
| 2315, 2326, 2336, 2416 | NAC-64-NOZ-ROOT / SERVO-F1B / S5 build / L1->F1-B swap | built in S5 (F1, FLAP_LENGTH 46.6, F1-B in the SCAD) |
| 2531, 2448 | Brief J / aft CM07 lug | Brief J re-issued under K1 (verify the owner's pick is recorded) |
| 2461 | NAC-64-SERVO-COVER | text says DONE 2026-12-05 |
| 2581 | PIVOT_Z_64 -> 109.73 | pivot since re-converged (107.25 mm, 2026-12-13) |
| 2759 | `esc70_design.json` mirrored keep-outs | its own text: superseded by G1 |
| 2944 | SERVO-01.a | re-render, bake, mass/CG done in S5/S6 |
| 3289-3442 | NAC-64-ESC-80A and sub-items .a .b .j .k .m .l .e | OD-3: 80 A builds not pursued; .m is marked SUPERSEDED |
| 3498 | NAC-64-TILT-01 | 6704 at 89 % of C0 led to the 6804 upsize (verify the margin is recorded) |

## C. Waiting on physical parts or bench tests

165 (CF plate coupon), 843 (servo-drive bench), 1923 (AK7455 bench), 2180 (measure a QF2822),
2203 (stator swirl survey), 2286 / 2296 (wear test), 2305 (fatigue coupons), 2454 (PA CF k or
bench), 2960 (SERVO-01.c bench), 3274 (ESC70 thermal bench), 3598 (SPAR-20-ALLOW: buy tube, coupon),
3623 (wire cycle test), 3631 (spar load-bank), 3643 (phase-lead load-bank), 3821 (strand fatigue),
3615 (wire mass: needs the wing-side run, A-3824, first).

## D. Waiting on outside organisations

2614, 2716, 2757 (Open-Secure-ESC issue #23 board layout and envelope); 3438 (NAC-64-ESC-80A.h:
Open-Secure-ESC follow-ups); 3491 (3D Systems powder-escape confirmation); 1894 (avionics `Pilot`
schematic: other subsystem, not Theme N).

## E. Waiting on an owner decision

1762 (FOD louvre width and drain), 2892 (OD-17 channel breach, Brief I), 3016 (bay-B shroud
implementation route), 3204 (fasteners held at M3), 2228 (servo hold: x 0.96 on the CFD load,
child session's load study section 9), 3793 (fallback channel: only if 3623 fails), 3638 / 3648
(design amps and fuse coordination follow the flight-control allocation and bench data), 3242
(service path features (a)-(c)), 3262 (OD-3 conditions), 2562 / 2579 (ESC fit under F1 follows
issue #23).

## Parent and tracking lines

2127, 2162, 2206, 2223, 2615, 2699, 2736, 2738, 2762, 2781, 2847, 3188, 3467 and 3804 are parent
items whose status follows their children above; 1484 follows 1492 plus the owner's margin.

## Status after working groups B and A (2026-12-14)

**Group B:** all closed by reference, except NAC-MOULD-01, narrowed to its part (b), the housing
ovalising.

**Group A, closed:**
- Makefile pylon rule
- `serenity_assembly.py` stale parts
- WBS-BURNDOWN-01
- SERVO-01.d
- NAC-64-SERVO-VW
- LG-CLR-TOOL-64
- `ring_width_fit`
- OD17-TOOLS-01
- SPAR-20-9
- NAC-64-EDF-2300KV
- pod window allowance
- EDF-DATA-01

**Group A, worked and still open, with the reason:**

| Line | Item | Done | Still open because |
| --- | --- | --- | --- |
| 2922 | NAC-64-SERVO-RAIL | table rows; all-stall 6.24 A; fuse 1 A (ESTIMATE) | fuse part choice; servo stall timeout on the bench |
| 2926 | NAC-64-SERVO-PAIR | bore census: fits the 5.7 mm centre void | wire choice and pod-side exit drawing |
| 2884 | voxel wall analysis | `tools/nacelle64_voxel_walls.py`; real thin walls found | pod fix (pod SCAD held by the child session), then service-bureau DFM |
| 3011 | NAC-64-ESC-COVER-RENDER | isolated to the shared offset skin grid | grid fix together with the pod |
| 2277 | NAC-64-NOZ-TABBOSS | re-measured 1,650-1,780 mm3 on F1 | iris SCAD fix (held by the child session) |
| 3587 | SPAR-20-AERO | XFOIL root and tip polars (interim step for O-3; Brief O named OpenFOAM) | owner: does XFOIL meet O-3, or is a 2-D RANS run owed (the tip is separated, past XFOIL's reach); then the 3-D build-up |
| 2977 | CENSUS-01 | tool reviewed | needs FreeCAD (not in this container's package sources) |

**Group A, handed to the child session, which holds the iris and pod files:**
- 2522 spring tab (sizing numbers sent);
- 2210 PETAL-FUSE;
- 2553 walls against the SLS study;
- 3171 ASM-04 remainder.

**Moved to an owner decision:**
- 3824, in-spar twist length and wing-side exit: the exit route is not drawn and needs choosing.

**New finding:** NAC-64-TANDEM-FACTOR (group C, a thrust-stand test). The ledger counted the second
fan of each tandem at full rated thrust. Owner direction 2026-12-14: the 0.9 factor is applied in
`tools/auw_ledger.py` (8,532 gf; hover_twin_2200 T/W 1.27); the thrust-stand or rotor-model test
remains open to replace the assumed 0.9.

**Group A analysis that needs only compute, status:**
- 3463 NAC-64-LIP-02: hover cases re-run at 23.24 N. The cruise spillage case needs a new
  external-flow domain; not built.
- 903 seal step, 1776 bay velocity and 3486 canon check: not started.
