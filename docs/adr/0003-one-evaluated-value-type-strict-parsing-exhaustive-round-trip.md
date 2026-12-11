# One evaluated-value type, strict parsing, exhaustive round-trip

Every evaluated quantity from every data source uses one value type: `{value, unc, relation, estimate, raw}`. `value` and `unc` are exact decimal strings in the evaluators' notation, never floats. `relation` is one of `=`, `<`, `>`, `≤`, `≥`, `~` or `?` (unknown). `estimate` is true for systematic estimates (`#`). `raw` is the original source text. Half-lives also carry the evaluator's `unit` and a `kind` (`value` for a numeric half-life, which may be a systematic estimate; `stbl`; `p-unst`). Asymmetric uncertainties (`unc_plus`/`unc_minus`) are added only when a source actually has them.

The parsers are strict. Decay modes become a list of `{mode, branching}` over a closed set of mode codes, spin and parity become structured J/π candidates with flags for tentative, measured, systematic and isospin, and notation the parser doesn't recognise fails the build. Every record and every column of the source is kept, including all state kinds (excited levels, resonances, IAS) and source-specific columns under a namespaced `extra` field.

Every parsed field of every record is regenerated and must match its source column exactly, apart from surrounding whitespace. Records that can't round-trip are listed in a reviewed exceptions file, each with a reason.

## Considered Options

- **Floats plus a raw string**: simpler, but floats lose significant digits and trailing zeros (`1.20`, `0.000013`), so the round trip would have to rebuild precision from `raw`.
- **Lenient parsing with raw strings for hard fields**: less work up front, but notation could then be misread silently, which correctness doesn't allow.
- **Drop records that aren't ground states or isomers**: a smaller schema, but it loses data that future lookups and visualizations will use.

## Consequences

- A new notation edge case breaks the build until the parser handles it.
- Unit conversion (e.g. half-life in seconds) is a derived value, not a stored one (see ADR 0005).
- Values are displayed in compact notation (`609.8(6) s`), and `raw` is available through a "show source" toggle.
