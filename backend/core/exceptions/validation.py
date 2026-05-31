"""
Validation exceptions.

Specific exceptions for validation failures.
"""

from .base import ValidationError


class ImageValidationError(ValidationError):
    """
    Exception raised when image validation fails.
    """

    def __init__(self, message, image_info=None, details=None):
        details = details or {}
        if image_info:
            details['image'] = image_info
        super().__init__(message, 'IMAGE_VALIDATION_ERROR', details)


class FileSizeError(ValidationError):
    """
    Exception raised when file size exceeds limit.
    """

    def __init__(self, message, size=None, limit=None, details=None):
        details = details or {}
        if size:
            details['actual_size'] = size
        if limit:
            details['size_limit'] = limit
        super().__init__(message, 'FILE_SIZE_ERROR', details)


class FileFormatError(ValidationError):
    """
    Exception raised when file format is not allowed.
    """

    def __init__(self, message, format=None, allowed_formats=None, details=None):
        details = details or {}
        if format:
            details['format'] = format
        if allowed_formats:
            details['allowed_formats'] = allowed_formats
        super().__init__(message, 'FILE_FORMAT_ERROR', details)


class ImageQualityError(ValidationError):
    """
    Exception raised when image quality is insufficient.
    """

    def __init__(self, message, quality_score=None, min_required=None, details=None):
        details = details or {}
        if quality_score is not None:
            details['quality_score'] = quality_score
        if min_required:
            details['min_required'] = min_required
        super().__init__(message, 'IMAGE_QUALITY_ERROR', details)


class DimensionError(ValidationError):
    """
    Exception raised when image dimensions are invalid.
    """

    def __init__(self, message, width=None, height=None, min_width=None, min_height=None, details=None):
        details = details or {}
        if width:
            details['width'] = width
        if height:
            details['height'] = height
        if min_width:
            details['min_width'] = min_width
        if min_height:
            details['min_height'] = min_height
        super().__init__(message, 'DIMENSION_ERROR', details)