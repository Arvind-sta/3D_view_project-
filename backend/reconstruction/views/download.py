"""
Download view.

API endpoint for downloading 3D models.
"""

from django.views import View
from django.http import FileResponse, Http404
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator

from backend.core.utils.response import error, not_found
from backend.auth_app.middleware.jwt import jwt_required


@method_decorator(csrf_exempt, name='dispatch')
class ModelDownloadView(View):
    """
    Download 3D model file.

    GET /api/reconstruction/download/{model_id}/?format=obj|gltf|ply
    """

    @jwt_required
    def get(self, request, model_id):
        """Download model file."""
        from backend.reconstruction.models import ReconstructionModel
        from django.conf import settings

        # Get format
        format_type = request.GET.get('format', 'obj')

        # Get model
        try:
            model = ReconstructionModel.objects.get(id=model_id, user=request.user)
        except ReconstructionModel.DoesNotExist:
            return not_found('Model')

        if model.status != 'completed':
            return error('Model is not ready for download', 'NOT_READY')

        # Get file based on format
        file_field = None
        filename = None

        if format_type == 'obj':
            file_field = model.obj_file
            filename = f"{model.name}.obj"
        elif format_type == 'gltf':
            file_field = model.gltf_file
            filename = f"{model.name}.gltf"
        elif format_type == 'ply':
            file_field = model.ply_file
            filename = f"{model.name}.ply"
        else:
            return error('Invalid format. Use: obj, gltf, or ply', 'INVALID_FORMAT')

        if not file_field:
            return error(f'{format_type.upper()} file not available', 'FILE_NOT_FOUND')

        # Return file
        try:
            response = FileResponse(file_field.open('rb'), content_type='application/octet-stream')
            response['Content-Disposition'] = f'attachment; filename="{filename}"'
            return response
        except Exception:
            return error('Could not serve file', 'FILE_ERROR')


@method_decorator(csrf_exempt, name='dispatch')
class ModelThumbnailView(View):
    """
    Get model thumbnail.

    GET /api/reconstruction/thumbnail/{model_id}/
    """

    @jwt_required
    def get(self, request, model_id):
        """Get model thumbnail."""
        from backend.reconstruction.models import ReconstructionModel
        from django.http import HttpResponseRedirect

        try:
            model = ReconstructionModel.objects.get(id=model_id, user=request.user)
        except ReconstructionModel.DoesNotExist:
            return not_found('Model')

        if model.thumbnail:
            return HttpResponseRedirect(model.thumbnail.url)

        return error('Thumbnail not available', 'NOT_FOUND')