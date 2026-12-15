# MASS-01 retroactive review: Theme N mass growth (2026-12-14)

**Requirement:** root `WBS.md` §0.15 MASS-01 (owner 2026-12-14; "nothing is exempt"):

1. Every mass-adding change carries a written justification: the mass added, the need it meets,
   and why no lighter option meets it.
2. Where options meet the need, the lighter one is preferred.
3. Every change that moves AUW reports `tools/auw_ledger.py` before and after.

**Scope:** every Theme N change that added mass. Today's changes come first, then the earlier
Theme N growth listed in MASS-02. Growth outside Theme N (Bay A, hull shells, GAP rows) is listed
for its owning theme, not redesigned here.

**Method:**

- Masses are ledger row diffs between commits (`current-specification/auw_ledger.json` history) or
  mesh volume × DuraForm PA CF density (`tools/sls_materials.py`) on the published STLs.
- Main's history is squash-merged, so the pod's earlier growth cannot be split by feature without
  per-feature renders; that attribution is left open below.
- All AUW figures are the `hover_twin_2200` configuration unless stated.

## 0. Status after the S6 close (draft update, 2026-12-14)

Each line cites the record it rests on. The two inferences in the first draft of this update
were checked against the ledger history and the published meshes on 2026-12-14 and are now
stated as verified findings (below and in §2).

| Review item | Status | Evidence |
| --- | --- | --- |
| Keeper wire brass → nylon (§1) | **Resolved in design**; bench pull-out still open | Ledger KEEPER-WIRE-NAC64 0.2 g per side at 4cfc2a5; `airframe/wings-nacelles/nacelle-64/WBS.md` NAC-64-TRUN-AXIAL sub-note "MASS-01 (2026-12-14)" |
| Need for the retaining ring (NAC-64-TRUN-AXIAL) | **Resolved** (the need is met by R-E) | `airframe/wings-nacelles/nacelle-64/WBS.md` NAC-64-TRUN-AXIAL, `[x]` DONE 2026-12-14 |
| Tandem thrust factor (MASS-02 "Related") | **Resolved in the ledger** (0.9 ASSUMED applied); thrust-stand test still open | Commit 1b41117 (PR #326); `tools/auw_ledger.py` prints "tandem 0.9 (ASSUMED) = 8532 gf (18.81 lbf)"; NAC-64-TANDEM-FACTOR still `[ ]` |
| Ring and extension shortening, about −0.0044 lbm (−2 g) | Open: waits on the printed-thread coupon (bench) | NAC-64-TRUN-AXIAL "OPEN (bench): printed thread coupon" |
| Wear plate N1 → N2, about −0.046 lbm (−21 g) | Open: owner re-decision; N2 needs its own wear test | NAC-64-NOZ-WEARPLATE `[x]` built as N1; NAC-64-NOZ-WEARTEST `[ ]` not run |
| ESC cover screws, up to −0.040 lbm (−18 g) | Open: needs the ESC-bay thermal number | ESC70 thermal bench still group C in `docs/THEME_N_OPEN_ITEMS_SWEEP_2026-12-14.md` |
| Tilt pinion to anodized aluminum, about −0.021 lbm (−9.7 g) | Open: owner call; wear against PA-CF UNVERIFIED | No WBS item opened yet; opening one waits on the owner call |
| Pod +0.251 lbm (+114 g) attribution by feature | Open | Needs per-feature renders; not started |
| Junction CFD for the regrown fairing (NAC-64-FAIR-CFD) | Open | `airframe/wings-nacelles/nacelle-64/WBS.md` NAC-64-FAIR-CFD `[ ]` |

**Record discrepancy, verified and corrected:** root `WBS.md` §0.15 MASS-02 gave the heaviest
configuration on 2026-12-14 as "15.34 lbm (6,952.7 g)". Sources:

- `current-specification/auw_ledger.json`, `configs.heaviest_4000_payload.mass_g`: 6,952.7 g at
  9d79a2f~1, then 6,957.54 g at 9d79a2f (the I-C trunnion commit, 16:13 UTC) and unchanged at
  038ae1d, f41ef48 and c08b463.
- c08b463 (16:54 UTC) wrote the WBS line, 41 minutes after the ledger had moved to 6,957.5 g.
- 6,952.7 g is 15.328 lbm and 6,957.5 g is 15.339 lbm, so only 6,957.5 g matches the "15.34 lbm"
  in the same line; `docs/flight_envelope.md` also gives 15.34 lbm (6,958 g).

The gram figure was the pre-I-C value carried into the WBS line. The WBS line now gives
15.34 lbm (6,957.5 g) at the S6 close and 15.33 lbm (6,954.6 g) after the keeper-wire cut
(`tools/auw_ledger.py` at this commit), 2.33 lbm over WEIGHT-13LB.

## 1. Lighter design built in this review

| Change | Before | After | Saving |
| --- | --- | --- | --- |
| Keeper wire, KEEPER-WIRE-NAC64 | brass rod 1/16 in, 0.0037 lbm (1.7 g) per side | nylon (PA6) monofilament 0.065 in, 0.0005 lbm (0.25 g) per side, ESTIMATE | **−0.0064 lbm (−2.9 g) per aircraft** |

- **Need:** carry the spanwise crash load. At 13.5 g × 1.001 kg that is 29.8 lbf (132.5 N), over
  the 3.6 in (91 mm) arc with 0.028 in (0.7 mm) engagement each side: about 300 psi (2 MPa)
  bearing.
- **Why nylon meets it:**
  - PA6 carries a few MPa in bearing without measurable creep at ambient.
  - It fits the 0.071 in (1.8 mm) groove with 0.006 in (0.15 mm) to spare.
  - It is non-ferrous.
  - The ends are heat-formed into bulbs rather than bent.
- **Still open:** a pull-out bench check (UNVERIFIED).
- **Ledger:** AUW **14.878 → 14.872 lbm (6,748.7 → 6,745.8 g)** (heaviest_4000_payload
  15.339 → 15.332 lbm (6,957.5 → 6,954.6 g)); pivot residual unchanged at +0.002 in
  (+0.051 mm).

## 2. Today's changes (2026-12-14)

Ledger steps, `hover_twin_2200`, every commit of PR #326 (first-parent history of
`refs/pull/326/head`) that moved `current-specification/auw_ledger.json`. The PR as a whole took
AUW from 14.693 to 14.878 lbm (6,664.6 to 6,748.7 g), **+0.186 lbm (+84.2 g)**; the steps below
sum to that figure within rounding (+84.3 g).

