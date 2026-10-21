
import cv2
import json
import os
import numpy as np

# ============================================================
# CONFIGURATION
# ============================================================

REFERENCE_IMAGE_PATH = (
    r"C:\Users\SM 470\Downloads\PCB_Without_label.jpeg"
)

TEST_IMAGE_PATH = (
    r"C:\Users\SM 470\Downloads\Gemini_Generated_Image_pl0c5bpl0c5bpl0c.png"
)

ROI_JSON_PATH = "rois.json"
OUTPUT_DIR = "inspection_results"

# Initial threshold. Calibrate using known-good and defective PCBs.
ROI_THRESHOLD = 10.0

# Maximum output window dimensions
SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 700

os.makedirs(OUTPUT_DIR, exist_ok=True)


# ============================================================
# LOAD IMAGES AND ROIS
# ============================================================

def load_image(path):
    image = cv2.imread(path)

    if image is None:
        raise FileNotFoundError(
            f"Could not read image: {path}"
        )

    return image


def load_rois(path):
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


# ============================================================
# IMAGE PREPROCESSING
# ============================================================

def resize_to_reference(image, reference_shape):
    ref_h, ref_w = reference_shape[:2]

    return cv2.resize(
        image,
        (ref_w, ref_h),
        interpolation=cv2.INTER_AREA
    )


# ============================================================
# ROI COMPARISON
# ============================================================

def compare_roi(reference_roi, test_roi):
    # Match dimensions for pixel-by-pixel comparison.
    test_roi = cv2.resize(
        test_roi,
        (
            reference_roi.shape[1],
            reference_roi.shape[0]
        ),
        interpolation=cv2.INTER_AREA
    )

    ref_gray = cv2.cvtColor(
        reference_roi, cv2.COLOR_BGR2GRAY
    )

    test_gray = cv2.cvtColor(
        test_roi, cv2.COLOR_BGR2GRAY
    )

    # Reduce minor pixel noise.
    ref_gray = cv2.GaussianBlur(
        ref_gray, (3, 3), 0
    )

    test_gray = cv2.GaussianBlur(
        test_gray, (3, 3), 0
    )

    difference = cv2.absdiff(
        ref_gray, test_gray
    )

    # Mean absolute difference: range 0-255.
    score = float(np.mean(difference))

    return score, difference


# ============================================================
# DISPLAY IMAGE AT A SMALLER SIZE
# ============================================================

def show_resized_window(window_name, image):
    img_h, img_w = image.shape[:2]

    # Preserve aspect ratio and do not enlarge small images.
    scale = min(
        SCREEN_WIDTH / img_w,
        SCREEN_HEIGHT / img_h,
        1.0
    )

    display_width = max(1, int(img_w * scale))
    display_height = max(1, int(img_h * scale))

    display_image = cv2.resize(
        image,
        (display_width, display_height),
        interpolation=cv2.INTER_AREA
    )

    cv2.namedWindow(
        window_name,
        cv2.WINDOW_NORMAL
    )

    cv2.resizeWindow(
        window_name,
        display_width,
        display_height
    )

    cv2.imshow(window_name, display_image)


# ============================================================
# MAIN INSPECTION
# ============================================================

# def main():
#     reference = load_image(REFERENCE_IMAGE_PATH)
#     test = load_image(TEST_IMAGE_PATH)
#     rois = load_rois(ROI_JSON_PATH)

#     ref_h, ref_w = reference.shape[:2]
#     test_h, test_w = test.shape[:2]

#     print(f"Reference image: {ref_w} x {ref_h}")
#     print(f"Test image:      {test_w} x {test_h}")

#     # Assumes both images show the same full PCB framing.
#     # This corrects resolution differences, not positional shifts.
#     test = resize_to_reference(
#         test, reference.shape
#     )

#     annotated = test.copy()
#     roi_results = []

#     # --------------------------------------------------------
#     # PROCESS EACH ROI
#     # --------------------------------------------------------

#     for name, coordinates in rois.items():

