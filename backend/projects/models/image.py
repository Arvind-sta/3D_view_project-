"""
Image model.

Represents an image uploaded to a project.
"""

from django.db import models
from django.conf import settings
from backend.core.models import BaseModel


class ProjectImage(BaseModel):
    """
    Image model for storing uploaded project images.

    Each image is associated with a project and has metadata
    about the camera angle and quality.
    """

    ANGLE_CHOICES = [
        ('front', 'Front'),
        ('front_left', 'Front Left'),
        ('front_right', 'Front Right'),
        ('side_left', 'Side Left'),
        ('side_right', 'Side Right'),
        ('rear', 'Rear'),
        ('rear_left', 'Rear Left'),
        ('rear_right', 'Rear Right'),
        ('top', 'Top'),
        ('bottom', 'Bottom'),
        ('unknown', 'Unknown'),
    ]

    QUALITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
    ]

    project = models.ForeignKey(
        'projects.Project',
        on_delete=models.CASCADE,
        related_name='images',
        help_text="Project this image belongs to"
    )

    file = models.ImageField(
        upload_to='uploads/%Y/%m/%d/',
        help_text="Uploaded image file"
    )

    thumbnail = models.ImageField(
        upload_to='thumbnails/%Y/%m/%d/',
        null=True,
        blank=True,
        help_text="Thumbnail version of the image"
    )

    angle = models.CharField(
        max_length=20,
        choices=ANGLE_CHOICES,
        default='unknown',
        help_text="Camera angle/direction"
    )

    # Image metadata
    width = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text="Image width in pixels"
    )

    height = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text="Image height in pixels"
    )

    file_size = models.BigIntegerField(
        null=True,
        blank=True,
        help_text="File size in bytes"
    )

    format = models.CharField(
        max_length=10,
        blank=True,
        help_text="Image format (JPEG, PNG, etc.)"
    )

    # Quality assessment
    quality = models.CharField(
        max_length=10,
        choices=QUALITY_CHOICES,
        default='medium',
        help_text="Image quality assessment"
    )

    quality_score = models.FloatField(
        null=True,
        blank=True,
        help_text="Quality score from 0 to 1"
    )

    is_valid = models.BooleanField(
        default=True,
        help_text="Whether the image passed validation"
    )

    validation_message = models.TextField(
        blank=True,
        help_text="Validation message if not valid"
    )

    # EXIF data
    exif_data = models.JSONField(
        default=dict,
        blank=True,
        help_text="EXIF metadata from the image"
    )

    class Meta:
        db_table = 'projects_image'
        verbose_name = 'Project Image'
        verbose_name_plural = 'Project Images'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['project', '-created_at']),
            models.Index(fields=['angle']),
            models.Index(fields=['is_valid']),
        ]

    def __str__(self):
        return f"Image {self.id} - {self.angle}"

    @property
    def file_url(self):
        """Get the URL of the image file."""
        if self.file:
            return self.file.url
        return None

    @property
    def thumbnail_url(self):
        """Get the URL of the thumbnail."""
        if self.thumbnail:
            return self.thumbnail.url
        return self.file_url