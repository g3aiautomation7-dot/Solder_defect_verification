
import ctypes
import sys
import threading
import logging

if sys.platform.startswith("win"):
    import ctypes.wintypes

logger = logging.getLogger(__name__)

# Windows API constants
MOD_ALT = 0x0001
MOD_WIN = 0x0008
WM_HOTKEY = 0x0312

HOTKEY_ID = 1
HOTKEY_KEY = ord("U")

# Event is set whenever Win + Alt + U is pressed.
super_admin_hotkey_event = threading.Event()


def register_super_admin_hotkey():

    if not hasattr(ctypes, "windll"):
        logger.warning("Global hotkey is available only on Windows.")
        return

    user32 = ctypes.windll.user32

    def hotkey_listener():

        registered = user32.RegisterHotKey(
            None,
            HOTKEY_ID,
            MOD_WIN | MOD_ALT,
            HOTKEY_KEY
        )

        if not registered:
            logger.error(
                "Unable to register Win + Alt + U global shortcut."
            )
            return

        logger.info(
            "Global shortcut registered: Win + Alt + U"
        )

        msg = ctypes.wintypes.MSG()

        try:
            while True:

                result = user32.GetMessageW(
                    ctypes.byref(msg),
                    None,
                    0,
                    0
                )

                if result <= 0:
                    break

                if msg.message == WM_HOTKEY:
                    if msg.wParam == HOTKEY_ID:
                        print("[HOTKEY] Win + Alt + U detected!")
                        super_admin_hotkey_event.set()

        finally:
            user32.UnregisterHotKey(None, HOTKEY_ID)

    threading.Thread(
        target=hotkey_listener,
        daemon=True,
        name="SuperAdminHotkey"
    ).start()
