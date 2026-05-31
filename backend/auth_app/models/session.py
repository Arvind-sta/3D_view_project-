"""
Session model for tracking user sessions.

Stores refresh tokens and session information.
"""

import uuid
from django.db import models
from django.utils import timezone
from django.conf import settings


class UserSession(models.Model):
    """
    Model to track user sessions and refresh tokens.

    Each session corresponds to a login from a specific device/browser.
    """

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='sessions'
    )

    refresh_token = models.CharField(
        max_length=255,
        unique=True,
        help_text="Refresh token for this session"
    )

    device_info = models.CharField(
        max_length=255,
        blank=True,
        help_text="Information about the device/browser"
    )

    ip_address = models.GenericIPAddressField(
        null=True,
        blank=True,
        help_text="IP address of the session"
    )

    is_active = models.BooleanField(
        default=True,
        help_text="Whether this session is still active"
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="When this session was created"
    )

    expires_at = models.DateTimeField(
        help_text="When this session expires"
    )

    last_used = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Last time this session was used"
    )

    class Meta:
        db_table = 'user_sessions'
        verbose_name = 'User Session'
        verbose_name_plural = 'User Sessions'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} - {self.device_info or 'Unknown device'}"

    def is_expired(self):
        """
        Check if the session has expired.
        """
        return timezone.now() > self.expires_at

    def invalidate(self):
        """
        Invalidate this session.
        """
        self.is_active = False
        self.save(update_fields=['is_active'])

    def refresh(self):
        """
        Refresh the session expiration time.
        """
        from datetime import timedelta

        self.last_used = timezone.now()
        self.expires_at = timezone.now() + timedelta(
            days=settings.JWT_REFRESH_TOKEN_EXPIRE_DAYS
        )
        self.save(update_fields=['last_used', 'expires_at'])