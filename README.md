# Dataset Inspector

A lightweight Python command-line tool for inspecting image
datasets before training computer vision models.

## Features

- Scan image files recursively or non-recursively.
- Filter files by configurable extensions.
- Detect corrupted or unreadable images.
- Extract image formats, dimensions, color modes and file sizes.
- Identify mismatches between file extensions and image formats.
- Generate CSV reports and JSON summaries.
- Support YAML configuration and command-line overrides.
- Save logs and configuration snapshots for each run.

## Installation

Clone the repository and enter the project directory.

```bash
git clone https://github.com/mianmasalt/Dataset_Inspector.git
cd Dataset_Inspector
```

Create a Conda environment.

```bash
conda create -n dataset_inspector python=3.12
conda activate dataset_inspector
```

Install the runtime dependencies.

```bash
python -m pip install -r requirements.txt
```

## Quick Start

### Generate the sample dataset

From the project root, run the following command once. The script uses Pillow
to create the sample files locally in `test_data/demo/`.

```bash
python examples/create_sample_dataset.py
```

The script stops with `FileExistsError` if `test_data/demo/` already exists.
Reuse the existing sample for later runs. To regenerate it, rename or move
the existing directory first.

| Sample file | What to expect |
|---|---|
| `valid.jpg`, `valid.png` | Two readable 256 × 256 RGB images with matching extensions. |
| `sub/nested.jpg` | A valid JPEG included by the default recursive scan. |
| `mismatch.png` | A readable JPEG with a PNG extension. It counts as valid. |
| `corrupted.png` | A file containing plain text. The inspector logs a warning and counts it as invalid. |
| `readme.txt` | Skipped because `.txt` is outside the default extension list. |

### Inspect the sample dataset

```bash
python main.py --root ./test_data/demo
```

The default scan writes the following results to `outputs/<timestamp>/summary.json`.

| Field | Value |
|---|---:|
| `total` | 5 |
| `valid` | 4 |
| `invalid` | 1 |
| `valid_rate` | 0.8 (80%) |

To inspect only top-level JPEG files, run the command below. Only
`valid.jpg` qualifies because the scanner filters by filename extension.

```bash
python main.py --root ./test_data/demo --extensions .jpg --no-recursive
```

## Configuration

The CLI loads [configs/default.yaml](configs/default.yaml) by default.
Use `--config path/to/settings.yaml` to select another file.

```yaml
dataset_root: "./data"

extensions:
    - ".jpg"
    - ".jpeg"
    - ".png"
    - ".bmp"
    - ".tif"
    - ".tiff"

recursive: true
log_level: "INFO"
experiment_name: null
outputs: "./outputs"
```

The inspector applies settings in the following order of priority, highest first.

1. Command-line arguments
2. YAML configuration
3. Built-in defaults

Relative `dataset_root` and `--root` paths start at the project root.
The directory must already exist. Relative `--config` and `outputs` paths
start at the current working directory.

## Outputs

Each run creates `<outputs>/<experiment_name>/`. A null `experiment_name`
generates a timestamp. If the run directory already exists, the CLI exits
without overwriting it.

- `images_details.csv` stores per-image inspection results.
- `summary.json` stores dataset-level statistics.
- `final_config.yaml` stores the effective configuration.
- `<experiment_name>.log` records execution details and errors.

### CSV fields

`images_details.csv` uses UTF-8 with a byte order mark (BOM). It contains a
header and one row per scanned file, including invalid images. When reading
the file with Python's `csv.DictReader`, use `encoding="utf-8-sig"` and
`newline=""`.

| Column | Meaning |
|---|---|
| `path` | Absolute path to the file when using the CLI. |
| `extension` | Lowercase filename suffix, including the dot, such as `.jpg`. |
| `format` | Image format detected by Pillow, such as `JPEG` or `PNG`. Blank on validation failure. |
| `format_match` | `True` for a matching extension, `False` for a mismatch. Blank if validation fails or the extension has no known format mapping. |
| `width` | Image width in pixels. Blank on validation failure. |
| `height` | Image height in pixels. Blank on validation failure. |
| `mode` | Pillow pixel mode, such as `RGB` or `L`. Blank on validation failure. |
| `size_bytes` | File size in bytes, including for invalid files. Blank if the size could not be read. |
| `valid` | `True` if Pillow verifies the file and decodes its first frame. `False` otherwise. |
| `error` | Failure message for an invalid file. Blank on success. |

For example, `mismatch.png` has `format=JPEG`, `format_match=False` and
`valid=True`. The row for `corrupted.png` has `valid=False`, a blank
`format_match` and an error message.

## Development

Install the development dependencies.

```bash
python -m pip install -r requirements-dev.txt
```

Run the automated tests. They create their own temporary datasets and
do not require the sample directory.

```bash
python -m pytest -v
```

Generate a coverage report.

```bash
python -m pytest --cov=dataset_tools --cov-report=term-missing
```

## Limitations

- File discovery is based on filename extensions.
- Files with unsupported extensions are skipped during scanning.
- An image format mismatch does not automatically invalidate
  an otherwise readable image.
