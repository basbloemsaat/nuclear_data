"""NUBASE2020 data source: parses nubase_4.mas20.txt into the shared schema (ADR 0001-0003)."""

from pathlib import Path

from nubase_format import Edition
from nuclear_data_schema import SourceMeta

EDITION = Edition(
    source=SourceMeta(
        id="nubase2020",
        kind="evaluation",
        title="NUBASE2020",
        citation=(
            "F.G. Kondev, M. Wang, W.J. Huang, S. Naimi and G. Audi, "
            '"The NUBASE2020 evaluation of nuclear physics properties", '
            "Chinese Physics C 45, 030001 (2021), doi:10.1088/1674-1137/abddae"
        ),
        license="CC BY 3.0",
        license_url="https://creativecommons.org/licenses/by/3.0/",
        upstream_url="https://www-nds.iaea.org/amdc/ame2020/nubase_4.mas20.txt",
        input_sha256="1585a5eea86c5e17e90307c7e6e786d060049c4039e392a261ff6db977df9859",
    ),
    package_dir=Path(__file__).resolve().parents[2],
    input_name="nubase_4.mas20.txt",
)

main = EDITION.main
