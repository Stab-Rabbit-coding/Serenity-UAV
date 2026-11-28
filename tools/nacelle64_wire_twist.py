#!/usr/bin/env python3
"""nacelle64_wire_twist.py -- NAC-64-WIRE-TWIST: OD-17 10 AWG feed wires taking the tilt as twist.

WHY THIS EXISTS
---------------
OD-17 option D runs four Daburn 2617/10 wires (105/30 stranded copper, 1.15 mm silicone wall,
5.30 mm OD; REF-PWR-016 via research_notes/UAV ESC wire market survey/verified_feed_wire.md)
through the spar bore as a 2 x 2 group (offsets +/-2.75 mm about the spar axis).  The pod tilts
-5..135 deg (140 deg
stroke) about the spar axis; both wire ends are fixed (ring terminals on the disconnect-bay studs,
the wing-side harness), so the stroke is taken as twist over the free length in the bore (model 70
mm).
This tool computes, per wire and for the bundle:
  1. torque on the tilt drive: strands-free (sliding) lower bound, silicone jacket, and the
     strands-locked upper bound;
  2. the helix lengthening of an off-axis wire (axial slack the run must provide);
  3. strain in the copper: strand shear strain from its own twist, strand and conductor bending
     strain from the helix;
  4. the free length that keeps the strand shear strain below a chosen limit.
Fatigue life is NOT computed: it needs a strain-life (Coffin-Manson) curve for the strand temper,
which no reachable source gave (copper.org's mechanical-property table is served from a host
outside this environment's network allowlist).  The life check stays with the NAC-64-WIRE-QUAL
bench rig.

SOURCES
  Copper C11000: E 17,000 ksi, modulus of rigidity 6,400 ksi -- Copper Development Association,
    https://alloys.copper.org/alloy/C11000 (read 2026-11-28).
  30 AWG strand diameter 0.0100 in (0.254 mm): standard AWG table (ASTM B258) -- REQUIRES
    VERIFICATION against the wire maker's strand spec.
  Silicone shear modulus 1.0 MPa: ASSUMED (typical 50-70 Shore A); the jacket term is small anyway.

Usage:  /usr/bin/python3 tools/nacelle64_wire_twist.py [--length 70] [--stroke 140] [--gamma-max
0.001]

Author:  Steve Griffing, PE(CSE), CISSP-ISSEP, CPP (GitHub Stab-Rabbit-coding) -- owner direction.
AI note: Tool by Claude (Claude Opus 5.5, Anthropic), 2026-11-28, per AGENTS.md sec. 3.
         Analytical; ENGINEERING REVIEW REQUIRED before any result is applied.
License: MIT -- see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""

import argparse
import math

KSI_MPA = 6.894757
G_CU = 6400 * KSI_MPA      # MPa, modulus of rigidity, CDA C11000
E_CU = 17000 * KSI_MPA     # MPa, modulus of elasticity, CDA C11000
N_STRAND = 105             # Daburn 2617/10: 105/30
D_STRAND = 0.254           # mm, 30 AWG (standard table; REQUIRES VERIFICATION)
OD = 5.30                  # mm, nominal (REF-PWR-016)
WALL = 1.15                # mm, 0.045 in (REF-PWR-016)
G_SIL = 1.0                # MPa, ASSUMED
OFFSET = 2.75              # mm, each wire's offset in Y and Z about the spar axis
N_WIRE = 4
NMM_LBFIN = 1 / 112.985    # N*mm -> lbf*in


def run(length: float, stroke_deg: float, gamma_max: float) -> dict:
    th = math.radians(stroke_deg)
    tau = th / length                                   # twist rate, rad/mm
    j_s = math.pi * D_STRAND ** 4 / 32
    a_cu = N_STRAND * math.pi * D_STRAND ** 2 / 4
    d_cu = math.sqrt(4 * a_cu / math.pi)                # strands-locked equivalent solid
    j_cu = math.pi * d_cu ** 4 / 32
    d_in = OD - 2 * WALL
    j_sil = math.pi * (OD ** 4 - d_in ** 4) / 32
    t_free = N_STRAND * G_CU * j_s * tau                # strands slide on each other
    t_lock = G_CU * j_cu * tau                          # strands bonded (upper bound)
    t_sil = G_SIL * j_sil * tau
    r_b = math.hypot(OFFSET, OFFSET)                    # wire centre from the spar axis
    dl = math.hypot(length, r_b * th) - length          # helix lengthening
    kappa = r_b * tau ** 2 / (1 + (r_b * tau) ** 2)     # helix curvature
    gam_s = (D_STRAND / 2) * tau                        # strand surface shear strain (own twist)
    eps_s = (D_STRAND / 2) * kappa                      # strand bending strain in the helix
    eps_c = (d_cu / 2) * kappa                          # conductor bending strain if locked
    l_need = (D_STRAND / 2) * th / gamma_max
    per = t_free + t_sil
    return {
        "twist_rate_deg_per_in": math.degrees(tau) * 25.4,
        "torque_per_wire_Nmm": {"strands_free": t_free, "jacket": t_sil, "sum": per,
                                "strands_locked_upper": t_lock},
        "torque_bundle_lbf_in": {"likely": N_WIRE * per * NMM_LBFIN,
                                 "upper": N_WIRE * (t_lock + t_sil) * NMM_LBFIN},
        "helix_lengthening_mm": dl,
        "strand_shear_strain": gam_s,
        "strand_shear_stress_elastic_MPa": G_CU * gam_s,
        "strand_bending_strain": eps_s,
        "conductor_bending_strain_locked": eps_c,
        "length_for_gamma_max_mm": l_need,
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--length", type=float, default=70.0, help="free twist length in the bore, mm")
    ap.add_argument("--stroke", type=float, default=140.0, help="tilt stroke, deg")
    ap.add_argument("--gamma-max", type=float, default=0.001, help="strand shear-strain limit")
    a = ap.parse_args(argv)
    r = run(a.length, a.stroke, a.gamma_max)
    t = r["torque_per_wire_Nmm"]
    print(f"Free length {a.length:.0f} mm ({a.length / 25.4:.2f} in), stroke {a.stroke:.0f} deg: "
          f"twist {r['twist_rate_deg_per_in']:.0f} deg/in")
    print(f"Torque per wire: strands free {t['strands_free']:.3f} N*mm + jacket {t['jacket']:.2f} "
          f"N*mm = {t['sum']:.2f} N*mm; strands locked (upper) "
          f"{t['strands_locked_upper']:.0f} N*mm")
    b = r["torque_bundle_lbf_in"]
    print(f"Bundle torque on the tilt drive: likely {b['likely']:.3f} lbf*in "
          f"({b['likely'] / NMM_LBFIN:.1f} N*mm); upper bound {b['upper']:.1f} lbf*in")
    print(f"Helix lengthening of each wire: {r['helix_lengthening_mm']:.2f} mm "
          f"({r['helix_lengthening_mm'] / 25.4:.3f} in) of axial slack needed")
    print(f"Strand shear strain {r['strand_shear_strain'] * 100:.2f} % "
          f"(elastic {r['strand_shear_stress_elastic_MPa']:.0f} MPa: plastic in soft copper); "
          f"strand bending {r['strand_bending_strain'] * 100:.3f} %; conductor bending if locked "
          f"{r['conductor_bending_strain_locked'] * 100:.2f} %")
    print(f"Free length for strand shear strain <= {a.gamma_max * 100:.2f} %: "  # noqa: E501
          f"{r['length_for_gamma_max_mm']:.0f} mm ({r['length_for_gamma_max_mm'] / 25.4:.1f} in)")
    print("Fatigue life: NOT computed (no strain-life data reachable); NAC-64-WIRE-QUAL bench.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
