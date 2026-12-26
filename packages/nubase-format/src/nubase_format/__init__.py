"""The NUBASE ASCII format, shared by every NUBASE edition (ADR 0001-0003)."""

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path

from nuclear_data_schema import (
    AbundancesFile,
    DecayFile,
    MassesFile,
    SourceMeta,
    SpinParityFile,
    StatesFile,
)

from .parse import ParsedLine, parse_line


class InputMismatch(RuntimeError):
    pass


@dataclass(frozen=True)
class Edition:
    """One NUBASE evaluation: its metadata and where its package keeps its files."""

    source: SourceMeta
    package_dir: Path
    input_name: str  # raw ASCII table, in the package's src/

    @property
    def input_path(self) -> Path:
        return self.package_dir / "src" / self.input_name

    @property
    def dist_dir(self) -> Path:
        return self.package_dir / "dist"

    @property
    def exceptions_path(self) -> Path:
        return self.package_dir / "roundtrip_exceptions.toml"

    def data_lines(self, path: Path | None = None) -> list[tuple[int, str]]:
        """(line number, text) for every data line, after checking the input's SHA-256."""
        path = path or self.input_path
        content = path.read_bytes()
        digest = hashlib.sha256(content).hexdigest()
        if digest != self.source.input_sha256:
            raise InputMismatch(f"{path} has SHA-256 {digest}, expected {self.source.input_sha256}")
        lines = content.decode("ascii").splitlines()
        return [(n, line) for n, line in enumerate(lines, 1) if line.strip() and not line.startswith("#")]

    def parse_all(self) -> list[ParsedLine]:
        parsed = []
        seen = set()
        for n, line in self.data_lines():
            try:
                p = parse_line(line, self.source.id)
            except ValueError as e:
                raise ValueError(f"{self.input_name}:{n}: {e}") from e
            key = (p.state.state.z, p.state.state.a, p.state.state.label)
            if key in seen:
                raise ValueError(f"{self.input_name}:{n}: duplicate state {key}")
            seen.add(key)
            parsed.append(p)
        return parsed

    def build(self, out_dir: Path | None = None) -> list[Path]:
        parsed = self.parse_all()
        source = self.source
        files = {
            "states": StatesFile(source=source, records=[p.state for p in parsed]),
            "masses": MassesFile(source=source, records=[p.masses for p in parsed]),
            "decay": DecayFile(source=source, records=[p.decay for p in parsed]),
            "spin_parity": SpinParityFile(
                source=source, records=[p.spin_parity for p in parsed if p.spin_parity]
            ),
            "abundances": AbundancesFile(
                source=source, records=[p.abundance for p in parsed if p.abundance]
            ),
        }
        target = (out_dir or self.dist_dir) / source.id
        target.mkdir(parents=True, exist_ok=True)
        written = []
        for family, model in files.items():
            path = target / f"{family}.json"
            data = model.model_dump(mode="json", exclude_defaults=True)
            data["family"] = family  # keep the discriminator even though it is a default
            path.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n")
            written.append(path)
        return written

    def main(self) -> None:
        for path in self.build():
            print(f"Wrote {path} ({path.stat().st_size // 1024} KiB)")
