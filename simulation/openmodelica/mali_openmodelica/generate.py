"""Generation of Modelica parameters and input profiles from the core dataset.

The dynamic models must describe the same system as the load flows. That is
achieved here rather than by hand: every frequency case is derived from an
operating point in ``build/mali_case.json``, and the inertia is summed over the
units that are actually synchronised in that dispatch.
"""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd

from mali_energy.config import BUILD_DIR
from mali_energy.exchange import load_exchange
from mali_energy.solar.pv import PlantDesign, plant_output

from .reference import FrequencyCase

#: Per-unit base used by every frequency case, so inertia constants compare.
S_BASE_MW = 500.0


def stored_energy_mws(
    exchange: dict, case_name: str, *, without: frozenset[str] = frozenset()
) -> tuple[float, dict[str, float]]:
    """Kinetic energy of the fleet synchronised at this operating point.

    A machine contributes its whole stored energy as soon as it is on the bars,
    whatever its output. Scaling inertia by loading — a common shortcut —
    understates the system's ability to ride through a trip at light load and
    overstates it at full load.

    ``without`` names busbars whose machines do not count, because they have
    lost contact with the rest of the system.
    """
    generators = {g["id"]: g for g in exchange["network"]["generators"]}
    setpoints = exchange["cases"][case_name]["generators"]
    contributions: dict[str, float] = {}
    total = 0.0
    for gen_id, setpoint in setpoints.items():
        record = generators[gen_id]
        if record["inertia_h_s"] <= 0 or setpoint["p_mw"] <= 0 or record["bus"] in without:
            continue
        energy = record["inertia_h_s"] * record["sn_mva"]
        contributions[gen_id] = round(energy, 1)
        total += energy
    return total, contributions


def cut_off_by(exchange: dict, line_id: str) -> frozenset[str]:
    """Busbars that lose contact with the capital when this line opens."""
    network = exchange["network"]
    neighbours: dict[str, set[str]] = {b["id"]: set() for b in network["buses"]}
    branches = [
        (line["from_bus"], line["to_bus"])
        for line in network["lines"]
        if line["in_service"] and line["id"] != line_id
    ] + [(t["hv_bus"], t["lv_bus"]) for t in network["transformers"] if t["in_service"]]
    for a, b in branches:
        neighbours[a].add(b)
        neighbours[b].add(a)

    loads = exchange["cases"]["dry_peak"]["loads"].values()
    start = max(loads, key=lambda load: load["p_mw"])["bus"]
    reached, waiting = {start}, [start]
    while waiting:
        for bus in neighbours[waiting.pop()]:
            if bus not in reached:
                reached.add(bus)
                waiting.append(bus)
    # A busbar that is not connected to anything today is not lost by an outage.
    connected = {bus for pair in branches for bus in pair}
    return frozenset(connected - reached)


def _net_infeed_mw(exchange: dict, case_name: str, buses: frozenset[str]) -> float:
    """Power a part of the network sends to the rest, losses left aside."""
    case = exchange["cases"][case_name]
    generators = {g["id"]: g for g in exchange["network"]["generators"]}
    links = {x["id"]: x["bus"] for x in exchange["network"]["interconnections"]}
    produced = sum(
        setpoint["p_mw"]
        for gen_id, setpoint in case["generators"].items()
        if generators[gen_id]["bus"] in buses
    )
    imported = sum(
        flow for link_id, flow in case["interchange_mw"].items() if links[link_id] in buses
    )
    consumed = sum(load["p_mw"] for load in case["loads"].values() if load["bus"] in buses)
    return produced + imported - consumed


def largest_corridor(exchange: dict, case_name: str) -> tuple[float, str, frozenset[str]]:
    """The single-circuit line whose loss takes the most power away.

    Returns the power, the line and the busbars that go with it.
    """
    worst: tuple[float, str, frozenset[str]] = (0.0, "", frozenset())
    for line in exchange["network"]["lines"]:
        if not line["in_service"] or line["circuits"] > 1:
            continue
        buses = cut_off_by(exchange, line["id"])
        if not buses:
            continue
        power = _net_infeed_mw(exchange, case_name, buses)
        if power > worst[0]:
            worst = (power, line["id"], buses)
    return worst


