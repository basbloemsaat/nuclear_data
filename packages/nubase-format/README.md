# nubase-format

Parses the NUBASE ASCII format into the shared schema and renders it back for the round-trip test (ADR 0003). The NUBASE editions use the same columns and nearly the same notation, so every NUBASE package under `data_sources/` uses this parser. Each package only declares its `Edition`: source ID, citation, license, input file and SHA-256.

The parser accepts the notation of all editions together. That doesn't weaken the checks on any one edition: its input is pinned by SHA-256, and its round-trip test and golden sample cover every record. After changing the parser, run the tests of all editions (`uv run pytest`).
