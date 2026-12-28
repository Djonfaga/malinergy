"""What the study found, with the numbers read from the result files.

A finding whose number was typed into a text goes stale the first time the
data improve, and nobody notices. So no number is written here: every entry
reads the file its tool left behind, and an entry whose file is missing is
left out and reported as missing.

Each finding also names the assumption it is most sensitive to, because a
finding whose sensitivity is not stated is an assertion.
"""

from __future__ import annotations

import json
from collections.abc import Callable
from dataclasses import asdict, dataclass, field
from pathlib import Path

import pandas as pd

SIMULATION_DIR = Path(__file__).resolve().parents[2]


@dataclass
class Finding:
    key: str
    area: str
    finding: str
    value: str
    tool: str
    evidence: str
    sensitive_to: str
    confidence: str        # measured | derived | modelled | illustrative
    numbers: dict[str, float] = field(default_factory=dict)


class Results:
    """Reads the result files of the tools, once each."""

    def __init__(self, root: Path = SIMULATION_DIR) -> None:
        self.root = Path(root)
        self._cache: dict[str, object] = {}

    def table(self, path: str) -> pd.DataFrame:
        if path not in self._cache:
            self._cache[path] = pd.read_csv(self.root / path)
        return self._cache[path].copy()

    def record(self, path: str) -> dict:
        if path not in self._cache:
            self._cache[path] = json.loads((self.root / path).read_text(encoding="utf-8"))
        return self._cache[path]


LOADFLOW = "pandapower/results/loadflow_summary.csv"
OUTAGES = "pandapower/results/n1_dry_peak.csv"
FAULTS = "pandapower/results/shortcircuit_dry_peak.csv"
HOSTING = "pandapower/results/hosting_capacity.csv"
YEAR = "pandapower/results/annual_monthly.csv"
SHORTAGE = "pypsa/results/fuel_shortage.csv"
VALIDATION = "pypsa/results/validation.csv"
INERTIA = "openmodelica/results/inertia.csv"
FREQUENCY = "openmodelica/results/frequency_scenarios.csv"
MINIGRID = "openmodelica/results/minigrid.csv"
STRENGTH = "simscape/results/grid_strength.csv"
WATER = "pandapipes/results/water_cases.csv"
PUMPS = "pandapipes/results/water_pump_outages.csv"
COUPLING = "pandapipes/results/water_coupling.json"
HYDROGEN = "pandapipes/results/hydrogen_scenario.json"


def _case(results: Results, name: str) -> pd.Series:
    return results.table(LOADFLOW).set_index("case").loc[name]


def _scenario(results: Results, name: str) -> pd.Series:
    return results.table(FREQUENCY).set_index("scenario").loc[name]


def _fuel(r: Results) -> Finding:
    row = r.table(SHORTAGE).iloc[0]
    return Finding(
        "fuel_not_machines", "Supply",
        "In 2024 the machines were sufficient, the fuel was not",
        f"serving everyone needed {row.thermal_needed_gwh:,.0f} GWh from the engines; "
        f"they produced {row.thermal_produced_gwh:,.0f} GWh",
        "PyPSA", SHORTAGE,
        "the undelivered energy the utility reports, 1 699 GWh, from which the demand is derived",
        "derived",
        {"needed_gwh": row.thermal_needed_gwh, "produced_gwh": row.thermal_produced_gwh},
    )


def _money(r: Results) -> Finding:
    row = r.table(SHORTAGE).iloc[0]
    return Finding(
        "fuel_costs_more_than_sales", "Supply",
        "Every kilowatt hour made from oil loses money before anything else is paid",
        f"fuel and upkeep cost {row.running_cost_fcfa_per_kwh_sold:,.0f} FCFA per kilowatt hour "
        f"sold, the average price is {row.price_fcfa_per_kwh:,.0f}; serving everyone would have "
        f"cost {row.extra_running_cost_billion_fcfa:,.0f} billion more and earned "
        f"{row.extra_sales_billion_fcfa:,.0f} billion more",
        "PyPSA", SHORTAGE,
        "fuel prices solved from two yearly fuel bills",
        "derived",
        {
            "cost_per_kwh": row.running_cost_fcfa_per_kwh_sold,
            "price_per_kwh": row.price_fcfa_per_kwh,
            "extra_cost_billion": row.extra_running_cost_billion_fcfa,
            "extra_sales_billion": row.extra_sales_billion_fcfa,
        },
    )


