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
    

    def __init__(self,files: list[Path]):
        """Store the input paths and initialize empty result lists.

        Args:
            files (list[Path] | None): Image paths in processing order. Use
                an empty list for no files, as validation cannot iterate None.
        """
        self.files=files
        self.images_detail=[]
        self.broken_images=[]
        

    def validate_image(self) -> tuple[list[ImageRecord],list[ImageRecord]]:
        """Reset past results, verify each image, and decode its first frame.

        Pillow requires reopening the file after verify() to load pixel data.
        The current size calculation stores KiB in the size_bytes field.

        Returns:
            tuple[list[ImageRecord], list[ImageRecord]]: Successful records
                followed by failure records, each in input order.

        Raises:
            TypeError: If files is None or the error handler tries to create
                a failure record without its required path.
        """
        self.images_detail=[]
        self.broken_images=[]

        for file in self.files:
            try:
                with Image.open(file) as img:
                    width,height=img.size
                    image_format=img.format
                    mode=img.mode
                    img.verify()
            
                with Image.open(file) as img:
                    img.load()

                image_detail=ImageRecord(str(file),image_format,width,height,mode,
                                         Path(file).stat().st_size,True)
            
                self.images_detail.append(image_detail)

            except(OSError,SyntaxError,ValueError,Image.DecompressionBombError) as e:
                self.broken_images.append(
                    ImageRecord(path=str(file),error=str(e)))
        
        return self.images_detail,self.broken_images
       
            