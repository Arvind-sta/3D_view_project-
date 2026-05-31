"""
User-related models and utilities.
"""

from django.db import models
from django.contrib.auth.models import AbstractUser


class UserPreferences(models.Model):
    """
    Stores user-specific preferences and settings.
    """

    THEME_CHOICES = [
        ('light', 'Light'),
        ('dark', 'Dark'),
        ('auto', 'Auto'),
    ]

    user = models.OneToOneField(
        'auth_app.User',
        on_delete=models.CASCADE,
        related_name='preferences'
    )

    theme = models.CharField(
        max_length=10,
        choices=THEME_CHOICES,
        default='auto',
        help_text="UI theme preference"
    )

    # Notification settings
    email_notifications = models.BooleanField(default=True)
    reconstruction_complete_notifications = models.BooleanField(default=True)

    # Viewer preferences
    default_viewer_background = models.CharField(
        max_length=50,
        default='#1a1a1a',
        help_text="Default background color for 3D viewer"
    )

    auto_rotate_speed = models.FloatField(
        default=1.0,
        help_text="Auto-rotate speed multiplier"
    )

    class Meta:
        verbose_name = 'User Preferences'
        verbose_name_plural = 'User Preferences'

    def __str__(self):
        return f"Preferences for {self.user.username}"