# Shared data

All simulation tools read one file, `build/mali_case.json`, written here. If each
tool had its own transcription of the network, a difference between two results
would say nothing.

```
data/official/*.csv    extracts of the EDM-SA annual report 2024, with page numbers
        |  mali-energy calibrate
data/reference/*.csv   network, plants, loads: one source and one confidence per row
        |  mali-energy validate, mali-energy build
build/mali_case.json   network and four typical hours, read by every tool
```

## Commands

```bash
mali-energy calibrate --check    # do the derived tables still match the official figures?
mali-energy validate             # check the tables before trusting them
mali-energy build                # write build/mali_case.json
mali-energy case dry_peak        # print one hour
mali-energy gaps                 # every row that is still an estimate
mali-energy fetch                # refresh the public statistics; not needed to build
pytest simulation/core
```

## The four hours

| Case | When | Why |
|---|---|---|
| `dry_peak` | April, 20:00 | Highest demand, little water, no sun |
| `wet_peak` | October, 20:00 | The dams give most of the power, far from the load |
| `solar_noon` | April, 13:00 | Most sun |
| `night_min` | August, 04:00 | Least demand; the long lines push the voltage up |

## How the demand is set

The utility reports what it delivered to its 15 kV network in 2024 and what it could
not deliver. The sum is the demand. It is split between the towns by the energy sold
there, and over the hours by a model of the evening peak and the heat. Losses are
the utility's own figures: about a tenth on the way to the 15 kV network and another
tenth after it. `docs/assumptions.md` has the details and the weak points.

## Choices to know before quoting a number

- **Shared dams.** Manantali, Gouina and Félou belong to three countries. Only Mali's
  part is counted.
- **Water follows the month.** Each dam gives what it gave in that month of 2024.
  Within the month the hydro plants run evenly in the network studies, which hides
  that they give more in the evening.
- **Nothing is hidden in the balance.** Demand that cannot be served is reported as
  such instead of being taken from an infinite source.
- **Dust counts once.** The turbidity data already hold the harmattan dust; the
  monthly factor is for clouds only.
