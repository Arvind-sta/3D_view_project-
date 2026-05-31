"""
COLMAP service.

Wrapper for COLMAP 3D reconstruction software.
"""

import os
import subprocess
import json
from pathlib import Path
from django.conf import settings


class COLMAPService:
    """
    Service for interacting with COLMAP.

    COLMAP is a Structure-from-Motion and Multi-View Stereo
    library for 3D reconstruction.
    """

    def __init__(self):
        self.colmap_path = getattr(settings, 'COLMAP_PATH', 'colmap')

    def is_available(self):
        """Check if COLMAP is available."""
        try:
            result = subprocess.run(
                [self.colmap_path, '--version'],
                capture_output=True,
                text=True,
                timeout=5
            )
            return result.returncode == 0
        except Exception:
            return False

    def feature_extraction(self, image_dir, output_dir):
        """
        Extract features from images.

        Args:
            image_dir: Directory containing input images
            output_dir: Directory for output

        Returns:
            dict: Result with output paths
        """
        cmd = [
            self.colmap_path, 'feature_extractor',
            '--image_path', image_dir,
            '--database_path', os.path.join(output_dir, 'database.db'),
        ]

        result = subprocess.run(cmd, capture_output=True, text=True)

        return {
            'success': result.returncode == 0,
            'output': result.stdout,
            'error': result.stderr,
        }

    def feature_matching(self, database_path, output_path):
        """
        Match features between images.

        Args:
            database_path: Path to database file
            output_path: Path for output matches

        Returns:
            dict: Result
        """
        cmd = [
            self.colmap_path, 'exhaustive_matcher',
            '--database_path', database_path,
        ]

        result = subprocess.run(cmd, capture_output=True, text=True)

        return {
            'success': result.returncode == 0,
            'output': result.stdout,
            'error': result.stderr,
        }

    def mapper(self, database_path, image_path, output_path):
        """
        Run sparse reconstruction (mapping).

        Args:
            database_path: Path to database
            image_path: Path to images
            output_path: Path for output

        Returns:
            dict: Result
        """
        cmd = [
            self.colmap_path, 'mapper',
            '--database_path', database_path,
            '--image_path', image_path,
            '--output_path', output_path,
        ]

        result = subprocess.run(cmd, capture_output=True, text=True)

        return {
            'success': result.returncode == 0,
            'output': result.stdout,
            'error': result.stderr,
        }

    def stereo_fusion(self, model_path, output_path):
        """
        Run multi-view stereo fusion.

        Args:
            model_path: Path to sparse model
            output_path: Path for output point cloud

        Returns:
            dict: Result
        """
        cmd = [
            self.colmap_path, 'stereo_fusion',
            '--workspace_path', model_path,
            '--output_path', output_path,
        ]

        result = subprocess.run(cmd, capture_output=True, text=True)

        return {
            'success': result.returncode == 0,
            'output': result.stdout,
            'error': result.stderr,
        }

    def run_full_pipeline(self, input_dir, output_dir):
        """
        Run the full COLMAP pipeline.

        Args:
            input_dir: Input images directory
            output_dir: Output directory

        Returns:
            dict: Result with all output paths
        """
        # Create output directory
        os.makedirs(output_dir, exist_ok=True)

        database_path = os.path.join(output_dir, 'database.db')
        sparse_path = os.path.join(output_dir, 'sparse')
        dense_path = os.path.join(output_dir, 'dense')

        # Step 1: Feature extraction
        extract_result = self.feature_extraction(input_dir, output_dir)
        if not extract_result['success']:
            return {'success': False, 'stage': 'feature_extraction', 'error': extract_result['error']}

        # Step 2: Feature matching
        match_result = self.feature_matching(database_path, output_dir)
        if not match_result['success']:
            return {'success': False, 'stage': 'feature_matching', 'error': match_result['error']}

        # Step 3: Sparse reconstruction
        mapper_result = self.mapper(database_path, input_dir, sparse_path)
        if not mapper_result['success']:
            return {'success': False, 'stage': 'mapper', 'error': mapper_result['error']}

        return {
            'success': True,
            'database': database_path,
            'sparse': sparse_path,
            'dense': dense_path,
        }


# Singleton instance
colmap_service = COLMAPService()