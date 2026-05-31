"""
URL patterns for projects app.

/api/projects/
"""

from django.urls import path
from backend.projects.views.create import (
    ProjectCreateView,
    ProjectListView,
    ProjectDetailView,
    ProjectUpdateView,
    ProjectDeleteView,
)
from backend.projects.views.upload import (
    ImageUploadView,
    ImageDeleteView,
    ImageListView,
)

urlpatterns = [
    # Project CRUD
    path('', ProjectListView.as_view(), name='project_list'),
    path('create/', ProjectCreateView.as_view(), name='project_create'),
    path('<uuid:project_id>/', ProjectDetailView.as_view(), name='project_detail'),
    path('<uuid:project_id>/update/', ProjectUpdateView.as_view(), name='project_update'),
    path('<uuid:project_id>/delete/', ProjectDeleteView.as_view(), name='project_delete'),

    # Image management
    path('<uuid:project_id>/upload/', ImageUploadView.as_view(), name='image_upload'),
    path('<uuid:project_id>/images/', ImageListView.as_view(), name='image_list'),
    path('<uuid:project_id>/images/<uuid:image_id>/delete/', ImageDeleteView.as_view(), name='image_delete'),
]