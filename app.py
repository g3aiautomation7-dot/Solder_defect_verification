# import json
# import uuid
# from pathlib import Path

# import cv2
# from flask import (
#     Flask,
#     jsonify,
#     render_template,
#     request,
#     send_from_directory,
# )
# from werkzeug.utils import secure_filename

# import logic
# from pcb_identity import (
#     DEVICE,
#     cosine_similarity,
#     extract_embedding,
# )


# # ============================================================
# # CONFIGURATION
# # ============================================================

# BASE_DIR = Path(__file__).resolve().parent
# ROI_FILE = BASE_DIR / "rois.json"
# UPLOAD_DIR = BASE_DIR / "uploads"
# RESULT_DIR = BASE_DIR / "inspection_results"

# UPLOAD_DIR.mkdir(exist_ok=True)
# RESULT_DIR.mkdir(exist_ok=True)

# app = Flask(__name__)
# app.config["MAX_CONTENT_LENGTH"] = 30 * 1024 * 1024

# ALLOWED_EXTENSIONS = {
#     ".jpg", ".jpeg", ".png", ".bmp", ".webp"
# }

# # Initial threshold: calibrate using real PCB images.
# PCB_SIMILARITY_THRESHOLD = 0.90

# # Cache the reference embedding to avoid recomputing it
# # for every inspection request.
# _reference_embedding_cache = {
#     "path": None,
#     "mtime_ns": None,
#     "embedding": None,
# }


# # ============================================================
# # PCB IDENTITY VALIDATION
# # ============================================================

# def get_reference_embedding(reference_path):
#     """Get a cached embedding for the current reference image."""

#     reference_path = Path(reference_path).resolve()
#     modified_time = reference_path.stat().st_mtime_ns

#     cache = _reference_embedding_cache

#     if (
#         cache["path"] == str(reference_path)
#         and cache["mtime_ns"] == modified_time
#         and cache["embedding"] is not None
#     ):
#         return cache["embedding"]

#     embedding = extract_embedding(reference_path)

#     cache["path"] = str(reference_path)
#     cache["mtime_ns"] = modified_time
#     cache["embedding"] = embedding

#     return embedding


# def validate_pcb_identity(reference_path, test_path):
#     """
#     Compare the uploaded PCB with the configured reference PCB.

#     Returns the identity decision and similarity score.
#     """

#     reference_embedding = get_reference_embedding(reference_path)
#     test_embedding = extract_embedding(test_path)

#     similarity = cosine_similarity(
#         reference_embedding,
#         test_embedding,
#     )

#     is_match = similarity >= PCB_SIMILARITY_THRESHOLD

#     return {
#         "is_match": is_match,
#         "similarity": round(similarity, 4),
#         "similarity_percent": round(similarity * 100, 2),
#         "threshold": PCB_SIMILARITY_THRESHOLD,
#         "status": "MATCH" if is_match else "MISMATCH",
#     }


# # ============================================================
# # ROI CONFIGURATION
# # ============================================================

# def load_rois():
#     if not ROI_FILE.exists():
#         return {}

#     try:
#         with ROI_FILE.open("r", encoding="utf-8") as file:
#             data = json.load(file)

#         return data if isinstance(data, dict) else {}

#     except (json.JSONDecodeError, OSError):
#         return {}


# def save_rois(rois):
#     with ROI_FILE.open("w", encoding="utf-8") as file:
#         json.dump(rois, file, indent=4)


# def allowed_image(filename):
#     return Path(filename).suffix.lower() in ALLOWED_EXTENSIONS


# def read_image(path):
#     image = cv2.imread(str(path))

#     if image is None:
#         raise ValueError("Unable to read the image.")

#     return image


# # ============================================================
# # HOME
# # ============================================================

# @app.route("/")
# def home():
#     return render_template("index.html")


# # ============================================================
# # GET ROIS
# # ============================================================

# @app.route("/api/rois", methods=["GET"])
# def get_rois():
#     return jsonify(load_rois())


# # ============================================================
# # SAVE ROIS
# # ============================================================

# @app.route("/api/rois", methods=["POST"])
# def update_rois():
#     data = request.get_json(silent=True)

