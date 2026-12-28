# PyPSA: what serving the demand costs

A least-cost dispatch of the whole country, hour by hour for 2024. It answers two
questions: which plants run when everything is served, and how much fuel was missing in
the real year. Results are in [RESULTS.md](../RESULTS.md) and, table by table, in
`results/`.

```bash
pip install -e simulation/core -e simulation/pypsa
cd simulation/pypsa
mali-pypsa solve --figures     # the year with enough fuel
mali-pypsa shortage            # the same year with the fuel that was really there
mali-pypsa compare             # imports as contracted, or as much as the line can carry
mali-pypsa validate            # against the annual report and against pandapower
pytest
```

PyPSA asks for a newer pandas than pandapower does. Both work together with pandas 2.3;
install them one after the other, not in one command.

## What the model contains

| Included | Not included |
|---|---|
| One node for the whole country | The network; `pandapower` has it |
| The plants of 2024 with their real size | New plants and investments |
| Demand and sun for every hour | Start-up costs and minimum running times |
| Water by month, as reported | Moving water from one month to another |
| Fuel at the price the utility paid | Reserve, ramp rates, planned outages |

Losses are part of the demand here, because a single node has no lines to lose energy in.
The totals are therefore a little higher than in `pandapower`, which calculates the losses
of the transmission grid itself.

## Three choices that decide the answer

1. **Reservoirs are limited by the water of a month, not by an hourly power.** Manantali
   and Sélingué may run at full power in the evening if they save the water elsewhere.
   Félou, Gouina and Sotuba can store only a few hours, so for them the river sets the
   power.
2. **Every hour is an average, not a snapshot.** Reading the sun once every twelve hours
   gives a plant that is far too good. The profiles are averaged over each step, and a
   test compares coarse and fine steps.
3. **Every run is checked before a number is written:** no month uses more water than it
   had, nothing is unserved while a plant could still run, no sun at night.

## Good to know

- The sun comes from a clear-sky calculation, not from measurements. `mali-pypsa cutout`
  would replace it by the weather data of ERA5; that needs an account at Copernicus and has
  never been run.
- Hydro and imports are inputs taken from the annual report, so their agreement with it
  proves nothing. Only solar is a test of the model.
- Imported power counts as free of CO₂ here. In reality Côte d'Ivoire burns a lot of gas,
  so savings from more imports are overstated.
- Engines are assumed to be out of service 8 % of the time.
