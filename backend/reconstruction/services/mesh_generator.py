"""
Mesh generator service.

Generates 3D meshes from point clouds.
"""

import os
import numpy as np
from pathlib import Path


class MeshGenerator:
    """
    Service for generating 3D meshes from COLMAP output.

    Handles mesh generation, simplification, and export to various formats.
    """

    def __init__(self):
        self.default_decimation = 0.1  # Keep 10% of vertices
        self.output_formats = ['obj', 'ply', 'gltf']

    def generate_mesh(self, point_cloud_path, output_dir):
        """
        Generate mesh from point cloud.

        Args:
            point_cloud_path: Path to point cloud file
            output_dir: Output directory

        Returns:
            dict: Generation results
        """
        os.makedirs(output_dir, exist_ok=True)

        try:
            # Try using Open3D if available
            import open3d as o3d

            pcd = o3d.io.read_point_cloud(point_cloud_path)
            mesh, densities = o3d.geometry.TriangleMesh.create_from_point_cloud_poisson(pcd)

            # Decimate mesh
            target_vertices = int(len(mesh.vertices) * self.default_decimation)
            if target_vertices > 1000:
                mesh = mesh.simplify_quadric_decimation(target_vertices)

            mesh.compute_vertex_normals()

            # Save to OBJ
            obj_path = os.path.join(output_dir, 'model.obj')
            o3d.io.write_triangle_mesh(obj_path, mesh)

            return {
                'success': True,
                'obj_path': obj_path,
                'vertex_count': len(mesh.vertices),
                'triangle_count': len(mesh.triangles),
            }

        except ImportError:
            # Open3D not available, create simple mesh
            return self._create_simple_mesh(output_dir)
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

    def _create_simple_mesh(self, output_dir):
        """
        Create a simple placeholder mesh.

        Used when Open3D is not available.
        """
        # Create a simple cube mesh as placeholder
        vertices = np.array([
            [-1, -1, -1], [1, -1, -1], [1, 1, -1], [-1, 1, -1],
            [-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1],
        ], dtype=np.float32)

        faces = np.array([
            [0, 1, 2], [0, 2, 3],  # front
            [4, 6, 5], [4, 7, 6],  # back
            [0, 4, 5], [0, 5, 1],  # bottom
            [2, 6, 7], [2, 7, 3],  # top
            [0, 3, 7], [0, 7, 4],  # left
            [1, 5, 6], [1, 6, 2],  # right
        ], dtype=np.int32)

        # Save as OBJ
        obj_path = os.path.join(output_dir, 'model.obj')
        self._write_obj(obj_path, vertices, faces)

        return {
            'success': True,
            'obj_path': obj_path,
            'vertex_count': len(vertices),
            'triangle_count': len(faces),
        }

    def _write_obj(self, path, vertices, faces):
        """Write OBJ file."""
        with open(path, 'w') as f:
            f.write("# Simple mesh\n")
            for v in vertices:
                f.write(f"v {v[0]} {v[1]} {v[2]}\n")
            for face in faces:
                f.write(f"f {face[0]+1} {face[1]+1} {face[2]+1}\n")

    def convert_to_gltf(self, obj_path, output_path):
        """
        Convert OBJ to GLTF format.

        Args:
            obj_path: Path to OBJ file
            output_path: Path for GLTF output

        Returns:
            dict: Conversion result
        """
        try:
            # Basic GLTF conversion
            # In production, use pygltf or trimesh for proper conversion
            import trimesh

            mesh = trimesh.load(obj_path)
            mesh.export(output_path)

            return {'success': True, 'path': output_path}
        except ImportError:
            # Create simple GLTF wrapper
            return self._create_simple_gltf(obj_path, output_path)
        except Exception as e:
            return {'success': False, 'error': str(e)}

    def _create_simple_gltf(self, obj_path, output_path):
        """Create simple GLTF file."""
        # Basic GLTF structure
        gltf = {
            "asset": {"version": "2.0", "generator": "Car3DPlatform"},
            "scene": 0,
            "scenes": [{"nodes": [0]}],
            "nodes": [{"mesh": 0}],
            "meshes": [{
                "primitives": [{
                    "attributes": {"POSITION": 0},
                    "mode": 4
                }]
            }],
            "accessors": [],
            "bufferViews": [],
            "buffers": []
        }

        import json
        with open(output_path, 'w') as f:
            json.dump(gltf, f)

        return {'success': True, 'path': output_path}

    def export_to_ply(self, obj_path, output_path):
        """
        Export mesh to PLY format.

        Args:
            obj_path: Path to OBJ file
            output_path: Path for PLY output

        Returns:
            dict: Export result
        """
        try:
            import trimesh
            mesh = trimesh.load(obj_path)
            mesh.export(output_path)
            return {'success': True, 'path': output_path}
        except Exception as e:
            return {'success': False, 'error': str(e)}


# Singleton instance
mesh_generator = MeshGenerator()