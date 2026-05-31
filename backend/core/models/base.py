"""
Abstract base model with UUID primary key.

All models in the project should inherit from this BaseModel to ensure
consistent ID handling and timestamp management.
"""

import uuid
from django.db import models


class BaseModel(models.Model):
    """
    Abstract base model that provides:
    - UUID primary key
    - Created timestamp
    - Updated timestamp

    All project models should inherit from this class.
    """

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        help_text="Unique identifier (UUID)"
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Timestamp when the record was created"
    )

    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Timestamp when the record was last updated"
    )

    class Meta:
        abstract = True
        ordering = ['-created_at']

    def __str__(self):
        """
        Return string representation using the model's primary key.
        """
        return str(self.id)