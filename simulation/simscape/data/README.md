# Inputs from other tools

- `shortcircuit_dry_peak.csv`: fault level at every busbar, calculated by
  `mali-pandapower --studies shortcircuit --case dry_peak`. Copy it from
  `pandapower/results/` when the network has changed.
- `matlab/`: results of the Simscape Electrical model, written by `mali.runStudies` in
  MATLAB R2026a.
