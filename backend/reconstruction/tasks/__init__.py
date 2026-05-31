"""
Celery task for running the full 3D reconstruction pipeline.
"""

import os
import shutil
from celery import shared_task
from django.conf import settings


@shared_task(bind=True)
def run_reconstruction(self, model_id):
    """
    Orchestrates the 3D reconstruction pipeline:
    1. Collect images from project
    2. Run SfM (Structure from Motion) using OpenCV
    3. If COLMAP available, use it instead for better quality
    4. Save OBJ result and update model record
    """
    from backend.reconstruction.models import ReconstructionModel
    from backend.reconstruction.services.colmap_service import COLMAPService
    from backend.reconstruction.services.sfm_service import SimpleSfMService
    from django.utils import timezone

    try:
        model = ReconstructionModel.objects.get(id=model_id)
        project = model.project

        output_dir = os.path.join(str(settings.MODEL_OUTPUT_DIR), str(model_id))
        os.makedirs(output_dir, exist_ok=True)

        # Collect project images into a local folder
        image_dir = os.path.join(output_dir, 'images')
        os.makedirs(image_dir, exist_ok=True)

        images = project.images.filter(is_valid=True)
        copied = 0
        for img in images:
            if img.file:
                try:
                    src = img.file.path
                    dst = os.path.join(image_dir, os.path.basename(src))
                    shutil.copy2(src, dst)
                    copied += 1
                except Exception:
                    pass

        model.current_stage = 'preprocessing'
        model.progress = 10
        model.save(update_fields=['current_stage', 'progress'])

        # Try COLMAP first; fall back to OpenCV SfM
        obj_path = None
        colmap = COLMAPService()

        if colmap.is_available():
            model.current_stage = 'colmap_reconstruction'
            model.progress = 30
            model.save(update_fields=['current_stage', 'progress'])

            colmap_dir = os.path.join(output_dir, 'colmap')
            os.makedirs(colmap_dir, exist_ok=True)
            result = colmap.run_full_pipeline(image_dir, colmap_dir)

            if result['success']:
                ply_path = os.path.join(colmap_dir, 'dense', 'fused.ply')
                if os.path.exists(ply_path):
                    from backend.reconstruction.services.mesh_generator import MeshGenerator
                    meshgen = MeshGenerator()
                    mesh_dir = os.path.join(output_dir, 'mesh')
                    mesh_result = meshgen.generate_mesh(ply_path, mesh_dir)
                    if mesh_result.get('success'):
                        obj_path = mesh_result['obj_path']

        if not obj_path:
            # Use OpenCV SfM (works without COLMAP)
            model.current_stage = 'sfm_reconstruction'
            model.progress = 40
            model.save(update_fields=['current_stage', 'progress'])

            sfm = SimpleSfMService()
            sfm_dir = os.path.join(output_dir, 'sfm')
            obj_path = sfm.reconstruct(image_dir, sfm_dir)

        model.progress = 90
        model.save(update_fields=['progress'])

        if not obj_path or not os.path.exists(obj_path):
            raise Exception('Reconstruction produced no output. Try uploading more images from different angles.')

        # Save relative path so Django FileField can serve it
        rel_path = os.path.relpath(obj_path, str(settings.MEDIA_ROOT))
        model.obj_file = rel_path
        model.vertex_count = _count_vertices(obj_path)
        model.status = 'completed'
        model.progress = 100
        model.current_stage = 'completed'
        model.completed_at = timezone.now()
        model.file_size = os.path.getsize(obj_path)
        model.save()

        project.status = 'completed'
        project.save()

        return {'status': 'completed', 'model_id': str(model_id)}

    except Exception as e:
        try:
            model = ReconstructionModel.objects.get(id=model_id)
            model.status = 'failed'
            model.error_message = str(e)
            model.save()
            model.project.status = 'failed'
            model.project.save()
        except Exception:
            pass
        raise


def _count_vertices(obj_path):
    """Count vertex lines in OBJ file."""
    try:
        count = 0
        with open(obj_path) as f:
            for line in f:
                if line.startswith('v '):
                    count += 1
        return count
    except Exception:
        return None
