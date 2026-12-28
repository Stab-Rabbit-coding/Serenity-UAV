# Bay A Forward — Layout, Mounts, Routes, and Access

**Author:** Steve Griffing, PE(CSE), CISSP-ISSEP, CPP
**AI note:** Drafted by Claude (Claude Opus 5.5, Anthropic) under the
author's direction, 2026-11-01, per `AGENTS.md` §3. AI-generated and not yet
reviewed.
**License:** CC BY-SA 4.0 (SPDX-License-Identifier: CC-BY-SA-4.0)
**Plan:** `docs/plans/2026-11-01-001-feat-bay-a-forward-adoption-plan.md`
(R1–R6). The owner adopted this layout on 2026-11-01.

Stations are aircraft datum R2 coordinates in mm (X port +, Y aft +, Z up).
They are coordinate labels, not dimensions. Dimensions are in inches first,
with mm in parentheses.

## 1. Sources of truth

| Item | Owner |
| --- | --- |
| Stations, routes, gate | `tools/head_layout_fit.py` |
| Published head params | `airframe/openscad/fuselage/head_layout_params.scad` |
| Twin tray, gate | `tools/twin_head_pack_fit.py` |
| Published tray params | `twin_pack_tray_params.scad` (same folder) |
| Mounts and hatch | `tools/gen_bay_a_fwd_mounts.py` |
| Thermal | `docs/BAY_A_FWD_THERMAL.md` |

Do not copy numbers from this document into tools. Read them from the tools.

## 2. Layout

Both pouches lie flat on the centreline with the connector edge aft. Each
pouch is 1.46 × 2.28 × 0.87 in (37 × 58 × 22 mm).

| Item | Y | Z | Note |
| --- | --- | --- | --- |
| CN1 (TACCO + PB2-I) | 62–120 | 206–228 | 0.94 in (24 mm) under the Observer |
| FC1 (Pilot + PB2-I) | 88–146 | 230.5–252.5 | over CN1's aft end |
| Twin pack tray | 172–292 | 170.5–211.5 | stop plate Y 168–172; moved 0.35 in (9 mm) aft 2026-12-27 for balance |

FC1 sits 0.47 in (12 mm) forward of and 0.06 in (1.5 mm) above the station
first tested. This puts it under the access hatch and makes room for the FC1
shelf floor.

## 3. Mount points

| Part | Kind | Fixing |
| --- | --- | --- |
| CN1 drawer | bonded | floor edges on the chin skin, Y 60–128 |
| CN1 carrier | removable | nose under the drawer lip, 2 × #2-56 at the aft tab |
| FC1 shelf | removable | 4 × #2-56 into nuts in the drawer bosses |
| Boards | removable | 4 × #0-80 socket head per node, nuts in the plate |
| Hatch frame | bonded | on the inner skin all round the opening; carries the gasket ledge |
| Hatch cover | removable | 6 × #2-56 into inserts in the frame |
| Hatch gasket | bonded to the frame | soft closed-cell silicone, 1/16 × 3/32 in (1.6 × 2.4 mm) [REF-MAT-021] |

*Changed 2026-12-27.* The boards are bare. The foil pouches, cam straps and
PGND lugs went with the off-board EMI hardening. The old drawer had insert
holes 0.126 in (3.2 mm) wide in walls 0.094 in (2.4 mm) thick, nothing held
the CN1 snap bar, and two shelf screws sat behind the hatch frame. All three
are fixed.

**Hatch insert:** McMaster-Carr 94459A240, #2-56 × 0.157 in (4.0 mm), hole
0.129 in (3.28 mm) maximum, read on the product page 2026-12-26. The frame
hole is 0.128 in (3.25 mm).

**Board stack** *(2026-12-27, the owner's caliper readings and the makers'
drawings).* The PB2-I measures 0.354 in (9.0 mm) from its sockets to the USB-C
shell. On its header strip it stands 0.504 in (12.81 mm) above the cape. With
the tallest part on the other face, the bare TACCO stack is 0.829 in (21.05 mm)
and the bare Pilot stack 0.947 in (24.06 mm). The PB2-I covers the cape's
corner holes, so each cape goes outer face to the plate, on posts 0.197 in
(5.0 mm) tall under CN1 and 0.295 in (7.5 mm) under FC1. Windows take the TACCO
transformer and power connector and Pilot's J-PWM. CN1 tops out 0.043 in
(1.09 mm) under the FC1 shelf, so no cable can plug into J-PWM at FC1. That
header is a portability port and carries nothing on this aircraft.

> **CAUTION:** Plug the PB2-I on after the four board screws are in, and fit
> its two lacing ties. Pin friction alone may let it leave the cape, which
> can damage both boards.

The cape corner holes are 0.071 in (1.8 mm) (owner, 2026-12-27). Each tie goes
over the PB2-I, down past both long edges of the boards, under a lug in the
plate edge, and back over. The ties sit 0.21 in (5.3 mm) from each board end
and do not touch the cape's outer face. Their lacing tape is not selected
(WBS NODE-PB2-TIE).

**Retention design load:** 30.5 lbf (135.5 N) per node in every direction
(79.4 g limit, FOS 3.0). `gen_bay_a_fwd_mounts.py --statics` checks each
joint. The lowest margin is the FC1 shelf in bending, 1.1 × on top of the
FOS of 3.0. Two values are open: the strength across the print layers is
ASSUMED at one third of the in-layer value [REF-MAT-019], and the drawer
edge bond needs 99 psi (0.68 MPa) with no adhesive data sheet held.

