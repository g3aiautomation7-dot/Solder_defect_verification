# import json
# import cv2
# import numpy as np
# from pathlib import Path

# # ==================================================
# # CONFIGURATION
# # ==================================================
# BASE_DIR = Path(__file__).resolve().parent

# ROI_FILE = BASE_DIR / "rois.json"

# REFERENCE_IMAGE = Path(
#     r"C:\Users\SM 470\Downloads\PCB_Without_label.jpeg"
# )

# TEST_IMAGE = Path(
#     r"C:\Users\SM 470\Downloads\Gemini_Generated_Image_pl0c5bpl0c5bpl0c.png"
# )

# OUTPUT_DIR = BASE_DIR / "inspection_results"
# OUTPUT_IMAGE = OUTPUT_DIR / "highlighted_result.png"

# # Difference detection settings
# PIXEL_THRESHOLD = 25
# MIN_CONTOUR_AREA = 3

# # Bounding-box settings
# DILATION_KERNEL_SIZE = 5
# DILATION_ITERATIONS = 1
# MIN_BOX_WIDTH = 6
# MIN_BOX_HEIGHT = 6
# BOX_THICKNESS = 2

# # Display window size
# WINDOW_WIDTH = 800
# WINDOW_HEIGHT = 600

# # ==================================================
# # LOAD IMAGES
# # ==================================================
# reference = cv2.imread(str(REFERENCE_IMAGE))
# test = cv2.imread(str(TEST_IMAGE))

# if reference is None:
#     raise FileNotFoundError(
#         f"Reference image could not be loaded: {REFERENCE_IMAGE}"
#     )

# if test is None:
#     raise FileNotFoundError(
#         f"Test image could not be loaded: {TEST_IMAGE}"
#     )

# print(
#     f"[INFO] Reference dimensions: "
#     f"{reference.shape[1]}x{reference.shape[0]}"
# )

# print(
#     f"[INFO] Test dimensions: "
#     f"{test.shape[1]}x{test.shape[0]}"
# )

# # Resize test image to match reference dimensions
# if reference.shape[:2] != test.shape[:2]:
#     print(
#         f"[INFO] Resizing test image to "
#         f"{reference.shape[1]}x{reference.shape[0]}"
#     )

#     test = cv2.resize(
#         test,
#         (reference.shape[1], reference.shape[0]),
#         interpolation=cv2.INTER_LINEAR
#     )

# # ==================================================
# # LOAD ROIS
# # ==================================================
# if not ROI_FILE.exists():
#     raise FileNotFoundError(
#         f"ROI configuration not found: {ROI_FILE}"
#     )

# with open(ROI_FILE, "r", encoding="utf-8") as file:
#     rois = json.load(file)

# if not isinstance(rois, dict) or not rois:
#     raise ValueError(
#         "rois.json must contain a non-empty ROI dictionary."
#     )

# print(f"\n[INFO] Loaded {len(rois)} ROIs.")

# # ==================================================
# # PREPARE OUTPUT IMAGE
# # ==================================================
# highlighted = test.copy()

# image_h, image_w = test.shape[:2]

# # ==================================================
# # PROCESS EACH ROI
# # ==================================================
# for roi_name, coords in rois.items():

#     print(f"\n[PROCESSING] ROI: {roi_name}")

#     x = int(coords["x"])
#     y = int(coords["y"])
#     w = int(coords["width"])
#     h = int(coords["height"])

#     # Clip ROI to image boundaries
#     x1 = max(0, x)
#     y1 = max(0, y)
#     x2 = min(image_w, x + w)
#     y2 = min(image_h, y + h)

#     if x1 >= x2 or y1 >= y2:
#         print(
#             f"[WARNING] ROI '{roi_name}' is outside the image. Skipping."
#         )
#         continue

#     # Extract matching regions
#     ref_roi = reference[y1:y2, x1:x2]
#     test_roi = test[y1:y2, x1:x2]

#     # Convert to grayscale
#     ref_gray = cv2.cvtColor(
#         ref_roi, cv2.COLOR_BGR2GRAY
#     )

#     test_gray = cv2.cvtColor(
#         test_roi, cv2.COLOR_BGR2GRAY
#     )

#     # Reduce minor pixel noise
#     ref_blur = cv2.GaussianBlur(
#         ref_gray, (3, 3), 0
#     )

#     test_blur = cv2.GaussianBlur(
#         test_gray, (3, 3), 0
#     )

