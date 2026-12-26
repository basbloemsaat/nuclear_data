# data sources

This directory contains various data sources used in this project. Each data source is a document or database that is parsed and processed to extract relevant information for the frontend application. The code renders these data sources into a structured format (json) that can be easily consumed by the frontend.

To add a data source, create a package here that registers its build function as a `nuclear_data.sources` entry point, and add it to the dependencies and `tool.uv` sources in the root `pyproject.toml`. `uv run build-data` then builds it.

## Sources todo:

- <https://www-nds.iaea.org/amdc/index.html>
