"""Geometric intersection calculations (ray-plane intersections, plane definitions)."""
import numpy as np
from core_geometry.plane import Plane
from core_geometry.utils import get_box_vertices_2D

def ray_plane_intersection(origin, direction, plane: Plane):
    """
    Intersect a ray with a given Plane.

    Parameters:
    - origin (np.ndarray): Ray origin point
    - direction (np.ndarray): Ray direction vector (not necessarily normalized)
    - plane (Plane): Plane object

    Returns:
    - np.ndarray or None: Intersection point, or None if no valid intersection
    """
    denom = np.dot(plane.normal, direction)
    if np.isclose(denom, 0) or denom >= 0:
        return None  # Ray is parallel or pointing away from the plane

    t = -(np.dot(plane.normal, origin) + plane.offset) / denom
    if t < 0:
        # Intersection is behind the ray origin
        return None
    return origin + t * direction

def ray_plane_intersection_y0(origin, direction):
    """
    Special-case intersection with horizontal plane y=0.
    Returns None if the ray is not pointing downward.
    """
    ground_plane = Plane(normal=[0, 1, 0], offset=0.0)  # Plane at y=0
    return ray_plane_intersection(origin, direction, ground_plane)

def get_plane_from_rays(ray_dir_1, ray_dir_2, camera_pos):
    """
    Get the plane defined by two rays originating from the camera position.

    Parameters:
    - ray1, ray2 (np.ndarray): Ray direction vectors
    - camera_pos (np.ndarray): Origin point (camera position)

    Returns:
    - Plane or None: Plane object, or None if rays are colinear
    """
    # Normalize the ray directions
    v1 = ray_dir_1 / np.linalg.norm(ray_dir_1)
    v2 = ray_dir_2 / np.linalg.norm(ray_dir_2)

    # Compute normal from cross product
    normal = np.cross(v1, v2)
    norm_len = np.linalg.norm(normal)
    if norm_len == 0:
        return None  # Rays are colinear, no valid plane

    normal = normal / norm_len
    return Plane(normal=normal, offset=-np.dot(normal, camera_pos))

def get_largest_diameters(camera, rect_x, rect_y, rect_width, rect_height):

    box_vertices_2D = get_box_vertices_2D(rect_x, rect_y, rect_width, rect_height)
    projected_box_vertices = get_projected_box_vertices(camera, rect_x, rect_y, rect_width, rect_height)

    # Compute planes from rays (no need to intersect ground anymore)
    corners_2D = [
        box_vertices_2D[0],
        box_vertices_2D[1],
        box_vertices_2D[3],
        box_vertices_2D[2]
    ]

    rect_center_3D = projected_box_vertices[4]  # Center point in 3D
    assert rect_center_3D is not None

    # Compute rays for corners
    corner_rays = []
    for sx, sy in corners_2D:
        _, world_ray_dir = camera.get_ray_from_pixel(sx, sy)
        corner_rays.append(world_ray_dir)

    # Plane edges: each from two rays (one per rectangle edge)
    planes = []
    plane_labels = ['top', 'right', 'bottom', 'left']
    ray_pairs = [
        (corner_rays[0], corner_rays[1]),
        (corner_rays[1], corner_rays[2]),
        (corner_rays[2], corner_rays[3]),
        (corner_rays[3], corner_rays[0])
    ]

    for (ray1, ray2), label in zip(ray_pairs, plane_labels):
        plane = get_plane_from_rays(ray1, ray2, camera.position)
        assert plane is not None
        planes.append((label, plane))

    # Compute largest fitting sphere diameters
    plane_distances = {}

    print(f'planes: {planes}')

    for label, plane in planes:
        if rect_center_3D is not None and not np.isnan(rect_center_3D).any():
            dist = plane.signed_distance_to(rect_center_3D)
            plane_distances[label] = max(0.0, dist)  # clamp to 0 if negative (outside)
            print(f'Plane {label} distance: set to {plane_distances[label]:.2f} (dist={dist:.2f})')
        else:
            plane_distances[label] = 0.0  # fallback if no center

    print(f'Plane distances: {plane_distances}')

    # Extract diameters
    largest_x = 2 * min(plane_distances.get('left', 0.0), plane_distances.get('right', 0.0))
    largest_y = 2 * min(plane_distances.get('top', 0.0), plane_distances.get('bottom', 0.0))

    # Interesting, as it shows that left and right are not always the same, and top/bottom can also differ:
    print(f'left: {plane_distances.get("left", 0.0):.2f}')
    print(f'right: {plane_distances.get("right", 0.0):.2f}')
    print(f'top: {plane_distances.get("top", 0.0):.2f}')
    print(f'bottom: {plane_distances.get("bottom", 0.0):.2f}')

    return largest_x, largest_y, planes

def get_projected_box_vertices(camera, rect_x, rect_y, rect_width, rect_height):

    vertices_2D = get_box_vertices_2D(rect_x, rect_y, rect_width, rect_height)

    vertices_3D = []
    for sx, sy in vertices_2D:
        world_ray_pos, world_ray_dir = camera.get_ray_from_pixel(sx, sy)
        hit = ray_plane_intersection_y0(world_ray_pos, world_ray_dir)
        if hit is not None:
            vertices_3D.append(hit)
        else:
            vertices_3D.append(np.array([np.nan, np.nan, np.nan]))

    return vertices_3D
