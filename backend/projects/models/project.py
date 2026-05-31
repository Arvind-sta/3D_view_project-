"""
Project model.

Represents a 3D reconstruction project.
"""

from django.db import models
from django.conf import settings
from backend.core.models import BaseModel


class Project(BaseModel):
    """
    Project model representing a 3D reconstruction project.

    Each project contains multiple images that will be used
    to create a 3D model.
    """

    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='projects',
        help_text="User who owns this project"
    )

    name = models.CharField(
        max_length=255,
        help_text="Project name"
    )

    description = models.TextField(
        blank=True,
        help_text="Project description"
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='draft',
        help_text="Project status"
    )

    # Statistics
    image_count = models.PositiveIntegerField(
        default=0,
        help_text="Number of images in this project"
    )

    model_id = models.UUIDField(
        null=True,
        blank=True,
        help_text="ID of the generated 3D model"
    )

    # Metadata
    is_public = models.BooleanField(
        default=False,
        help_text="Whether the project is publicly visible"
    )

    tags = models.JSONField(
        default=list,
        help_text="Project tags for filtering"
    )

    class Meta:
        db_table = 'projects_project'
        verbose_name = 'Project'
        verbose_name_plural = 'Projects'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', '-created_at']),
            models.Index(fields=['status']),
        ]

    def __str__(self):
        return f"{self.name} ({self.status})"

    @property
    def can_upload(self):
        """Check if images can be uploaded to this project."""
        return self.status == 'draft'

    @property
    def can_reconstruct(self):
        """Check if reconstruction can be started."""
        return self.status == 'draft' and self.image_count >= 4

    def add_image(self):
        """Increment image count."""
        self.image_count += 1
        self.save(update_fields=['image_count'])

    def remove_image(self):
        """Decrement image count."""
        if self.image_count > 0:
            self.image_count -= 1
            self.save(update_fields=['image_count'])