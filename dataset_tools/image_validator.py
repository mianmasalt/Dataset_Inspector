import logging
from pathlib import Path

from PIL import Image

from .records import ImageRecord

logger = logging.getLogger(__name__)


class ImageValidator:
    """Verify candidate images with Pillow and collect per-file results."""

    FORMAT_MAPPING = {
    ".jpg": "JPEG",
    ".jpeg": "JPEG",
    ".png": "PNG",
    ".bmp": "BMP",
    ".tif": "TIFF",
    ".tiff": "TIFF",
    ".gif": "GIF",
    ".webp": "WEBP",
}

    def validate_image(self, file: str | Path) -> ImageRecord:
        """Verify the image, and decode its first frame.

        Pillow requires reopening the file after verify() to load pixel data.
        The current size calculation stores Byte in the size_bytes field.

        Returns:
            The detail of image by ImageRecord
        """
        file = Path(file)
        size_bytes = None

        try:
            size_bytes = Path(file).stat().st_size

            with Image.open(file) as img:
                width, height = img.size
                imgae_extension=file.suffix.lower()
                image_format = img.format
                image_format_match=(image_format==self.FORMAT_MAPPING[imgae_extension])
                mode = img.mode
                img.verify()

            with Image.open(file) as img:
                img.load()

            return ImageRecord(
                path=str(file),
                extension=imgae_extension,
                format=image_format,
                format_match=image_format_match,
                width=width,
                height=height,
                mode=mode,
                size_bytes=size_bytes,
                valid=True,
            )

        except (OSError, SyntaxError, ValueError, Image.DecompressionBombError) as e:
            return ImageRecord(path=str(file), size_bytes=size_bytes, error=str(e))
