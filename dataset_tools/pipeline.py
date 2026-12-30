import logging
from pathlib import Path
from typing import Any

from .image_validator import ImageValidator
from .reporter import DatasetReporter
from .scanner import DatasetScanner

logger = logging.getLogger(__name__)


def run_inspection(
    config: dict[str:Any],
    output_dir: str | Path,
) -> None:
    """Run the dataset inspection pipeline.
    Args:
        config:Validated inspection configuration.
        output_dir:Directory for inspection reports.

    Returns:
        A dictionary containing dataset statistics.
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
