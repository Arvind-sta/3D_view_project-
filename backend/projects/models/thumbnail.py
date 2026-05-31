"""
Thumbnail model.

Stores generated thumbnails for project images.
"""

from django.db import models
from backend.core.models import BaseModel


class Thumbnail(BaseModel):
    """
    Thumbnail model for storing generated thumbnails.

    Multiple thumbnail sizes can be generated for each image.
    """

    SIZE_CHOICES = [
        ('small', 'Small (150x150)'),
        ('medium', 'Medium (300x300)'),
        ('large', 'Large (600x600)'),
    ]

    image = models.ForeignKey(
        'projects.ProjectImage',
        on_delete=models.CASCADE,
        related_name='thumbnails',
        help_text="Original image"
    )

    file = models.ImageField(
        upload_to='thumbnails/%Y/%m/%d/',
        help_text="Thumbnail file"
    )

    size = models.CharField(
        max_length=10,
        choices=SIZE_CHOICES,
        help_text="Thumbnail size category"
    )

    width = models.PositiveIntegerField(
        help_text="Thumbnail width in pixels"
    )

    height = models.PositiveIntegerField(
        help_text="Thumbnail height in pixels"
    )

    class Meta:
        db_table = 'projects_thumbnail'
        verbose_name = 'Thumbnail'
        verbose_name_plural = 'Thumbnails'
        ordering = ['-created_at']
        unique_together = [['image', 'size']]

    def __str__(self):
        return f"Thumbnail {self.size} for {self.image_id}"

    @property
    def url(self):
        """Get the thumbnail URL."""
        return self.file.url