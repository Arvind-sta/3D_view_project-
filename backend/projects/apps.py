"""
Projects application configuration.
"""

from django.apps import AppConfig


class ProjectsConfig(AppConfig):
    """Configuration for the projects application."""

    default_auto_field = 'django.db.models.BigAutoField'
    name = 'backend.projects'
    verbose_name = 'Projects'

    def ready(self):
        """Initialize app."""
        pass  # Signals will be added later