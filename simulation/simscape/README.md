# Simscape Electrical: can a solar plant hold on to the grid?

A solar inverter needs a grid to follow. If the grid at its connection point is weak, the
control can lose it. The strength follows from the fault levels calculated in
`pandapower`. Results are in [RESULTS.md](../RESULTS.md).

```bash
pip install -e simulation/core -e simulation/simscape
cd simulation/simscape
mali-simscape --studies all
pytest
```

| Study | What it does |
|---|---|
| `strength` | Fault level divided by plant size, for every solar plant built or planned |
| `sweep` | The same inverter on weaker and weaker grids, to test the model itself |
| `step`, `dip` | A step in power and a voltage dip of 40 % at every plant |
| `limits` | How many megawatts a station can take before the ratio falls below 3 |
| `matlab` | Runs the Simscape model; needs MATLAB |
| `compare` | Holds the Simscape results against the Python version |

## Two versions of the plant

`matlab/+mali` builds the plant in Simscape Electrical: three phases, a filter, the grid
impedance and the control in `control.m`. `mali_simscape/reference.py` is the same plant in
Python. The Simscape model ran in MATLAB R2026a; its results are kept in `data/matlab`, and
the tests compare the Python version with them.

To run it again after the network has changed:

```bash
matlab -batch "addpath('simulation/simscape/matlab'); mali.runStudies()"
```

## Two choices that decide the answer

1. The current control compensates its own filter and nothing else. If it also knew the
   impedance of the grid, every grid would look strong.
2. The control acts on a measurement that is 0.3 ms old, as in a real inverter.

The switching of the transistors is averaged. Harmonics and protection are not part of the
model.
