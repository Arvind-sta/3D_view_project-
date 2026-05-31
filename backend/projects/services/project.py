"""
Project service.

Business logic for project management.
"""

from django.db import models
from django.conf import settings
from backend.core.exceptions import NotFoundError, ValidationError


class ProjectService:
    """
    Service class for project operations.
    """

    @staticmethod
    def create_project(user, name, description='', is_public=False, tags=None):
        """
        Create a new project.

        Args:
            user: User creating the project
            name: Project name
            description: Project description
            is_public: Whether project is public
            tags: List of tags

        Returns:
            Project instance
        """
        if not name:
            raise ValidationError('Project name is required', field='name')

        from backend.projects.models import Project

        project = Project.objects.create(
            user=user,
            name=name,
            description=description,
            is_public=is_public,
            tags=tags or []
        )

        return project

    @staticmethod
    def get_project(project_id, user=None):
        """
        Get a project by ID.

        Args:
            project_id: Project UUID
            user: User requesting the project (for permission check)

        Returns:
            Project instance

        Raises:
            NotFoundError: If project not found
        """
        from backend.projects.models import Project

        try:
            project = Project.objects.get(id=project_id)
        except Project.DoesNotExist:
            raise NotFoundError('Project', project_id)

        # Check access
        if user and project.user != user and not project.is_public:
            raise NotFoundError('Project', project_id)

        return project

    @staticmethod
    def list_projects(user, status=None, page=1, page_size=20):
        """
        List user's projects.

        Args:
            user: User whose projects to list
            status: Filter by status
            page: Page number
            page_size: Items per page

        Returns:
            tuple: (projects list, total count)
        """
        from backend.projects.models import Project

        queryset = Project.objects.filter(user=user)

        if status:
            queryset = queryset.filter(status=status)

        total = queryset.count()
        projects = queryset[(page - 1) * page_size:page * page_size]

        return list(projects), total

    @staticmethod
    def update_project(project_id, user, **kwargs):
        """
        Update a project.

        Args:
            project_id: Project UUID
            user: User updating the project
            **kwargs: Fields to update

        Returns:
            Updated Project instance
        """
        project = ProjectService.get_project(project_id, user)

        # Check ownership
        if project.user != user:
            raise ValidationError('You do not own this project', field='project')

        allowed_fields = ['name', 'description', 'is_public', 'tags']
        for field in allowed_fields:
            if field in kwargs:
                setattr(project, field, kwargs[field])

        project.save()
        return project

    @staticmethod
    def delete_project(project_id, user):
        """
        Delete a project.

        Args:
            project_id: Project UUID
            user: User deleting the project
        """
        project = ProjectService.get_project(project_id, user)

        if project.user != user:
            raise ValidationError('You do not own this project', field='project')

        # Delete associated files
        from backend.core.services.storage import storage_service
        for image in project.images.all():
            if image.file:
                image.file.delete()
            if image.thumbnail:
                image.thumbnail.delete()

        project.delete()

    @staticmethod
    def get_project_stats(project):
        """
        Get statistics for a project.

        Args:
            project: Project instance

        Returns:
            dict: Project statistics
        """
        from django.db.models import Avg, Min, Max

        images = project.images.filter(is_valid=True)

        stats = {
            'total_images': project.image_count,
            'valid_images': images.count(),
            'by_angle': {},
        }

        # Count by angle
        for angle, _ in project.images.model.ANGLE_CHOICES:
            count = images.filter(angle=angle).count()
            if count > 0:
                stats['by_angle'][angle] = count

        # Quality distribution
        quality_dist = images.values('quality').annotate(count=models.Count('id'))
        stats['quality_distribution'] = {item['quality']: item['count'] for item in quality_dist}

        return stats


# Singleton instance
project_service = ProjectService()