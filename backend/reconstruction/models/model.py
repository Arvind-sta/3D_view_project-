"""
3D Model model.

Represents a generated 3D model.
"""

from django.db import models
from django.conf import settings
from backend.core.models import BaseModel


class ReconstructionModel(BaseModel):
    """
    3D Model representing a reconstructed car model.

    Stores metadata about generated 3D models and their files.
    """

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]

    project = models.OneToOneField(
        'projects.Project',
        on_delete=models.CASCADE,
        related_name='model',
        help_text="Project this model was generated from"
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='models',
        help_text="User who owns this model"
    )

    name = models.CharField(
        max_length=255,
        help_text="Model name"
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending',
        help_text="Model generation status"
    )

    progress = models.PositiveIntegerField(
        default=0,
        help_text="Generation progress (0-100)"
    )

    # Stage information
    current_stage = models.CharField(
        max_length=50,
        blank=True,
        help_text="Current processing stage"
    )

    stage_progress = models.JSONField(
        default=dict,
        help_text="Progress for each processing stage"
    )

    # Output files
    obj_file = models.FileField(
        upload_to='models/obj/',
        null=True,
        blank=True,
        help_text="OBJ format file"
    )

    gltf_file = models.FileField(
        upload_to='models/gltf/',
        null=True,
        blank=True,
        help_text="GLTF/GLB format file"
    )

    ply_file = models.FileField(
        upload_to='models/ply/',
        null=True,
        blank=True,
        help_text="PLY point cloud file"
    )

    thumbnail = models.ImageField(
        upload_to='models/thumbnails/',
        null=True,
        blank=True,
        help_text="Model preview thumbnail"
    )

    # Texture files stored as JSON
    texture_files = models.JSONField(
        default=dict,
        blank=True,
        help_text="Texture file paths"
    )

    # Statistics
    vertex_count = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text="Number of vertices"
    )

    face_count = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text="Number of faces/triangles"
    )

    file_size = models.BigIntegerField(
        null=True,
        blank=True,
        help_text="Total file size in bytes"
    )

    # Celery task tracking
    task_id = models.CharField(
        max_length=255,
        blank=True,
        help_text="Celery task ID for tracking"
    )

    # Error information
    error_message = models.TextField(
        blank=True,
        help_text="Error message if processing failed"
    )

    # Timestamps
    started_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="When processing started"
    )

    completed_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="When processing completed"
    )

    class Meta:
        db_table = 'reconstruction_model'
        verbose_name = '3D Model'
        verbose_name_plural = '3D Models'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', '-created_at']),
            models.Index(fields=['status']),
        ]

    def __str__(self):
        return f"{self.name} ({self.status})"

    @property
    def is_processing(self):
        """Check if model is still processing."""
        return self.status == 'processing'

    @property
    def is_ready(self):
        """Check if model is ready for viewing."""
        return self.status == 'completed' and self.gltf_file

    @property
    def model_url(self):
        """Get the model file URL (prefers GLTF, falls back to OBJ)."""
        if self.gltf_file:
            return self.gltf_file.url
        if self.obj_file:
            return self.obj_file.url
        return None