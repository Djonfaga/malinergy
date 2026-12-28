"""What it would have taken to serve the whole of 2024.

Two runs of the same year differ in one thing. In the first the engines have
fuel whenever they are needed. In the second they produce, month by month, what
they produced in 2024. The difference between the two is the energy Malians did
not receive, the fuel that was missing, its price, and what the utility would
have earned by selling the electricity made from it.
"""

from __future__ import annotations

from mali_energy.calibration import demand_level, key_figure

from .costs import FCFA_PER_USD, KG_PER_LITRE, load_costs
from .dispatch import DispatchResult


def _litres(result: DispatchResult) -> dict[str, float]:
    """Million litres of each fuel behind a dispatch."""
    costs = load_costs()
    litres = dict.fromkeys(KG_PER_LITRE, 0.0)
    for spec in result.build.fleet:
        if spec.carrier != "thermal":
            continue
        cost = costs[f"thermal_{spec.fuel}"]
        kg_per_kwh = 1.0 / (cost.fuel_lhv_mwh_per_t * cost.electrical_efficiency)
        energy_gwh = float(result.generation_gwh.get(spec.name, 0.0))
        litres[spec.fuel] += energy_gwh * kg_per_kwh / KG_PER_LITRE[spec.fuel]
    return litres


def fuel_shortage(with_fuel: DispatchResult, as_burnt: DispatchResult) -> dict:
    """Compare the year with fuel and the year as it was."""
    if as_burnt.build.thermal_budget == {} or with_fuel.build.thermal_budget:
        raise ValueError("needs one run with fuel available and one with the fuel really burnt")
    needed = float(with_fuel.by_carrier_gwh["thermal"])
    produced = float(as_burnt.by_carrier_gwh["thermal"])
    missing_gwh = float(as_burnt.summary["unserved_gwh"] - with_fuel.summary["unserved_gwh"])
    sold_gwh = missing_gwh * (1.0 - demand_level().network_loss_fraction)
    before, after = _litres(as_burnt), _litres(with_fuel)
    running_cost = (
        (with_fuel.summary["operating_cost_musd"] - as_burnt.summary["operating_cost_musd"])
        * FCFA_PER_USD
        / 1000.0
    )
    price = key_figure("average_price")
    earned = sold_gwh * price / 1000.0
    return {
        "thermal_needed_gwh": round(needed, 0),
        "thermal_produced_gwh": round(produced, 0),
        "missing_at_the_plants_gwh": round(missing_gwh, 0),
        "missing_at_the_meters_gwh": round(sold_gwh, 0),
        "extra_diesel_million_litres": round(after["diesel"] - before["diesel"], 0),
        "extra_heavy_fuel_million_litres": round(after["hfo"] - before["hfo"], 0),
        "extra_running_cost_billion_fcfa": round(running_cost, 0),
        "extra_sales_billion_fcfa": round(earned, 0),
        "price_fcfa_per_kwh": price,
        "running_cost_fcfa_per_kwh_sold": round(1000.0 * running_cost / sold_gwh, 0),
    }
