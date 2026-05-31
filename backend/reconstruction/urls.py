"""
URL patterns for reconstruction app.

/api/reconstruction/
"""

from django.urls import path
from backend.reconstruction.views.start import (
    StartReconstructionView,
    ReconstructionStatusView,
    CancelReconstructionView,
    ModelListView,
)
from backend.reconstruction.views.download import (
    ModelDownloadView,
    ModelThumbnailView,
)

urlpatterns = [
    # Reconstruction
    path('start/', StartReconstructionView.as_view(), name='reconstruction_start'),
    path('models/', ModelListView.as_view(), name='model_list'),
    path('status/<uuid:model_id>/', ReconstructionStatusView.as_view(), name='reconstruction_status'),
    path('cancel/<uuid:model_id>/', CancelReconstructionView.as_view(), name='reconstruction_cancel'),

    # Download
    path('download/<uuid:model_id>/', ModelDownloadView.as_view(), name='model_download'),
    path('thumbnail/<uuid:model_id>/', ModelThumbnailView.as_view(), name='model_thumbnail'),
]