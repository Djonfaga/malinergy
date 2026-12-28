"""The dynamic studies, and the comparison of the two versions of the equations."""

from __future__ import annotations

import numpy as np
import pandas as pd

from .driver import compiler, simulate
from .generate import (
    frequency_case,
    high_solar_case,
    largest_infeed_mw,
    largest_unit,
    load_default_exchange,
    stored_energy_mws,
    study_cases,
    village_profiles,
)
from .reference import FrequencyCase, MinigridDesign, simulate_frequency, simulate_minigrid


def inertia_report(exchange: dict | None = None) -> pd.DataFrame:
    """Stored kinetic energy at each operating point, and what sets it."""
    exchange = exchange or load_default_exchange()
    rows = []
    for case_name in exchange["cases"]:
        energy, contributions = stored_energy_mws(exchange, case_name)
        trip, source = largest_infeed_mw(exchange, case_name)
        case = frequency_case(exchange, case_name)
        balance = exchange["cases"][case_name]["balance"]
        demand_mw = balance["demand_mw"] - balance["unserved_mw"]
        rows.append(
            {
                "case": case_name,
                "stored_energy_mws": round(energy, 0),
                "demand_mw": round(demand_mw, 1),
                "inertia_seconds_of_demand": round(energy / max(demand_mw, 1e-9), 2),
                "largest_infeed_mw": trip,
                "largest_infeed": source,
                "primary_reserve_left_mw": round(case.primary_reserve_mw, 1),
                "stored_energy_left_mws": round(case.stored_energy_mws, 0),
                "stations": len(contributions),
            }
        )
    return pd.DataFrame(rows)


def frequency_scenarios(exchange: dict | None = None) -> pd.DataFrame:
    """Every frequency experiment, with the tool that produced each row named."""
    exchange = exchange or load_default_exchange()
    unit, _ = largest_unit(exchange, "dry_peak")
    station = max(
        setpoint["p_mw"] for setpoint in exchange["cases"]["dry_peak"]["generators"].values()
    )
    scenarios: list[tuple[str, FrequencyCase]] = [
        ("one engine lost, dry-season peak", frequency_case(exchange, "dry_peak", trip_mw=unit)),
        (
            "largest power station lost, dry-season peak",
            frequency_case(exchange, "dry_peak", trip_mw=station),
        ),
        ("western line lost, dry-season peak", frequency_case(exchange, "dry_peak")),
        ("western line lost, wet-season peak", frequency_case(exchange, "wet_peak")),
        ("western line lost, midday", frequency_case(exchange, "solar_noon")),
        ("western line lost, midday with 250 MW of solar", high_solar_case(exchange)),
        (
            "the same, solar plants help to hold the frequency",
            high_solar_case(exchange, solar_response=True),
        ),
    ]

    rows = []
    for label, case in scenarios:
        result = simulate_frequency(case)
        row = {"scenario": label, "demand_mw": case.demand_mw, **result.metrics}
        row["tool"] = "scipy reference"
        rows.append(row)

    frame = pd.DataFrame(rows)
    keep = [
        "scenario", "tool", "demand_mw", "stored_energy_mws", "primary_reserve_mw", "trip_mw",
        "rocof_hz_s", "nadir_hz", "nadir_time_s", "settled_hz", "shed_mw", "collapsed",
    ]
    return frame[[c for c in keep if c in frame.columns]]


VILLAGE_DAYS = 3

VILLAGE_CHECK = """model VillageCheck "A few days of the village, hour by hour"
  parameter Real sun[{hours}] = {{{sun}}};
  parameter Real use[{hours}] = {{{use}}};
  MaliEnergy.Systems.VillageMinigrid village;
  discrete Integer hour(start = 1, fixed = true);
equation
  when sample(3600, 3600) then
    hour = min({hours}, pre(hour) + 1);
  end when;
  village.irradiance = sun[hour];
  village.loadShape = use[hour];
end VillageCheck;
"""


