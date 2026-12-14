"""Tests for tools/esc80_cooptimize.py (WBS NAC-64-ESC-80A).

Unit tests use small synthetic skin grids so they run without the shell mesh;
the golden tests run the real harness end to end (the first run ray-casts the
shell and caches it under ~/.cache/serenity-esc80).

Tests by Claude (Claude Opus 5.5, Anthropic), per AGENTS.md AI attribution.
License: MIT — see LICENSES/MIT (SPDX-License-Identifier: MIT)
"""

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

TOOLS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(TOOLS))

import esc80_cooptimize as h  # noqa: E402


def _uniform_skin(n_rings, radius):
    """Skin grid with the same outer radius everywhere."""
    return np.full((n_rings, h.bay.N_AZ_SAMPLE), float(radius))


# ── area_after_reserve ───────────────────────────────────────────────────────

PROF = [(100.0, 20.0, 10.0), (102.0, 20.0, 10.0), (104.0, 10.0, 5.0)]


def test_reserve_zero_keeps_whole_run():
    a_p, a_s, span, zz = h.area_after_reserve(PROF, 0.0, 0.0)
    assert span == pytest.approx(6.0)
    assert a_p == pytest.approx(2 * 20 + 2 * 20 + 2 * 10)
    assert a_s == pytest.approx(2 * 10 + 2 * 10 + 2 * 5)
    assert zz == (100.0, 106.0)


def test_reserve_trims_partial_rings():
    a_p, _, span, _ = h.area_after_reserve(PROF, 1.0, 1.0)
    assert span == pytest.approx(4.0)
    assert a_p == pytest.approx(1 * 20 + 2 * 20 + 1 * 10)


def test_reserve_longer_than_run_gives_zero_not_negative():
    a_p, a_s, span, _ = h.area_after_reserve(PROF, 5.0, 5.0)
    assert (a_p, a_s, span) == (0.0, 0.0, 0.0)


# ── free_beyond ──────────────────────────────────────────────────────────────

def test_free_beyond_counts_rings_until_blocked():
    zs = np.arange(100.0, 120.0, h.DZ)
    skin = _uniform_skin(len(zs), 60.0)
    skin[1, :] = h.MOUNT_R          # ring at Z 102 leaves no room for a lead
    prof = [(z, 1.0, 1.0) for z in zs[4:6]]        # board run Z 108-112
    h.bay.SKIN_WALL = 1.9
    fwd = h.free_beyond(zs, skin, 0.0, prof, 3.0, -1)
    assert fwd == pytest.approx(2 * h.DZ)            # Z 106, 104 then blocked


def test_free_beyond_aft_respects_loop_z_max():
    zs = np.arange(h.LOOP_Z_MAX - 10.0, h.LOOP_Z_MAX + 10.0, h.DZ)
    skin = _uniform_skin(len(zs), 60.0)
    prof = [(zs[0], 1.0, 1.0)]
    h.bay.SKIN_WALL = 1.9
    aft = h.free_beyond(zs, skin, 0.0, prof, 3.0, +1)
    assert prof[0][0] + h.DZ + aft <= h.LOOP_Z_MAX + 1e-9


def test_free_beyond_empty_side_is_zero():
    zs = np.arange(100.0, 104.0, h.DZ)
    skin = _uniform_skin(len(zs), 60.0)
    prof = [(100.0, 1.0, 1.0)]
    assert h.free_beyond(zs, skin, 0.0, prof, 3.0, -1) == 0.0


# ── ring_width_fit ───────────────────────────────────────────────────────────

def test_ring_width_returns_nominal_when_it_fits():
    skin = _uniform_skin(1, 80.0)
    h.bay.SKIN_WALL = 1.9
    h.bay.duct_r = lambda z: h.DUCT_R_64
    h.bay.DUCT_WALL = h.MOUNT_R - h.DUCT_R_64
    assert h.ring_width_fit(skin, 0, 90.0, h.MOUNT_R, 5.0, 23.0, +1) == 23.0


def test_ring_width_is_zero_when_nothing_fits():
    skin = _uniform_skin(1, h.MOUNT_R + 1.0)
    h.bay.SKIN_WALL = 1.9
    assert h.ring_width_fit(skin, 0, 90.0, h.MOUNT_R, 5.0, 23.0, +1) == pytest.approx(0.0, abs=1e-3)