#     if not isinstance(data, dict):
#         return jsonify({
#             "error": "Expected a JSON object of named ROIs."
#         }), 400

#     cleaned = {}

#     for name, roi in data.items():
#         name = str(name).strip()

#         if not name or not isinstance(roi, dict):
#             return jsonify({
#                 "error": "Every ROI needs a name and coordinates."
#             }), 400

#         try:
#             x = int(roi["x"])
#             y = int(roi["y"])
#             width = int(roi["width"])
#             height = int(roi["height"])

#         except (KeyError, TypeError, ValueError):
#             return jsonify({
#                 "error": f"Invalid coordinates for ROI '{name}'."
#             }), 400

#         if x < 0 or y < 0 or width <= 0 or height <= 0:
#             return jsonify({
#                 "error": f"Invalid dimensions for ROI '{name}'."
#             }), 400

#         cleaned[name] = {
#             "x": x,
#             "y": y,
#             "width": width,
#             "height": height,
#         }

#     save_rois(cleaned)

#     return jsonify({
#         "message": "ROIs saved successfully.",
#         "rois": cleaned,
#     })


# # ============================================================
# # GET SAVED REFERENCE PCB
# # ============================================================

# @app.route("/api/reference", methods=["GET"])
# def get_reference():
#     reference_path = UPLOAD_DIR / "reference_image.jpg"

#     if not reference_path.exists():
#         return jsonify({
#             "image_url": None,
#             "message": "No reference image configured."
#         })

#     return jsonify({
#         "image_url": "/uploads/reference_image.jpg",
#         "message": "Reference image loaded.",
#     })



# # ============================================================
# # UPLOAD REFERENCE PCB
# # ============================================================

# @app.route("/api/reference", methods=["POST"])
# def upload_reference():
#     # file = request.files.get("image")
#     file = request.files.get("reference")

#     if not file or not file.filename:
#         return jsonify({
#             "error": "Select a reference image first."
#         }), 400

#     if not allowed_image(file.filename):
#         return jsonify({
#             "error": "Unsupported image format."
#         }), 400

#     filename = (
#         f"reference_{uuid.uuid4().hex}"
#         f"{Path(file.filename).suffix.lower()}"
#     )

#     path = UPLOAD_DIR / filename
#     file.save(path)

#     try:
#         image = read_image(path)

#         # Preserve existing reference-image behavior.
#         reference_path = UPLOAD_DIR / "reference_image.jpg"

#         if not cv2.imwrite(str(reference_path), image):
#             return jsonify({
#                 "error": "Could not save the reference image."
#             }), 500

#         # Clear the cache whenever the reference is replaced.
#         _reference_embedding_cache["path"] = None
#         _reference_embedding_cache["mtime_ns"] = None
#         _reference_embedding_cache["embedding"] = None

#         return jsonify({
#             "message": "Reference image uploaded.",
#             "width": int(image.shape[1]),
#             "height": int(image.shape[0]),
#             "url": "/uploads/reference_image.jpg",
#         })

#     except ValueError as exc:
#         return jsonify({"error": str(exc)}), 400

#     finally:
#         path.unlink(missing_ok=True)


# # ============================================================
# # SERVE UPLOADED IMAGES
# # ============================================================

# @app.route("/uploads/<path:filename>")
# def uploaded_file(filename):
#     return send_from_directory(UPLOAD_DIR, filename)


# # ============================================================
# # INSPECT PCB
# # IDENTITY VALIDATION MUST PASS BEFORE ROI INSPECTION
# # ============================================================

# @app.route("/api/inspect", methods=["POST"])
# def inspect_image():
#     file = request.files.get("image")

#     if not file or not file.filename:
#         return jsonify({
#             "error": "Select an image to inspect."
#         }), 400

#     if not allowed_image(file.filename):
#         return jsonify({
#             "error": "Unsupported image format."
#         }), 400

#     reference_path = UPLOAD_DIR / "reference_image.jpg"

#     if not reference_path.exists():
#         return jsonify({
#             "error": "Upload a reference PCB image first."
#         }), 400

#     test_name = secure_filename(file.filename)

#     test_path = UPLOAD_DIR / (
#         f"test_{uuid.uuid4().hex}_{test_name}"
#     )

#     file.save(test_path)

