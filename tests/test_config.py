import sys
from datetime import datetime

import pytest
import yaml

import config
from dataset_tools.exceptions import DatasetPathError, OutputsPathError
from paths import DEFAULT_CONFIG_PATH


def test_default_yaml():
    assert config.load_yaml(DEFAULT_CONFIG_PATH) == {
        "dataset_root": "./data",
        "extensions": [".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff"],
        "recursive": True,
        "log_level": "INFO",
        "experiment_name": None,
        "outputs": "./outputs",
    }


def test_default_config_from_another_working_directory(tmp_path, monkeypatch):
    # Keep the real default YAML, but use an isolated project data directory.
    data = tmp_path / "data"
    data.mkdir()
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    monkeypatch.setattr(config, "BASE_DIR", tmp_path)
    monkeypatch.chdir(elsewhere)
    monkeypatch.setattr(sys, "argv", ["main.py"])

    settings = config.get_config()

    assert settings["dataset_root"] == str(data)
    assert settings["extensions"] == config.load_yaml(DEFAULT_CONFIG_PATH)["extensions"]
    datetime.strptime(settings["experiment_name"], "%Y%m%d_%H_%M%S_%f")


@pytest.mark.parametrize("root", ["", "   "])
def test_blank_root_is_not_the_project_directory(root, monkeypatch):
    monkeypatch.setattr(sys, "argv", ["main.py", "--root", root])

    with pytest.raises(DatasetPathError, match="dataset_root"):
        config.get_config()


@pytest.mark.parametrize(
    "document, error, message",
    [
        ("extensions: [", yaml.YAMLError, None),
        ("- .jpg", TypeError, "Expected a dictionary"),
        ("dataset_rooot: ./data", ValueError, "dataset_rooot"),
        ("recursive: 'false'", ValueError, "recursive"),
        ("extensions: [jpg]", ValueError, "extensions"),
        ("log_level: VERBOSE", ValueError, "log_level"),
        ("outputs: ' '", OutputsPathError, "outputs"),
        ("experiment_name: ../escape", OutputsPathError, "experiment_name"),
    ],
)
def test_invalid_config(tmp_path, monkeypatch, document, error, message):
    path = tmp_path / "invalid.yaml"
    path.write_text(document, encoding="utf-8")
    monkeypatch.setattr(
        sys, "argv", ["main.py", "--config", str(path), "--root", str(tmp_path)]
    )

    with pytest.raises(error, match=message):
        config.get_config()
