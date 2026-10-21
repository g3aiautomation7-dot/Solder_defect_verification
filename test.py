
import cv2
import json
import tkinter as tk
from pathlib import Path

# -------- CONFIGURATION --------
REFERENCE_IMAGE_PATH = r"C:\Users\SM 470\Downloads\PCB_Without_label.jpeg"
TEST_IMAGE_PATH = r"C:\Users\SM 470\Downloads\Gemini_Generated_Image_pl0c5bpl0c5bpl0c.png"
ROI_JSON_PATH = "rois.json"
OUTPUT_DIR = "roi_test_results"
# --------------------------------

# Load both images
reference = cv2.imread(REFERENCE_IMAGE_PATH)
test_image = cv2.imread(TEST_IMAGE_PATH)

if reference is None:
    raise FileNotFoundError(
        f"Cannot load reference image: {REFERENCE_IMAGE_PATH}"
    )

if test_image is None:
    raise FileNotFoundError(
        f"Cannot load test image: {TEST_IMAGE_PATH}"
    )

ref_h, ref_w = reference.shape[:2]
test_h, test_w = test_image.shape[:2]

print(f"Reference dimensions: {ref_w} x {ref_h}")
print(f"Test dimensions:      {test_w} x {test_h}")

# Check whether both images have the same framing/aspect ratio
ref_ratio = ref_w / ref_h
test_ratio = test_w / test_h

if abs(ref_ratio - test_ratio) > 0.01:
    print(
        "\nWARNING: The image aspect ratios differ significantly."
        "\nCoordinate scaling may not align the PCB correctly."
        "\nCheck whether the test image was cropped or rotated."
    )

# Load saved ROIs
with open(ROI_JSON_PATH, "r", encoding="utf-8") as f:
    rois = json.load(f)

Path(OUTPUT_DIR).mkdir(parents=True, exist_ok=True)

# Scale coordinates from reference-image space to test-image space
scale_x = test_w / ref_w
scale_y = test_h / ref_h

annotated = test_image.copy()
valid_rois = 0

for name, roi in rois.items():
    # Original coordinates saved in rois.json
    x = roi["x"]
    y = roi["y"]
    w = roi["width"]
    h = roi["height"]

    # Convert coordinates to the test image dimensions
    x1 = round(x * scale_x)
    y1 = round(y * scale_y)
    x2 = round((x + w) * scale_x)
    y2 = round((y + h) * scale_y)

    # Validate bounds
    if (
        x1 < 0 or y1 < 0
        or x2 > test_w or y2 > test_h
        or x2 <= x1 or y2 <= y1
    ):
        print(f"WARNING: ROI '{name}' is outside the test image.")
        continue

    # Extract crop from full-resolution test image
    crop = test_image[y1:y2, x1:x2]

    crop_path = Path(OUTPUT_DIR) / f"{name}.png"
    cv2.imwrite(str(crop_path), crop)

    # Draw ROI on test image
    cv2.rectangle(
        annotated,
        (x1, y1),
        (x2, y2),
        (0, 255, 0),
        2
    )

    cv2.putText(
        annotated,
        name,
        (x1, max(20, y1 - 8)),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        (0, 255, 0),
        2
    )

    print(
        f"ROI '{name}': "
        f"x={x1}, y={y1}, width={x2-x1}, height={y2-y1}"
    )
    print(f"Saved crop: {crop_path}")

    valid_rois += 1

# Save full-resolution annotated image
annotated_path = Path(OUTPUT_DIR) / "annotated_test.png"
cv2.imwrite(str(annotated_path), annotated)

# Resize ONLY the displayed image to fit the screen
root = tk.Tk()
root.withdraw()
screen_w = root.winfo_screenwidth()
screen_h = root.winfo_screenheight()
root.destroy()

display_scale = min(
    screen_w * 0.85 / test_w,
    screen_h * 0.75 / test_h,
    1.0
)

display_w = max(1, int(test_w * display_scale))
display_h = max(1, int(test_h * display_scale))

display_image = cv2.resize(
    annotated,
    (display_w, display_h),
    interpolation=cv2.INTER_AREA
)

cv2.namedWindow(
    "Test Image - ROI Verification",
    cv2.WINDOW_NORMAL
)
cv2.resizeWindow(
    "Test Image - ROI Verification",
    display_w,
    display_h
)
cv2.imshow("Test Image - ROI Verification", display_image)

print(f"\nValid ROIs: {valid_rois}/{len(rois)}")
print(f"Annotated image: {annotated_path}")
print(f"ROI crops folder: {OUTPUT_DIR}")
print("\nPress any key on the image window to exit.")

cv2.waitKey(0)
cv2.destroyAllWindows()
