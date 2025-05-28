# import pygame
# import numpy as np
# import pandas as pd

# # Données YOLO + vérités terrain
# YOLO_data = np.array([
#     [0, 0.246615, 0.406481, 0.033854, 0.014815, 28, 8],
#     [10, 0.805208, 0.323611, 0.271875, 0.093519, 230, 47],
#     [0, 0.633594, 0.173148, 0.025521, 0.012963, 28, 8],
#     [10, 0.316146, 0.532870, 0.381250, 0.143519, 230, 47],
#     [0, 0.557813, 0.467593, 0.040625, 0.020370, 28, 8],
#     [0, 0.736719, 0.236574, 0.025521, 0.017593, 28, 8],
#     [0, 0.648177, 0.411111, 0.036979, 0.020370, 28, 8],
#     [0, 0.659375, 0.376852, 0.034375, 0.016667, 28, 8],
#     [0, 0.915365, 0.392593, 0.040104, 0.024074, 32.5, 10],
#     [0, 0.738021, 0.188426, 0.026042, 0.015741, 32.5, 10],
#     [0, 0.631771, 0.121759, 0.023958, 0.013889, 33.5, 8.5],
#     [0, 0.583594, 0.223148, 0.020313, 0.012963, 20.5, 6],
#     [0, 0.079687, 0.250926, 0.020833, 0.011111, 21, 5.5],
#     [0, 0.383594, 0.647222, 0.040104, 0.022222, 22.5, 6],
#     [10, 0.477865, 0.054630, 0.143229, 0.050000, 230, 47],
#     [10, 0.785677, 0.093981, 0.157812, 0.056481, 230, 47],
#     [10, 0.888542, 0.072685, 0.139583, 0.049074, 230, 47],
#     [0, 0.781771, 0.035185, 0.015625, 0.009259, 33.5, 8.5],
#     [0, 0.493229, 0.021759, 0.015625, 0.010185, 30.5, 8.5],
#     [0, 0.456510, 0.027315, 0.018229, 0.010185, 30.5, 8.5],
#     [10, 0.310417, 0.634722, 0.426042, 0.163889, 230, 47],
#     [0, 0.577865, 0.464352, 0.040104, 0.023148, 28, 8], # Added by Clément
# ])



# # Window and camera settings
# WIDTH, HEIGHT = 192*4, 108*4
# # FOV = 60  # degrees
# CAMERA_HEIGHT = 2.12
# MOUSE_SENSITIVITY = 0.05
# MAX_DIST = 50.0  # max visible distance in meters

# def screen_to_normalized(x, y, width, height):
#     """Convert screen pixel coords to normalized screen space [-1, 1]."""
#     nx = (x / width) * 2 - 1
#     ny = 1 - (y / height) * 2  # invert Y
#     return nx, ny

# def compute_ray_direction(norm_x, norm_y, fov_x_rad, fov_y_rad):
#     x = norm_x * np.tan(fov_x_rad / 2)
#     y = norm_y * np.tan(fov_y_rad / 2)
#     z = -1.0
#     ray = np.array([x, y, z])
#     return ray / np.linalg.norm(ray)


# def rotate_single_ray(ray, yaw, pitch):
#     """Apply yaw then pitch to a direction vector."""
#     yaw_rad = np.radians(yaw)
#     pitch_rad = np.radians(pitch)

#     # Yaw rotation around Y
#     cos_y, sin_y = np.cos(yaw_rad), np.sin(yaw_rad)
#     R_yaw = np.array([
#         [cos_y, 0, sin_y],
#         [0, 1, 0],
#         [-sin_y, 0, cos_y]
#     ])

#     # Pitch rotation around X
#     cos_p, sin_p = np.cos(pitch_rad), np.sin(pitch_rad)
#     R_pitch = np.array([
#         [1, 0, 0],
#         [0, cos_p, -sin_p],
#         [0, sin_p, cos_p]
#     ])

#     R = R_yaw @ R_pitch
#     return R @ ray

# def ray_plane_intersection_y0(origin, direction):
#     """Intersect ray from origin with horizontal ground plane y=0."""
#     dy = direction[1]
#     if dy >= 0:
#         return None  # Looking up or parallel
#     t = -origin[1] / dy
#     if t < 0:
#         return None
#     return origin + t * direction

# def compute_plane_from_rays(ray1, ray2, camera_pos):
#     """Compute a plane passing through camera and two ray directions."""
#     # Create two vectors from camera into space
#     v1 = ray1 / np.linalg.norm(ray1)
#     v2 = ray2 / np.linalg.norm(ray2)
#     normal = np.cross(v1, v2)
#     norm_len = np.linalg.norm(normal)
#     if norm_len == 0:
#         return None
#     normal = normal / norm_len
#     # Use camera_pos as point on plane
#     d = -np.dot(normal, camera_pos)
#     return {'normal': normal, 'offset': d}


