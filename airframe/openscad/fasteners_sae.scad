// fasteners_sae.scad -- single-source SAE (inch) fastener table for every printed part.
//
// AGENTS.md (owner, 2026-12-07): all fasteners shall be SAE (inch) sizes, never metric.  The
// metric-to-SAE conversion (owner 2026-12-11: nearest size) maps
//     M1.6 -> #0-80   M2 -> #2-56   M2.5 -> #3-48   M3 -> #4-40
//     M4   -> #8-32   M5 -> #10-32  M6   -> 1/4-20
// Bought parts with their own metric threads keep them as NAMED EXCEPTIONS (AGENTS.md); they do
// not use this table.
//
// NAMED EXCEPTIONS (bought parts whose own threads are metric; no SAE-threaded equivalent):
//   * QF2822-2300KV EDF motor: 4 x M3 mount threads in the motor (pod MOTOR_CLEAR_D, motor-mount
//     countersinks M3_CSK_D / M3_CLR_D).
// HELD at metric pending an owner decision (2026-12-12), not exceptions:
//   * nacelle ESC bay covers and disconnect studs (pod ESC_*): a #4-40 insert grows the boss to
//     7.54 mm and drops the servo-pocket ESC web to 2.55 < 2.6 mm (nozzle64_f1_drive.py);
//   * stage-2 motor-mount retention inserts (edf_motor_mount_64mm.scad RET_R): a #4-40 insert at
//     r 34.9 leaves 0.88 mm to the flow bore, below the asserted 1.0 mm;
//   * iris ring-lever ball stud (BALLSTUD-M3, RING_BALL_D 3.0 mm): SAE ball studs exist, but no
//     #4-40 stud with a 3.0 mm ball has been sourced.
//
// Values are in mm (the SCAD unit); the inch value is in each comment.
// VERIFIED: #1-72 tap drill No. 53, 0.0595 in (American Fastener tap-drill chart, Brief L).
// Every other hole, insert and head value is ASSUMED, taken from standard drill-size tables, and
// REQUIRES VERIFICATION against the chosen screw, insert and drill before print.  Insert bores in
// particular vary by maker: set FS_INSERT from the maker's drawing.
//
// Row: [major dia, tap/pilot dia, close clearance, free clearance, insert bore, insert length,
//       SHCS head dia, SHCS head height, button head dia, button head height, hex nut across flats]
//
// Author: Steve Griffing, PE(CSE), CISSP-ISSEP, CPP (GitHub Stab-Rabbit-coding) -- owner direction.
// AI note: Written by Claude (Claude Opus 5.5, Anthropic), 2026-12-12, per AGENTS.md sec. 3.
// License: CERN-OHL-W-2.0 (SPDX-License-Identifier: CERN-OHL-W-2.0)

FS_IN = 25.4;
function _in(x) = x * FS_IN;

// size        major            tap/pilot         close clr         free clr          insert bore      insert L         SHCS hd D        SHCS hd H        button D         button H         nut AF
FS_0_80  = [_in(0.060), _in(0.0469), _in(0.0670), _in(0.0700), _in(0.0890), _in(0.100), _in(0.096), _in(0.060), _in(0.114), _in(0.032), _in(5/32)];
FS_1_72  = [_in(0.073), _in(0.0595), _in(0.0760), _in(0.0810), _in(0.1040), _in(0.115), _in(0.118), _in(0.073), _in(0.138), _in(0.039), _in(5/32)];
FS_2_56  = [_in(0.086), _in(0.0700), _in(0.0890), _in(0.0960), _in(0.1260), _in(0.169), _in(0.140), _in(0.086), _in(0.164), _in(0.046), _in(3/16)];
FS_3_48  = [_in(0.099), _in(0.0785), _in(0.1040), _in(0.1100), _in(0.1420), _in(0.180), _in(0.161), _in(0.099), _in(0.188), _in(0.052), _in(3/16)];
FS_4_40  = [_in(0.112), _in(0.0890), _in(0.1160), _in(0.1285), _in(0.1590), _in(0.135), _in(0.183), _in(0.112), _in(0.213), _in(0.059), _in(1/4)];
FS_6_32  = [_in(0.138), _in(0.1065), _in(0.1440), _in(0.1495), _in(0.1960), _in(0.188), _in(0.226), _in(0.138), _in(0.262), _in(0.073), _in(5/16)];
FS_8_32  = [_in(0.164), _in(0.1360), _in(0.1695), _in(0.1770), _in(0.2340), _in(0.250), _in(0.270), _in(0.164), _in(0.312), _in(0.087), _in(11/32)];
FS_10_32 = [_in(0.190), _in(0.1590), _in(0.1960), _in(0.2010), _in(0.2700), _in(0.300), _in(0.312), _in(0.190), _in(0.361), _in(0.101), _in(3/8)];
FS_1_4_20 = [_in(0.250), _in(0.2010), _in(0.2570), _in(0.2660), _in(0.3510), _in(0.375), _in(0.375), _in(0.250), _in(0.437), _in(0.132), _in(7/16)];

function fs_major(f)    = f[0];
function fs_tap(f)      = f[1];   // tap drill, or the pilot for a thread-forming screw
function fs_close(f)    = f[2];
function fs_clear(f)    = f[3];   // free-fit clearance: the default through-hole
function fs_insert(f)   = f[4];   // heat-set insert bore (ASSUMED -- maker's drawing governs)
function fs_insert_l(f) = f[5];
function fs_shcs_d(f)   = f[6];
function fs_shcs_h(f)   = f[7];
function fs_button_d(f) = f[8];
function fs_button_h(f) = f[9];
function fs_nut_af(f)   = f[10];
