# Wing-section 2-D RANS sweep, 2026-12-15 (Brief O O-3, WBS SPAR-20-AERO)

**Status: UNVERIFIED.** This is a single mesh with no grid-convergence check,
and it has not been compared with published S1223 data. Steady RANS cannot
resolve unsteady separated flow; those rows are marked *unsteady* below.
Owner: SPAR-20-AERO.

## Setup

- **Tools:** `tools/wing_section_rans/run.sh` (mkcase.py, simpleFoam,
  post.py), OpenFOAM v1912.
- **Model:** kOmegaSSTLM (transition-aware). Inflow Tu 0.2 % and νt/ν 5 are
  ASSUMED.
- **Speed and Reynolds number:** about 40 kt (20.6 m/s). Root Re 182,000
  (chord 5.08 in (0.129 m)); tip Re 131,000 (chord 3.66 in (0.093 m)). The
  plain S1223 runs at Re 200,000, 44 kt.
- **Sections:** from `wing_airfoil_integrity.scaled_pts`. The root is the
  S1223 thickness-scaled ×1.46; the tip is ×2.20.
- **Iterations:** 3,000. Results are averaged over iterations 2,100–3,000 (10
  writes); sd is the standard deviation of Cl over those writes.
- **Mesh:** the boundary-layer stack scales with chord (tip ×0.72). Wall y+
  is at most 1.29 across all cases.
- **Per-case data:** `docs/cfd/wing_section_rans_2026-12-15/*.json`.

## Results

| Section | α (°) | Cl | Cl sd | Cd | Cm c/4 | Note |
| --- | --- | --- | --- | --- | --- | --- |
| root | 0 | 1.012 | 0.002 | 0.0309 | −0.234 | |
| root | 4 | 1.412 | 0.003 | 0.0407 | −0.232 | |
| root | 8 | 1.644 | 0.019 | 0.0613 | −0.212 | highest Cl run |
| root | 12 | 1.337 | 0.070 | 0.2486 | −0.280 | stalled, unsteady |
| root | 16 | 1.547 | 0.091 | 0.3518 | −0.318 | stalled, unsteady |
| tip | 0 | 0.354 | 0.012 | 0.0736 | −0.033 | separated |
| tip | 4 | 0.234 | 0.037 | 0.1635 | −0.140 | separated |
| tip | 8 | 0.860 | 0.089 | 0.2565 | −0.265 | separated, unsteady |
| tip | 12 | 1.259 | 0.287 | 0.3671 | −0.327 | separated, unsteady |
| tip | 16 | 1.425 | 0.253 | 0.4760 | −0.358 | separated, unsteady |
| s1223 | 4 | 1.482 | 0.001 | 0.0341 | −0.253 | reference section |
| s1223 | 8 | 1.805 | 0.003 | 0.0482 | −0.238 | reference section |

## Findings

1. **Root CL_max ≈ 1.64 or more, between 8° and 12°.** The 10° point was not
   run. This replaces the invalid CL_max flagged in `docs/flight_envelope.md`
   §1, pending the grid study and the 10° point.
2. **The tip section is separated at every angle run.** Its Cd is 0.07 to 0.48
   and its Cl is non-monotonic. The ×2.20 thickness scale at Re 131,000 does
   not hold attached flow in this model. If the full-scale wing confirms this,
   it is a design issue (tip thickness or section choice). Raise it in Brief O
   before any spar or tip change.
3. **Wing incidence (brainstorm 2026-12-14).** These results do not change
   the verdict: the root reaches its CL_max at about 8° to 10°, and the tip
   section separates at every angle, so added incidence buys no usable lift.

## Open items

- Three-mesh grid-convergence (GCI) check.
- Root at 10°, and root at the stall Reynolds number (about 478,000).
- Compare the S1223 rows with verified published wind-tunnel data.
- Unsteady (URANS) run for the separated tip.
