"""
Exceptions package.
"""

from .base import (
    AppException,
    ValidationError,
    AuthenticationError,
    AuthorizationError,
    NotFoundError,
    ConflictError,
    ProcessingError,
    RateLimitError,
    ConfigurationError,
)
from .validation import (
    ImageValidationError,
    FileSizeError,
    FileFormatError,
    ImageQualityError,
    DimensionError,
)

__all__ = [
    'AppException',
    'ValidationError',
    'AuthenticationError',
    'AuthorizationError',
    'NotFoundError',
    'ConflictError',
    'ProcessingError',
    'RateLimitError',
    'ConfigurationError',
    'ImageValidationError',
    'FileSizeError',
    'FileFormatError',
    'ImageQualityError',
    'DimensionError',
]