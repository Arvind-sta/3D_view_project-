"""
Project views.

API endpoints for project management.
"""

from django.views import View
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator

from backend.core.utils.response import error, success, unauthorized
from backend.auth_app.middleware.jwt import jwt_required
from backend.projects.services.project import project_service
import json


@method_decorator(csrf_exempt, name='dispatch')
class ProjectCreateView(View):
    """
    Create a new project.

    POST /api/projects/
    """

    @jwt_required
    def post(self, request):
        """Create a new project."""
        try:
            data = json.loads(request.body)
        except json.JSONDecodeError:
            return error('Invalid request body', 'INVALID_JSON')

        name = data.get('name')
        description = data.get('description', '')
        is_public = data.get('is_public', False)
        tags = data.get('tags', [])

        project = project_service.create_project(
            user=request.user,
            name=name,
            description=description,
            is_public=is_public,
            tags=tags
        )

        return success({
            'id': str(project.id),
            'name': project.name,
            'description': project.description,
            'status': project.status,
            'is_public': project.is_public,
            'tags': project.tags,
            'image_count': project.image_count,
            'created_at': project.created_at.isoformat(),
        }, 'Project created', status=201)


@method_decorator(csrf_exempt, name='dispatch')
class ProjectListView(View):
    """
    List and create projects.

    GET  /api/projects/  — list projects
    POST /api/projects/  — create project
    """

    @jwt_required
    def post(self, request):
        """Create a new project."""
        try:
            data = json.loads(request.body)
        except json.JSONDecodeError:
            return error('Invalid request body', 'INVALID_JSON')

        name = data.get('name')
        description = data.get('description', '')
        is_public = data.get('is_public', False)
        tags = data.get('tags', [])

        project = project_service.create_project(
            user=request.user,
            name=name,
            description=description,
            is_public=is_public,
            tags=tags
        )

        return success({
            'id': str(project.id),
            'name': project.name,
            'description': project.description,
            'status': project.status,
            'is_public': project.is_public,
            'tags': project.tags,
            'image_count': project.image_count,
            'created_at': project.created_at.isoformat(),
        }, 'Project created', status=201)

    @jwt_required
    def get(self, request):
        """List all projects for the user."""
        # Get query params
        status = request.GET.get('status')
        page = int(request.GET.get('page', 1))
        page_size = int(request.GET.get('page_size', 20))

        projects, total = project_service.list_projects(
            user=request.user,
            status=status,
            page=page,
            page_size=page_size
        )

        return success({
            'projects': [
                {
                    'id': str(p.id),
                    'name': p.name,
                    'description': p.description,
                    'status': p.status,
                    'image_count': p.image_count,
                    'created_at': p.created_at.isoformat(),
                    'updated_at': p.updated_at.isoformat(),
                }
                for p in projects
            ],
            'total': total,
            'page': page,
            'page_size': page_size,
        })


@method_decorator(csrf_exempt, name='dispatch')
class ProjectDetailView(View):
    """
    Get project details.

    GET /api/projects/{id}/
    """

    @jwt_required
    def get(self, request, project_id):
        """Get project details."""
        project = project_service.get_project(project_id, request.user)

        # Get stats
        stats = project_service.get_project_stats(project)

        return success({
            'id': str(project.id),
            'name': project.name,
            'description': project.description,
            'status': project.status,
            'is_public': project.is_public,
            'tags': project.tags,
            'image_count': project.image_count,
            'model_id': str(project.model_id) if project.model_id else None,
            'created_at': project.created_at.isoformat(),
            'updated_at': project.updated_at.isoformat(),
            'stats': stats,
        })


@method_decorator(csrf_exempt, name='dispatch')
class ProjectUpdateView(View):
    """
    Update a project.

    PUT /api/projects/{id}/
    """

    @jwt_required
    def put(self, request, project_id):
        """Update a project."""
        try:
            data = json.loads(request.body)
        except json.JSONDecodeError:
            return error('Invalid request body', 'INVALID_JSON')

        project = project_service.update_project(project_id, request.user, **data)

        return success({
            'id': str(project.id),
            'name': project.name,
            'description': project.description,
            'status': project.status,
            'updated_at': project.updated_at.isoformat(),
        }, 'Project updated')


@method_decorator(csrf_exempt, name='dispatch')
class ProjectDeleteView(View):
    """
    Delete a project.

    DELETE /api/projects/{id}/
    """

    @jwt_required
    def delete(self, request, project_id):
        """Delete a project."""
        project_service.delete_project(project_id, request.user)

        return success(message='Project deleted')