#     # Calculate absolute pixel differences
#     diff = cv2.absdiff(ref_blur, test_blur)

#     # Threshold differences
#     _, mask = cv2.threshold(
#         diff,
#         PIXEL_THRESHOLD,
#         255,
#         cv2.THRESH_BINARY
#     )

#     # Remove isolated noise
#     cleanup_kernel = np.ones(
#         (3, 3), dtype=np.uint8
#     )

#     mask = cv2.morphologyEx(
#         mask,
#         cv2.MORPH_OPEN,
#         cleanup_kernel
#     )

#     # Join nearby differences
#     mask = cv2.morphologyEx(
#         mask,
#         cv2.MORPH_CLOSE,
#         cleanup_kernel
#     )

#     # Dilate to merge nearby differences into larger regions
#     dilation_kernel = np.ones(
#         (DILATION_KERNEL_SIZE, DILATION_KERNEL_SIZE),
#         dtype=np.uint8
#     )

#     box_mask = cv2.dilate(
#         mask,
#         dilation_kernel,
#         iterations=DILATION_ITERATIONS
#     )

#     # Find connected regions after dilation
#     contours, _ = cv2.findContours(
#         box_mask,
#         cv2.RETR_EXTERNAL,
#         cv2.CHAIN_APPROX_SIMPLE
#     )

#     region_count = 0

#     for contour in contours:

#         area = cv2.contourArea(contour)

#         if area < MIN_CONTOUR_AREA:
#             continue

#         # Get a rectangular box around the detected region
#         bx, by, bw, bh = cv2.boundingRect(contour)

#         # Filter out very small boxes
#         if bw < MIN_BOX_WIDTH or bh < MIN_BOX_HEIGHT:
#             continue

#         # Convert ROI-relative coordinates to full-image coordinates
#         box_x1 = x1 + bx
#         box_y1 = y1 + by
#         box_x2 = box_x1 + bw
#         box_y2 = box_y1 + bh

#         # Draw a red bounding box
#         cv2.rectangle(
#             highlighted,
#             (box_x1, box_y1),
#             (box_x2, box_y2),
#             (0, 0, 255),
#             BOX_THICKNESS
#         )

#         region_count += 1

#     # Draw original ROI boundary in green
#     cv2.rectangle(
#         highlighted,
#         (x1, y1),
#         (x2 - 1, y2 - 1),
#         (0, 255, 0),
#         1
#     )

#     # Add ROI name above the ROI where possible
#     label_y = max(18, y1 - 6)

#     cv2.putText(
#         highlighted,
#         roi_name,
#         (x1, label_y),
#         cv2.FONT_HERSHEY_SIMPLEX,
#         0.5,
#         (0, 0, 255),
#         1,
#         cv2.LINE_AA
#     )

#     # Print statistics
#     mean_difference = float(np.mean(diff))

#     print(
#         f"ROI: {roi_name} | "
#         f"Mean difference: {mean_difference:.2f} | "
#         f"Bounding boxes: {region_count}"
#     )

# # ==================================================
# # SAVE FINAL OUTPUT IMAGE
# # ==================================================
# OUTPUT_DIR.mkdir(
#     parents=True,
#     exist_ok=True
# )

# saved = cv2.imwrite(
#     str(OUTPUT_IMAGE),
#     highlighted
# )

# if not saved:
#     raise OSError(
#         f"Could not save output image: {OUTPUT_IMAGE}"
#     )

# print(f"\n[INFO] Output image saved to:\n{OUTPUT_IMAGE}")

# # ==================================================
# # DISPLAY ONE SMALL WINDOW
# # ==================================================
# window_name = "PCB Inspection - Highlighted Abnormal Regions"

# cv2.namedWindow(
#     window_name,
#     cv2.WINDOW_NORMAL
# )

# cv2.resizeWindow(
#     window_name,
#     WINDOW_WIDTH,
#     WINDOW_HEIGHT
# )

# cv2.imshow(
#     window_name,
#     highlighted
# )

# print("\n[INFO] Press any key in the image window to exit.")

# cv2.waitKey(0)
# cv2.destroyAllWindows()




import json
import cv2
import numpy as np
from pathlib import Path

# ==================================================
# CONFIGURATION
# ==================================================
BASE_DIR = Path(__file__).resolve().parent

ROI_FILE = BASE_DIR / "rois.json"

