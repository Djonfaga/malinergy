"""Converter studies for the Malian photovoltaic fleet.

The plant exists twice: as a Simscape Electrical model in ``matlab/`` and in Python
here. The tables come from the Python version, which needs no licence; the results of
the Simscape model are kept in ``data/matlab`` and compared with them.
"""

from .grid_strength import ConnectionPoint, connection_points, strength_table
from .matlab import compare_results, matlab_available, run_matlab_studies
from .reference import InverterDesign, simulate_inverter, stability_sweep
from .studies import (
    converter_limit_study,
    grid_strength_study,
    step_response_study,
    strength_sweep,
    voltage_dip_study,
    weak_grid_comparison,
)

__version__ = "1.0.0"
__all__ = [
    "ConnectionPoint",
    "InverterDesign",
    "compare_results",
    "connection_points",
    "converter_limit_study",
    "grid_strength_study",
    "matlab_available",
    "run_matlab_studies",
    "simulate_inverter",
    "stability_sweep",
    "step_response_study",
    "strength_sweep",
    "strength_table",
    "voltage_dip_study",
    "weak_grid_comparison",
]
