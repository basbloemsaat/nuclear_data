"""NUBASE2020 records that exercise the notation (NUBASE2020 paper, Explanation of Table I)."""

from nubase_2020 import EDITION
from nubase_format.testing import parse_state


def test_half_life_limits() -> None:
    estimate_with_limit = parse_state(EDITION, "90Pd").decay.half_life
    assert estimate_with_limit.value.value.estimate and estimate_with_limit.value.unit == "ms"
    assert estimate_with_limit.limit.value.relation == ">" and estimate_with_limit.limit.unit == "ns"
    only_limit = parse_state(EDITION, "18B").decay.half_life
    assert only_limit.value is None and only_limit.limit.value.value == "26"
    stable = parse_state(EDITION, "180Tam").decay.half_life
    assert stable.kind == "stbl" and stable.limit.unit == "Py"


def test_state_kinds_follow_the_paper() -> None:
    assert parse_state(EDITION, "90Nbq").state.kind == "isomer"
    assert parse_state(EDITION, "13Bep").state.kind == "isomer"
    assert parse_state(EDITION, "11Bi").state.kind == "ias"
    assert parse_state(EDITION, "11Bi").spin_parity.spin_parity.isospin == "3/2"


def test_non_existent_isomer() -> None:
    p = parse_state(EDITION, "76Cum")
    assert p.state.existence == "disproved"
    assert p.masses.mass_excess_kev is None and p.masses.excitation_energy_kev is None
