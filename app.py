import warnings

warnings.filterwarnings(
    "ignore",
    message=r"xFormers is not available.*",
    category=UserWarning
)

import json
import os
import uuid
from pathlib import Path
import sys
import time
import signal
import cv2
import numpy as np
from flask import (
    Flask,
    jsonify,
    render_template,
    request,
    send_from_directory,
    redirect,
    url_for,
    session,
)

from datetime import timedelta

from flask_jwt_extended import (
    JWTManager,
    create_access_token,
    jwt_required,
    get_jwt_identity,
    set_access_cookies,
    unset_jwt_cookies,
    verify_jwt_in_request,
)
from flask_jwt_extended.exceptions import JWTExtendedException

from Authentication import auth_manager
from werkzeug.utils import secure_filename
from werkzeug.serving import make_server

import logic
from pcb_identity import (
    DEVICE,
    cosine_similarity,
    extract_embedding,
)

from windows_hotkey import (
    register_super_admin_hotkey,
    super_admin_hotkey_event
)

from Pms import pms_json_manager
from audit_logger import log_inspection_async

from Pms.pms_json_manager import build_report_store, parse_sticker
from Pms.pms_mqtt import pms_mqtt
import threading
import webbrowser

# ---------------- APPLICATION PATHS ----------------

if getattr(sys, "frozen", False):
    APP_DIR = Path(sys.executable).resolve().parent
    RESOURCE_DIR = Path(sys._MEIPASS)
else:
    APP_DIR = Path(__file__).resolve().parent
    RESOURCE_DIR = APP_DIR

BASE_DIR = APP_DIR

# Bundled resources
TEMPLATE_DIR = RESOURCE_DIR / "templates"
STATIC_DIR = RESOURCE_DIR / "static"

# Runtime resources
ROI_FILE = RESOURCE_DIR / "rois.json"
ACTIVE_ROI_FILE = RESOURCE_DIR / "active_rois.json"

UPLOAD_DIR = RESOURCE_DIR / "uploads"
REFERENCE_DIR = UPLOAD_DIR / "references"

# Use RAM disk (/dev/shm) on Linux/Raspberry Pi when available to avoid SD card wear/latency
_shm_dir = Path("/dev/shm")
if sys.platform.startswith("linux") and _shm_dir.is_dir() and os.access(_shm_dir, os.W_OK):
    RESULT_DIR = _shm_dir / "pcb_vision_results"
else:
    RESULT_DIR = RESOURCE_DIR / "inspection_results"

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


@app.after_request
def add_security_headers(response):
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"

    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; "
        "script-src 'self'; "
        "style-src 'self' 'unsafe-inline'; "
        "img-src 'self' data: blob:; "
        "font-src 'self' data:; "
        "connect-src 'self'; "
        "object-src 'none'; "
        "base-uri 'self'; "
        "form-action 'self'; "
        "frame-ancestors 'none'"
    )

    return response


http_server = None

import secrets
app.config["SECRET_KEY"] = auth_manager.get_or_create_secret_key()

# Force a fresh login whenever the application process starts.
# JWT configuration
app.config["JWT_SECRET_KEY"] = secrets.token_hex(32)

app.config["JWT_TOKEN_LOCATION"] = ["cookies"]
app.config["JWT_ACCESS_COOKIE_NAME"] = "solder_access_token"
app.config["JWT_COOKIE_SECURE"] = False
app.config["JWT_COOKIE_HTTPONLY"] = True
app.config["JWT_COOKIE_SAMESITE"] = "Lax"

app.config["JWT_COOKIE_CSRF_PROTECT"] = True
app.config["JWT_CSRF_IN_COOKIES"] = True

app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(hours=8)

jwt = JWTManager(app)


# HANDLE INVALID JWT TOKENS
@jwt.invalid_token_loader
def handle_invalid_jwt(error):

    app.logger.warning("Invalid Admin JWT: %s", error)

    if request.path.startswith("/api/"):
        response = jsonify({
            "success": False,
            "message": "Admin session expired or invalid. Please log in again."
        })
        response.status_code = 401
    else:
        response = redirect(url_for("login"))

    unset_jwt_cookies(response)

    return response


app.config["MAX_CONTENT_LENGTH"] = 150 * 1024 * 1024


