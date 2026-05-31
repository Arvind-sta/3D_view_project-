"""
Reconstruction task model.

Tracks async reconstruction tasks.
"""

from django.db import models
from backend.core.models import BaseModel


class ReconstructionTask(BaseModel):
    """
    Task model for tracking reconstruction progress.

    Stores information about background processing tasks.
    """

    STATUS_CHOICES = [
        ('queued', 'Queued'),
        ('running', 'Running'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('cancelled', 'Cancelled'),
    ]

    model = models.ForeignKey(
        'reconstruction.ReconstructionModel',
        on_delete=models.CASCADE,
        related_name='tasks',
        help_text="Model this task is for"
    )

    task_id = models.CharField(
        max_length=255,
        unique=True,
        help_text="Celery task ID"
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='queued',
        help_text="Task status"
    )

    stage = models.CharField(
        max_length=50,
        blank=True,
        help_text="Current processing stage"
    )

    progress = models.PositiveIntegerField(
        default=0,
        help_text="Task progress (0-100)"
    )

    message = models.TextField(
        blank=True,
        help_text="Status message"
    )

    result = models.JSONField(
        default=dict,
        blank=True,
        help_text="Task result data"
    )

    error = models.TextField(
        blank=True,
        help_text="Error message if failed"
    )

    started_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="When task started"
    )

    completed_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="When task completed"
    )

    class Meta:
        db_table = 'reconstruction_task'
        verbose_name = 'Reconstruction Task'
        verbose_name_plural = 'Reconstruction Tasks'
        ordering = ['-created_at']

    def __str__(self):
        return f"Task {self.task_id} ({self.status})"