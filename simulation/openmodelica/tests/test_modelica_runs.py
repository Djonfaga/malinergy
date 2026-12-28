"""The Modelica library is compiled, run and compared with the Python version."""

from pathlib import Path

import pytest

from mali_openmodelica import cross_check
from mali_openmodelica.driver import MODELICA_ROOT, compiler
from mali_openmodelica.generate import load_default_exchange, study_cases, write_study_models

needs_compiler = pytest.mark.skipif(compiler() is None, reason="no Modelica compiler installed")


@pytest.fixture(scope="module")
def exchange():
    return load_default_exchange()


def test_the_committed_study_models_belong_to_the_current_data(exchange, tmp_path):
    folder = MODELICA_ROOT / "MaliEnergy" / "Studies"
    for path in [*write_study_models(exchange, tmp_path), tmp_path / "package.order"]:
        committed = (folder / path.name).read_text(encoding="utf-8")
        assert committed == path.read_text(encoding="utf-8"), (
            f"{path.name} is out of date: run mali-openmodelica --studies generate"
        )


def test_every_study_model_is_one_of_the_cases(exchange):
    folder: Path = MODELICA_ROOT / "MaliEnergy" / "Studies"
    names = {p.stem for p in folder.glob("*.mo")} - {"package", "VillageDay"}
    assert names == set(study_cases(exchange))


@needs_compiler
def test_modelica_and_python_agree(exchange):
    outcome = cross_check(exchange)
    assert outcome["status"] == "compared", outcome
    for row in outcome["frequency"]:
        assert row["largest_difference_hz"] < 0.005, row
        assert row["cut_modelica"] == pytest.approx(row["cut_python"]), row
    village = outcome["village"]
    assert village["fuel_litres_modelica"] == pytest.approx(village["fuel_litres_python"], rel=0.03)
    assert village["engine_hours_modelica"] == pytest.approx(
        village["engine_hours_python"], rel=0.05
    )