# GLOBAL ADMIN AUTHENTICATION PROTECTION
@app.before_request
def require_admin_login():
    # TEMPORARILY DISABLED: Admin authentication
    return None

    # Existing authentication code below...

    public_endpoints = {
        "login",
        "logout",
        "static",
        "super_admin_unlock",
        "super_admin_hotkey_status"
    }

    if request.endpoint is None:
        return None

    # Public endpoints are accessible without authentication.
    if request.endpoint in public_endpoints:
        return None

    # Enforce system lock across all protected routes.
    lock_status = auth_manager.get_lockout_status()

    if lock_status["locked"]:

        if request.path.startswith("/api/"):

            response = jsonify({
                "success": False,
                "message": (
                    "System permanently locked. Super Admin "
                    "authorization is required."
                    if lock_status["lock_type"] == "permanent"
                    else "System temporarily locked. Please try again later."
                )
            })

            unset_jwt_cookies(response)

            return response, 423

        response = redirect(url_for("login"))

        unset_jwt_cookies(response)

        return response

    # Normal JWT authentication.
    try:
        verify_jwt_in_request()
        return None

    except JWTExtendedException as e:

        app.logger.error(
            "[AUTH DEBUG] JWT verification failed: %s",
            str(e)
        )

        if request.path.startswith("/api/"):

            response = jsonify({
                "success": False,
                "message": "Admin authentication required."
            })

            unset_jwt_cookies(response)

            return response, 401

        response = redirect(url_for("login"))

        unset_jwt_cookies(response)

        return response


# AUTHENTICATION CONFIGURATION
# Session cookie security
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

# Initialize JSON authentication storage
auth_manager.initialize_database()

# PMS AUTHORIZATION STATE
PMS_STATE_LOCK = threading.Lock()
PMS_VALIDATION_LOCK = threading.Lock()

PMS_STATE = {
    "authorized": False,
    "device_serial_no": None,
    "apo_number_id": None,
    "message": "PMS validation not performed.",
}

ALLOWED_EXTENSIONS = {
    ".jpg", ".jpeg", ".png", ".bmp", ".webp"
}

