"""One summary of all studies, for people and for the website.

``collect_results`` reads the files the tools left behind and brings them into
one structure. ``simulation/results.json`` is that structure, read by the
website; ``simulation/RESULTS.md`` is the same content as a document. Neither
is edited by hand.
"""

from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path

import pandas as pd

from .findings import (
    COUPLING,
    FAULTS,
    FREQUENCY,
    HOSTING,
    HYDROGEN,
    INERTIA,
    LOADFLOW,
    MINIGRID,
    OUTAGES,
    PUMPS,
    SHORTAGE,
    SIMULATION_DIR,
    STRENGTH,
    WATER,
    YEAR,
    Results,
    collect,
)

SOLAR_MONTHS = "pypsa/results/solar_by_month.csv"
AS_BURNT = "pypsa/results/monthly_balance_as_burnt.csv"
WITH_FUEL = "pypsa/results/monthly_balance.csv"
TRACES = "openmodelica/results/frequency_traces.csv"
REFERENCE = "core/data/reference"
MODELICA_CHECK = "openmodelica/results/cross_check.json"
SIMSCAPE_CHECK = "simscape/results/comparison.json"

CASE_NAMES = {
    "dry_peak": "Evening peak, April",
    "wet_peak": "Evening peak, October",
    "solar_noon": "Midday, April",
    "night_min": "Quietest night, August",
}


def _records(frame: pd.DataFrame) -> list[dict]:
    """Rows as plain dictionaries, with empty cells as null."""
    return json.loads(frame.to_json(orient="records"))


def network(root: Path = SIMULATION_DIR) -> dict:
    """The stations, lines and plants on the map."""
    reference = Path(root) / REFERENCE
    buses = pd.read_csv(reference / "buses.csv")
    lines = pd.read_csv(reference / "lines.csv")
    plants = pd.read_csv(reference / "plants.csv")
    transformers = pd.read_csv(reference / "transformers.csv")

    # Busbars of one substation stand at one place and become one station.
    station_of: dict[str, str] = {}
    stations: dict[tuple[float, float], dict] = {}
    for bus in buses.itertuples():
        place = (round(bus.latitude, 3), round(bus.longitude, 3))
        name = bus.name.rsplit(" kV", 1)[0].rsplit(" ", 1)[0]
        station = stations.setdefault(
            place,
            {
                "id": f"S{len(stations) + 1:02d}",
                "name": name,
                "zone": bus.zone,
                "latitude": bus.latitude,
                "longitude": bus.longitude,
                "voltages_kv": [],
                "in_service": False,
                "position": "mapped" if bus.confidence == "measured" else "approximate",
            },
        )
        station["voltages_kv"].append(bus.vn_kv)
        station["in_service"] = station["in_service"] or bool(bus.in_service)
        if bus.confidence == "measured":
            station["position"] = "mapped"
        station_of[bus.id] = station["id"]
    for station in stations.values():
        station["voltages_kv"] = sorted(set(station["voltages_kv"]), reverse=True)

    rating = transformers[transformers.in_service].assign(
        mva=lambda t: t.sn_mva * t.parallel, station=lambda t: t.hv_bus.map(station_of)
    )
    for station in stations.values():
        station["transformers_mva"] = float(rating[rating.station == station["id"]].mva.sum())

    return {
        "stations": list(stations.values()),
        "lines": [
            {
                "id": line.id,
                "name": line.name,
                "from": station_of[line.from_bus],
                "to": station_of[line.to_bus],
                "voltage_kv": line.vn_kv,
                "circuits": int(line.circuits),
                "length_km": None if pd.isna(line.length_km) else float(line.length_km),
                "in_service": bool(line.in_service),
                "route": "mapped" if line.source == "osm" else "estimated",
            }
            for line in lines.itertuples()
        ],
        "plants": [
            {
                "id": plant.id,
                "name": plant.name,
                "technology": plant.technology,
                "fuel": plant.fuel,
                "capacity_mw": float(plant.capacity_mw),
                "mali_share": float(plant.mali_share),
                "latitude": float(plant.latitude),
                "longitude": float(plant.longitude),
                "station": station_of[plant.bus],
                "in_service": bool(plant.in_service),
            }
            for plant in plants.itertuples()
        ],
        "attribution": "Positions and routes: OpenStreetMap contributors, ODbL",
    }


