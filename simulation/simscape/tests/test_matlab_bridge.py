"""The Simscape Electrical model and the Python version must agree."""

import pytest

from mali_simscape.matlab import compare_results, matlab_available, run_matlab_studies
from mali_simscape.studies import step_response_study, strength_sweep, voltage_dip_study


@pytest.fixture(scope="module")
def outcome():
    return compare_results(
        {
            "step_response": step_response_study(),
            "voltage_dip": voltage_dip_study(),
            "strength_sweep": strength_sweep(),
        }
    )


def test_both_versions_agree(outcome):
    assert outcome["status"] == "compared"
    disagreeing = [row for row in outcome["rows"] if not row["agrees"]]
    assert not disagreeing


def test_the_comparison_covers_the_limit_of_a_weak_grid(outcome):
    """The sweep does not depend on the network data, so it is never outdated."""
    sweep = [row for row in outcome["rows"] if row["case"].startswith("strength_sweep")]
    assert len(sweep) == 8


def test_no_agreement_is_claimed_without_results(tmp_path):
    outcome = compare_results({"strength_sweep": strength_sweep(ratios=(8.0,), fast=None)}, matlab_dir=tmp_path)
    assert outcome["status"] == "not compared"
    assert "agreement" not in outcome


def test_a_missing_matlab_is_reported():
    if matlab_available():
        pytest.skip("MATLAB is installed here")
    assert run_matlab_studies()["status"] == "not run"
