# Methodology

## Why a shared dataset

Several simulation tools study the same power system. A comparison only works if they
receive the same system. The exchange file `build/mali_case.json` is therefore the
contract: it contains the network, the demand at every bus, the dispatch of
every unit and the interchange with the neighbours, already resolved. A tool
adapter translates it; it does not decide anything.

Anything a tool adds beyond that — a solver setting, a dynamic model, a
protection function — is the tool's own contribution and is exactly what the
comparison is about.

## From the annual report to the demand of a busbar

```
delivered + undelivered energy of 2024     official
  x share of the town in the sales         official, inside Bamako by agency
  x shape of the hour                      modelled from customers, calendar and heat
  / (1 - losses down to 15 kV)             official
  = hourly demand per busbar
  / (1 - losses of the modelled network)   first guess, then taken from the load flow
  = generation to schedule
```

The losses are split because the network is modelled down to 30 kV. What is lost below
that is part of the demand of a busbar; what is lost above it is calculated.

The energy comes from the meters and the shape from a model. Doing it the other way
round, a peak from a report and an invented energy, hides the assumptions in one
number.

## Line parameters

For each corridor the catalogue records a conductor and a tower family.
`mali_energy.grid.electrical` computes:

- resistance at operating temperature, from the standard 20 degC table value
  with a temperature coefficient and a skin-effect uplift;
- positive-sequence reactance from the geometric mean distance of the tower
  and the geometric mean radius of the conductor, with bundle handling;
- shunt capacitance from the same geometry;
- zero-sequence quantities via the Carson-Clem earth-return approximation,
  with a soil resistivity representative of southern Malian laterite;
- ampacity, derated from the manufacturer's reference ambient to Malian
  conditions with a simplified IEEE 738 steady-state heat balance.

Sanity is asserted in the test suite against textbook values: a 225 kV
single-circuit ASTER 570 line comes out at 0.071 ohm/km resistance,
0.415 ohm/km reactance, 8.8 nF/km, a 388 ohm surge impedance and 130 MW of
natural loading.

## Solar resource

Preference order, recorded in every result:

1. PVGIS v5.2 hourly series, if cached;
2. NASA POWER hourly series, if cached;
3. a physical clear-sky model.

The third one is what the committed results use. The position of the sun is exact and
the dust comes from measured turbidity; only the clouds are a monthly table. Every
result names the source of its sun.

## Dispatch

Merit order reflecting Malian practice rather than a market: hydro up to what
the river and the OMVS share allow, then all available solar, then contracted
imports, then thermal from heavy fuel oil to distillate and rental sets. What
cannot be covered is reported as unserved energy rather than absorbed by the
slack bus, because concealing a deficit in the slack is how a study of this
system ends up describing a network that does not shed load.

## Validation

`mali-energy validate` refuses to build from a catalogue that fails a
structural check and warns on the rest. It covers connectivity and islanding,
slack definition, generation adequacy against the calibrated peak, the implied
capacity factor, reactance and R/X plausibility on every line, transformer
impedance consistency, inertia constants, inverter plants wrongly given
rotating inertia, and load-weight normalisation.

## Reproducibility

Every download is cached with its SHA-256 and retrieval time; `mali-energy
inventory` prints the ledger. Model runs read the cache, never the network,
unless explicitly allowed. The four operating points are deterministic
functions of the reference tables and the `StudyConfig`.

## Known limitations

- The network below 30 kV is not modelled.
- The isolated centres, such as Mopti, Gao and Tombouctou, are not part of the grid
  and not simulated.
- The plants are scheduled by cost alone: no start-up costs, no minimum running times,
  no reserve.
- Reactive power is regulated, not optimised.
- The demand does not react to prices.