def _solar(r: Results) -> Finding:
    row = r.table(VALIDATION).set_index("quantity").loc["solar"]
    return Finding(
        "solar_model_checked", "Supply",
        "The solar model meets the meters of Kita without having been fitted",
        f"{row.model_gwh:,.1f} GWh computed, {row.reference_gwh:,.1f} GWh metered in 2024",
        "PyPSA", VALIDATION,
        "typical instead of actual clouds: single months are off by up to 17 %",
        "measured",
        {"model_gwh": row.model_gwh, "metered_gwh": row.reference_gwh},
    )


def _losses(r: Results) -> Finding:
    dry, wet = _case(r, "dry_peak"), _case(r, "wet_peak")
    return Finding(
        "losses", "Transmission",
        "Power from the western dams costs more to transport",
        f"losses before the 15 kV network rise from {dry.losses_pct:.1f} % at the dry-season "
        f"peak to {wet.losses_pct:.1f} % when the dams run",
        "pandapower", LOADFLOW,
        "the share of each plant in the demand",
        "modelled",
        {"dry_pct": dry.losses_pct, "wet_pct": wet.losses_pct},
    )


def _reactive(r: Results) -> Finding:
    wet = _case(r, "wet_peak")
    return Finding(
        "reactive", "Transmission",
        "Bamako lacks voltage support when the dams run and the engines stand still",
        f"{wet.reactive_shortfall_mvar:,.0f} Mvar are missing at the wet-season peak",
        "pandapower", LOADFLOW,
        "the size of the capacitor banks, which is estimated",
        "modelled",
        {"mvar": wet.reactive_shortfall_mvar},
    )


def _voltage(r: Results) -> Finding:
    cases = r.table(LOADFLOW)
    worst = cases.loc[cases.vm_min_pu.idxmin()]
    return Finding(
        "voltage", "Transmission",
        "The end of the long 30 kV line at Koulikoro gets too little voltage",
        f"{100 * worst.vm_min_pu:.0f} % of the nominal voltage at the dry-season peak",
        "pandapower", LOADFLOW,
        "the load of Koulikoro, derived from yearly sales",
        "modelled",
        {"vm_pct": 100 * worst.vm_min_pu},
    )


def _west(r: Results) -> Finding:
    table = r.table(OUTAGES)
    worst = table.loc[table.demand_lost_mw.idxmax()]
    demand = _case(r, "dry_peak").demand_mw
    share = 100.0 * worst.demand_lost_mw / demand
    return Finding(
        "one_line", "Security",
        "One single line carries the west of the country to the capital",
        f"without the line from Manantali to Kita {worst.demand_lost_mw:,.0f} MW cannot be "
        f"served, {share:.0f} % of the demand at the peak",
        "pandapower", OUTAGES,
        "no second circuit exists; the mapped route shows one",
        "derived",
        {"lost_mw": worst.demand_lost_mw, "share_pct": share},
    )


def _secure(r: Results) -> Finding:
    table = r.table(OUTAGES)
    counts = table.status.value_counts()
    return Finding(
        "outages", "Security",
        "Fewer than half of the single outages pass without consequences",
        f"of {len(table)} lines and transformers, {counts.get('secure', 0)} can fail unnoticed, "
        f"{counts.get('load lost', 0)} cut customers off, {counts.get('violated', 0)} overload "
        f"something else and {counts.get('non-convergent', 0)} leaves no stable state",
        "pandapower", OUTAGES,
        "the number of transformers in each substation, which is partly estimated",
        "modelled",
        {
            "total": len(table),
            "secure": int(counts.get("secure", 0)),
            "load_lost": int(counts.get("load lost", 0)),
            "violated": int(counts.get("violated", 0)),
        },
    )


