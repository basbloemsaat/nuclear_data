"""Checks that every NUBASE edition's tests run on its own data (ADR 0003, 0007)."""

import json
import os
from pathlib import Path

import pytest
from nuclear_data_schema import FILE_MODELS

from . import Edition
from .roundtrip import find_mismatches, load_exceptions


def line_of(edition: Edition, state: str) -> str:
    """The source line of a state such as "242Amm"."""
    for _, line in edition.data_lines():
        if line[11:17].replace(" ", "") == state:
            return line
    raise KeyError(state)


def check_every_record_round_trips(edition: Edition) -> None:
    found = {m.key(): m for m in find_mismatches(edition)}
    exceptions = load_exceptions(edition.exceptions_path)
    unlisted = [f"{m.state} {m.field}: {m.source!r} rendered as {m.rendered!r}" for k, m in found.items() if k not in exceptions]
    stale = [k for k in exceptions if k not in found]
    assert not unlisted, "Mismatches not in roundtrip_exceptions.toml:\n" + "\n".join(unlisted)
    assert not stale, f"Exceptions that no longer occur (remove them): {stale}"


def check_json_output_loads_back_unchanged(edition: Edition, tmp_path: Path) -> None:
    parsed = edition.parse_all()
    expected = {
        "states": [p.state for p in parsed],
        "masses": [p.masses for p in parsed],
        "decay": [p.decay for p in parsed],
        "spin_parity": [p.spin_parity for p in parsed if p.spin_parity],
        "abundances": [p.abundance for p in parsed if p.abundance],
    }
    for path in edition.build(tmp_path):
        family = path.stem
        loaded = FILE_MODELS[family].model_validate_json(path.read_text())
        assert loaded.records == expected[family], family


def _golden_sample(edition: Edition, states: list[tuple[int, int, str]]) -> dict:
    wanted = set(states)
    sample = {}
    for p in edition.parse_all():
        ref = p.state.state
        key = (ref.z, ref.a, ref.label)
        if key in wanted:
            records = [p.state, p.masses, p.decay, p.spin_parity, p.abundance]
            sample[f"{ref.z}-{ref.a}-{ref.label}"] = [
                r.model_dump(mode="json", exclude_defaults=True) if r else None for r in records
            ]
    assert len(sample) == len(wanted), "a golden state is missing from the source"
    return sample


def check_golden_sample(edition: Edition, states: list[tuple[int, int, str]], golden: Path) -> None:
    """Parser changes show up in review as diffs of the golden file (ADR 0007).

    Regenerate with UPDATE_GOLDEN=1 and review the diff.
    """
    sample = _golden_sample(edition, states)
    if os.environ.get("UPDATE_GOLDEN"):
        golden.write_text(json.dumps(sample, ensure_ascii=False, indent=1) + "\n")
        pytest.skip("golden sample updated")
    assert sample == json.loads(golden.read_text())
