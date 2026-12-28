# Data sources

Each `source` in a data table is registered in `mali_energy/provenance.py`; an unknown
one is refused, so this list and the code cannot drift apart.

## The two that carry the study

| Key | What it gives | Where | Licence |
|---|---|---|---|
| `edm-sa-2024` | Production, sales, losses, plants, fuel, interruptions, accounts | Annual report 2024 of EDM-SA, extracts with page numbers in `data/official` | published by the utility; figures quoted with source |
| `osm` | Substations, line routes and lengths, positions of plants | OpenStreetMap | ODbL 1.0, © OpenStreetMap contributors |

## Public statistics

`mali-energy fetch` refreshes these. Without a connection the copies in
`data/snapshots/` are used.

| Key | What it gives | Licence |
|---|---|---|
| `owid-energy` | National electricity figures since 1980, for comparison | CC BY 4.0 |
| `worldbank-population`, `worldbank-wdi` | Population, access to electricity | CC BY 4.0 |
| `geonames` | Positions of towns | CC BY 4.0 |
| `pvgis`, `nasa-power` | Hourly sun, if asked for with `--pvgis` | free reuse, public domain |

The national figures are not the basis of the study: they include the gold mines,
which make their own power.

## Quoting a figure

`mali-energy validate` prints the list of sources used in a build. Name the utility's
report and OpenStreetMap beside any figure or map taken from here.
