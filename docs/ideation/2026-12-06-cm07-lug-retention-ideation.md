---
title: CM07 lug retention in the J1a nozzle drive — ideation
date: 2026-12-06
subject: Brief L (docs/THEME_N_DECISION_BRIEFS.md) — the wall between the CM07 lug holes and the servo pocket
status: survivors ranked; owner to pick one for development
---

# CM07 lug retention — ideation (2026-12-06)

**Owner request (2026-12-06):** "Use /ce-brainstorm /ce-ideate /mechanical-engineering
/anthropic-skills:research to see if there are other new options or combinations of what you've
already tried to solve this."

**How this was run.** The grounding was the Brief J/L work already in the session, written to one
shared brief, so the repo was not re-scanned. The skill's default fleet is five ideation agents; this
run used three, one per frame group:
- pain / inversion / leverage;
- cross-domain analogy;
- assumption-breaking / constraint-flipping.

One research agent ran under the house sourcing gate. Survivors were then checked against the real
J1a render and screened with mechanical-engineering hand checks.

## The finding that reframes the problem

**The forward lug screw cannot be installed in J1a as drawn.**
- Rays from the lug top along the screw axis on the L0 render
  (`/tmp/.../bl2/pod_L0.stl`, starboard) show the clearance above each lug:
  - **Forward lug:** pod material sits 0.024 in (0.6 mm) above the lug top across its full
    radial width. That material continues about 1.4 in (36 mm) to the skin, so there is no room
    for a screw head or a driver.
  - **Aft lug:** about 0.43 in (11 mm) is clear above the lug top. That is enough for an M2
    head and a short-arm hex key, though not for a straight driver.
- The screw axis is tangential and the cover opening is radial, so no tool reaches the forward
  screw without a hole through the outer mould line.
- Every Brief L option (L0–L3), and Brief J's J2, assumed a forward screw. The drive gates never
  checked tool access.

What the forward lug already has: it sits in a slot.
- **Tangential:** held between the pedestal below and the roof 0.6 mm above.
- **Axial:** stopped by the slot end.
- **Radially inward:** stopped by the floor.

**Only radial lift-out (toward the cover) is unrestrained.**

## Other geometry facts used as filters

- **Pins or posts in the lug holes cannot engage.** The servo drops in radially, but the lug-hole
  axis is tangential, and the pocket allows only 0.024 in (0.6 mm) of tangential play. This kills
  every printed or steel locating post through the lug holes, unless the post is on a separate,
  removable part.
- **No clamp beyond the forward lug tip.** K1 leaves 0.031 in (0.8 mm) beyond the forward lug
  end (lug end at Z 117.4 mm, limit 116.6). The aft end is bounded by the drive sweep.
- **No inserts.** Every M2 heat-set or press-in insert needs a hole of about 0.126 in (3.2 mm).
  The maker's boss rule is 2–3 × the insert diameter (Spirol white paper, fetched). Either way
  the insert breaks through.
- **What KST supplies.** The CM07 comes with "4 * Mounting Screw" (kstservos.com product data,
  fetched). Size and type are not stated, so that stays UNVERIFIED.

## Survivors (ranked)

