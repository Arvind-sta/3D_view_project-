"""
Django settings for AI Car 3D View Creation Platform.

This file loads the appropriate settings based on the DJANGO_ENV environment variable.
- development: For local development
- production: For production deployment
- local: For machine-specific overrides (not committed to version control)

Usage:
    DJANGO_ENV=development python manage.py runserver
    DJANGO_ENV=production python manage.py runserver
"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Determine the environment
ENV = os.getenv('DJANGO_ENV', 'development').lower()

# Load the appropriate settings module
if ENV == 'production':
    from .config.settings.production import *
elif ENV == 'local':
    try:
        from .config.settings.local import *
    except ImportError:
        # Fall back to development if local doesn't exist
        from .config.settings.development import *
else:
    # Default to development
    from .config.settings.development import *