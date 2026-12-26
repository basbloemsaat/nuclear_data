# NUBASE2026

Source files for the NUBASE2026 evaluation, the successor to [NUBASE2020](../nubase-2020/README.md). There is no parser yet.

Downloaded from <https://amdc.impcas.ac.cn/web/nubase_en.html>. Both files were byte-identical to the upstream copies on 2026-12-26.

| File in `src/` | Contents | SHA-256 |
| --- | --- | --- |
| `nubase_1.mas26.txt` ([upstream](https://amdc.impcas.ac.cn/masstables/Ame2026/nubase_1.mas26), without `.txt`) | The data: 6151 states of 3725 nuclides, fixed-width ASCII | `ba2a259fac030247542495f1c76b5c69f78e998e9a8ada517d66afb5f6a0ece5` |
| `Kondev_2026_Chinese_Phys._C_50_120001.pdf` ([upstream](https://amdc.impcas.ac.cn/masstables/Ame2026/Kondev_2026_Chinese_Phys._C_50_120001.pdf)) | The paper, kept as format documentation. The notation is in the Explanation of Table I, pp. 18-20 | `3b844750b4e3c40eb6bbe5e2871c8377b1e82e7b55c7bec43beb435e78e6dccc` |

## Differences from the NUBASE2020 file

The column positions are the same, but:

- There is no year of discovery. Columns 105-119 are blank on every line.
- `p-unst` is no longer used as a half-life. Those nuclides (e.g. 3Li) have a blank half-life.
- The NUBASE2020 parser rejects 10 of the 6151 lines:
  - alternative spins with separate `#` marks: `1-#,2-#` (52Cl, 126Pr, 138Pm m, 256Es m)
  - new decay modes: `B+3Ap` (13O), `2G` (137Ba m)
  - an intensity with an exponent: `EC<6.3E-4` (176Lu)
  - `p?` without a space (180Bi, 181Bi)
  - a `#` on the half-life uncertainty but not on the value (81Ge m)

The ASCII file also differs from the table in the paper (section 2.7): it normalizes primary decay branches to 100% where some branches are unobserved or unmeasured, and it truncates the excitation energies of 229Th m and 235U m.

## License and citation

Data: CC BY 4.0, <https://creativecommons.org/licenses/by/4.0/>, as stated on the first page of the paper.

F.G. Kondev, R. Chakma, W.J. Huang, M. Wang and S. Naimi, "The NUBASE2026 evaluation of fundamental nuclear physics properties", Chinese Physics C 50, 120001 (2026), <https://doi.org/10.1088/1674-1137/aebced>.

The download page asks users to cite the paper, not the electronic files.
