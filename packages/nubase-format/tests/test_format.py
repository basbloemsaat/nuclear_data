"""The NUBASE notation and the checks around it, without the data of any edition."""

import hashlib
from pathlib import Path

import pytest
from nubase_format import Edition, InputMismatch
from nubase_format.decay import parse_decay_modes
from nubase_format.notation import NotationError, ensdf_unc
from nubase_format.parse import parse_line
from nubase_format.spin import parse_spin_parity, render_spin_parity
from nubase_format.testing import check_every_record_round_trips
from nuclear_data_schema import SourceMeta

LINE = "003 0010   3H      14949.81090    0.00008                              12.32   y 0.02   1/2+*         00          1934 B-=100"  # fmt: skip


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
        ("1-#,2-#", lambda s: s.estimate and all(o.estimate for o in s.options)),
    ],
)
def test_spin_parity(text: str, check) -> None:
    sp = parse_spin_parity(text)
    assert check(sp)
    assert render_spin_parity(sp).split() == text.split()


def test_inconsistent_estimate_marks_fail() -> None:
    with pytest.raises(NotationError):
        parse_spin_parity("1-#,2-,3-#")


def test_spacing_variants_mean_the_same() -> None:
    assert parse_decay_modes("B-= ?").modes[0].intensity.relation == "?"
    assert parse_decay_modes("p?").modes[0].observed is False


@pytest.mark.parametrize("position", [4, 9, 18, 81, 119, 210])
def test_text_outside_the_columns_fails(position: int) -> None:
    line = LINE.ljust(210)
    with pytest.raises(NotationError, match=f"position {position}"):
        parse_line(line[: position - 1] + "9" + line[position:], "test")


def _edition(tmp_path: Path, decay_modes: str, exceptions: str = "") -> Edition:
    """An edition with one record: ³H with other decay modes."""
    text = LINE[:119] + decay_modes + "\n"
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "table.txt").write_text(text)
    (tmp_path / "roundtrip_exceptions.toml").write_text(exceptions)
    source = SourceMeta(
        id="test", kind="evaluation", title="", citation="", license="", license_url="", upstream_url="",
        input_sha256=hashlib.sha256(text.encode()).hexdigest(),
    )  # fmt: skip
    return Edition(source=source, package_dir=tmp_path, input_name="table.txt")


def _exception(source: str, rendered: str) -> str:
    return f'[[exception]]\nstate = "3H"\nfield = "decay_modes"\nsource = "{source}"\nrendered = "{rendered}"\nreason = "test"\n'


@pytest.mark.parametrize(
    ("decay_modes", "exceptions"),
    [("B-=100", ""), ("B-= ?", ""), ("p?", _exception("p?", "p ?"))],
)
def test_round_trip_passes(tmp_path: Path, decay_modes: str, exceptions: str) -> None:
    check_every_record_round_trips(_edition(tmp_path, decay_modes, exceptions))


@pytest.mark.parametrize(
    ("decay_modes", "exceptions", "error"),
    [
        ("p?", "", "not in roundtrip_exceptions"),
        ("p?", _exception("p?", "p=?"), "render differently"),
        ("p ?", _exception("p?", "p ?"), "no longer occur"),
    ],
)
def test_round_trip_fails(tmp_path: Path, decay_modes: str, exceptions: str, error: str) -> None:
    with pytest.raises(AssertionError, match=error):
        check_every_record_round_trips(_edition(tmp_path, decay_modes, exceptions))


def test_input_hash_is_checked(tmp_path: Path) -> None:
    edition = _edition(tmp_path, "B-=100")
    edition.input_path.write_text(LINE)
    with pytest.raises(InputMismatch):
        edition.data_lines()
