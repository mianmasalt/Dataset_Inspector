import logging
from pathlib import Path
from typing import Any

from .image_validator import ImageValidator
from .reporter import DatasetReporter
from .scanner import DatasetScanner

logger = logging.getLogger(__name__)


def run_inspection(
    config: dict[str, Any],
    output_dir: str | Path,
) -> None:
    """Scan the dataset and write per-file CSV details and a JSON summary.

    Log a warning for each invalid image, keep its CSV row, and count it
    in the summary.

    Args:
        config (dict[str, Any]): Scan settings with dataset_root, extensions,
            and recursive.
        output_dir (str | Path): Directory for images_details.csv and
            summary.json. Missing directories are created as needed.

    Raises:
        KeyError: If a required scan setting is missing.
        DatasetPathError: If the dataset root is missing or is not a directory.
        OSError: If scanning, creating the report directory, or writing a
            report fails.
    """

    scanner = DatasetScanner(
        root=config["dataset_root"],
        extensions=config["extensions"],
        recursive=config["recursive"],
    )

    validator = ImageValidator()

    reporter = DatasetReporter(output_dir)

    image_files = scanner.scan_images()

    for image_path in image_files:
        record = validator.validate_image(image_path)

        reporter.add_record(record)

        if not record.valid:
            logger.warning("Invalid image: %s | %s", record.path, record.error)

    csv_path = reporter.save_csv()

    json_path = reporter.save_json()

    logger.info("CSV saved to: %s", csv_path)
    logger.info("JSON saved to %s", json_path)
