import json
import uuid
from pathlib import Path
import sys

import cv2
from flask import (
    Flask,
    jsonify,
    render_template,
    request,
    send_from_directory,
)
from werkzeug.utils import secure_filename

import logic
from pcb_identity import (
    DEVICE,
    cosine_similarity,
    extract_embedding,
)

# ---------------- APPLICATION PATHS ----------------

if getattr(sys, "frozen", False):
    # Running as a packaged EXE
    APP_DIR = Path(sys.executable).resolve().parent

    # PyInstaller's bundled resource directory (_internal)
    RESOURCE_DIR = Path(sys._MEIPASS)
else:
    # Running normally using Python
    APP_DIR = Path(__file__).resolve().parent
    RESOURCE_DIR = APP_DIR

# Keep BASE_DIR available for any existing code that uses it
BASE_DIR = APP_DIR

# Bundled resources
TEMPLATE_DIR = RESOURCE_DIR / "templates"
STATIC_DIR = RESOURCE_DIR / "static"

ROI_FILE = APP_DIR / "rois.json"
UPLOAD_DIR = APP_DIR / "uploads"
REFERENCE_DIR = UPLOAD_DIR / "references"
RESULT_DIR = APP_DIR / "inspection_results"

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
REFERENCE_DIR.mkdir(parents=True, exist_ok=True)
RESULT_DIR.mkdir(parents=True, exist_ok=True)

logic.OUTPUT_DIR = str(RESULT_DIR)

# app = Flask(__name__)
app = Flask(
    __name__,
    template_folder=str(TEMPLATE_DIR),
    static_folder=str(STATIC_DIR)
)
app.config["MAX_CONTENT_LENGTH"] = 30 * 1024 * 1024

ALLOWED_EXTENSIONS = {
    ".jpg", ".jpeg", ".png", ".bmp", ".webp"
}

REFERENCE_AREAS = {
    f"area_{i}": f"area_{i}.jpg"
    for i in range(1, 6)
}

# Initial threshold: calibrate using real PCB images.
PCB_SIMILARITY_THRESHOLD = 0.90

# Cache the reference embedding to avoid recomputing it
# for every inspection request.
_reference_embedding_cache = {
    "path": None,
    "mtime_ns": None,
    "embedding": None,
}


# ============================================================
# PCB IDENTITY VALIDATION
# ============================================================

def get_reference_embedding(reference_path):
    """Get a cached embedding for the current reference image."""

    reference_path = Path(reference_path).resolve()
    modified_time = reference_path.stat().st_mtime_ns

    cache = _reference_embedding_cache

    if (
        cache["path"] == str(reference_path)
        and cache["mtime_ns"] == modified_time
        and cache["embedding"] is not None
    ):
        return cache["embedding"]

    embedding = extract_embedding(reference_path)

    cache["path"] = str(reference_path)
    cache["mtime_ns"] = modified_time
    cache["embedding"] = embedding

    return embedding


def validate_pcb_identity(reference_path, test_path):
    """
    Compare the uploaded PCB with the configured reference PCB.

    Returns the identity decision and similarity score.
    """

    reference_embedding = get_reference_embedding(reference_path)
    test_embedding = extract_embedding(test_path)

    similarity = cosine_similarity(
        reference_embedding,
        test_embedding,
    )

    is_match = similarity >= PCB_SIMILARITY_THRESHOLD

    return {
        "is_match": is_match,
        "similarity": round(similarity, 4),
        "similarity_percent": round(similarity * 100, 2),
        "threshold": PCB_SIMILARITY_THRESHOLD,
        "status": "MATCH" if is_match else "MISMATCH",
    }


# ============================================================
# ROI CONFIGURATION
# ============================================================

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


# ============================================================
# HOME
# ============================================================

@app.route("/")
def home():
    return render_template("index.html")


# ============================================================
# GET ROIS
# ============================================================
# -------------------- PCB AREA HELPERS --------------------

def normalize_area_id(area_id):
    """
    Accept both area1 and area_1 formats.
    Return the matching key from REFERENCE_AREAS.
    """
    if not area_id:
        return None

    normalized = str(area_id).replace("_", "").lower()

    for configured_id in REFERENCE_AREAS:
        if configured_id.replace("_", "").lower() == normalized:
            return configured_id

    return None


# -------------------- REFERENCE IMAGE API --------------------

@app.route("/api/reference", methods=["GET"])
def get_reference():

    area_id = normalize_area_id(request.args.get("area_id"))

    if not area_id:
        return jsonify({
            "error": "Invalid or missing PCB area."
        }), 400

    filename = REFERENCE_AREAS[area_id]
    reference_path = REFERENCE_DIR / filename

    configured = reference_path.exists()

    return jsonify({
        "area_id": area_id,
        "configured": configured,
        "image_url": (
            f"/uploads/references/{filename}"
            if configured
            else None
        )
    })


