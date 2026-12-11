# CI builds the data and deploys to GitHub Pages; generated JSON isn't committed

The Python pipeline is a uv workspace requiring Python 3.13 or later throughout. The shared pydantic schema is its own workspace package, and every data source package depends on it.

On every push to `main`, GitHub Actions:

1. checks each committed raw source file against the SHA-256 in its package's metadata,
2. rebuilds the data,
3. runs the round-trip and golden-sample tests (ADR 0003),
4. generates TypeScript types from the schema's JSON Schema,
5. builds the site and deploys it to GitHub Pages.

Generated JSON (`data_sources/*/dist/`) isn't committed. Changes to the parser show up in review through a golden sample of parsed output, not through full output diffs.

## Considered Options

- **Committing the generated JSON**: full diffs make review easy, but the repository then holds a second copy of the data that can drift from the parser.
- **Schema inside the first source package**: less setup, but every later source would then depend on NUBASE, the coupling ADR 0002 rules out.

## Consequences

- Seeing any data change, even one that's only visible in the frontend, requires a CI run or a local rebuild.
- The pipeline is build-time only, so it doesn't need to support older Python versions.
