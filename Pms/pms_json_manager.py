import os
import sys
import re
import time
import json
import uuid
import random
import subprocess   # nosec B404
from datetime import datetime
import secrets
import threading

# For keeping json file out of exe
if getattr(sys, "frozen", False):
    APP_DIR = os.path.dirname(sys.executable)
else:
    APP_DIR = os.path.dirname(os.path.abspath(__file__))

CONFIG_FILE = os.path.join(APP_DIR, "pms_config.json")


def validate_config_json():
    """
    Validate the actual pms_config.json file without modifying it.
    Checks:
      1. The file exists and can be read.
      2. It is valid JSON (reports line/column and the offending line).
      3. The top level is a JSON object.
      4. Required settings are present and have usable values.
    Returns:
        (True, None) if everything is fine.
        (False, error_message) otherwise. error_message may span several lines.
    """
    try:
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            raw_text = f.read()
    except FileNotFoundError:
        return False, f"pms_config.json was not found.\nExpected location:\n{CONFIG_FILE}"
    except (OSError, UnicodeError) as e:
        return False, f"Could not read pms_config.json: {e}"

    # ---- 1. JSON syntax ----
    try:
        config = json.loads(raw_text)
    except json.JSONDecodeError as e:
        lines = raw_text.splitlines()
        context = ""
        if 1 <= e.lineno <= len(lines):
            bad_line = lines[e.lineno - 1].strip()
            if len(bad_line) > 120:
                bad_line = bad_line[:120] + "..."
            context = f"\nLine {e.lineno}: {bad_line}"
            if e.lineno > 1:
                prev_line = lines[e.lineno - 2].strip()
                if prev_line:
                    if len(prev_line) > 120:
                        prev_line = prev_line[:120] + "..."
                    context += f"\nPrevious line {e.lineno - 1}: {prev_line}"
        return False, (
            f"Invalid JSON at line {e.lineno}, column {e.colno}: {e.msg}"
            f"{context}\n"
            "Tip: check for a missing/extra comma, missing quote or bracket."
        )

    # ---- 2. Must be an object ----
    if not isinstance(config, dict):
        return False, (
            "pms_config.json must contain a JSON object "
            "with key-value pairs, e.g. { \"key\": \"value\" }."
        )

    # ---- 3. Required settings ----
    problems = []

    def _positive_number(key):
        if key not in config:
            problems.append(f"Missing required key: {key}")
            return
        value = config[key]
        if isinstance(value, bool):
            problems.append(f"{key} must be a number greater than 0 (got true/false).")
            return
        try:
            if float(value) <= 0:
                problems.append(f"{key} must be greater than 0 (got {value!r}).")
        except (TypeError, ValueError):
            problems.append(f"{key} must be a number (got {value!r}).")

    _positive_number("pmsConnectionTimeout")
    _positive_number("pmsServerResponseTimeout")

    if "ValidationStatus" not in config:
        problems.append("Missing required key: ValidationStatus")
    else:
        try:
            validation_status = int(config["ValidationStatus"])
            if validation_status not in (0, 1):
                problems.append("ValidationStatus must be 0 or 1.")
        except (TypeError, ValueError):
            problems.append(
                f"ValidationStatus must be 0 or 1 (got {config['ValidationStatus']!r})."
            )

    for _key in ("pmsPublishTopicPrefix", "pmsSubscribeTopicPrefix"):
        if _key not in config:
            problems.append(f"Missing required key: {_key}")
        elif not isinstance(config[_key], str) or not config[_key].strip():
            problems.append(f"{_key} must be a non-empty text value (got {config[_key]!r}).")

    if "pmsBrokerPort" in config:
        try:
            port = int(config["pmsBrokerPort"])
            if not 1 <= port <= 65535:
                problems.append(f"pmsBrokerPort must be between 1 and 65535 (got {port}).")
        except (TypeError, ValueError):
            problems.append(
                f"pmsBrokerPort must be a whole number (got {config['pmsBrokerPort']!r})."
            )

    if problems:
        return False, "pms_config.json has invalid settings:\n- " + "\n- ".join(problems)
    return True, None


# OUTPUT_DIR = os.path.join(APP_DIR, "Result", "PMS_Payloads")

if getattr(sys, "frozen", False):
    OUTPUT_BASE_DIR = sys._MEIPASS
else:
    OUTPUT_BASE_DIR = APP_DIR

OUTPUT_DIR = os.path.join(
    OUTPUT_BASE_DIR,
    "Result",
    "PMS_Payloads"
)

