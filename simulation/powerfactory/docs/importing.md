# Importing the project into PowerFactory

## 1. Build the canonical case

```bash
cd simulation/core
mali-energy build
```

## 2. Export and verify

```bash
cd simulation/powerfactory
mali-powerfactory --output build
```

This writes one `.dgs` file per typical hour and compares each with its source.

## 3. Import

In PowerFactory: **File → Import → DGS**, select `build/mali_dry_peak.dgs`,
and accept the target project name. The grid, the type library and the
operating point arrive together.

Repeat for the other three files if you want all four operating points as
separate projects, or import the first and use **Operation Scenarios** to
carry the other three dispatches against one network — which is the tidier
arrangement for a study and what a PowerFactory user would normally do.

## 4. Run the studies

The scripts in `mali_powerfactory/scripts/` run inside PowerFactory. Two ways:

**From the project.** Create a `ComPython` object, point it at the script, and
execute. This is the usual route and needs no environment setup.

**From outside.** Put the PowerFactory Python directory for your interpreter
version on `PYTHONPATH` so that `import powerfactory` resolves, then:

```bash
mali-powerfactory --run run_loadflow.py --case dry_peak --results results
```

| Script | What it does |
|---|---|
| `run_loadflow.py` | Balanced load flow on all four cases, with tap changers and shunt switching active. Writes voltages, flows, violations and a summary. |
| `run_shortcircuit.py` | IEC 60909, three-phase and single-phase, maximum and minimum, at every busbar. |
| `run_contingency.py` | N-1 over every in-service branch, using the built-in contingency object. |
| `run_rms.py` | Loss of the line from Manantali to Kita, for comparison with the Modelica frequency curve. |

## Two things to know

**Neighbouring countries are `PV`, not `SL`.** They deliver the agreed power and hold the
voltage. As balancing machines they would absorb every Malian shortage.

**`pgini` is the output of one machine.** PowerFactory multiplies it by `ngnum`. The check
compares the product with the case.