def largest_unit(exchange: dict, case_name: str) -> tuple[float, str]:
    """The machine whose trip takes the most power away."""
    generators = {g["id"]: g for g in exchange["network"]["generators"]}
    worst, name = 0.0, ""
    for gen_id, setpoint in exchange["cases"][case_name]["generators"].items():
        units = max(int(generators[gen_id]["units"]), 1)
        per_unit = setpoint["p_mw"] / units
        if per_unit > worst:
            worst, name = per_unit, f"{gen_id} (one of {units} units)"
    return round(worst, 2), name


def largest_infeed_mw(exchange: dict, case_name: str) -> tuple[float, str]:
    """The biggest single loss the system has to survive.

    A station is many units, so losing the station is not the design event;
    losing one machine is. A line that carries the output of several stations
    can be lost whole, and in Mali that is by far the largest number.
    """
    worst, name = largest_unit(exchange, case_name)
    corridor, line, _ = largest_corridor(exchange, case_name)
    if corridor > worst:
        worst, name = corridor, line
    for link_id, flow in exchange["cases"][case_name]["interchange_mw"].items():
        if flow > worst:
            worst, name = float(flow), link_id
    return round(worst, 2), name


def frequency_case(
    exchange: dict,
    case_name: str,
    *,
    trip_mw: float | None = None,
    solar_response: bool = False,
) -> FrequencyCase:
    """Build a balanced :class:`FrequencyCase` from an operating point.

    With ``trip_mw`` a machine of that size is lost and everything else stays
    connected. Without it the event is the loss of the largest corridor. The
    system that is left is then simulated: the stations behind the line appear
    as an infeed that stops, and their inertia is gone with them.
    """
    case = exchange["cases"][case_name]
    generators = {g["id"]: g for g in exchange["network"]["generators"]}
    corridor, _, behind = largest_corridor(exchange, case_name)
    if trip_mw is not None:
        corridor, behind = 0.0, frozenset()
    energy, _ = stored_energy_mws(exchange, case_name, without=behind)

    def output(technology: str) -> float:
        return sum(
            setpoint["p_mw"]
            for gen_id, setpoint in case["generators"].items()
            if generators[gen_id]["technology"] == technology
            and generators[gen_id]["bus"] not in behind
        )

    load_mw = sum(load["p_mw"] for load in case["loads"].values())
    behind_mw = sum(load["p_mw"] for load in case["loads"].values() if load["bus"] in behind)
    # The part of the demand of this case that is served, losses included.
    served = (case["balance"]["demand_mw"] - case["balance"]["unserved_mw"]) / load_mw
    demand_mw = served * (load_mw - behind_mw)
    links = {x["id"]: x["bus"] for x in exchange["network"]["interconnections"]}
    imports = corridor + sum(
        flow for link_id, flow in case["interchange_mw"].items() if links[link_id] not in behind
    )
    hydro, solar = output("hydro"), output("solar")
    # Thermal closes the balance. Taking it from the dispatch instead would
    # leave the case unbalanced at t = 0 by the loss allowance, and the
    # frequency would move before anything had tripped.
    thermal = demand_mw - hydro - solar - imports

    # Capacity synchronised and therefore available to the governors. Hydro is
    # limited by the river and the OMVS share at this time of year; thermal by
    # what is on the bars.
    hydro_capacity = sum(
        setpoint["available_mw"]
        for gen_id, setpoint in case["generators"].items()
        if generators[gen_id]["technology"] == "hydro"
        and setpoint["p_mw"] > 0
        and generators[gen_id]["bus"] not in behind
    )
    thermal_capacity = sum(
        generators[gen_id]["capacity_mw"]
        for gen_id, setpoint in case["generators"].items()
        if generators[gen_id]["technology"] == "thermal"
        and setpoint["p_mw"] > 0
        and generators[gen_id]["bus"] not in behind
    )

    return FrequencyCase(
        name=case_name,
        s_base_mw=S_BASE_MW,
        inertia_h_s=energy / S_BASE_MW,
        demand_mw=round(demand_mw, 2),
        hydro_mw=round(max(hydro, 0.0), 2),
        thermal_mw=round(max(thermal, 0.0), 2),
        solar_mw=round(max(solar, 0.0), 2),
        import_mw=round(imports, 2),
        hydro_capacity_mw=round(max(hydro_capacity, hydro), 2),
        thermal_capacity_mw=round(max(thermal_capacity, thermal), 2),
        trip_mw=round(trip_mw if trip_mw is not None else corridor, 2),
        solar_response=solar_response,
    )


