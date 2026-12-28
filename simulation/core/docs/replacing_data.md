# Putting better data in

Better data should change the numbers and not the code.

Every row of the tables in `data/reference/` carries `source`, a key registered in
`mali_energy/provenance.py`, and `confidence`, one of `measured`, `reported`, `derived`
or `estimated`. A row without them is refused.

## Find what is worth replacing

```bash
cd simulation/core
mali-energy gaps                 # every estimated row
mali-energy gaps --table plants  # one table
```

`verification_checklist.md` puts the important ones in order.

## Replace a value

1. Edit the CSV file. One row is one object; any spreadsheet opens it.
2. Set `confidence` to `reported` or `measured`.
3. Set `source` to the document. A new one gets an entry in `SOURCES` in
   `provenance.py`.
4. Put the page and the date in `note`.

Some tables are written by a program from the official extracts: `loads.csv` and
`hydro_availability.csv`. Change `data/official/` instead and run
`mali-energy calibrate`; `mali-energy calibrate --check` says whether they still agree.

| File | One row per | Better source |
|---|---|---|
| `buses.csv` | busbar | one-line diagram |
| `lines.csv` | line | line schedule: wire, circuits, length |
| `transformers.csv` | group of transformers | nameplates |
| `plants.csv` | power station | register of the utility |
| `shunts.csv` | capacitor bank or coil | equipment list of the substation |
| `interconnections.csv` | link to a neighbour | contracts |
| `climate_normals.csv` | place and month | Mali-Météo, or `mali-energy fetch --pvgis` |
| `load_classes.csv` | kind of customer | records of the control centre |

Three figures stand in `StudyConfig` in `mali_energy/config.py`: the share of the grid in
the national demand, the ratio of peak to average, and the losses. Each names the
official figure it comes from.

## Run everything again

```bash
mali-energy validate      # catches an inconsistent edit before it spreads
./simulation/reproduce.sh
```

The tests check behaviour, not only numbers: the peak falls in the evening, power from
the western dams loses more on its way, a solar plant yields what plants in Mali yield. A
value in the wrong unit or column usually fails one of them.

If a check refuses a value that is right, change the check, and say why in the same
commit.
