# Airframe Documentation Reconciliation
Created: 2026-12-04

**License:** CC BY-SA 4.0 — see `LICENSES/CC-BY-SA 4.0` (SPDX-License-Identifier: CC-BY-SA-4.0)
**AI contribution:** Drafted with GitHub Copilot SDK in VS Code (model not surfaced by that session; requires verification). Executed and reviewed 2026-12-05 by Claude Sonnet 5.5 (Anthropic); review subagents Claude Haiku and Claude Sonnet.
**Origin:** Stab-Rabbit-coding/Serenity-UAV#318

## Objective

Bring active airframe documentation and directly affected project summaries into agreement with the adopted Rev U design and verified current work. Preserve the engineering history, keep unresolved work visible, and do not infer measurements or implementation status.

## Evidence Baseline

- Root `AGENTS.md` §7 specifies flight-article SLS DuraForm PA CF, with PA11 at impact points; `docs/MATSPEC_SLS_PA_CF.md` identifies DuraForm PA CF as 33% carbon-fibre-filled nylon 12. CF-PETG remains a prototype material.
- The Rev U hull has two primary SLS prints: one-piece head+cargo and one-piece middle+rear. Use “two-part hull” for the prints and distinguish them from the four named fuselage regions.
- `docs/plans/2026-11-15-002-feat-ramp-intake-edf-cooling-plan.md` and `airframe/fuselage-mid/WBS.md` §1.1.1.4.0 record the adopted cooling redesign: the tail EDF flies in the first build, draws air through the fuselage, and the cargo bay is a sealed duct with fused doors and a belly service hatch. Cargo uses an external sling and floor winch.
- The aircraft datum is frame R2. The current root `AGENTS.md` and `airframe/AGENTS.md` govern the datum and fabrication rules.
- The current `airframe/README.md` still presents older four-shell, CF-PETG, clamshell-door, nacelle-iris, and frame-R1 descriptions. `airframe/WBS.md` and its generated TODO retain open door-fit and hinge-rod tasks. Some related entries in `airframe/fuselage-mid/WBS.md` already identify the door work as superseded.
- Other active summaries and references also contain stale airframe descriptions, including root `README.md`/`WBS.md`, `current-specification/README.md`, `docs/OPERATORS_MANUAL.md`, `docs/WBS_FEDERATION.md`, and cargo/build-guide documents.

## Scope

- Audit every Markdown document under `airframe/`, plus project-level documents that describe or summarize the affected airframe design: root `README.md`, `WBS.md`, and generated `TODO.md`; `current-specification/README.md`; relevant `docs/` cargo and operations documents; `graphical-build-guide/`; and `docs/WBS_FEDERATION.md`.
- Update active descriptions, status summaries, cross-references, and WBS dispositions. Reconcile current hull construction, material terminology, aircraft datum, cargo configuration, propulsion/nozzle descriptions, and open-versus-superseded work.
- Classify cargo-door documents by current relevance. Archive documents whose complete subject is the retired actuated clamshell system, following `docs/AGENTS.md`; preserve and clearly label useful historical trade records.
- Keep BOM quantities, masses, dimensions, and other structured values unchanged unless the authoritative records explicitly settle a correction. Record unresolved source conflicts as open work rather than guessing.
- **RCS jet count (added 2026-12-05, owner direction: the BOM reflects the design and never drives it).** The owner's 2026-11-18 decision (option B, `tools/rcs_jets.py`) is three RCS jets. Text that said four now says three in the BOM `SERVO-RCS-VALVE` note (Qty unchanged at 0), plan 002, the root and flight-phases WBS, and the GW-RCS section of the door-gateway spec.

## Dispositions Recorded at Close-Out (2026-12-05)

