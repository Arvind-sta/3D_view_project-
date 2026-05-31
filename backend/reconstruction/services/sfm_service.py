"""
Simple Structure-from-Motion using OpenCV.
Creates a real 3D point cloud from multiple images without COLMAP.
"""

import os
import cv2
import numpy as np
from pathlib import Path


class SimpleSfMService:
    """
    Basic SfM pipeline:
    1. SIFT feature detection on each image
    2. Feature matching between consecutive pairs
    3. Essential matrix + camera pose recovery
    4. Triangulation of 3D points
    5. Save colored point cloud as OBJ
    """

    def __init__(self):
        self.min_matches = 15

    def reconstruct(self, image_dir, output_dir):
        """
        Run reconstruction on images in image_dir.
        Returns path to OBJ file, or None if failed.
        """
        os.makedirs(output_dir, exist_ok=True)

        images = self._load_images(image_dir)
        if len(images) < 2:
            return None

        K = self._estimate_K(images[0])
        points_3d, colors = self._run_sfm(images, K)

        if len(points_3d) < 10:
            return None

        obj_path = os.path.join(output_dir, 'model.obj')
        self._save_obj(points_3d, colors, obj_path)
        return obj_path

    def _load_images(self, directory):
        images = []
        exts = {'.jpg', '.jpeg', '.png', '.JPG', '.JPEG', '.PNG'}
        for p in sorted(Path(directory).iterdir()):
            if p.suffix in exts:
                img = cv2.imread(str(p))
                if img is not None:
                    h, w = img.shape[:2]
                    if max(h, w) > 1024:
                        scale = 1024 / max(h, w)
                        img = cv2.resize(img, (int(w * scale), int(h * scale)))
                    images.append(img)
        return images

    def _estimate_K(self, image):
        h, w = image.shape[:2]
        f = max(h, w) * 1.2
        return np.array([
            [f, 0, w / 2],
            [0, f, h / 2],
            [0, 0, 1],
        ], dtype=np.float64)

    def _run_sfm(self, images, K):
        sift = cv2.SIFT_create(nfeatures=3000)
        matcher = cv2.BFMatcher(cv2.NORM_L2)

        keypoints_list, descriptors_list = [], []
        for img in images:
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            kp, des = sift.detectAndCompute(gray, None)
            keypoints_list.append(kp)
            descriptors_list.append(des)

        all_points, all_colors = [], []

        for i in range(len(images) - 1):
            des1, des2 = descriptors_list[i], descriptors_list[i + 1]
            if des1 is None or des2 is None:
                continue

            matches = matcher.knnMatch(des1, des2, k=2)
            good = [m for m, n in matches if m.distance < 0.7 * n.distance]

            if len(good) < self.min_matches:
                continue

            pts1 = np.float32([keypoints_list[i][m.queryIdx].pt for m in good])
            pts2 = np.float32([keypoints_list[i + 1][m.trainIdx].pt for m in good])

            E, mask = cv2.findEssentialMat(
                pts1, pts2, K, method=cv2.RANSAC, prob=0.999, threshold=1.0
            )
            if E is None or mask is None:
                continue

            _, R, t, mask2 = cv2.recoverPose(E, pts1, pts2, K, mask=mask)

            inliers = mask.ravel() > 0
            pts1_in, pts2_in = pts1[inliers], pts2[inliers]
            if len(pts1_in) < 4:
                continue

            P1 = K @ np.hstack([np.eye(3), np.zeros((3, 1))])
            P2 = K @ np.hstack([R, t])

            pts4d = cv2.triangulatePoints(P1, P2, pts1_in.T, pts2_in.T)
            pts3d = (pts4d[:3] / pts4d[3]).T

            depths = pts3d[:, 2]
            pos_depths = depths[depths > 0]
            if len(pos_depths) == 0:
                continue
            threshold = np.percentile(pos_depths, 95)
            valid = (depths > 0.01) & (depths < threshold)
            pts3d = pts3d[valid]
            pts1_valid = pts1_in[valid]

            img1 = images[i]
            for pt in pts1_valid:
                x = int(np.clip(pt[0], 0, img1.shape[1] - 1))
                y = int(np.clip(pt[1], 0, img1.shape[0] - 1))
                bgr = img1[y, x]
                all_colors.append([int(bgr[2]), int(bgr[1]), int(bgr[0])])

            all_points.extend(pts3d.tolist())

        return (
            np.array(all_points) if all_points else np.array([]),
            all_colors,
        )

    def _save_obj(self, points, colors, path):
        """Save colored point cloud as OBJ (vertex-only, no faces)."""
        with open(path, 'w') as f:
            f.write("# 3D Point Cloud - Structure from Motion\n")
            for i, p in enumerate(points):
                if i < len(colors):
                    r, g, b = colors[i][0] / 255, colors[i][1] / 255, colors[i][2] / 255
                    f.write(f"v {p[0]:.6f} {p[1]:.6f} {p[2]:.6f} {r:.4f} {g:.4f} {b:.4f}\n")
                else:
                    f.write(f"v {p[0]:.6f} {p[1]:.6f} {p[2]:.6f}\n")


sfm_service = SimpleSfMService()