> **WARNING:** ENGINEERING REVIEW REQUIRED before flight use. A node that
> breaks loose in flight can take the flight controls with it.

## 4. Access hatch (canonical)

The hatch is the bridge-roof panel at Y 60–137, X ±27. QMx Sheet Six
[REF-CAD-003] places the avionics bay forward of the pilot's station and an
escape hatch in the bridge roof. Henning's renders [REF-CAD-002] show that
roof as a riveted panel between the window-aft frame and a transverse frame.
On the merged hull those frames are at Y 60 and Y 137. Sheet Six, scaled
on the roof crown and chin steps, puts the matching frames within 0.3 in
(7 mm) of those stations (2026-12-27), the limit of the copy held.

- The cover is the cut skin, spikes included, with a flat gasket seat below.
- The hidden soft gasket (owner, 2026-12-27) runs unbroken on a ledge inside the
  seam. Six screw bosses inside it are hard stops, so they set the squeeze.
- Beside the Observer's aft corners, Y 64 to 79, the Observer comes within
  0.03 in (0.7 mm) of the skin. No ledge fits, so the gasket stands on edge in
  the seam, which is 0.043 in (1.1 mm) wide there.
- `tools/hatch_seal_fe.py` gives 29 to 31 % squeeze all round against 10 to 50 %
  ASSUMED, and 2.8 lbf (12 N) on the most loaded screw.
- The cut hull is
  `airframe/stls/fuselage/head_cargo_shell24_2mm_merged_hatch.stl`.
  The published merged hull is not modified.

**Service path** (stated in the generator header and checked by
`tools/tests/test_bay_a_fwd_mounts.py`):

1. Remove 6 screws. Lift the cover straight up.
2. Unplug FC1. Remove the 4 shelf screws. Raise the shelf with its boards about
   0.4 in (10 mm), tilt its nose up 36°, and draw it up and forward.
3. Unplug CN1. Remove the 2 carrier screws. Slide the carrier aft 1.02 in
   (26 mm) to clear the Observer. Tilt its nose up while moving it another
   0.39 in (10 mm) aft, then lift it out on end.

**Build order.** The drawer goes in through the opening first and is parked
3.5 in (90 mm) aft. The hatch frame goes in next and is bonded. Then the drawer
slides forward and is bonded. A path search found no way in for either part with
the other already in its seat (build guide step 5a).

The Observer stays in place throughout. `tools/bay_a_way_out.py` moves both
nodes along this path on the real parts and finds no contact, but the room at the
tightest point is only about 0.04 in (1 mm) each way. Unplugged leads are not
modeled, so try it with a dry fit before bonding the frame.

## 5. Cable routes

| Route | Envelopes | Length |
| --- | --- | --- |
| Observer to CN1 | Observer drop | 1.0 in (25 mm) |
| CN1 to FC1 | CN1 zone, CN1 run, FC1 zone | 3.7 in (94 mm) |
| CN1 run to port channel | riser, crossover, link, channel | 7.9 in (200 mm) |
| Pitot to airspeed sensor | hose, hose turn | 1.2 in (30 mm) |

Lengths are conservative envelope lengths from `head_layout_fit.py`.

- **Contents.** The bundle carries the Ethernet ring, CAN-FD, RS-485, and
  the 5 V feed. The CN1 run also carries 3 TACCO MMCX coax leads. Antenna
  stations are not placed yet.
- **Drop to the port channel.** The bundle leaves the CN1 run at
  Y 148–158, forward of the tray stop plate. It drops on the centreline,
  crosses outboard at Z 197–205, and joins the port channel
  (X 38.5–48.5, Z 193–201) at Y 160. Nothing can pass over or beside the
  tray: its port rail wall meets the skin above Z 205, and the roof is at
  Z 216 by Y 280.
- **Bus stub.** CN1 is the bus start (120 Ω on board) and daisy-chains, so
  its harness stub is 0 mm. The CAN-FD and RS-485 stub limits are not cited
  yet, so the check is PROVISIONAL.
- **Pitot.** The hose rises from (−3.6, 50.5, 223.9) to the Observer
  underside at Z 236.8. The airspeed sensor itself is not selected.

## 6. Thermal routes

See `docs/BAY_A_FWD_THERMAL.md` §2 for the heat paths and §1 for the open
BLOCKER on the sustained transmit peak.

## 7. Gates (2026-12-27)

| Gate | Result |
| --- | --- |
| `head_layout_fit.py` (fwd, all parts) | PASS |
| `head_layout_fit.py --bay-a side` | PASS, read-only |
| `twin_head_pack_fit.py` (fwd) | PASS |
| `twin_head_pack_fit.py --bay-a side` | PASS, read-only |
| `tests/test_bay_a_fwd_routes.py` | 7/7 |
| `tests/test_bay_a_fwd_mounts.py` | 9/9 |
| `tests/test_bay_a_thermal_budget.py` | 8/8 |
| `bay_a_thermal_budget.py` | FAIL (blocker) |

## 8. CG

| Change | CG shift |
| --- | --- |
| Twin tray 0.35 in (9 mm) forward | −0.9 to −1.2 mm |
| CN1 moved 1.5 in (38 mm) forward | about −0.35 mm |
| FC1 moved 0.47 in (12 mm) forward | about −0.11 mm |

These are ledger estimates (tool output for the tray). Together they move
the CG about 0.06 in (1.4–1.7 mm) forward. The hatch, mounts, and any fan
add mass that the ledger does not yet carry.
