"""Geometric intersection calculations (ray-plane intersections, plane definitions)."""
import numpy as np
from core_geometry.plane import Plane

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
    ground_plane = Plane(normal=[0, 1, 0], point=[0, 0, 0])
    return ray_plane_intersection(origin, direction, ground_plane)

def compute_plane_from_rays(ray1, ray2, camera_pos):
    """Compute a plane passing through camera and two ray directions."""
    # Create two vectors from camera into space
    v1 = ray1 / np.linalg.norm(ray1)
    v2 = ray2 / np.linalg.norm(ray2)
    normal = np.cross(v1, v2)
    norm_len = np.linalg.norm(normal)
    if norm_len == 0:
        return None
    normal = normal / norm_len
    # Use camera_pos as point on plane
    d = -np.dot(normal, camera_pos)
    return {'normal': normal, 'offset': d}

def get_largest_diameters(camera, rect_x, rect_y, rect_width, rect_height):

    screen_points, projected_ground_points = compute_global_positions(camera, rect_x, rect_y, rect_width, rect_height)

    # Compute planes from rays (no need to intersect ground anymore)
    corners_2D = [
        screen_points[0],
        screen_points[1],
        screen_points[3],
        screen_points[2]
    ]

    rect_center_3D = projected_ground_points[4]  # Center point in 3D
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
        plane = compute_plane_from_rays(ray1, ray2, camera.position)
        assert plane is not None
        planes.append((label, plane))

    # Compute largest fitting sphere diameters
    plane_distances = {}

    print(f'planes: {planes}')

    for label, plane in planes:
        if rect_center_3D is not None and not np.isnan(rect_center_3D).any():
            dist = np.dot(plane['normal'], rect_center_3D) + plane['offset']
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

def compute_global_positions(camera, rect_x, rect_y, rect_width, rect_height):

    rect_top_left_2D = (rect_x - rect_width // 2, rect_y - rect_height // 2)
    rect_top_right_2D = (rect_x + rect_width // 2, rect_y - rect_height // 2)
    rect_bottom_left_2D = (rect_x - rect_width // 2, rect_y + rect_height // 2)
    rect_bottom_right_2D = (rect_x + rect_width // 2, rect_y + rect_height // 2)
    rect_center_2D = (rect_x, rect_y)

    screen_points = [
        rect_top_left_2D,
        rect_top_right_2D,
        rect_bottom_left_2D,
        rect_bottom_right_2D,
        rect_center_2D
    ]
    projected_ground_points = []
    for sx, sy in screen_points:
        world_ray_pos, world_ray_dir = camera.get_ray_from_pixel(sx, sy)
        hit = ray_plane_intersection_y0(world_ray_pos, world_ray_dir)
        if hit is not None:
            projected_ground_points.append(hit)
        else:
            projected_ground_points.append(np.array([np.nan, np.nan, np.nan]))
    
    # rect_top_left_3D = projected_ground_points[0]
    # rect_top_right_3D = projected_ground_points[1]
    # rect_bottom_left_3D = projected_ground_points[2]
    # rect_bottom_right_3D = projected_ground_points[3]
    # rect_center_3D = projected_ground_points[4]

    return screen_points, projected_ground_points
