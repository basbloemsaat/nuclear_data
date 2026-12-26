# App

SvelteKit 3 static site (ADR 0004). It reads only the structured JSON that the Python pipeline produces (ADR 0001).

```sh
# from the repo root: build the data
uv run nuclear-data-schema && uv run nubase-2020 && uv run nubase-2026

# in app/
npm install
npm run data     # copy data into static/data, generate src/lib/generated/schema.ts
npm run dev      # or: npm run build && npm run preview
npm run check    # svelte-check
npm test         # vitest
```

- `src/routes/+page.svelte` is the front page and `src/routes/chart/` the Segrè chart. The front page forwards old chart links (`/?src=…`) to `/chart`.
- `src/lib/derive.ts` is the only place that computes derived values (ADR 0005).
- `src/lib/format.ts` renders structured values in compact notation and never parses evaluator notation.
- `src/lib/url.ts` holds the view state that goes in the URL (ADR 0006).
- `src/lib/strings.ts` holds every user-facing string.
- Imports use Kit 3 subpath imports (`#lib/...`, with the file extension for `.ts` modules), not `$lib`.
- `vite preview` indexes `build/` when it starts, so restart it after every rebuild.