def _traces(results: Results) -> list[dict]:
    """The frequency curves, ten points a second instead of a hundred."""
    frame = results.table(TRACES).rename(columns={"Unnamed: 0": "time_s"})
    frame = frame[frame.time_s <= 30.0].iloc[::10]
    return _records(frame.round(3))


def _checks(r: Results) -> dict:
    """Where a model exists twice, how far the two versions are apart."""
    modelica, simscape = r.record(MODELICA_CHECK), r.record(SIMSCAPE_CHECK)
    if modelica["status"] != "compared" or not simscape["agreement"]:
        raise ValueError("the two versions of a model disagree or were not compared")
    return {
        "modelica": {
            "compiler": modelica["compiler"],
            "cases": len(modelica["frequency"]),
            "largest_difference_hz": max(
                row["largest_difference_hz"] for row in modelica["frequency"]
            ),
        },
        "simscape": {"cases": simscape["cases"]},
    }


def collect_results(root: Path = SIMULATION_DIR) -> dict:
    """Everything the document and the website show, from the result files."""
    r = Results(root)
    findings, missing = collect(root)
    if missing:
        raise FileNotFoundError(
            "run the studies first (simulation/reproduce.sh); missing: " + "; ".join(missing)
        )
    year = r.table(YEAR)
    year["month"] = pd.to_datetime(year.timestamp).dt.month
    outages = r.table(OUTAGES).fillna({"worst_element": "", "vm_min_bus": ""})
    lines = pd.read_csv(Path(root) / REFERENCE / "lines.csv").set_index("id").name
    transformers = pd.read_csv(Path(root) / REFERENCE / "transformers.csv").set_index("id").name
    buses = pd.read_csv(Path(root) / REFERENCE / "buses.csv").set_index("id").name
    names = pd.concat([lines, transformers])
    outages["name"] = outages.outage.map(names)
    hosting = r.table(HOSTING)
    hosting["name"] = hosting.bus.map(buses)
    faults = r.table(FAULTS)
    faults["name"] = faults.bus.map(buses)
    cases = r.table(LOADFLOW)
    cases["vm_min_name"] = cases.vm_min_bus.map(buses)

    return {
        "year": 2024,
        "findings": [asdict(f) for f in findings],
        "cases": _records(
            cases[
                [
                    "case", "timestamp", "demand_mw", "generation_mw", "losses_mw", "losses_pct",
                    "vm_min_pu", "vm_min_name", "max_line_loading_pct", "max_trafo_loading_pct",
                    "violations", "reactive_shortfall_mvar",
                ]
            ]
        ),
        "months": _records(
            year[["month", "hydro_gwh", "solar_gwh", "import_gwh", "thermal_gwh", "losses_gwh",
                  "peak_mw"]].round(2)
        ),
        "months_as_burnt": _records(
            r.table(AS_BURNT)[["month", "hydro", "solar", "import", "thermal", "unserved"]].round(2)
        ),
        "shortage": _records(r.table(SHORTAGE))[0],
        "solar_by_month": _records(r.table(SOLAR_MONTHS)),
        "outages": _records(
            outages[["outage", "name", "element", "circuits_before", "status", "demand_lost_mw",
                     "vm_min_pu", "max_loading_pct"]]
        ),
        "hosting": _records(hosting[["name", "vn_kv", "zone", "hosting_capacity_mw",
                                     "binding_constraint"]]),
        "faults": _records(faults[["name", "vn_kv", "ikss_3ph_max_ka", "sk_max_mva"]].round(2)),
        "inertia": _records(r.table(INERTIA)),
        "frequency": _records(r.table(FREQUENCY)),
        "frequency_traces": _traces(r),
        "converters": _records(r.table(STRENGTH)[["plant", "bus", "vn_kv", "plant_mw", "sk_mva",
                                                  "scr", "strength"]]),
        "water": {
            "cases": _records(r.table(WATER)[["case", "production_m3_day", "electrical_power_kw",
                                              "specific_energy_kwh_m3", "deficient_nodes"]]),
            "pumps": _records(r.table(PUMPS)[["name", "rated_power_kw", "population_affected"]]),
            "flexibility": r.record(COUPLING)["flexibility"],
        },
        "hydrogen": r.record(HYDROGEN),
        "minigrid": _records(r.table(MINIGRID)),
        "checks": _checks(r),
        "network": network(root),
    }


