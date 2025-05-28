"""Utility functions for object size estimation and camera view simulation."""
import numpy as np
from core_geometry import camera_model, intersection

def estimate_size_from_pixels(cx_px: float, cy_px: float, box_w_px: float, box_h_px: float,
                              camera_height: float, pitch_deg: float, yaw_deg: float,
                              fov_x_deg: float, image_width: int, image_height: int,
                              fov_y_deg: float = None):
    """
    Estimate the physical dimensions (width, height) of an object from a bounding box in pixel coordinates.
    cx_px, cy_px: center of bounding box in pixel coordinates.
    box_w_px, box_h_px: width and height of bounding box in pixels.
    camera_height: height of the camera above ground (in same unit as output, e.g., meters).
    pitch_deg, yaw_deg: camera pitch and yaw angles in degrees.
    fov_x_deg: horizontal field of view of the camera in degrees.
    image_width, image_height: image resolution (pixels).
    fov_y_deg: vertical field of view in degrees (optional). If not provided, it is derived from fov_x_deg and aspect ratio.
    Returns: (object_width, object_height) in the same unit as camera_height.
    """
    # Convert FOV to radians and compute vertical FOV if not given
    fov_x_rad = np.radians(fov_x_deg)
    if fov_y_deg is not None:
        fov_y_rad = np.radians(fov_y_deg)
    else:
        aspect = image_height / image_width
        fov_y_rad = 2 * np.arctan(np.tan(fov_x_rad / 2.0) * aspect)
    # Calculate pixel coordinates of the 4 bounding box corners
    half_w = box_w_px / 2.0
    half_h = box_h_px / 2.0
    top_left     = (cx_px - half_w, cy_px - half_h)
    top_right    = (cx_px + half_w, cy_px - half_h)
    bottom_right = (cx_px + half_w, cy_px + half_h)
    bottom_left  = (cx_px - half_w, cy_px + half_h)
    corners_px = [top_left, top_right, bottom_right, bottom_left]
    # Compute world rays for each corner from the camera
    corner_rays = []
    for (px, py) in corners_px:
        nx, ny = camera_model.screen_to_normalized(px, py, image_width, image_height)
        ray_dir = camera_model.compute_ray_direction(nx, ny, fov_x_rad, fov_y_rad)
        world_ray = camera_model.rotate_ray(ray_dir, yaw_deg, pitch_deg)
        corner_rays.append(world_ray)
    # Compute ray for the center of the bounding box
    nx_center, ny_center = camera_model.screen_to_normalized(cx_px, cy_px, image_width, image_height)
    center_ray_dir = camera_model.compute_ray_direction(nx_center, ny_center, fov_x_rad, fov_y_rad)
    center_world_ray = camera_model.rotate_ray(center_ray_dir, yaw_deg, pitch_deg)
    # Find ground intersection of the center ray
    camera_pos = np.array([0.0, camera_height, 0.0], dtype=float)
    center_intersection = intersection.ray_ground_intersection(camera_pos, center_world_ray)
    # Compute planes for each side of the bounding box using adjacent corner rays
    plane_labels = ['top', 'right', 'bottom', 'left']
    ray_pairs = [
        (corner_rays[0], corner_rays[1]),  # top edge
        (corner_rays[1], corner_rays[2]),  # right edge
        (corner_rays[2], corner_rays[3]),  # bottom edge
        (corner_rays[3], corner_rays[0])   # left edge
    ]
    plane_distances = {}
    for (ray1, ray2), label in zip(ray_pairs, plane_labels):
        plane = intersection.compute_plane_from_rays(ray1, ray2, camera_pos)
        if plane is not None:
            if center_intersection is not None and not np.isnan(center_intersection).any():
                # Distance from the center point to this plane
                dist = np.dot(plane['normal'], center_intersection) + plane['offset']
                plane_distances[label] = max(0.0, dist)  # use positive distance or 0
            else:
                plane_distances[label] = 0.0
        else:
            # If plane couldn't be defined (rays parallel), treat distance as 0
            plane_distances[label] = 0.0
    # Compute object width and height (double the minimum half-distance between opposite planes)
    width  = 2 * min(plane_distances.get('left', 0.0), plane_distances.get('right', 0.0))
    height = 2 * min(plane_distances.get('top', 0.0), plane_distances.get('bottom', 0.0))
    return width, height

