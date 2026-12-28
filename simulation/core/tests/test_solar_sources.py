"""Where the irradiance comes from: never the network unasked, and always UTC."""

import json

import pytest

from mali_energy import cache
from mali_energy.solar.resource import irradiance
from mali_energy.sources import nasa_power, pvgis

KITA = (13.05, -9.49)


@pytest.fixture
def no_network(monkeypatch, tmp_path):
    def refuse(*args, **kwargs):
        raise AssertionError("this run may not use the network")

    monkeypatch.setattr(cache, "RAW_DIR", tmp_path)
    monkeypatch.setattr(pvgis, "RAW_DIR", tmp_path)
    monkeypatch.setattr(cache.requests, "get", refuse)
    return tmp_path


def store(folder, standard):
    """A stored day of the shape NASA POWER sends, bright from 7 to 18."""
    hours = [f"20240315{hour:02d}" for hour in range(24)]
    light = {hour: 500.0 if 7 <= index <= 18 else 0.0 for index, hour in enumerate(hours)}
    payload = {
        "header": {"time_standard": standard},
        "properties": {"parameter": dict.fromkeys(nasa_power.PARAMETERS, light)},
    }
    path = folder / "nasa_power" / "power_13.050_-9.490_20240101_20241231_utc.json"
    path.parent.mkdir()
    path.write_text(json.dumps(payload), encoding="utf-8")
    path.with_suffix(".json.meta.json").write_text("{}", encoding="utf-8")


def test_a_run_without_permission_stays_offline(no_network):
    result = irradiance(*KITA, 2024)
    assert result.provider == "clear-sky-model"
    assert not list(no_network.iterdir())


def test_a_stored_series_is_used_without_the_network(no_network):
    store(no_network, "UTC")
    result = irradiance(*KITA, 2024)
    assert result.provider == "nasa-power"
    assert result.data["ghi"].gt(0).idxmax().hour == 7


def test_a_series_on_another_clock_is_refused(no_network):
    store(no_network, "LST")
    with pytest.raises(ValueError, match="not in UTC"):
        nasa_power.hourly(*KITA, start="20240101", end="20241231", offline=True)


def test_the_service_is_asked_for_utc(monkeypatch):
    asked = {}

    def answer(url, **options):
        asked.update(options)
        raise cache.FetchError("not needed for this test")

    monkeypatch.setattr(nasa_power, "fetch", answer)
    with pytest.raises(cache.FetchError):
        nasa_power.hourly(*KITA)
    assert asked["params"]["time-standard"] == "UTC"
    assert asked["filename"].endswith("_utc.json")