| # | Idea | Where | What carries the load | Plastic wall in the thread's path | Main risk |
|---|---|---|---|---|---|
| **1** | **Pocket-side-open steel nut trap** (agents A1 / C1, plus nut-plate variants A7 / C2). An M2 nut, or a trimmed steel nut plate, slides into a slot under the lug seat. The slot is closed on its far side and open toward the pocket; once the case is in, its end closes the slot. The pedestal hole is a Ø0.087 in (Ø2.2 mm) clearance hole. M2 screw from above, driven by a short-arm hex key in the 11 mm well. | **Aft lug** | Thread in steel. The 0.079 in (2.0 mm) PA ceiling is clamped in compression. Lug-plane load goes into the nut flank against the slot's thick closed end. | **None.** No thread forms in PA, so no hoop stress. | Preload creep of PA (keep torque low); a standard nut's corner sits at zero margin to the case end, so trim it or use a nut plate; the nut can fall out while the servo is out. |
| **2** | **Forward lug captured in its slot, with a preloaded hold-down** (leverage combination: L4 + A3 + the pending cover-boss decision). A stainless spring tab, or the cover's lug tab with an elastomer pad, presses the forward lug radially onto the floor. It is anchored on the same upper-edge boss row (az about 297–306°) that the cover screws need. | **Forward lug** | Slot walls take tangential and axial load. The floor takes inward load and the preloaded tab takes outward load, so there is no play. | None at the forward lug | Ties servo retention to the cover-fixing decision. The preload has to hold through vibration and PA creep. It answers J2's 1.29° objection with preload, not clearance; that needs a test. |
| 3 | **Servo on a bench-mounted metal bracket pair or tray** (B2 / C3). The servo is screwed to tapped steel or aluminium lug brackets outside the pod, where both screws are reachable, and the assembly is then fixed radially through the opening. | Both lugs | Threads in metal. The pod is screwed radially, where walls can be 0.079 in (2.0 mm) or more. | None | A large redesign. The pocket floor has only about 0.039 in (1 mm) to the cavity at r 34.8, so a tray under the case does not fit. Brackets must pass out through the lug-tab slots. Adds about 1 g. |
| 4 | **L3 at the aft lug** (M1.6 thread-former, pilot shifted 0.1 mm, slip fit) | Aft lug | PA threads | 0.85–1.45 mm | Thread-forming in brittle PA; the coupon decides. This is the low-change fallback to survivor 1. |
| 5 | **Shear cheeks plus a clamp-only screw** (A4) | Aft lug | Printed cheeks on thick walls take the lug-plane load; the screw only clamps. | As L3 | Depends on the aft sweep and on cheek gaps of about 0.004 in (0.1 mm). An add-on to 1 or 4. |

**Recommended combination: survivor 1 (aft) + survivor 2 (forward).**
- No thread is formed in plastic anywhere.
- The thin wall carries no thread stress.
- Both lugs are installable.
- The servo stays line-replaceable.

The combination also turns the open cover-boss decision into the one boss row that fixes both the
cover and the servo.

## Mechanical-engineering screen (indicative only; ENGINEERING REVIEW REQUIRED)

**Survivor 1, aft nut trap.**
- **Load case:** design screw load 6.1 lbf (27.2 N), in the lug plane = 2.72 lbf (12.1 N) × FS 2.25
  (MATSPEC §2.3).
- **Thread strip in steel:** not governing. A2-70 stainless, 700 MPa tensile (`allowables.json`
  SS-A2-70), carries far more than 27 N over 4 threads.
- **PA ceiling under preload:**
  - Torque 0.05 N·m (ASSUMED) at nut factor K = 0.2 (ASSUMED) gives preload
    F = T / (K·d) = 125 N (28 lbf).
  - Bearing on a 4 × 4 mm nut face less the Ø2.2 hole (about 0.019 in², 12.2 mm²) gives
    1,490 psi (10.3 MPa).
  - Against 0.44 × 12,200 psi (84 MPa) = 5,370 psi (37 MPa) in compression (MATSPEC §2.4:
    compression = tensile, ASSUMED; Z knockdown 0.44), MS = +2.6 static.
  - Creep at 10 MPa in PA12 is unquantified, so the coupon measures preload loss.
- **Lug-plane slip:** friction μ 0.2 (ASSUMED) × 125 N = 25 N, about equal to the 27.2 N design
  load. Slip is therefore possible. Past slip, the load goes into the nut flank against the
  slot's closed end (thick) or into the case end (L1-style backing). Do not rely on the 0.3 mm
  clearance-hole ligament.

**Survivor 2, forward hold-down.**
- The required preload is at least the peak outward component of the forward lug's in-plane
  reaction, which is not yet resolved from Brief J's force set. **REQUIRES VERIFICATION.**
