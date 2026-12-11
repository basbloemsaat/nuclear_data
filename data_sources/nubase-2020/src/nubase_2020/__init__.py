"""NUBASE2020 data source: parses nubase_4.mas20.txt into the shared schema (ADR 0001-0003)."""

import hashlib
import json
from pathlib import Path

from nuclear_data_schema import (
    AbundancesFile,
    DecayFile,
    MassesFile,
    SourceMeta,
    SpinParityFile,
    StatesFile,
)

from .parse import SOURCE_ID, ParsedLine, parse_line

PACKAGE_DIR = Path(__file__).resolve().parent.parent.parent
INPUT_PATH = PACKAGE_DIR / "src" / "nubase_4.mas20.txt"
DIST_DIR = PACKAGE_DIR / "dist"

SOURCE = SourceMeta(
    id=SOURCE_ID,
    kind="evaluation",
    title="NUBASE2020",
    citation=(
        "F.G. Kondev, M. Wang, W.J. Huang, S. Naimi and G. Audi, "
        '"The NUBASE2020 evaluation of nuclear physics properties", '
        "Chinese Physics C 45, 030001 (2021)"
    ),
    license="CC BY 3.0",
    license_url="https://creativecommons.org/licenses/by/3.0/",
    upstream_url="https://www-nds.iaea.org/amdc/ame2020/nubase_4.mas20.txt",
    input_sha256="1585a5eea86c5e17e90307c7e6e786d060049c4039e392a261ff6db977df9859",
)


class InputMismatch(RuntimeError):
    pass


def data_lines(path: Path = INPUT_PATH) -> list[tuple[int, str]]:
    """(line number, text) for every data line, after checking the input's SHA-256."""
    content = path.read_bytes()
    digest = hashlib.sha256(content).hexdigest()
    if digest != SOURCE.input_sha256:
        raise InputMismatch(f"{path} has SHA-256 {digest}, expected {SOURCE.input_sha256}")
    lines = content.decode("ascii").splitlines()
    return [(n, line) for n, line in enumerate(lines, 1) if line.strip() and not line.startswith("#")]


def parse_all(path: Path = INPUT_PATH) -> list[ParsedLine]:
    parsed = []
    seen = set()
    for n, line in data_lines(path):
        try:
            p = parse_line(line)
        except ValueError as e:
            raise ValueError(f"{path.name}:{n}: {e}") from e
        key = (p.state.state.z, p.state.state.a, p.state.state.label)
        if key in seen:
            raise ValueError(f"{path.name}:{n}: duplicate state {key}")
        seen.add(key)
        parsed.append(p)
    return parsed


def build(out_dir: Path = DIST_DIR) -> list[Path]:
    parsed = parse_all()
    files = {
        "states": StatesFile(source=SOURCE, records=[p.state for p in parsed]),
        "masses": MassesFile(source=SOURCE, records=[p.masses for p in parsed]),
        "decay": DecayFile(source=SOURCE, records=[p.decay for p in parsed]),
        "spin_parity": SpinParityFile(
            source=SOURCE, records=[p.spin_parity for p in parsed if p.spin_parity]
        ),
        "abundances": AbundancesFile(
            source=SOURCE, records=[p.abundance for p in parsed if p.abundance]
        ),
    }
    target = out_dir / SOURCE_ID
    target.mkdir(parents=True, exist_ok=True)
    written = []
    for family, model in files.items():
        path = target / f"{family}.json"
        data = model.model_dump(mode="json", exclude_defaults=True)
        data["family"] = family  # keep the discriminator even though it is a default
        path.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n")
        written.append(path)
    return written


def main() -> None:
    for path in build():
        print(f"Wrote {path} ({path.stat().st_size // 1024} KiB)")