# def get_camera_rays(fov_x_rad, fov_y_rad, width, height):
#     screen_x, screen_y = np.meshgrid(
#         np.linspace(-1, 1, width),
#         np.linspace(-1, 1, height)
#     )
#     x = screen_x * np.tan(fov_x_rad / 2)
#     y = -screen_y * np.tan(fov_y_rad / 2)
#     z = -np.ones_like(x)
#     dirs = np.stack((x, y, z), axis=-1)
#     norms = np.linalg.norm(dirs, axis=2, keepdims=True)
#     return dirs / norms


# def rotate_rays(dirs, yaw, pitch):
#     """Apply yaw (Y) then pitch (X) rotation to camera rays."""
#     # Convert to radians
#     yaw_rad = np.radians(yaw)
#     pitch_rad = np.radians(pitch)

#     # Yaw rotation (around Y axis)
#     cos_y, sin_y = np.cos(yaw_rad), np.sin(yaw_rad)
#     R_yaw = np.array([
#         [cos_y, 0, sin_y],
#         [0, 1, 0],
#         [-sin_y, 0, cos_y]
#     ])

#     # Pitch rotation (around X axis)
#     cos_p, sin_p = np.cos(pitch_rad), np.sin(pitch_rad)
#     R_pitch = np.array([
#         [1, 0, 0],
#         [0, cos_p, -sin_p],
#         [0, sin_p, cos_p]
#     ])

#     R = R_yaw @ R_pitch  # Combined rotation

#     h, w, _ = dirs.shape
#     dirs_flat = dirs.reshape(-1, 3).T
#     rotated = R @ dirs_flat
#     return rotated.T.reshape(h, w, 3)

# def get_largest_diameters(rect_x, rect_y, rect_width, rect_height):

#     compute_global_positions(rect_x, rect_y, rect_width, rect_height)

#     # Compute planes from rays (no need to intersect ground anymore)
#     corners_2D = [
#         rect_top_left_2D,
#         rect_top_right_2D,
#         rect_bottom_right_2D,
#         rect_bottom_left_2D
#     ]

#     # Compute rays for corners
#     corner_rays = []
#     for sx, sy in corners_2D:
#         nx, ny = screen_to_normalized(sx, sy, WIDTH, HEIGHT)
#         ray = compute_ray_direction(nx, ny, FOV_x, FOV_y)
#         world_ray = rotate_single_ray(ray, yaw, pitch)
#         corner_rays.append(world_ray)

#     # Plane edges: each from two rays (one per rectangle edge)
#     planes = []
#     plane_labels = ['top', 'right', 'bottom', 'left']
#     ray_pairs = [
#         (corner_rays[0], corner_rays[1]),
#         (corner_rays[1], corner_rays[2]),
#         (corner_rays[2], corner_rays[3]),
#         (corner_rays[3], corner_rays[0])
#     ]

#     for (ray1, ray2), label in zip(ray_pairs, plane_labels):
#         plane = compute_plane_from_rays(ray1, ray2, np.array(camera_pos))
#         if plane is not None:
#             planes.append((label, plane))

#     # Compute largest fitting sphere diameters
#     plane_distances = {}

#     for label, plane in planes:
#         if rect_center_3D is not None and not np.isnan(rect_center_3D).any():
#             dist = np.dot(plane['normal'], rect_center_3D) + plane['offset']
#             plane_distances[label] = max(0.0, dist)  # clamp to 0 if negative (outside)
#         else:
#             plane_distances[label] = 0.0  # fallback if no center

#     # Extract diameters
#     largest_x = 2 * min(plane_distances.get('left', 0.0), plane_distances.get('right', 0.0))
#     largest_y = 2 * min(plane_distances.get('top', 0.0), plane_distances.get('bottom', 0.0))

#     print(f'left: {plane_distances.get("left", 0.0):.2f}')
#     print(f'right: {plane_distances.get("right", 0.0):.2f}')
#     print(f'top: {plane_distances.get("top", 0.0):.2f}')
#     print(f'bottom: {plane_distances.get("bottom", 0.0):.2f}')

#     return largest_x, largest_y, planes

# def compute_global_positions(rect_x, rect_y, rect_width, rect_height):

#     global rect_top_left_2D
#     global rect_top_right_2D
#     global rect_bottom_left_2D
#     global rect_bottom_right_2D
#     global rect_center_2D
#     global rect_top_left_3D
#     global rect_top_right_3D
#     global rect_bottom_left_3D
#     global rect_bottom_right_3D
#     global rect_center_3D

