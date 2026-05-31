"""
Reconstruction application configuration.
"""

from django.apps import AppConfig


class ReconstructionConfig(AppConfig):
    """Configuration for the reconstruction application."""

    default_auto_field = 'django.db.models.BigAutoField'
    name = 'backend.reconstruction'
    verbose_name = '3D Reconstruction'

    def ready(self):
        """Initialize app."""
        pass  # Signals will be added later