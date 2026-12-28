# pandapipes: water and hydrogen

Two questions where energy leaves the wires. Results are in
[RESULTS.md](../RESULTS.md).

```bash
pip install -e simulation/core -e simulation/pandapipes
cd simulation/pandapipes
mali-pandapipes --studies all
pytest
```

**Bamako's water supply** as a load on the grid: 23 nodes, 14 mains, 6 pumping stations.
How much power it takes, what fails when a station stops, and how much of the pumping can
be moved away from the evening peak by filling the reservoirs earlier.

**Hydrogen** made from solar power in Ségou and sent to Bamako through a pipe, compared
with sending the electricity over the line that exists.

> The water network is an estimate, built from published totals and the terrain. Its
> results are an example of what can be calculated, not a statement about the real
> network. SOMAGEP and SOMAPEP have the data that would change that.

## Good to know

- A pump beside an open pipe is a short circuit: the water runs back through the pipe. The
  loader refuses such a network.
- One waterworks has to follow the demand. If all of them have a fixed output and all
  districts a fixed use, the equations have no solution.
- A district without any source has no pressure at all, and the solver returns "not a
  number", which passes every comparison unnoticed. It is counted as unserved.
