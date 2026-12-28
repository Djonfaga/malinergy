# What to check first

`mali-energy gaps` lists every estimated row. These are the ones that would change a
result, in this order.

| Item | Where | Who knows |
|---|---|---|
| How the 1,699 GWh of undelivered energy were estimated | `data/official/edm_key_figures.csv` | EDM-SA |
| Load curves of the 15 kV feeders | `mali_energy/demand` | control centre |
| Transformers of each substation: number, size, impedance | `transformers.csv` | nameplates |
| Capacitors and coils: size and place | `shunts.csv` | EDM-SA, SOGEM |
| Switches of the 30 kV network of Bamako that stay open | `lines.csv` | one-line diagram |
| Inertia and governor settings of the engines | `plants.csv` | machine test reports |
| Settings of the under-frequency relays | `openmodelica` | protection files |
| Water mains, pumps and reservoirs of Bamako | `pandapipes/data/reference` | SOMAGEP, SOMAPEP |

## Recording a check

Replace the value, set `confidence` to `reported` or `measured`, name the document in
`source` (new ones go into `provenance.py`) and run `mali-energy validate`.