#     rect_top_left_2D = (rect_x - rect_width // 2, rect_y - rect_height // 2)
#     rect_top_right_2D = (rect_x + rect_width // 2, rect_y - rect_height // 2)
#     rect_bottom_left_2D = (rect_x - rect_width // 2, rect_y + rect_height // 2)
#     rect_bottom_right_2D = (rect_x + rect_width // 2, rect_y + rect_height // 2)
#     rect_center_2D = (rect_x, rect_y)

#     screen_points = [
#         rect_top_left_2D,
#         rect_top_right_2D,
#         rect_bottom_left_2D,
#         rect_bottom_right_2D,
#         rect_center_2D
#     ]
#     projected_ground_points = []
#     for sx, sy in screen_points:
#         nx, ny = screen_to_normalized(sx, sy, WIDTH, HEIGHT)
#         ray_dir = compute_ray_direction(nx, ny, FOV_x, FOV_y)
#         world_dir = rotate_single_ray(ray_dir, yaw, pitch)
#         hit = ray_plane_intersection_y0(np.array(camera_pos), world_dir)
#         if hit is not None:
#             projected_ground_points.append(hit)
#         else:
#             projected_ground_points.append(np.array([np.nan, np.nan, np.nan]))
    
#     rect_top_left_3D = projected_ground_points[0]
#     rect_top_right_3D = projected_ground_points[1]
#     rect_bottom_left_3D = projected_ground_points[2]
#     rect_bottom_right_3D = projected_ground_points[3]
#     rect_center_3D = projected_ground_points[4]

# def compute_distances(dirs, camera_pos):
#     """Compute distance from camera to ground along each ray."""
#     origin = np.array(camera_pos)
#     dir_y = dirs[:, :, 1]
#     dy = dir_y.copy()
#     dy[dy >= 0] = np.nan  # Ignore upward or horizontal rays

#     t = -origin[1] / dy  # intersection time
#     t[t < 0] = np.nan

#     rays = dirs * t[..., np.newaxis]
#     distances = np.linalg.norm(rays, axis=2)
#     distances[np.isnan(t)] = 0
#     return distances

# def normalize_to_color(distances, max_distance):
#     """Convert distances to grayscale 0–255."""
#     norm = np.clip(distances / max_distance, 0, 1)
#     img = (1 - norm) * 255  # closer = brighter
#     return np.stack([img]*3, axis=-1).astype(np.uint8)

# def print_values():
#     rect_top_left_2D_relative = (rect_top_left_2D[0]/WIDTH, rect_top_left_2D[1]/HEIGHT)
#     rect_top_right_2D_relative = (rect_top_right_2D[0]/WIDTH, rect_top_left_2D[1]/HEIGHT)
#     rect_bottom_left_relative = (rect_bottom_left_2D[0]/WIDTH, rect_bottom_left_2D[1]/HEIGHT)
#     rect_bottom_right_2D_relative = (rect_bottom_right_2D[0]/WIDTH, rect_bottom_left_2D[1]/HEIGHT)
#     rect_center_2D_relative = (rect_center_2D[0]/WIDTH, rect_center_2D[1]/HEIGHT)

#     print(f'camera_pos={camera_pos}')
#     print(f'yaw={yaw:.2f}, pitch={pitch:.2f}')
#     print(f'FOV_x={np.degrees(FOV_x):.2f}, FOV_y={np.degrees(FOV_y):.2f}')

#     print(f'rect_top_left_2D={rect_top_left_2D} (relative={rect_top_left_2D_relative})')
#     print(f'rect_top_right_2D={rect_top_right_2D} (relative={rect_top_left_2D_relative})')
#     print(f'rect_bottom_left_2D={rect_bottom_left_2D} (relative={rect_top_left_2D_relative})')
#     print(f'rect_bottom_right_2D={rect_bottom_right_2D} (relative={rect_top_left_2D_relative})')
#     print(f'rect_center_2D={rect_center_2D} (relative={rect_center_2D_relative})')

#     print(f'rect_top_left_3D={rect_top_left_3D}')
#     print(f'rect_top_right_3D={rect_top_right_3D}')
#     print(f'rect_bottom_left_3D={rect_bottom_left_3D}')
#     print(f'rect_bottom_right_3D={rect_bottom_right_3D}')
#     print(f'rect_center_3D={rect_center_3D}')

#     print(f'planes={planes}')

#     print(f"largest_x = {largest_x:.3f}, largest_y = {largest_y:.3f}")

