import numpy as np
import pandas as pd
import sys
from core_geometry.camera_model import Camera
from core_geometry.intersection import get_largest_diameters

def print_csv_error(filename, include_non_plastic=False):
    df = pd.read_csv("data/yolo_groundtruth_data.csv")

    if not include_non_plastic:
        df = df[df["class"] == 0]  # Only class 0

    WIDTH, HEIGHT = 192 * 4, 108 * 4
    f_mm = 4.6
    sensor_w_mm = 5.6
    sensor_h_mm = 3.2
    CAMERA_HEIGHT = 2.12

    camera = Camera((WIDTH, HEIGHT), position=[0.0, CAMERA_HEIGHT, 0.0])
    camera.set_focal_length_and_sensor(f_mm / 1000, (sensor_w_mm / 1000, sensor_h_mm / 1000))
    camera.yaw_deg = 0.0
    camera.pitch_deg = -25.5

    per_pixel_sensitivities = [[], []]

    predictions = []

    for _, row in df.iterrows():
        x_c, y_c, w, h, true_w, true_h = row[["x_c", "y_c", "w", "h", "true_width_cm", "true_height_cm"]]
        rect_x = int((x_c - w / 2) * camera.resolution_px[0])
        rect_y = int((y_c - h / 2) * camera.resolution_px[1])
        rect_width = int(w * camera.resolution_px[0])
        rect_height = int(h * camera.resolution_px[1])
        
        largest_x, largest_y = get_largest_diameters(camera, rect_x, rect_y, rect_width, rect_height)
        pred_w = largest_x * 100
        pred_h = largest_y * 100

        predictions.append((true_w, true_h, pred_w, pred_h))

        # # If we always predict (0,0), we get the following:
        # predictions.append((true_w, true_h, 0, 0))
        # # MAE Width (cm): 28.31, MAE Height (cm): 7.97
        # # Standard Deviation Width (cm): 4.06, Standard Deviation Height (cm): 1.24
        # # Average Relative Error Width: 1.00, Average Relative Error Height: 1.00
        # # MAE Width (cm): 83.32, MAE Height (cm): 18.61
        # # Standard Deviation Width (cm): 92.00, Standard Deviation Height (cm): 17.82
        # # Average Relative Error Width: 1.00, Average Relative Error Height: 1.00
        # # Hence, the test should at least ensure values lower than these.

        # for each direction (up/down/left/right): add one pixel and add the difference to the per-pixel sensitivity
        for dir in range(4):
            distorted_rect_x = rect_x
            distorted_rect_y = rect_y
            distorted_rect_w = rect_width
            distorted_rect_h = rect_height
            if dir == 0:
                distorted_rect_y -= 1
                distorted_rect_h += 1
            elif dir == 1:
                distorted_rect_h += 1
            elif dir == 2:
                distorted_rect_x -= 1
                distorted_rect_w += 1
            elif dir == 3:
                distorted_rect_w += 1
            distorted_largest_x, distorted_largest_y = get_largest_diameters(camera, distorted_rect_x, distorted_rect_y, distorted_rect_w, distorted_rect_h)

            distorted_pred_w = distorted_largest_x * 100
            distorted_pred_h = distorted_largest_y * 100

            if dir in [2, 3]:
                per_pixel_sensitivities[0].append(np.abs(pred_w - distorted_pred_w))
            else:
                per_pixel_sensitivities[1].append(np.abs(pred_h - distorted_pred_h))

    # Calculate the average per-pixel sensitivities
    per_pixel_sensitivities = [np.mean(sensitivities) for sensitivities in per_pixel_sensitivities]
    print(f"Per-pixel sensitivities: {per_pixel_sensitivities}")

    arr = np.array(predictions)
    err_w = arr[:, 2] - arr[:, 0]
    err_h = arr[:, 3] - arr[:, 1]

    mae_w = np.mean(np.abs(err_w))
    mae_h = np.mean(np.abs(err_h))
    std_err_h = np.std(err_h, ddof=1)
    std_err_w = np.std(err_w, ddof=1)
    avg_rel_err_w = np.mean(np.abs(err_w / arr[:, 0]))
    avg_rel_err_h = np.mean(np.abs(err_h / arr[:, 1]))

    # Uncomment if you want to see the results
    print(f"MAE Width (cm): {mae_w:.2f}, MAE Height (cm): {mae_h:.2f}")
    print(f"Standard Deviation Width (cm): {std_err_w:.2f}, Standard Deviation Height (cm): {std_err_h:.2f}")
    print(f"Average Relative Error Width: {np.mean(np.abs(err_w / arr[:, 0])):.2f}, Average Relative Error Height: {np.mean(np.abs(err_h / arr[:, 1])):.2f}")

    return predictions

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python get_csv_error.py <filename>")
        sys.exit(1)
    filename = sys.argv[1]

    preds = print_csv_error(filename)
    for i, (tw, th, pw, ph) in enumerate(preds):
        print(f"Ligne {i+1} → True: ({tw:.1f}, {th:.1f}) cm | Pred: ({pw:.1f}, {ph:.1f}) cm")

    print_csv_error(filename)
    print_csv_error(filename, include_non_plastic=True)
