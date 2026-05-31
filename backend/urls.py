"""
URL configuration for AI Car 3D View Creation Platform.

The `urlpatterns` list routes URLs to views.
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.static import serve

from backend.core.views.health import HealthCheckView

urlpatterns = [
    # Django admin
    path('admin/', admin.site.urls),

    # Health check
    path('health/', HealthCheckView.as_view(), name='health_check'),
    path('api/health/', HealthCheckView.as_view(), name='api_health_check'),

    # Authentication API
    path('api/auth/', include('backend.auth_app.urls')),

    # Projects API
    path('api/projects/', include('backend.projects.urls')),

    # Reconstruction API
    path('api/reconstruction/', include('backend.reconstruction.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