#     # Compute width and height in relative screen coords
#     box_w_rel = (rect_top_right_2D[0] - rect_top_left_2D[0]) / WIDTH
#     box_h_rel = (rect_bottom_left_2D[1] - rect_top_left_2D[1]) / HEIGHT

#     # Final YOLO-like line (class_id hardcoded to 0)
#     print(f'[0, {rect_center_2D_relative[0]:.6f}, {rect_center_2D_relative[1]:.6f}, {box_w_rel:.6f}, {box_h_rel:.6f}, {largest_x*100:.1f}, {largest_y*100:.1f}]')

# def main():
#     global WIDTH, HEIGHT
#     global FOV_x, FOV_y

#     # FOV = 39.4 # Approx vertical FOV we have for focal point of 4.6mm


#     f_mm = 4.6
#     sensor_w_mm = 5.6
#     sensor_h_mm = 3.2
#     FOV_x = 2 * np.arctan(sensor_w_mm / (2 * f_mm))
#     FOV_y = 2 * np.arctan(sensor_h_mm / (2 * f_mm))


#     global rect_top_left_2D
#     global rect_top_right_2D
#     global rect_bottom_left_2D
#     global rect_bottom_right_2D
#     global rect_center_2D

#     global rect_top_left_3D
#     global rect_top_right_3D
#     global rect_bottom_left_3D
#     global rect_bottom_right_3D
#     global rect_center_3D

#     global planes

#     global largest_x
#     global largest_y

#     pygame.init()
#     screen = pygame.display.set_mode((WIDTH, HEIGHT))
#     pygame.display.set_caption("Ground Distance Camera View")
#     pygame.event.set_grab(True)
#     pygame.mouse.set_visible(False)
#     clock = pygame.time.Clock()

#     global yaw
#     global pitch
#     global camera_pos
#     global rect_width
#     global rect_height
#     global rect_pos

#     yaw, pitch = 0.0, -25.5
#     camera_pos = [0.0, CAMERA_HEIGHT, 0.0]
#     rect_width = 100
#     rect_height = 80
#     rect_pos = [0,0]

#     np.set_printoptions(precision=2, suppress=True)


#     running = True
#     while running:
#         dt = clock.tick(60)

#         for event in pygame.event.get():
#             if event.type == pygame.QUIT:
#                 running = False
        
#             if event.type == pygame.KEYDOWN:
#                 if event.key == pygame.K_ESCAPE:
#                     running = False

#         # Continuous key press handling
#         keys = pygame.key.get_pressed()

#         if keys[pygame.K_r]:
#             camera_pos[1] += 0.05
#             print_values()
#         if keys[pygame.K_f]:
#             camera_pos[1] = max(0.1, camera_pos[1] - 0.05)
#             print_values()
#         if keys[pygame.K_t]:
#             FOV_x = min(np.pi, FOV_x + 0.01)
#             print_values()
#         if keys[pygame.K_g]:
#             FOV_x = max(0.1, FOV_x - 0.01)
#             print_values()
#         if keys[pygame.K_y]:
#             FOV_y = min(np.pi, FOV_y + 0.01)
#             print_values()
#         if keys[pygame.K_h]:
#             FOV_y = max(0.1, FOV_y - 0.01)
#             print_values()
#         if keys[pygame.K_w]:
#             rect_height = max(1, rect_height - 1)
#             print_values()
#         if keys[pygame.K_x]:
#             rect_height += 1
#             print_values()
#         if keys[pygame.K_c]:
#             rect_width = max(1, rect_width - 1)
#             print_values()
#         if keys[pygame.K_v]:
#             rect_width += 1
#             print_values()
#         if keys[pygame.K_q]:
#             rect_pos[0] -= 1
#             print_values()
#         if keys[pygame.K_d]:
#             rect_pos[0] += 1
#             print_values()
#         if keys[pygame.K_s]:
#             rect_pos[1] += 1
#             print_values()
#         if keys[pygame.K_z]:
#             rect_pos[1] -= 1
#             print_values()
#         if keys[pygame.K_SPACE]:
#             # compute the prediction, we get the same array but with different estimated w,h in cm (two last columns)
#             prediction = np.zeros((YOLO_data.shape[0], 7))
#             for i, line in enumerate(YOLO_data):
#                 class_id, x_c, y_c, w, h, true_w, true_h = line
#                 prediction[i, 0] = class_id
#                 prediction[i, 1] = x_c
#                 prediction[i, 2] = y_c

#                 # Convert to pixel coordinates
#                 rect_x = int(x_c * WIDTH)
#                 rect_y = int(y_c * HEIGHT)
#                 rect_width = int(w * WIDTH)
#                 rect_height = int(h * HEIGHT)

