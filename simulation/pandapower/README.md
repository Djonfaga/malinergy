# pandapower: the grid in steady state

Reads `core/build/mali_case.json`, builds the network and runs five studies. Results are
in [RESULTS.md](../RESULTS.md).

```bash
pip install -e simulation/core -e simulation/pandapower
cd simulation/pandapower
mali-pandapower --studies all                 # or: loadflow,n1,shortcircuit,year,hosting
pytest
```

| Study | What it does |
|---|---|
| `loadflow` | Voltages, flows and losses in four typical hours |
| `n1` | Takes out one line or transformer after the other and counts who is left without power |
| `shortcircuit` | Fault levels after IEC 60909, three-phase and to earth |
| `year` | A load flow every third hour of 2024 |
| `hosting` | How much solar power a station can take in the quietest night hour |

## What had to be added to the solver

All in `operations.py`, and all of it changes the answer:

1. **Voltage control.** Capacitors, tap changers and coils are switched step by step, as
   operators do. Left alone, the long 225 kV lines push the voltage far too high at
   night.
2. **Balanced dispatch.** Losses are only known after the load flow. The plants are
   adjusted until the balancing machine gives what it was planned to give, otherwise it
   silently covers a shortage.
3. **Missing reactive power as a number.** When the machines cannot hold the voltage the
   solver finds no solution. The study then lifts the limits and reports how many Mvar
   are missing.

## Good to know

- An outage can split the grid. Each part is balanced for itself: the plants in it run up
  to what they have, and demand beyond that is counted as lost.
- Machines below 20 MVA do not hold a voltage, and all others share one set-point; with
  two different ones, neighbouring stations push reactive power in circles.
- Neighbouring countries deliver the agreed power and hold the voltage. If they balanced
  the system, Côte d'Ivoire would absorb every Malian shortage.
- Loads take the same power at any voltage, which is the cautious assumption.
- No switchyard has data for its earthing. `earthing_review()` lists where the earth-fault
  results can therefore not be used.