@app.route("/api/reference", methods=["POST"])
def upload_reference():

    area_id = normalize_area_id(
        request.form.get("area_id")
    )

    file = request.files.get("reference")

    if not area_id:
        return jsonify({
            "error": "Invalid PCB area. Select one of the five areas."
        }), 400

    if not file or not file.filename:
        return jsonify({
            "error": "Select a reference image first."
        }), 400

    if not allowed_image(file.filename):
        return jsonify({
            "error": "Unsupported image format."
        }), 400

    reference_path = REFERENCE_DIR / REFERENCE_AREAS[area_id]

    try:
        import numpy as np

        image_bytes = file.read()

        image = cv2.imdecode(
            np.frombuffer(image_bytes, dtype=np.uint8),
            cv2.IMREAD_COLOR
        )

        if image is None:
            return jsonify({
                "error": "Unable to read the uploaded image."
            }), 400

        if not cv2.imwrite(str(reference_path), image):
            return jsonify({
                "error": "Could not save the reference image."
            }), 500

        image_url = (
            f"/uploads/references/{REFERENCE_AREAS[area_id]}"
        )

        return jsonify({
            "message": f"{area_id} reference uploaded successfully.",
            "area_id": area_id,
            "width": int(image.shape[1]),
            "height": int(image.shape[0]),
            "image_url": image_url,
            "url": image_url
        })

    except Exception:
        app.logger.exception("Reference image upload failed.")

        return jsonify({
            "error": "Failed to upload reference image."
        }), 500


# -------------------- AREA-SPECIFIC ROI API --------------------

@app.route("/api/rois", methods=["GET"])
def get_rois():

    area_id = normalize_area_id(
        request.args.get("area_id")
    )

    if not area_id:
        return jsonify({
            "error": "Invalid or missing PCB area."
        }), 400

    all_rois = load_rois()

    area_rois = all_rois.get(area_id, {})

    return jsonify({
        "area_id": area_id,
        "rois": area_rois
    })


@app.route("/api/rois", methods=["POST"])
def update_rois():

    area_id = normalize_area_id(
        request.args.get("area_id")
    )

    if not area_id:
        return jsonify({
            "error": "Invalid or missing PCB area."
        }), 400

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "Expected an ROI configuration object."
        }), 400

    cleaned = {}

    for name, roi in data.items():

        if not isinstance(roi, dict):
            return jsonify({
                "error": f"Invalid ROI: {name}"
            }), 400

        try:
            x = int(roi["x"])
            y = int(roi["y"])
            width = int(roi["width"])
            height = int(roi["height"])

        except (KeyError, TypeError, ValueError):
            return jsonify({
                "error": f"Invalid coordinates for ROI '{name}'."
            }), 400

        if x < 0 or y < 0 or width <= 0 or height <= 0:
            return jsonify({
                "error": f"Invalid dimensions for ROI '{name}'."
            }), 400

        cleaned[name] = {
            "x": x,
            "y": y,
            "width": width,
            "height": height
        }

    # Preserve the configurations of the other four areas.
    all_rois = load_rois()

    if not isinstance(all_rois, dict):
        all_rois = {}

    all_rois[area_id] = cleaned

    # Save all five areas together.
    save_rois(all_rois)

    return jsonify({
        "message": f"ROIs saved successfully for {area_id}.",
        "area_id": area_id,
        "rois": cleaned
    })


    

# ============================================================
# SERVE UPLOADED IMAGES
# ============================================================

@app.route("/uploads/<path:filename>")
def uploaded_file(filename):
    return send_from_directory(UPLOAD_DIR, filename)


