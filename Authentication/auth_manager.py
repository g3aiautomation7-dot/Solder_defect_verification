import os
import json
import secrets
import tempfile
import threading
import sys

from pathlib import Path
from datetime import datetime, timezone, timedelta

from werkzeug.security import (
    generate_password_hash,
    check_password_hash,
)



# AUTHENTICATION STORAGE CONFIGURATION


IS_FROZEN = getattr(sys, "frozen", False)

LOCAL_APP_DATA = os.environ.get("LOCALAPPDATA")

if LOCAL_APP_DATA:
    SECURITY_DIR = Path(LOCAL_APP_DATA) / "Solder"
else:
    SECURITY_DIR = Path.home() / ".solder"

# Keep the writable security directory for runtime secrets.
SECURITY_DIR.mkdir(parents=True, exist_ok=True)

SECRET_KEY_FILE = SECURITY_DIR / "secret.key"

# SYSTEM LOCK STORAGE
LOCKOUT_FILE = SECURITY_DIR / "lockout_state.json"

# Authentication JSON location
if IS_FROZEN:
    # Read authentication data bundled inside the PyInstaller package.
    AUTH_DATA_FILE = (
        Path(sys._MEIPASS) / "Authentication" / "auth_data.json"
    )
else:
    # Development mode uses LocalAppData.
    AUTH_DATA_FILE = SECURITY_DIR / "auth_data.json"

AUTH_LOCK = threading.RLock()

ADMIN_USERNAME = "Admin"

AUTH_LOCK = threading.RLock()

ADMIN_USERNAME = "Admin"



# SYSTEM LOCK CONFIGURATION

MAX_FAILED_ATTEMPTS = 3
TEMPORARY_LOCK_MINUTES = 15

DEFAULT_LOCKOUT_STATE = {
    "failed_attempts": 0,
    "temporary_lock_until": None,
    "temporary_lock_used": False,
    "permanent_lock": False
}


def read_lockout_state():

    if not LOCKOUT_FILE.exists():
        return DEFAULT_LOCKOUT_STATE.copy()

    try:
        with LOCKOUT_FILE.open("r", encoding="utf-8") as file:
            state = json.load(file)

        if not isinstance(state, dict):
            raise ValueError("Invalid lockout state.")

        for key, value in DEFAULT_LOCKOUT_STATE.items():
            state.setdefault(key, value)

        return state

    except (json.JSONDecodeError, OSError, ValueError) as exc:
        raise RuntimeError(
            "Unable to read system lockout state."
        ) from exc


def write_lockout_state(state):

    SECURITY_DIR.mkdir(parents=True, exist_ok=True)

    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=SECURITY_DIR,
            suffix=".tmp",
            delete=False
        ) as temp_file:

            json.dump(state, temp_file, indent=4)
            temp_file.flush()
            os.fsync(temp_file.fileno())

            temp_path = Path(temp_file.name)

        os.replace(temp_path, LOCKOUT_FILE)

    finally:
        if temp_path and temp_path.exists():
            temp_path.unlink()


def get_lockout_status():

    with AUTH_LOCK:

        state = read_lockout_state()

        if state["permanent_lock"]:
            return {
                "locked": True,
                "lock_type": "permanent",
                "remaining_seconds": None
            }

        lock_until = state.get("temporary_lock_until")

        if lock_until:

            lock_time = datetime.fromisoformat(lock_until)
            now = datetime.now(timezone.utc)

            if now < lock_time:

                remaining = (lock_time - now).total_seconds()

                return {
                    "locked": True,
                    "lock_type": "temporary",
                    "remaining_seconds": int(remaining) + 1
                }

            # Temporary lock has expired.
            state["failed_attempts"] = 0
            state["temporary_lock_until"] = None
            state["temporary_lock_used"] = True

            write_lockout_state(state)

        return {
            "locked": False,
            "lock_type": None,
            "remaining_seconds": 0
        }


def record_failed_login():

    with AUTH_LOCK:

        status = get_lockout_status()

        if status["locked"]:
            return status

        state = read_lockout_state()

        state["failed_attempts"] += 1

        if state["failed_attempts"] >= MAX_FAILED_ATTEMPTS:

            if state["temporary_lock_used"]:

                # Second set of three failures:
                # Permanent lock until Super Admin unlocks.
                state["permanent_lock"] = True

            else:

                # First set of three failures:
                # Temporary lock for 15 minutes.
                state["temporary_lock_until"] = (
                    datetime.now(timezone.utc)
                    + timedelta(minutes=TEMPORARY_LOCK_MINUTES)
                ).isoformat()

            state["failed_attempts"] = 0

        write_lockout_state(state)

        return get_lockout_status()


def unlock_system():

    with AUTH_LOCK:

        write_lockout_state(DEFAULT_LOCKOUT_STATE.copy())

        return get_lockout_status()



