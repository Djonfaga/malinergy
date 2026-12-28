# Simulation of the Malian power system

One description of the interconnected grid of Mali, and six simulation tools that
study it. The network is the one mapped in OpenStreetMap; demand, plants, losses
and fuel come from the 2024 annual report of the utility, EDM-SA.

**What came out of it: [RESULTS.md](RESULTS.md).** That file and `results.json`
are written by the programs, so their numbers always match the last run.

| Folder | Question | Tool |
|---|---|---|
| `core` | Network, demand, sun and four typical hours, read by all others | own code |
| `pandapower` | Voltages, losses, outages, short circuits, a whole year, room for solar | pandapower |
| `pypsa` | What serving the demand costs, and how much fuel was missing in 2024 | PyPSA |
| `openmodelica` | What the frequency does after a loss; solar, battery and diesel in a village | OpenModelica |
| `simscape` | Whether the inverters of a solar plant stay stable where they connect | Simscape Electrical |
| `powerfactory` | The same network as a PowerFactory file, checked against its source | PowerFactory |
| `pandapipes` | Bamako's water supply as a load on the grid; hydrogen instead of a line | pandapipes |
| `benchmark` | Compares the tools and collects all results | own code |

## Run it

Python 3.10 or newer, from the repository root:

```bash
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -e simulation/core -e simulation/pandapower -e simulation/pandapipes \
            -e simulation/openmodelica -e simulation/simscape -e simulation/powerfactory
pip install -e simulation/pypsa
pip install -e simulation/benchmark

./simulation/reproduce.sh --quick      # everything; without --quick in finer steps
```

Each tool also runs alone, after `mali-energy build` in `simulation/core`:
`mali-pandapower --studies all`, `mali-pypsa shortage`, and so on.

## What is measured and what is not

Every row of the data tables names its source and how sure it is: `measured`,
`reported`, `derived` or `estimated`. A row without them is refused.
`mali-energy gaps` lists every estimate.

- **Official figures (EDM-SA, 2024):** production by plant and month, sales by town,
  peaks, plant sizes, transformer capacity, losses, fuel, interruptions.
- **Mapped (OpenStreetMap contributors, ODbL):** substations and the routes of the
  225, 150 and 63 kV lines. Their lengths add up to the utility's totals within one
  per cent.
- **Estimated:** the 30 kV network inside Bamako, the size of single transformers and
  capacitor banks, machine data such as inertia, the water network.

`core/docs/assumptions.md` explains the choices, `core/docs/replacing_data.md` how to
put a better figure in.

## Checked against meters

One result can be held against a meter without having been fitted to it: the output
of the Kita solar plant. The model gets within one per cent of the year and within
about 17 % of single months. Hydro and imports are inputs, so their agreement proves
nothing. What the utility could not deliver in 2024 is its own estimate, and the
demand here is built on it.

## What ran and what did not

- **pandapower, pandapipes, PyPSA:** run on every change.
- **Modelica models:** compiled and run on every change with the small compiler rumoca,
  and compared with the same equations in Python. OpenModelica itself was not available.
- **Simscape Electrical:** run in MATLAB R2026a. Its results are kept in
  `simscape/data/matlab` and compared with the Python version on every change.
- **PowerFactory:** not run, for want of a licence. The file written for it is read back
  and compared with its source.
