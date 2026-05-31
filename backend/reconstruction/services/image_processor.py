"""
Image processor service.

Preprocessing images for 3D reconstruction.
"""

import os
import cv2
import numpy as np
from PIL import Image
from pathlib import Path


class ImageProcessor:
    """
    Service for preprocessing images for reconstruction.

    Handles resizing, color correction, and format conversion.
    """

    def __init__(self):
        self.target_size = (1920, 1080)  # Max dimensions
        self.quality = 95

    def preprocess_directory(self, input_dir, output_dir):
        """
        Preprocess all images in a directory.

        Args:
            input_dir: Input images directory
            output_dir: Output directory

        Returns:
            dict: Processing results
        """
        os.makedirs(output_dir, exist_ok=True)

        processed = []
        errors = []

        input_path = Path(input_dir)
        for image_path in input_path.glob('*'):
            if image_path.suffix.lower() not in ['.jpg', '.jpeg', '.png', '.webp']:
                continue

            try:
                output_path = self.preprocess_image(str(image_path), output_dir)
                processed.append(output_path)
            except Exception as e:
                errors.append({
                    'file': str(image_path),
                    'error': str(e)
                })

        return {
            'processed': processed,
            'errors': errors,
            'total': len(processed),
        }

    def preprocess_image(self, input_path, output_dir):
        """
        Preprocess a single image.

        Args:
            input_path: Input image path
            output_dir: Output directory

        Returns:
            str: Output image path
        """
        # Read image
        img = cv2.imread(input_path)
        if img is None:
            raise ValueError(f"Could not read image: {input_path}")

        # Resize if needed
        img = self.resize_image(img)

        # Enhance colors slightly
        img = self.enhance_image(img)

        # Save processed image
        filename = os.path.basename(input_path)
        output_path = os.path.join(output_dir, filename)

        cv2.imwrite(output_path, img, [cv2.IMWRITE_JPEG_QUALITY, self.quality])

        return output_path

    def resize_image(self, img, max_size=None):
        """
        Resize image while maintaining aspect ratio.

        Args:
            img: Input image array
            max_size: Maximum (width, height)

        Returns:
            np.ndarray: Resized image
        """
        max_size = max_size or self.target_size
        h, w = img.shape[:2]

        if h <= max_size[1] and w <= max_size[0]:
            return img

        # Calculate new dimensions
        ratio = min(max_size[0] / w, max_size[1] / h)
        new_w = int(w * ratio)
        new_h = int(h * ratio)

        return cv2.resize(img, (new_w, new_h), interpolation=cv2.INTER_LANCZOS4)

    def enhance_image(self, img):
        """
        Enhance image for better reconstruction.

        Args:
            img: Input image array

        Returns:
            np.ndarray: Enhanced image
        """
        # Convert to LAB color space
        lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)

        # Apply CLAHE to L channel
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        l = clahe.apply(l)

        # Merge and convert back
        lab = cv2.merge([l, a, b])
        enhanced = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)

        return enhanced

    def validate_images(self, image_dir):
        """
        Validate images for reconstruction.

        Args:
            image_dir: Directory containing images

        Returns:
            dict: Validation results
        """
        valid = []
        invalid = []

        image_path = Path(image_dir)
        for img_path in image_path.glob('*'):
            if img_path.suffix.lower() not in ['.jpg', '.jpeg', '.png', '.webp']:
                continue

            try:
                img = cv2.imread(str(img_path))
                if img is not None and img.shape[0] > 0 and img.shape[1] > 0:
                    valid.append(str(img_path))
                else:
                    invalid.append({'file': str(img_path), 'reason': 'Could not read'})
            except Exception as e:
                invalid.append({'file': str(img_path), 'reason': str(e)})

        return {
            'valid': valid,
            'invalid': invalid,
            'valid_count': len(valid),
            'invalid_count': len(invalid),
        }


# Singleton instance
image_processor = ImageProcessor()