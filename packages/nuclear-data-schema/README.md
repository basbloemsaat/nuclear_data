# nuclear-data-schema

The source-neutral output schema (ADR 0002, 0003) that every package under `data_sources/` produces, plus reference data (element symbols and names). The frontend's TypeScript types are generated from the JSON Schema this package exports (ADR 0007):

```sh
uv run nuclear-data-schema <output-dir>
```

`uv run build-data` exports the schema and builds every data source that registers itself under the `nuclear_data.sources` entry point group.
