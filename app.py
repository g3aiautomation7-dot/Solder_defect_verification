import json
import os
import uuid
from pathlib import Path
import logic

import cv2
import numpy as np
from flask import Flask, jsonify, render_template, request, send_from_directory
from werkzeug.utils import secure_filename

BASE_DIR = Path(__file__).resolve().parent
ROI_FILE = BASE_DIR / "rois.json"
UPLOAD_DIR = BASE_DIR / "uploads"
RESULT_DIR = BASE_DIR / "inspection_results"

UPLOAD_DIR.mkdir(exist_ok=True)
RESULT_DIR.mkdir(exist_ok=True)

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 30 * 1024 * 1024

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}


def load_rois():
    if not ROI_FILE.exists():
        return {}

    try:
        with ROI_FILE.open("r", encoding="utf-8") as file:
            data = json.load(file)
        return data if isinstance(data, dict) else {}
    except (json.JSONDecodeError, OSError):
        return {}


def save_rois(rois):
    with ROI_FILE.open("w", encoding="utf-8") as file:
        json.dump(rois, file, indent=4)


def allowed_image(filename):
    return Path(filename).suffix.lower() in ALLOWED_EXTENSIONS


def read_image(path):
    image = cv2.imread(str(path))
    if image is None:
        raise ValueError("Unable to read the image.")
    return image


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/rois", methods=["GET"])
def get_rois():
    return jsonify(load_rois())


@app.route("/api/rois", methods=["POST"])
def update_rois():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Expected a JSON object of named ROIs."}), 400

    cleaned = {}

    for name, roi in data.items():
        name = str(name).strip()

        if not name or not isinstance(roi, dict):
            return jsonify({"error": "Every ROI needs a name and coordinates."}), 400

        try:
            x = int(roi["x"])
            y = int(roi["y"])
            width = int(roi["width"])
            height = int(roi["height"])
        except (KeyError, TypeError, ValueError):
            return jsonify({"error": f"Invalid coordinates for ROI '{name}'."}), 400

        if x < 0 or y < 0 or width <= 0 or height <= 0:
            return jsonify({"error": f"Invalid dimensions for ROI '{name}'."}), 400

        cleaned[name] = {
            "x": x,
            "y": y,
            "width": width,
            "height": height
        }

    save_rois(cleaned)
    return jsonify({"message": "ROIs saved successfully.", "rois": cleaned})


@app.route("/api/reference", methods=["POST"])
def upload_reference():
    file = request.files.get("image")

    if not file or not file.filename:
        return jsonify({"error": "Select a reference image first."}), 400

    if not allowed_image(file.filename):
        return jsonify({"error": "Unsupported image format."}), 400

    filename = f"reference_{uuid.uuid4().hex}{Path(file.filename).suffix.lower()}"
    path = UPLOAD_DIR / filename
    file.save(path)

    try:
        image = read_image(path)
    except ValueError as exc:
        path.unlink(missing_ok=True)
        return jsonify({"error": str(exc)}), 400

    # Keep the chosen reference image in a predictable location.
    reference_path = UPLOAD_DIR / "reference_image.jpg"
    if not cv2.imwrite(str(reference_path), image):
        return jsonify({"error": "Could not save the reference image."}), 500

    return jsonify({
        "message": "Reference image uploaded.",
        "width": int(image.shape[1]),
        "height": int(image.shape[0]),
        "url": "/uploads/reference_image.jpg"
    })


@app.route("/uploads/<path:filename>")
def uploaded_file(filename):
    return send_from_directory(UPLOAD_DIR, filename)


# @app.route("/api/inspect", methods=["POST"])
# def inspect_image():
#     file = request.files.get("image")

#     if not file or not file.filename:
#         return jsonify({"error": "Select an image to inspect."}), 400

#     if not allowed_image(file.filename):
#         return jsonify({"error": "Unsupported image format."}), 400

#     reference_path = UPLOAD_DIR / "reference_image.jpg"

#     if not reference_path.exists():
#         return jsonify({"error": "Upload a reference PCB image first."}), 400

#     rois = load_rois()

#     if not rois:
#         return jsonify({"error": "Create and save at least one ROI first."}), 400

#     test_name = secure_filename(file.filename)
#     test_path = UPLOAD_DIR / f"test_{uuid.uuid4().hex}_{test_name}"
#     file.save(test_path)

#     try:
#         reference = read_image(reference_path)
#         test = read_image(test_path)
#     except ValueError as exc:
#         test_path.unlink(missing_ok=True)
#         return jsonify({"error": str(exc)}), 400

