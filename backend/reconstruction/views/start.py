"""
Reconstruction views.

API endpoints for 3D reconstruction.
"""

from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.utils import timezone
from django.shortcuts import get_object_or_404

from backend.core.utils.response import error, success, unauthorized
from backend.auth_app.middleware.jwt import jwt_required
from backend.projects.models import Project


@method_decorator(csrf_exempt, name='dispatch')
class StartReconstructionView(View):
    """
    Start 3D reconstruction for a project.

    POST /api/reconstruction/start/
    """

    @jwt_required
    def post(self, request):
        """Start reconstruction process."""
        import json
        try:
            data = json.loads(request.body)
        except json.JSONDecodeError:
            return error('Invalid request body', 'INVALID_JSON')

        project_id = data.get('project_id')

        if not project_id:
            return error('Project ID is required', 'MISSING_PROJECT_ID')

        # Get project
        try:
            project = Project.objects.get(id=project_id, user=request.user)
        except Project.DoesNotExist:
            return error('Project not found', 'NOT_FOUND', status=404)

        # Check if project has enough images
        if project.image_count < 4:
            return error(
                f'Need at least 4 images to start reconstruction. Current: {project.image_count}',
                'INSUFFICIENT_IMAGES'
            )

        # Check if project is already processing
        if project.status == 'processing':
            return error('Project is already being processed', 'ALREADY_PROCESSING')

        # Check if model already exists
        if hasattr(project, 'model'):
            return error('Model already exists for this project', 'MODEL_EXISTS')

        # Create reconstruction model
        from backend.reconstruction.models import ReconstructionModel

        model = ReconstructionModel.objects.create(
            project=project,
            user=request.user,
            name=project.name,
            status='processing',
            started_at=timezone.now(),
        )

        # Update project status
        project.status = 'processing'
        project.save()

        # Queue the reconstruction task
        try:
            from backend.reconstruction.tasks import run_reconstruction
            task = run_reconstruction.delay(str(model.id))
            model.task_id = task.id
            model.save()
        except Exception as e:
            model.status = 'failed'
            model.error_message = f"Failed to queue task: {str(e)}"
            model.save()

        return success({
            'model_id': str(model.id),
            'status': model.status,
            'task_id': model.task_id,
        }, 'Reconstruction started', status=201)


@method_decorator(csrf_exempt, name='dispatch')
class ReconstructionStatusView(View):
    """
    Get reconstruction status.

    GET /api/reconstruction/status/{model_id}/
    """

    @jwt_required
    def get(self, request, model_id):
        """Get reconstruction status."""
        from backend.reconstruction.models import ReconstructionModel

        try:
            model = ReconstructionModel.objects.get(id=model_id, user=request.user)
        except ReconstructionModel.DoesNotExist:
            return error('Model not found', 'NOT_FOUND', status=404)

        return success({
            'model_id': str(model.id),
            'name': model.name,
            'status': model.status,
            'progress': model.progress,
            'current_stage': model.current_stage,
            'stage_progress': model.stage_progress,
            'error_message': model.error_message,
            'started_at': model.started_at.isoformat() if model.started_at else None,
            'completed_at': model.completed_at.isoformat() if model.completed_at else None,
            'vertex_count': model.vertex_count,
            'face_count': model.face_count,
            'model_url': model.model_url,
        })


@method_decorator(csrf_exempt, name='dispatch')
class CancelReconstructionView(View):
    """
    Cancel a running reconstruction.

    POST /api/reconstruction/cancel/{model_id}/
    """

    @jwt_required
    def post(self, request, model_id):
        """Cancel reconstruction."""
        from backend.reconstruction.models import ReconstructionModel

        try:
            model = ReconstructionModel.objects.get(id=model_id, user=request.user)
        except ReconstructionModel.DoesNotExist:
            return error('Model not found', 'NOT_FOUND', status=404)

        if model.status != 'processing':
            return error('Model is not currently processing', 'NOT_PROCESSING')

        # Try to cancel Celery task
        if model.task_id:
            try:
                from celery import Celery
                app = Celery('backend')
                app.control.revoke(model.task_id, terminate=True)
            except Exception:
                pass

        # Update status
        model.status = 'cancelled'
        model.save()

        # Update project status
        project = model.project
        project.status = 'draft'
        project.save()

        return success(message='Reconstruction cancelled')


@method_decorator(csrf_exempt, name='dispatch')
class ModelListView(View):
    """
    List user's 3D models.

    GET /api/reconstruction/models/
    """

    @jwt_required
    def get(self, request):
        """List all models."""
        from backend.reconstruction.models import ReconstructionModel

        models = ReconstructionModel.objects.filter(user=request.user)

        return success({
            'models': [
                {
                    'id': str(m.id),
                    'project': str(m.project_id),
                    'name': m.name,
                    'status': m.status,
                    'progress': m.progress,
                    'model_url': m.model_url,
                    'vertex_count': m.vertex_count,
                    'created_at': m.created_at.isoformat(),
                    'completed_at': m.completed_at.isoformat() if m.completed_at else None,
                }
                for m in models
            ],
            'total': models.count(),
        })