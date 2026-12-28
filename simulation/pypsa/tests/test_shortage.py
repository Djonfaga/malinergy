"""The year with fuel against the year as it was."""

import pytest

from mali_energy.calibration import key_figure, monthly_production_gwh
from mali_pypsa.dispatch import check_results, monthly_balance
from mali_pypsa.network import build_network
from mali_pypsa.shortage import fuel_shortage


def test_the_engines_produce_what_they_produced(as_burnt):
    assert as_burnt.ok
    assert not check_results(as_burnt)
    assert as_burnt.by_carrier_gwh["thermal"] == pytest.approx(
        monthly_production_gwh("thermal").sum(), rel=0.001
    )


def test_no_month_burns_more_than_it_did(as_burnt):
    months = monthly_balance(as_burnt)["thermal"]
    assert (months <= monthly_production_gwh("thermal") + 0.01).all()


def test_the_missing_energy_is_close_to_what_the_utility_reports(result, as_burnt):
    """The report puts the undelivered energy at 1,699 GWh at the 15 kV feeders.

    The demand was derived from that figure, so this checks the way through the
    model and not the demand itself. Energy missing at the plants is larger by
    the losses that did not occur either.
    """
    shortage = fuel_shortage(result, as_burnt)
    reported = key_figure("grid_undelivered") / 1000.0
    assert shortage["missing_at_the_meters_gwh"] < reported < shortage["missing_at_the_plants_gwh"]


def test_fuel_alone_costs_more_than_the_electricity_earns(result, as_burnt):
    shortage = fuel_shortage(result, as_burnt)
    assert shortage["running_cost_fcfa_per_kwh_sold"] > shortage["price_fcfa_per_kwh"]
    assert shortage["extra_running_cost_billion_fcfa"] > shortage["extra_sales_billion_fcfa"]


def test_the_two_runs_cannot_be_swapped(result, as_burnt):
    with pytest.raises(ValueError, match="one run"):
        fuel_shortage(as_burnt, result)


def test_the_fuel_of_another_year_is_not_invented(catalog):
    with pytest.raises(ValueError, match="2024"):
        build_network(catalog, year=2023, step_hours=24, prefer_atlite=False, fuel_basis="as_burnt")


def test_an_unknown_fuel_basis_is_refused(catalog):
    with pytest.raises(ValueError, match="fuel_basis"):
        build_network(catalog, step_hours=24, prefer_atlite=False, fuel_basis="cheap")
