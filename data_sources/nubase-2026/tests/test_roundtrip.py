"""ADR 0003: every parsed field of every record must re-render to its source text."""

from pathlib import Path

from nubase_2026 import EDITION
from nubase_format.testing import (
    check_every_record_round_trips,
    check_golden_sample,
    check_json_output_loads_back_unchanged,
)

# The NUBASE2020 sample, plus the notation that is new in NUBASE2026: separately marked
# spin candidates, B+3Ap, 2G, `E` exponents, a half-life marked only on its uncertainty,
# a missing half-life that used to be p-unst, and a ground state reported non-existent.
GOLDEN_STATES = [
    (0, 1, ""), (1, 1, ""), (5, 11, "i"), (16, 35, "i"), (29, 76, "m"), (41, 90, "q"),
    (46, 90, ""), (59, 129, "m"), (73, 180, "m"), (81, 204, ""), (90, 232, ""),
    (92, 234, ""), (95, 242, "m"), (99, 241, "p"), (82, 182, ""),
    (17, 52, ""), (8, 13, ""), (56, 137, "m"), (71, 176, ""), (32, 81, "m"),
    (3, 3, ""), (9, 32, ""), (83, 180, ""),
]  # fmt: skip


def test_every_record_round_trips() -> None:
    check_every_record_round_trips(EDITION)


def test_json_output_loads_back_unchanged(tmp_path: Path) -> None:
    check_json_output_loads_back_unchanged(EDITION, tmp_path)


def test_golden_sample() -> None:
    check_golden_sample(EDITION, GOLDEN_STATES, Path(__file__).parent / "golden.json")