#                 # Estimate physical size in cm
#                 largest_x, largest_y, _ = get_largest_diameters(rect_x, rect_y, rect_width, rect_height)
#                 width_cm = largest_x * 100
#                 height_cm = largest_y * 100

#                 prediction[i, 3] = width_cm
#                 prediction[i, 4] = height_cm
#                 prediction[i, 5] = true_w
#                 prediction[i, 6] = true_h

#                 print(f'line {i}: predicted w={width_cm:.1f} cm, h={height_cm:.1f} cm, actual w={true_w:.1f} cm, h={true_h:.1f} cm')

#             # Now compute error stats
#             df = pd.DataFrame(prediction, columns=[
#                 "class", "x_c", "y_c", "Largeur estimée (cm)", "Hauteur estimée (cm)",
#                 "Largeur réelle (cm)", "Hauteur réelle (cm)"
#             ])
#             df["Erreur largeur (cm)"] = df["Largeur estimée (cm)"] - df["Largeur réelle (cm)"]
#             df["Erreur hauteur (cm)"] = df["Hauteur estimée (cm)"] - df["Hauteur réelle (cm)"]

#             # print(df)

#             std_hauteur = df["Erreur hauteur (cm)"].std()
#             std_largeur = df["Erreur largeur (cm)"].std()
#             mae_hauteur = df["Erreur hauteur (cm)"].abs().mean()
#             mae_largeur = df["Erreur largeur (cm)"].abs().mean()

#             print(f"\nÉcart-type des erreurs de hauteur : {std_hauteur:.2f} cm")
#             print(f"Écart-type des erreurs de largeur : {std_largeur:.2f} cm")
#             print(f"MAE hauteur : {mae_hauteur:.2f} cm")
#             print(f"MAE largeur : {mae_largeur:.2f} cm")

            

#             std_hauteur = df["Erreur hauteur (cm)"].std()
#             std_largeur = df["Erreur largeur (cm)"].std()
#             mae_hauteur = df["Erreur hauteur (cm)"].abs().mean()
#             mae_largeur = df["Erreur largeur (cm)"].abs().mean()

#             print(f"\nÉcart-type des erreurs de hauteur : {std_hauteur:.2f} cm")
#             print(f"Écart-type des erreurs de largeur : {std_largeur:.2f} cm")
#             print(f"MAE hauteur : {mae_hauteur:.2f} cm")
#             print(f"MAE largeur : {mae_largeur:.2f} cm")


#         # Mouse movement
#         dx, dy = pygame.mouse.get_rel()
#         yaw += dx * MOUSE_SENSITIVITY
#         pitch -= dy * MOUSE_SENSITIVITY
#         pitch = np.clip(pitch, -89.9, 89.9)

#         rays = get_camera_rays(FOV_x, FOV_y, WIDTH, HEIGHT)

#         # Rotate camera rays
#         rotated_dirs = rotate_rays(rays, yaw, pitch)

#         # Compute ground intersection distances
#         distances = compute_distances(rotated_dirs, camera_pos)

#         # compute rectangle corners in 3D space
#         rect_x = (WIDTH // 2) + rect_pos[0]
#         rect_y = (HEIGHT // 2) + rect_pos[1]

#         compute_global_positions(rect_x, rect_y, rect_width, rect_height)

#         largest_x, largest_y, planes = get_largest_diameters(rect_x, rect_y, rect_width, rect_height)

#         # Convert to image
#         color_img = normalize_to_color(distances, MAX_DIST)

#         # Display
#         pygame.surfarray.blit_array(screen, color_img.swapaxes(0, 1))
#         # Draw rectangle in the center of the screen
#         rect_x = (WIDTH - rect_width) // 2 + rect_pos[0]
#         rect_y = (HEIGHT - rect_height) // 2 + rect_pos[1]
#         pygame.draw.rect(screen, (255, 0, 0), (rect_x, rect_y, rect_width, rect_height), 1)
#         pygame.display.flip()
        

#     pygame.quit()

# if __name__ == "__main__":
#     main()


# We must reimplement the above code, but using the new core_geometry package, with the following functions:
# - camera_model.get_camera_rays
# - camera_model.rotate_rays
# - camera_model.compute_ground_distances
# - camera_model.estimate_size_from_pixels


import pygame
import numpy as np
from core_geometry import camera_model, utils
import pandas as pd

