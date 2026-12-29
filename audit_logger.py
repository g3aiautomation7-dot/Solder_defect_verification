
import os
import queue
import threading
from datetime import datetime, timezone, timedelta

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
import sys

if getattr(sys, "frozen", False):
    RESOURCE_DIR = sys._MEIPASS
else:
    RESOURCE_DIR = os.path.dirname(os.path.abspath(__file__))

AUDIT_DIR = os.path.join(RESOURCE_DIR, "audit_logs")

def get_audit_file(timestamp):
    date_str = timestamp.strftime("%Y-%m-%d")

    return os.path.join(
        AUDIT_DIR,
        f"inspection_audit_log_{date_str}.xlsx"
    )


# India Standard Time
IST = timezone(timedelta(hours=5, minutes=30))


def initialize_audit_log(audit_file):
    """Create the audit directory and Excel workbook if missing."""

    os.makedirs(AUDIT_DIR, exist_ok=True)

    if os.path.exists(audit_file):
        return

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Inspection Audit"

    headers = [
        "Timestamp",
        "Device Serial ID",
        "Overall Verdict",
        "Remarks",
    ]

    sheet.append(headers)

    for cell in sheet[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill(
            start_color="1F4E78",
            end_color="1F4E78",
            fill_type="solid"
        )
        cell.alignment = Alignment(horizontal="center")

    column_widths = [22, 25, 20, 65]

    for index, width in enumerate(column_widths, start=1):
        sheet.column_dimensions[get_column_letter(index)].width = width

    sheet.freeze_panes = "A2"
    workbook.save(audit_file)


def log_inspection(
    inspection_epoch_ms,
    device_serial_no,
    vi_test_pass,
    remark
):
    """Append one completed inspection to the Excel audit log."""
    # Convert inspection timestamp to IST
    timestamp = datetime.fromtimestamp(
        inspection_epoch_ms / 1000,
        tz=timezone.utc
    ).astimezone(IST)

    # Select the daily audit file
    audit_file = get_audit_file(timestamp)

    # Create today's workbook if it does not exist
    initialize_audit_log(audit_file)

    timestamp_str = timestamp.strftime("%Y-%m-%d %H:%M:%S")

    verdict = "PASS" if vi_test_pass else "FAIL"

    remarks = (
        "All ROIs passed"
        if vi_test_pass
        else str(remark or "").strip()
    )

    workbook = load_workbook(audit_file)
    sheet = workbook["Inspection Audit"]

    sheet.append([
        timestamp_str,
        str(device_serial_no),
        verdict,
        remarks,
    ])

    workbook.save(audit_file)

    print(
        f"[AUDIT LOG] Inspection recorded: "
        f"{device_serial_no} | {verdict}"
    )


_audit_queue = queue.Queue()
_audit_worker_started = False
_audit_worker_lock = threading.Lock()


def _audit_worker():
    while True:
        item = _audit_queue.get()
        try:
            log_inspection(*item)
        except Exception as exc:
            print(f"[AUDIT LOG] Background write failed: {exc}")
        finally:
            _audit_queue.task_done()


def log_inspection_async(
    inspection_epoch_ms,
    device_serial_no,
    vi_test_pass,
    remark
):
    """Queue an inspection audit record for non-blocking background Excel write."""
    global _audit_worker_started
    if not _audit_worker_started:
        with _audit_worker_lock:
            if not _audit_worker_started:
                threading.Thread(
                    target=_audit_worker,
                    name="AuditLogWorker",
                    daemon=True,
                ).start()
                _audit_worker_started = True

    _audit_queue.put((inspection_epoch_ms, device_serial_no, vi_test_pass, remark))
