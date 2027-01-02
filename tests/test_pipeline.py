import csv
import json
import pytest
from PIL import Image

from dataset_tools.pipeline import run_inspection
from dataset_tools.exceptions import DatasetPathError


def test_run_inspection(tmp_path):
    # Arrange
    root = tmp_path / "dataset"
    root.mkdir()

    output_dir = tmp_path / "outputs"

    image = Image.new("RGB", (100, 100))

    image.save(root / "001.jpg", format="JPEG")
    image.save(root / "002.jpg", format="PNG")

    (root / "003.png").write_bytes(b"broken image")
    (root / "readme.txt").touch()

    config = {"dataset_root": root, "extensions": [".jpg", ".png"], "recursive": True}

    # Act
    run_inspection(config, output_dir)

    # Assert
    csv_path = output_dir / "images_details.csv"
    json_path = output_dir / "summary.json"

    assert csv_path.exists()
    assert json_path.exists()

    with json_path.open("r", encoding="utf-8") as f:
        summary = json.load(f)

    assert summary["total"] == 3
    assert summary["valid"] == 2
    assert summary["invalid"] == 1
    assert summary["valid_rate"] == 0.6667

    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        records = list(csv.DictReader(f))

    assert len(records) == 3


def test_run_inspection_empty_dataset(tmp_path):
    # Arrange
    root = tmp_path / "dataset"
    root.mkdir()

    output_dir = tmp_path / "outputs"

    config = {"dataset_root": root, "extensions": [".jpg", ".png"], "recursive": True}

    # Act
    run_inspection(config, output_dir)

    # Assert
    csv_path = output_dir / "images_details.csv"
    json_path = output_dir / "summary.json"

    assert csv_path.exists()
    assert json_path.exists()

    with json_path.open("r", encoding="utf-8") as f:
        summary = json.load(f)

    assert summary["total"] == 0
    assert summary["valid"] == 0
    assert summary["invalid"] == 0
    assert summary["valid_rate"] is None

    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        records = list(csv.DictReader(f))

    assert len(records) == 0


def test_run_None_root(tmp_path):
    output_dir = tmp_path / "outputs"
    config = {
        "dataset_root": "no_such_directory",
        "extensions": [".jpg", ".png"],
        "recursive": True,
    }

    with pytest.raises(DatasetPathError):
        run_inspection(config, output_dir)


def test_run_non_recursive(tmp_path):
    # Arrange
    root = tmp_path / "dataset"
    root.mkdir()

    output_dir = tmp_path / "outputs"

    image = Image.new("RGB", (100, 100))

    image.save(root / "001.jpg", format="JPEG")
    image.save(root / "002.jpg", format="PNG")

    (root / "003.png").write_bytes(b"broken image")
    (root / "readme.txt").touch()

    sub_dir = root / "sub"
    sub_dir.mkdir()
    image.save(sub_dir / "004.jpg", format="JPEG")

    config = {"dataset_root": root, "extensions": [".jpg", ".png"], "recursive": False}

    # Act
    run_inspection(config, output_dir)

    # Assert
    csv_path = output_dir / "images_details.csv"
    json_path = output_dir / "summary.json"

    assert csv_path.exists()
    assert json_path.exists()

    with json_path.open("r", encoding="utf-8") as f:
        summary = json.load(f)

    assert summary["total"] == 3
