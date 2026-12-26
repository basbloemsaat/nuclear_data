"""ADR 0003: every parsed field of every record must re-render to its source text."""

from pathlib import Path

from nubase_2020 import EDITION
from nubase_format.testing import (
    COMMON_GOLDEN_STATES,
    check_every_record_round_trips,
    check_golden_sample,
    check_json_output_loads_back_unchanged,
)


def test_every_record_round_trips() -> None:
    check_every_record_round_trips(EDITION)


def test_json_output_loads_back_unchanged(tmp_path: Path) -> None:
    check_json_output_loads_back_unchanged(EDITION, tmp_path)


def test_golden_sample() -> None:
    check_golden_sample(EDITION, COMMON_GOLDEN_STATES, Path(__file__).parent / "golden.json")
