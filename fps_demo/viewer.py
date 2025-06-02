
import pygame
import numpy as np
from core_geometry.camera_model import Camera
from core_geometry.intersection import get_projected_box_vertices, get_box_vertices_2D, get_largest_diameters, get_box_planes
import pandas as pd

# Load CSV with column names
df = pd.read_csv("data/yolo_groundtruth_data.csv")

# Ensure required columns are present
required_columns = ["class", "x_c", "y_c", "w", "h", "true_width_cm", "true_height_cm"]
for col in required_columns:
    if col not in df.columns:
        raise ValueError(f"Missing required column: {col}")

# Convert only the required columns to a NumPy array
YOLO_data = df[required_columns].to_numpy(dtype=np.float32)


# Window and camera settings
WIDTH, HEIGHT = 192*4, 108*4
# FOV = 60  # degrees
CAMERA_HEIGHT = 2.12
MOUSE_SENSITIVITY = 0.05
MAX_DIST = 50.0  # max visible distance in meters


camera = Camera((WIDTH, HEIGHT), 
                position=[0.0, CAMERA_HEIGHT, 0.0])


# Returns the distance from each camera pixel (given as rays) to the ground plane (y=0) as a 2D array.
# This is only for visualization purposes, not for actual intersection.
def compute_distances(ray_positions, ray_dirs):
    """Compute distance from ray origin to ground (y=0) along each ray."""
    origin_y = ray_positions[..., 1]
    dir_y = ray_dirs[..., 1]

    dy = dir_y.copy()
    dy[dy >= 0] = np.nan  # Ignore rays that do not go downward

    t = -origin_y / dy  # intersection time
    t[t < 0] = np.nan   # ignore negative intersections

    rays = ray_dirs * t[..., np.newaxis]
    distances = np.linalg.norm(rays, axis=2)
    distances[np.isnan(t)] = 0
    return distances


def normalize_to_color(distances, max_distance):
    """Convert distances to grayscale 0–255."""
    norm = np.clip(distances / max_distance, 0, 1)
    img = (1 - norm) * 255  # closer = brighter
    return np.stack([img]*3, axis=-1).astype(np.uint8)

def print_values(box_vertices_2D, projected_box_vertices, planes):
    rect_top_left_2D_relative = (box_vertices_2D[0][0]/camera.resolution_px[0], box_vertices_2D[0][1]/camera.resolution_px[1])
    rect_top_right_2D_relative = (box_vertices_2D[1][0]/camera.resolution_px[0], box_vertices_2D[1][1]/camera.resolution_px[1])
    rect_bottom_left_relative = (box_vertices_2D[2][0]/camera.resolution_px[0], box_vertices_2D[2][1]/camera.resolution_px[1])
    rect_bottom_right_2D_relative = (box_vertices_2D[3][0]/camera.resolution_px[0], box_vertices_2D[3][1]/camera.resolution_px[1])
    rect_center_2D_relative = (box_vertices_2D[4][0]/camera.resolution_px[0], box_vertices_2D[4][1]/camera.resolution_px[1])

    print(f'camera_pos={camera.position}')
    print(f'yaw={camera.yaw_deg:.2f}, pitch={camera.pitch_deg:.2f}')
    print(f'FOV_x={camera.FOVx_deg:.2f}, FOV_y={camera.FOVy_deg:.2f}')

    print(f'rect_top_left_2D={box_vertices_2D[0]} (relative={rect_top_left_2D_relative})')
    print(f'rect_top_right_2D={box_vertices_2D[1]} (relative={rect_top_right_2D_relative})')
    print(f'rect_bottom_left_2D={box_vertices_2D[2]} (relative={rect_bottom_left_relative})')
    print(f'rect_bottom_right_2D={box_vertices_2D[3]} (relative={rect_bottom_right_2D_relative})')
    print(f'rect_center_2D={box_vertices_2D[4]} (relative={rect_center_2D_relative})')

    print(f'rect_top_left_3D={projected_box_vertices[0]}')
    print(f'rect_top_right_3D={projected_box_vertices[1]}')
    print(f'rect_bottom_left_3D={projected_box_vertices[2]}')
    print(f'rect_bottom_right_3D={projected_box_vertices[3]}')
    print(f'rect_center_3D={projected_box_vertices[4]}')

    print(f'planes={planes}')

    print(f"largest_x = {largest_x:.3f}, largest_y = {largest_y:.3f}")

    # Compute width and height in relative screen coords
    box_w_rel = (box_vertices_2D[1][0] - box_vertices_2D[0][0]) / camera.resolution_px[0]
    box_h_rel = (box_vertices_2D[2][1] - box_vertices_2D[0][1]) / camera.resolution_px[1]

    # Final YOLO-like line (class_id hardcoded to 0)
    print(f'[0, {rect_center_2D_relative[0]:.6f}, {rect_center_2D_relative[1]:.6f}, {box_w_rel:.6f}, {box_h_rel:.6f}, {largest_x*100:.1f}, {largest_y*100:.1f}]')

