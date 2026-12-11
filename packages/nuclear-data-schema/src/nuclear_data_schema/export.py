"""Export one JSON Schema covering every file type, plus the element reference data.

The frontend generates its TypeScript types from schema.json (ADR 0007). All file
types share one `$defs`, so shared types such as `Value` are generated once.
"""

import json
import sys
from pathlib import Path

from pydantic import BaseModel

from . import AbundancesFile, DecayFile, MassesFile, SpinParityFile, StatesFile
from .elements import CITATION, ELEMENTS, ElementsFile

DEFAULT_OUT = Path(__file__).resolve().parents[2] / "dist"


class Bundle(BaseModel):
    """Not a real file; it only gathers every file type under one schema."""

    states: StatesFile
    masses: MassesFile
    decay: DecayFile
    spin_parity: SpinParityFile
    abundances: AbundancesFile
    elements: ElementsFile


def export(out_dir: Path = DEFAULT_OUT) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    schema = Bundle.model_json_schema(mode="serialization")
    (out_dir / "schema.json").write_text(json.dumps(schema, indent=2) + "\n")
    elements = ElementsFile(citation=CITATION, elements=list(ELEMENTS.values()))
    (out_dir / "elements.json").write_text(
        json.dumps(elements.model_dump(mode="json"), ensure_ascii=False, indent=1) + "\n"
    )


def main() -> None:
    out_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_OUT
    export(out_dir)
    print(f"Wrote schema.json and elements.json to {out_dir}")
