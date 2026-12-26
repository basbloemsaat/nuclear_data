"""Notation that is new in NUBASE2026 (NUBASE2026 paper, Explanation of Table I)."""

import pytest
from nubase_2026 import EDITION
from nubase_format.notation import NotationError
from nubase_format.parse import ParsedLine, parse_line
from nubase_format.spin import parse_spin_parity, render_spin_parity
from nubase_format.testing import line_of


def _parse(state: str) -> ParsedLine:
    return parse_line(line_of(EDITION, state), EDITION.source.id)


def test_separately_marked_spin_candidates() -> None:
    sp = _parse("52Cl").spin_parity.spin_parity
    assert sp.estimate and [(o.spin, o.parity, o.estimate) for o in sp.options] == [("1", "-", True), ("2", "-", True)]
    assert render_spin_parity(sp) == "1-#,2-#"
    with pytest.raises(NotationError):
        parse_spin_parity("1-#,2-,3-#")


def test_new_decay_modes() -> None:
    assert [m.mode for m in _parse("13O").decay.decay_modes] == ["B+", "B+p", "B+3Ap"]
    assert [m.mode for m in _parse("137Bam").decay.decay_modes] == ["IT", "2G"]


def test_upper_case_exponent() -> None:
    ec = _parse("176Lu").decay.decay_modes[1]
    assert (ec.mode, ec.intensity.relation, ec.intensity.value) == ("EC", "<", "6.3E-4")


def test_question_mark_without_space_is_not_observed() -> None:
    proton = _parse("180Bi").decay.decay_modes[1]
    assert proton.mode == "p" and proton.observed is False and proton.intensity is None


def test_half_life_marked_only_on_its_uncertainty_is_an_estimate() -> None:
    v = _parse("81Gem").decay.half_life.value.value
    assert (v.value, v.unc, v.estimate, v.raw) == ("9", "2", True, "9 2#")


def test_no_discovery_years() -> None:
    assert all(p.state.discovery_year is None for p in EDITION.parse_all())


def test_particle_unstable_nuclides_have_no_half_life() -> None:
    assert _parse("3Li").decay.half_life is None