def high_solar_case(
    exchange: dict,
    *,
    solar_mw: float = 250.0,
    base_case: str = "solar_noon",
    solar_response: bool = False,
) -> FrequencyCase:
    """A future midday with more photovoltaic capacity than exists today.

    Solar pushes the engines back megawatt for megawatt. When none of their output
    is left, the dam holds water back for the rest, so that the case is in balance
    before anything trips. The engines that carry the reserve of the hour stay on
    the bars and keep their inertia; the others are switched off and take theirs
    with them.
    """
    base = frequency_case(exchange, base_case)
    added = max(0.0, solar_mw - base.solar_mw)
    thermal = max(0.0, base.thermal_mw - added)
    displaced = base.thermal_mw - thermal
    hydro = max(0.0, base.hydro_mw - (added - displaced))
    left_over = added - displaced - (base.hydro_mw - hydro)
    if left_over > 0.1:
        raise ValueError(
            f"{solar_mw:.0f} MW of solar is {left_over:.0f} MW more than this hour can take"
        )

    _, _, behind = largest_corridor(exchange, base_case)
    energy, contributions = stored_energy_mws(exchange, base_case, without=behind)
    thermal_energy = sum(
        value for gen_id, value in contributions.items() if _is_thermal(exchange, gen_id)
    )
    capacity = base.thermal_capacity_mw - displaced
    switched_off = displaced / base.thermal_capacity_mw if base.thermal_capacity_mw > 0 else 0.0

    return replace(
        base,
        name=f"high_solar_{int(solar_mw)}mw" + ("_ffr" if solar_response else ""),
        solar_mw=round(solar_mw, 2),
        thermal_mw=round(thermal, 2),
        hydro_mw=round(hydro, 2),
        thermal_capacity_mw=round(capacity, 2),
        inertia_h_s=(energy - thermal_energy * switched_off) / S_BASE_MW,
        solar_response=solar_response,
    )


def _is_thermal(exchange: dict, gen_id: str) -> bool:
    for record in exchange["network"]["generators"]:
        if record["id"] == gen_id:
            return record["technology"] == "thermal"
    return False


def village_profiles(
    *,
    year: int = 2024,
    site: str = "Kita",
    latitude: float = 13.05,
    longitude: float = -9.49,
    station: str = "Kayes",
    peak_demand_kw: float = 120.0,
) -> pd.DataFrame:
    """Hourly irradiance and demand for a village, from the core models.

    Irradiance comes from the same photovoltaic model that feeds the load flow
    studies. The demand shape is a village one rather than a city one: almost
    no daytime load, a short productive-use period, and a sharp evening peak
    driven by lighting and television.
    """
    design = PlantDesign(
        name=site,
        dc_capacity_mw=0.001,
        ac_capacity_mw=0.001,
        latitude=latitude,
        longitude=longitude,
        station=station,
        apply_soiling=True,
    )
    result = plant_output(design, year)
    irradiance = (result.ac_mw / design.ac_capacity_mw).clip(0.0, 1.0)

    village_shape = np.array(
        [0.22, 0.18, 0.16, 0.16, 0.18, 0.28, 0.40, 0.45, 0.50, 0.55, 0.58, 0.60,
         0.58, 0.55, 0.52, 0.55, 0.68, 0.88, 1.00, 0.95, 0.75, 0.52, 0.35, 0.26]
    )
    load = np.array([village_shape[h] for h in irradiance.index.hour])

    return pd.DataFrame(
        {
            "irradiance_pu": irradiance.to_numpy(),
            "load_pu": load,
            "load_kw": load * peak_demand_kw,
        },
        index=irradiance.index,
    )


