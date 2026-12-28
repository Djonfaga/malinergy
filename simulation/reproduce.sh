#!/usr/bin/env bash
# Run every study again, in the order they depend on each other, then all tests.
#
#   ./simulation/reproduce.sh            as published, about half an hour
#   ./simulation/reproduce.sh --quick    coarser steps in time, for a fast check
#
# PowerFactory and MATLAB need licences and are not started here. The last lines say
# how to run them.

set -euo pipefail

YEAR_STEP=3     # hours between two load flows of the year
COST_STEP=1     # hours per step of the cost model
if [[ "${1:-}" == "--quick" ]]; then
  YEAR_STEP=6
  COST_STEP=3
fi

cd "$(dirname "${BASH_SOURCE[0]}")"

step() { printf '\n\033[1m== %s\033[0m\n' "$1"; }

step "Shared data"
(cd core
 mali-energy validate
 mali-energy build
 mali-energy gaps | tail -3)

step "pandapower: load flows, outages, short circuits, the year, room for solar"
(cd pandapower && mali-pandapower --studies all --step-hours "$YEAR_STEP")
cp pandapower/results/shortcircuit_dry_peak.csv simscape/data/

step "pandapipes: water and hydrogen"
(cd pandapipes && mali-pandapipes --studies all)

step "Modelica: frequency after a loss, village grid"
(cd openmodelica && mali-openmodelica --studies all)

step "Inverters: strength of the grid, voltage dips"
(cd simscape && mali-simscape --studies all)

step "PowerFactory: write the file and check it"
(cd powerfactory && mali-powerfactory --output build)

step "PyPSA: cost and missing fuel"
(cd pypsa
 mali-pypsa solve --figures --step-hours "$COST_STEP"
 mali-pypsa shortage --step-hours "$COST_STEP"
 mali-pypsa compare --step-hours "$COST_STEP"
 mali-pypsa validate --step-hours "$COST_STEP")

step "All results together"
(cd benchmark && mali-benchmark --sections all --step-hours "$YEAR_STEP")

step "Tests"
pytest -q --import-mode=importlib {core,pandapower,pandapipes,openmodelica,simscape,powerfactory,pypsa,benchmark}/tests

step "With a licence"
cat <<'NOTE'
  MATLAB        matlab -batch "addpath('simulation/simscape/matlab'); mali.runStudies()"
  PowerFactory  simulation/powerfactory/docs/importing.md

  Afterwards: cd simulation/benchmark && mali-benchmark --sections compare
NOTE