#     try:
#         # ----------------------------------------------------
#         # STEP 1: Verify that the uploaded file is a valid image
#         # ----------------------------------------------------
#         read_image(test_path)

#         # ----------------------------------------------------
#         # STEP 2: Validate PCB identity using DINOv2
#         # ----------------------------------------------------
#         app.logger.info(
#             "Starting PCB identity validation."
#         )

#         identity = validate_pcb_identity(
#             reference_path=reference_path,
#             test_path=test_path,
#         )

#         app.logger.info(
#             "PCB identity: %s | Similarity: %.2f%%",
#             identity["status"],
#             identity["similarity_percent"],
#         )

#         # ----------------------------------------------------
#         # STEP 3: BLOCK ROI INSPECTION IF IDENTITY FAILS
#         # ----------------------------------------------------
#         if not identity["is_match"]:
#             return jsonify({
#                 "error": (
#                     "PCB identity validation failed. "
#                     "The uploaded image does not sufficiently "
#                     "match the reference PCB. ROI inspection "
#                     "was not performed."
#                 ),
#                 "validation": {
#                     "status": identity["status"],
#                     "similarity": identity["similarity"],
#                     "similarity_percent": (
#                         identity["similarity_percent"]
#                     ),
#                     "threshold": identity["threshold"],
#                 },
#                 "inspection_performed": False,
#             }), 422

#         # ----------------------------------------------------
#         # STEP 4: Identity passed. Now check ROI configuration.
#         # ----------------------------------------------------
#         rois = load_rois()

#         if not rois:
#             return jsonify({
#                 "error": (
#                     "PCB identity validated successfully, "
#                     "but no ROIs are configured. "
#                     "Create and save at least one ROI first."
#                 ),
#                 "validation": {
#                     "status": identity["status"],
#                     "similarity": identity["similarity"],
#                     "similarity_percent": (
#                         identity["similarity_percent"]
#                     ),
#                     "threshold": identity["threshold"],
#                 },
#                 "inspection_performed": False,
#             }), 400

#         # ----------------------------------------------------
#         # STEP 5: Run existing ROI inspection ONLY after match
#         # ----------------------------------------------------
#         result_filename = (
#             f"result_{uuid.uuid4().hex}.png"
#         )
#         result_path = RESULT_DIR / result_filename

#         app.logger.info(
#             "PCB identity passed. Starting ROI inspection."
#         )

#         result = logic.inspect_images(
#             reference_path=reference_path,
#             test_path=test_path,
#             rois=rois,
#             output_path=result_path,
#         )

#         # ----------------------------------------------------
#         # STEP 6: Return inspection results and identity score
#         # ----------------------------------------------------
#         return jsonify({
#             "overall_status": result["overall_status"],
#             "results": result["results"],
#             "annotated_image": f"/results/{result_filename}",
#             "reference_size": result["reference_size"],
#             "validation": {
#                 "status": identity["status"],
#                 "similarity": identity["similarity"],
#                 "similarity_percent": (
#                     identity["similarity_percent"]
#                 ),
#                 "threshold": identity["threshold"],
#             },
#             "inspection_performed": True,
#         })

#     except (ValueError, FileNotFoundError) as exc:
#         return jsonify({"error": str(exc)}), 400

#     except Exception:
#         app.logger.exception(
#             "PCB validation or inspection failed."
#         )

#         return jsonify({
#             "error": (
#                 "PCB validation or inspection failed. "
#                 "Check the Flask terminal."
#             ),
#             "inspection_performed": False,
#         }), 500

#     finally:
#         # Remove the temporary uploaded test image.
#         test_path.unlink(missing_ok=True)


# # ============================================================
# # SERVE INSPECTION RESULTS
# # ============================================================

# @app.route("/results/<path:filename>")
# def result_file(filename):
#     return send_from_directory(RESULT_DIR, filename)


# # ============================================================
# # UPLOAD SIZE ERROR
# # ============================================================

# @app.errorhandler(413)
# def file_too_large(_error):
#     return jsonify({
#         "error": (
#             "Image is too large. "
#             "Maximum upload size is 30 MB."
#         )
#     }), 413


# # ============================================================
# # START APPLICATION
# # ============================================================

