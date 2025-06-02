from core_geometry.camera_model import Camera
from core_geometry.intersection import get_largest_diameters
import numpy as np

def test_basic_assumptions():
    """
    Test get_largest_diameters with a camera looking directly downward over a centered square.
    The output should be symmetric and match expectations.
    """
    # Random values
    cam = Camera((752, 500))
    cam.FOV_deg = 76
    cam.position = np.array([-5, 7, 1])
    cam.yaw_rad = 11.0
    cam.pitch_rad = 15.5

    # Rectangle is centered in the view
    rect_positions = [[20, 20], [20, 500], [104, 20], [104, 500], 
                      [20, 20], [20, 500], [104, 20], [104, 500]]
    rect_sizes = [[10, 50], [555, 22], [110, 50], [71, 22],
                  [39, 50], [51, 55], [10, 50], [24, 800]]

    # Iterate and check basic assumptions
    for i in range(len(rect_positions)):
        rect_x = rect_positions[i][0]
        rect_y = rect_positions[i][1]
        rect_width = rect_sizes[i][0]
        rect_height = rect_sizes[i][1]

        largest_x, largest_y = get_largest_diameters(cam, rect_x, rect_y, rect_width, rect_height)

        # It could be NaN if there's no valid intersection
        if np.isnan(largest_x) or np.isnan(largest_y):
            # print(f"NaN detected for rectangle {i}: {rect_x}, {rect_y}, {rect_width}, {rect_height}")
            continue

        # Diameters should be positive and non zero
        assert largest_x > 0.1 and largest_y > 0.1, \
            f"Expected positive diameters, got largest_x={largest_x}, largest_y={largest_y}"


def test_yaw_constant():
    # Test that yaw does not affect the largest diameters
    # (Turning the camera on the vertical axis should not change the object's size)
    
    
    configurations = [
        {
            'pitch': 0.0,
            'camera_position': np.array([-5, 7, 1]),
            'FOVx_rad': np.radians(76),
            'FOVy_rad': np.radians(50),
            'resolution': (752, 500),
        }
    ]

    for config in configurations:
        cam = Camera(config['resolution'])
        cam.FOVx_rad = config['FOVx_rad']
        cam.FOVy_rad = config['FOVy_rad']
        cam.position = config['camera_position']
        cam.pitch_rad = config['pitch']

        rect_positions = [[10, 50], [40, 500], [104, 20], [104, 500], 
                        [77, 80], [30, 500], [500, 200], [104, 500]]
        rect_sizes = [[55, 50], [555, 22], [22, 50], [777, 22],
                    [39, 50], [59, 55], [10, 4], [24, 800]]
        
        for i in range(len(rect_positions)):
            rect_x = rect_positions[i][0]
            rect_y = rect_positions[i][1]
            rect_width = rect_sizes[i][0]
            rect_height = rect_sizes[i][1]

            yaws = [0.0, np.pi / 8, np.pi / 4, np.pi / 2, np.pi * 3 / 4, np.pi, -np.pi / 4, 0.54, 
                    -0.88, -1.57, -2.34, -3.0, 0.0]
            
            largest_diameters = []
        
            for yaw in yaws:
                cam.yaw_rad = yaw
                largest_x, largest_y = get_largest_diameters(cam, rect_x, rect_y, rect_width, rect_height)
                largest_diameters.append((largest_x, largest_y))

            # Check that the largest diameters remain constant across different yaw angles
            for j in range(len(largest_diameters) - 1):
                # The diameters can be NaN, but if so they should both be NaN
                if np.isnan(largest_diameters[j][0]) or np.isnan(largest_diameters[j + 1][0]):
                    assert np.isnan(largest_diameters[j][0]) and np.isnan(largest_diameters[j + 1][0]), \
                        f"Expected both diameters to be NaN, got {largest_diameters[j]} and {largest_diameters[j + 1]}"
                    assert np.isnan(largest_diameters[j][1]) and np.isnan(largest_diameters[j + 1][1]), \
                        f"Expected both diameters to be NaN, got {largest_diameters[j]} and {largest_diameters[j + 1]}"
                else:
                    assert np.isclose(largest_diameters[j][0], largest_diameters[j + 1][0], atol=1e-2), \
                        f"Yaw change affected largest_x: {largest_diameters[j][0]} vs {largest_diameters[j + 1][0]}"
                    assert np.isclose(largest_diameters[j][1], largest_diameters[j + 1][1], atol=1e-2), \
                        f"Yaw change affected largest_y: {largest_diameters[j][1]} vs {largest_diameters[j + 1][1]}"


if __name__ == "__main__":
    test_basic_assumptions()
    test_yaw_constant()
    print("All tests passed for get_largest_diameters!")
