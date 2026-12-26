# Nuclear Data Visualization

Interactive, source-faithful visualizations of evaluated nuclear data, aimed at the curious student but able to drill down to full evaluator detail. See [GLOSSARY.md](GLOSSARY.md) for terminology and [docs/adr/](docs/adr/) for architectural decisions.

## Stack

- **Data pipeline**: Python 3.13+, a uv workspace. One package per data source under `data_sources/`, plus shared packages for the pydantic schema and the NUBASE format. Generates JSON and JSON Schema at build time.
- **Frontend**: SvelteKit (`adapter-static`) + TypeScript. Canvas for the Segrè chart, DOM/SVG for panels. Types are generated from the JSON Schema.
- **Hosting**: GitHub Pages, built and deployed by GitHub Actions.

## Running it

```sh
uv run pytest                                      # parser, round-trip and golden tests
uv run nuclear-data-schema && uv run nubase-2020 && uv run nubase-2026   # build the data
cd app && npm install && npm run data && npm run dev
```

Or, with only Docker installed, build everything and serve the finished site at <http://localhost:12345>:

```sh
docker compose up --build
```

Run it again after a change to rebuild. If port 12345 is taken, use `PORT=9000 docker compose up --build`.

See [app/README.md](app/README.md) for the frontend. CI (`.github/workflows/deploy.yml`) runs all of this and deploys `main` to GitHub Pages.

## v1 scope

- Segrè chart with pan and zoom, fixed detail levels, and cell colourings for primary decay mode and half-life (colour-blind safe, systematic estimates hatched, missing values grey).
- Detail panel for each nuclide showing all of its nuclear states, values in compact notation (`609.8(6) s`), and a "show source" toggle for the raw evaluator text.
- Search (`Am-242m`, `242mAm`, `americium 242`, `Z=95`).
- NUBASE2026 (the default) and NUBASE2020 as data sources, chosen with a preset or per quantity family.
- Shareable URLs that capture the sources, cell colouring, selected state and viewport.
- English only, with strings kept in one place. Desktop and tablet are first-class; phones are usable.

**After v1:** more data sources (AME, older NUBASE editions, models such as FRDM/HFB), overlays, decay chains, level schemes, source-comparison colourings, translations, and the Feynman explorer (a route on the same site, backed by a PDG data source).

## Data sources

- Values are never parsed from PDFs for the NUBASE editions. Older editions are used only once their machine-readable ASCII tables have been obtained. The PDFs are kept as format documentation.
- If a future source exists only as a PDF, text extraction is a separate step whose output is committed and reviewed. The parser reads only that extracted text, so the round-trip test still applies.
- Each source records its citation, license, upstream URL and the SHA-256 of its raw input file. The build checks the hash.

## License

Code is MIT. Data keeps the license of its source (NUBASE2020: CC BY 3.0, NUBASE2026: CC BY 4.0). The site shows the citation and license of every active source.