def _table(headers: list[str], rows: list[list[object]]) -> list[str]:
    def text(value: object) -> str:
        if value is None:
            return "–"
        if isinstance(value, float):
            return f"{value:,.0f}" if abs(value) >= 100 else f"{value:,.3g}"
        return str(value)

    return [
        "| " + " | ".join(headers) + " |",
        "|" + "|".join("---" for _ in headers) + "|",
        *("| " + " | ".join(text(v) for v in row) + " |" for row in rows),
        "",
    ]


def results_document(data: dict) -> str:
    """The results as a document. Generated, so it cannot disagree with the files."""
    shortage = data["shortage"]
    lines = [
        "# Results",
        "",
        "<!-- Written by `mali-benchmark --sections results`. Do not edit by hand. -->",
        "",
        "All numbers come from the result files of the studies. The network and the demand rest",
        "on the 2024 annual report of the utility (EDM-SA) and on OpenStreetMap; what is",
        "measured, derived or estimated is written beside every row of the tables in",
        "`core/data`. A simulated number is not a measurement.",
        "",
        "## Findings",
        "",
        *_table(
            ["Area", "Finding", "Numbers", "Most sensitive to", "Kind"],
            [
                [f["area"], f["finding"], f["value"], f["sensitive_to"], f["confidence"]]
                for f in data["findings"]
            ],
        ),
        "*measured*: compared with a meter. *derived*: follows from official figures.",
        "*modelled*: depends on the network data, partly estimated. *illustrative*: an example",
        "with estimated inputs, not a statement about a real installation.",
        "",
        "## The year 2024",
        "",
        "Energy the grid would have needed, with fuel for the engines whenever they are asked",
        "for, in GWh per month. Every third hour, with a load flow at each step.",
        "",
        *_table(
            ["Month", "Hydro", "Solar", "Import", "Engines", "Losses before 15 kV", "Peak, MW"],
            [
                [m["month"], m["hydro_gwh"], m["solar_gwh"], m["import_gwh"], m["thermal_gwh"],
                 m["losses_gwh"], m["peak_mw"]]
                for m in data["months"]
            ],
        ),
        "The same year with the fuel that was really burnt. Hydro, imports and engines are held",
        "at what they delivered, so the last column is the energy that was missing at the plants.",
        "",
        *_table(
            ["Month", "Hydro", "Solar", "Import", "Engines", "Missing"],
            [
                [m["month"], m["hydro"], m["solar"], m["import"], m["thermal"], m["unserved"]]
                for m in data["months_as_burnt"]
            ],
        ),
        "| What serving everyone would have taken | |",
        "|---|---|",
        f"| Energy from the engines | {shortage['thermal_needed_gwh']:,.0f} GWh instead of "
        f"{shortage['thermal_produced_gwh']:,.0f} GWh |",
        f"| More heavy fuel oil | {shortage['extra_heavy_fuel_million_litres']:,.0f} million "
        "litres |",
        f"| More diesel | {shortage['extra_diesel_million_litres']:,.0f} million litres |",
        f"| More fuel and upkeep | {shortage['extra_running_cost_billion_fcfa']:,.0f} billion "
        "FCFA |",
        f"| More sales at the average price | {shortage['extra_sales_billion_fcfa']:,.0f} billion "
        "FCFA |",
        "",
        "Solar output of the Kita plant, GWh:",
        "",
        *_table(
            ["Month", "Computed", "Metered", "Difference, %"],
            [
                [m["month"], m["model_gwh"], m["measured_gwh"], m["deviation_pct"]]
                for m in data["solar_by_month"]
            ],
        ),
        "## Four typical hours",
        "",
        *_table(
            ["Hour", "Demand, MW", "Losses, %", "Lowest voltage, %", "At", "Busiest line, %",
             "Busiest transformer, %", "Limits broken", "Missing Mvar"],
            [
                [CASE_NAMES[c["case"]], c["demand_mw"], c["losses_pct"], 100 * c["vm_min_pu"],
                 c["vm_min_name"], c["max_line_loading_pct"], c["max_trafo_loading_pct"],
                 c["violations"], c["reactive_shortfall_mvar"]]
                for c in data["cases"]
            ],
        ),
        "## Loss of one line or transformer at the April peak",
        "",
        *_table(
            ["What fails", "Demand lost, MW", "Result"],
            [
                [o["name"], o["demand_lost_mw"], o["status"]]
                for o in data["outages"]
                if o["status"] != "secure"
            ],
        ),
        f"The other {sum(o['status'] == 'secure' for o in data['outages'])} outages have no "
        "consequence.",
        "",
        "## Frequency after a loss",
        "",
        *_table(
            ["Event", "Power lost, MW", "Fall, Hz/s", "Lowest, Hz", "Cut automatically, MW"],
            [
                [f["scenario"], f["trip_mw"], f["rocof_hz_s"], f"{f['nadir_hz']:.1f}",
                 f["shed_mw"]]
                for f in data["frequency"]
            ],
        ),
        "## Solar power each station can take",
        "",
        "In the quietest night hour, until a line, a transformer or a voltage reaches its limit.",
        "The search stops at 400 MW.",
        "",
        *_table(
            ["Station", "MW", "What limits it"],
            [
                [h["name"], h["hosting_capacity_mw"], h["binding_constraint"]]
                for h in data["hosting"]
            ],
        ),
        "## Grid strength at the solar plants",
        "",
        "Kita runs; the others are planned or under construction.",
        "",
        *_table(
            ["Plant", "MW", "Short-circuit power, MVA", "Ratio", "Grid"],
            [
                [c["plant"].replace("GEN_PV_", "").capitalize(), c["plant_mw"], c["sk_mva"],
                 c["scr"], c["strength"]]
                for c in data["converters"]
            ],
        ),
        "## Village with solar, battery and diesel",
        "",
        *_table(
            ["Design", "Solar, kW", "Battery, kWh", "Litres per kWh", "Solar lost, %",
             "Not served, %"],
            [
                [m["design"], m["pv_kw"], m["battery_kwh"], m["fuel_per_delivered_kwh"],
                 m["pv_curtailed_pct"], m["unserved_pct"]]
                for m in data["minigrid"]
            ],
        ),
        "## How the models were checked",
        "",
        "- **Dynamics.** The equations exist in Modelica and in Python. The Modelica files were",
        f"  compiled and run with {data['checks']['modelica']['compiler']}; in "
        f"{data['checks']['modelica']['cases']} cases the two frequency curves are never more",
        f"  than {data['checks']['modelica']['largest_difference_hz']} Hz apart. OpenModelica "
        "itself was not available.",
        "- **Solar inverters.** The Simscape Electrical model ran in MATLAB R2026a and agrees with",
        f"  the Python version in all {data['checks']['simscape']['cases']} cases, including the "
        "one where the plant loses its hold on",
        "  a weak grid.",
        "- **PowerFactory** was not run, for want of a licence. The network file written for it was",
        "  read back and compared with its source.",
        "",
    ]
    return "\n".join(lines)


def write_results(root: Path = SIMULATION_DIR) -> list[Path]:
    data = collect_results(root)
    document, record = Path(root) / "RESULTS.md", Path(root) / "results.json"
    document.write_text(results_document(data), encoding="utf-8", newline="\n")
    record.write_text(
        json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n"
    )
    return [document, record]