REFERENCE_IMAGE = Path(
    r"C:\Users\SM 470\Downloads\Gemini_Generated_Image_pl0c5bpl0c5bpl0c.png"
)

TEST_IMAGE = Path(
    r"C:\Users\SM 470\Downloads\PCB_Without_label.jpeg"
)

OUTPUT_DIR = BASE_DIR / "inspection_results"
OUTPUT_IMAGE = OUTPUT_DIR / "highlighted_result.png"

# Difference detection settings
PIXEL_THRESHOLD = 25
MIN_CONTOUR_AREA = 3

# Bounding/grouping settings
DILATION_KERNEL_SIZE = 5
DILATION_ITERATIONS = 1
MIN_BOX_WIDTH = 6
MIN_BOX_HEIGHT = 6

# Highlighter settings
# OpenCV uses BGR, so (0, 255, 255) is yellow.
HIGHLIGHT_COLOR = (0, 255, 255)
HIGHLIGHT_ALPHA = 0.40

# ROI boundary settings
ROI_COLOR = (0, 255, 0)
ROI_THICKNESS = 1
LABEL_COLOR = (0, 0, 255)

# Display window size
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600


# ==================================================
# LOAD IMAGES
# ==================================================
reference = cv2.imread(str(REFERENCE_IMAGE))
test = cv2.imread(str(TEST_IMAGE))

if reference is None:
    raise FileNotFoundError(
        f"Reference image could not be loaded: {REFERENCE_IMAGE}"
    )

if test is None:
    raise FileNotFoundError(
        f"Test image could not be loaded: {TEST_IMAGE}"
    )

print(
    f"[INFO] Reference dimensions: "
    f"{reference.shape[1]}x{reference.shape[0]}"
)

print(
    f"[INFO] Test dimensions: "
    f"{test.shape[1]}x{test.shape[0]}"
)

# Resize test image to match reference dimensions
if reference.shape[:2] != test.shape[:2]:
    print(
        f"[INFO] Resizing test image to "
        f"{reference.shape[1]}x{reference.shape[0]}"
    )

    test = cv2.resize(
        test,
        (reference.shape[1], reference.shape[0]),
        interpolation=cv2.INTER_LINEAR
    )


# ==================================================
# LOAD ROIS
# ==================================================
if not ROI_FILE.exists():
    raise FileNotFoundError(
        f"ROI configuration not found: {ROI_FILE}"
    )

with open(ROI_FILE, "r", encoding="utf-8") as file:
    rois = json.load(file)

if not isinstance(rois, dict) or not rois:
    raise ValueError(
        "rois.json must contain a non-empty ROI dictionary."
    )

print(f"\n[INFO] Loaded {len(rois)} ROIs.")


# ==================================================
# PREPARE OUTPUT AND HIGHLIGHTER
# ==================================================
# Keep the original test image unchanged.
highlighted = test.copy()

# Accumulate detected regions on a separate overlay.
highlight_overlay = test.copy()

image_h, image_w = test.shape[:2]


