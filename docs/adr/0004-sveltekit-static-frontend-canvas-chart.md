# SvelteKit static frontend; Canvas for the chart

The frontend is SvelteKit with `adapter-static`, built with Vite and written in TypeScript. The Segrè chart is drawn on Canvas; detail panels and decay chains use DOM/SVG. Its TypeScript types are generated from the schema (see ADR 0007), never written by hand.

## Considered Options

- **Plain Svelte on Rsbuild/Rspack**: works, but routing (`/chart`, `/feynman`) and URL state (ADR 0006) would have to be built by hand.
- **SVG for the chart**: easier to style, but too slow for about 5,800 nuclear states with pan and zoom.

## Consequences

- The Feynman explorer is a route on the same site, not a separate app.
- Each source is fetched as one JSON file per quantity family the first time it's needed.