def cross_check(exchange: dict | None = None) -> dict:
    """Run the Modelica models and compare them with the Python version.

    Without a compiler nothing can be compared, and the result says so instead of
    implying agreement.
    """
    exchange = exchange or load_default_exchange()
    tool = compiler()
    if tool is None:
        return {
            "status": "not compared",
            "note": "no Modelica compiler here: install OpenModelica, or pip install rumoca",
        }

    rows = []
    for name, (_, case) in study_cases(exchange).items():
        run = simulate(f"MaliEnergy.Studies.{name}")
        if not run.ok or run.frame is None:
            return {"status": "failed", "compiler": tool, "model": name, "note": run.message}
        reference = simulate_frequency(case)
        modelica = np.interp(reference.time_s, run.frame.index, run.frame["grid.f"])
        rows.append(
            {
                "model": name,
                "largest_difference_hz": round(
                    float(np.abs(modelica - reference.frequency_hz).max()), 4
                ),
                "cut_modelica": round(float(run.frame["demand.shed"].iloc[-1]), 4),
                "cut_python": reference.metrics["shed_fraction"],
            }
        )
    return {
        "status": "compared",
        "compiler": tool,
        "frequency": rows,
        "village": _cross_check_village(),
    }


def _cross_check_village(first_hour: int = 2400) -> dict:
    hours = 24 * VILLAGE_DAYS
    part = village_profiles().iloc[first_hour : first_hour + hours]
    sun, use = part["irradiance_pu"].round(6), part["load_pu"].round(6)
    source = VILLAGE_CHECK.format(
        hours=hours, sun=", ".join(map(str, sun)), use=", ".join(map(str, use))
    )
    seconds = hours * 3600.0
    run = simulate("VillageCheck", source=source, stop_time=seconds, intervals=hours * 60)
    if not run.ok or run.frame is None:
        return {"status": "failed", "note": run.message}
    reference = simulate_minigrid(MinigridDesign(), sun.to_numpy(), use.to_numpy())
    last = run.frame.iloc[-1]
    return {
        "days": VILLAGE_DAYS,
        "fuel_litres_modelica": round(float(last["village.genset.fuelLitres"]), 1),
        "fuel_litres_python": reference["fuel_litres"],
        "engine_hours_modelica": round(float(last["village.genset.runHours"]), 1),
        "engine_hours_python": reference["diesel_hours"],
    }


def minigrid_study(
    *,
    year: int = 2024,
    site: str = "Kita",
    peak_demand_kw: float = 120.0,
    designs: list[MinigridDesign] | None = None,
) -> pd.DataFrame:
    """Compare mini-grid designs over a full year of real irradiance."""
    profiles = village_profiles(year=year, site=site, peak_demand_kw=peak_demand_kw)
    irradiance = profiles["irradiance_pu"].to_numpy()
    load = profiles["load_pu"].to_numpy()

    designs = designs or [
        MinigridDesign(name="diesel only", pv_kw=0.0, battery_kw=0.0, battery_kwh=0.0,
                       diesel_kw=150.0, peak_demand_kw=peak_demand_kw,
                       soc_start_diesel=1.0, soc_stop_diesel=1.0),
        MinigridDesign(name="solar and diesel, no battery", pv_kw=150.0, battery_kw=0.0,
                       battery_kwh=0.0, diesel_kw=120.0, peak_demand_kw=peak_demand_kw,
                       soc_start_diesel=1.0, soc_stop_diesel=1.0),
        # The diesel set here is deliberately smaller than the village peak, to
        # show what that costs: when the battery empties during the evening
        # peak there is nothing left to cover the difference.
        MinigridDesign(name="solar, battery and diesel", pv_kw=150.0, battery_kw=80.0,
                       battery_kwh=320.0, diesel_kw=100.0, peak_demand_kw=peak_demand_kw),
        MinigridDesign(name="solar, battery, diesel sized to peak", pv_kw=150.0,
                       battery_kw=80.0, battery_kwh=320.0, diesel_kw=130.0,
                       peak_demand_kw=peak_demand_kw),
        MinigridDesign(name="solar heavy, large battery", pv_kw=250.0, battery_kw=120.0,
                       battery_kwh=700.0, diesel_kw=80.0, peak_demand_kw=peak_demand_kw),
    ]

    rows = []
    for design in designs:
        outcome = simulate_minigrid(design, irradiance, load, step_hours=1.0)
        outcome.pop("soc_trace", None)
        outcome.pop("diesel_trace", None)
        outcome["pv_kw"] = design.pv_kw
        outcome["battery_kwh"] = design.battery_kwh
        outcome["diesel_kw"] = design.diesel_kw
        rows.append(outcome)

    frame = pd.DataFrame(rows)
    order = [
        "design", "pv_kw", "battery_kwh", "diesel_kw", "served_kwh", "unserved_pct",
        "diesel_share_pct", "diesel_hours", "diesel_starts", "fuel_litres",
        "fuel_per_delivered_kwh", "pv_curtailed_pct",
    ]
    return frame[[c for c in order if c in frame.columns]]