REFERENCE_AREAS = {
    f"area_{i}": f"area_{i}.jpg"
    for i in range(1, 3)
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


# PCB IDENTITY VALIDATION
def get_reference_embedding(reference_path):
    """Get a cached embedding for the current reference image."""

    reference_path = Path(reference_path).resolve()
    modified_time = reference_path.stat().st_mtime_ns

    cache = _reference_embedding_cache

    if(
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

# ROI CONFIGURATION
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

def load_active_rois():
    if not ACTIVE_ROI_FILE.exists():
        return {
            area_id: []
            for area_id in REFERENCE_AREAS
        }

    try:
        with ACTIVE_ROI_FILE.open("r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, dict):
            data = {}

        return {
            area_id: (      
                data.get(area_id, [])
                if isinstance(data.get(area_id, []), list)
                else []
            )
            for area_id in REFERENCE_AREAS
        }

    except (json.JSONDecodeError, OSError):
        return {
            area_id: []
            for area_id in REFERENCE_AREAS
        }


def save_active_rois(active_rois):
    with ACTIVE_ROI_FILE.open("w", encoding="utf-8") as file:
        json.dump(active_rois, file, indent=4)


def allowed_image(filename):
    return Path(filename).suffix.lower() in ALLOWED_EXTENSIONS


_reference_image_cache = {}
_reference_image_cache_lock = threading.Lock()


def get_cached_reference_image(reference_path):
    """Return a cached decoded OpenCV reference image, reloading only if modified."""
    resolved = Path(reference_path).resolve()
    mtime_ns = resolved.stat().st_mtime_ns
    key = str(resolved)

    with _reference_image_cache_lock:
        cached = _reference_image_cache.get(key)
        if cached and cached["mtime_ns"] == mtime_ns:
            return cached["image"]

    image = read_image(resolved)
    with _reference_image_cache_lock:
        _reference_image_cache[key] = {
            "mtime_ns": mtime_ns,
            "image": image,
        }
    return image


def read_image(path):
    image = cv2.imread(str(path))

    if image is None:
        raise ValueError("Unable to read the image.")

    return image


def decode_uploaded_image(file_storage):
    """Decode an uploaded image directly in RAM without temporary disk I/O."""
    raw = file_storage.read()
    if not raw:
        raise ValueError("Uploaded image file is empty.")

    buf = np.frombuffer(raw, dtype=np.uint8)
    image = cv2.imdecode(buf, cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError("Unable to decode the uploaded image.")

    return image

# ADMIN JWT AUTHENTICATION
@app.route("/login", methods=["GET", "POST"])
def login():

    error = None
    lock_status = auth_manager.get_lockout_status()

    if request.method == "POST":

        # Check whether the system is locked.
        if lock_status["locked"]:

            if lock_status["lock_type"] == "permanent":
                error = (
                    "System permanently locked. "
                    "Super Admin authorization is required."
                )
            else:
                error = (
                    "Too many failed attempts. Please try again after "
                    f"{lock_status['remaining_seconds']} seconds."
                )

            return render_template(
                "login.html",
                error=error,
                lock_status=lock_status
            )

        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if auth_manager.verify_credentials(username, password):

            access_token = create_access_token(
                identity="Admin"
            )

            response = redirect(url_for("home"))

            set_access_cookies(
                response,
                access_token
            )

            app.logger.info("Admin JWT login successful.")

            return response

        # Record failed login attempt.
        lock_status = auth_manager.record_failed_login()

        app.logger.warning("Failed Admin login attempt.")

        if lock_status["lock_type"] == "permanent":
            error = (
                "System permanently locked. "
                "Super Admin authorization is required."
            )

        elif lock_status["lock_type"] == "temporary":
            error = (
                "Three failed login attempts. "
                "System locked for 15 minutes."
            )

        else:
            error = "Invalid Admin credentials."

    return render_template(
        "login.html",
        error=error,
        lock_status=lock_status
    )


# SUPER ADMIN SYSTEM UNLOCK
@app.route("/api/super-admin-unlock", methods=["POST"])
def super_admin_unlock():

    data = request.get_json(silent=True) or {}
    password = data.get("password", "")

    if not isinstance(password, str) or not password:
        return jsonify({
            "success": False,
            "message": "Super Admin password is required."
        }), 400

    lock_status = auth_manager.get_lockout_status()

    if not lock_status["locked"]:
        return jsonify({
            "success": False,
            "message": "System is not locked."
        }), 400

    if lock_status["lock_type"] != "permanent":
        return jsonify({
            "success": False,
            "message": "Super Admin unlock is available only during permanent lock."
        }), 403

    if not auth_manager.verify_admin(password):
        app.logger.warning(
            "Failed Super Admin system unlock attempt."
        )

        return jsonify({
            "success": False,
            "message": "Invalid Super Admin password."
        }), 401

    auth_manager.unlock_system()

    app.logger.info(
        "System successfully unlocked by Super Admin."
    )

    return jsonify({
        "success": True,
        "message": "System unlocked successfully."
    }), 200

# SUPER ADMIN GLOBAL HOTKEY STATUS
@app.route("/api/super-admin-hotkey-status", methods=["GET"])
def super_admin_hotkey_status():

    # Consume the shortcut event.
    hotkey_pressed = super_admin_hotkey_event.is_set()
    super_admin_hotkey_event.clear()

    lock_status = auth_manager.get_lockout_status()

    return jsonify({
        "hotkey_pressed": (
            hotkey_pressed
            and lock_status["lock_type"] == "permanent"
        )
    })




@app.route("/logout", methods=["GET"])
def logout():

    response = redirect(url_for("login"))

    unset_jwt_cookies(response)

    app.logger.info("Admin JWT logout successful.")

    return response

# HOME
@app.route("/")
def home():
    return render_template("index.html")

# GET ROIS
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
            "error": "Invalid PCB area. Select one of the two areas."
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

    # Preserve the configurations of the other area.
    all_rois = load_rois()

    if not isinstance(all_rois, dict):
        all_rois = {}

    all_rois[area_id] = cleaned

    # Save all both areas together.
    save_rois(all_rois)

    return jsonify({
        "message": f"ROIs saved successfully for {area_id}.",
        "area_id": area_id,
        "rois": cleaned
    })

# -------------------- ACTIVE ROI API --------------------

@app.route("/api/active-rois", methods=["GET"])
def get_active_rois():

    area_id = normalize_area_id(
        request.args.get("area_id")
    )

    if not area_id:
        return jsonify({
            "error": "Invalid or missing PCB area."
        }), 400

    active_rois = load_active_rois()

    return jsonify({
        "area_id": area_id,
        "active_rois": active_rois.get(area_id, [])
    })


@app.route("/api/active-rois", methods=["POST"])
def update_active_rois():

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
            "error": "Expected an active ROI configuration."
        }), 400

    names = data.get("active_rois")

    if (
        not isinstance(names, list)
        or not all(
            isinstance(name, str) and name.strip()
            for name in names
        )
    ):
        return jsonify({
            "error": "Invalid active ROI list."
        }), 400

    # Confirm that every activated ROI exists in this PCB area.
    area_rois = load_rois().get(area_id, {})

    unknown_rois = [
        name for name in names
        if name not in area_rois
    ]

    if unknown_rois:
        return jsonify({
            "error": (
                "Unknown ROIs: "
                + ", ".join(unknown_rois)
            )
        }), 400

    # Remove duplicates while preserving order.
    names = list(dict.fromkeys(names))

    active_rois = load_active_rois()
    active_rois[area_id] = names

    save_active_rois(active_rois)

    return jsonify({
        "message": f"Active ROIs saved for {area_id}.",
        "area_id": area_id,
        "active_rois": names
    })

# SERVE UPLOADED IMAGES
@app.route("/uploads/<path:filename>")
def uploaded_file(filename):
    return send_from_directory(UPLOAD_DIR, filename)


# PMS STARTUP VALIDATION
@app.route("/api/pms/startup", methods=["POST"])
def pms_startup():

    data = request.get_json(silent=True) or {}

    qr_code = str(data.get("qr_code", "")).strip()

    if not qr_code:
        return jsonify({
            "success": False,
            "authorized": False,
            "message": "QR code is required."
        }), 400

    # Prevent simultaneous validation requests.
    if not PMS_VALIDATION_LOCK.acquire(blocking=False):
        return jsonify({
            "success": False,
            "authorized": False,
            "message": "Another PMS validation is already running."
        }), 409

    try:

        # Revoke any previous authorization.
        with PMS_STATE_LOCK:
            PMS_STATE.update({
                "authorized": False,
                "device_serial_no": None,
                "apo_number_id": None,
                "message": "PMS validation in progress."
            })

        device_serial_no = parse_sticker(qr_code)

        # Generate or retrieve the persistent APO Number ID.
        apo_number_id = pms_json_manager.get_or_create_apo_number_id(
            device_serial_no
        )
        # Perform PMS startup validations.
        result = pms_mqtt.run_startup_validation(
            device_serial_no=device_serial_no,
            apo_number_id=apo_number_id
        )

        if not result.get("success"):
            raise RuntimeError(
                result.get("message", "PMS validation failed.")
            )

        # Authorize inspection only after successful validation.
        with PMS_STATE_LOCK:
            PMS_STATE.update({
                "authorized": True,
                "device_serial_no": device_serial_no,
                "apo_number_id": apo_number_id,
                "message": result.get("message", "PMS validation successful.")
            })

        return jsonify({
            "success": True,
            "authorized": True,
            "device_serial_no": device_serial_no,
            "apo_number_id": apo_number_id,
            "message": result.get("message"),
        })

    except Exception as exc:

        with PMS_STATE_LOCK:
            PMS_STATE.update({
                "authorized": False,
                "device_serial_no": None,
                "apo_number_id": None,
                "message": str(exc)
            })

        app.logger.exception("PMS startup validation failed.")

        return jsonify({
            "success": False,
            "authorized": False,
            "message": str(exc)
        }), 400

    finally:
        PMS_VALIDATION_LOCK.release()



@app.route("/api/pms/status", methods=["GET"])
def pms_status():

    try:
        connection = pms_mqtt.get_connection_status()
    except Exception as exc:
        app.logger.exception("Could not read PMS MQTT connection status.")
        connection = {
            "connected": False,
            "status": "disconnected",
            "subscribed": False,
            "error": str(exc),
        }

    with PMS_STATE_LOCK:
        state = {
            "authorized": PMS_STATE["authorized"],
            "device_serial_no": PMS_STATE["device_serial_no"],
            "apo_number_id": PMS_STATE["apo_number_id"],
            "message": PMS_STATE["message"],
        }

    state.update({
        "connected": bool(connection.get("connected", False)),
        "connection_status": connection.get("status", "disconnected"),
        "connection": connection,
    })
    return jsonify(state)


# PRODUCTION SETTINGS APIs
@app.route("/api/settings/login", methods=["POST"])
def settings_login():
    data = request.get_json(silent=True) or {}
    password = str(data.get("password", ""))

    if not auth_manager.verify_credentials("Admin", password):
        return jsonify({
            "success": False,
            "message": "Incorrect password."
        }), 401

    return jsonify({
        "success": True,
        "message": "Settings authentication successful."
    })


@app.route("/api/settings", methods=["GET"])
def get_production_settings():
    try:
        config = pms_json_manager.load_or_create_config()

        return jsonify({
            "success": True,
            "production_line": str(
                config.get("plcJigProductionLineNo", "")
            ),
            "gti_version": str(
                config.get("slaveVersionNo", "")
            )
        })

    except Exception as exc:
        app.logger.exception("Could not load production settings.")
        return jsonify({
            "success": False,
            "message": str(exc)
        }), 500


@app.route("/api/settings/update", methods=["POST"])
def update_production_settings():
    data = request.get_json(silent=True) or {}

    password = str(data.get("password", ""))
    setting = str(data.get("setting", "")).strip()
    value = str(data.get("value", "")).strip()

    if not auth_manager.verify_credentials("Admin", password):
        return jsonify({
            "success": False,
            "message": "Settings authentication required."
        }), 401

    allowed_settings = {
        "production_line": "plcJigProductionLineNo",
        "gti_version": "slaveVersionNo"
    }

    if setting not in allowed_settings:
        return jsonify({
            "success": False,
            "message": "Invalid setting selected."
        }), 400

    if not value:
        return jsonify({
            "success": False,
            "message": "Value cannot be empty."
        }), 400

    try:
        config_path = pms_json_manager.CONFIG_FILE

        # Read the existing JSON without changing other settings.
        with open(config_path, "r", encoding="utf-8") as file:
            config = json.load(file)

        if not isinstance(config, dict):
            raise ValueError("Invalid PMS configuration format.")

        config_key = allowed_settings[setting]
        config[config_key] = value

        # Write to a temporary file first, then replace the original.
        temp_path = config_path + ".tmp"

        with open(temp_path, "w", encoding="utf-8") as file:
            json.dump(config, file, indent=4)

        import os
        os.replace(temp_path, config_path)

        return jsonify({
            "success": True,
            "message": "Production setting updated successfully.",
            "setting": setting,
            "value": value
        })

    except Exception as exc:
        app.logger.exception("Could not update production settings.")
        return jsonify({
            "success": False,
            "message": str(exc)
        }), 500



# PMS AUTHORIZATION RESET
@app.route("/api/pms/reset", methods=["POST"])
def pms_reset():

    # Wait for any ongoing PMS validation to finish.
    with PMS_VALIDATION_LOCK:

        with PMS_STATE_LOCK:
            PMS_STATE.update({
                "authorized": False,
                "device_serial_no": None,
                "apo_number_id": None,
                "message": "PMS authorization reset. New QR validation required."
            })

    return jsonify({
        "success": True,
        "authorized": False,
        "message": "PMS authorization reset successfully."
    }), 200


# IDENTITY VALIDATION MUST PASS BEFORE ROI INSPECTION
@app.route("/api/inspect", methods=["POST"])
def inspect_image():

    # Check PMS authorization before allowing inspection.
    with PMS_STATE_LOCK:
        if not PMS_STATE["authorized"]:
            return jsonify({
                "success": False,
                "message": "PMS validation required. Please validate the PCB QR code first."
            }), 403

    test_paths = {}
    test_images = {}

    try:
        # STEP 1: RECEIVE & DECODE TWO TESTING IMAGES IN RAM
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

            test_images[area_id] = decode_uploaded_image(file)
            test_paths[area_id] = secure_filename(file.filename)


        # STEP 2: LOAD AREA-SPECIFIC ROIS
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
                    "for each of the two areas."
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

        # STEP 3: PREPARE TWO REFERENCE PATHS & CACHED REFERENCE IMAGES
        reference_paths = {
            area_id: str(
                REFERENCE_DIR / REFERENCE_AREAS[area_id]
            )
            for area_id in REFERENCE_AREAS
        }
        reference_images = {
            area_id: get_cached_reference_image(path)
            for area_id, path in reference_paths.items()
        }

        # STEP 3.5: VERIFY PMS AUTHORIZATION
        with PMS_STATE_LOCK:

            if not PMS_STATE["authorized"]:
                return jsonify({
                    "error": (
                        "PMS validation is not successful. "
                        "PCB inspection is blocked."
                    ),
                    "inspection_performed": False,
                }), 403

            device_serial_no = PMS_STATE["device_serial_no"]
            apo_number_id = PMS_STATE["apo_number_id"]
            PMS_STATE["authorized"] = False

        # STEP 4: RUN TWO-AREA INSPECTION
        app.logger.info("Starting two-area PCB inspection.")

        inspection_start = time.perf_counter()
        result = logic.inspect_two_areas(
            reference_paths=reference_paths,
            test_paths=test_paths,
            rois_by_area=rois_by_area,
            output_dir=RESULT_DIR,
            reference_images=reference_images,
            test_images=test_images
        )
        inspection_duration = time.perf_counter() - inspection_start
        inspection_epoch_ms = int(time.time() * 1000)

        # STEP 5: BUILD AND PUBLISH FINAL PMS REPORT
        vi_test_pass = str(result.get("overall_status", "FAIL")).upper() == "PASS"
        failed_details = []

        if not vi_test_pass:
            for area_id, area_result in result.get("areas", {}).items():
                area_error = area_result.get("error")
                if area_error:
                    failed_details.append(f"{area_id}: {area_error}")

                for roi_result in area_result.get("results", []):
                    roi_status = str(roi_result.get("status", "")).upper()
                    if roi_status != "PASS":
                        detail = (
                            f"{area_id}/{roi_result.get('name', 'Unknown ROI')}: "
                            f"{roi_status or 'FAIL'}"
                        )
                        failed_details.append(detail)

        remark = "; ".join(failed_details)
        pms_report = {
            "status": "ERROR",
            "published": False,
            "received": False,
            "accepted": False,
            "request_id": None,
            "request_status": None,
            "attempts": 0,
            "message": "PMS ReportStore has not been published.",
        }

        # -------------------- INSPECTION AUDIT LOG --------------------

        try:
            log_inspection_async(
                inspection_epoch_ms=inspection_epoch_ms,
                device_serial_no=device_serial_no,
                vi_test_pass=vi_test_pass,
                remark=remark,
            )

        except Exception:
            app.logger.exception("Failed to queue inspection audit log.")

        # -------------------------------------------------------------

        try:
            report_request_id, report_payload = build_report_store(
                device_serial_no=device_serial_no,
                apo_number_id=apo_number_id,
                takt_time=inspection_duration,
                vi_test_pass=vi_test_pass,
                remark=remark,
                inspection_epoch_ms=inspection_epoch_ms,
            )

            pms_report["request_id"] = report_request_id
            pms_result = pms_mqtt.publish_report(report_payload)

            pms_report.update({
                "published": True,
                "received": bool(pms_result.get("received")),
                "accepted": bool(pms_result.get("accepted")),
                "request_status": pms_result.get("request_status"),
                "attempts": pms_result.get("attempts", 0),
                "message": (
                    "ReportStore accepted by PMS."
                    if pms_result.get("accepted")
                    else pms_result.get(
                        "reason",
                        pms_result.get(
                            "message",
                            "PMS received a response but did not accept the ReportStore."
                            if pms_result.get("received")
                            else "No matching PMS ReportStore response received.",
                        ),
                    )
                ),
                "status": (
                    "ACCEPTED" if pms_result.get("accepted")
                    else "REJECTED" if pms_result.get("received")
                    else "TIMEOUT"
                ),
            })

        except Exception as pms_exc:
            app.logger.exception("PMS ReportStore publishing failed.")
            pms_report["message"] = str(pms_exc)

        # STEP 6: PREPARE RESPONSE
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
            "inspection_performed": True,
            "takt_time": round(inspection_duration, 3),
            "pms_report": pms_report,
        })

    except (ValueError, FileNotFoundError) as exc:

        return jsonify({
            "error": str(exc),
            "inspection_performed": False
        }), 400

    except Exception:

        app.logger.exception(
            "Two-area PCB inspection failed."
        )

        return jsonify({
            "error": "PCB inspection failed. Check Flask terminal.",
            "inspection_performed": False
        }), 500


