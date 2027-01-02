# Serenity UAV — Documentation, Standards & Regulatory TODO (Open Work Only)

**Author:** Steve Griffing, PE(CSE), CISSP-ISSEP, CPP  
**License:** CC BY-SA 4.0 — creativecommons.org/licenses/by-sa/4.0 (SPDX-License-Identifier: CC-BY-SA-4.0)

> **This file lists only currently-open (unchecked) top-level tasks for
> this subsystem — one line each, <=70 chars, no prose.** Full detail
> (notes, rationale, nested sub-steps, done items) lives in
> [`WBS.md`](WBS.md), the full historical record for project-progression
> tracking. Close an item in `WBS.md` first, then delete its line here.

*"A special hell. — Shepherd Book"*

---

## §0.5 — Citation Completeness Audit (All Source Files)
→ full detail: `WBS.md` §0.5

- [ ] REF-ASTM-004 (ASTM G133) and REF-ASTM-005 (ASTM G99) (added…
- [ ] REF-STD-PIN-001 (ISO 8752:2009) and REF-STD-GEAR-002 Table 14-2…
- [ ] `build_guide_18_first_flight.svg`'s Part 107/VLOS warning callouts…

## §0.8 — Tilt-Spar Material Allowables + Hall Encoder Verification
→ full detail: `WBS.md` §0.8

- [ ] Verify `REF-STD-GEAR-001` (ISO 53:1998) to clause level
- [ ] Verify spar material allowables vs MMPDS-2023 / AMS
- [ ] Add the 4130 corrosion-finish spec
- [ ] Verify the AK7455 off-axis geometry on the bench

## §0.9 — Licensing Updates
→ full detail: `WBS.md` §0.9

- [ ] Submit OSHW self-certification (root `TODO.md` §5.4)

#### 4. WBS and TODO files
→ full detail: `WBS.md` 4. WBS and TODO files

- [ ] Renumber `airframe/wings-nacelles/WBS.md` §1.1.4/§1.1.5 →…
- [ ] Wire `tools/gen_todo_from_wbs.py --check` into the pre-commit hook /…

#### 6. Superseded documents archived (2026-09-15)
→ full detail: `WBS.md` 6. Superseded documents archived (2026-09-15)

- [ ] Rewrite `docs/AVIONICS_PB2_REDESIGN.md` as a Rev T architecture…

### §0.10.3 Operator's Manual
→ full detail: `WBS.md` §0.10.3

- [ ] Owner (PE) review of v0.1 — limits, WARNINGs, emergency procedures
- [ ] Add per-item fan-art citations (QMx sheets 11/12, Firefly plate) to…
- [ ] Fill flight-test values from Phase 5/9 data (OM-5)
- [ ] Reconcile with first-flight gates D1–D5 and blockers (OM-6)
- [ ] Render to PDF (no pandoc/weasyprint on this system)
- [ ] Add to `REFERENCES.md` "Used in" and `PROJECT_INDEX.md`
- [ ] Catalogue the extra Part 107 sections the manual needs (certificate…

## §1.5 — Documentation
→ full detail: `WBS.md` §1.5

- [ ] Update PHASED_BUILD_GUIDE.md from Rev M 18-inch to Rev S 24-inch…
- [ ] Sync `bom_revO.json` ↔ `bom_revO.csv` — verify all XCVR-49MHZ-1 BOM…
- [ ] Rewrite build-guide Phase 2/3 steps for the Rev T mechanism (added…
- [ ] CARGO-HOOK — Gravity scissor hook (owner 2026-12-27
- [ ] CARGO-HOOK-STOW — Belly pocket for the empty hook (owner 2026-12-27

## §1.8 — Dimensioned Drawing Package (issue #334, owner 2026-12-19)
→ full detail: `WBS.md` §1.8

- [ ] DRW-GA-2 — add station dimensions to SUAV-GA-001 (wing and nacelle…
- [ ] DRW-PART-2 — add mating-feature dimensions (splice-joint detail on…
- [ ] DRW-PCB — one fabrication drawing per PCB (Bus-Gateway, Commo…
- [ ] DRW-STD — catalog the drawing standards used (ASME Y14.3 views…
- [ ] REF-NOISE-001-READ — read SAE 620532 (Tyler and Sofrin) and record…
- [ ] DRW-DUP — dorsal antenna fin STL has no frame-R2 header and sits at…

## §5.1 — FCC (external radio systems)
→ full detail: `WBS.md` §5.1

- [ ] XCVR-49MHZ-1/2 FCC Part 15 §15.235 compliance

## §5.2 — FAA (airworthiness and operations) &#9733;
→ full detail: `WBS.md` §5.2

- [ ] Aircraft registration — register under 14 CFR Part 48 (sUAS, AUW <55…
- [ ] Remote Pilot Certificate — verify FAA Part 107 Remote Pilot…
- [ ] Navigation lights compliance — verify 6-position WS2812C nav light…
- [ ] sUAS data plate — attach to airframe: operator name, contact info…
- [ ] Pre-flight area check — LAANC authorization for any Class B/C/D/E…
- [ ] Airspace waiver (if applicable) — if operating above 400ft AGL or in…

## §5.3 — Industry Standards Compliance
→ full detail: `WBS.md` §5.3

- [ ] Structural validation — wing spar, keel, pivot rod, and tilt servo…
- [ ] IEEE/ISA/AUVSI best practices — validate all design decisions…
- [ ] Tamper-evident logging — verify CPLD write-blocker (ATF16V8BQL) on…

## §6.1 — Branch Reconciliation / Pre-Flight Compliance &#9733;
→ full detail: `WBS.md` §6.1

- [ ] Delete stale feature branches on GitHub after confirming this…

## §6.5 — Rev U Checkpoint
→ full detail: `WBS.md` §6.5

- [ ] PHASE-RENUMBER-RESIDUAL — Comment-only label fixes left because they…
- [ ] REVU-RELABEL — At the Rev U close, stamp every active component's…

---
