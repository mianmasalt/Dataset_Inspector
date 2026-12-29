class DatasetInspectorError(Exception):
    """Base exception for dataset inspection errors."""
    pass

class DatasetPathError(DatasetInspectorError):
    """Indicate an invalid dataset root or a missing dataset directory."""
    pass

class ImageValidationError(DatasetInspectorError):
    """Represent a failure to validate an image."""
    pass

class OutputsPathError(DatasetInspectorError):
    """Indicate an invalid output directory setting or experiment name."""
