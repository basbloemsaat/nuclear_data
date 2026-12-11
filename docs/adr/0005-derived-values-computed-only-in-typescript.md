# Derived values are computed only in TypeScript

Active sources can be switched at runtime, so derived values (N, primary decay mode, half-life in seconds, Q-values, binding energy per nucleon) depend on the client. They're all computed in a single tested `derive` module in the frontend, using floats with first-order uncertainty propagation. The Python pipeline computes no derived values. It outputs only evaluated and predicted values, as the source states them.

## Considered Options

- **Compute in Python at build time**: the logic is easy to test next to the parser, but every combination of sources would have to be computed in advance, and there would be a second implementation once the frontend needs the same values.
- **Compute in both**: rejected because two implementations can disagree, the same failure ADR 0001 rules out for notation.

## Consequences

- Derived values are labelled as derived wherever they're shown, and carry the provenance of the sources they came from.
- Colouring and sorting by half-life use the derived seconds value. Half-lives are displayed in the evaluator's unit.
