"""The dispatch against the utility's annual report.

One figure in that report was never shown to the model: the metered output of
the solar plant. The others are inputs, and the tests make sure that they are
labelled as such, so that nobody can present an input as a success.
"""

import pytest

from mali_pypsa.validate import (
    Comparison,
    ValidationReport,
    _verdict,
    against_official_figures,
    against_sibling_model,
)


@pytest.fixture(scope="module")
def report(result):
    return against_official_figures(result)


def _row(report, quantity):
    return next(c for c in report.comparisons if c.quantity == quantity)


def test_the_solar_plant_is_met_without_having_been_fitted(report):
    """The meters of Kita gave 82.49 GWh in 2024."""
    solar = _row(report, "solar")
    assert solar.reference_gwh == pytest.approx(82.5, abs=0.1)
    assert solar.verdict == "consistent"
    assert abs(solar.deviation_pct) < 3


def test_single_months_are_reported_with_their_errors(report):
    """A yearly total hides that the model knows no clouds."""
    months = report.solar_by_month
    assert list(months.index) == list(range(1, 13))
    assert months.deviation_pct.abs().max() < 20
    assert (months.loc[[7, 8, 9], "deviation_pct"] > 0).all(), "the rainy season is too bright"


def test_inputs_are_labelled_as_inputs(report):
    for quantity in ("hydro", "import"):
        row = _row(report, quantity)
        assert row.verdict == "input"
        assert abs(row.deviation_pct) < 1


def test_the_engines_run_far_longer_than_they_did(report):
    """That is the shortage of 2024, not an error of the model."""
    thermal = _row(report, "thermal")
    assert thermal.verdict == "shortage"
    assert thermal.model_gwh > 4 * thermal.reference_gwh
    assert any("thermal" in finding for finding in report.findings)


def test_every_comparison_states_its_basis(report):
    for comparison in report.comparisons:
        assert comparison.basis
        assert comparison.explanation


def test_another_year_is_refused(result, monkeypatch):
    """The monthly figures exist for 2024 only."""
    monkeypatch.setitem(result.summary, "year", 2019)
    with pytest.raises(ValueError, match="2024"):
        against_official_figures(result)


def test_a_zero_reference_does_not_divide_by_zero():
    empty = Comparison(
        quantity="x", model_gwh=1.0, reference_gwh=0.0, basis="b", verdict="deviates"
    )
    assert empty.deviation_pct != empty.deviation_pct  # nan


def test_the_report_tabulates(report):
    frame = report.frame()
    assert len(frame) == len(report.comparisons)
    for column in ("quantity", "model_gwh", "reference_gwh", "deviation_pct", "basis"):
        assert column in frame.columns


def test_the_sibling_model_agrees_on_the_mix(result):
    """It must never quote a remembered number in place of a run."""
    sibling = against_sibling_model(result, step_hours=3)
    assert sibling["status"] in {"compared", "not run"}
    assert sibling["note"]
    if sibling["status"] == "compared":
        ours, theirs = sibling["pypsa"], sibling["pandapower"]
        assert set(ours) == set(theirs)
        for quantity in ("hydro_gwh", "solar_gwh", "import_gwh", "thermal_gwh"):
            assert ours[quantity] == pytest.approx(theirs[quantity], rel=0.03)


def test_a_missing_reference_is_an_absent_comparison_not_a_failed_one():
    """abs(a - b) < 0.15 * b collapses to abs(a) < 0 when b is zero."""
    assert _verdict(100.0, 0.0, 15) == "no reference"
    assert _verdict(100.0, 100.0, 15) == "consistent"
    assert _verdict(200.0, 100.0, 15) == "deviates"


def test_an_absent_reference_is_reported_as_a_gap_in_the_checking():
    report = ValidationReport(
        comparisons=[
            Comparison(
                quantity="wind", model_gwh=5.0, reference_gwh=0.0,
                basis="national total", verdict="no reference",
            )
        ]
    )
    frame = report.frame()
    assert frame.loc[0, "verdict"] == "no reference"
