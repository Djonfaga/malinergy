"""End to end checks on the studies themselves."""

import pytest

from mali_energy.config import BUILD_DIR
from mali_energy.exchange import load_exchange
from mali_pandapower.studies.contingency import run_n1
from mali_pandapower.studies.loadflow import run_all_cases
from mali_pandapower.studies.shortcircuit import run_short_circuit


@pytest.fixture(scope="module")
def exchange():
    path = BUILD_DIR / "mali_case.json"
    if not path.exists():
        pytest.skip("run 'mali-energy build' in simulation/core first")
    return load_exchange(path)


@pytest.fixture(scope="module")
def results(exchange):
    return run_all_cases(exchange)


def test_every_case_solves(results):
    for name, result in results.items():
        assert result.converged, f"{name} did not converge"


def test_losses_are_physically_plausible(results):
    for name, result in results.items():
        pct = result.summary["losses_pct"]
        assert 1.0 < pct < 12.0, f"{name}: {pct} % losses"


def test_voltages_stay_within_a_credible_range(results):
    for name, result in results.items():
        assert 0.90 < result.summary["vm_min_pu"] < 1.00, name
        assert 1.00 <= result.summary["vm_max_pu"] < 1.08, name


def test_wet_season_hydro_causes_higher_losses_than_dry(results):
    # The western hydro has to cross the country on a single circuit, so the
    # wet season is the expensive one to transport even though demand is lower.
    assert results["wet_peak"].summary["losses_pct"] > results["dry_peak"].summary["losses_pct"]


def test_the_fleet_covers_the_peak_only_when_every_engine_has_fuel(exchange, results):
    """The installed plant is enough, just. What the country lacked in 2024 was
    fuel, not machines: at the real peak 222 MW of thermal plant was running."""
    assert all(result.shed_mw == 0.0 for result in results.values())
    case = exchange["cases"]["dry_peak"]
    thermal = [g for g in exchange["network"]["generators"] if g["technology"] == "thermal"]
    running = sum(case["generators"][g["id"]]["p_mw"] for g in thermal if g["in_service"])
    installed = sum(g["capacity_mw"] for g in thermal if g["in_service"])
    assert installed == pytest.approx(498.5, abs=0.1)
    assert 0.90 < running / installed <= 1.0


def test_capacitors_are_switched_out_at_light_load(results):
    assert results["night_min"].summary["compensation_mvar"] < results["dry_peak"].summary[
        "compensation_mvar"
    ]


def test_slack_matches_its_schedule_after_rebalancing(results):
    for name, result in results.items():
        assert abs(result.summary["slack_mismatch_mw"]) < 2.0, name


def test_reactive_shortfall_is_reported_not_hidden(results):
    wet = results["wet_peak"]
    if wet.summary["q_limits_relaxed"]:
        assert wet.summary["reactive_shortfall_mvar"] > 0
        assert any("reactive limits" in n for n in wet.notes)


@pytest.fixture(scope="module")
def outages(exchange):
    return run_n1(exchange, "dry_peak").set_index("outage")


def test_n1_screening_classifies_every_branch(outages):
    assert len(outages) > 20
    assert set(outages["status"]) <= {"secure", "violated", "load lost", "non-convergent"}
    assert outages["status"].eq("secure").sum() > 10


def test_losing_the_line_from_manantali_costs_bamako_its_share(outages):
    """A load flow alone drops the island and reports that nothing is wrong."""
    corridor = outages.loc["LN_MAN_KIT_225"]
    assert corridor["status"] == "load lost"
    assert 80.0 < corridor["demand_lost_mw"] < 200.0


def test_parallel_circuits_are_lost_one_at_a_time(outages):
    cables = outages.loc["LN_BAL_BLK_30"]
    assert cables["circuits_before"] == 6
    assert cables["status"] == "secure"


def test_short_circuit_levels_are_in_range(exchange):
    frame = run_short_circuit(exchange, "dry_peak")
    transmission = frame[frame["vn_kv"] == 225.0]
    assert transmission["ikss_3ph_max_ka"].between(0.8, 15.0).all()
    # Minimum currents must be below maximum ones by construction.
    assert (frame["ikss_3ph_min_ka"] <= frame["ikss_3ph_max_ka"]).all()
    assert (frame["ikss_1ph_min_ka"] <= frame["ikss_1ph_max_ka"]).all()


def test_earth_fault_exceeds_three_phase_near_earthed_neutrals(exchange):
    """Not a defect: close to a solidly earthed star point the zero-sequence
    impedance is lower than the positive-sequence one, so the single-phase
    current is the higher of the two. The 150 kV side of Kodialani, where the
    225/150 kV bank is earthed on both sides, is the clearest case here."""
    frame = run_short_circuit(exchange, "dry_peak").set_index("bus")
    kodialani = frame.loc["BUS_KODIALANI_150"]
    assert kodialani["ikss_1ph_max_ka"] > kodialani["ikss_3ph_max_ka"]
    # Remote from any earthing point the usual ordering holds.
    ferke = frame.loc["BUS_FERKE_225"]
    assert ferke["ikss_1ph_max_ka"] < ferke["ikss_3ph_max_ka"]


def test_delta_fed_busbars_have_no_earth_fault_path(exchange):
    """The 30, 33 and 63 kV busbars sit on the delta winding of YNd
    transformers, so the model has no zero-sequence source there and reports an
    earth-fault current of practically zero. That is what the catalogue
    describes; the real network earths these neutrals through an earthing
    transformer, which is on the verification checklist."""
    frame = run_short_circuit(exchange, "dry_peak")
    distribution = frame[frame["vn_kv"] < 100.0]
    assert (distribution["ikss_1ph_max_ka"] < 0.05).all()
    assert (distribution["ikss_3ph_max_ka"] > 0.3).all()