#         # Your rois.json format:
#         # x, y, width, height
#         x1 = int(coordinates["x"])
#         y1 = int(coordinates["y"])

#         x2 = x1 + int(coordinates["width"])
#         y2 = y1 + int(coordinates["height"])

#         # Validate coordinates against reference image.
#         if not (
#             0 <= x1 < x2 <= ref_w
#             and 0 <= y1 < y2 <= ref_h
#         ):
#             print(
#                 f"WARNING: Invalid ROI '{name}'. "
#                 f"Coordinates: ({x1}, {y1}, {x2}, {y2})"
#             )
#             continue

#         reference_roi = reference[y1:y2, x1:x2]
#         test_roi = test[y1:y2, x1:x2]

#         if reference_roi.size == 0 or test_roi.size == 0:
#             print(f"WARNING: Empty ROI: {name}")
#             continue

#         # Compare reference and test regions.
#         score, difference = compare_roi(
#             reference_roi,
#             test_roi
#         )

#         passed = score <= ROI_THRESHOLD

#         status = "PASS" if passed else "FAIL"

#         roi_results.append(
#             (name, score, status)
#         )

#         # Green for PASS, red for FAIL.
#         color = (
#             (0, 200, 0)
#             if passed
#             else (0, 0, 255)
#         )

#         cv2.rectangle(
#             annotated,
#             (x1, y1),
#             (x2, y2),
#             color,
#             2
#         )

#         # Display status and score.
#         label = f"{name}: {status} ({score:.1f})"

#         text_y = max(25, y1 - 8)

#         cv2.putText(
#             annotated,
#             label,
#             (x1, text_y),
#             cv2.FONT_HERSHEY_SIMPLEX,
#             0.55,
#             color,
#             2,
#             cv2.LINE_AA
#         )

#         # Save difference image for each ROI.
#         safe_name = "".join(
#             c if c.isalnum() or c in ("_", "-") else "_"
#             for c in name
#         )

#         difference_path = os.path.join(
#             OUTPUT_DIR,
#             f"{safe_name}_difference.png"
#         )

#         cv2.imwrite(
#             difference_path,
#             difference
#         )

#         print(
#             f"{name}: {status} | "
#             f"Difference score: {score:.2f}"
#         )

#     # --------------------------------------------------------
#     # OVERALL PCB RESULT
#     # --------------------------------------------------------

#     overall_status = (
#         "PASS"
#         if roi_results
#         and all(
#             status == "PASS"
#             for _, _, status in roi_results
#         )
#         else "FAIL"
#     )

#     print("\n" + "=" * 45)
#     print(f"OVERALL PCB RESULT: {overall_status}")
#     print("=" * 45)

#     overall_color = (
#         (0, 200, 0)
#         if overall_status == "PASS"
#         else (0, 0, 255)
#     )

#     cv2.putText(
#         annotated,
#         f"OVERALL: {overall_status}",
#         (20, 40),
#         cv2.FONT_HERSHEY_SIMPLEX,
#         1.0,
#         overall_color,
#         3,
#         cv2.LINE_AA
#     )

#     # Save full-resolution annotated result.
#     output_path = os.path.join(
#         OUTPUT_DIR,
#         "inspection_result.png"
#     )

#     cv2.imwrite(
#         output_path,
#         annotated
#     )

#     print(f"Annotated image saved to: {output_path}")
#     print(f"ROI difference images saved in: {OUTPUT_DIR}")

#     # --------------------------------------------------------
#     # SHOW SMALLER OUTPUT WINDOW
#     # --------------------------------------------------------

#     show_resized_window(
#         "PCB PASS FAIL Inspection",
#         annotated
#     )

#     print("\nPress any key on the image window to close.")

#     cv2.waitKey(0)
#     cv2.destroyAllWindows()


# if __name__ == "__main__":
#     main()


# ============================================================
# REUSABLE INSPECTION FUNCTION
# ============================================================

