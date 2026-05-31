"""
Image upload view.

API endpoint for uploading images to a project.
"""

from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.http import JsonResponse

from backend.core.utils.response import error, success, not_found
from backend.auth_app.middleware.jwt import jwt_required
from backend.projects.services.project import project_service
from backend.projects.services.image import image_service
from backend.core.exceptions import ValidationError


@method_decorator(csrf_exempt, name='dispatch')
class ImageUploadView(View):
    """
    Upload images to a project.

    POST /api/projects/{id}/upload/
    """

    @jwt_required
    def post(self, request, project_id):
        """Upload images to a project."""
        # Get project
        project = project_service.get_project(project_id, request.user)

        # Check if project accepts uploads
        if not project.can_upload:
            return error(
                'Cannot upload to this project',
                'PROJECT_NOT_ACCEPTING_UPLOADS',
                status=400
            )

        # Get uploaded files
        files = request.FILES.getlist('files')
        if not files:
            files = [request.FILES.get('file')]

        if not files or not files[0]:
            return error('No files provided', 'NO_FILES', status=400)

        # Get angle from form data
        angle = request.POST.get('angle', 'unknown')

        # Process each file
        uploaded_images = []
        errors = []

        for file in files:
            if not file:
                continue

            try:
                image = image_service.process_upload(file, project, angle)
                uploaded_images.append({
                    'id': str(image.id),
                    'file': image.file_url,
                    'thumbnail': image.thumbnail_url,
                    'filename': file.name,
                    'angle': image.angle,
                    'width': int(image.width) if image.width is not None else None,
                    'height': int(image.height) if image.height is not None else None,
                    'quality_score': float(image.quality_score) if image.quality_score is not None else None,
                    'is_valid': bool(image.is_valid),
                })
            except ValidationError as e:
                errors.append({
                    'filename': file.name,
                    'error': e.message,
                })
            except Exception as e:
                errors.append({
                    'filename': file.name,
                    'error': str(e),
                })

        return success({
            'images': uploaded_images,
            'errors': errors,
            'project': {
                'id': str(project.id),
                'image_count': project.image_count,
            }
        }, f'Uploaded {len(uploaded_images)} images')


@method_decorator(csrf_exempt, name='dispatch')
class ImageDeleteView(View):
    """
    Delete an image.

    DELETE /api/projects/{project_id}/images/{image_id}/
    """

    @jwt_required
    def delete(self, request, project_id, image_id):
        """Delete an image."""
        # Verify project access
        project = project_service.get_project(project_id, request.user)

        # Delete image
        try:
            image_service.delete_image(image_id, request.user)
            return success(message='Image deleted')
        except ValidationError as e:
            return error(e.message, e.code, status=400)
        except Exception as e:
            return error(str(e), 'DELETE_FAILED', status=500)


@method_decorator(csrf_exempt, name='dispatch')
class ImageListView(View):
    """
    List project images.

    GET /api/projects/{id}/images/
    """

    @jwt_required
    def get(self, request, project_id):
        """List all images in a project."""
        project = project_service.get_project(project_id, request.user)

        images = project.images.all()

        return success({
            'images': [
                {
                    'id': str(img.id),
                    'filename': img.file.name,
                    'url': img.file_url,
                    'thumbnail_url': img.thumbnail_url,
                    'angle': img.angle,
                    'width': img.width,
                    'height': img.height,
                    'quality': img.quality,
                    'quality_score': img.quality_score,
                    'is_valid': img.is_valid,
                    'created_at': img.created_at.isoformat(),
                }
                for img in images
            ],
            'total': images.count(),
        })