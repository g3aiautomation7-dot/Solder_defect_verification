
import cv2
import json
import tkinter as tk

IMAGE_PATH = r"C:\Users\SM 470\Downloads\PCB_Without_label.jpeg"
OUTPUT_PATH = "rois.json"

image = cv2.imread(IMAGE_PATH)

if image is None:
    raise FileNotFoundError(f"Cannot load image: {IMAGE_PATH}")

original_h, original_w = image.shape[:2]

# Get screen dimensions
root = tk.Tk()
root.withdraw()
screen_w = root.winfo_screenwidth()
screen_h = root.winfo_screenheight()
root.destroy()

# Resize to fit screen while preserving aspect ratio
scale = min(
    int(screen_w * 0.85) / original_w,
    int(screen_h * 0.75) / original_h,
    1.0
)

display_w = int(original_w * scale)
display_h = int(original_h * scale)

display_image = cv2.resize(
    image,
    (display_w, display_h),
    interpolation=cv2.INTER_AREA
)

rois = {}
region_number = 1

print("ROI Selection Started")
print("Select a rectangle and press ENTER or SPACE.")
print("After each selection, enter the ROI name.")
print("Type 'done' when asked for a name to finish.\n")

while True:
    # Select the next ROI
    cv2.namedWindow("PCB - Select ROI", cv2.WINDOW_NORMAL)
    cv2.resizeWindow("PCB - Select ROI", display_w, display_h)

    x, y, w, h = cv2.selectROI(
        "PCB - Select ROI",
        display_image,
        showCrosshair=True,
        fromCenter=False
    )

    cv2.destroyAllWindows()

    if w == 0 or h == 0:
        print("Selection cancelled.")
        break

    # Convert displayed coordinates to original image coordinates
    x1 = round(x / scale)
    y1 = round(y / scale)
    x2 = round((x + w) / scale)
    y2 = round((y + h) / scale)

    # Ask for name immediately after selection
    while True:
        name = input(
            f"Enter name for ROI {region_number} "
            "(or 'done' to finish): "
        ).strip()

        if name.lower() == "done":
            print("Finishing. Current unnamed selection will not be saved.")
            rois.pop("__pending__", None)
            break

        if not name:
            print("Name cannot be empty. Try again.")
            continue

        if name in rois:
            print("That name already exists. Enter a unique name.")
            continue

        rois[name] = {
            "x": x1,
            "y": y1,
            "width": x2 - x1,
            "height": y2 - y1
        }
        print(f"Saved {name}: {rois[name]}")
        region_number += 1
        break

    if name.lower() == "done":
        break

    # Show all saved ROIs on the image
    preview = display_image.copy()

    for roi_name, roi in rois.items():
        px1 = round(roi["x"] * scale)
        py1 = round(roi["y"] * scale)
        px2 = round((roi["x"] + roi["width"]) * scale)
        py2 = round((roi["y"] + roi["height"]) * scale)

        cv2.rectangle(
            preview, (px1, py1), (px2, py2), (0, 255, 0), 2
        )
        cv2.putText(
            preview, roi_name, (px1, max(20, py1 - 8)),
            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1
        )

    cv2.namedWindow("Saved ROIs", cv2.WINDOW_NORMAL)
    cv2.resizeWindow("Saved ROIs", display_w, display_h)
    cv2.imshow("Saved ROIs", preview)
    cv2.waitKey(0)
    cv2.destroyAllWindows()

# Save results
with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
    json.dump(rois, f, indent=4)

print(f"\nSaved {len(rois)} ROIs to {OUTPUT_PATH}")
print(json.dumps(rois, indent=4))
