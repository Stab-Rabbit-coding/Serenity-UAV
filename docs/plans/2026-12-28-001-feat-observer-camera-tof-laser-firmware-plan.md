---
title: "feat: Observer camera, ToF and laser firmware and drivers (Theme F)"
type: feat
status: draft
date: 2026-12-28
---

# Observer camera, ToF and laser firmware plan

Planning only. No firmware is written here. Items live in `avionics/firmware/WBS.md` §4.5 (OBS-FW-00..07) and extend Theme F sprint S25 of `2026-11-07-001-feat-rev-u-completion-execution-plan.md`.

## Owner direction (Skipper, 2026-12-28)
Plan new or modified firmware and drivers for the camera, ToF sensor and laser. Nose camera: longer focal length is better. Cargo bay: more detail at close range is better, which changes which sensor suits best. Smaller and lighter always win.

## Principle: firmware stays valid for whichever sensors are chosen
The camera choice belongs to the thread "Choose Cargo Observer camera and laser". Nose and cargo share one schematic, so the firmware uses one driver layer and per-site overlays and calibration profiles (OBS-FW-01, 02). Swapping a sensor changes a driver, an overlay and a profile, not the pipeline.

## Why the two sites want different optics (pinhole arithmetic, mine)
f_px = f / pixel pitch; a pattern of fan θ spans f_px × θ pixels.
| Site | Requirement | Result |
|---|---|---|
| Nose | 1.0 deg dot-grid field at 50 ft, 24-48 px (`OBSERVER_LASER_ANALYSIS.md` §4.4.3) | f_px 1375-2750; narrow lens, about 40 deg HFOV at f_px 2000 on a 1456 px sensor |
| Cargo | hook and payload at 5 ft | at least 33.4 deg HFOV; then maximize px/in = f_px / 60 |
Cargo therefore favors more pixels at a moderate FOV; the nose favors a long lens, and sensor resolution matters less. One sensor and two lenses is possible if the sensor has enough pixels for cargo. The two-camera question stays with the camera thread; the board has one CSI0 and one data lane, so one camera per Observer.

## Facts relied on (sources in `/mnt/project-files/observer-camera-laser/research.md`, passes 1-5)
- Mainline Linux has `imx296.c` (binding says 1 lane) and `ov9282.c`; `imx708.c` was not found on master. TI lists only IMX219 for SK-AM62A-LP. Support on the actual BSP is unverified.
- `Observer.md` says AM62A7, but the board as drawn uses the PCM-071 (AM62x), confirmed from the manual by the camera thread. The AM62x has no ISP, so frame differencing runs on the CPU, GPU or capture path with a load check (OBS-FW-00/03). The owner decided 2026-12-28 to stay on the PCM-071; the AM62A7 is only a possible later upgrade. The camera thread leans to a mono IMX296 at both sites, also unconfirmed.
- The OV9281/OV9282 sensor maker is expected to fail `SOURCING_POLICY.md` (unverified); do not design it in.
- The board has no hardware laser current limit. Class 2 shall be hardware-enforced; firmware is the second layer (OBS-FW-04). The board change belongs to the Observer board session, not this plan.
- TFmini-S outdoor range is 0.1-7 m (23 ft) per `REF-SENSOR-002`, shorter than the 50 ft nose design range: flagged in OBS-FW-05.

## Order
OBS-FW-00, then 01 and 05 and 06 in parallel, then 02, 03, 04, then 07 (owner bench, block P3). 04 waits on the hardware current limit.

## Estimate (agent sessions, optimistic/likely/pessimistic)
OBS-FW-00 1/1/1; 01 2/3/4; 02 1/2/2; 03 2/3/4; 04 1/2/2; 05 1/1/2; 06 1/1/2. Total 9/13/17, added to S25 (was 2/2/3).

## Open items for the owner
1. Camera and lens pair per site (camera thread).
2. SoC identity: DECIDED 2026-12-28, AM62x as drawn (PCM-071) (00).
3. TFmini-S range at the nose.
4. Whether a one-off airframe laser needs an FDA product report (research Pass 2, §C).
