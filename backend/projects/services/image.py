"""
Image service.

Business logic for image processing and management.
"""

import os
from django.conf import settings
from PIL import Image

from backend.core.exceptions import ValidationError
from backend.core.validators import (
    validate_image_file,
    validate_image_dimensions,
    validate_image_quality,
    get_image_metadata,
)
from backend.core.services.storage import StorageService


class ImageService:
    """
    Service class for image operations.
    """

    def __init__(self):
        self.storage = StorageService()
        self.thumbnail_sizes = getattr(settings, 'THUMBNAIL_SIZES', [(150, 150), (300, 300)])

    def process_upload(self, file, project, angle='unknown'):
        """
        Process an uploaded image.

        Args:
            file: Uploaded file
            project: Project to add image to
            angle: Camera angle

        Returns:
            ProjectImage instance

        Raises:
            ValidationError: If validation fails
        """
        # Validate file
        validation = validate_image_file(file)

        # Validate dimensions
        dimensions = validate_image_dimensions(file)

        # Validate quality
        quality_check = validate_image_quality(file)

        # Create image record
        from backend.projects.models import ProjectImage

        image = ProjectImage.objects.create(
            project=project,
            file=file,
            angle=angle,
            width=validation['width'],
            height=validation['height'],
            file_size=validation['size'],
            format=validation['format'],
            quality_score=quality_check.get('score'),
            is_valid=quality_check.get('valid', True),
            validation_message=quality_check.get('reason', ''),
        )

        # Generate thumbnail
        try:
            self.generate_thumbnail(image)
        except Exception:
            pass  # Thumbnail generation is optional

        # Update project image count
        project.add_image()

        return image

    def generate_thumbnail(self, image, max_size=(300, 300)):
        """
        Generate a thumbnail for an image.

        Args:
            image: ProjectImage instance
            max_size: Maximum thumbnail dimensions

        Returns:
            Thumbnail file path
        """
        try:
            with Image.open(image.file) as img:
                img.thumbnail(max_size, Image.Resampling.LANCZOS)

                # Save thumbnail
                thumb_name = f"{image.id}_thumb.jpg"
                thumb_path = os.path.join('thumbnails', thumb_name)

                # Save to media
                from django.core.files.base import ContentFile
                from django.conf import settings

                thumb_dir = os.path.join(settings.MEDIA_ROOT, 'thumbnails')
                os.makedirs(thumb_dir, exist_ok=True)

                thumb_full_path = os.path.join(thumb_dir, thumb_name)
                img.save(thumb_full_path, 'JPEG', quality=85)

                # Update image record
                with open(thumb_full_path, 'rb') as f:
                    image.thumbnail.save(thumb_name, ContentFile(f.read()), save=True)

                return thumb_path

        except Exception as e:
            print(f"Thumbnail generation failed: {e}")
            return None

    def delete_image(self, image_id, user):
        """
        Delete an image.

        Args:
            image_id: Image UUID
            user: User deleting the image
        """
        from backend.projects.models import ProjectImage
        from backend.core.exceptions import NotFoundError

        try:
            image = ProjectImage.objects.get(id=image_id)
        except ProjectImage.DoesNotExist:
            raise NotFoundError('Image', image_id)

        # Check ownership
        if image.project.user != user:
            raise ValidationError('You do not own this image', field='image')

        # Delete files
        if image.file:
            image.file.delete(save=False)
        if image.thumbnail:
            image.thumbnail.delete(save=False)

        # Update project count
        image.project.remove_image()

        image.delete()

    def get_images_for_reconstruction(self, project):
        """
        Get valid images for 3D reconstruction.

        Args:
            project: Project instance

        Returns:
            List of ProjectImage instances
        """
        return list(
            project.images.filter(is_valid=True).order_by('created_at')
        )


# Singleton instance
image_service = ImageService()