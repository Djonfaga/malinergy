# OpenModelica: the seconds after a loss, and the year of a village

The models are written in Modelica in `modelica/MaliEnergy`. Results are in
[RESULTS.md](../RESULTS.md).

```bash
pip install -e simulation/core -e simulation/openmodelica rumoca
cd simulation/openmodelica
mali-openmodelica --studies all
pytest
```

- **Frequency.** An engine, a power station or the line from the west is lost. How fast
  does the frequency fall, what do the governors add, and how much demand do the relays
  cut?
- **Village.** One year of solar panels, a battery and a diesel set, hour by hour, in five
  sizes.

## Two versions of every equation

The same equations exist a second time in Python, in `mali_openmodelica/reference.py`, and
the result tables come from there because it needs no compiler. `--studies crosscheck`
compiles the Modelica files, runs them and holds the two against each other. It uses
OpenModelica if `omc` is installed and otherwise the small compiler
[rumoca](https://pypi.org/project/rumoca/), which is how the checks of this repository
run. OpenModelica itself has not been used on these files yet.

`modelica/subset` holds the few definitions of the Modelica Standard Library the models
need. It is for rumoca only; OpenModelica brings the real library.

## How a case is built

`generate.py` writes the study models from `mali_case.json`; a test fails when they are out
of date. When the western line is lost, the stations behind it and their rotating mass are
gone with it, so the model describes the part of the grid that is left.

Typical values stand in for what is not published: the inertia and speed of the engines,
and the relay settings, eight stages of 5 % between 49.0 and 47.6 Hz.
