"""Export the JSON Schema for every file family, plus the element reference data."""

import json
import sys
from pathlib import Path

from . import FILE_MODELS
from .elements import CITATION, ELEMENTS


def export(out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    for family, model in FILE_MODELS.items():
        schema = model.model_json_schema()
        (out_dir / f"{family}.schema.json").write_text(json.dumps(schema, indent=2) + "\n")
    elements = {
        "citation": CITATION,
        "elements": [e.model_dump() for e in ELEMENTS.values()],
    }
    (out_dir / "elements.json").write_text(json.dumps(elements, ensure_ascii=False, indent=2) + "\n")


def main() -> None:
    out_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("dist")
    export(out_dir)
    print(f"Wrote schemas and elements to {out_dir}")