# Données YOLO + vérités terrain
YOLO_data = np.array([
    [0, 0.246615, 0.406481, 0.033854, 0.014815, 28, 8],
    [10, 0.805208, 0.323611, 0.271875, 0.093519, 230, 47],
    [0, 0.633594, 0.173148, 0.025521, 0.012963, 28, 8],
    [10, 0.316146, 0.532870, 0.381250, 0.143519, 230, 47],
    [0, 0.557813, 0.467593, 0.040625, 0.020370, 28, 8],
    [0, 0.736719, 0.236574, 0.025521, 0.017593, 28, 8],
    [0, 0.648177, 0.411111, 0.036979, 0.020370, 28, 8],
    [0, 0.659375, 0.376852, 0.034375, 0.016667, 28, 8],
    [0, 0.915365, 0.392593, 0.040104, 0.024074, 32.5, 10],
    [0, 0.738021, 0.188426, 0.026042, 0.015741, 32.5, 10],
    [0, 0.631771, 0.121759, 0.023958, 0.013889, 33.5, 8.5],
    [0, 0.583594, 0.223148, 0.020313, 0.012963, 20.5, 6],
    [0, 0.079687, 0.250926, 0.020833, 0.011111, 21, 5.5],
    [0, 0.383594, 0.647222, 0.040104, 0.022222, 22.5, 6],
    [10, 0.477865, 0.054630, 0.143229, 0.050000, 230, 47],
    [10, 0.785677, 0.093981, 0.157812, 0.056481, 230, 47],
    [10, 0.888542, 0.072685, 0.139583, 0.049074, 230, 47],
    [0, 0.781771, 0.035185, 0.015625, 0.009259, 33.5, 8.5],
    [0, 0.493229, 0.021759, 0.015625, 0.010185, 30.5, 8.5],
    [0, 0.456510, 0.027315, 0.018229, 0.010185, 30.5, 8.5],
    [10, 0.310417, 0.634722, 0.426042, 0.163889, 230, 47],
    [0, 0.577865, 0.464352, 0.040104, 0.023148, 28, 8], # Added by Clément
])



# Window and camera settings
WIDTH, HEIGHT = 192*4, 108*4
# FOV = 60  # degrees
CAMERA_HEIGHT = 2.12
MOUSE_SENSITIVITY = 0.05
MAX_DIST = 50.0  # max visible distance in meters

def screen_to_normalized(x, y, width, height):
    """Convert screen pixel coords to normalized screen space [-1, 1]."""
    nx = (x / width) * 2 - 1
    ny = 1 - (y / height) * 2  # invert Y
    return nx, ny

def compute_ray_direction(norm_x, norm_y, fov_x_rad, fov_y_rad):
    x = norm_x * np.tan(fov_x_rad / 2)
    y = norm_y * np.tan(fov_y_rad / 2)
    z = -1.0
    ray = np.array([x, y, z])
    return ray / np.linalg.norm(ray)


def rotate_single_ray(ray, yaw, pitch):
    """Apply yaw then pitch to a direction vector."""
    yaw_rad = np.radians(yaw)
    pitch_rad = np.radians(pitch)

    # Yaw rotation around Y
    cos_y, sin_y = np.cos(yaw_rad), np.sin(yaw_rad)
    R_yaw = np.array([
        [cos_y, 0, sin_y],
        [0, 1, 0],
        [-sin_y, 0, cos_y]
    ])

    # Pitch rotation around X
    cos_p, sin_p = np.cos(pitch_rad), np.sin(pitch_rad)
    R_pitch = np.array([
        [1, 0, 0],
        [0, cos_p, -sin_p],
        [0, sin_p, cos_p]
    ])

    R = R_yaw @ R_pitch
    return R @ ray

def ray_plane_intersection_y0(origin, direction):
    """Intersect ray from origin with horizontal ground plane y=0."""
    dy = direction[1]
    if dy >= 0:
        return None  # Looking up or parallel
    t = -origin[1] / dy
    if t < 0:
        return None
    return origin + t * direction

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


def get_camera_rays(fov_x_rad, fov_y_rad, width, height):
    screen_x, screen_y = np.meshgrid(
        np.linspace(-1, 1, width),
        np.linspace(-1, 1, height)
    )
    x = screen_x * np.tan(fov_x_rad / 2)
    y = -screen_y * np.tan(fov_y_rad / 2)
    z = -np.ones_like(x)
    dirs = np.stack((x, y, z), axis=-1)
    norms = np.linalg.norm(dirs, axis=2, keepdims=True)
    return dirs / norms


