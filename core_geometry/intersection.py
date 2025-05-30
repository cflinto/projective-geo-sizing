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

# Get the 4 planes formed by the box edges and the camera position.
def get_box_planes(camera, rect_x, rect_y, rect_width, rect_height):
    box_vertices_2D = get_box_vertices_2D(rect_x, rect_y, rect_width, rect_height)

    corners_2D = [box_vertices_2D[0], box_vertices_2D[1], box_vertices_2D[3], box_vertices_2D[2]]

    # Get the rays directions
    corner_rays = []
    for sx, sy in corners_2D:
        _, world_ray_dir = camera.get_ray_from_pixel(sx, sy)
        corner_rays.append(world_ray_dir)

    # Get the ray pairs forming the box edges
    ray_pairs = [
        (corner_rays[0], corner_rays[1]),  # top
        (corner_rays[1], corner_rays[2]),  # right
        (corner_rays[2], corner_rays[3]),  # bottom
        (corner_rays[3], corner_rays[0])   # left
    ]

    # Get the planes from the ray pairs (edges)
    planes = []
    for ray1, ray2 in ray_pairs:
        plane = get_plane_from_rays(ray1, ray2, camera.position)
        if plane is not None:
            planes.append(plane)

    return planes

# Get the distance from a point and each plane.
def get_point_distances_to_planes(point, planes):
    """
    Get signed distances from a point to each plane.

    Parameters:
    - point (np.ndarray): 3D point to measure distances from
    - planes (list of Plane): List of Plane objects

    Returns:
    - dict: Distances keyed by plane index
    """
    distances = {}
    for i, plane in enumerate(planes):
        distances[i] = abs(plane.signed_distance_to(point))
    return distances

def get_largest_diameters(camera, rect_x, rect_y, rect_width, rect_height):
    """
    Compute the largest fitting ellipse diameters for a rectangle in camera view.

    Parameters:
    - camera: Camera object with position and ray computation methods
    - rect_x, rect_y: Top-left corner of the rectangle in pixel coordinates
    - rect_width, rect_height: Width and height of the rectangle in pixels

    Returns:
    - tuple: (largest_x_diameter, largest_y_diameter)
    """
    planes = get_box_planes(camera, rect_x, rect_y, rect_width, rect_height)

    # Get center point in 3D
    center_projected_3D = get_projected_box_vertices(camera, rect_x, rect_y, rect_width, rect_height)[4]
    
    # Get distances from center to each plane
    distances = get_point_distances_to_planes(center_projected_3D, planes)

    # Extract diameters
    # largest_x = 2 * min(distances.get(1, 0), distances.get(3, 0))  # right/left
    # largest_y = 2 * min(distances.get(0, 0), distances.get(2, 0))  # top/bottom
    # V2: take the sum
    largest_x = distances.get(1, 0) + distances.get(3, 0) # right/left
    largest_y = distances.get(0, 0) + distances.get(2, 0) # top/bottom

    # Interesting, as it shows that left and right are not always the same, and top/bottom can also differ:
    print(f'left: {distances.get(3, 0):.2f}')
    print(f'right: {distances.get(1, 0):.2f}')
    print(f'top: {distances.get(0, 0):.2f}')
    print(f'bottom: {distances.get(2, 0):.2f}')

    
    return largest_x, largest_y