# SERVE INSPECTION RESULTS
@app.route("/results/<path:filename>")
def result_file(filename):
    return send_from_directory(RESULT_DIR, filename)

# UPLOAD SIZE ERROR
@app.errorhandler(413)
def file_too_large(_error):
    return jsonify({
        "error": (
            "Image is too large. "
            "Maximum upload size is 150 MB."
        )
    }), 413

@app.route("/api/shutdown", methods=["POST"])
def shutdown_utility():

    print("[DEBUG] Shutdown API was called.")

    def shutdown_worker():
        import time

        # Allow the HTTP response to reach the browser.
        time.sleep(1)

        global http_server

        if http_server is not None:
            print("[APP] Shutting down Flask server...")
            http_server.shutdown()

    threading.Thread(
        target=shutdown_worker,
        name="Utility-Shutdown",
        daemon=True
    ).start()

    return jsonify({
        "success": True,
        "message": "Utility is shutting down.",
        "redirect_url": "http://127.0.0.1:8000/"
    }), 200


# START APPLICATION
def main(open_browser=True):

    global http_server

    default_host = "127.0.0.1" if sys.platform.startswith("win") else "0.0.0.0"
    host = os.environ.get("PCB_HOST", default_host)
    port = int(os.environ.get("PCB_PORT", "5000"))

    print("PCB Inspection Platform")
    print(f"DINOv2 device: {DEVICE}")
    print(
        "PCB identity threshold: "
        f"{PCB_SIMILARITY_THRESHOLD:.2f}"
    )
    print(f"Open http://127.0.0.1:{port} in your browser.")
    if host == "0.0.0.0":
        print(f"LAN access enabled on port {port} (http://<device-ip>:{port}).")

    try:

        register_super_admin_hotkey()

        pms_mqtt.start_background_connection()

        http_server = make_server(
            host,
            port,
            app
        )

        # DEBUG: Trace whoever calls the Flask server shutdown
        _original_shutdown = http_server.shutdown

        def traced_shutdown():
            import traceback

            print("\n[DEBUG] http_server.shutdown() was called!")
            print("[DEBUG] Shutdown call stack:")
            traceback.print_stack()

            return _original_shutdown()

        http_server.shutdown = traced_shutdown

        print("[APP] Flask server started.")

        has_gui = sys.platform.startswith("win") or bool(
            os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")
        )
        no_browser = os.environ.get("PCB_NO_BROWSER", "").strip().lower() in ("1", "true", "yes")
        if has_gui and not no_browser:
            print("[APP] Opening PCB Vision in your default browser...")
            threading.Timer(
                1.5,
                lambda: webbrowser.open(f"http://127.0.0.1:{port}/")
            ).start()

        # Open browser only when requested
        if open_browser:
            print(
                "[APP] Opening PCB Vision in your default browser..."
            )

            threading.Timer(
                1.5,
                lambda: webbrowser.open(
                    "http://127.0.0.1:5001/"
                )
            ).start()

        else:
            print(
                "[APP] Browser opening disabled. "
                "Launched through the main portal."
            )


        # Ctrl+C diagnostic information
        interrupted = False

        def handle_sigint(signum, frame):
            nonlocal interrupted

            print("\n[DEBUG] Ctrl+C signal received!")
            print(f"[DEBUG] Signal number: {signum}")

            interrupted = True

            raise KeyboardInterrupt

        signal.signal(signal.SIGINT, handle_sigint)

        print(
            f"[DEBUG] Main thread: "
            f"{threading.current_thread().name}"
        )

        print(
            f"[DEBUG] SIGINT handler: "
            f"{signal.getsignal(signal.SIGINT)}"
        )

        # Keep the application running
        http_server.serve_forever()

        if interrupted:
            print("\n[APP] Application interrupted by user.")
            return 130

        print("[DEBUG] serve_forever() returned normally.")
        print("[APP] PCB Inspection Platform stopped.")

        return 0

    except KeyboardInterrupt:

        print("\n[APP] Application interrupted by user.")
        return 130

    except Exception:

        app.logger.exception(
            "PCB Inspection Platform terminated unexpectedly."
        )

        return 1

    finally:

        print("[APP] Cleaning up resources...")

        try:
            pms_mqtt.stop_background_connection()

        except Exception:
            app.logger.exception("PMS MQTT cleanup failed.")

        if http_server is not None:

            http_server.server_close()
            http_server = None

        print("[APP] Shutdown cleanup completed.")


# APPLICATION ENTRY POINT
if __name__ == "__main__":

    import sys

    # Disable browser opening when launched by the main portal
    open_browser = "--no-browser" not in sys.argv

    sys.exit(
        main(open_browser=open_browser)
    )
