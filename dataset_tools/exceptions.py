class DatasetInspectorError(Exception):
    """Base class for exceptions in this module."""

    pass


class DatasetPathError(DatasetInspectorError):
    """Exception raised for errors in the dataset path."""

    pass


class ImageValidationError(DatasetInspectorError):
    """Exception raised for errors in image validation."""

    pass


class OutputsPathError(DatasetInspectorError):
    pass