DEFAULT_CONFIG = {
    # MQTT connection settings (editable in pms_config.json)
    "pmsBrokerIp": "127.0.0.1",
    "pmsBrokerPort": 1883,
    "pmsConnectionTimeout": 8,
    "pmsServerResponseTimeout": 15,
    "pmsBrokerUsername": "YOUR_USERNAME",
    "pmsBrokerPassword": "YOUR_PASSWORD",
    "pmsPublishTopicPrefix": "SELEC/PMS/PUB/G7",
    "pmsSubscribeTopicPrefix": "SELEC/PMS/SUB/G7",

    # PMS validation and production settings
    "ValidationStatus": 1,
    "plcJigProductionLineNo": "123",
    "jigUid": "456",
    "testingStage": "Testing",
    "slaveVersionNo": "v7",
    "tableReportStore": "NEW ",
    "tableSerial": "K_ALL_SERIAL_NUMBER",
    "tableStatus": "E_DEVICE",
    "appVersion": "v3",
    "last_apo_number": 0,
    "apo_serial_assignments": {},
}


def load_or_create_config():
    """Load pms_config.json, creating it from DEFAULT_CONFIG on first run."""
    if not os.path.exists(CONFIG_FILE):
        try:
            os.makedirs(os.path.dirname(CONFIG_FILE), exist_ok=True)
            with open(CONFIG_FILE, "w", encoding="utf-8") as f:
                json.dump(DEFAULT_CONFIG, f, indent=4)
            print(f"[PMS Config] Created default configuration: {CONFIG_FILE}")
        except OSError as e:
            raise RuntimeError(f"Could not create pms_config.json at {CONFIG_FILE}: {e}") from e

    try:
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            cfg = json.load(f)
    except (OSError, json.JSONDecodeError) as e:
        raise RuntimeError(f"Could not read valid pms_config.json at {CONFIG_FILE}: {e}") from e

    if not isinstance(cfg, dict):
        raise ValueError("pms_config.json must contain a JSON object.")

    # Fill newly introduced optional keys in memory; do not overwrite user values.
    for key, value in DEFAULT_CONFIG.items():
        cfg.setdefault(key, value)
    return cfg

def save_config(cfg):
    """Save updated configuration without losing existing settings."""
    temp_file = CONFIG_FILE + ".tmp"

    try:
        with open(temp_file, "w", encoding="utf-8") as f:
            json.dump(cfg, f, indent=4)

        os.replace(temp_file, CONFIG_FILE)

    except OSError as e:
        if os.path.exists(temp_file):
            os.remove(temp_file)

        raise RuntimeError(
            f"Could not save pms_config.json: {e}"
        ) from e

_APO_COUNTER_LOCK = threading.Lock()


def get_or_create_apo_number_id(device_serial_no):
    """
    Return the existing APO ID for a PCB serial number,
    or generate and persist the next APO ID for a new PCB.
    """
    serial_number = str(device_serial_no or "").strip()

    if not serial_number:
        raise ValueError("Device serial number is required.")

    with _APO_COUNTER_LOCK:
        cfg = load_or_create_config()

        assignments = cfg.get("apo_serial_assignments", {})

        if not isinstance(assignments, dict):
            raise ValueError(
                "apo_serial_assignments in pms_config.json must be an object."
            )

        # Reuse the APO ID if this PCB was already scanned.
        if serial_number in assignments:
            return str(assignments[serial_number])

        try:
            last_apo = int(cfg.get("last_apo_number", 0))
        except (TypeError, ValueError):
            raise ValueError("last_apo_number must be a valid integer.")

        if last_apo < 0:
            raise ValueError("last_apo_number cannot be negative.")

        next_apo = last_apo + 1

        cfg["last_apo_number"] = next_apo
        assignments[serial_number] = next_apo
        cfg["apo_serial_assignments"] = assignments

        save_config(cfg)

        return str(next_apo)
    


