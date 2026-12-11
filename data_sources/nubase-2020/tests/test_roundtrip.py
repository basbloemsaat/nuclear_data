"""ADR 0003: every parsed field of every record must re-render to its source text."""

import json
import os
from pathlib import Path

import pytest
from nuclear_data_schema import FILE_MODELS

from nubase_2020 import build, parse_all
from nubase_2020.roundtrip import find_mismatches, load_exceptions

GOLDEN_PATH = Path(__file__).parent / "golden.json"
# A spread of states covering the notation: neutron, stable with abundance, isomers,
# IAS with isospin in the half-life column, non-exist, limits, clusters, spin ranges.
GOLDEN_STATES = [
    (0, 1, ""), (1, 1, ""), (5, 11, "i"), (16, 35, "i"), (29, 76, "m"), (41, 90, "q"),
    (46, 90, ""), (59, 129, "m"), (73, 180, "m"), (81, 204, ""), (90, 232, ""),
    (92, 234, ""), (95, 242, "m"), (99, 241, "p"), (82, 182, ""),
]  # fmt: skip


def test_every_record_round_trips() -> None:
    found = {m.key(): m for m in find_mismatches()}
    exceptions = load_exceptions()
    unlisted = [f"{m.state} {m.field}: {m.source!r} rendered as {m.rendered!r}" for k, m in found.items() if k not in exceptions]
    stale = [k for k in exceptions if k not in found]
    assert not unlisted, "Mismatches not in roundtrip_exceptions.toml:\n" + "\n".join(unlisted)
    assert not stale, f"Exceptions that no longer occur (remove them): {stale}"


def test_json_output_loads_back_unchanged(tmp_path: Path) -> None:
    parsed = parse_all()
    expected = {
        "states": [p.state for p in parsed],
        "masses": [p.masses for p in parsed],
        "decay": [p.decay for p in parsed],
        "spin_parity": [p.spin_parity for p in parsed if p.spin_parity],
        "abundances": [p.abundance for p in parsed if p.abundance],
    }
    for path in build(tmp_path):
        family = path.stem
        loaded = FILE_MODELS[family].model_validate_json(path.read_text())
        assert loaded.records == expected[family], family


def _golden_sample() -> dict:
    wanted = set(GOLDEN_STATES)
    sample = {}
    for p in parse_all():
        ref = p.state.state
        key = (ref.z, ref.a, ref.label)
        if key in wanted:
            records = [p.state, p.masses, p.decay, p.spin_parity, p.abundance]
            sample[f"{ref.z}-{ref.a}-{ref.label}"] = [
                r.model_dump(mode="json", exclude_defaults=True) if r else None for r in records
            ]
    assert len(sample) == len(wanted), "a golden state is missing from the source"
    return sample


def test_golden_sample() -> None:
    """Parser changes show up in review as diffs of this file (ADR 0007).

    Regenerate with UPDATE_GOLDEN=1 and review the diff.
    """
    sample = _golden_sample()
    if os.environ.get("UPDATE_GOLDEN"):
        GOLDEN_PATH.write_text(json.dumps(sample, ensure_ascii=False, indent=1) + "\n")
        pytest.skip("golden sample updated")
    assert sample == json.loads(GOLDEN_PATH.read_text())
