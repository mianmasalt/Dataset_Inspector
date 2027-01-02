# Dataset Inspector

A lightweight Python command-line tool for inspecting image
datasets before training computer vision models.

## Features

- Scan image files recursively or non-recursively.
- Filter files by configurable extensions.
- Detect corrupted or unreadable images.
- Extract image formats, dimensions,color modes and file sizes.
- Identify mismatches between file extensions and image formats.
- Generate CSV reports and JSON summaries.
- Support YAML configuration and command-line overrides.
- Save logs and configuration snapshots for each run.

## Installation

Clone the repository:

'''bash
git clone https://github.com/mianmasalt/Dataset_Inspector.git
cd Dataset_Inspector
'''

Create a Conda environment:

'''bash
conda create -n dataset_inspector python=3.12
conda activate dataset_inspector
'''

Install runtime dependencies:

'''bash
python -m pip install -r requirements.txt
'''

## Quick Start

Prepare an image dataset and run:

'''bash
python main.py --root ./data
'''

Scan only the top-level directory:

'''bash
python main.py --root ./data --no-recursive
'''

Scan selected image extensions:

'''bash
python main.py --root ./data --extensions .jpg .png
'''

Display all available options:

```bash
python main.py --help
```

## Configuration

The default ocnfiguration is stored in
'configs/default.yaml'

'''yaml
dataset_rooot: "./data"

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
'''

Configuration priority, from highest to lowest:

1. Command-line arguments
2. YAML configuration
3. Built-in defaults

## Outputs

Each execution creates a separate output directory.

- `images_details.csv` stores per-image inspection results.
- `summary.json` stores dataset-level statistics.
- `final_config.yaml` stores the effective configuration.
- Log files record execution details and errors.


## Development

Install development dependencies:

```bash
python -m pip install -r requirements-dev.txt
```

Run automated tests:

```bash
python -m pytest -v
```

Generate a coverage report:

```bash
python -m pytest --cov=dataset_tools --cov-report=term-missing
```

## Limitations

- File discovery is based on filename extensions.
- Files with unsupported extensions are skipped during scanning.
- An image format mismatch does not automatically invalidate
  an otherwise readable image.