def get_pc_mac_address():
    """
    Automatically detects the physical network adapter MAC address on any Windows/Linux/macOS PC.
    If 'device_mac_override' is set in pms_config.json, it will use that.
    Returns uppercase colon-formatted MAC: e.g. '38:18:2B:E7:92:F8'.
    """
    try:
        cfg = load_or_create_config()
        override = (cfg.get("device_mac_override") or "").strip()
        if override:
            return override.upper()

    except Exception as exc:
        print(
            f"[PMS MAC] Could not read MAC override from config: {exc}. "
            "Falling back to automatic MAC detection."
        )

    # Method 1: On Windows, use 'getmac' command to get active physical adapter
    if sys.platform.startswith("win"):
        try:
            getmac_exe = os.path.join(
                os.environ.get("SystemRoot", r"C:\Windows"),
                "System32",
                "getmac.exe"
            )

            cmd = [getmac_exe, "/fo", "csv", "/nh"]

            output = subprocess.check_output(   # nosec B603
                cmd,
                stderr=subprocess.DEVNULL
            ).decode(errors="ignore")
            
            for line in output.strip().splitlines():
                parts = [p.strip(' "') for p in line.split(',')]
                if parts and parts[0] and "N/A" not in parts[0] and "Disconnected" not in line:
                    mac_clean = parts[0].replace('-', ':').upper()
                    if re.match(r'^([0-9A-F]{2}:){5}[0-9A-F]{2}$', mac_clean):
                        return mac_clean
        except (subprocess.SubprocessError, OSError) as exc:
            print(
                f"[PMS MAC] Windows getmac command failed: {exc}. "
                "Trying the next MAC detection method."
            )

    # Method 2: On Linux / Raspberry Pi, read active network interface MAC from sysfs
    if sys.platform.startswith("linux"):
        try:
            net_dir = "/sys/class/net"
            if os.path.isdir(net_dir):
                interfaces = sorted(os.listdir(net_dir))
                # Prefer physical wired/wireless interfaces over virtual ones
                interfaces.sort(key=lambda name: (
                    0 if name.startswith(("eth", "en")) else
                    1 if name.startswith("wl") else 2,
                    name
                ))
                for iface in interfaces:
                    if iface == "lo":
                        continue
                    addr_file = os.path.join(net_dir, iface, "address")
                    if os.path.isfile(addr_file):
                        with open(addr_file, "r", encoding="utf-8") as f:
                            mac_raw = f.read().strip().upper()
                        if (
                            re.match(r'^([0-9A-F]{2}:){5}[0-9A-F]{2}$', mac_raw)
                            and mac_raw != "00:00:00:00:00:00"
                        ):
                            return mac_raw
        except OSError as exc:
            print(
                f"[PMS MAC] Linux sysfs MAC detection failed: {exc}. "
                "Trying the next MAC detection method."
            )

    # Method 3: Standard cross-platform uuid.getnode()
    try:
        node = uuid.getnode()
        # Verify it's not a temporary/random address (check multicast bit)
        if not (node >> 40) & 0x01:
            mac_str = ':'.join(f"{(node >> (8 * i)) & 0xff:02X}" for i in reversed(range(6)))
            if re.match(r'^([0-9A-F]{2}:){5}[0-9A-F]{2}$', mac_str):
                return mac_str
    except Exception as exc:
        print(
            f"[PMS MAC] UUID-based MAC detection failed: {exc}. "
            "Trying the fallback MAC detection."
        )

    # Fallback to general uuid representation
    node = uuid.getnode()
    return ':'.join(f"{(node >> (8 * i)) & 0xff:02X}" for i in reversed(range(6)))


