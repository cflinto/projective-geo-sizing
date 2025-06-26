import numpy as np

from core_geometry.camera_model import Camera

def test_camera_fov_conversion():
    cam = Camera((1920, 1080))
    cam.FOV_deg = 90
    assert np.isclose(cam.FOVx_deg, 90)
    expected_FOVy_deg = np.degrees(np.radians(90) * (1080 / 1920))
    assert np.isclose(cam.FOVy_deg, expected_FOVy_deg)

def test_camera_optics_to_fov():
    cam = Camera((1920, 1080))
    cam.set_focal_length_and_sensor(4.6, (5.6, 3.2))
    expected_FOVx = 2 * np.arctan(5.6 / (2 * 4.6))
    expected_FOVy = 2 * np.arctan(3.2 / (2 * 4.6))
    assert np.isclose(cam.FOVx_rad, expected_FOVx)
    assert np.isclose(cam.FOVy_rad, expected_FOVy)
    ray, direction = cam.get_world_ray(960, 540)
    assert not np.isnan(ray).any()

def test_camera_ray_center_direction():
    cam = Camera((1920, 1080))
    cam.FOV_deg = 90
    origin, direction = cam.get_world_ray(959.5, 539.5)
    assert np.isclose(cam.yaw_rad, 0.0)
    assert np.isclose(cam.pitch_rad, 0.0)
    expected_dir = np.array([0, 0, -1])
    assert np.allclose(direction / np.linalg.norm(direction), expected_dir)
    assert np.allclose(origin, cam.position)

def test_camera_rotation_matrix_identity():
    cam = Camera((1920, 1080), FOVx_rad=np.radians(90), FOVy_rad=np.radians(60))
    R = cam.rotation_matrix
    assert np.allclose(R @ R.T, np.eye(3), atol=1e-6)
    assert np.isclose(np.linalg.det(R), 1.0)

if __name__ == "__main__":
    test_camera_fov_conversion()
    test_camera_optics_to_fov()
    test_camera_ray_center_direction()
    test_camera_rotation_matrix_identity()
    print("All camera tests passed.")

