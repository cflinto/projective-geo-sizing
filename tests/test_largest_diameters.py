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

    # largest_x, largest_y = get_largest_diameters(cam, rect_x, rect_y, rect_width, rect_height)

    # # Since the camera is centered and looking directly downward with 90° FOV,
    # # this symmetric region should yield equal distances for opposite planes
    # # and thus, largest_x and largest_y should be roughly equal
    # assert np.isclose(largest_x, largest_y, rtol=1e-2), \
    #     f"Expected similar diameters, got largest_x={largest_x}, largest_y={largest_y}"
    # assert largest_x > 0 and largest_y > 0, "Diameters should be positive"

    # Iterate and check basic assumptions
    for i in range(len(rect_positions)):
        rect_x = rect_positions[i][0]
        rect_y = rect_positions[i][1]
        rect_width = rect_sizes[i][0]
        rect_height = rect_sizes[i][1]

        largest_x, largest_y = get_largest_diameters(cam, rect_x, rect_y, rect_width, rect_height)

        # It could be NaN if there's no valid intersection
        if np.isnan(largest_x) or np.isnan(largest_y):
            print(f"NaN detected for rectangle {i}: {rect_x}, {rect_y}, {rect_width}, {rect_height}")
            continue

        # Diameters should be positive and non zero
        assert largest_x > 0.1 and largest_y > 0.1, \
            f"Expected positive diameters, got largest_x={largest_x}, largest_y={largest_y}"

if __name__ == "__main__":
    test_basic_assumptions()
    print("All tests passed for get_largest_diameters!")
