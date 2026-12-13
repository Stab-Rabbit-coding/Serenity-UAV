# All fasteners are SAE (inch)

**Status:** accepted (owner, 2026-12-07; fit rule amended 2026-12-12)
**License:** CC BY-SA 4.0 — see LICENSES/CC-BY-SA-4.0 (SPDX-License-Identifier: CC-BY-SA-4.0)
**AI note:** Drafted by Claude (Sonnet 5.5, Anthropic), 2026-12-13, from the commit trail of
PR #321. The commits record what the owner decided and when; the owner supplied the reason (Why) on 2026-12-13.

Fasteners were metric (M2 DIN 7991 countersinks, M2/M3 inserts and screws) until the owner
directed on 2026-12-07 that all fasteners shall be SAE (inch) sizes, never metric (root
`AGENTS.md` §5). Hole, insert and head sizes now come from one table,
`airframe/openscad/fasteners_sae.scad` (Python mirror: `tools/fasteners_sae.py`). Bought parts
whose own threads are metric and that have no SAE-threaded equivalent stay as **named
exceptions** listed in that file's header (today: the QF2822-2300KV motor's 4 × M3 mount
threads).

**Why:** The owner prefers base-12 divisions (feet, inches, twelfths) to base-10 ones. The
airframe was already imperial-primary, so moving the fasteners to SAE brings the remaining
hardware into the same system; the owner wants everything standardized on one system.
(Owner's statement to the drafting agent, 2026-12-13.)

**Considered options:**

- *Keep metric* (the state before 2026-12-07). Rejected by the owner's directive.
- *Convert to the nearest SAE size* (owner, 2026-12-11: M1.6→#0-80, M2→#2-56, M2.5→#3-48,
  M3→#4-40, M4→#8-32, M5→#10-32, M6→1/4-20). Superseded the next day.
- *Choose the best-fitting SAE size per joint* (owner, 2026-12-12; current). Example: nacelle
  ESC covers use #2-56 because #4-40 grew the boss to 7.54 mm and thinned the servo-pocket ESC
  web to 2.55 mm, under the 2.6 mm floor.

**Consequences:**

- The nacelle and fuselage parts were re-rendered and re-baked with the SAE bores; the BOM
  carries SAE hardware (ESC disconnect studs #6-32, cover screws #2-56) and its printed-part
  masses were re-synced to the new meshes.
- Hole and insert values other than the #1-72 tap drill (No. 53, 0.0595 in, American Fastener
  chart) are marked ASSUMED in the table and need verification against the chosen screw, insert
  and drill before print. Insert bores vary by maker.
- A bought part with metric threads is swapped for an SAE-threaded equivalent where one exists;
  otherwise it becomes a named exception, never an unlisted one.

Rule: root `AGENTS.md` §5. Table and exceptions: `airframe/openscad/fasteners_sae.scad`.