| Step (PR #326) | Commit | ΔAUW | Rows |
| --- | --- | --- | --- |
| Pivot re-converged for 0.115 in flaps, parts re-baked | 01c5c54 | −0.0002 lbm (−0.1 g) | re-bake noise |
| Brief N1 bronze cam-slot wear plate, then review fixes | a4778c4, cd267c0 | +0.040 lbm (+18.2 g) | Verified per side at a4778c4 (`tools/nacelle_mass_cg_64.py` rows and `nacelle_printed_unit_g`): plate +10.24 g (MEASURED, published STL × C51000 8.86 g/cm3 [REF-MAT-018]); #0-80 screws and dowels +0.4 g (ESTIMATE); ring relief, PRINT-NOZ64-RING 8.29 → 6.71 g, −1.58 g; pod re-bake 330.06 → 329.86 g, −0.20 g. Net +8.86 g, against the ledger's +8.98 g (the other parts' re-bake). The gap to §3's +21.2 g is the ring relief (−3.2 g aircraft) and the pod re-bake (−0.4 g). |
| Theme N hardware now named in the guide and BOM | 3d583c2 | +0.116 lbm (+52.4 g) | see §3 (these parts existed but were not counted) |
| Nozzle retention ears (NAC-64-NOZ-RET-F1) | 97a8299 (merged at f05e94a) | +0.0064 lbm (+2.9 g) | per side: 2 × #2-56 screws 0.3 g each, 2 inserts 0.2 g each, ears 0.43 g |
| Tilt hard stops (NAC-64-TILT-STOPS) | ee1e717 (merged at 5dc52c3) | +0.0011 lbm (+0.5 g) | brass sleeve 0.2 g per side, flange slot change |
| **SPAR-20-9: rotating-spar BOM rows and spar-keyed Hall hub retired (a cut)** | 806ef64 | **−0.014 lbm (−6.3 g)** | PRINT-HALL-HUB −3.17 g per side (the only ledger row that moved) |
| Trunnion I-A + R-E, then I-C (NAC-64-TRUN-*) | 094f227 (merged at bc19447), 9d79a2f | +0.037 lbm (+16.7 g) | per side, measured on the meshes before (ee1e717) and now: pod +2.34 g, trunnion +2.88 g, retaining ring +1.93 g, keeper wire +1.70 g, fairing +0.33 g, flange screws and inserts −0.81 g (the mesh sum is +16.8 g; the ledger steps are +11.9 g and +4.8 g) |

The earlier draft listed only four of these steps (+72.6 g). The wear-plate step and the
SPAR-20-9 cut are added here so that rule 3 (before and after values) covers the whole PR.

### 2a. Wing-tip fairing (+42.0 g since 2026-11-07)

| Part of it | Mass | Need | Why no lighter option |
| --- | --- | --- | --- |
| Today: I-C regrowth (outer half-thickness 30.0 → 31.8 mm) | +0.0007 lbm (+0.33 g) per side, +0.66 g aircraft | The fairing's round nose is the collar. The Ø57.6 rim and flange need a bore of r ≥ 29.8 mm and the 2.0 mm minimum wall. | The owner chose I-C over I-A specifically to grow the fairing less (I-A needed r 32.75). The shell stays at the 1.5 mm foam-backed floor. |
| Earlier (2026-11-11): the fairing itself, about 20.7 g per side | +41.3 g aircraft | OD-17 option D: the owner's decision, with CFD showing 14 % less drag than the 1.50 in glove | The alternatives were the glove and other OD-17 options. The chosen shell is already hollow and foam-filled at the minimum skin. Re-run the junction CFD (NAC-64-FAIR-CFD) before any further change. |

### 2b. Trunnion retainer and keeper (PRINT-NAC64-TRUN-RETAINER, KEEPER-WIRE-NAC64, collar band, ribs)

| Item | Mass per side | Need | Why no lighter option |
| --- | --- | --- | --- |
| Retaining ring | +0.0043 lbm (1.93 g) | Holds the 6804 outer races at the open end of the seat. Nothing did (NAC-64-TRUN-AXIAL). | The owner chose R-E, which carries this ring. R-B (a spiral ring in a groove) was estimated about 3 g per side lighter in the brief, but needed the same Ø40 extension and adds ferrous material near the encoder. **Candidate cut:** ring 4.5 → 3.2 mm and extension 5.0 → 3.7 mm (two full threads), about −1.0 g per side, once the printed-thread coupon shows two threads hold. |
| Thread extension (in the trunnion) | about +1.6 g (of the trunnion's +2.88 g) | Carries the ring's internal thread | As above |
| Keeper wire | now 0.25 g (was 1.7 g) | Holds the nacelle on the spar both ways, removably | **Cut built** (§1) |
| Collar keeper band (pod) | about +2.0 g | Carries the wire groove at r 28.8, so nothing on the nacelle exceeds the fairing ribs' r 29.0 when it slides off | Its 2.35 mm walls either side of the groove could drop to the 2.0 mm minimum, saving about 0.2 g per side. Below the measurement noise of a re-bake, so not built. |
| Fairing ribs | inside the fairing's +0.33 g | Hold the wire in the fairing | 2.0 mm minimum wall each |

### 2c. Flange and collar growth to Ø57.6, and the #2-56 hardware

| Item | Mass per side | Need | Why no lighter option |
| --- | --- | --- | --- |
| Trunnion flange 54 → 57.6, register band Ø42.3 | about +1.3 g | The trunnion could not be installed (gear behind a smaller register), and its #4-40 screws could not be fitted (holes roofed by the magnet carrier) | I-B (bond only) saved about 4 g per side but makes the trunnion and bearings permanent. I-C is the lightest option with removable screws: it is smaller than I-A by 1.9 mm in OD. |
| Collar rim 54 → 57.6 (last 6 mm, outside the pinion relief) | inside the pod's +2.34 g | 2.0 mm wall outside each #2-56 insert | Minimum wall |
| #2-56 × 1/4 in brass SHCS and inserts, in place of #4-40 | **−0.81 g** | Brass is required inside the encoder keep-out | Lighter than before |

### 2d. Nozzle ears and hard stops

| Item | Mass per side | Need | Why no lighter option |
| --- | --- | --- | --- |
| Pod ears + 2 × #2-56 button head + 2 inserts | +0.0032 lbm (+1.43 g) | Nothing held the nozzle (and the cartridge it locks) aft under F1 | The housing inserts already existed. Nylon screws would save about 0.5 g per side but would hold a vibrating, gas-loaded part in creep. Not taken. |
| Hard-stop sleeve, brass | +0.0004 lbm (+0.2 g) | Keeps the hardened shaft off the printed slot ends | Omitting the sleeve saves 0.2 g but puts steel on PA-CF at a 145 N stall bound. Not taken. |

## 3. Earlier Theme N growth (MASS-02 record)

| Change | Mass (aircraft) | Need | Lighter option | Disposition |
| --- | --- | --- | --- | --- |
| Pod 275.6 → 332.6 g each | +114 g | ESC bays and their G1/H1 housings, cover doublers and bosses, F1 nozzle features, wire channels, the 0.100 in SAE skin | Per-feature attribution needs per-feature renders (main's history is squash-merged) | **Open:** attribute by feature; the WEIGHT-13LB pod foam core plan (−115 g) is the standing candidate |
| Flaps 0.115 in (owner 2026-12-13, NAC-64-NOZ-FLAP-T) | +10.4 g | Printed-flat stiffness at the F1 load (`docs/NOZZLE_64MM_LOAD_STUDY.md`) | Thinner flaps fail the stiffness case the owner set | Justified by the owner decision; no lighter option meets it |
| Bronze cam-slot wear plate (Brief N, N1) | +20.6 g plate (+1.0 g screws and dowels, BOM; net +18.0 g after the ring relief, §2) | 100,000-stroke cam-slot life (owner spec) | **N2 (tribo-grade SLS ring) was about 0 g.** The owner chose N1 for stiffness and creep confidence. | **Owner re-decision candidate under MASS-01**, about −21 g; N2 needs its own wear test |
| Tilt pinion, machined brass, 7.24 g each (was priced as a 0.95 g print) | +12.6 g | 14T m0.8 pinion against the printed 50T ring gear; non-ferrous near the encoder | Hard-anodized 7075 aluminum is non-ferrous and stronger than brass, at about 2.4 g each | **Candidate, about −9.7 g:** wear against the PA-CF ring gear is UNVERIFIED; owner call |
| ESC cover fastening: 44 × #2-56 screws (0.47 g each, ESTIMATE) + 44 inserts (0.2 g) | +29.5 g | 8 hinged ESC bay covers, 5–6 screws each | Nylon #2-56 screws (about 0.06 g) save about 18 g, but the bays run hot (ESC case temperature UNVERIFIED). Fewer screws per cover is the other path. | **Candidate, up to about −18 g:** needs the ESC-bay thermal number; the 0.47 g screw mass is itself an M3-based estimate to weigh |
| Nozzle servo cover, printed | +8.5 g | Access to the CM07 servo | Already at the printed floor | Justified |
| Motor screws, 16 × M3 countersunk | +8.0 g | The QF2822 motor's own metric threads (the named SAE exception) | None | Justified (counted, not added) |

## 4. Growth outside Theme N (listed for the owning theme, not redesigned)

| Area | Growth since 2026-11-07 | Owner |
| --- | --- | --- |
| Bay A drawer, shelf and hatch flange | +42.8 g | Fuselage / avionics bay theme |
| Hull and mid-rear shells | +26.5 g | Fuselage theme |
| GAP (ESTIMATE) rows | +77.2 g | Ledger owner: each GAP row is a placeholder to replace with a measured part |

## 5. Summary

- **PR #326 in total:** +0.186 lbm (+84.2 g), including one cut (SPAR-20-9, −0.014 lbm
  (−6.3 g)).
- **Cut built and measured:** keeper wire, −0.0064 lbm (−2.9 g). AUW 14.878 → 14.872 lbm
  (6,748.7 → 6,745.8 g).
- **Candidates for the owner (MASS-02), largest first,** together about −0.112 lbm (−50.7 g):
  - wear plate N1 → N2, about −0.046 lbm (−21 g);
  - ESC cover screws to nylon or fewer screws, up to about −0.040 lbm (−18 g);
  - pinion to anodized aluminum, about −0.021 lbm (−9.7 g);
  - retaining ring and extension shortened, about −0.004 lbm (−2 g).
- **Open:** per-feature attribution of the pod's +0.251 lbm (+114 g).
