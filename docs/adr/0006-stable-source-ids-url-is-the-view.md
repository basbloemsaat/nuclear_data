# Fixed, versioned source IDs; the URL fully describes the view

Data source IDs are fixed, versioned slugs (`nubase2020`, `ame2020`, `frdm2012`) that are never reused or renamed. "Latest" presets are named aliases, and the URL always stores them already resolved to concrete IDs. So a shared link keeps showing the same evaluation after a newer one is released.

The URL holds everything needed to reproduce what the sender saw: the active source for each quantity family (or a preset), the cell colouring, the selected nuclear state, and the chart viewport (centre and zoom). Transient UI state, such as which panels are open, is left out.

## Considered Options

- **Unversioned IDs (`nubase`) that track the latest release**: shorter URLs, but old links would quietly switch to different values.
- **Leaving active sources out of the URL**: two people could then see different values under the same link.

## Consequences

- Every data source package declares its ID, citation, license, upstream URL and the input file's SHA-256 as schema metadata.
- Changing the URL format requires a migration so existing links keep working.
