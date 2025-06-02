import sys
import numpy as np

from core_geometry.plane import Plane
from core_geometry.intersection import ray_plane_intersection, ray_plane_intersection_y0, get_plane_from_rays

def test_ray_plane_intersection_direct_hit():
    plane = Plane([0, 1, 0], [0, 0, 0])
    origin = np.array([0, 5, 0])
    direction = np.array([0, -1, 0])
    hit = ray_plane_intersection(origin, direction, plane)
    assert hit is not None
    assert np.allclose(hit, [0, 0, 0])

def test_ray_plane_intersection_parallel():
    plane = Plane([0, 1, 0], [0, 0, 0])
    origin = np.array([0, 5, 0])
    direction = np.array([1, 0, 0])  # Parallel
    hit = ray_plane_intersection(origin, direction, plane)
    assert hit is None

def test_ray_plane_intersection_away():
    plane = Plane([0, 1, 0], [0, 0, 0])
    origin = np.array([0, -5, 0])
    direction = np.array([0, -1, 0])  # Going away from plane
    hit = ray_plane_intersection(origin, direction, plane)
    assert hit is None

def test_ray_plane_intersection_behind_origin():
    plane = Plane([0, 1, 0], [0, 10, 0])
    origin = np.array([0, 5, 0])
    direction = np.array([0, -1, 0])
    hit = ray_plane_intersection(origin, direction, plane)
    assert hit is None

def test_ray_plane_intersection_y0_valid():
    origin = np.array([0, 10, 0])
    direction = np.array([0, -1, 0])
    hit = ray_plane_intersection_y0(origin, direction)
    assert hit is not None
    assert np.allclose(hit, [0, 0, 0])

def test_ray_plane_intersection_y0_upward():
    origin = np.array([0, 10, 0])
    direction = np.array([0, 1, 0])
    hit = ray_plane_intersection_y0(origin, direction)
    assert hit is None

def test_get_plane_from_rays_valid():
    ray1 = np.array([1, 0, 0])
    ray2 = np.array([0, 0, 1])
    camera_pos = np.array([0, 0, 0])
    plane = get_plane_from_rays(ray1, ray2, camera_pos)
    assert plane is not None
    assert np.allclose(np.dot(plane.normal, ray1), 0)
    assert np.allclose(np.dot(plane.normal, ray2), 0)

def test_get_plane_from_rays_collinear():
    ray1 = np.array([1, 0, 0])
    ray2 = np.array([2, 0, 0])
    camera_pos = np.array([0, 0, 0])
    plane = get_plane_from_rays(ray1, ray2, camera_pos)
    assert plane is None

if __name__ == "__main__":
    test_ray_plane_intersection_direct_hit()
    test_ray_plane_intersection_parallel()
    test_ray_plane_intersection_away()
    test_ray_plane_intersection_behind_origin()
    test_ray_plane_intersection_y0_valid()
    test_ray_plane_intersection_y0_upward()
    test_get_plane_from_rays_valid()
    test_get_plane_from_rays_collinear()
    print("All intersection tests passed.")
