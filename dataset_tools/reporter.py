import csv
import json
from collections import Counter
from dataclasses import asdict, fields
from pathlib import Path

from .records import ImageRecord


class DatasetReporter:
    """Collect image records and write a CSV detail report and a JSON summary.

    Attributes:
        output_dir (Path): Directory used for both reports.
        records (list[ImageRecord]): All records in insertion order, including
            unsuccessful inspections.
    """

    def __init__(self, output_dir: str | Path) -> None:
        """Create the report directory and initialize an empty collection.

        Args:
            output_dir (str | Path): Destination directory. Missing parent
                directories are created as needed.

        Raises:
            OSError: If the directory cannot be created or is a file.
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        self.records: list[ImageRecord] = []

    def add_record(self, record: ImageRecord) -> None:
        """Append an inspection result without copying or deduplicating it.

        Args:
            record (ImageRecord): A successful or failed inspection.
        """
        self.records.append(record)

    def generate_summary(self) -> dict:
        """Summarize all records and group valid images by format and resolution.

        Returns:
            dict: Total, valid, and invalid counts plus valid_rate, a fraction
                rounded to four decimal places or None for an empty collection.
                known_size_bytes includes all known file sizes, even for invalid
                images. For valid images, format_counts uses Pillow format names
                and resolution_counts uses strings such as "1920x1080".
        """

        valid_records = [record for record in self.records if record.valid]
        total = len(self.records)
        valid_count = len(valid_records)
        invalid_count = total - valid_count

        format_counts = Counter(record.format for record in valid_records)

        resolution_counts = Counter(
            f"{record.width}x{record.height}" for record in valid_records
        )

        total_bytes = sum(record.size_bytes or 0 for record in self.records)

        summary = {
            "total": total,
            "valid": valid_count,
            "invalid": invalid_count,
            "valid_rate": (round(valid_count / total, 4) if total else None),
            "known_size_bytes": total_bytes,
            "format_counts": dict(format_counts),
            "resolution_counts": dict(resolution_counts),
        }
        return summary

    def save_csv(self) -> Path:
        """Write images_details.csv in UTF-8 with a BOM.

        Overwrite the file with a header in ImageRecord field order, followed
        by one row per record in insertion order, including invalid images.

        Returns:
            Path: Path to the CSV detail report.

        Raises:
            OSError: If the CSV file cannot be opened or written.
        """
        csv_path = self.output_dir / "images_details.csv"

        field_names_record = [item.name for item in fields(ImageRecord)]

        with csv_path.open("w", newline="", encoding="utf-8-sig") as file:
            writer = csv.DictWriter(file, fieldnames=field_names_record)
            writer.writeheader()
            writer.writerows(asdict(record) for record in self.records)

        return csv_path

    def save_json(self) -> Path:
        """Write the dataset summary to summary.json in UTF-8, overwriting it.

        Returns:
            Path: Path to the JSON summary.

        Raises:
            OSError: If the JSON file cannot be opened or written.
        """
        summary_path = self.output_dir / "summary.json"
        summary = self.generate_summary()

        with summary_path.open("w", encoding="utf-8") as file:
            json.dump(summary, file, indent=4, ensure_ascii=False)

        return summary_path