def get_thinclient_uid():
    """
    Fetches the unique Thinclient / Machine Hardware UID that changes from PC to PC.
    Priority:
    1. If 'use_mac_as_serial' is set in pms_config.json, uses Device MAC.
    2. System Hardware UUID (Win32_ComputerSystemProduct.UUID)
    3. Windows Registry MachineGuid
    4. BIOS Serial Number
    5. Fallback: Host MAC Address
    """
    if sys.platform.startswith("win"):

        powershell_exe = os.path.join(
            os.environ.get("SystemRoot", r"C:\Windows"),
            "System32",
            "WindowsPowerShell",
            "v1.0",
            "powershell.exe"
        )
        # 1. System Hardware UUID (Standard Thinclient / OEM UUID)
        try:
            res = subprocess.run(  # nosec B603
                [powershell_exe, "-NoProfile", "-Command", "(Get-CimInstance Win32_ComputerSystemProduct).UUID"],
                capture_output=True, 
                text=True, 
                timeout=3
            )
            out = res.stdout.strip()
            if out and len(out) > 8 and "00000000" not in out and "FFFFFFFF" not in out:
                return out
        except (subprocess.SubprocessError, OSError) as exc:
            print(
                f"[PMS UID] System Hardware UUID detection failed: {exc}. "
                "Trying Windows Registry MachineGuid."
            )

        # 2. Windows Registry MachineGuid (Unique per Windows installation)
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Cryptography") as key:
                guid, _ = winreg.QueryValueEx(key, "MachineGuid")
                if guid and guid.strip():
                    return guid.strip().upper()
        except (OSError, ImportError, PermissionError) as exc:
            print(
                f"[PMS UID] Windows Registry MachineGuid detection failed: {exc}. "
                "Trying BIOS Serial Number."
            )

        # 3. BIOS Serial Number
        try:
            res = subprocess.run(    # nosec B603
                [powershell_exe, "-NoProfile", "-Command", "(Get-CimInstance Win32_BIOS).SerialNumber"],
                capture_output=True, text=True, timeout=3
            )
            out = res.stdout.strip()
            if out and len(out) > 3 and "Default" not in out and "To be filled" not in out:
                return out
        except (subprocess.SubprocessError, OSError) as exc:
            print(
                f"[PMS UID] BIOS Serial Number detection failed: {exc}. "
                "Falling back to host MAC address."
            )

    elif sys.platform.startswith("linux"):
        # 1. Raspberry Pi Device Tree serial number
        dt_serial = "/sys/firmware/devicetree/base/serial-number"
        try:
            if os.path.isfile(dt_serial):
                with open(dt_serial, "r", encoding="utf-8", errors="ignore") as f:
                    serial = f.read().replace("\x00", "").strip().upper()
                if serial and serial != "0000000000000000":
                    return serial
        except OSError as exc:
            print(f"[PMS UID] Device Tree serial detection failed: {exc}.")

        # 2. Raspberry Pi /proc/cpuinfo Serial
        try:
            if os.path.isfile("/proc/cpuinfo"):
                with open("/proc/cpuinfo", "r", encoding="utf-8", errors="ignore") as f:
                    for line in f:
                        if line.lower().startswith("serial"):
                            parts = line.split(":", 1)
                            if len(parts) == 2:
                                serial = parts[1].strip().upper()
                                if serial and serial != "0000000000000000":
                                    return serial
        except OSError as exc:
            print(f"[PMS UID] /proc/cpuinfo serial detection failed: {exc}.")

        # 3. Standard Linux machine-id
        for machine_id_path in ("/etc/machine-id", "/var/lib/dbus/machine-id"):
            try:
                if os.path.isfile(machine_id_path):
                    with open(machine_id_path, "r", encoding="utf-8") as f:
                        mid = f.read().strip().upper()
                    if mid:
                        return mid
            except OSError:
                pass

    # 4. Fallback: Host MAC Address
    mac = get_pc_mac_address()
    return mac.replace(":", "").upper()


def generate_utc_request_id():
    """Generate a request ID: 13-digit epoch milliseconds + 19 random digits."""
    epoch_ms = str(int(time.time() * 1000))
    random_digits = "".join(
        secrets.choice("0123456789") for _ in range(19)
    )
    return epoch_ms + random_digits


# def parse_sticker(scanned_code):
#     """
#     Parse a QR/barcode containing both APO number and device serial.
#     Accepted format:
#         ld:17;Sr:001260101010112105100002607001973;
#     Legacy format:
#         Id:17;Sr:001260101010112105100002607001973;
#     Both fields are mandatory.
#     """
#     if scanned_code is None:
#         raise ValueError("QR code is empty. Scan a valid QR code.")
#     scanned = str(scanned_code).strip()

#     if not scanned or scanned.upper() in ("N/A", "NONE", "DEVICE"):
#         raise ValueError("QR code is empty or invalid.")

#     apo_match = re.search(
#         r'(?:^|[;,|\r\n\s])\s*(?:ld|Id|APoNumberId|APO(?:_?ID)?)\s*[:=]\s*([^;,|\r\n]+)',
#         scanned,
#         re.IGNORECASE
#     )
#     serial_match = re.search(
#         r'(?:^|[;,|\r\n\s])\s*(?:DeviceSerial(?:No)?|Serial(?:No)?|Sr(?:No)?|SN)\s*[:=]\s*([^;,|\r\n]+)',
#         scanned,
#         re.IGNORECASE
#     )

#     if not apo_match:
#         raise ValueError("APO number (ld) is missing from the QR code.")
#     if not serial_match:
#         raise ValueError("Device serial number (Sr) is missing from the QR code.")

#     apo_number = apo_match.group(1).strip()
#     serial_number = serial_match.group(1).strip()

#     if not apo_number:
#         raise ValueError("APO number cannot be empty.")
#     if not serial_number:
#         raise ValueError("Device serial number cannot be empty.")

#     return apo_number, serial_number


def parse_sticker(scanned_code):
    """
    Parse the QR/barcode and extract only the PCB serial number.

    Example:
        ld:17;Sr:001260101010112105100002607001973;

    The APO number is generated separately by the application.
    """

    if scanned_code is None:
        raise ValueError("QR code is empty. Scan a valid QR code.")

    scanned = str(scanned_code).strip()

    if not scanned or scanned.upper() in ("N/A", "NONE", "DEVICE"):
        raise ValueError("QR code is empty or invalid.")

    serial_match = re.search(
        r'(?:^|[;,|\r\n\s])\s*(?:DeviceSerial(?:No)?|Serial(?:No)?|Sr(?:No)?|SN)\s*[:=]\s*([^;,|\r\n]+)',
        scanned,
        re.IGNORECASE
    )

    if not serial_match:
        raise ValueError("Device serial number (Sr) is missing from the QR code.")

    serial_number = serial_match.group(1).strip()

    if not serial_number:
        raise ValueError("Device serial number cannot be empty.")

    return serial_number


