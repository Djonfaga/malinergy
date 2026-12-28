"""The cost table decides the whole dispatch, so its arithmetic is tested.

A marginal cost in this model is not a number read from a file: it is fuel
price divided by calorific value divided by electrical efficiency, plus upkeep.
Every one of those divisions has been got the wrong way round by someone, and a
heat rate inverted by mistake still produces a plausible-looking dollar figure.
"""

import pandas as pd
import pytest

from mali_pypsa.costs import (
    CONFIDENCE_LEVELS,
    REFERENCE_DIR,
    VALUE_OF_LOST_LOAD_USD_PER_MWH,
    cost_key,
    load_costs,
    load_interchange_costs,
    merit_order,
)


def test_every_row_carries_provenance():
    for cost in load_costs().values():
        assert cost.source, f"{cost.technology} has no source"
        assert cost.confidence in CONFIDENCE_LEVELS


def test_a_blank_source_is_refused(tmp_path):
    """A blank cell arrives as nan, and str(nan) is "nan", which is truthy.

    A guard written as `if not source` therefore waves through exactly the row
    it was written to stop, so the guard is tested against a real blank rather
    than against an empty string.
    """
    frame = pd.read_csv(REFERENCE_DIR / "costs.csv")
    frame.loc[frame["technology"] == "thermal_hfo", "source"] = None
    frame.to_csv(tmp_path / "costs.csv", index=False)
    with pytest.raises(ValueError, match="no source"):
        load_costs(tmp_path)


def test_an_unrecognised_confidence_is_refused(tmp_path):
    frame = pd.read_csv(REFERENCE_DIR / "costs.csv")
    frame.loc[frame["technology"] == "hydro", "confidence"] = "pretty sure"
    frame.to_csv(tmp_path / "costs.csv", index=False)
    with pytest.raises(ValueError, match="confidence"):
        load_costs(tmp_path)


def test_the_interchange_table_is_held_to_the_same_rule(tmp_path):
    """A zero price is a claim about settlement, not an absence of data."""
    frame = pd.read_csv(REFERENCE_DIR / "interchange_costs.csv")
    frame.loc[frame["link"] == "XC_SEN", "confidence"] = None
    frame.to_csv(tmp_path / "interchange_costs.csv", index=False)
    with pytest.raises(ValueError, match="confidence"):
        load_interchange_costs(tmp_path)


def test_the_fuel_prices_follow_from_the_bills_of_the_utility():
    """Two years of bills and litres give two prices."""
    from mali_energy.calibration import fuel_prices_fcfa_per_litre
    from mali_pypsa.costs import FCFA_PER_USD, KG_PER_LITRE

    prices, costs = fuel_prices_fcfa_per_litre(), load_costs()
    for fuel in ("diesel", "hfo"):
        per_tonne = prices[fuel] / KG_PER_LITRE[fuel] * 1000.0 / FCFA_PER_USD
        assert costs[f"thermal_{fuel}"].fuel_price_usd_per_t == pytest.approx(per_tonne, rel=0.002)


def test_the_efficiencies_are_the_measured_fuel_use():
    """207.4 and 198.0 grams per kilowatt hour on the grid in 2024."""
    from mali_energy.calibration import key_figure

    costs = load_costs()
    for fuel, item in (("diesel", "specific_diesel_grid"), ("hfo", "specific_heavy_fuel_grid")):
        cost = costs[f"thermal_{fuel}"]
        grams = 1000.0 / (cost.fuel_lhv_mwh_per_t * cost.electrical_efficiency)
        assert grams == pytest.approx(key_figure(item), rel=0.003)


def test_marginal_cost_is_fuel_through_the_heat_rate_plus_upkeep():
    cost = load_costs()["thermal_hfo"]
    expected = (
        cost.fuel_price_usd_per_t / cost.fuel_lhv_mwh_per_t / cost.electrical_efficiency
        + cost.vom_usd_per_mwh
    )
    assert cost.marginal_cost_usd_per_mwh == pytest.approx(expected)


def test_dividing_by_efficiency_raises_the_cost():
    """The direction of the heat-rate division, stated as a test."""
    cost = load_costs()["thermal_hfo"]
    assert cost.electrical_efficiency < 1.0
    assert cost.marginal_cost_usd_per_mwh > cost.fuel_cost_usd_per_mwh_th


def test_emissions_per_electrical_unit_exceed_emissions_per_thermal_unit():
    cost = load_costs()["thermal_hfo"]
    assert cost.co2_t_per_mwh_el > cost.co2_t_per_mwh_th


def test_heavy_fuel_oil_is_cheaper_than_diesel_per_unit_sent_out():
    costs = load_costs()
    assert (
        costs["thermal_hfo"].marginal_cost_usd_per_mwh
        < costs["thermal_diesel"].marginal_cost_usd_per_mwh
    )


def test_water_and_sun_have_no_fuel_cost():
    costs = load_costs()
    for technology in ("hydro", "solar"):
        assert costs[technology].fuel_cost_usd_per_mwh_th == 0.0
        assert costs[technology].co2_t_per_mwh_el == 0.0


def test_lost_load_is_priced_above_every_generator():
    worst = max(c.marginal_cost_usd_per_mwh for c in load_costs().values())
    imports = max(load_interchange_costs().values())
    assert max(worst, imports) < VALUE_OF_LOST_LOAD_USD_PER_MWH


def test_cost_key_separates_the_two_thermal_fuels():
    assert cost_key("thermal", "hfo") == "thermal_hfo"
    assert cost_key("thermal", "diesel") == "thermal_diesel"
    assert cost_key("hydro", "water") == "hydro"


def test_merit_order_is_sorted_and_puts_water_first():
    frame = merit_order()
    costs = frame["marginal_cost_usd_per_mwh"].tolist()
    assert costs == sorted(costs)
    assert frame.iloc[0]["technology"] in {"hydro", "solar"}


def test_senegalese_entitlement_energy_is_not_priced_as_a_purchase():
    """Mali's OMVS share is settled in energy, so it carries no tariff."""
    prices = load_interchange_costs()
    assert prices["XC_SEN"] == 0.0
    assert prices["XC_CIV"] > 0.0


def test_an_unknown_thermal_fuel_is_refused():
    """Falling through to distillate would price a gas plant as diesel."""
    assert cost_key("thermal", "hfo") == "thermal_hfo"
    with pytest.raises(KeyError, match="no cost row for thermal fuel"):
        cost_key("thermal", "gas")
