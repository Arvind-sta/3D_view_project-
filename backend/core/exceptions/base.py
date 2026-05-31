"""
Base exception classes for the application.

All custom exceptions should inherit from these base classes.
"""


class AppException(Exception):
    """
    Base exception for all application exceptions.

    Provides consistent error handling across the application.
    """

    def __init__(self, message, code='ERROR', details=None):
        self.message = message
        self.code = code
        self.details = details or {}
        super().__init__(self.message)

    def to_dict(self):
        """Convert exception to dictionary format."""
        return {
            'message': self.message,
            'code': self.code,
            'details': self.details
        }


class ValidationError(AppException):
    """
    Exception raised when validation fails.
    """

    def __init__(self, message, field=None, details=None):
        details = details or {}
        if field:
            details['field'] = field
        super().__init__(message, 'VALIDATION_ERROR', details)


class AuthenticationError(AppException):
    """
    Exception raised when authentication fails.
    """

    def __init__(self, message='Authentication failed', details=None):
        super().__init__(message, 'AUTHENTICATION_ERROR', details)


class AuthorizationError(AppException):
    """
    Exception raised when authorization fails.
    """

    def __init__(self, message='Access denied', details=None):
        super().__init__(message, 'AUTHORIZATION_ERROR', details)


class NotFoundError(AppException):
    """
    Exception raised when a resource is not found.
    """

    def __init__(self, resource, identifier=None, details=None):
        message = f"{resource} not found"
        if identifier:
            message = f"{resource} with id '{identifier}' not found"
        details = details or {}
        if identifier:
            details['identifier'] = str(identifier)
        super().__init__(message, 'NOT_FOUND', details)


class ConflictError(AppException):
    """
    Exception raised when there's a conflict (e.g., duplicate resource).
    """

    def __init__(self, message, resource=None, details=None):
        details = details or {}
        if resource:
            details['resource'] = resource
        super().__init__(message, 'CONFLICT', details)


class ProcessingError(AppException):
    """
    Exception raised when processing fails.
    """

    def __init__(self, message, stage=None, details=None):
        details = details or {}
        if stage:
            details['stage'] = stage
        super().__init__(message, 'PROCESSING_ERROR', details)


class RateLimitError(AppException):
    """
    Exception raised when rate limit is exceeded.
    """

    def __init__(self, message='Rate limit exceeded', retry_after=None, details=None):
        details = details or {}
        if retry_after:
            details['retry_after'] = retry_after
        super().__init__(message, 'RATE_LIMIT_ERROR', details)


class ConfigurationError(AppException):
    """
    Exception raised when there's a configuration error.
    """

    def __init__(self, message, setting=None, details=None):
        details = details or {}
        if setting:
            details['setting'] = setting
        super().__init__(message, 'CONFIGURATION_ERROR', details)