def rotate_rays(dirs, yaw, pitch):
    """Apply yaw (Y) then pitch (X) rotation to camera rays."""
    # Convert to radians
    yaw_rad = np.radians(yaw)
    pitch_rad = np.radians(pitch)

    # Yaw rotation (around Y axis)
    cos_y, sin_y = np.cos(yaw_rad), np.sin(yaw_rad)
    R_yaw = np.array([
        [cos_y, 0, sin_y],
        [0, 1, 0],
        [-sin_y, 0, cos_y]
    ])

    # Pitch rotation (around X axis)
    cos_p, sin_p = np.cos(pitch_rad), np.sin(pitch_rad)
    R_pitch = np.array([
        [1, 0, 0],
        [0, cos_p, -sin_p],
        [0, sin_p, cos_p]
    ])

    R = R_yaw @ R_pitch  # Combined rotation

    h, w, _ = dirs.shape
    dirs_flat = dirs.reshape(-1, 3).T
    rotated = R @ dirs_flat
    return rotated.T.reshape(h, w, 3)

def get_largest_diameters(rect_x, rect_y, rect_width, rect_height):

    screen_points, projected_ground_points = compute_global_positions(rect_x, rect_y, rect_width, rect_height)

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
        nx, ny = screen_to_normalized(sx, sy, WIDTH, HEIGHT)
        ray = compute_ray_direction(nx, ny, FOV_x, FOV_y)
        world_ray = rotate_single_ray(ray, yaw, pitch)
        corner_rays.append(world_ray)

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
        plane = compute_plane_from_rays(ray1, ray2, np.array(camera_pos))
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

def compute_global_positions(rect_x, rect_y, rect_width, rect_height):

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
        nx, ny = screen_to_normalized(sx, sy, WIDTH, HEIGHT)
        ray_dir = compute_ray_direction(nx, ny, FOV_x, FOV_y)
        world_dir = rotate_single_ray(ray_dir, yaw, pitch)
        hit = ray_plane_intersection_y0(np.array(camera_pos), world_dir)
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

def compute_distances(dirs, camera_pos):
    """Compute distance from camera to ground along each ray."""
    origin = np.array(camera_pos)
    dir_y = dirs[:, :, 1]
    dy = dir_y.copy()
    dy[dy >= 0] = np.nan  # Ignore upward or horizontal rays

    t = -origin[1] / dy  # intersection time
    t[t < 0] = np.nan

    rays = dirs * t[..., np.newaxis]
    distances = np.linalg.norm(rays, axis=2)
    distances[np.isnan(t)] = 0
    return distances

def normalize_to_color(distances, max_distance):
    """Convert distances to grayscale 0–255."""
    norm = np.clip(distances / max_distance, 0, 1)
    img = (1 - norm) * 255  # closer = brighter
    return np.stack([img]*3, axis=-1).astype(np.uint8)

def print_values(screen_points, projected_ground_points, planes):
    rect_top_left_2D_relative = (screen_points[0][0]/WIDTH, screen_points[0][1]/HEIGHT)
    rect_top_right_2D_relative = (screen_points[1][0]/WIDTH, screen_points[1][1]/HEIGHT)
    rect_bottom_left_relative = (screen_points[2][0]/WIDTH, screen_points[2][1]/HEIGHT)
    rect_bottom_right_2D_relative = (screen_points[3][0]/WIDTH, screen_points[3][1]/HEIGHT)
    rect_center_2D_relative = (screen_points[4][0]/WIDTH, screen_points[4][1]/HEIGHT)

    print(f'camera_pos={camera_pos}')
    print(f'yaw={yaw:.2f}, pitch={pitch:.2f}')
    print(f'FOV_x={np.degrees(FOV_x):.2f}, FOV_y={np.degrees(FOV_y):.2f}')

    print(f'rect_top_left_2D={screen_points[0]} (relative={rect_top_left_2D_relative})')
    print(f'rect_top_right_2D={screen_points[1]} (relative={rect_top_right_2D_relative})')
    print(f'rect_bottom_left_2D={screen_points[2]} (relative={rect_bottom_left_relative})')
    print(f'rect_bottom_right_2D={screen_points[3]} (relative={rect_bottom_right_2D_relative})')
    print(f'rect_center_2D={screen_points[4]} (relative={rect_center_2D_relative})')

    print(f'rect_top_left_3D={projected_ground_points[0]}')
    print(f'rect_top_right_3D={projected_ground_points[1]}')
    print(f'rect_bottom_left_3D={projected_ground_points[2]}')
    print(f'rect_bottom_right_3D={projected_ground_points[3]}')
    print(f'rect_center_3D={projected_ground_points[4]}')

    print(f'planes={planes}')

    print(f"largest_x = {largest_x:.3f}, largest_y = {largest_y:.3f}")

    # Compute width and height in relative screen coords
    box_w_rel = (screen_points[1][0] - screen_points[0][0]) / WIDTH
    box_h_rel = (screen_points[2][1] - screen_points[0][1]) / HEIGHT

    # Final YOLO-like line (class_id hardcoded to 0)
    print(f'[0, {rect_center_2D_relative[0]:.6f}, {rect_center_2D_relative[1]:.6f}, {box_w_rel:.6f}, {box_h_rel:.6f}, {largest_x*100:.1f}, {largest_y*100:.1f}]')

