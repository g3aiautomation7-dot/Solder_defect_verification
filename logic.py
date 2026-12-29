
from concurrent.futures import ThreadPoolExecutor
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
ROI_THRESHOLD = 30.0

# Maximum output window dimensions
SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 700

os.makedirs(OUTPUT_DIR, exist_ok=True)


# LOAD IMAGES AND ROIS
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

# IMAGE PREPROCESSING
def resize_to_reference(image, reference_shape):
    ref_h, ref_w = reference_shape[:2]

    if image.shape[:2] == (ref_h, ref_w):
        return image

    return cv2.resize(
        image,
        (ref_w, ref_h),
        interpolation=cv2.INTER_LINEAR
    )

# ROI COMPARISON
def compare_roi(reference_roi, test_roi):
    # Match dimensions only when needed.
    ref_h, ref_w = reference_roi.shape[:2]
    if test_roi.shape[:2] != (ref_h, ref_w):
        test_roi = cv2.resize(
            test_roi,
            (ref_w, ref_h),
            interpolation=cv2.INTER_LINEAR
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



# DISPLAY IMAGE AT A SMALLER SIZE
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


def _write_result_image(output_path, image, max_width=1280):
    """Write annotated inspection image using fast compression and preview sizing."""
    h, w = image.shape[:2]
    if max_width and w > max_width:
        scale = max_width / float(w)
        image = cv2.resize(
            image,
            (max_width, max(1, int(h * scale))),
            interpolation=cv2.INTER_LINEAR,
        )

    ext = os.path.splitext(output_path)[1].lower()
    if ext in (".jpg", ".jpeg"):
        params = [cv2.IMWRITE_JPEG_QUALITY, 85]
    elif ext == ".png":
        params = [cv2.IMWRITE_PNG_COMPRESSION, 1]
    else:
        params = []
    return cv2.imwrite(output_path, image, params) if params else cv2.imwrite(output_path, image)


# REUSABLE INSPECTION FUNCTION
def inspect_images(
        reference_path,
        test_path,
        rois,
        output_path=None,
        area_id=None,
        save_difference=True,
        reference_image=None,
        test_image=None
    ):
    reference = reference_image if reference_image is not None else load_image(reference_path)
    test = test_image if test_image is not None else load_image(test_path)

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
            (0, 255, 255)
            if passed
            else (0, 0, 255)
        )

        cv2.rectangle(
            annotated,
            (x1, y1),
            (x2, y2),
            color,
            5
        )

        # Draw a large, prominent directional arrow.
        mid_y = (y1 + y2) // 2

        arrow_start_x = min(x2 + 300, ref_w - 10)
        arrow_end_x = min(x2 + 15, ref_w - 5)

        cv2.arrowedLine(
            annotated,
            (arrow_start_x, mid_y),
            (arrow_end_x, mid_y),
            color,
            14,
            cv2.LINE_AA,
            tipLength=0.5
        )

        label = f"{name}: {status})"

        cv2.putText(
            annotated,
            label,
            (x1, max(25, y1 - 8)),
            cv2.FONT_HERSHEY_SIMPLEX,
            5,
            color,
            2,
            cv2.LINE_AA
        )

        if save_difference:
            safe_name = "".join(
                c if c.isalnum() or c in ("_", "-") else "_"
                for c in name
            )

            difference_path = os.path.join(
                str(OUTPUT_DIR),
                f"{area_id or 'pcb'}_{safe_name}_difference.png"
            )

            cv2.imwrite(difference_path, difference, [cv2.IMWRITE_PNG_COMPRESSION, 1])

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
        if results
        and all(item["status"] == "PASS" for item in results)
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

    if not _write_result_image(output_path, annotated):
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


# TWO-AREA PCB INSPECTION
PCB_AREAS = [
    "area_1",
    "area_2"
]


def inspect_two_areas(
        reference_paths,
        test_paths,
        rois_by_area,
        output_dir=None,
        reference_images=None,
        test_images=None
    ):
    """
    Inspect two independent PCB areas.

    Each testing image is compared only with its
    corresponding reference image.

    Overall PCB status:
        PASS = Both areas pass.
        FAIL = Any area fails.
    """

    if output_dir is None:
        output_dir = OUTPUT_DIR

    os.makedirs(output_dir, exist_ok=True)

    reference_images = reference_images or {}
    test_images = test_images or {}

    def _inspect_single_area(area_id):
        reference_path = reference_paths.get(area_id)
        test_path = test_paths.get(area_id)
        ref_img = reference_images.get(area_id)
        tst_img = test_images.get(area_id)
        area_rois = rois_by_area.get(area_id, {})

        # Check reference and testing images.
        if ref_img is None and (not reference_path or not os.path.isfile(reference_path)):
            return {
                "status": "FAIL",
                "results": [],
                "error": "Reference image is missing."
            }

        if tst_img is None and (not test_path or not os.path.isfile(test_path)):
            return {
                "status": "FAIL",
                "results": [],
                "error": "Testing image is missing."
            }

        # Check ROI configuration.
        if not isinstance(area_rois, dict) or not area_rois:
            return {
                "status": "FAIL",
                "results": [],
                "error": "No ROIs configured for this area."
            }

        # Generate a separate annotated result for each area (JPEG is much faster than PNG).
        output_path = os.path.join(
            output_dir,
            f"{area_id}_inspection_result.jpg"
        )

        try:
            result = inspect_images(
                reference_path=reference_path,
                test_path=test_path,
                rois=area_rois,
                output_path=output_path,
                area_id=area_id,
                save_difference=False,
                reference_image=ref_img,
                test_image=tst_img
            )

            return {
                "status": result["overall_status"],
                "results": result["results"],
                "annotated_image": output_path,
                "reference_size": result["reference_size"]
            }

        except (ValueError, FileNotFoundError) as exc:
            return {
                "status": "FAIL",
                "results": [],
                "error": str(exc)
            }

    # Avoid OpenCV thread oversubscription when running two areas in parallel.
    prev_cv_threads = cv2.getNumThreads()
    try:
        if prev_cv_threads > 2 or prev_cv_threads <= 0:
            cv2.setNumThreads(2)

        with ThreadPoolExecutor(max_workers=len(PCB_AREAS)) as executor:
            futures = {
                area_id: executor.submit(_inspect_single_area, area_id)
                for area_id in PCB_AREAS
            }
            area_results = {
                area_id: futures[area_id].result()
                for area_id in PCB_AREAS
            }
    finally:
        cv2.setNumThreads(prev_cv_threads)

    # Overall PCB decision.
    overall_status = (
        "PASS"
        if all(
            area_results.get(area_id, {}).get("status") == "PASS"
            for area_id in PCB_AREAS
        )
        else "FAIL"
    )

    print("\n" + "=" * 50)
    print("TWO-AREA PCB INSPECTION SUMMARY")
    print("=" * 50)

    for area_id, result in area_results.items():
        print(f"{area_id}: {result['status']}")

    print("-" * 50)
    print(f"OVERALL PCB STATUS: {overall_status}")
    print("=" * 50)

    return {
        "overall_status": overall_status,
        "total_areas": len(PCB_AREAS),
        "passed_areas": sum(
            1 for result in area_results.values()
            if result["status"] == "PASS"
        ),
        "failed_areas": sum(
            1 for result in area_results.values()
            if result["status"] == "FAIL"
        ),
        "areas": area_results
    }


# ORIGINAL STANDALONE EXECUTION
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