def estimate_size_from_relative(cx_rel: float, cy_rel: float, box_w_rel: float, box_h_rel: float,
                                camera_height: float, pitch_deg: float, yaw_deg: float,
                                fov_x_deg: float, image_width: int, image_height: int,
                                fov_y_deg: float = None):
    """
    Convenience function to estimate object size from a bounding box given in relative coordinates [0,1].
    Converts relative (fraction of image) coordinates to pixels and calls estimate_size_from_pixels.
    """
    cx_px = cx_rel * image_width
    cy_px = cy_rel * image_height
    w_px = box_w_rel * image_width
    h_px = box_h_rel * image_height
    return estimate_size_from_pixels(cx_px, cy_px, w_px, h_px,
                                     camera_height, pitch_deg, yaw_deg,
                                     fov_x_deg, image_width, image_height, fov_y_deg)

def get_camera_rays(fov_x_rad: float, fov_y_rad: float, image_width: int, image_height: int):
    """
    Generate a grid of direction vectors for each pixel in the image (camera coordinate system).
    Returns a numpy array of shape (image_height, image_width, 3) with a direction vector per pixel.
    """
    # Create a grid of normalized device coordinates for the image
    xs = np.linspace(-1.0, 1.0, image_width)
    ys = np.linspace(1.0, -1.0, image_height)  # from top (1) to bottom (-1)
    norm_x, norm_y = np.meshgrid(xs, ys)
    # Compute ray direction components for each grid point
    dir_x = norm_x * np.tan(fov_x_rad / 2.0)
    dir_y = norm_y * np.tan(fov_y_rad / 2.0)
    dir_z = -1.0
    # Stack into direction vectors and normalize
    dirs = np.stack([dir_x, dir_y, np.full_like(dir_x, dir_z)], axis=-1)
    norms = np.linalg.norm(dirs, axis=2, keepdims=True)
    return dirs / norms  # shape (H, W, 3), each a unit vector

def rotate_rays(directions: np.ndarray, yaw_deg: float, pitch_deg: float):
    """
    Apply yaw and pitch rotation to an array of direction vectors.
    directions: numpy array (H, W, 3) of ray directions in camera coords.
    Returns an array of the same shape with each direction vector rotated by (yaw_deg, pitch_deg).
    """
    # Compute combined rotation matrix
    yaw_rad = np.radians(yaw_deg)
    pitch_rad = np.radians(pitch_deg)
    cos_y, sin_y = np.cos(yaw_rad), np.sin(yaw_rad)
    R_yaw = np.array([
        [cos_y, 0, sin_y],
        [0,     1,    0],
        [-sin_y, 0, cos_y]
    ], dtype=float)
    cos_p, sin_p = np.cos(pitch_rad), np.sin(pitch_rad)
    R_pitch = np.array([
        [1,    0,     0],
        [0, cos_p, -sin_p],
        [0, sin_p,  cos_p]
    ], dtype=float)
    R = R_yaw @ R_pitch
    # Rotate all direction vectors
    H, W, _ = directions.shape
    dirs_flat = directions.reshape(-1, 3).T  # shape (3, H*W)
    rotated_flat = R @ dirs_flat
    rotated = rotated_flat.T.reshape(H, W, 3)
    return rotated

def compute_ground_distances(directions: np.ndarray, camera_pos: np.ndarray):
    """
    For each direction vector in a (H, W, 3) array (world coordinates),
    compute the distance from the camera to the ground (y=0) intersection point.
    Returns a (H, W) array of distances (0 where no intersection).
    """
    # Only consider rays pointing downward (direction[1] < 0)
    dir_y = directions[:, :, 1]
    valid = dir_y < 0
    t = np.zeros_like(dir_y)
    t[valid] = -camera_pos[1] / dir_y[valid]  # parameter t for ground intersection
    # Compute intersection points and distances for valid rays
    hit_points = directions * t[..., np.newaxis]
    distances = np.linalg.norm(hit_points, axis=2)
    # Set no-hit and upward rays distances to 0
    distances[~valid] = 0.0
    distances[t < 0] = 0.0
    return distances

def normalize_to_color(distances: np.ndarray, max_distance: float):
    """
    Convert a 2D array of distances to a grayscale RGB image.
    Closer distances => brighter pixels; distances >= max_distance => black.
    Returns a uint8 numpy array of shape (H, W, 3).
    """
    norm = np.clip(distances / max_distance, 0.0, 1.0)
    gray = (1.0 - norm) * 255.0  # invert: closer = 255, farther = 0
    gray = gray.astype(np.uint8)
    # Create 3-channel grayscale image
    return np.stack([gray, gray, gray], axis=-1)