# ============================================================
# INSPECT PCB
# IDENTITY VALIDATION MUST PASS BEFORE ROI INSPECTION
# ============================================================
@app.route("/api/inspect", methods=["POST"])
def inspect_image():

    test_paths = {}
    test_filenames = []

    try:
        # ------------------------------------------------
        # STEP 1: RECEIVE FIVE TESTING IMAGES
        # ------------------------------------------------

        for area_id in REFERENCE_AREAS:

            file = request.files.get(area_id)

            if not file or not file.filename:
                return jsonify({
                    "error": f"Testing image missing for {area_id}."
                }), 400

            if not allowed_image(file.filename):
                return jsonify({
                    "error": f"Unsupported image format for {area_id}."
                }), 400

            reference_path = (
                REFERENCE_DIR / REFERENCE_AREAS[area_id]
            )

            if not reference_path.exists():
                return jsonify({
                    "error": f"Reference image missing for {area_id}."
                }), 400

            filename = secure_filename(file.filename)

            test_path = UPLOAD_DIR / (
                f"test_{area_id}_{uuid.uuid4().hex}_{filename}"
            )

            file.save(test_path)

            test_paths[area_id] = str(test_path)
            test_filenames.append(test_path)

            read_image(test_path)

        # ------------------------------------------------
        # STEP 2: LOAD AREA-SPECIFIC ROIS
        # ------------------------------------------------

        all_rois = load_rois()

        rois_by_area = {}

        selected_rois_raw = request.form.get("selected_rois")

        if not selected_rois_raw:
            return jsonify({
                "error": "Select at least one ROI before inspection."
            }), 400

        try:
            selected_rois = json.loads(selected_rois_raw)
        except (json.JSONDecodeError, TypeError):
            return jsonify({
                "error": "Invalid selected ROI data."
            }), 400

        if (
            not isinstance(selected_rois, dict)
            or set(selected_rois) != set(REFERENCE_AREAS)
            or any(
                not isinstance(names, list)
                or not names
                or not all(
                    isinstance(name, str) and name.strip()
                    for name in names
                )
                for names in selected_rois.values()
            )
        ):
            return jsonify({
                "error": (
                    "Provide a non-empty list of selected ROIs "
                    "for each of the five areas."
                )
            }), 400

        for area_id in REFERENCE_AREAS:

            area_rois = all_rois.get(area_id, {})
            selected_names = selected_rois[area_id]

            unknown_rois = [
                name for name in selected_names
                if name not in area_rois
            ]

            if unknown_rois:
                return jsonify({
                    "error": (
                        f"Unknown ROIs in {area_id}: "
                        f"{', '.join(unknown_rois)}"
                    )
                }), 400

            rois_by_area[area_id] = {
                name: area_rois[name]
                for name in selected_names
            }

        # ------------------------------------------------
        # STEP 3: PREPARE FIVE REFERENCE PATHS
        # ------------------------------------------------

        reference_paths = {
            area_id: str(
                REFERENCE_DIR / REFERENCE_AREAS[area_id]
            )
            for area_id in REFERENCE_AREAS
        }

        # ------------------------------------------------
        # STEP 4: RUN FIVE-AREA INSPECTION
        # ------------------------------------------------

        app.logger.info(
            "Starting five-area PCB inspection."
        )

        result = logic.inspect_five_areas(
            reference_paths=reference_paths,
            test_paths=test_paths,
            rois_by_area=rois_by_area,
            output_dir=RESULT_DIR
        )

        # ------------------------------------------------
        # STEP 5: PREPARE RESPONSE
        # ------------------------------------------------

        areas_response = {}

        for area_id, area_result in result["areas"].items():

            annotated_path = area_result.get("annotated_image")

            areas_response[area_id] = {
                **area_result,
                "annotated_image": (
                    f"/results/{Path(annotated_path).name}"
                    if annotated_path
                    else None
                )
            }

        return jsonify({
            "overall_status": result["overall_status"],
            "total_areas": result["total_areas"],
            "passed_areas": result["passed_areas"],
            "failed_areas": result["failed_areas"],
            "areas": areas_response,
            "inspection_performed": True
        })

    except (ValueError, FileNotFoundError) as exc:

        return jsonify({
            "error": str(exc),
            "inspection_performed": False
        }), 400

    except Exception:

        app.logger.exception(
            "Five-area PCB inspection failed."
        )

        return jsonify({
            "error": "PCB inspection failed. Check Flask terminal.",
            "inspection_performed": False
        }), 500

    finally:

        # Remove temporary testing images.
        for path in test_filenames:
            path.unlink(missing_ok=True)

# ============================================================
# SERVE INSPECTION RESULTS
# ============================================================

@app.route("/results/<path:filename>")
def result_file(filename):
    return send_from_directory(RESULT_DIR, filename)


# ============================================================
# UPLOAD SIZE ERROR
# ============================================================

@app.errorhandler(413)
def file_too_large(_error):
    return jsonify({
        "error": (
            "Image is too large. "
            "Maximum upload size is 30 MB."
        )
    }), 413


# ============================================================
# START APPLICATION
# ============================================================

if __name__ == "__main__":
    print("PCB Inspection Platform")
    print(f"DINOv2 device: {DEVICE}")
    print(
        "PCB identity threshold: "
        f"{PCB_SIMILARITY_THRESHOLD:.2f}"
    )
    print("Open http://127.0.0.1:5000 in your browser.")

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False,
    )

