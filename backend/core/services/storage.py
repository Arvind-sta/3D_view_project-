"""
Storage service for file handling.

Provides a unified interface for file storage operations,
supporting both local storage and cloud storage (S3).
"""

import os
import shutil
from pathlib import Path
from django.conf import settings
from django.core.files.storage import FileSystemStorage, default_storage


class StorageService:
    """
    Service class for handling file storage operations.

    Supports:
    - Local file storage
    - Temporary file management
    - File cleanup operations
    """

    def __init__(self, base_path=None):
        """
        Initialize storage service.

        Args:
            base_path: Base directory for file storage
        """
        self.base_path = base_path or settings.MEDIA_ROOT
        self._ensure_directory(self.base_path)

    def _ensure_directory(self, path):
        """
        Ensure a directory exists, create if it doesn't.
        """
        Path(path).mkdir(parents=True, exist_ok=True)

    def save_file(self, file, relative_path):
        """
        Save an uploaded file to storage.

        Args:
            file: File object to save
            relative_path: Relative path within media directory

        Returns:
            Full path to the saved file
        """
        full_path = self.base_path / relative_path
        self._ensure_directory(full_path.parent)

        with open(full_path, 'wb+') as destination:
            for chunk in file.chunks():
                destination.write(chunk)

        return full_path

    def delete_file(self, relative_path):
        """
        Delete a file from storage.

        Args:
            relative_path: Relative path to the file
        """
        full_path = self.base_path / relative_path
        if full_path.exists():
            full_path.unlink()

    def get_file_url(self, relative_path):
        """
        Get the URL for a stored file.

        Args:
            relative_path: Relative path to the file

        Returns:
            URL to access the file
        """
        return f"{settings.MEDIA_URL}{relative_path}"

    def copy_file(self, source_relative, dest_relative):
        """
        Copy a file within storage.

        Args:
            source_relative: Source file path
            dest_relative: Destination file path
        """
        source = self.base_path / source_relative
        dest = self.base_path / dest_relative

        self._ensure_directory(dest.parent)
        shutil.copy2(source, dest)

    def move_file(self, source_relative, dest_relative):
        """
        Move a file within storage.

        Args:
            source_relative: Source file path
            dest_relative: Destination file path
        """
        source = self.base_path / source_relative
        dest = self.base_path / dest_relative

        self._ensure_directory(dest.parent)
        shutil.move(source, dest)

    def list_files(self, relative_path, pattern='*'):
        """
        List files in a directory.

        Args:
            relative_path: Directory to list
            pattern: Glob pattern for filtering

        Returns:
            List of file paths
        """
        directory = self.base_path / relative_path
        if not directory.exists():
            return []

        return [str(p.relative_to(self.base_path))
                for p in directory.glob(pattern)
                if p.is_file()]

    def get_file_size(self, relative_path):
        """
        Get the size of a file in bytes.

        Args:
            relative_path: Path to the file

        Returns:
            File size in bytes
        """
        full_path = self.base_path / relative_path
        if full_path.exists():
            return full_path.stat().st_size
        return 0

    def cleanup_empty_directories(self, relative_path=None):
        """
        Remove empty directories.

        Args:
            relative_path: Base path to start cleanup from
        """
        base = self.base_path / (relative_path or '')
        for dirpath in sorted(base.rglob('*'), reverse=True):
            if dirpath.is_dir() and not any(dirpath.iterdir()):
                dirpath.rmdir()


# Singleton instance
storage_service = StorageService()