# if __name__ == "__main__":
#     print("PCB Inspection Platform")
#     print(f"DINOv2 device: {DEVICE}")
#     print(
#         "PCB identity threshold: "
#         f"{PCB_SIMILARITY_THRESHOLD:.2f}"
#     )
#     print("Open http://127.0.0.1:5000 in your browser.")

#     app.run(
#         host="127.0.0.1",
#         port=5000,
#         debug=False,
#     )



import json
import uuid
from pathlib import Path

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


# ============================================================
# CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent
ROI_FILE = BASE_DIR / "rois.json"
UPLOAD_DIR = BASE_DIR / "uploads"
RESULT_DIR = BASE_DIR / "inspection_results"

UPLOAD_DIR.mkdir(exist_ok=True)
RESULT_DIR.mkdir(exist_ok=True)

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 30 * 1024 * 1024

ALLOWED_EXTENSIONS = {
    ".jpg", ".jpeg", ".png", ".bmp", ".webp"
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

@app.route("/api/rois", methods=["GET"])
def get_rois():
    return jsonify(load_rois())


# ============================================================
# SAVE ROIS
# ============================================================

@app.route("/api/rois", methods=["POST"])
def update_rois():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "Expected a JSON object of named ROIs."
        }), 400

    cleaned = {}

    for name, roi in data.items():
        name = str(name).strip()

        if not name or not isinstance(roi, dict):
            return jsonify({
                "error": "Every ROI needs a name and coordinates."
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
            "height": height,
        }

    save_rois(cleaned)

    return jsonify({
        "message": "ROIs saved successfully.",
        "rois": cleaned,
    })


# ============================================================
# GET SAVED REFERENCE PCB
# ============================================================

@app.route("/api/reference", methods=["GET"])
def get_reference():
    reference_path = UPLOAD_DIR / "reference_image.jpg"

    if not reference_path.exists():
        return jsonify({
            "image_url": None,
            "message": "No reference image configured."
        })

    return jsonify({
        "image_url": "/uploads/reference_image.jpg",
        "message": "Reference image loaded.",
    })



# ============================================================
# UPLOAD REFERENCE PCB
# ============================================================

@app.route("/api/reference", methods=["POST"])
def upload_reference():
    # file = request.files.get("image")
    file = request.files.get("reference")

    if not file or not file.filename:
        return jsonify({
            "error": "Select a reference image first."
        }), 400

    if not allowed_image(file.filename):
        return jsonify({
            "error": "Unsupported image format."
        }), 400

    filename = (
        f"reference_{uuid.uuid4().hex}"
        f"{Path(file.filename).suffix.lower()}"
    )

    path = UPLOAD_DIR / filename
    file.save(path)

    try:
        image = read_image(path)

        # Preserve existing reference-image behavior.
        reference_path = UPLOAD_DIR / "reference_image.jpg"

        if not cv2.imwrite(str(reference_path), image):
            return jsonify({
                "error": "Could not save the reference image."
            }), 500

        # Clear the cache whenever the reference is replaced.
        _reference_embedding_cache["path"] = None
        _reference_embedding_cache["mtime_ns"] = None
        _reference_embedding_cache["embedding"] = None

        return jsonify({
            "message": "Reference image uploaded.",
            "width": int(image.shape[1]),
            "height": int(image.shape[0]),
            "url": "/uploads/reference_image.jpg",
        })

    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400

    finally:
        path.unlink(missing_ok=True)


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
    file = request.files.get("image")

    if not file or not file.filename:
        return jsonify({
            "error": "Select an image to inspect."
        }), 400

    if not allowed_image(file.filename):
        return jsonify({
            "error": "Unsupported image format."
        }), 400

    reference_path = UPLOAD_DIR / "reference_image.jpg"

    if not reference_path.exists():
        return jsonify({
            "error": "Upload a reference PCB image first."
        }), 400

    test_name = secure_filename(file.filename)

    test_path = UPLOAD_DIR / (
        f"test_{uuid.uuid4().hex}_{test_name}"
    )

    file.save(test_path)

    try:
        # ----------------------------------------------------
        # STEP 1: Verify that the uploaded file is a valid image
        # ----------------------------------------------------
        read_image(test_path)

        # ----------------------------------------------------
        # STEP 2: Validate PCB identity using DINOv2
        # ----------------------------------------------------
        app.logger.info(
            "Starting PCB identity validation."
        )

        identity = validate_pcb_identity(
            reference_path=reference_path,
            test_path=test_path,
        )

        app.logger.info(
            "PCB identity: %s | Similarity: %.2f%%",
            identity["status"],
            identity["similarity_percent"],
        )

        # ----------------------------------------------------
        # STEP 3: BLOCK ROI INSPECTION IF IDENTITY FAILS
        # ----------------------------------------------------
        if not identity["is_match"]:
            return jsonify({
                "error": (
                    "PCB identity validation failed. "
                    "The uploaded image does not sufficiently "
                    "match the reference PCB. ROI inspection "
                    "was not performed."
                ),
                "validation": {
                    "status": identity["status"],
                    "similarity": identity["similarity"],
                    "similarity_percent": (
                        identity["similarity_percent"]
                    ),
                    "threshold": identity["threshold"],
                },
                "inspection_performed": False,
            }), 422

        # ----------------------------------------------------
        # STEP 4: Identity passed. Now check ROI configuration.
        # ----------------------------------------------------
        
        rois = load_rois()

        if not rois:
            return jsonify({
                "error": (
                    "PCB identity validated successfully, "
                    "but no ROIs are configured. "
                    "Create and save at least one ROI first."
                ),
                "inspection_performed": False,
            }), 400

        # Get the ROI names selected in the inspection UI.
        selected_rois_raw = request.form.get("selected_rois")

        if not selected_rois_raw:
            return jsonify({
                "error": "Select at least one ROI before inspection.",
                "inspection_performed": False,
            }), 400

        try:
            selected_roi_names = json.loads(selected_rois_raw)
        except (json.JSONDecodeError, TypeError):
            return jsonify({
                "error": "Invalid selected ROI data.",
                "inspection_performed": False,
            }), 400

        if (
            not isinstance(selected_roi_names, list)
            or not selected_roi_names
            or not all(
                isinstance(name, str) and name.strip()
                for name in selected_roi_names
            )
        ):
            return jsonify({
                "error": "Select at least one valid ROI.",
                "inspection_performed": False,
            }), 400

        # Reject names that do not exist in the saved configuration.
        unknown_rois = [
            name for name in selected_roi_names
            if name not in rois
        ]

        if unknown_rois:
            return jsonify({
                "error": (
                    "Some selected ROIs do not exist in the saved "
                    f"configuration: {', '.join(unknown_rois)}"
                ),
                "inspection_performed": False,
            }), 400

        # Keep only the ROIs selected by the user.
        selected_rois = {
            name: rois[name]
            for name in selected_roi_names
        }


        # ----------------------------------------------------
        # STEP 5: Run existing ROI inspection ONLY after match
        # ----------------------------------------------------
        result_filename = (
            f"result_{uuid.uuid4().hex}.png"
        )
        result_path = RESULT_DIR / result_filename

        app.logger.info(
            "PCB identity passed. Starting ROI inspection."
        )

        result = logic.inspect_images(
            reference_path=reference_path,
            test_path=test_path,
            rois=selected_rois,
            output_path=result_path,
        )

        # ----------------------------------------------------
        # STEP 6: Return inspection results and identity score
        # ----------------------------------------------------
        return jsonify({
            "overall_status": result["overall_status"],
            "results": result["results"],
            "annotated_image": f"/results/{result_filename}",
            "reference_size": result["reference_size"],
            "validation": {
                "status": identity["status"],
                "similarity": identity["similarity"],
                "similarity_percent": (
                    identity["similarity_percent"]
                ),
                "threshold": identity["threshold"],
            },
            "inspection_performed": True,
        })

    except (ValueError, FileNotFoundError) as exc:
        return jsonify({"error": str(exc)}), 400

    except Exception:
        app.logger.exception(
            "PCB validation or inspection failed."
        )

        return jsonify({
            "error": (
                "PCB validation or inspection failed. "
                "Check the Flask terminal."
            ),
            "inspection_performed": False,
        }), 500

    finally:
        # Remove the temporary uploaded test image.
        test_path.unlink(missing_ok=True)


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

