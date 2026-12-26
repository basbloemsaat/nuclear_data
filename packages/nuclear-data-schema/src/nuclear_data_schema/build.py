"""Build everything the frontend needs: the schema, the reference data and every data source.

A data source package registers its build function under this entry point group in its
pyproject.toml, so no list of sources has to be kept anywhere else.
"""

import sys
from importlib.metadata import entry_points

from .export import DEFAULT_OUT, export

GROUP = "nuclear_data.sources"


def main() -> None:
    sources = sorted(entry_points(group=GROUP), key=lambda e: e.name)
    if not sources:
        sys.exit(f"No data sources installed (entry point group {GROUP!r}).")
    export()
    print(f"Wrote schema.json and elements.json to {DEFAULT_OUT}")
    for source in sources:
        source.load()()
