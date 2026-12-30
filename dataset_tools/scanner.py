from pathlib import Path
from .exceptions import DatasetPathError
import logging


logger=logging.getLogger(__name__)

class DatasetScanner:
   
    def __init__(
            self,
            root: str | Path,
            extensions: list[str],
            recursive: bool = True) -> None:
        """
        Initialize the DatasetScanner with the root directory.

        Args:
            root (str or Path): The root directory to scan.
            extensions (list): List of image file extensions to consider.
        """
        self.image_files:list[Path] = []
        self.root = Path(root)
        self.recursive=recursive
        self.extensions = set(ext.lower() for ext in extensions)

        if not self.root.exists():
            raise DatasetPathError(f"Root directory does not exist: {self.root}")

        if not self.root.is_dir():
            raise DatasetPathError(f"Root path is not a directory: {self.root}")


    def scan_images(self) -> list[Path]:
        """
        Scan the root directory for image files.
        """

        logger.info("Starting scan for image files in directory: %s", self.root)

        self.image_files : list[Path] = []
        files=(self.root.rglob("*") if self.recursive else self.root.iterdir())

        for file in files:
            if file.is_file() and file.suffix.lower() in self.extensions:
                self.image_files.append(file)
                logger.debug("Found image file:%s",file)

        self.image_files.sort()
        logger.info("Completed scan. Total image files found: %d", len(self.image_files))

        return self.image_files



   