def build_device_autowhitelisting(mac_id=None):
    """
    Builds the DeviceAutoWhitelisting payload.
    """
    config = load_or_create_config()
    if not mac_id:
        mac_id = get_pc_mac_address()

    req_id = generate_utc_request_id()
    payload = {
        "CmdType": "DeviceAutoWhitelisting",
        "UtcRequest_ID": req_id,
        "Device_MAC_ID": mac_id,
        "TopicToPublish": (
            f"{config['pmsPublishTopicPrefix'].rstrip('/')}/{mac_id}"
        ),
        "TopicToSubscribe": (
            f"{config['pmsSubscribeTopicPrefix'].rstrip('/')}/{mac_id}"
        )
    }
    return req_id, payload


def build_serial_no_validation(device_serial_no=None, apo_number_id=None, mac_id=None, testing_stage=None, slave_version=None):
    """
    Builds the SerialNoValidation payload.
    If device_serial_no is not provided, automatically uses the Thinclient UID / MAC.
    """
    cfg = load_or_create_config()
    if not mac_id:
        mac_id = get_pc_mac_address()

    # Accept a complete QR string in device_serial_no.
    # if device_serial_no and any(
    #     key in str(device_serial_no).lower() for key in ("ld:", "id:", "sr:")
    # ):
    #     apo_number_id, device_serial_no = parse_sticker(device_serial_no)

    if device_serial_no is None or not str(device_serial_no).strip() or str(device_serial_no).strip().upper() in ("NONE", "N/A"):
        raise ValueError("Device serial number is required.")
    if apo_number_id is None or not str(apo_number_id).strip() or str(apo_number_id).strip().upper() in ("NONE", "N/A"):
        raise ValueError("APO number is required.")

    if not testing_stage:
        testing_stage = cfg.get("testingStage", "X_POWER_SUPPLY_4Point3")
    if not slave_version:
        slave_version = cfg.get("slaveVersionNo", "4.3")

    req_id = generate_utc_request_id()
    table_serial = cfg.get("tableSerialValidation") or cfg.get("tableSerial", "K_ALL_SERIAL_NUMBER")
    payload = {
        "CmdType": "SerialNoValidation",
        "UtcRequest_ID": req_id,
        "Device_MAC_ID": mac_id,
        "TableName": table_serial,
        "TestingStage": testing_stage,
        "SlaveVersionNo": slave_version,
        "ColumnsName": [
            {
                "APoNumberId": str(apo_number_id),
                "DeviceSerialNo": str(device_serial_no),
                "DevicePrintNo": "",
                "PowerSupplySerialNo": "",
                "PowerSupplyPrintNo": "",
                "DisplaySerialNo": "",
                "DisplayPrintNo": "",
                "LogicSerialNo": "",
                "LogicPrintNo": "",
                "RowCreationTimeStamp": "",
                "RowUpdationTimeStamp": "",
                "KAllSerialNumberId": "",
                "LineNo": ""
            }
        ]
    }
    return req_id, payload


def build_status_validation(device_serial_no=None, apo_number_id=None, mac_id=None):
    """
    Builds the StatusValidation payload (Interlocking check).
    If device_serial_no is not provided, automatically uses the Thinclient UID / MAC.
    """
    cfg = load_or_create_config()
    # status_check = int(cfg.get("status_check", 1))
    ValidationStatus = int(cfg["ValidationStatus"])
    if not mac_id:
        mac_id = get_pc_mac_address()

    # Accept a complete QR string in device_serial_no.
    # if device_serial_no and any(
    #     key in str(device_serial_no).lower() for key in ("ld:", "id:", "sr:")
    # ):
    #     apo_number_id, device_serial_no = parse_sticker(device_serial_no)

    if device_serial_no is None or not str(device_serial_no).strip() or str(device_serial_no).strip().upper() in ("NONE", "N/A"):
        raise ValueError("Device serial number is required.")
    if apo_number_id is None or not str(apo_number_id).strip() or str(apo_number_id).strip().upper() in ("NONE", "N/A"):
        raise ValueError("APO number is required.")

    req_id = generate_utc_request_id()
    table_status = cfg.get("tableStatusValidation") or cfg.get("tableStatus", "E_DEVICE")
    payload = {
        "CmdType": "StatusValidation",
        "UtcRequest_ID": req_id,
        "Device_MAC_ID": mac_id,
        "ValidationStatus": ValidationStatus,
        "TableName": table_status,
        "ColumnsName": [
            {
                "APoNumberId": str(apo_number_id),
                "EMainId": "",
                "DeviceSerialNo": str(device_serial_no),
                "RowCreationTimeStamp": "",
                "RowUpdationTimeStamp": "",
                "PowerSupplyBoardTest": "",
                "LogicBoardTest": "",
                "DisplayBoardTest": "",
                "PowerOnStageTest": "1",
                "HVTest": "1",
                "HRTTest": "",
                "FunctionalTest": "",
                "PackingStage": "",
                "ViTest": "",
                "LinkingStage": ""
            }
        ]
    }
    return req_id, payload


