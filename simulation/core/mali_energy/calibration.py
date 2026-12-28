"""Derivation of the model inputs from the utility's published figures.

Four inputs used to be engineering estimates because no public source was
known: how much water each dam delivers in each month, how demand is spread
over the country, how large demand is, and how much of it is lost on the way.
The annual report 2024 of EDM-SA answers all four. The figures are kept
unchanged in ``data/official``; this module turns them into the tables the
simulators read, and a test checks that the committed tables are still the
ones this module produces.

``mali-energy calibrate`` rewrites them, ``mali-energy calibrate --check``
only compares.
"""

from __future__ import annotations

import calendar
from dataclasses import dataclass

import pandas as pd

from .config import DATA_DIR, REFERENCE_DIR, REFERENCE_YEAR

OFFICIAL_DIR = DATA_DIR / "official"
SOURCE = "edm-sa-2024"

MONTHS = ("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec")

#: Year whose sales describe where demand sits. 2022 is the last year before
#: the rationing of 2023 and 2024, which cut Bamako far more than the towns:
#: using the sales of 2024 would describe the rationing, not the demand.
LOAD_YEAR = 2022

#: Official name of each hydro plant and its row in ``plants.csv``.
HYDRO = {
    "GEN_MANANTALI": "MANANTALI",
    "GEN_GOUINA": "GOUINA",
    "GEN_FELOU": "FELOU",
    "GEN_SELINGUE": "SELINGUE",
}

#: Bamako substations with a published peak, and the load each one feeds.
BAMAKO_STATIONS = {
    "LAFIA": "LD_LAFIA",
    "DCO": "LD_DCO",
    "DARSALAM": "LD_DARSALAM",
    "BALINGUE": "LD_BALINGUE",
    "SOTUBA": "LD_SOTUBA",
    "BALKOU": "LD_BALKOU",
    "KALABAN": "LD_KALABAN",
    "BADALA": "LD_BADALA",
    "KODIALANI": "LD_KODIALANI",
}


def official(name: str) -> pd.DataFrame:
    """One of the tables in ``data/official``."""
    return pd.read_csv(OFFICIAL_DIR / f"{name}.csv")


def key_figure(key: str, year: int = REFERENCE_YEAR) -> float:
    table = official("edm_key_figures").set_index("key")
    value = table.at[key, str(year)]
    if pd.isna(value):
        raise KeyError(f"the annual report gives no {key} for {year}")
    return float(value)


def monthly_production_gwh(technology: str | None = None) -> pd.Series:
    """Official production of the interconnected grid in 2024, month 1 to 12."""
    table = official("edm_monthly_2024")
    if technology:
        table = table[table["technology"] == technology]
    return pd.Series(
        [float(table[m].sum()) / 1000.0 for m in MONTHS], index=range(1, 13), name="gwh"
    )


# --------------------------------------------------------------------------
# Water
# --------------------------------------------------------------------------


def hydro_availability() -> pd.DataFrame:
    """Monthly output of each dam as a fraction of Mali's share of its capacity.

    Production divided by what the Malian share could have produced in the same
    hours. This is what the dams really delivered in 2024, so it already
    contains the water, the maintenance and the way the river authority runs
    the reservoirs.
    """
    plants = pd.read_csv(REFERENCE_DIR / "plants.csv").set_index("id")
    produced = official("edm_monthly_2024").groupby("plant")[list(MONTHS)].sum()
    rows = []
    for plant, name in HYDRO.items():
        share_mw = float(plants.at[plant, "capacity_mw"]) * float(plants.at[plant, "mali_share"])
        for month, label in enumerate(MONTHS, start=1):
            hours = calendar.monthrange(REFERENCE_YEAR, month)[1] * 24
            mwh = float(produced.at[name, label])
            rows.append(
                {
                    "plant": plant,
                    "month": month,
                    "availability": round(mwh / (share_mw * hours), 4),
                    "source": SOURCE,
                    "confidence": "measured",
                    "note": f"{mwh / 1000:.1f} GWh in {calendar.month_name[month]} 2024",
                }
            )
    for month in range(1, 13):
        rows.append(
            {
                "plant": "GEN_SOTUBA",
                "month": month,
                "availability": 0.0,
                "source": SOURCE,
                "confidence": "measured",
                "note": "No production from 2020 to 2024",
            }
        )
    return pd.DataFrame(rows)


# --------------------------------------------------------------------------
# Place of the demand
# --------------------------------------------------------------------------


def load_energy_gwh(year: int = LOAD_YEAR) -> pd.Series:
    """Energy sold through each load point of the model, in GWh.

    Towns come from the sales table. Bamako is one figure there, and is shared
    among its substations in proportion to the highest load each one reached.
    """
    centres = pd.read_csv(REFERENCE_DIR / "load_centres.csv").set_index("centre")
    sales = official("edm_sales_2020_2024")
    column = f"kwh_{year}"
    energy: dict[str, float] = {}

    towns = sales[sales["city"] != "Bamako"].groupby("centre")[column].sum()
    for centre, load in centres["load"].dropna().items():
        energy[load] = energy.get(load, 0.0) + float(towns[centre]) / 1e6

    bamako = float(sales.loc[sales["city"] == "Bamako", column].sum()) / 1e6
    peaks = official("edm_station_peaks_2020_2024").set_index("station")[f"mw_{year}"]
    total = float(peaks[list(BAMAKO_STATIONS)].sum())
    for station, load in BAMAKO_STATIONS.items():
        energy[load] = energy.get(load, 0.0) + bamako * float(peaks[station]) / total
    return pd.Series(energy, name="gwh")


