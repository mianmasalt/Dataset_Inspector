import logging
from pathlib import Path

from PIL import Image

from .records import ImageRecord

logger = logging.getLogger(__name__)


class ImageValidator:
    """Verify images with Pillow and compare their formats with file extensions.

    Attributes:
        FORMAT_MAPPING: Expected Pillow format for each known lowercase suffix.
            For example, .jpg, .jpeg, and .jpe all map to JPEG.
    """

    FORMAT_MAPPING = {
        ".jpg": "JPEG",
        ".jpeg": "JPEG",
        ".png": "PNG",
        ".bmp": "BMP",
        ".tif": "TIFF",
        ".tiff": "TIFF",
        ".gif": "GIF",
        ".webp": "WEBP",
        ".jpe": "JPEG",
    }

    def validate_image(self, file: str | Path) -> ImageRecord:
        """Verify an image with Pillow, then reopen it to decode the first frame.

        A format mismatch does not invalidate the image. If the extension is
        missing or unknown, format_match is None.

        Args:
            file (str | Path): Path to the image to inspect.

        Returns:
            ImageRecord: Image metadata and the format comparison on success.
                If reading or validation fails, the record has valid=False
                and retains the path, lowercase extension, error message,
                and file size in bytes if available.
        """
        file = Path(file)
        size_bytes = None
        image_extension = file.suffix.lower()
        try:
            size_bytes = Path(file).stat().st_size

            with Image.open(file) as img:
                width, height = img.size
                image_format = img.format
                expected_format = self.FORMAT_MAPPING.get(image_extension)
                image_format_match = (
                    image_format == expected_format
                    if expected_format is not None
                    else None
                )
                mode = img.mode
                img.verify()

            with Image.open(file) as img:
                img.load()

            return ImageRecord(
                path=str(file),
                extension=image_extension,
                format=image_format,
                format_match=image_format_match,
                width=width,
                height=height,
                mode=mode,
                size_bytes=size_bytes,
                valid=True,
            )

        except (OSError, SyntaxError, ValueError, Image.DecompressionBombError) as e:
            return ImageRecord(
                path=str(file),
                extension=image_extension,
                size_bytes=size_bytes,
                error=str(e),
            )