def inspect_images(
    reference_path,
    test_path,
    rois,
    output_path=None
):
    reference = load_image(reference_path)
    test = load_image(test_path)

    ref_h, ref_w = reference.shape[:2]
    test_h, test_w = test.shape[:2]

    print(f"Reference image: {ref_w} x {ref_h}")
    print(f"Test image:      {test_w} x {test_h}")

    # Original resizing logic
    test = resize_to_reference(test, reference.shape)

    annotated = test.copy()
    roi_results = []
    results = []

    for name, coordinates in rois.items():
        x1 = int(coordinates["x"])
        y1 = int(coordinates["y"])
        x2 = x1 + int(coordinates["width"])
        y2 = y1 + int(coordinates["height"])

        if not (
            0 <= x1 < x2 <= ref_w
            and 0 <= y1 < y2 <= ref_h
        ):
            print(f"WARNING: Invalid ROI '{name}'")

            results.append({
                "name": name,
                "status": "INVALID ROI",
                "score": None,
                "message": "ROI is outside the reference image."
            })
            continue

        reference_roi = reference[y1:y2, x1:x2]
        test_roi = test[y1:y2, x1:x2]

        if reference_roi.size == 0 or test_roi.size == 0:
            continue

        # Call your ORIGINAL comparison function.
        score, difference = compare_roi(
            reference_roi,
            test_roi
        )

        passed = score <= ROI_THRESHOLD
        status = "PASS" if passed else "FAIL"

        roi_results.append((name, score, status))

        color = (
            (0, 200, 0)
            if passed
            else (0, 0, 255)
        )

        cv2.rectangle(
            annotated,
            (x1, y1),
            (x2, y2),
            color,
            2
        )

        label = f"{name}: {status} ({score:.1f})"

        cv2.putText(
            annotated,
            label,
            (x1, max(25, y1 - 8)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            color,
            2,
            cv2.LINE_AA
        )

        safe_name = "".join(
            c if c.isalnum() or c in ("_", "-") else "_"
            for c in name
        )

        difference_path = os.path.join(
            str(OUTPUT_DIR),
            f"{safe_name}_difference.png"
        )

        cv2.imwrite(difference_path, difference)

        print(
            f"{name}: {status} | "
            f"Difference score: {score:.2f}"
        )

        results.append({
            "name": name,
            "status": status,
            "score": round(score, 2),
            "message": "Mean absolute grayscale difference."
        })

    overall_status = (
        "PASS"
        if roi_results
        and all(status == "PASS"
                for _, _, status in roi_results)
        else "FAIL"
    )

    print("\n" + "=" * 45)
    print(f"OVERALL PCB RESULT: {overall_status}")
    print("=" * 45)

    overall_color = (
        (0, 200, 0)
        if overall_status == "PASS"
        else (0, 0, 255)
    )

    cv2.putText(
        annotated,
        f"OVERALL: {overall_status}",
        (20, 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        1.0,
        overall_color,
        3,
        cv2.LINE_AA
    )

    if output_path is None:
        output_path = os.path.join(
            str(OUTPUT_DIR),
            "inspection_result.png"
        )

    output_path = str(output_path)

    if not cv2.imwrite(output_path, annotated):
        raise RuntimeError(
            f"Could not save result image: {output_path}"
        )

    return {
        "overall_status": overall_status,
        "results": results,
        "annotated_image_path": output_path,
        "reference_size": {
            "width": ref_w,
            "height": ref_h
        }
    }


# ============================================================
# ORIGINAL STANDALONE EXECUTION
# ============================================================

def main():
    rois = load_rois(ROI_JSON_PATH)

    result = inspect_images(
        reference_path=REFERENCE_IMAGE_PATH,
        test_path=TEST_IMAGE_PATH,
        rois=rois,
        output_path=os.path.join(
            str(OUTPUT_DIR),
            "inspection_result.png"
        )
    )

    annotated = load_image(
        result["annotated_image_path"]
    )

    show_resized_window(
        "PCB PASS FAIL Inspection",
        annotated
    )

    print("\nPress any key on the image window to close.")

    cv2.waitKey(0)
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
