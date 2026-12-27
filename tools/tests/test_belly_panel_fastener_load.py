"""Tests for tools/belly_panel_fastener_load.py."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import belly_panel_fastener_load as b  # noqa: E402


def test_cases_positive_and_line_case_governs():
    led = json.loads(b.LEDGER.read_text())
    loads = [b.per_fastener(d, ln) for _, d, ln in b.cases(led)]
    # the snagged case is thrust less weight: negative while T/W is below 1 (2026-12-27)
    assert loads[0] > 0 and loads[1] > 0
    assert max(loads) == loads[1]          # slung case at the slip shed governs


def test_winch_mass_counts_printed_and_bought_parts():
    led = json.loads(b.LEDGER.read_text())
    # lower bound 120 -> 95 on 2026-12-26: the port pedestal column was hollowed (-21 g)
    assert 95 < b.winch_mass_g(led) < 250


def test_per_fastener_scales_with_line_load():
    assert b.per_fastener(0, 8) == 2 * b.per_fastener(0, 4)