# ==================================================
# PROCESS EACH ROI
# ==================================================
for roi_name, coords in rois.items():

    print(f"\n[PROCESSING] ROI: {roi_name}")

    x = int(coords["x"])
    y = int(coords["y"])
    w = int(coords["width"])
    h = int(coords["height"])

    # Clip ROI to image boundaries
    x1 = max(0, x)
    y1 = max(0, y)
    x2 = min(image_w, x + w)
    y2 = min(image_h, y + h)

    if x1 >= x2 or y1 >= y2:
        print(
            f"[WARNING] ROI '{roi_name}' is outside the image. Skipping."
        )
        continue

    # Extract matching regions
    ref_roi = reference[y1:y2, x1:x2]
    test_roi = test[y1:y2, x1:x2]

    # Convert to grayscale
    ref_gray = cv2.cvtColor(
        ref_roi, cv2.COLOR_BGR2GRAY
    )

    test_gray = cv2.cvtColor(
        test_roi, cv2.COLOR_BGR2GRAY
    )

    # Reduce minor pixel noise
    ref_blur = cv2.GaussianBlur(
        ref_gray, (3, 3), 0
    )

    test_blur = cv2.GaussianBlur(
        test_gray, (3, 3), 0
    )

    # Calculate absolute pixel differences
    diff = cv2.absdiff(ref_blur, test_blur)

    # Threshold differences
    _, mask = cv2.threshold(
        diff,
        PIXEL_THRESHOLD,
        255,
        cv2.THRESH_BINARY
    )

    # Remove isolated noise
    cleanup_kernel = np.ones(
        (3, 3), dtype=np.uint8
    )

    mask = cv2.morphologyEx(
        mask,
        cv2.MORPH_OPEN,
        cleanup_kernel
    )

    # Join nearby differences
    mask = cv2.morphologyEx(
        mask,
        cv2.MORPH_CLOSE,
        cleanup_kernel
    )

    # Preserve the cleaned mask for precise highlighting
    precise_mask = mask.copy()

    # Dilate only for grouping nearby differences
    dilation_kernel = np.ones(
        (DILATION_KERNEL_SIZE, DILATION_KERNEL_SIZE),
        dtype=np.uint8
    )

    box_mask = cv2.dilate(
        mask,
        dilation_kernel,
        iterations=DILATION_ITERATIONS
    )

    # Find connected regions after dilation
    contours, _ = cv2.findContours(
        box_mask,
        cv2.RETR_EXTERNAL,
        cv2.CHAIN_APPROX_SIMPLE
    )

    region_count = 0

    # ----------------------------------------------
    # HIGHLIGHT DETECTED ABNORMAL REGIONS
    # ----------------------------------------------
    # Use the original cleaned mask, not the dilated
    # mask, so the highlighter is more precise.
    roi_overlay = highlight_overlay[y1:y2, x1:x2]

    roi_overlay[precise_mask > 0] = HIGHLIGHT_COLOR

    for contour in contours:

        area = cv2.contourArea(contour)

        if area < MIN_CONTOUR_AREA:
            continue

        # Get a rectangular region for filtering only.
        bx, by, bw, bh = cv2.boundingRect(contour)

        if bw < MIN_BOX_WIDTH or bh < MIN_BOX_HEIGHT:
            continue

        region_count += 1

    # Statistics
    mean_difference = float(np.mean(diff))

    print(
        f"ROI: {roi_name} | "
        f"Mean difference: {mean_difference:.2f} | "
        f"Highlighted pixels: "
        f"{int(np.count_nonzero(precise_mask))} | "
        f"Detected regions: {region_count}"
    )


# ==================================================
# APPLY TRANSLUCENT HIGHLIGHTER
# ==================================================
highlighted = cv2.addWeighted(
    highlight_overlay,
    HIGHLIGHT_ALPHA,
    test,
    1.0 - HIGHLIGHT_ALPHA,
    0
)


# ==================================================
# DRAW ROI BOUNDARIES AND LABELS
# ==================================================
for roi_name, coords in rois.items():

    x = int(coords["x"])
    y = int(coords["y"])
    w = int(coords["width"])
    h = int(coords["height"])

    x1 = max(0, x)
    y1 = max(0, y)
    x2 = min(image_w, x + w)
    y2 = min(image_h, y + h)

    if x1 >= x2 or y1 >= y2:
        continue

    # Original ROI boundary in green
    cv2.rectangle(
        highlighted,
        (x1, y1),
        (x2 - 1, y2 - 1),
        ROI_COLOR,
        ROI_THICKNESS
    )

    # ROI name
    label_y = max(18, y1 - 6)

    cv2.putText(
        highlighted,
        roi_name,
        (x1, label_y),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.5,
        LABEL_COLOR,
        1,
        cv2.LINE_AA
    )


# ==================================================
# SAVE FINAL OUTPUT IMAGE
# ==================================================
OUTPUT_DIR.mkdir(
    parents=True,
    exist_ok=True
)

saved = cv2.imwrite(
    str(OUTPUT_IMAGE),
    highlighted
)

if not saved:
    raise OSError(
        f"Could not save output image: {OUTPUT_IMAGE}"
    )

print(f"\n[INFO] Output image saved to:\n{OUTPUT_IMAGE}")


# ==================================================
# DISPLAY RESULT
# ==================================================
window_name = "PCB Inspection - Highlighted Abnormal Regions"

cv2.namedWindow(
    window_name,
    cv2.WINDOW_NORMAL
)

cv2.resizeWindow(
    window_name,
    WINDOW_WIDTH,
    WINDOW_HEIGHT
)

cv2.imshow(
    window_name,
    highlighted
)

print("\n[INFO] Press any key in the image window to exit.")

cv2.waitKey(0)
cv2.destroyAllWindows()