def load_weights(year: int = LOAD_YEAR) -> pd.Series:
    """Share of the grid's sales at each load point; adds up to one."""
    energy = load_energy_gwh(year)
    return (energy / energy.sum()).round(5)


# --------------------------------------------------------------------------
# Size of the demand
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class DemandLevel:
    """What the grid would have had to deliver in 2024 without rationing."""

    delivered_gwh: float
    undelivered_gwh: float
    #: Losses between the plants and the customer's meter, technical and other.
    network_loss_fraction: float
    #: Losses between the plants and the distribution network.
    upstream_loss_fraction: float

    @property
    def distribution_demand_gwh(self) -> float:
        """Demand at the 15 kV feeders, where the rationing takes place."""
        return self.delivered_gwh + self.undelivered_gwh

    @property
    def metered_demand_gwh(self) -> float:
        """The same demand at the customers' meters."""
        downstream = (1.0 - self.network_loss_fraction) / (1.0 - self.upstream_loss_fraction)
        return self.distribution_demand_gwh * downstream

    @property
    def generation_required_gwh(self) -> float:
        """The same demand at the terminals of the plants."""
        return self.distribution_demand_gwh / (1.0 - self.upstream_loss_fraction)


def demand_level() -> DemandLevel:
    """Demand of 2024 from energy delivered plus energy not delivered.

    The report does not say how the undelivered energy was measured. It is read
    here as energy missing at the 15 kV feeders, which is where the feeders
    were switched off and how the quantity is usually defined.
    """
    net = key_figure("grid_net_production")
    return DemandLevel(
        delivered_gwh=key_figure("grid_delivered") / 1000.0,
        undelivered_gwh=key_figure("grid_undelivered") / 1000.0,
        network_loss_fraction=1.0 - key_figure("grid_sold") / net,
        upstream_loss_fraction=1.0 - key_figure("grid_delivered") / net,
    )


def peak_to_average(year: int = LOAD_YEAR) -> float:
    """Highest load of the year divided by the average load."""
    hours = (366 if calendar.isleap(year) else 365) * 24
    return key_figure("grid_peak", year) / (key_figure("grid_gross_production", year) / hours)


# --------------------------------------------------------------------------
# Price of fuel
# --------------------------------------------------------------------------


def fuel_prices_fcfa_per_litre() -> dict[str, float]:
    """What the utility paid for diesel and for heavy fuel oil.

    The accounts give one fuel bill per year, the technical report the litres
    of each fuel. Two years give two equations, so the two prices follow if
    they were the same in 2023 and 2024. That is an assumption, and the reason
    why these figures are marked as derived.
    """
    diesel, heavy, bill = [], [], []
    for year in (2023, 2024):
        diesel.append(key_figure("diesel_grid", year) + key_figure("fuel_isolated", year))
        heavy.append(key_figure("heavy_fuel_grid", year))
        bill.append(key_figure("fuel_purchases", year) * 1000.0)
    determinant = diesel[0] * heavy[1] - heavy[0] * diesel[1]
    return {
        "diesel": (bill[0] * heavy[1] - heavy[0] * bill[1]) / determinant,
        "hfo": (diesel[0] * bill[1] - bill[0] * diesel[1]) / determinant,
    }


# --------------------------------------------------------------------------
# Writing and checking the derived tables
# --------------------------------------------------------------------------


def derived_tables() -> dict[str, pd.DataFrame]:
    """The reference tables this module is responsible for."""
    loads = pd.read_csv(REFERENCE_DIR / "loads.csv")
    weights = load_weights()
    missing = set(loads["id"]) ^ set(weights.index)
    if missing:
        raise ValueError(f"loads.csv and load_centres.csv disagree on {sorted(missing)}")
    loads["weight"] = loads["id"].map(weights)
    return {"hydro_availability.csv": hydro_availability(), "loads.csv": loads}


def write() -> list[str]:
    written = []
    for name, frame in derived_tables().items():
        frame.to_csv(REFERENCE_DIR / name, index=False, lineterminator="\n")
        written.append(name)
    return written


def differences() -> list[str]:
    """Derived tables whose committed copy no longer matches the official data."""
    stale = []
    for name, frame in derived_tables().items():
        committed = pd.read_csv(REFERENCE_DIR / name)
        try:
            pd.testing.assert_frame_equal(
                committed.fillna(""), frame.fillna("").reset_index(drop=True), check_dtype=False, atol=1e-6
            )
        except AssertionError as error:
            stale.append(f"{name}: {str(error).splitlines()[0]}")
    return stale
