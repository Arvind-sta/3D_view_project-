"""
Authentication application configuration.
"""

from django.apps import AppConfig


class AuthAppConfig(AppConfig):
    """Configuration for the authentication application."""

    default_auto_field = 'django.db.models.BigAutoField'
    name = 'backend.auth_app'
    verbose_name = 'Authentication'