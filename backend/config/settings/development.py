"""
Development settings for AI Car 3D View Creation Platform.

Override base settings for local development environment.
"""

from .base import *

DEBUG = True

# Force disable SSL redirect in development
SECURE_SSL_REDIRECT = False

# Allow all hosts in development
ALLOWED_HOSTS = ['*']

# Disable password hashing optimization for faster development
PASSWORD_HASHERS = [
    'django.contrib.auth.hashers.MD5PasswordHasher',
]

# Email backend for development (console output)
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'

# CORS - allow all origins in development
CORS_ALLOW_ALL_ORIGINS = True

# Logging - more verbose in development
LOGGING['loggers']['django']['level'] = 'INFO'

# Disable static file compression in development
STATICFILES_STORAGE = 'whitenoise.storage.CompressedStaticFilesStorage'

# Celery - run tasks synchronously in development (no Redis needed)
CELERY_TASK_ALWAYS_EAGER = True
CELERY_TASK_EAGER_PROPAGATES = True