def test_ring_width_rigid_panel_cuts_back_the_far_edge(monkeypatch):
    """Rigid model: the panel keeps its nominal tilt, the hinge corner stays put and the far
    corner comes in until its radius equals skin - wall (skin lower on the far side)."""
    wall, env, w_nom = 1.9, 5.0, 23.0
    d_out = h.MOUNT_R + env
    skin = _uniform_skin(1, 60.0)
    c_nom = 90.0 + np.degrees(np.arctan2(w_nom / 2, h.MOUNT_R))
    skin[0, int(np.ceil(c_nom)) + 1:] = 45.0          # far side of the nominal centre: low skin
    monkeypatch.setattr(h.bay, "SKIN_WALL", wall)
    monkeypatch.setattr(h.bay, "duct_r", lambda z: h.DUCT_R_64)
    monkeypatch.setattr(h.bay, "DUCT_WALL", h.MOUNT_R - h.DUCT_R_64)
    w = h.ring_width_fit(skin, 0, 90.0, h.MOUNT_R, env, w_nom, +1)
    t_far = np.sqrt((45.0 - wall) ** 2 - d_out ** 2)   # far-corner limit along the nominal plane
    assert 0 < w < w_nom
    # the far corner sets the limit: hinge corner fixed at -w_nom/2 on the nominal plane
    assert w == pytest.approx(w_nom / 2 + t_far, abs=0.3)
    # low skin on the HINGE side: a rigid panel whose hinge corner cannot clear does not fit
    skin2 = _uniform_skin(1, 45.0)
    skin2[0, int(np.ceil(c_nom)) + 1:] = 60.0
    w2 = h.ring_width_fit(skin2, 0, 90.0, h.MOUNT_R, env, w_nom, +1)
    assert w2 == pytest.approx(0.0, abs=1e-3)


# ── golden end-to-end runs ───────────────────────────────────────────────────

def _run(design):
    proc = subprocess.run([sys.executable, str(TOOLS / "esc80_cooptimize.py"),
                           str(TOOLS / design)], capture_output=True, text=True,
                          timeout=1800)
    return proc.returncode, json.loads(proc.stdout)


@pytest.mark.slow
def test_model1_golden_unchanged():
    """Model 2 work must not move model 1 (ce-optimize phase-1 best point)."""
    _, out = _run("esc80_design.json")
    # Re-pinned 2026-11-22 (WBS NAC-64-ESC-SKIN-RAY): -6.51 was computed with the skin ray cast
    # keeping the far-side hit (skin(az) = max(skin(az), skin(az + 180))).  With near-side hits
    # only the same design point is -60.51.  The golden still guards model 1 against model 2 work.
    assert out["fit_margin_mm"] == pytest.approx(-60.51, abs=0.01)


@pytest.mark.slow
def test_skin64_reads_the_near_side():
    """Regression (NAC-64-ESC-SKIN-RAY): the ventral skin must not read as the dorsal one.

    Port frame, dorsal = 270.  The canonical nacelle is fatter dorsally (spine), so at a
    mid-pod ring the dorsal radius must exceed the ventral one by several mm; the old far-side
    bug made skin(90) == skin(270)."""
    zs, skin = h.skin64()
    k = int(np.argmin(abs(zs - 120.0)))
    assert skin[k, 270] - skin[k, 90] > 4.0
    assert skin[k, 90] != pytest.approx(skin[k, 270], abs=0.05)


@pytest.mark.slow
def test_model2_respects_dorsal_servo_keepout():
    """Owner 2026-10-04: the nozzle servo + dorsal shroud (az 226-314, Z 100-209)
    took the space variant A used.  The pre-servo best point must no longer
    pass, and no reported bay may enter a keep-out."""
    code, out = _run("esc80_design_m2.json")
    assert code != 0
    for esc in (out.get("esc") or {}).values():
        if esc:
            for az in esc["bays_az"]:
                assert not h.in_keepout(az, az, *esc["z_board"])


def test_keepout_blocks_profile_rings():
    h.KEEPOUTS = [(0.0, 360.0, 0.0, 1000.0)]
    zs = np.arange(100.0, 110.0, h.DZ)
    skin = _uniform_skin(len(zs), 80.0)
    assert h.bay_profile(zs, skin, 90.0, 5.0, 23.0, 16.0, 0.6) is None
    h.KEEPOUTS = [(226.0, 314.0, 100.0, 209.0)]


@pytest.mark.slow
def test_failing_design_exits_nonzero(tmp_path):
    p = json.loads((TOOLS / "esc80_design_m2.json").read_text())
    p["bays_per_esc"] = 1                  # known not to fit (phase-2 log)
    f = tmp_path / "fail.json"
    f.write_text(json.dumps(p))
    proc = subprocess.run([sys.executable, str(TOOLS / "esc80_cooptimize.py"), str(f)],
                          capture_output=True, text=True, timeout=1800)
    assert proc.returncode != 0


# ── sibling-module overrides ─────────────────────────────────────────────────

def test_overrides_restore_sibling_globals_even_on_error():
    before = (h.bay.SKIN_WALL, h.bay.duct_r, h.thermal.DUCT_AREA)
    with pytest.raises(RuntimeError):
        with h.overrides_64mm(1.5):
            assert h.bay.SKIN_WALL == pytest.approx(1.9)
            raise RuntimeError("boom")
    assert (h.bay.SKIN_WALL, h.bay.duct_r, h.thermal.DUCT_AREA) == before
