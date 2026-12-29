import csv
import json

from pathlib import Path
from collections import Counter
from dataclasses import asdict,fields
from .records import ImageRecord

class DatasetReporter:
    """Collect image records and produce detail and summary CSV reports.

    Attributes:
        output_dir (Path): Directory used for both reports.
        records (list[ImageRecord]): All records in insertion order, including
            unsuccessful inspections.
    """
   

    def __init__(self,output_dir : str | Path) -> None:
        """Create the report directory and initialize an empty collection.

        Args:
            output_dir (str | Path): Destination directory. Missing parent
                directories are created as needed.

        Raises:
            OSError: If the directory cannot be created or is a file.
        """
        self.output_dir=Path(output_dir)
        self.output_dir.mkdir(parents=True,exist_ok=True)

        self.records:list[ImageRecord] = []

    def add_record(self,record : ImageRecord) -> None:
        """Append an inspection result without copying or deduplicating it.

        Args:
            record (ImageRecord): A successful or failed inspection.
        """
        self.records.append(record)


    def generate_summary(self) -> dict:
        """Summarize all records and group valid images by format and pixel count.

        Returns:
            dict: Total, valid, and invalid counts plus valid_rate, a fraction
                rounded to four decimal places or None for an empty collection.
                known_size_bytes sums all available size_bytes values without
                unit conversion. format_counts uses Pillow format names and
                resolution_counts uses width times height as its key.

        Raises:
            TypeError: If a record marked valid lacks a width or height.
        """
        
        valid_records=[record for record in self.records if record.valid]
        total=len(self.records)
        valid_count=len(valid_records)
        invalid_count=total- valid_count
    
        format_counts=Counter(record.format for record in valid_records)
    
        resolution_counts=Counter(f"{record.width}x{record.height}" for record in valid_records)
    
        total_bytes=sum(record.size_bytes or 0 for record in self.records)
    
        summary={"total":total,"valid":valid_count,"invalid":invalid_count,
                "valid_rate":(round(valid_count/total,4) if total else None),
                "known_size_bytes":total_bytes,"format_counts":dict(format_counts),
                "resolution_counts":dict(resolution_counts)}
        return summary
    
    def save_csv(self) -> tuple[Path,Path]:
        """Write images_details.csv and summary.csv in UTF-8 with a BOM.

        Files are opened in overwrite mode without a header row. Detail rows
        follow insertion order and use the field order of ImageRecord.

        Returns:
            tuple[Path, Path]: Paths to the detail and summary files, in order,
                if both writes succeed.

        Raises:
            OSError: If a report cannot be opened or written.
            TypeError: If a valid record lacks image dimensions.
            AttributeError: The current summary writer treats dictionary keys
                as rows and fails after writing the detail file.
        """
        csv_path=self.output_dir/"images_details.csv"
        summary_path=self.output_dir/"summary.csv"

        filed_names_record=[item.name for item in fields(ImageRecord)]

        summary=self.generate_summary()
        filed_names_summary=list(summary.keys())

        with csv_path.open("w",newline="",encoding="utf-8-sig") as file:
            writer=csv.DictWriter(file,fieldnames=filed_names_record)
            writer.writerows(asdict(record) for record in self.records)

        with summary_path.open("w",newline="",encoding="utf-8-sig") as file:
             writer=csv.DictWriter(file,fieldnames=filed_names_summary)
             writer.writerow(summary)

        return csv_path,summary_path

   






        