def main():
    # FOV = 39.4 # Approx vertical FOV we have for focal point of 4.6mm

    f_mm = 4.6
    sensor_w_mm = 5.6
    sensor_h_mm = 3.2

    camera.set_focal_length_and_sensor(f_mm/1000, (sensor_w_mm/1000, sensor_h_mm/1000))

    global largest_x
    global largest_y

    pygame.init()
    screen = pygame.display.set_mode((camera.resolution_px[0], camera.resolution_px[1]))#, pygame.DOUBLEBUF | pygame.HWSURFACE)
    pygame.display.set_caption("Ground Distance Camera View")
    pygame.event.set_grab(True)
    pygame.mouse.set_visible(False)
    clock = pygame.time.Clock()

    global rect_width
    global rect_height
    global rect_pos

    camera.yaw_deg, camera.pitch_deg = 0.0, -25.5
    rect_width = 100
    rect_height = 80
    rect_pos = [camera.resolution_px[0] // 2 - rect_width // 2, camera.resolution_px[1] // 2 - rect_height // 2]

    np.set_printoptions(precision=2, suppress=True)


    running = True
    while running:
        dt = clock.tick(60)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
        
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False

        # Continuous key press handling
        keys = pygame.key.get_pressed()

        if keys[pygame.K_r]:
            camera.position[1] += 0.05
        if keys[pygame.K_f]:
            camera.position[1] = max(0.1, camera.position[1] - 0.05)
        if keys[pygame.K_t]:
            camera.FOVx_rad = min(np.pi, camera.FOVx_rad + 0.01)
        if keys[pygame.K_g]:
            camera.FOVx_rad = max(0.1, camera.FOVx_rad - 0.01)
        if keys[pygame.K_y]:
            camera.FOVy_rad = min(np.pi, camera.FOVy_rad + 0.01)
        if keys[pygame.K_h]:
            camera.FOVy_rad = max(0.1, camera.FOVy_rad - 0.01)
        if keys[pygame.K_w]:
            rect_height = max(1, rect_height - 1)
        if keys[pygame.K_x]:
            rect_height += 1
        if keys[pygame.K_c]:
            rect_width = max(1, rect_width - 1)
        if keys[pygame.K_v]:
            rect_width += 1
        if keys[pygame.K_q]:
            rect_pos[0] -= 1
        if keys[pygame.K_d]:
            rect_pos[0] += 1
        if keys[pygame.K_s]:
            rect_pos[1] += 1
        if keys[pygame.K_z]:
            rect_pos[1] -= 1
        if keys[pygame.K_SPACE]:
            # compute the prediction, we get the same array but with different estimated w,h in cm (two last columns)
            # prediction = np.zeros((YOLO_data.shape[0], 7))
            # for i, line in enumerate(YOLO_data):
            #     class_id, x_c, y_c, w, h, true_w, true_h = line
            #     prediction[i, 0] = class_id
            #     prediction[i, 1] = x_c
            #     prediction[i, 2] = y_c

            #     if class_id != 0:
            #         print(f"Skipping class {class_id} at line {i}")
            #         continue

            #     # Convert to pixel coordinates
            #     rect_x_estimation = int((x_c-w/2) * camera.resolution_px[0])
            #     rect_y_estimation = int((y_c-h/2) * camera.resolution_px[1])
            #     rect_width_estimation = int(w * camera.resolution_px[0])
            #     rect_height_estimation = int(h * camera.resolution_px[1])

            #     # Estimate physical size in cm
            #     largest_x, largest_y = get_largest_diameters(camera, rect_x_estimation, rect_y_estimation, rect_width_estimation, rect_height_estimation)
            #     width_cm = largest_x * 100
            #     height_cm = largest_y * 100

            #     prediction[i, 3] = width_cm
            #     prediction[i, 4] = height_cm
            #     prediction[i, 5] = true_w
            #     prediction[i, 6] = true_h

            #     print(f'line {i}: predicted w={width_cm:.1f} cm, h={height_cm:.1f} cm, actual w={true_w:.1f} cm, h={true_h:.1f} cm')
            
            # Above: old wrong version
            
            prediction = []
            for i, line in enumerate(YOLO_data):
                class_id, x_c, y_c, w, h, true_w, true_h = line
                if class_id != 0:
                    print(f"Skipping class {class_id} at line {i}")
                    continue

                rect_x_estimation = int((x_c - w / 2) * camera.resolution_px[0])
                rect_y_estimation = int((y_c - h / 2) * camera.resolution_px[1])
                rect_width_estimation = int(w * camera.resolution_px[0])
                rect_height_estimation = int(h * camera.resolution_px[1])

                largest_x, largest_y = get_largest_diameters(
                    camera, rect_x_estimation, rect_y_estimation,
                    rect_width_estimation, rect_height_estimation
                )
                width_cm = largest_x * 100
                height_cm = largest_y * 100

                prediction.append([
                    class_id, x_c, y_c,
                    width_cm, height_cm,
                    true_w, true_h
                ])


            # Now compute error stats
            df = pd.DataFrame(prediction, columns=[
                "class", "x_c", "y_c", "Largeur estimée (cm)", "Hauteur estimée (cm)",
                "Largeur réelle (cm)", "Hauteur réelle (cm)"
            ])
            df["Erreur largeur (cm)"] = df["Largeur estimée (cm)"] - df["Largeur réelle (cm)"]
            df["Erreur hauteur (cm)"] = df["Hauteur estimée (cm)"] - df["Hauteur réelle (cm)"]

            # print(df)

            std_hauteur = df["Erreur hauteur (cm)"].std()
            std_largeur = df["Erreur largeur (cm)"].std()
            mae_hauteur = df["Erreur hauteur (cm)"].abs().mean()
            mae_largeur = df["Erreur largeur (cm)"].abs().mean()

            print(f"\nÉcart-type des erreurs de hauteur : {std_hauteur:.2f} cm")
            print(f"Écart-type des erreurs de largeur : {std_largeur:.2f} cm")
            print(f"MAE hauteur : {mae_hauteur:.2f} cm")
            print(f"MAE largeur : {mae_largeur:.2f} cm")

            

            std_hauteur = df["Erreur hauteur (cm)"].std()
            std_largeur = df["Erreur largeur (cm)"].std()
            mae_hauteur = df["Erreur hauteur (cm)"].abs().mean()
            mae_largeur = df["Erreur largeur (cm)"].abs().mean()

            print(f"\nÉcart-type des erreurs de hauteur : {std_hauteur:.2f} cm")
            print(f"Écart-type des erreurs de largeur : {std_largeur:.2f} cm")
            print(f"MAE hauteur : {mae_hauteur:.2f} cm")
            print(f"MAE largeur : {mae_largeur:.2f} cm")


        # Mouse movement
        dx, dy = pygame.mouse.get_rel()
        camera.yaw_deg += dx * MOUSE_SENSITIVITY
        camera.pitch_deg -= dy * MOUSE_SENSITIVITY
        camera.pitch_deg = np.clip(camera.pitch_deg, -89.9, 89.9)

        # rays = get_camera_rays(camera.FOVx_rad, camera.FOVy_rad, camera.resolution_px[0], camera.resolution_px[1])

        # # Rotate camera rays
        # rotated_dirs = rotate_rays(rays, camera.yaw_rad, camera.pitch_rad)

        ray_positions, ray_dirs = camera.get_camera_rays()

        # Compute ground intersection distances
        distances = compute_distances(ray_positions, ray_dirs)

        box_vertices_2D = get_box_vertices_2D(rect_pos[0], rect_pos[1], rect_width, rect_height)
        projected_box_vertices = get_projected_box_vertices(camera, rect_pos[0], rect_pos[1], rect_width, rect_height)

        largest_x, largest_y = get_largest_diameters(camera, rect_pos[0], rect_pos[1], rect_width, rect_height)

        print(f'Estimated size: {largest_x:.3f} m x {largest_y:.3f} m')

        # # Tinkering: print_values on each time step
        # planes = get_box_planes(camera, rect_pos[0], rect_pos[1], rect_width, rect_height)
        # print_values(box_vertices_2D, projected_box_vertices, planes)

        # Convert to image
        color_img = normalize_to_color(distances, MAX_DIST)

        # Display
        pygame.surfarray.blit_array(screen, color_img.swapaxes(0, 1))
        pygame.draw.rect(screen, (255, 0, 0), (rect_pos[0], rect_pos[1], rect_width, rect_height), 1)
        pygame.display.flip()
        

    pygame.quit()

if __name__ == "__main__":
    main()
