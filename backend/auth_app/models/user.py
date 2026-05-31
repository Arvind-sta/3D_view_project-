"""
Custom User model for the AI Car 3D View Creation Platform.

Extends Django's AbstractUser to add custom fields and functionality.
"""

import uuid
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone


class User(AbstractUser):
    """
    Custom user model extending Django's AbstractUser.

    Additional fields:
    - avatar: User profile picture
    - bio: User biography
    - phone: Phone number
    - date_of_birth: Date of birth
    - last_activity: Track user's last activity
    - is_verified: Email verification status
    """

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    avatar = models.ImageField(
        upload_to='avatars/',
        null=True,
        blank=True,
        help_text="User profile picture"
    )

    bio = models.TextField(
        max_length=500,
        blank=True,
        help_text="User biography"
    )

    phone = models.CharField(
        max_length=20,
        blank=True,
        help_text="Phone number"
    )

    date_of_birth = models.DateField(
        null=True,
        blank=True,
        help_text="Date of birth"
    )

    last_activity = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Last activity timestamp"
    )

    is_verified = models.BooleanField(
        default=False,
        help_text="Whether the user's email has been verified"
    )

    # Account settings
    receive_newsletter = models.BooleanField(
        default=True,
        help_text="Whether user wants to receive newsletter"
    )

    class Meta:
        db_table = 'users'
        verbose_name = 'User'
        verbose_name_plural = 'Users'
        ordering = ['-date_joined']

    def __str__(self):
        return self.username

    def update_activity(self):
        """
        Update the last_activity timestamp to current time.
        """
        self.last_activity = timezone.now()
        self.save(update_fields=['last_activity'])

    @property
    def full_name(self):
        """
        Return the user's full name.
        """
        if self.first_name or self.last_name:
            return f"{self.first_name} {self.last_name}".strip()
        return self.username

    def get_avatar_url(self):
        """
        Return the avatar URL or default avatar.
        """
        if self.avatar:
            return self.avatar.url
        return None