"""Camera model computations for projective geometry."""
import numpy as np

def screen_to_normalized(x_px: float, y_px: float, image_width: int, image_height: int):
    """
    Convert screen pixel coordinates to normalized device coordinates (NDC) in range [-1,1].
    (0,0) at top-left maps to (-1, 1), and (image_width, image_height) maps to (1, -1).
    """
    nx = (x_px / image_width) * 2.0 - 1.0
    ny = 1.0 - (y_px / image_height) * 2.0  # invert Y axis
    return nx, ny

def compute_ray_direction(norm_x: float, norm_y: float, fov_x_rad: float, fov_y_rad: float):
    """
    Compute a 3D ray direction in camera coordinates given normalized screen coords and FOV.
    The ray is computed for a pinhole camera model with given horizontal and vertical field-of-view (in radians).
    Returns a normalized 3D direction vector.
    """
    # Perspective projection model:
    # norm_x, norm_y in [-1,1] correspond to the field-of-view extents.
    # Compute ray direction components before normalization.
    x = norm_x * np.tan(fov_x_rad / 2.0)
    y = norm_y * np.tan(fov_y_rad / 2.0)
    z = -1.0  # camera looks along negative Z axis
    ray = np.array([x, y, z], dtype=float)
    return ray / np.linalg.norm(ray)  # normalize the ray vector

def rotate_ray(ray: np.ndarray, yaw_deg: float, pitch_deg: float):
    """
    Rotate a direction vector by the camera's yaw and pitch angles (in degrees).
    Yaw is rotation around the Y-axis (vertical axis), and pitch is rotation around the X-axis.
    The rotation is applied in order: first yaw, then pitch.
    Returns a new rotated direction vector (numpy array of shape (3,)).
    """
    # Convert angles to radians
    yaw_rad = np.radians(yaw_deg)
    pitch_rad = np.radians(pitch_deg)
    # Rotation matrix for yaw (Y axis)
    cos_y, sin_y = np.cos(yaw_rad), np.sin(yaw_rad)
    R_yaw = np.array([
        [cos_y, 0, sin_y],
        [0,     1,    0],
        [-sin_y, 0, cos_y]
    ], dtype=float)
    # Rotation matrix for pitch (X axis)
    cos_p, sin_p = np.cos(pitch_rad), np.sin(pitch_rad)
    R_pitch = np.array([
        [1,    0,     0],
        [0, cos_p, -sin_p],
        [0, sin_p,  cos_p]
    ], dtype=float)
    # Combined rotation: first yaw, then pitch
    R = R_yaw @ R_pitch
    return R @ ray

