# Official figures

Numbers copied from published documents, unchanged. The model's own tables in
`../reference` are derived from them or refer to them.

| File | Content | Taken from |
|---|---|---|
| `edm_monthly_2024.csv` | Production of every plant, month by month, 2024 (MWh) | Annual report 2024, table 2.1 B, PDF page 94 |
| `edm_production_2020_2024.csv` | Production of every plant, 2020 to 2024 (MWh) | table 2.1, PDF page 92 |
| `edm_capacity_2020_2024.csv` | Installed capacity of the interconnected grid (MW) | table 2.14, PDF pages 120 and 121 |
| `edm_sales_2020_2024.csv` | Electricity sold per town, low and medium voltage (kWh) | table 2.18, PDF pages 131 and 132 |
| `edm_station_peaks_2020_2024.csv` | Highest load of each 30/15 kV substation (MW) | table 2.3, PDF page 99 |
| `edm_key_figures.csv` | Balance, peak, undelivered energy, fuel, grid length | page given in each row |

**Source of the `edm_` files:** Énergie du Mali (EDM-SA), *Rapport annuel
d'activités 2024*, published January 2026,
<https://www.edmsa.ml/sites/default/files/Actualites/2026-01/CRT%20+%20CRF%20+%20Annexes%202024.pdf>.
Page numbers are those of the PDF file, not the printed ones.

Every table was checked against the totals printed in the report: the plants add
up to the grid total of each year and of each month, and the towns to the
printed sums, to the last kilowatt hour apart from rounding. One total does not
match: for 2020 the isolated centres add up to 138.1 GWh, while the report's own
total is 157.7 GWh. That year is not used by the model.

Routes and lengths of the high-voltage lines and the positions of the
substations in `../reference/lines.csv` and `../reference/buses.csv` come from
OpenStreetMap, © OpenStreetMap contributors, Open Database Licence (ODbL),
state of 28 December 2026. The mapped 150 kV lines add up to 380 km against
377.5 km in the annual report, the 63 kV lines to 225 km against 225.9 km.
