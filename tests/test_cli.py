import csv
import json
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

from examples.create_sample_dataset import create_sample_dataset
from paths import BASE_DIR


def run_cli(cwd, *args):
    return subprocess.run(
        [sys.executable, "-X", "utf8", str(BASE_DIR / "main.py"), *args],
        cwd=cwd,
        check=False,
        capture_output=True,
        encoding="utf-8",
        timeout=30,
    )


def test_cli_inspects_demo_dataset(tmp_path):
    root = tmp_path / "demo"
    create_sample_dataset(root)

    result = run_cli(tmp_path, "--root", str(root), "--experiment_name", "demo")

    assert result.returncode == 0, result.stderr
    run = tmp_path / "outputs" / "demo"
    settings = yaml.safe_load((run / "final_config.yaml").read_text(encoding="utf-8"))
    assert settings["dataset_root"] == str(root)
    assert settings["experiment_name"] == "demo"

    with (run / "images_details.csv").open(encoding="utf-8-sig", newline="") as file:
        rows = {
            Path(row["path"]).relative_to(root): row for row in csv.DictReader(file)
        }

    assert set(rows) == {
        Path("valid.jpg"),
        Path("valid.png"),
        Path("mismatch.png"),
        Path("corrupted.png"),
        Path("sub/nested.jpg"),
    }
    mismatch = rows[Path("mismatch.png")]
    assert mismatch["format"] == "JPEG"
    assert mismatch["format_match"] == "False"
    assert mismatch["valid"] == "True"
    assert mismatch["error"] == ""

    broken = rows[Path("corrupted.png")]
    assert broken["valid"] == "False"
    assert broken["format_match"] == ""
    assert broken["size_bytes"] == str((root / "corrupted.png").stat().st_size)
    assert broken["error"]

    summary = json.loads((run / "summary.json").read_text(encoding="utf-8"))
    assert summary == {
        "total": 5,
        "valid": 4,
        "invalid": 1,
        "valid_rate": 0.8,
        "known_size_bytes": sum((root / path).stat().st_size for path in rows),
        "format_counts": {"JPEG": 3, "PNG": 1},
        "resolution_counts": {"256x256": 4},
    }
    log = (run / "demo.log").read_text(encoding="utf-8")
    assert "corrupted.png" in log
    assert "Status:Success" in log


def test_cli_overrides_yaml_and_preserves_unspecified_options(tmp_path):
    root = tmp_path / "demo"
    create_sample_dataset(root)
    settings = {
        "dataset_root": str(root),
        "outputs": "reports",
        "extensions": [".png"],
        "recursive": True,
        "log_level": "DEBUG",
        "experiment_name": "filtered",
    }
    (tmp_path / "custom.yaml").write_text(yaml.safe_dump(settings), encoding="utf-8")

    result = run_cli(
        tmp_path, "--config", "custom.yaml", "--extensions", ".jpg", "--no-recursive"
    )

    assert result.returncode == 0, result.stderr
    run = tmp_path / "reports" / "filtered"
    saved = yaml.safe_load((run / "final_config.yaml").read_text(encoding="utf-8"))
    assert saved["extensions"] == [".jpg"]
    assert saved["recursive"] is False
    assert saved["log_level"] == "DEBUG"
    assert "DEBUG" in (run / "filtered.log").read_text(encoding="utf-8")
    with (run / "images_details.csv").open(encoding="utf-8-sig", newline="") as file:
        assert [row["path"] for row in csv.DictReader(file)] == [
            str(root / "valid.jpg")
        ]


@pytest.mark.parametrize("is_file", [False, True], ids=["missing", "file"])
def test_cli_rejects_invalid_root_before_creating_outputs(tmp_path, is_file):
    root = tmp_path / "dataset"
    if is_file:
        root.touch()

    result = run_cli(tmp_path, "--root", str(root))

    assert result.returncode != 0
    assert "dataset_root" in result.stderr
    assert not (tmp_path / "outputs").exists()


def test_cli_does_not_overwrite_existing_run(tmp_path):
    run = tmp_path / "outputs" / "existing"
    run.mkdir(parents=True)
    report = run / "summary.json"
    report.write_text("{}", encoding="utf-8")

    result = run_cli(tmp_path, "--root", str(tmp_path), "--experiment_name", "existing")

    assert result.returncode != 0
    assert "Experiment directory already exists" in result.stderr
    assert list(run.iterdir()) == [report]
    assert report.read_text(encoding="utf-8") == "{}"
