"""NUBASE2026 data source: parses nubase_1.mas26.txt into the shared schema (ADR 0001-0003)."""

from pathlib import Path

from nubase_format import Edition
from nuclear_data_schema import SourceMeta

EDITION = Edition(
    source=SourceMeta(
        id="nubase2026",
        kind="evaluation",
        title="NUBASE2026",
        citation=(
            "F.G. Kondev, R. Chakma, W.J. Huang, M. Wang and S. Naimi, "
            '"The NUBASE2026 evaluation of fundamental nuclear physics properties", '
            "Chinese Physics C 50, 120001 (2026), doi:10.1088/1674-1137/aebced"
        ),
        license="CC BY 4.0",
        license_url="https://creativecommons.org/licenses/by/4.0/",
        upstream_url="https://amdc.impcas.ac.cn/masstables/Ame2026/nubase_1.mas26",
        input_sha256="ba2a259fac030247542495f1c76b5c69f78e998e9a8ada517d66afb5f6a0ece5",
    ),
    package_dir=Path(__file__).resolve().parents[2],
    input_name="nubase_1.mas26.txt",
)

main = EDITION.main