def main():
    global WIDTH, HEIGHT
    global FOV_x, FOV_y

    # FOV = 39.4 # Approx vertical FOV we have for focal point of 4.6mm


    f_mm = 4.6
    sensor_w_mm = 5.6
    sensor_h_mm = 3.2
    FOV_x = 2 * np.arctan(sensor_w_mm / (2 * f_mm))
    FOV_y = 2 * np.arctan(sensor_h_mm / (2 * f_mm))

    global largest_x
    global largest_y

    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Ground Distance Camera View")
    pygame.event.set_grab(True)
    pygame.mouse.set_visible(False)
    clock = pygame.time.Clock()

    global yaw
    global pitch
    global camera_pos
    global rect_width
    global rect_height
    global rect_pos

    yaw, pitch = 0.0, -25.5
    camera_pos = [0.0, CAMERA_HEIGHT, 0.0]
    rect_width = 100
    rect_height = 80
    rect_pos = [0,0]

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
            camera_pos[1] += 0.05
        if keys[pygame.K_f]:
            camera_pos[1] = max(0.1, camera_pos[1] - 0.05)
        if keys[pygame.K_t]:
            FOV_x = min(np.pi, FOV_x + 0.01)
        if keys[pygame.K_g]:
            FOV_x = max(0.1, FOV_x - 0.01)
        if keys[pygame.K_y]:
            FOV_y = min(np.pi, FOV_y + 0.01)
        if keys[pygame.K_h]:
            FOV_y = max(0.1, FOV_y - 0.01)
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
            prediction = np.zeros((YOLO_data.shape[0], 7))
            for i, line in enumerate(YOLO_data):
                class_id, x_c, y_c, w, h, true_w, true_h = line
                prediction[i, 0] = class_id
                prediction[i, 1] = x_c
                prediction[i, 2] = y_c

                # Convert to pixel coordinates
                rect_x = int(x_c * WIDTH)
                rect_y = int(y_c * HEIGHT)
                rect_width = int(w * WIDTH)
                rect_height = int(h * HEIGHT)

                # Estimate physical size in cm
                largest_x, largest_y, _ = get_largest_diameters(rect_x, rect_y, rect_width, rect_height)
                width_cm = largest_x * 100
                height_cm = largest_y * 100

                prediction[i, 3] = width_cm
                prediction[i, 4] = height_cm
                prediction[i, 5] = true_w
                prediction[i, 6] = true_h

                print(f'line {i}: predicted w={width_cm:.1f} cm, h={height_cm:.1f} cm, actual w={true_w:.1f} cm, h={true_h:.1f} cm')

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
        yaw += dx * MOUSE_SENSITIVITY
        pitch -= dy * MOUSE_SENSITIVITY
        pitch = np.clip(pitch, -89.9, 89.9)

        rays = get_camera_rays(FOV_x, FOV_y, WIDTH, HEIGHT)

        # Rotate camera rays
        rotated_dirs = rotate_rays(rays, yaw, pitch)

        # Compute ground intersection distances
        distances = compute_distances(rotated_dirs, camera_pos)

        # compute rectangle corners in 3D space
        rect_x = (WIDTH // 2) + rect_pos[0]
        rect_y = (HEIGHT // 2) + rect_pos[1]

        screen_points, projected_ground_points = compute_global_positions(rect_x, rect_y, rect_width, rect_height)

        largest_x, largest_y, planes = get_largest_diameters(rect_x, rect_y, rect_width, rect_height)

        # Tinkering: print_values on each time step
        print_values(screen_points, projected_ground_points, planes)

        # Convert to image
        color_img = normalize_to_color(distances, MAX_DIST)

        # Display
        pygame.surfarray.blit_array(screen, color_img.swapaxes(0, 1))
        # Draw rectangle in the center of the screen
        rect_x = (WIDTH - rect_width) // 2 + rect_pos[0]
        rect_y = (HEIGHT - rect_height) // 2 + rect_pos[1]
        pygame.draw.rect(screen, (255, 0, 0), (rect_x, rect_y, rect_width, rect_height), 1)
        pygame.display.flip()
        

    pygame.quit()

if __name__ == "__main__":
    main()
