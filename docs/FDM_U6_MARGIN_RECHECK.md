# FDM-U6 margin re-check, first pass (SLS PA CF → FDM PA12-CF)

**Revision:** Rev U, 2026-12-19. **Status:** first pass. The build-axis values are ASSUMED, so
this re-check is not final until the FDM-U1-COUPON tests run.
**Author:** Steve Griffing, PE(CSE), CISSP-ISSEP, CPP (owner). Analysis by Claude (Anthropic,
Claude Opus 5.5) under the author's direction.
**Work item:** root `WBS.md` §0.16 FDM-U6; plan `docs/plans/2026-12-19-001-feat-fdm-reversion-plan.md`.
License: CC BY-SA 4.0 (SPDX-License-Identifier: CC-BY-SA-4.0)

## Method

Every tool that sizes against `tools/sls_materials.py` was run twice:

- once as committed, on DuraForm PA CF [REF-MAT-015] with its proxy Z factors of 0.44 for strength
  and 0.35 for modulus;
- once through `tools/fdm_whatif.py`, which swaps in the SUNLU PA12-CF data sheet values
  [REF-MAT-019] from `tools/fdm_materials.py` and the ASSUMED 0.5 Z knockdown. The SUNLU data sheet
  gives no tensile modulus, so the flexural modulus stands in for it.

The swap does not change the tools' printed labels, so the FDM runs still print "REF-MAT-015" and
"0.44 / 0.35" in their headers. The values in this table are the FDM ones.

Orientation-agnostic (Z) design values:

| Value | SLS PA CF (Z) | FDM PA12-CF (Z, ASSUMED) |
| --- | --- | --- |
| Flexural strength | 8.93 ksi (61.6 MPa) | 11.6 ksi (80.0 MPa) |
| Tensile = compressive (ASSUMED) | 5.36 ksi (37.0 MPa) | 6.24 ksi (43.0 MPa) |
| Flexural modulus | 355 ksi (2,450 MPa) | 421 ksi (2,900 MPa) |
| Density (solid) | 0.0401 lbm/in³ (1.11 g/cm³) | 0.0390 lbm/in³ (1.08 g/cm³) |

Every FDM design value is at or above the SLS value it replaces, so no margin falls. That result
rests on the ASSUMED 0.5 Z factor. If the coupons come in below 0.44 for strength or 0.42 for
modulus, the first column governs again.

## Results

| Tool | Check | SLS | FDM | Result |
| --- | --- | --- | --- | --- |
| `gen_head_cell_rail.py` | lowest of 10 rail/stop margins (ridge shear-out, aft) | 1.50 | 1.74 | PASS, both |
| `gen_head_cell_rail.py` | catch leaf at release, stress ratio | ×5.03 | ×5.52 | PASS; release force 0.31 → 0.36 lbf |
| `lg_bellcrank_fbd.py` | option C0 (printed clevis, M3 pin): worst margin | 0.02 | 0.02 | FAILS, both (recorded build blocker, `docs/LG_BELLCRANK_LOAD_PATH_STUDY.md`). The material is not what limits it: the hip pin is metal |
| `lg_bellcrank_fbd.py` | options A / B, worst margin | 1.07 / 1.02 | 1.07 / 1.02 | PASS; B spreader disc shrinks 0.75 → 0.67 in (19 → 17 mm) |
| `sls_min_wall.py` | foam-backed skin, load-bearing minimum | 0.059 in (1.50 mm) | 0.059 in (1.50 mm) | **0.060 in skin rule PASSES** |
| `sls_min_wall.py` | free-standing wall (no foam), load-bearing minimum | 0.110 in (2.79 mm) | 0.104 in (2.64 mm) | 0.060 in FAILS without foam |
| `sls_min_wall.py` | free-standing, non-load-bearing, 2 to 4 in span | 0.072–0.114 in | 0.068–0.108 in | 0.060 in FAILS above about a 1.5 in span without foam |
| `sls_min_wall.py` | face-wrinkling limit, foam-backed skin | 762 psi (5.3 MPa) | 762 psi (5.3 MPa) | set by the foam, not the skin |

The density-only users of `sls_materials.rho_g_mm3()` are `auw_ledger.py`,
`check_bom_mesh_sync.py`, `nacelle_mass_cg.py`, `rear_cone_layout_fit.py`, the three nacelle-64
fairing and glove tools, and `theme_n_od_briefs.py`, which uses a hard-coded 1.11. They are
re-based in FDM-U5, not here. ESTIMATE: at equal volume, the printed subtotal of 1,978 g
(4.36 lbm, ledger hover config) drops about 2.7 %, which is about 53 g (1.9 oz), before the FDM-U2
re-shelling.

## What this means for the skin rule

The owner's skin, 0.060 in PA12-CF backed by 0.5 in of 2 lbm/ft³ foam, meets the
handling-load wall rule only because of the foam. Any skin left without foam keeps the
free-standing minimum: 0.104 in (2.64 mm) where it carries load, and about 0.068 to 0.108 in where
it spans 2 to 4 in. FDM-U2 should list those walls by name, as the plan already requires.

## Open

- FDM-U1-COUPON: X/Y/Z coupons replace the ASSUMED 0.5 Z factor. Re-run this table after them.
- Fatigue: no cited fatigue allowable for the head-cell catch leaf. Bench-cycle it, as before.
- Bearing and compressive strength stay ASSUMED equal to tensile. Neither data sheet publishes
  them.
