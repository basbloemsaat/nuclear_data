# NUBASE2026

Parses `src/nubase_1.mas26.txt` into the shared schema (`packages/nuclear-data-schema`) with the shared NUBASE parser (`packages/nubase-format`), one JSON file per quantity family in `dist/nubase2026/`:

```sh
uv run nubase-2026
uv run pytest data_sources/nubase-2026
```

- The build checks the input's SHA-256 before parsing.
- Notation the parser doesn't recognise fails the build (ADR 0003). The notation follows the Explanation of Table I in the paper.
- `tests/test_roundtrip.py` re-renders every field of every record. The source inconsistencies it can't reproduce are listed with reasons in `roundtrip_exceptions.toml`.
- `tests/golden.json` is a reviewed sample of parsed output. Regenerate it with `UPDATE_GOLDEN=1 uv run pytest data_sources/nubase-2026` and review the diff.

## Source files

Downloaded from <https://amdc.impcas.ac.cn/web/nubase_en.html>. Both files were byte-identical to the upstream copies on 2026-12-26.

| File in `src/` | Contents | SHA-256 |
| --- | --- | --- |
| `nubase_1.mas26.txt` ([upstream](https://amdc.impcas.ac.cn/masstables/Ame2026/nubase_1.mas26), without `.txt`) | The data: 6151 states of 3725 nuclides, fixed-width ASCII | `ba2a259fac030247542495f1c76b5c69f78e998e9a8ada517d66afb5f6a0ece5` |
| `Kondev_2026_Chinese_Phys._C_50_120001.pdf` ([upstream](https://amdc.impcas.ac.cn/masstables/Ame2026/Kondev_2026_Chinese_Phys._C_50_120001.pdf)) | The paper, kept as format documentation. The notation is in the Explanation of Table I, pp. 18-20 | `3b844750b4e3c40eb6bbe5e2871c8377b1e82e7b55c7bec43beb435e78e6dccc` |

## Differences from the NUBASE2020 file

The column positions are the same, but:

- There is no year of discovery. Columns 105-119 are blank on every line.
- `p-unst` is no longer used as a half-life. Those nuclides (e.g. 3Li) have a blank half-life.
- Some notation is new:
  - spin candidates with their own `#` marks: `1-#,2-#` (52Cl, 126Pr, 138Pm m, 256Es m)
  - the decay modes `B+3Ap` (13O) and `2G`, two-photon emission (137Ba m)
  - an upper-case exponent: `EC<6.3E-4` (176Lu)
  - `p?` for `p ?`, allowed but not observed (180Bi, 181Bi)
  - a `#` on the half-life uncertainty but not on the value (81Ge m). The paper's comment calls this half-life estimated, so it is parsed as an estimate.
- A state label can mean a different state than in NUBASE2020. For 26 of the 2049 isomers and levels with an excitation energy in both editions, that energy differs by more than 50 keV and three times the summed uncertainties (e.g. 114I m: 265.9 and 134.0 keV). Take care when combining quantity families from both editions.

The ASCII file also differs from the table in the paper (section 2.7): it normalizes primary decay branches to 100% where some branches are unobserved or unmeasured, and it truncates the excitation energies of 229Th m and 235U m.

## License and citation

Data: CC BY 4.0, <https://creativecommons.org/licenses/by/4.0/>, as stated on the first page of the paper.

F.G. Kondev, R. Chakma, W.J. Huang, M. Wang and S. Naimi, "The NUBASE2026 evaluation of fundamental nuclear physics properties", Chinese Physics C 50, 120001 (2026), <https://doi.org/10.1088/1674-1137/aebced>.

The download page asks users to cite the paper, not the electronic files.
