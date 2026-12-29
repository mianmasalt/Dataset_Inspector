from pathlib import Path
from .exceptions import DatasetPathError
import logging


logger=logging.getLogger(__name__)

class DatasetScanner:
    """Find candidate images by file extension without opening the files.

    Attributes:
        image_files (list[Path]): Sorted results of the most recent scan,
            initially empty.
    """
   
    def __init__(
            self,
            root: str | Path,
            extensions: list[str],
            recursive: bool = True) -> None:
        """Set the search scope and check that the root directory exists.

        Args:
            root (str | Path): Directory to scan.
            extensions (list[str]): Case-insensitive suffixes including the
                leading dot, such as .jpg and .png.
            recursive (bool): Include files in subdirectories when True.

        Raises:
            DatasetPathError: If root does not exist or is not a directory.
        """
        self.image_files=[]
        self.root = Path(root)
        self.recursive=recursive
        self.extensions = set(ext.lower() for ext in extensions)

        if not self.root.exists():
            raise DatasetPathError(f"Root directory does not exist: {self.root}")

        if not self.root.is_dir():
            raise DatasetPathError(f"Root path is not a directory: {self.root}")


    def scan_images(self) -> list[Path]:
        """Refresh the list of files matching the configured extensions.

        Returns:
            list[Path]: Sorted paths to matching files, also stored in
                image_files. An empty list indicates no matches.
        """

        logger.info("Starting scan for image files in directory: %s", self.root)

        self.image_files=[]
        files=(self.root.rglob("*") if self.recursive else self.root.iterdir())

        for file in files:
            if file.is_file() and file.suffix.lower() in self.extensions:
                self.image_files.append(file)
                logger.debug("Found image file:%s",file)

        self.image_files.sort()
        logger.info("Completed scan. Total image files found: %d", len(self.image_files))
        
        return self.image_files

    def count_by_format(self) ->dict:
        """Count files from the most recent scan by lowercase suffix.

        Returns:
            dict[str, int]: Counts keyed by suffix, including the leading dot.
                Aliases such as .jpg and .jpeg are counted separately. Before
                the first scan the result is empty.
        """

        result={}

        for path in self.image_files:
            suffix=path.suffix.lower()
            result[suffix]=result.get(suffix,0)+1

        return result


   