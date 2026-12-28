"""The model against the figures the utility published."""

import pandas as pd
import pytest

from mali_energy import calibration
from mali_energy.config import StudyConfig
from mali_energy.demand.allocation import ZONE_STATION, allocate_timeseries
from mali_energy.grid.catalog import load_catalog
from mali_energy.solar.pv import design_from_generator, plant_output


@pytest.fixture(scope="module")
def catalog():
    return load_catalog()


def test_derived_tables_are_up_to_date():
    assert calibration.differences() == []


def test_official_extracts_add_up_to_the_report():
    monthly = calibration.official("edm_monthly_2024")
    assert monthly["total"].sum() == pytest.approx(1_703_130.73, abs=1.0)
    assert monthly[list(calibration.MONTHS)].to_numpy().sum() == pytest.approx(1_703_130.73, abs=1.0)
    yearly = calibration.official("edm_production_2020_2024")
    for year in range(2020, 2025):
        assert yearly[f"mwh_{year}"].sum() == pytest.approx(
            calibration.key_figure("grid_gross_production", year), abs=1.0
        )
    sales = calibration.official("edm_sales_2020_2024")
    grid = sales[sales["network"] == "grid"]
    for year in range(2020, 2025):
        assert grid[f"kwh_{year}"].sum() / 1000 == pytest.approx(
            calibration.key_figure("grid_sold", year), abs=0.01
        )


def test_capacity_adds_up_to_the_report():
    # The report counts solar separately, in megawatts of panels.
    capacity = calibration.official("edm_capacity_2020_2024").set_index("plant").drop("KITA_SOLAR")
    totals = {2020: 670.22, 2021: 663.22, 2022: 725.82, 2023: 755.82, 2024: 739.82}
    for year, total in totals.items():
        assert capacity[f"mw_{year}"].sum() == pytest.approx(total, abs=0.02), year


def test_hydro_reproduces_the_year_it_was_derived_from(catalog):
    produced = 0.0
    for plant in calibration.HYDRO:
        generator = catalog.generators[plant]
        share = generator.capacity_mw * generator.mali_share
        for month in range(1, 13):
            hours = pd.Period(f"2024-{month:02d}").days_in_month * 24
            produced += share * catalog.hydro_availability[plant][month] * hours / 1000.0
    assert produced == pytest.approx(calibration.monthly_production_gwh("hydro").sum(), rel=0.002)


def test_loads_carry_the_official_sales(catalog):
    assert sum(load.weight for load in catalog.loads.values()) == pytest.approx(1.0, abs=1e-3)
    bamako = sum(
        catalog.loads[name].weight for name in calibration.BAMAKO_STATIONS.values()
    )
    # The capital bought 76 % of the electricity of the interconnected grid.
    assert 0.74 < bamako < 0.80


def test_demand_level_matches_delivered_plus_undelivered_energy(catalog):
    level = calibration.demand_level()
    config = StudyConfig()
    assert level.distribution_demand_gwh == pytest.approx(3213.1, abs=0.1)
    assert level.network_loss_fraction == pytest.approx(config.network_loss_fraction, abs=0.001)
    assert config.peak_to_average_ratio == pytest.approx(calibration.peak_to_average(), abs=0.01)
    _, summary = allocate_timeseries(catalog, config)
    required = summary["network_entry_energy_gwh"] / (1.0 - config.transmission_loss_fraction)
    assert required == pytest.approx(level.generation_required_gwh, rel=0.01)


def test_solar_model_meets_the_measured_output_of_kita(catalog):
    """The one real check: nothing in the solar model was fitted to this."""
    plant = catalog.generators["GEN_PV_KITA"]
    station = ZONE_STATION[catalog.buses[plant.bus].zone]
    power = plant_output(design_from_generator(plant, station=station), 2024).ac_mw
    monthly = power.groupby(power.index.month).sum() / 1000.0
    measured = calibration.monthly_production_gwh("solar")
    assert monthly.sum() == pytest.approx(measured.sum(), rel=0.05)
    assert ((monthly - measured) / measured).abs().max() < 0.30


def test_the_two_fuel_prices_reproduce_both_bills():
    """246.9 billion FCFA in 2023 and 110.2 billion in 2024."""
    prices = calibration.fuel_prices_fcfa_per_litre()
    for year in (2023, 2024):
        diesel = calibration.key_figure("diesel_grid", year) + calibration.key_figure(
            "fuel_isolated", year
        )
        heavy = calibration.key_figure("heavy_fuel_grid", year)
        bill = diesel * prices["diesel"] + heavy * prices["hfo"]
        assert bill == pytest.approx(1000.0 * calibration.key_figure("fuel_purchases", year))
    assert prices["hfo"] < prices["diesel"]
