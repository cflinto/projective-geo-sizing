# Geometric Size Estimation from Camera View

This project demonstrates a method to **estimate real-world object dimensions** from a first-person
camera perspective using ray-plane intersections and camera modeling. It features:

- Utility functions for estimating real-world dimensions from screen-space coordinates
- A visual proof of concept for intuitive understanding
- Symbolic and numerical tests for correctness

---

## Examples

### `fps_demo/viewer.py`

Run with:

```bash
python -m fps_demo.viewer
```

**Controls:**

- `QZSD` — Move the box (left / up / down / right)
- `WXCV` — Change the box size
- `RF` — Change the camera height
- `TGYH` — Change the camera field of view  
  (`T` / `G` for horizontal FOV, `Y` / `H` for vertical FOV)
- Mouse — Control camera yaw and pitch

---

### `cli/estimate.py` (TODO)

Run with:

```bash
python -m cli.estimate
```

Estimates the size of an object given user input (CSV or command-line arguments).

---

## Tests

- `test_fps.py`: Manual visual test to verify whether the results make intuitive sense.
- `test_sympy.py` (TODO): Verify that our specific projection method is symbolically equivalent
  to the general one under the same constraints.
- `test_np_sympy.py` (TODO): Check that the NumPy and SymPy implementations give equivalent results
  on a defined set of test cases.


test ideas (TODO):
- Verify that changing the camera yaw does not affect the estimated size.
- quantify the error if we add lens distortion

---

## Current Limitations

- Assumes a flat ground plane at `y = 0`.
- Uses a simplified pinhole camera model (no lens distortion).
- Object size is estimated using the largest ellipse inscribed in the intersection planes defined
  by the bounding box, centered at the ground intersection of the box's center ray,
  and with the axes aligned with the camera's horizontal plane.
  The accuracy of this method depends on the real-world context.
- Camera roll is not yet supported, but could be implemented with minimal changes.
