"""The dispatch held against what the utility reported for the same year.

The annual report gives production by plant and month for 2024. Two kinds of
row come out of that, and they must not be confused:

* **A check.** The solar output is computed from the sun, the panels and the
  inverters. Nothing in that chain has seen the meter readings of Kita, so
  meeting them is evidence.
* **An input.** Hydro and imports are limited to what was delivered in 2024.
  The model reproduces them because it was told to, which is worth confirming
  and proves nothing.

Thermal output is neither. With fuel available the model runs the engines far
longer than the utility did, and that difference is the result: it is the size
of the shortage.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import pandas as pd

from mali_energy.calibration import monthly_production_gwh
from mali_energy.config import REFERENCE_YEAR

from .dispatch import DispatchResult

#: How far a modelled year may be from the measured one and still agree.
TOLERANCE_PCT = 5.0


@dataclass
class Comparison:
    quantity: str
    model_gwh: float
    reference_gwh: float
    basis: str
    verdict: str                # consistent | deviates | input | shortage | no reference
    explanation: str = ""

    @property
    def deviation_pct(self) -> float:
        if self.reference_gwh == 0:
            return float("nan")
        return 100.0 * (self.model_gwh - self.reference_gwh) / self.reference_gwh


@dataclass
class ValidationReport:
    comparisons: list[Comparison] = field(default_factory=list)
    findings: list[str] = field(default_factory=list)
    solar_by_month: pd.DataFrame = field(default_factory=pd.DataFrame)

    def frame(self) -> pd.DataFrame:
        return pd.DataFrame(
            [
                {
                    "quantity": c.quantity,
                    "model_gwh": round(c.model_gwh, 1),
                    "reference_gwh": round(c.reference_gwh, 1),
                    "deviation_pct": round(c.deviation_pct, 1),
                    "basis": c.basis,
                    "verdict": c.verdict,
                    "explanation": c.explanation,
                }
                for c in self.comparisons
            ]
        )


def _verdict(model_gwh: float, reference_gwh: float, tolerance_pct: float) -> str:
    """Compare within a tolerance, refusing to compare against nothing.

    Written once because the obvious form -- ``abs(a - b) < 0.15 * b`` --
    collapses to ``abs(a) < 0`` when the reference is zero or missing, so the
    verdict is always "deviates" and the deviation prints as ``+nan %``. A
    reference the statistics do not carry is an absent comparison, not a
    failed one.
    """
    if reference_gwh <= 0:
        return "no reference"
    deviation = 100.0 * abs(model_gwh - reference_gwh) / reference_gwh
    return "consistent" if deviation < tolerance_pct else "deviates"


def against_official_figures(result: DispatchResult) -> ValidationReport:
    """Compare the dispatched mix with the annual report of the utility."""
    year = result.summary.get("year")
    if year != REFERENCE_YEAR:
        raise ValueError(
            f"the monthly production is only published for {REFERENCE_YEAR}, not for {year}"
        )
    model = result.by_carrier_gwh
    report = ValidationReport()

    def official(technology: str) -> float:
        return float(monthly_production_gwh(technology).sum())

    solar = float(model.get("solar", 0.0))
    report.comparisons.append(
        Comparison(
            quantity="solar",
            model_gwh=solar,
            reference_gwh=official("solar"),
            basis="metered output of the Kita plant, 2024",
            verdict=_verdict(solar, official("solar"), TOLERANCE_PCT),
            explanation="Computed from the sun and the plant's design. The resource "
                        "describes a typical year, not the clouds of 2024.",
        )
    )
    for quantity in ("hydro", "import"):
        report.comparisons.append(
            Comparison(
                quantity=quantity,
                model_gwh=float(model.get(quantity, 0.0)),
                reference_gwh=official(quantity),
                basis="metered in 2024",
                verdict="input",
                explanation="The model is limited to what was delivered, so agreement "
                            "confirms the bookkeeping and nothing else.",
            )
        )
    thermal = float(model.get("thermal", 0.0))
    rationed = bool(result.build.thermal_budget)
    report.comparisons.append(
        Comparison(
            quantity="thermal",
            model_gwh=thermal,
            reference_gwh=official("thermal"),
            basis="metered in 2024",
            verdict="input" if rationed else "shortage",
            explanation="Limited to what was produced."
            if rationed
            else "The model runs the engines as long as demand asks for them. The utility "
                 "could not pay for the fuel, and the difference is what was missing.",
        )
    )

    for comparison in report.comparisons:
        if comparison.verdict == "deviates":
            report.findings.append(
                f"{comparison.quantity}: model {comparison.model_gwh:,.0f} GWh against "
                f"{comparison.reference_gwh:,.0f} GWh ({comparison.deviation_pct:+.0f} %). "
                f"{comparison.explanation}"
            )
        if comparison.verdict == "shortage":
            report.findings.append(
                f"thermal: demand asked for {comparison.model_gwh:,.0f} GWh and "
                f"{comparison.reference_gwh:,.0f} GWh were produced. {comparison.explanation}"
            )

    n = result.n
    weights = n.snapshot_weightings["objective"]
    plants = n.generators.index[n.generators.carrier == "solar"]
    modelled = (
        n.generators_t.p[plants].sum(axis=1).mul(weights).groupby(n.snapshots.month).sum() / 1000.0
    )
    measured = monthly_production_gwh("solar")
    report.solar_by_month = pd.DataFrame(
        {
            "model_gwh": modelled.round(2),
            "measured_gwh": measured.round(2),
            "deviation_pct": (100.0 * (modelled - measured) / measured).round(1),
        }
    ).rename_axis("month")
    return report


def against_sibling_model(result: DispatchResult, *, step_hours: int = 6) -> dict:
    """Compare with the chronological run in the pandapower branch.

    Both models dispatch the same fleet against the same demand shape, by
    different means: a merit order followed by an AC load flow there, a linear
    programme here. Agreement is not guaranteed and disagreement is informative,
    so this runs the sibling study rather than quoting a remembered number.
    """
    try:
        from mali_energy.grid import load_catalog
        from mali_pandapower.studies.timeseries import run_year
    except ImportError as error:
        return {
            "status": "not run",
            "note": f"the pandapower package is not importable here ({error}). "
                    "Check out sim/pandapower or sim/benchmark and re-run.",
        }

    from mali_energy.config import BUILD_DIR
    from mali_energy.exchange import load_exchange

    path = BUILD_DIR / "mali_case.json"
    if not path.exists():
        return {"status": "not run", "note": f"{path} not found; run 'mali-energy build'"}

    sibling = run_year(
        load_exchange(path), load_catalog(), step_hours=step_hours, solve_power_flow=False
    )
    s, p = sibling.summary, result.summary
    return {
        "status": "compared",
        "step_hours": step_hours,
        "pandapower": {
            "demand_gwh": s["demand_gwh"],
            "unserved_gwh": s["unserved_gwh"],
            "hydro_gwh": s["hydro_gwh"],
            "solar_gwh": s["solar_gwh"],
            "thermal_gwh": s["thermal_gwh"],
            "import_gwh": s["import_gwh"],
        },
        "pypsa": {
            "demand_gwh": p["demand_gwh"],
            "unserved_gwh": p["unserved_gwh"],
            "hydro_gwh": round(float(result.by_carrier_gwh.get("hydro", 0.0)), 1),
            "solar_gwh": round(float(result.by_carrier_gwh.get("solar", 0.0)), 1),
            "thermal_gwh": round(float(result.by_carrier_gwh.get("thermal", 0.0)), 1),
            "import_gwh": round(float(result.by_carrier_gwh.get("import", 0.0)), 1),
        },
        "note": "the two models use different demand bases: the sibling works at "
                "network entry and computes transmission losses, this one is a copper "
                "plate and carries those losses inside demand. Totals differ by "
                "construction and the mix is the comparable part",
    }
