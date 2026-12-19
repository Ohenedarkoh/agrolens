
import json

import pytest

from src.agrolens.ingestion.open_meteo import save_raw_weather
from src.agrolens.ingestion.faostat import (
    FAOSTAT_FILE,
    get_faostat_file,
)


def test_save_raw_weather(tmp_path, monkeypatch):
    # Run the function inside a temporary directory.
    monkeypatch.chdir(tmp_path)

    weather_data = {
        "daily": {
            "time": ["2025-01-01"],
            "temperature_2m_mean": [28.5],
        }
    }

    file_path = save_raw_weather(
        weather_data,
        "Greater Accra",
        "2025-01-01",
        "2025-01-02",
    )

    # Check that the file was created in the expected location.
    assert file_path.exists()
    assert file_path.resolve() == (
        tmp_path
        / "data"
        / "weather_raw"
        / "greater_accra"
        / "2025-01-01_2025-01-02.json"
    )

    # Check that the saved JSON contains the original data.
    with open(file_path, encoding="utf-8") as file:
        saved_data = json.load(file)

    assert saved_data == weather_data


def test_get_faostat_file(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    data_folder = tmp_path / "data"
    data_folder.mkdir()

    faostat_file = data_folder / FAOSTAT_FILE
    faostat_file.write_text("Area,Year,Value\nGhana,2024,100", encoding="utf-8")

    result = get_faostat_file()

    assert result.resolve() == faostat_file
    assert result.is_file()


def test_get_faostat_file_missing(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    with pytest.raises(FileNotFoundError):
        get_faostat_file()


def test_get_faostat_file_empty(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    data_folder = tmp_path / "data"
    data_folder.mkdir()

    faostat_file = data_folder / FAOSTAT_FILE
    faostat_file.write_text("", encoding="utf-8")

    with pytest.raises(ValueError, match="empty"):
        get_faostat_file()
