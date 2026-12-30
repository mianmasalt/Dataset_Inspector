class DatasetInspectorError(Exception):
    """Base exception for dataset inspection errors."""


class DatasetPathError(DatasetInspectorError):
    """Indicate an invalid dataset root or a missing dataset directory."""


class ImageValidationError(DatasetInspectorError):
    """Represent a failure to validate an image."""


class OutputsPathError(DatasetInspectorError):
    """Indicate an invalid output directory setting or experiment name."""
