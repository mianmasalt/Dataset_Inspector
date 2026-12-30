from pathlib import Path
import logging

from PIL import Image,UnidentifiedImageError

from .exceptions import ImageValidationError, DatasetPathError
from .records import ImageRecord

logger=logging.getLogger(__name__)

class ImageValidator:
    """Verify candidate images with Pillow and collect per-file results.

    Attributes:
        images_detail (list[ImageRecord]): Images that passed verification
            and decoding during the latest run.
        broken_images (list[ImageRecord]): Failure records for the latest run.
    """
  

    def validate_image(file : str | Path) -> ImageRecord:
        """Reset past results, verify each image, and decode its first frame.

        Pillow requires reopening the file after verify() to load pixel data.
        The current size calculation stores Byte in the size_bytes field.

        Returns:
            tuple[list[ImageRecord], list[ImageRecord]]: Successful records
                followed by failure records, each in input order.

        Raises:
            TypeError: If files is None or the error handler tries to create
                a failure record without its required path.
        """
        file=Path(file)
        size_bytes=None
        try:
            with Image.open(file) as img:
                width,height=img.size
                image_format=img.format
                mode=img.mode
                size_bytes=Path(file).stat().st_size
                img.verify()
        
            with Image.open(file) as img:
                img.load()

            image_detail=ImageRecord(path=str(file),format=image_format,
                                        width=width,height=height,
                                        mode=mode,
                                        size_bytes=size_bytes,
                                        valid=True)
        
            return image_detail

        except(OSError,SyntaxError,ValueError,Image.DecompressionBombError) as e:
            return ImageRecord(path=str(file),size_bytes=size_bytes,error=str(e))
        
       
            