def _frequency(r: Results) -> Finding:
    dry = _scenario(r, "western line lost, dry-season peak")
    wet = _scenario(r, "western line lost, wet-season peak")
    return Finding(
        "frequency", "Dynamics",
        "Losing the western line brings the grid close to a collapse",
        f"the frequency falls by {abs(dry.rocof_hz_s):.1f} to {abs(wet.rocof_hz_s):.1f} Hz per "
        f"second and only automatic cuts of {dry.shed_mw:,.0f} to {wet.shed_mw:,.0f} MW stop it "
        f"at {wet.nadir_hz:.1f} to {dry.nadir_hz:.1f} Hz",
        "OpenModelica (Python reference)", FREQUENCY,
        "the inertia of the engines and the settings of the relays, both estimated",
        "modelled",
        {
            "rocof_dry": abs(dry.rocof_hz_s), "rocof_wet": abs(wet.rocof_hz_s),
            "shed_dry_mw": dry.shed_mw, "shed_wet_mw": wet.shed_mw,
            "nadir_dry_hz": dry.nadir_hz, "nadir_wet_hz": wet.nadir_hz,
        },
    )


def _solar_response(r: Results) -> Finding:
    without = _scenario(r, "western line lost, midday with 250 MW of solar")
    helped = _scenario(r, "the same, solar plants help to hold the frequency")
    return Finding(
        "solar_response", "Dynamics",
        "Solar plants that keep a tenth in reserve can catch part of such a fall",
        f"with 250 MW of solar near Bamako the automatic cuts shrink from "
        f"{without.shed_mw:,.0f} to {helped.shed_mw:,.0f} MW",
        "OpenModelica (Python reference)", FREQUENCY,
        "the reserve of 10 % and the speed of the inverters",
        "modelled",
        {"shed_without_mw": without.shed_mw, "shed_with_mw": helped.shed_mw},
    )


def _hosting(r: Results) -> Finding:
    table = r.table(HOSTING).set_index("bus").hosting_capacity_mw
    return Finding(
        "hosting", "Solar",
        "Where a solar plant can connect depends on the voltage level",
        f"the 225 kV station of Kodialani takes about {table['BUS_KODIALANI_225']:,.0f} MW, "
        f"Sikasso {table['BUS_SIKASSO_225']:,.0f} MW at 225 kV and only "
        f"{table['BUS_SIKASSO_33']:,.0f} MW at 33 kV",
        "pandapower", HOSTING,
        "the ratings of the transformers, partly estimated, and the quietest night as test case",
        "modelled",
        {
            "kodialani_225_mw": table["BUS_KODIALANI_225"],
            "sikasso_225_mw": table["BUS_SIKASSO_225"],
            "sikasso_33_mw": table["BUS_SIKASSO_33"],
        },
    )


def _strength(r: Results) -> Finding:
    table = r.table(STRENGTH).set_index("plant")
    kita, weakest = table.loc["GEN_PV_KITA"], table.iloc[0]
    return Finding(
        "strength", "Solar",
        "The planned plants of Sikasso and Ségou would meet a weak grid",
        f"short-circuit ratio {weakest.scr:.1f} at the weakest of them against "
        f"{kita.scr:.1f} at Kita, which runs without trouble; below 3 the control becomes difficult",
        "Simscape Electrical (Python reference)", STRENGTH,
        "the fault levels, which follow from the line and transformer data",
        "modelled",
        {"kita_scr": kita.scr, "weakest_scr": weakest.scr},
    )