- A 0.3 mm 301 stainless spring tab is a standard part. Its rate and relaxation over the service
  interval are a coupon item.

## Rejected, with reasons

| Idea (agent) | Why it fails here |
|---|---|
| Printed pin plus spring strap (B1); conical dowel post (A2); steel dowels plus strap (C4) | A tangential post cannot engage a radially dropped servo; the pocket allows only 0.6 mm tangential play. |
| Clamp beyond the lug tip / toe clamp (C5); outboard strap (A3, as a clamp at the tip); bridge plate 4 mm beyond the lugs (B5) | Only 0.8 mm before the K1 limit at the forward end; the aft end is bounded by the sweep. |
| Slide under ledges (B4) | The slide needs about 2 mm of extra pocket at one end, which either empties the aft pedestal hole or breaks K1 at the forward end. |
| Stepped pilot (B6) | Grows toward the case base, toward ESC A's governing 3.01 mm web. |
| J-type speed nut on a pedestal tongue (B3) | Folded clips put the hole about 3 mm from the fold (UNVERIFIED), which does not fit 2.0 mm, and the forward lug cannot take a screw anyway. Survivor 1 covers the aft lug better. |
| Servo-side nut shim (C7) | Equivalent to survivor 1 but loose with the servo. Kept as survivor 1's nut-plate variant. |
| Upside-down captive screw (C1) | Same load path as survivor 1, but the head (Ø3.8) needs more room beside the case than a trimmed nut plate. Merged into survivor 1. |
| U-slot instead of a hole (C6) | Merged into survivor 1, which is the open-sided trap. |
| Compliant TPU end boot (A5) | Fit and damping only; does not change the wall. Add-on at most. |
| Ductile PA12 or brass dovetail blocks (A6) | The dovetail pocket needs its own wall in the same 1.4 mm. |
| Heat-set or press-in inserts; larger boss | Hole of about 3.2 mm (vendor data, unverified); boss 2–3 × insert diameter (Spirol, fetched); no room. |

## Research status (house sourcing gate)

- **Verified:** KST CM07 package lists "4 * Mounting Screw" (kstservos.com); Spirol boss 2–3 ×
  insert diameter (spirol.com); Protolabs SLS minimum wall 0.762 mm (protolabs.com).
- **Verified through the DigiKey Product Information API v4 (2026-12-06, owner's API credentials):**
  - **Smallest heat-set insert found.** E-Z LOK HI-002-WH: 2-56 internal thread, Ø0.14 in × 0.16 in
    (3.6 × 4.0 mm). Recommended hole 0.126 in (3.2 mm) (datasheet, mm.digikey.com). With a
    3.2 mm hole the insert still breaks through, so no smaller insert rescues L2.
  - **M2 hex nut.** BFirst MHNZ 002 4: 0.157 in (4.00 mm) across flats (DigiKey H761-ND). The
    survivor-1 nut trap must be trimmed or replaced by a nut plate, as stated above.
  - **M2 6H internal thread.** Normal engagement 0.039–0.118 in (1–3 mm); minor diameter
    1.567–1.679 mm (BFirst "Nuts_M" datasheet, DIN 13 / ISO 68). A 1.0–1.6 mm thick steel nut plate
    is inside the normal engagement range.
  - DigiKey lists no thread-forming plastic screws, self-clinching M2 nuts, or KST servo hardware.
- **Unverified (search snippets; vendor sites returned 403/404):** EJOT PT boss = 2 × d1; DELTA PT
  pilot = 0.8–0.88 × d1; M2 heat-set hole of about 3.2 mm (Accu, PEM).
- **Not obtained:** CM07 screw size and type; M1.6 thread-former data; SLS insert guidance from
  3D Systems, EOS or HP.

## Next step

The owner picks a survivor, or the recommended combination, for development. The chosen one goes
into Brief L as an option and is measured on the render:
- slot and nut-plate geometry;
- the hold-down anchor on the upper-edge boss row;
- the forward lug's peak radial reaction.

Brief L cycle 2 then reviews it.
