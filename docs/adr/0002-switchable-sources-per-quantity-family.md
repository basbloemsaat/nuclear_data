# Switchable data sources per quantity family, with per-value provenance and no fallback

NUBASE2020 is the first of many data sources (other evaluations, models, compilations), and the user can switch between them. Sources overlap only partly: AME covers masses only, while NUBASE covers masses, half-lives, spins and decay modes. So the active source is chosen per quantity family, with presets on top for the common cases. Every source package outputs one source-neutral schema (nuclide → nuclear states → quantities), and every value records which data source it came from. A value missing from the active source is shown as missing and never silently filled in from another source. The active sources are part of every shareable URL.

## Considered Options

- **One active source for the whole app**: simpler, but a mass-only source would empty every other view.
- **Automatic fallback to another source for gaps**: shows a fuller chart, but the user can no longer tell which source each value came from, which breaks the correctness requirement.
- **Show only the latest evaluation**: rejected because models and older evaluations should be comparable side by side.

## Consequences

- The NUBASE2020 package is built against the shared schema from the start, not a NUBASE-shaped one.
- Derived values (e.g. binding energy per nucleon) are recomputed whenever the active source of their inputs changes, and carry that source's provenance.
- Comparing sources (a cell colouring by difference between two sources) needs no further schema work.
- Provenance is recorded once per file, not per value: every file holds one data source and one quantity family, and the frontend attaches the source to each value when it loads the file. This carries the same information at a fraction of the size.
