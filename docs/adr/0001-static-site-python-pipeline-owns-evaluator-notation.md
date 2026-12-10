# Static site; the Python pipeline is the only reader of evaluator notation

The app is a static site with no server. Each data source (NUBASE2020 first, later AME, PDG, ENSDF, models) gets its own Python package under `data_sources/`. That package parses the source's notation (`#` estimates, `stbl`, `>1.2 y`, `IS=99.9855 78`, `609.8(6)`) into structured JSON at build time. Every parsed field keeps its original `raw` string beside it. The frontend renders only the structured values and never parses evaluator notation itself.

We chose this because correctness is a core requirement. Parsing in one place makes it possible to test every record by round-tripping it (re-rendering the parsed value must reproduce the source field). A displayed value can always be traced back to its data source, and the frontend can't drift into its own reading of the notation.

## Consequences

- A new data source or a notation edge case means a Python change and a data rebuild, even if the change is only visible in the frontend.
- The output schema is defined once in Python (pydantic) and exported as JSON Schema; the TypeScript types are generated from it, never written by hand.
- Generated JSON is not committed. CI rebuilds it before building the frontend.