def modelica_parameters(case: FrequencyCase) -> dict[str, float | bool]:
    """The parameters of ``Systems.InterconnectedFrequency`` for one case, in watts."""
    # A machine group that gives nothing still needs a capacity above zero.
    capacity = {"hydro": case.hydro_capacity_mw, "thermal": case.thermal_capacity_mw}
    watts = {
        "Pdemand": case.demand_mw,
        "Phydro": case.hydro_mw,
        "Pthermal": case.thermal_mw,
        "Psolar": case.solar_mw,
        "Pimport": case.import_mw,
        "hydroCapacity": max(capacity["hydro"], 0.001),
        "thermalCapacity": max(capacity["thermal"], 0.001),
        "Ptrip": case.trip_mw,
    }
    return {
        "Sbase": case.s_base_mw * 1e6,
        "Hsys": round(case.inertia_h_s, 6),
        **{name: round(value * 1e6, 1) for name, value in watts.items()},
        "tTrip": case.trip_time_s,
        "solarProvidesResponse": case.solar_response,
    }


def _modelica_text(value: float | bool) -> str:
    return str(value).lower() if isinstance(value, bool) else repr(value)


def write_modelica_parameters(
    case: FrequencyCase, path: Path, *, model: str = "MaliEnergy.Systems.InterconnectedFrequency"
) -> Path:
    """Write a Modelica ``.mos`` script that runs one case with these parameters."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    overrides = ",".join(
        f"{name}={_modelica_text(value)}" for name, value in modelica_parameters(case).items()
    )
    script = f"""// Generated from build/mali_case.json - do not edit by hand.
loadModel(Modelica); getErrorString();
loadFile("MaliEnergy/package.mo"); getErrorString();
simulate({model},
  startTime=0, stopTime=60, numberOfIntervals=6000, tolerance=1e-8,
  simflags="-override {overrides}",
  fileNamePrefix="{case.name}");
getErrorString();
"""
    path.write_text(script, encoding="utf-8", newline="\n")
    return path


def study_cases(exchange: dict) -> dict[str, tuple[str, FrequencyCase]]:
    """The cases that exist as Modelica models, by class name, with a description."""
    unit, _ = largest_unit(exchange, "dry_peak")
    return {
        "EngineLostDrySeason": (
            "One engine lost at the evening peak in April",
            frequency_case(exchange, "dry_peak", trip_mw=unit),
        ),
        "WesternLineLostDrySeason": (
            "The line from the west lost at the evening peak in April",
            frequency_case(exchange, "dry_peak"),
        ),
        "WesternLineLostHighSolar": (
            "The line from the west lost at midday with 250 MW of solar plants",
            high_solar_case(exchange),
        ),
        "WesternLineLostSolarReserve": (
            "The same with solar plants that hold a tenth in reserve",
            high_solar_case(exchange, solar_response=True),
        ),
    }


def write_study_models(exchange: dict, folder: Path) -> list[Path]:
    """Write one Modelica model per case into ``MaliEnergy/Studies``."""
    folder = Path(folder)
    paths = []
    cases = study_cases(exchange)
    for name, (description, case) in cases.items():
        values = ",\n    ".join(
            f"{key} = {_modelica_text(value)}" for key, value in modelica_parameters(case).items()
        )
        path = folder / f"{name}.mo"
        path.write_text(
            f"""within MaliEnergy.Studies;
model {name}
  "{description}"
  // Written by mali_openmodelica.generate from build/mali_case.json.
  extends MaliEnergy.Systems.InterconnectedFrequency(
    {values});
  annotation (experiment(StopTime = 60, Interval = 0.01, Tolerance = 1e-8));
end {name};
""",
            encoding="utf-8",
            newline="\n",
        )
        paths.append(path)
    order = "\n".join([*cases, "VillageDay"]) + "\n"
    (folder / "package.order").write_text(order, encoding="utf-8", newline="\n")
    return paths


def write_village_profile_table(frame: pd.DataFrame, path: Path, *, days: int = 365) -> Path:
    """Write the Modelica CombiTimeTable file read by Studies.VillageDay."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = frame.head(days * 24)
    seconds = np.arange(len(rows)) * 3600.0
    lines = ["#1", f"double profiles({len(rows)},3)"]
    for t, irradiance, load in zip(
        seconds, rows["irradiance_pu"], rows["load_pu"], strict=True
    ):
        lines.append(f"{t:.1f} {irradiance:.6f} {load:.6f}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return path


def load_default_exchange() -> dict:
    path = BUILD_DIR / "mali_case.json"
    if not path.exists():
        raise FileNotFoundError(
            f"{path} not found. Run 'mali-energy build' in simulation/core first."
        )
    return load_exchange(path)
