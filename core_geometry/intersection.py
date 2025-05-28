"""Geometric intersection calculations (ray-plane intersections, plane definitions)."""
import numpy as np

def ray_ground_intersection(origin: np.ndarray, direction: np.ndarray):
    """
    Find the intersection of a ray with the horizontal ground plane y=0.
    origin: numpy array (3,) for ray origin (camera position).
    direction: numpy array (3,) normalized direction vector.
    Returns a numpy array (3,) of the intersection point, or None if the ray does not hit the ground.
    """
    # Ray-plane intersection for plane y=0:
    dy = direction[1]
    if dy >= 0:
        # Ray is parallel to ground or pointing upward (no intersection)
        return None
    t = -origin[1] / dy
    if t < 0:
        # Intersection is behind the origin
        return None
    intersection_point = origin + t * direction
    return intersection_point

def compute_plane_from_rays(ray1: np.ndarray, ray2: np.ndarray, camera_pos: np.ndarray):
    """
    Compute the plane defined by the camera position and two ray directions.
    ray1, ray2: numpy arrays (3,) representing two direction vectors.
    camera_pos: numpy array (3,) representing a point on the plane (the camera position).
    Returns a dict with 'normal' (unit normal vector) and 'offset' for the plane equation: normal·X + offset = 0.
    Returns None if the rays are collinear (no unique plane).
    """
    # Normalize ray direction vectors
    v1 = ray1 / np.linalg.norm(ray1)
    v2 = ray2 / np.linalg.norm(ray2)
    # Compute plane normal via cross product
    normal = np.cross(v1, v2)
    norm_len = np.linalg.norm(normal)
    if norm_len == 0:
        # Rays are collinear; no unique plane
        return None
    normal = normal / norm_len
    # Plane equation: normal · X + d = 0. Using camera_pos on plane, compute d.
    d = -np.dot(normal, camera_pos)
    return {'normal': normal, 'offset': d}
