from dataclasses import dataclass


@dataclass
class ImageRecord:
    """Store the inspection result for one image file.

    Attributes:
        path: Path to the inspected file.
        format: Image format identified by Pillow, such as JPEG or PNG.
        width: Image width in pixels, if known.
        height: Image height in pixels, if known.
        mode: Pillow pixel mode, such as RGB or L, if known.
        size_bytes: File size on disk in bytes, if known.
        valid: Whether the file passed verification and decoding.
        error: Failure message, or an empty string when no error was recorded.
    """

    path: str
    extension:str | None = None
    format: str | None = None
    format_match: bool | None =None
    width: int | None = None
    height: int | None = None
    mode: str | None = None
    size_bytes: int | None = None

    valid: bool = False
    error: str = ""