#     # This baseline comparison aligns dimensions only. It does not correct
#     # rotation, translation, perspective, or lighting differences.
#     test = cv2.resize(test, (reference.shape[1], reference.shape[0]))

#     annotated = test.copy()
#     results = []
#     valid_roi_count = 0

#     for name, roi in rois.items():
#         x = roi["x"]
#         y = roi["y"]
#         width = roi["width"]
#         height = roi["height"]

#         if x + width > reference.shape[1] or y + height > reference.shape[0]:
#             results.append({
#                 "name": name,
#                 "status": "INVALID ROI",
#                 "score": None,
#                 "message": "ROI extends outside the reference image."
#             })
#             continue

#         ref_crop = reference[y:y + height, x:x + width]
#         test_crop = test[y:y + height, x:x + width]

#         ref_gray = cv2.cvtColor(ref_crop, cv2.COLOR_BGR2GRAY)
#         test_gray = cv2.cvtColor(test_crop, cv2.COLOR_BGR2GRAY)

#         score = float(np.mean(cv2.absdiff(ref_gray, test_gray)))
#         status = "PASS" if score <= 10.0 else "FAIL"
#         valid_roi_count += 1

#         color = (0, 180, 0) if status == "PASS" else (0, 0, 255)

#         cv2.rectangle(
#             annotated,
#             (x, y),
#             (x + width, y + height),
#             color,
#             3
#         )

#         cv2.putText(
#             annotated,
#             f"{name}: {status} ({score:.2f})",
#             (x, max(y - 8, 25)),
#             cv2.FONT_HERSHEY_SIMPLEX,
#             0.6,
#             color,
#             2,
#             cv2.LINE_AA
#         )

#         results.append({
#             "name": name,
#             "status": status,
#             "score": round(score, 2),
#             "message": "Mean absolute grayscale pixel difference."
#         })

#     if valid_roi_count == 0:
#         return jsonify({"error": "None of the saved ROIs fit inside the reference image."}), 400

#     overall = "PASS" if all(
#         item["status"] == "PASS" for item in results
#     ) else "FAIL"

#     result_filename = f"result_{uuid.uuid4().hex}.jpg"
#     result_path = RESULT_DIR / result_filename

#     if not cv2.imwrite(str(result_path), annotated):
#         return jsonify({"error": "Could not save the annotated result."}), 500

#     return jsonify({
#         "overall_status": overall,
#         "results": results,
#         "annotated_image": f"/results/{result_filename}",
#         "reference_size": {
#             "width": int(reference.shape[1]),
#             "height": int(reference.shape[0])
#         }
#     })

@app.route("/api/inspect", methods=["POST"])
def inspect_image():
    file = request.files.get("image")

    if not file or not file.filename:
        return jsonify({"error": "Select an image to inspect."}), 400

    if not allowed_image(file.filename):
        return jsonify({"error": "Unsupported image format."}), 400

    reference_path = UPLOAD_DIR / "reference_image.jpg"

    if not reference_path.exists():
        return jsonify({
            "error": "Upload a reference PCB image first."
        }), 400

    rois = load_rois()

    if not rois:
        return jsonify({
            "error": "Create and save at least one ROI first."
        }), 400

    test_name = secure_filename(file.filename)
    test_path = UPLOAD_DIR / f"test_{uuid.uuid4().hex}_{test_name}"
    file.save(test_path)

    result_filename = f"result_{uuid.uuid4().hex}.png"
    result_path = RESULT_DIR / result_filename

    try:
        # Call your existing working inspection logic.
        result = logic.inspect_images(
            reference_path=reference_path,
            test_path=test_path,
            rois=rois,
            output_path=result_path
        )

        return jsonify({
            "overall_status": result["overall_status"],
            "results": result["results"],
            "annotated_image": f"/results/{result_filename}",
            "reference_size": result["reference_size"]
        })

    except (ValueError, FileNotFoundError) as exc:
        return jsonify({"error": str(exc)}), 400

    except Exception:
        app.logger.exception("Inspection failed")
        return jsonify({
            "error": "Inspection failed. Check the Flask terminal."
        }), 500

    finally:
        test_path.unlink(missing_ok=True)



@app.route("/results/<path:filename>")
def result_file(filename):
    return send_from_directory(RESULT_DIR, filename)


@app.errorhandler(413)
def file_too_large(_error):
    return jsonify({"error": "Image is too large. Maximum upload size is 30 MB."}), 413


if __name__ == "__main__":
    print("PCB Inspection Platform")
    print("Open http://127.0.0.1:5000 in your browser.")
    app.run(host="127.0.0.1", port=5000, debug=False)
