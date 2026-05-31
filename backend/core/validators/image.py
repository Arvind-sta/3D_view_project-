"""
Image validation utilities.

Provides validation functions for image files.
"""

import os
from PIL import Image
from django.conf import settings

from backend.core.exceptions.validation import (
    FileSizeError,
    FileFormatError,
    DimensionError,
    ImageQualityError,
)


def validate_image_file(file):
    """
    Validate an uploaded image file.

    Args:
        file: Uploaded file object

    Raises:
        FileSizeError: If file exceeds size limit
        FileFormatError: If file format is not allowed

    Returns:
        dict: Validation result with metadata
    """
    # Check file size
    max_size = getattr(settings, 'IMAGE_MAX_SIZE', 10 * 1024 * 1024)
    if file.size > max_size:
        raise FileSizeError(
            f'File size exceeds maximum allowed size of {max_size / (1024 * 1024)}MB',
            size=file.size,
            limit=max_size
        )

    # Check file format
    allowed_formats = getattr(settings, 'IMAGE_ALLOWED_FORMATS', ['jpeg', 'jpg', 'png', 'webp'])
    file_ext = os.path.splitext(file.name)[1].lower().lstrip('.')

    if file_ext not in allowed_formats:
        raise FileFormatError(
            f'File format "{file_ext}" is not allowed',
            format=file_ext,
            allowed_formats=allowed_formats
        )

    # Get image info
    try:
        image = Image.open(file)
        width, height = image.size
        file_format = image.format

        # Reset file pointer
        file.seek(0)

        return {
            'valid': True,
            'width': width,
            'height': height,
            'format': file_format,
            'size': file.size,
        }
    except Exception as e:
        raise FileFormatError(f'Could not read image file: {str(e)}')


def validate_image_dimensions(file):
    """
    Validate image dimensions.

    Args:
        file: Uploaded file object or path

    Raises:
        DimensionError: If dimensions are too small
    """
    min_width = getattr(settings, 'IMAGE_MIN_WIDTH', 640)
    min_height = getattr(settings, 'IMAGE_MIN_HEIGHT', 480)

    try:
        image = Image.open(file)
        width, height = image.size

        if width < min_width or height < min_height:
            raise DimensionError(
                f'Image dimensions must be at least {min_width}x{min_height}',
                width=width,
                height=height,
                min_width=min_width,
                min_height=min_height
            )

        return {
            'valid': True,
            'width': width,
            'height': height,
        }
    except DimensionError:
        raise
    except Exception as e:
        raise DimensionError(f'Could not read image: {str(e)}')


def validate_image_quality(file, min_quality=0.3):
    """
    Validate image quality using basic metrics.

    Args:
        file: Uploaded file object
        min_quality: Minimum acceptable quality score (0-1)

    Returns:
        dict: Quality assessment
    """
    try:
        import cv2
        import numpy as np

        # Read image with OpenCV
        file.seek(0)
        file_bytes = file.read()
        nparr = np.frombuffer(file_bytes, np.uint8)
        image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

        if image is None:
            return {'valid': False, 'score': 0, 'reason': 'Could not decode image'}

        # Convert to grayscale for analysis
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

        # Calculate blur score using Laplacian variance
        laplacian = cv2.Laplacian(gray, cv2.CV_64F)
        variance = laplacian.var()

        # Higher variance = sharper image
        # Typical values: < 100 = blurry, > 500 = sharp
        score = min(variance / 500, 1.0)

        return {
            'valid': score >= min_quality,
            'score': score,
            'blur_variance': variance,
            'reason': 'Image is blurry' if score < min_quality else 'OK'
        }
    except ImportError:
        # OpenCV not available, skip quality check
        return {'valid': True, 'score': 1.0, 'reason': 'OpenCV not available'}
    except Exception as e:
        return {'valid': False, 'score': 0, 'reason': str(e)}


def get_image_metadata(file):
    """
    Extract metadata from an image file.

    Args:
        file: Uploaded file object

    Returns:
        dict: Image metadata
    """
    try:
        image = Image.open(file)
        width, height = image.size

        metadata = {
            'width': width,
            'height': height,
            'format': image.format,
            'mode': image.mode,
            'size_bytes': file.size,
        }

        # Try to get EXIF data
        try:
            exif = image.getexif()
            if exif:
                metadata['exif'] = {}
                for tag_id, value in exif.items():
                    metadata['exif'][tag_id] = str(value)
        except Exception:
            pass

        return metadata
    except Exception as e:
        return {'error': str(e)}