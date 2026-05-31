"""
Timestamp mixin for automatic timestamp management.

Use this mixin when you need timestamp fields but don't want to inherit
from the full BaseModel.
"""

from django.db import models
from django.utils import timezone


class TimestampMixin(models.Model):
    """
    Mixin that adds created_at and updated_at fields.

    Use this when:
    - You need timestamps but don't need UUID primary key
    - You're extending a third-party model
    - You need multiple inheritance with another primary key
    """

    created_at = models.DateTimeField(
        auto_now_add=True,
        default=timezone.now,
        help_text="Timestamp when the record was created"
    )

    updated_at = models.DateTimeField(
        auto_now=True,
        default=timezone.now,
        help_text="Timestamp when the record was last updated"
    )

    class Meta:
        abstract = True