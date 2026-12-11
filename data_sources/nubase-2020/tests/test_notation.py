"""Targeted cases for the NUBASE notation (NUBASE2020 paper, Explanation of Table I)."""

from pathlib import Path

import pytest

from nubase_2020 import InputMismatch, data_lines
from nubase_2020.decay import parse_decay_modes
from nubase_2020.notation import NotationError, ensdf_unc
from nubase_2020.parse import parse_line
from nubase_2020.spin import parse_spin_parity, render_spin_parity


def _line(state: str) -> str:
    for _, line in data_lines():
        if line[11:17].replace(" ", "") == state:
            return line
    raise KeyError(state)


@pytest.mark.parametrize(
    ("value", "unc", "expected"),
    [
        ("97.08", "7", "0.07"),  # ENSDF style: last-digit units
        ("25.9", "23", "2.3"),
        ("1.28e-7", "25", "2.5E-8"),
        ("83.4", "13.2", "13.2"),  # decimal point: absolute
        ("762", "14", "14"),
        ("1.27", "0.30", "0.30"),
    ],
)
def test_ensdf_uncertainty(value: str, unc: str, expected: str) -> None:
    assert ensdf_unc(value, unc) == expected


def test_not_observed_versus_unknown_intensity() -> None:
    modes = parse_decay_modes("A ?;B-=?").modes
    assert modes[0].observed is False and modes[0].intensity is None
    assert modes[1].observed is True and modes[1].intensity.relation == "?"
    assert modes[1].intensity.value is None


def test_isotopic_abundance_is_not_a_decay_mode() -> None:
    parsed = parse_decay_modes("IS=99.98 2;A=100;SF=1.1e-9 4;24Ne+26Ne<2.78e-10;2B- ?")
    assert parsed.abundance.value == "99.98" and parsed.abundance.unc == "0.02"
    assert [m.mode for m in parsed.modes] == ["A", "SF", "24Ne+26Ne", "2B-"]
    assert parsed.modes[2].intensity.relation == "<"


def test_asymmetric_uncertainty_and_daughter_branches() -> None:
    m = parse_decay_modes("B+3p=0.13 +18-8").modes[0]
    assert (m.intensity.unc_plus, m.intensity.unc_minus) == ("0.18", "0.08")
    d = parse_decay_modes("B-=100[gs=12,m=88]").modes[0]
    assert [(b.daughter, b.intensity.value) for b in d.daughters] == [("gs", "12"), ("m", "88")]


def test_unknown_decay_mode_fails() -> None:
    with pytest.raises(NotationError):
        parse_decay_modes("B-=90;XY=10")


@pytest.mark.parametrize(
    ("text", "check"),
    [
        ("3/2-*", lambda s: s.measured and s.options[0].spin == "3/2" and not s.options[0].spin_tentative),
        ("(1,2)+", lambda s: [o.spin for o in s.options] == ["1", "2"] and not s.options[0].parity_tentative),
        ("(3-,4-)#", lambda s: s.estimate and all(o.parity_tentative for o in s.options)),
        ("(1/2:9/2)+", lambda s: s.range and s.options[1].spin == "9/2"),
        ("(>3-)", lambda s: s.options[0].spin_bound == ">"),
        ("(3/2)(+#)", lambda s: s.options[0].parity_estimate and s.options[0].spin_tentative),
        ("9/2+,(7/2+)", lambda s: [o.spin_tentative for o in s.options] == [False, True]),
        ("am", lambda s: s.same_as_alpha_parent and not s.options),
        ("0+  frg T=1", lambda s: s.fragmented and s.isospin == "1"),
    ],
)
def test_spin_parity(text: str, check) -> None:
    sp = parse_spin_parity(text)
    assert check(sp)
    assert render_spin_parity(sp).split() == text.split()


def test_half_life_limits() -> None:
    estimate_with_limit = parse_line(_line("90Pd")).decay.half_life
    assert estimate_with_limit.value.value.estimate and estimate_with_limit.value.unit == "ms"
    assert estimate_with_limit.limit.value.relation == ">" and estimate_with_limit.limit.unit == "ns"
    only_limit = parse_line(_line("18B")).decay.half_life
    assert only_limit.value is None and only_limit.limit.value.value == "26"
    stable = parse_line(_line("180Tam")).decay.half_life
    assert stable.kind == "stbl" and stable.limit.unit == "Py"


def test_state_kinds_follow_the_paper() -> None:
    assert parse_line(_line("90Nbq")).state.kind == "isomer"
    assert parse_line(_line("13Bep")).state.kind == "isomer"
    assert parse_line(_line("11Bi")).state.kind == "ias"
    assert parse_line(_line("11Bi")).spin_parity.spin_parity.isospin == "3/2"


def test_non_existent_isomer() -> None:
    p = parse_line(_line("76Cum"))
    assert p.state.existence == "disproved"
    assert p.masses.mass_excess_kev is None and p.masses.excitation_energy_kev is None


def test_input_hash_is_checked(tmp_path: Path) -> None:
    fake = tmp_path / "nubase_4.mas20.txt"
    fake.write_text("001 0000   1n   8071.3181 0.0004\n")
    with pytest.raises(InputMismatch):
        data_lines(fake)
