from dataclasses import dataclass


@dataclass
class ImageRecord:
    """Store the inspection result for one image file.

    Attributes:
        path: Path to the inspected file.
        extension: Lowercase file suffix including the leading dot, an empty
            string for a file without a suffix, or None if unrecorded.
        format: Image format identified by Pillow, such as JPEG or PNG.
        format_match: True if the detected format matches the extension,
            False if it differs, or None if the extension is unmapped or
            validation failed.
        width: Image width in pixels, if known.
        height: Image height in pixels, if known.
        mode: Pillow pixel mode, such as RGB or L, if known.
        size_bytes: File size on disk in bytes, if known.
        valid: Whether verification and first-frame decoding succeeded,
            regardless of format_match.
        error: Failure message, or an empty string when no error was recorded.
    """

    path: str
    extension: str | None = None
    format: str | None = None
    format_match: bool | None = None
    width: int | None = None
    height: int | None = None
    mode: str | None = None
    size_bytes: int | None = None

    valid: bool = False
    error: str = ""