# JSON STORAGE
def read_auth_data():

    if not AUTH_DATA_FILE.exists():
        return {
            "admin": None,
            "production_settings": None
        }

    try:
        with AUTH_DATA_FILE.open("r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, dict):
            raise ValueError("Invalid authentication data format.")

        data.setdefault("admin", None)
        data.setdefault("production_settings", None)

        return data

    except (json.JSONDecodeError, OSError, ValueError) as exc:
        raise RuntimeError(
            "Unable to read authentication data. "
            "The file may be corrupted."
        ) from exc


def write_auth_data(data):
    if IS_FROZEN:
        raise RuntimeError(
            "Authentication data is read-only in the packaged application."
        )

    SECURITY_DIR.mkdir(parents=True, exist_ok=True)

    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=SECURITY_DIR,
            suffix=".tmp",
            delete=False
        ) as temp_file:

            json.dump(data, temp_file, indent=4)
            temp_file.flush()
            os.fsync(temp_file.fileno())

            temp_path = Path(temp_file.name)

        os.replace(temp_path, AUTH_DATA_FILE)

    finally:
        if temp_path and temp_path.exists():
            temp_path.unlink()

# INITIALIZE AUTHENTICATION STORAGE
# def initialize_database():

#     with AUTH_LOCK:

#         data = read_auth_data()

#         write_auth_data(data)

def initialize_database():
    with AUTH_LOCK:
        data = read_auth_data()

        if IS_FROZEN:
            if not isinstance(data.get("admin"), dict):
                raise RuntimeError(
                    "Bundled Admin authentication data is missing."
                )

            if not isinstance(data.get("production_settings"), dict):
                raise RuntimeError(
                    "Bundled Production Settings authentication data is missing."
                )

            return

        write_auth_data(data)

# ADMIN AUTHENTICATION
def admin_exists():

    with AUTH_LOCK:

        data = read_auth_data()

        return isinstance(data.get("admin"), dict)


def create_admin(password):

    if not isinstance(password, str) or not password:
        raise ValueError("Password cannot be empty.")

    password_hash = generate_password_hash(
        password,
        method="pbkdf2:sha256:600000"
    )

    created_at = datetime.now(timezone.utc).isoformat()

    with AUTH_LOCK:

        data = read_auth_data()

        if isinstance(data.get("admin"), dict):
            raise ValueError("Admin account already exists.")

        data["admin"] = {
            "username": ADMIN_USERNAME,
            "password_hash": password_hash,
            "created_at": created_at
        }

        write_auth_data(data)


def verify_credentials(username, password):

    if not isinstance(username, str):
        return False

    if not isinstance(password, str):
        return False

    with AUTH_LOCK:

        data = read_auth_data()
        admin = data.get("admin")

        if not isinstance(admin, dict):
            return False

        if not secrets.compare_digest(
            username,
            admin.get("username", "")
        ):
            return False

        password_hash = admin.get("password_hash")

        if not isinstance(password_hash, str):
            return False

        return check_password_hash(password_hash, password)


def verify_admin(password):

    return verify_credentials(ADMIN_USERNAME, password)


# PRODUCTION SETTINGS AUTHENTICATION
def production_settings_password_exists():

    with AUTH_LOCK:

        data = read_auth_data()

        settings = data.get("production_settings")

        return (
            isinstance(settings, dict)
            and isinstance(settings.get("password_hash"), str)
        )


def create_production_settings_password(password):

    if not isinstance(password, str) or not password:
        raise ValueError("Settings password cannot be empty.")

    password_hash = generate_password_hash(
        password,
        method="pbkdf2:sha256:600000"
    )

    created_at = datetime.now(timezone.utc).isoformat()

    with AUTH_LOCK:

        data = read_auth_data()

        if production_settings_password_exists():
            raise ValueError(
                "Production Settings password already exists."
            )

        data["production_settings"] = {
            "password_hash": password_hash,
            "created_at": created_at
        }

        write_auth_data(data)


def verify_production_settings_password(password):

    if not isinstance(password, str):
        return False

    with AUTH_LOCK:

        data = read_auth_data()

        settings = data.get("production_settings")

        if not isinstance(settings, dict):
            return False

        password_hash = settings.get("password_hash")

        if not isinstance(password_hash, str):
            return False

        return check_password_hash(password_hash, password)

# FLASK SESSION SECRET KEY
def get_or_create_secret_key():

    with AUTH_LOCK:

        if SECRET_KEY_FILE.exists():

            secret_key = SECRET_KEY_FILE.read_text(
                encoding="utf-8"
            ).strip()

            if secret_key:
                return secret_key

        secret_key = secrets.token_hex(32)

        SECRET_KEY_FILE.write_text(
            secret_key,
            encoding="utf-8"
        )

        return secret_key
