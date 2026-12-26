# NUBASE2020

Parses `src/nubase_4.mas20.txt` into the shared schema (`packages/nuclear-data-schema`) with the shared NUBASE parser (`packages/nubase-format`), one JSON file per quantity family in `dist/nubase2020/`:

```sh
uv run nubase-2020
uv run pytest
```

- The build checks the input's SHA-256 before parsing. The file is byte-identical to the upstream copy at <https://www-nds.iaea.org/amdc/ame2020/nubase_4.mas20.txt>.
- Notation the parser doesn't recognise fails the build (ADR 0003). The notation follows the Explanation of Table I in `src/NUBASE2020.pdf`. Where the paper and the ASCII header disagree (the meaning of `p`, `q`, `r`, `x`), the paper wins.
- `tests/test_roundtrip.py` re-renders every field of every record. The source inconsistencies it can't reproduce are listed with reasons in `roundtrip_exceptions.toml`.
- `tests/golden.json` is a reviewed sample of parsed output. Regenerate it with `UPDATE_GOLDEN=1 uv run pytest` and review the diff.

## License and citation

Data: CC BY 3.0, <https://creativecommons.org/licenses/by/3.0/>

F.G. Kondev, M. Wang, W.J. Huang, S. Naimi and G. Audi, "The NUBASE2020 evaluation of nuclear physics properties", Chinese Physics C 45, 030001 (2021), <https://doi.org/10.1088/1674-1137/abddae>.