def build_report_store(
    device_serial_no=None,
    apo_number_id=None,
    takt_time=0.0,
    vi_test_pass=True,
    remark="",
    mac_id=None,
    line_no=None,
    jig_uid=None,
    inspection_epoch_ms=None
):
    """
    Builds the ReportStore payload (Final Test Result) to be stored in table Z_VI_TEST.
    Sends only the overall result plus a remark.
    - PASS: remark is empty.
    - FAIL: remark is the failed-cases string.
    """
    cfg = load_or_create_config()
    if not mac_id:
        mac_id = get_pc_mac_address()

    # Accept a complete QR string in device_serial_no.
    # if device_serial_no and any(
    #     key in str(device_serial_no).lower() for key in ("ld:", "id:", "sr:")
    # ):
    #     apo_number_id, device_serial_no = parse_sticker(device_serial_no)

    if device_serial_no is None or not str(device_serial_no).strip() or str(device_serial_no).strip().upper() in ("NONE", "N/A"):
        raise ValueError("Device serial number is required.")
    if apo_number_id is None or not str(apo_number_id).strip() or str(apo_number_id).strip().upper() in ("NONE", "N/A"):
        raise ValueError("APO number is required.")

    if not line_no:
        line_no = cfg.get("plcJigProductionLineNo") or cfg.get("productionLineNo", "1")
    if not jig_uid:
        jig_uid = cfg.get("jigUid", "CGJIGxxxxxxxxxx00111")

    now = datetime.now()
    epoch_ms = (
        int(inspection_epoch_ms)
        if inspection_epoch_ms is not None
        else int(time.time() * 1000)
    )
    req_id = generate_utc_request_id()
    table_report = cfg.get("tableReportStore") or cfg.get("tableReport", "Z_VI_TEST")

    # No remark on PASS; on FAIL use the supplied failed-cases text.
    final_remark = "" if vi_test_pass else str(remark or "").strip()

    payload = {
        "CmdType": "ReportStore",
        "UtcRequest_ID": req_id,
        "Device_MAC_ID": mac_id,
        "TableName": table_report,
        "ColumnsName": [
            {
                "APoNumberId": str(apo_number_id),
                "RowCreationTimeStamp": epoch_ms,
                "RowUpdationTimeStamp": epoch_ms,
                "WifiMasterMacid": mac_id,
                "WifiDate": now.strftime("%d-%B-%Y, %A"),
                "WifiTime": now.strftime("%H:%M:%S"),
                "PlcJigProductionLineNo": str(line_no),
                "DeviceSerialNo": str(device_serial_no),
                "TaktTime": round(float(takt_time), 3),
                "JigUid": str(jig_uid),

                # Inspection result + remark only
                "solderInspection": 1 if vi_test_pass else 0,
                "Remark": final_remark
            }
        ]
    }
    return req_id, payload


def build_empty_report_store(device_serial_no="", apo_number_id="", mac_id=""):
    """
    Builds the ReportStore template with empty test results.
    Used before inspection is performed.
    """
    cfg = load_or_create_config()
    table_report = cfg.get("tableReportStore") or cfg.get("tableReport", "Z_VI_TEST")
    line_no = cfg.get("plcJigProductionLineNo") or cfg.get("productionLineNo", "")
    jig_uid = cfg.get("jigUid", "")

    return {
        "CmdType": "ReportStore",
        "UtcRequest_ID": "",
        "Device_MAC_ID": str(mac_id) if mac_id else "",
        "TableName": table_report,
        "ColumnsName": [
            {
                "APoNumberId": str(apo_number_id) if apo_number_id else "",
                "RowCreationTimeStamp": "",
                "RowUpdationTimeStamp": "",
                "WifiMasterMacid": str(mac_id) if mac_id else "",
                "WifiDate": "",
                "WifiTime": "",
                "PlcJigProductionLineNo": str(line_no) if line_no else "",
                "DeviceSerialNo": str(device_serial_no) if device_serial_no else "",
                "TaktTime": "",
                "JigUid": str(jig_uid) if jig_uid else "",
                "WireOrigin": "",
                "ViTest": ""
            }
        ]
    }