def _water(r: Results) -> Finding:
    average = r.table(WATER).set_index("case").loc["average"]
    coupling = r.record(COUPLING)["flexibility"]
    return Finding(
        "water", "Water",
        "Bamako's reservoirs can move pumping away from the evening peak",
        f"pumping takes {average.electrical_power_kw / 1000:.1f} MW, "
        f"{average.specific_energy_kwh_m3:.2f} kWh per cubic metre; filling the reservoirs ahead "
        f"frees {coupling['reduction_at_system_peak_kw'] / 1000:.1f} MW at the peak hour",
        "pandapipes", COUPLING,
        "the water network itself: its layout and pumps are estimates",
        "illustrative",
        {
            "pumping_mw": average.electrical_power_kw / 1000,
            "kwh_per_m3": average.specific_energy_kwh_m3,
            "shifted_mw": coupling["reduction_at_system_peak_kw"] / 1000,
        },
    )


def _hydrogen(r: Results) -> Finding:
    record = r.record(HYDROGEN)
    line = record["transmission_alternative"]["delivered_gwh_per_year"]
    return Finding(
        "hydrogen", "Hydrogen",
        "Hydrogen is the wrong way to bring solar power to Bamako",
        f"the same solar plant delivers {record['energy_in_hydrogen_gwh_per_year']:,.0f} GWh as "
        f"hydrogen and {line:,.0f} GWh as electricity over the existing line",
        "pandapipes", HYDROGEN,
        "53 kWh of electricity per kilogram of hydrogen",
        "illustrative",
        {"hydrogen_gwh": record["energy_in_hydrogen_gwh_per_year"], "electricity_gwh": line},
    )


def _minigrid(r: Results) -> Finding:
    table = r.table(MINIGRID).set_index("design")
    diesel = table.loc["diesel only"]
    alone = table.loc["solar and diesel, no battery"]
    battery = table.loc["solar, battery and diesel"]
    saving = 100.0 * (1.0 - battery.fuel_litres / diesel.fuel_litres)
    return Finding(
        "minigrid", "Villages",
        "In a village, solar panels need a battery to save fuel",
        f"without storage {alone.pv_curtailed_pct:.0f} % of the solar energy is lost; with a "
        f"battery the fuel falls by {saving:.0f} %",
        "OpenModelica (Python reference)", MINIGRID,
        "the daily pattern of an example village with an evening peak",
        "illustrative",
        {"spilled_pct": alone.pv_curtailed_pct, "fuel_saving_pct": saving},
    )


BUILDERS: tuple[Callable[[Results], Finding], ...] = (
    _fuel, _money, _solar, _losses, _reactive, _voltage, _west, _secure,
    _frequency, _solar_response, _hosting, _strength, _water, _hydrogen, _minigrid,
)

#: Keys of the findings that open the list.
HEADLINE = ("fuel_not_machines", "fuel_costs_more_than_sales", "one_line", "frequency",
            "solar_model_checked")


def collect(root: Path = SIMULATION_DIR) -> tuple[list[Finding], list[str]]:
    """Every finding whose files exist, and a note for each that has none."""
    results = Results(root)
    found: list[Finding] = []
    missing: list[str] = []
    for builder in BUILDERS:
        try:
            found.append(builder(results))
        except FileNotFoundError as error:
            missing.append(f"{builder.__name__.strip('_')}: {error.filename} not found")
    return found, missing


def table(root: Path = SIMULATION_DIR) -> pd.DataFrame:
    found, _ = collect(root)
    rows = [{k: v for k, v in asdict(f).items() if k != "numbers"} for f in found]
    return pd.DataFrame(rows, columns=[c for c in Finding.__dataclass_fields__ if c != "numbers"])


def by_confidence(root: Path = SIMULATION_DIR) -> pd.DataFrame:
    frame = table(root)
    return (
        frame.groupby("confidence").size().rename("findings").reset_index()
        .sort_values("findings", ascending=False)
    )


def headline(root: Path = SIMULATION_DIR) -> pd.DataFrame:
    """The findings that open the list, in the order they build on each other."""
    frame = table(root).set_index("key")
    return frame.loc[[key for key in HEADLINE if key in frame.index]].reset_index()
