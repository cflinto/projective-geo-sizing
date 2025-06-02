import argparse
from core_geometry.camera_model import Camera
from core_geometry.intersection import get_largest_diameters

def main():
    parser = argparse.ArgumentParser(description="Estimate physical size of an object from a 2D bounding box.")
    
    # Camera specs
    parser.add_argument("--image-width", type=int, required=True)
    parser.add_argument("--image-height", type=int, required=True)
    parser.add_argument("--focal-length-mm", type=float, default=4.6)
    parser.add_argument("--sensor-width-mm", type=float, default=5.6)
    parser.add_argument("--sensor-height-mm", type=float, default=3.2)
    parser.add_argument("--camera-height", type=float, default=2.12)
    parser.add_argument("--yaw", type=float, default=0.0)
    parser.add_argument("--pitch", type=float, default=-25.5)

    # Object bbox
    parser.add_argument("--bbox-x", type=float, required=True, help="Top-left x-coordinate of bounding box")
    parser.add_argument("--bbox-y", type=float, required=True, help="Top-left y-coordinate of bounding box")
    parser.add_argument("--bbox-width", type=float, required=True)
    parser.add_argument("--bbox-height", type=float, required=True)

    args = parser.parse_args()

    # Build camera
    camera = Camera((args.image_width, args.image_height), position=[0.0, args.camera_height, 0.0])
    camera.set_focal_length_and_sensor(
        args.focal_length_mm / 1000,  # to meters
        (args.sensor_width_mm / 1000, args.sensor_height_mm / 1000)
    )
    camera.yaw_deg = args.yaw
    camera.pitch_deg = args.pitch

    # Estimate size
    size_w_m, size_h_m = get_largest_diameters(
        camera,
        args.bbox_x, args.bbox_y,
        args.bbox_width, args.bbox_height
    )

    # Output
    print("\nEstimated physical size of object:")
    print(f"Width  = {size_w_m:.3f} m")
    print(f"Height = {size_h_m:.3f} m\n")

    print("Assumptions:")
    print(f"- Camera position: {camera.position}")
    print(f"- Yaw: {camera.yaw_deg:.2f} deg, Pitch: {camera.pitch_deg:.2f} deg")
    print(f"- Resolution: {camera.resolution_px[0]} x {camera.resolution_px[1]}")
    print(f"- Focal length: {args.focal_length_mm} mm")
    print(f"- Sensor size: {args.sensor_width_mm} mm x {args.sensor_height_mm} mm")
    print(f"- Box coordinates: ({args.bbox_x}, {args.bbox_y}), Width: {args.bbox_width}, Height: {args.bbox_height}")
    print(f"- Box spanning from ({args.bbox_x}, {args.bbox_y}) to ({args.bbox_x + args.bbox_width}, {args.bbox_y + args.bbox_height})")

if __name__ == "__main__":
    main()