def build_empty_payloads():
    """
    Returns all 4 PMS JSON templates where all dynamic and data fields are empty.
    Used before scanning any barcode and before running any inspection.
    """
    cfg = load_or_create_config()
    table_serial = cfg.get("tableSerialValidation") or cfg.get("tableSerial", "K_ALL_SERIAL_NUMBER")
    table_status = cfg.get("tableStatusValidation") or cfg.get("tableStatus", "E_DEVICE")
    table_report = cfg.get("tableReportStore") or cfg.get("tableReport", "Z_VI_TEST")

    return {
        "DeviceAutoWhitelisting": {
            "CmdType": "DeviceAutoWhitelisting",
            "UtcRequest_ID": "",
            "Device_MAC_ID": "",
            "TopicToPublish": "",
            "TopicToSubscribe": ""
        },
        "SerialNoValidation": {
            "CmdType": "SerialNoValidation",
            "UtcRequest_ID": "",
            "Device_MAC_ID": "",
            "TableName": table_serial,
            "TestingStage": "",
            "SlaveVersionNo": "",
            "ColumnsName": [
                {
                    "APoNumberId": "",
                    "DeviceSerialNo": "",
                    "DevicePrintNo": "",
                    "PowerSupplySerialNo": "",
                    "PowerSupplyPrintNo": "",
                    "DisplaySerialNo": "",
                    "DisplayPrintNo": "",
                    "LogicSerialNo": "",
                    "LogicPrintNo": "",
                    "RowCreationTimeStamp": "",
                    "RowUpdationTimeStamp": "",
                    "KAllSerialNumberId": "",
                    "LineNo": ""
                }
            ]
        },
        "StatusValidation": {
            "CmdType": "StatusValidation",
            "UtcRequest_ID": "",
            "Device_MAC_ID": "",
            "TableName": table_status,
            "ColumnsName": [
                {
                    "APoNumberId": "",
                    "EMainId": "",
                    "DeviceSerialNo": "",
                    "RowCreationTimeStamp": "",
                    "RowUpdationTimeStamp": "",
                    "PowerSupplyBoardTest": "",
                    "LogicBoardTest": "",
                    "DisplayBoardTest": "",
                    "PowerOnStageTest": "",
                    "HVTest": "",
                    "HRTTest": "",
                    "FunctionalTest": "",
                    "PackingStage": "",
                    "ViTest": "",
                    "LinkingStage": ""
                }
            ]
        },
        "ReportStore": {
            "CmdType": "ReportStore",
            "UtcRequest_ID": "",
            "Device_MAC_ID": "",
            "TableName": table_report,
            "ColumnsName": [
                {
                    "APoNumberId": "",
                    "RowCreationTimeStamp": "",
                    "RowUpdationTimeStamp": "",
                    "WifiMasterMacid": "",
                    "WifiDate": "",
                    "WifiTime": "",
                    "PlcJigProductionLineNo": "",
                    "DeviceSerialNo": "",
                    "TaktTime": "",
                    "JigUid": "",
                    "WireOrigin": "",
                    "ViTest": ""
                }
            ]
        }
    }


def get_all_payloads(device_serial_no=None, apo_number_id=None, takt_time=0.0, wire_origin_pass=True, vi_test_pass=True, mac_id=None):
    """
    Returns all 4 required PMS payloads in one call.
    """
    if not mac_id:
        mac_id = get_pc_mac_address()

    # Accept a complete QR string in device_serial_no.
    # if device_serial_no and any(
    #     key in str(device_serial_no).lower() for key in ("ld:", "id:", "sr:")
    # ):
    #     apo_number_id, device_serial_no = parse_sticker(device_serial_no)

    if device_serial_no is None or not str(device_serial_no).strip() or str(device_serial_no).strip().upper() in ("NONE", "N/A"):
        raise ValueError("Device serial number is required.")
    if apo_number_id is None or not str(apo_number_id).strip() or str(apo_number_id).strip().upper() in ("NONE", "N/A"):
        raise ValueError("APO number is required.")

    _, p1 = build_device_autowhitelisting(mac_id)
    _, p2 = build_serial_no_validation(device_serial_no, apo_number_id, mac_id)
    _, p3 = build_status_validation(device_serial_no, apo_number_id, mac_id)
    _, p4 = build_report_store(device_serial_no, apo_number_id, takt_time, wire_origin_pass, vi_test_pass, mac_id)

    return {
        "mac_address": mac_id,
        "device_serial_no": device_serial_no,
        "apo_number_id": apo_number_id,
        "DeviceAutoWhitelisting": p1,
        "SerialNoValidation": p2,
        "StatusValidation": p3,
        "ReportStore": p4
    }