| Document | Disposition | Reason |
|---|---|---|
| `docs/CARGO_DOOR_LATCH_SPEC.md` | Label historical, not archived | Whole subject retired, but the retired door generators, the door SCAD, and BOM Qty 0 rows still cite its path; archiving would break links in files this plan may not edit |
| `docs/CARGO_DOOR_INTEGRATED_HINGE_TRADE.md` | Label historical | Dated trade record |
| `docs/CARGO_DOOR_GATEWAY_SPEC.md` | Partly historical; §9 GW-RCS current | Contains live RCS content |
| `docs/CARGO_SECTION_LAYOUT.md` | Note added | Mixed; current layout is gated by `tools/cargo_duct_layout_fit.py` |
| `docs/WBS_FEDERATION.md` | Audited, no change | Inventory lists WBS/TODO pairs only; no stale airframe, door, or RCS claim found |

Nothing met the "complete subject retired and not cited by files outside scope" test, so ARCHIVE_INDEX is unchanged.

Checks named in the acceptance criteria: documentation wording = `tools/precommit_doc_wording.py` (staged `.md` only); generated-document checks = `tools/gen_todo_from_wbs.py --check`, `tools/precommit_index.py --check`, `tools/sync_operators_manual.py --check`.

## Boundaries

- Do not change CAD, SCAD, STL, BOM geometry, or the physical design.
- Do not rewrite dated historical analyses as though the old design never existed. Mark historical context clearly and retain links to the governing decision.
- Do not mark unfinished build, fit, seal, thermal, or qualification gates complete. Close a door or hinge task only when the adopted design has made that task inapplicable; keep the belly-hatch sealing task and remaining cooling-redesign work open.
- Use the project’s exact material name, “SLS DuraForm PA CF (33% carbon-fibre-filled PA12),” where supported. Do not replace it with an unverified material shorthand.
- Where a required figure is not verified, use the repository’s `UNVERIFIED — <basis>, see <WBS id>` convention and retain or open the corresponding WBS item.

## Execution Plan

1. **Establish current facts.** Check the adopted cooling plan, material specification, current WBS records, Rev U BOM/ledger, and the live hull-generation and assembly sources. For each material claim, distinguish adopted design, generated geometry, built hardware, and unverified status.
2. **Audit and classify documents.** Search the scoped Markdown inventory for conflicting current claims. Classify each match as active, generated, or historical so that old design records remain discoverable without being mistaken for the current configuration.
3. **Reconcile source documents and work tracking.** Refresh the airframe README and affected descriptive/status documents. In owning WBS files, close only tasks explicitly superseded by the cooling redesign, explain why, preserve still-valid work, and correct the federation inventory. Regenerate every TODO from its WBS; do not edit TODO files manually.
4. **Reconcile dependent summaries and retired records.** Update affected root, current-specification, operator/build-guide, and cargo documentation. Archive only wholly superseded cargo-door specifications, update their incoming links and archive records, and regenerate derived indexes and the operators manual through their repository tools.
5. **Verify the reconciliation.** Re-scan scoped documents for stale active claims, inspect matches that are historical, check links and citations, verify generated TODOs and indexes, and run documentation-specific checks. Preserve all pre-existing staged work and keep any unresolved data conflicts explicit.

## Acceptance Criteria

- No active current-state document describes the flight hull as four CF-PETG shell prints, presents frame R1 as current, or treats the retired clamshell doors/hinges as active equipment.
- Current documents consistently identify the two SLS hull prints, DuraForm PA CF material, frame R2, and the adopted cargo cooling configuration, while distinguishing design intent from completed hardware.
- Superseded door/hinge tasks are no longer reported as open work; valid hatch, cooling, fit, and qualification tasks remain open in their owning WBS files and generated TODOs.
- Historical documents remain traceable and are not presented as current specifications. Archived documents have working links and archive records.
- Every unverified engineering value or unresolved source conflict remains explicitly identified and has a WBS home.
- `python3 tools/gen_todo_from_wbs.py --check`, documentation wording checks, generated-document checks, and `git diff --check` pass for the resulting changes.
