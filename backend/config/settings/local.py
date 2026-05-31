"""
Local settings for AI Car 3D View Creation Platform.

Machine-specific overrides. This file should NOT be committed to version control.
"""

from .development import *

# Local-specific database (using SQLite for simplicity)
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# Use console email backend
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'

# Allow all hosts locally
ALLOWED_HOSTS = ['*']

# More verbose logging for local development
LOGGING['loggers']['django']['level'] = 'INFO'