def save_payload_to_file(payload, name_prefix="payload"):
    """
    Saves a payload JSON to Result/PMS_Payloads/<prefix>_<timestamp>.json
    """
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    filepath = os.path.join(OUTPUT_DIR, f"{name_prefix}_{ts}.json")
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=4)
    return filepath


def save_pms_payload(payload, payload_type):
    """
    Save an outgoing PMS payload as a timestamped TXT file.
    """
    payload_folders = {
        "DeviceAutoWhitelisting": "DeviceAutoWhitelisting",
        "SerialNoValidation": "SerialNoValidation",
        "StatusValidation": "StatusValidation",
        "ReportStore": "ReportStore"
    }

    if payload_type not in payload_folders:
        raise ValueError(f"Unknown PMS payload type: {payload_type}")

    # Create the PAYLOADS directory alongside app.py.
    # if getattr(sys, "frozen", False):
    #     payload_base_dir = os.path.dirname(sys.executable)
    # else:
    #     payload_base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    # payload_root = os.path.join(payload_base_dir, "PAYLOADS")

    # Store PAYLOADS inside _internal in the packaged application.
    if getattr(sys, "frozen", False):
        payload_base_dir = sys._MEIPASS
    else:
        payload_base_dir = os.path.dirname(
            os.path.dirname(os.path.abspath(__file__))
        )

    payload_root = os.path.join(payload_base_dir, "PAYLOADS")

    # Select the folder for this payload.
    folder_name = payload_folders[payload_type]
    payload_folder = os.path.join(payload_root, folder_name)
    os.makedirs(payload_folder, exist_ok=True)

    # Generate a unique date-and-time filename.
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S_%f")
    filename = f"{timestamp}.txt"
    filepath = os.path.join(payload_folder, filename)

    # Save the complete payload as formatted JSON text.
    with open(filepath, "w", encoding="utf-8") as file:
        file.write(f"PAYLOAD TYPE: {payload_type}\n")
        file.write(f"DATE AND TIME: {datetime.now()}\n\n")
        json.dump(payload, file, indent=4, ensure_ascii=False)

    print(f"[PMS PAYLOAD] Saved: {filepath}")
    return filepath


if __name__ == "__main__":
    print("\n" + "=" * 70)
    print("SELEC CONTROLS - PMS JSON OUTPUT GENERATOR")
    print("=" * 70)

    mac = get_pc_mac_address()
    print(f"[*] Detected Machine Physical MAC Address: {mac}")

    cfg = load_or_create_config()
    print(f"[*] Loaded Configuration: {json.dumps(cfg, indent=2)}")

    # Supply explicit identity values for this manual test.
    sample_serial = input("Enter device serial number for the test: ").strip()
    sample_apo = input("Enter APO number for the test: ").strip()
    if not sample_serial or not sample_apo:
        raise ValueError("Both device serial number and APO number are required for the test.")

    sample_takt_time = 41.272
    sample_wire_pass = True
    sample_vi_pass = True

    print("\n--- 1. DeviceAutoWhitelisting Payload ---")
    _, p1 = build_device_autowhitelisting(mac)
    print(json.dumps(p1, indent=2))
    save_payload_to_file(p1, "1_DeviceAutoWhitelisting")

    print("\n--- 2. SerialNoValidation Payload ---")
    _, p2 = build_serial_no_validation(sample_serial, sample_apo, mac)
    print(json.dumps(p2, indent=2))
    save_payload_to_file(p2, "2_SerialNoValidation")

    print("\n--- 3. StatusValidation Payload ---")
    _, p3 = build_status_validation(sample_serial, sample_apo, mac)
    print(json.dumps(p3, indent=2))
    save_payload_to_file(p3, "3_StatusValidation")

    print("\n--- 4. ReportStore Payload (Test Result Output) ---")
    _, p4 = build_report_store(sample_serial, sample_apo, sample_takt_time, sample_wire_pass, sample_vi_pass, mac)
    print(json.dumps(p4, indent=2))
    save_payload_to_file(p4, "4_ReportStore")

    print("\n" + "=" * 70)
    print(f"[SUCCESS] All JSON payloads successfully generated and saved to: {OUTPUT_DIR}")
    print("=" * 70 + "\n")