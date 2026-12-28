"""The comparison must be honest about what it did and did not run."""

import json

import pytest

from mali_benchmark.capability import (
    ABSENT,
    CAPABILITIES,
    NATIVE,
    NOT_APPLICABLE,
    PARTIAL,
    SCRIPTED,
    TOOLS,
    hand_written_work,
    matrix,
    scores,
)
from mali_benchmark.compare import RESULT_PATHS, compare, provenance
from mali_benchmark.effort import access_table, effort_table
from mali_benchmark.findings import HEADLINE, SIMULATION_DIR, collect
from mali_benchmark.results import collect_results, results_document

RECORD = SIMULATION_DIR / "results.json"


def test_every_capability_covers_every_tool():
    for capability in CAPABILITIES:
        missing = set(TOOLS) - set(capability.support)
        assert not missing, f"{capability.capability} says nothing about {missing}"


def test_support_levels_are_from_the_fixed_set():
    allowed = {NATIVE, PARTIAL, SCRIPTED, ABSENT, NOT_APPLICABLE}
    for capability in CAPABILITIES:
        assert set(capability.support.values()) <= allowed


def test_hand_written_claims_point_at_evidence():
    """A claim that a tool made us write something must name what was written."""
    for capability in CAPABILITIES:
        if SCRIPTED in capability.support.values():
            assert capability.evidence, f"{capability.capability} has no evidence"


def test_scores_exclude_capabilities_that_do_not_apply():
    """pandapipes is a fluid solver. Marking it down for not calculating
    short-circuit currents would make the score meaningless."""
    frame = scores().set_index("tool")
    assert frame.loc["pandapipes", "applicable_capabilities"] < frame.loc[
        "pandapower", "applicable_capabilities"
    ]
    assert (frame["weighted_score"] <= 1.0).all()
    assert (frame["weighted_score"] >= 0.0).all()


def test_matrix_has_a_row_per_capability():
    assert len(matrix()) == len(CAPABILITIES)


def test_hand_written_table_contrasts_two_tools():
    frame = hand_written_work()
    assert not frame.empty
    for _, row in frame.iterrows():
        assert row["written_by_hand_for"]
        assert row["built_into"]


@pytest.fixture(scope="module")
def record():
    return json.loads(RECORD.read_text(encoding="utf-8"))


def test_every_finding_is_complete(record):
    assert len(record["findings"]) >= 15
    for finding in record["findings"]:
        assert finding["value"] and finding["numbers"], finding["key"]
        assert finding["evidence"], finding["key"]
        assert finding["sensitive_to"], finding["key"]
        assert finding["confidence"] in {"measured", "derived", "modelled", "illustrative"}


def test_only_what_was_held_against_a_meter_is_called_measured(record):
    measured = [f["key"] for f in record["findings"] if f["confidence"] == "measured"]
    assert measured == ["solar_model_checked"]


def test_the_headline_findings_exist(record):
    assert set(HEADLINE) <= {f["key"] for f in record["findings"]}


def test_the_document_says_what_the_record_says(record):
    document = (SIMULATION_DIR / "RESULTS.md").read_text(encoding="utf-8")
    assert document == results_document(record), "run mali-benchmark --sections results"


def test_the_record_belongs_to_the_last_run_of_the_studies(record):
    _, missing = collect()
    if missing:
        pytest.skip("the studies have not been run here")
    assert json.loads(json.dumps(collect_results())) == record


def test_missing_results_are_named_and_never_replaced(tmp_path):
    found, missing = collect(tmp_path)
    assert not found
    assert missing
    with pytest.raises(FileNotFoundError):
        collect_results(tmp_path)


def test_every_line_on_the_map_joins_two_stations(record):
    stations = {s["id"] for s in record["network"]["stations"]}
    for line in record["network"]["lines"]:
        assert {line["from"], line["to"]} <= stations, line["id"]
    for plant in record["network"]["plants"]:
        assert plant["station"] in stations, plant["id"]


def test_effort_table_totals_add_up():
    frame = effort_table()
    total = frame[frame["package"] == "total"].iloc[0]
    parts = frame[frame["package"] != "total"]
    assert total["code_lines"] == parts["code_lines"].sum()
    assert total["files"] == parts["files"].sum()


def test_access_table_records_what_a_reader_can_reproduce():
    frame = access_table().set_index("tool")
    assert frame.loc["pandapower", "reproducible_by_a_reader"]
    assert not frame.loc["PowerFactory", "reproducible_by_a_reader"]
    assert not frame.loc["Simscape Electrical", "reproducible_by_a_reader"]


def test_comparison_declares_which_tools_ran():
    result = compare()
    assert set(result.available) >= {"pandapower", "PowerFactory"}
    for tool, present in result.available.items():
        if not present:
            assert any(tool in note for note in result.notes)


def test_missing_tools_are_never_filled_in():
    """Nothing may appear in the comparison table under a tool that did not run."""
    result = compare()
    if result.table.empty:
        pytest.skip("no tool produced results")
    ran = {tool for tool, present in result.available.items() if present}
    assert set(result.table["tool"].unique()) <= ran


def test_provenance_states_how_each_tool_was_verified():
    frame = provenance()
    assert set(frame["tool"]) >= set(RESULT_PATHS)
    assert frame["how_verified"].str.len().gt(10).all()
