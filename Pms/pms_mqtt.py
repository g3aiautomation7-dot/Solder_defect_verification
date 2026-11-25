import json
import queue
import threading
import time

import paho.mqtt.client as mqtt

from Pms.pms_json_manager import (
    build_device_autowhitelisting,
    build_serial_no_validation,
    build_status_validation,
    build_empty_report_store,
    load_or_create_config,
    get_pc_mac_address,
    get_thinclient_uid,
    parse_sticker,
    save_pms_payload,
)

# CONFIGURATION
_config = load_or_create_config()

# Broker settings
BROKER_IP = _config.get("pmsBrokerIp", "127.0.0.1")
def _safe_port(value, default=1883):
    """Return a valid port number, or the default if the value is unusable."""
    try:
        port = int(value)
        return port if 1 <= port <= 65535 else default
    except (TypeError, ValueError):
        return default


BROKER_PORT = _safe_port(_config.get("pmsBrokerPort", 1883))

# MQTT credentials from external JSON
MQTT_USERNAME = _config.get("pmsBrokerUsername", "")
MQTT_PASSWORD = _config.get("pmsBrokerPassword", "")

# Device MAC address
DEVICE_MAC = get_pc_mac_address()

PUBLISH_TOPIC_PREFIX = _config.get(
    "pmsPublishTopicPrefix", "SELEC/PMS/PUB/G7"
).rstrip("/")

SUBSCRIBE_TOPIC_PREFIX = _config.get(
    "pmsSubscribeTopicPrefix", "SELEC/PMS/SUB/G7"
).rstrip("/")

# Build device-specific topics
PUBLISH_TOPIC = f"{PUBLISH_TOPIC_PREFIX}/{DEVICE_MAC}"
RESPONSE_TOPIC = f"{SUBSCRIBE_TOPIC_PREFIX}/{DEVICE_MAC}"


# for payloads
PAYLOAD_PUBLISH_TOPIC = f"{SUBSCRIBE_TOPIC_PREFIX}/{DEVICE_MAC}"
PAYLOAD_RESPONSE_TOPIC = f"{PUBLISH_TOPIC_PREFIX}/{DEVICE_MAC}"


print(f"[PMS MQTT] Broker: {BROKER_IP}:{BROKER_PORT}")
print(f"[PMS MQTT] Device MAC: {DEVICE_MAC}")
print(f"[PMS MQTT] Publish topic: {PUBLISH_TOPIC}")
print(f"[PMS MQTT] Subscribe topic: {RESPONSE_TOPIC}")

def get_pms_timeouts():
    """Load required timeout values from pms_config.json."""
    cfg = load_or_create_config()

    try:
        conn_timeout = float(cfg["pmsConnectionTimeout"])
        server_response_timeout = float(
            cfg["pmsServerResponseTimeout"]
        )
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError(
            "Missing or invalid PMS timeout configuration. "
            "Set pmsConnectionTimeout and "
            "pmsServerResponseTimeout in pms_config.json."
        ) from exc

    if conn_timeout <= 0 or server_response_timeout <= 0:
        raise ValueError("PMS timeout values must be greater than zero.")

    return conn_timeout, server_response_timeout

try:
    CONNECTION_TIMEOUT, SERVER_RESPONSE_TIMEOUT = get_pms_timeouts()
except Exception as _cfg_err:
    CONNECTION_TIMEOUT, SERVER_RESPONSE_TIMEOUT = 8.0, 15.0
    print(f"[PMS MQTT] WARNING: pms_config.json problem: {_cfg_err}")
    print("[PMS MQTT] Using temporary default timeouts until the file is fixed.")

print(
    f"[PMS MQTT] Timeouts: "
    f"Connection={CONNECTION_TIMEOUT}s | "
    f"All server payload responses={SERVER_RESPONSE_TIMEOUT}s"
)


class PMSMQTTClient:
    def __init__(self):
        self.client = mqtt.Client(
            callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
            client_id=f"SelecInspection-{DEVICE_MAC}",
        )

        # Configure authentication before connecting.
        if MQTT_USERNAME:
            self.client.username_pw_set(
                username=MQTT_USERNAME,
                password=MQTT_PASSWORD,
            )

        self.connected = threading.Event()
        self.subscribed = threading.Event()
        self.messages = queue.Queue()

        self.client.on_connect = self._on_connect
        self.client.on_disconnect = self._on_disconnect
        self.client.on_subscribe = self._on_subscribe
        self.client.on_message = self._on_message

        self.loop_started = False
        self.lock = threading.Lock()
        self.last_error = None
        self.stop_event = threading.Event()

    # STATUS FOR FLASK UI
    def get_connection_status(self):
        is_connected = self.connected.is_set() and self.subscribed.is_set()

        cfg = load_or_create_config()
        active_broker_ip = cfg.get("pmsBrokerIp", BROKER_IP)
        active_broker_port = _safe_port(cfg.get("pmsBrokerPort", BROKER_PORT), BROKER_PORT)

        # A bad pms_config.json must not make the status endpoint fail.
        try:
            conn_timeout, server_response_timeout = get_pms_timeouts()
        except Exception:
            conn_timeout, server_response_timeout = CONNECTION_TIMEOUT, SERVER_RESPONSE_TIMEOUT

        return {
            "connected": is_connected,
            "status": "connected" if is_connected else "disconnected",
            "broker_ip": active_broker_ip,
            "broker_port": active_broker_port,
            "device_mac": DEVICE_MAC,
            "subscribed": self.subscribed.is_set(),
            "server_response_timeout": server_response_timeout,
            "connection_timeout": conn_timeout,
            "error": self.last_error,
        }

    # MQTT CALLBACKS
    def _on_connect(self, client, userdata, flags, reason_code, properties):
        if reason_code.is_failure:
            self.last_error = f"Connection rejected: {reason_code}"
            self.connected.clear()
            self.subscribed.clear()

            print(f"[PMS MQTT] {self.last_error}")
            return

        self.last_error = None
        self.connected.set()

        print(f"[PMS MQTT] Connected to {BROKER_IP}:{BROKER_PORT}")

        # result, _ = client.subscribe(RESPONSE_TOPIC, qos=1)  check 2
        result, _ = client.subscribe(
            [
                (RESPONSE_TOPIC, 1),
                # (RESPONSE_TOPIC, 1),  #payload response
            ]
        )

        if result != mqtt.MQTT_ERR_SUCCESS:
            self.last_error = f"Subscribe request failed with code {result}"
            self.subscribed.clear()
            print(f"[PMS MQTT] {self.last_error}")

    def _on_disconnect(
        self,
        client,
        userdata,
        disconnect_flags,
        reason_code,
        properties,
    ):
        self.connected.clear()
        self.subscribed.clear()

        if reason_code.is_failure:
            self.last_error = f"Unexpected disconnection: {reason_code}"
            print(f"[PMS MQTT] {self.last_error}")
        else:
            print(f"[PMS MQTT] Disconnected: {reason_code}")

    def _on_subscribe(
        self,
        client,
        userdata,
        mid,
        reason_code_list,
        properties,
    ):
        if all(not code.is_failure for code in reason_code_list):
            self.subscribed.set()
            self.last_error = None

            print(f"[PMS MQTT] Subscribed to {RESPONSE_TOPIC}")
        else:
            self.subscribed.clear()
            self.last_error = "PMS response topic subscription rejected."

            print(f"[PMS MQTT] {self.last_error}")

    def _on_message(self, client, userdata, msg):
        text = msg.payload.decode(
            "utf-8",
            errors="replace",
        )

        print(f"[PMS MQTT] Received on {msg.topic}: {text}")

        self.messages.put(
            {
                "topic": msg.topic,
                "payload": text,
                "received_at": time.monotonic(),
            }
        )

    # CONNECT TO PMS MQTT BROKER
    def connect(self):
        if self.connected.is_set() and self.subscribed.is_set():
            print("[CHECKPOINT 1/4] PMS MQTT: Already connected and subscribed.")
            return

        self.last_error = None

        try:
            cfg = load_or_create_config()
            active_broker_ip = cfg.get("pmsBrokerIp", BROKER_IP)
            active_broker_port = int(cfg.get("pmsBrokerPort", BROKER_PORT))
            conn_timeout, _ = get_pms_timeouts()

            print("\n" + "=" * 65)
            print("[CHECKPOINT 1/4] PMS MQTT CONNECTION STARTED")
            print(f"[PMS MQTT] Broker: {active_broker_ip}:{active_broker_port}")
            print("[PMS MQTT] Starting connection checks...")
            print("=" * 65)

            if not self.loop_started:
                print("[PMS MQTT] Initiating broker connection...")

                self.client.connect(
                    active_broker_ip,
                    active_broker_port,
                    keepalive=60,
                )

                self.client.loop_start()
                self.loop_started = True
                print("[PMS MQTT] MQTT network loop started.")

            print("[PMS MQTT] Waiting for broker connection confirmation...")

            if not self.connected.wait(conn_timeout):
                error = (
                    self.last_error
                    or f"Connection timed out to "
                    f"{active_broker_ip}:{active_broker_port} "
                    f"after {conn_timeout:g}s"
                )
                self.last_error = error
                raise TimeoutError(error)

            print("[CHECKPOINT 2/4] BROKER CONNECTION SUCCESSFUL")

            print(
                f"[PMS MQTT] Waiting for response-topic subscription: "
                # f"{RESPONSE_TOPIC}"  check 3
                f"{RESPONSE_TOPIC} and {RESPONSE_TOPIC}"  # payload response 
            )

            if not self.subscribed.wait(conn_timeout):
                error = (
                    self.last_error
                    or "PMS response-topic subscription was not confirmed "
                    f"within {conn_timeout:g}s."
                )
                self.last_error = error
                raise TimeoutError(error)

            print("[CHECKPOINT 3/4] RESPONSE TOPIC SUBSCRIBED")
            print("[PMS MQTT] Ready to publish payloads and receive responses.")
            print("=" * 65 + "\n")

        except Exception as exc:
            self.last_error = str(exc)
            print("[CHECKPOINT FAILED] PMS MQTT CONNECTION FAILED")
            print(f"[PMS MQTT] Reason: {self.last_error}")
            print("=" * 65)
            raise

    # MESSAGE QUEUE
    def _clear_pending_messages(self):
        while True:
            try:
                self.messages.get_nowait()
            except queue.Empty:
                break

    # BACKGROUND MQTT CONNECTION AT APPLICATION STARTUP
    def start_background_connection(self, retry_interval=5):
        """
        Start MQTT connection independently of QR validation.
        Retry automatically if the broker is unavailable at startup.
        """

        if (
            hasattr(self, "connection_thread")
            and self.connection_thread.is_alive()
        ):
            return

        self.stop_event.clear()

        def connection_worker():

            print("[PMS MQTT] Background connection worker started.")

            while not self.stop_event.is_set():

                if self.connected.is_set() and self.subscribed.is_set():
                    self.stop_event.wait(2)
                    continue

                try:
                    print("[PMS MQTT] Connecting to broker in background...")

                    self.connect()

                    print(
                        "[PMS MQTT] Background connection established."
                    )

                except Exception as exc:

                    if self.stop_event.is_set():
                        break

                    print(
                        f"[PMS MQTT] Background connection failed: {exc}"
                    )

                    print(
                        f"[PMS MQTT] Retrying in {retry_interval} seconds..."
                    )

                    self.stop_event.wait(retry_interval)

            print("[PMS MQTT] Background connection worker stopped.")

        self.connection_thread = threading.Thread(
            target=connection_worker,
            name="PMS-MQTT-Connection",
            daemon=True,
        )

        self.connection_thread.start()


    def stop_background_connection(self):
        """
        Stop the background MQTT worker and disconnect cleanly.
        """

        print("[PMS MQTT] Starting shutdown...")

        # Stop the background retry worker.
        self.stop_event.set()

        # Disconnect from the broker.
        try:
            if self.client.is_connected():
                self.client.disconnect()
                print("[PMS MQTT] Broker disconnected.")

        except Exception as exc:
            print(f"[PMS MQTT] Disconnect warning: {exc}")

        # Stop the Paho MQTT network loop.
        try:
            if self.loop_started:
                self.client.loop_stop()
                self.loop_started = False

        except Exception as exc:
            print(f"[PMS MQTT] Network loop shutdown warning: {exc}")

        # Wait for the background worker to finish.
        worker = getattr(self, "connection_thread", None)

        if (
            worker
            and worker.is_alive()
            and worker is not threading.current_thread()
        ):
            worker.join(timeout=10)

        self.connected.clear()
        self.subscribed.clear()

        print("[PMS MQTT] Shutdown completed.")

    # PUBLISH JSON PAYLOAD
    def publish_json(self, payload):
        if not (self.connected.is_set() and self.subscribed.is_set()):
            raise ConnectionError(
                "Cannot publish: MQTT is not connected and subscribed."
            )

        info = self.client.publish(
            PUBLISH_TOPIC,  # check 1 payload publish
            json.dumps(payload),
            qos=1,
        )

        if info.rc != mqtt.MQTT_ERR_SUCCESS:
            raise RuntimeError(f"MQTT publish failed with code {info.rc}")

        info.wait_for_publish(timeout=10)

        if not info.is_published():
            raise TimeoutError("MQTT publish was not confirmed by the broker.")

        print(
            f"[PMS MQTT] Published {payload.get('CmdType')} to {PUBLISH_TOPIC}" #payload publish
        )
        print(f"[PMS MQTT] Request ID: {payload.get('UtcRequest_ID')}")


    # VALIDATE ONE COMMAND
    def validate(self, command_name, payload):
        """
        Publish one validation command and wait for a
        ResponseFromServer message with the matching
        UtcRequest_ID and CONFIG SUCCESSFUL status.
        """

        with self.lock:
            self.connect()
            self._clear_pending_messages()

            request_id = str(payload.get("UtcRequest_ID", "")).strip()

            if not request_id:
                raise ValueError(f"{command_name} payload has no UtcRequest_ID.")

            print("\n" + "=" * 55)
            print(f"[PMS MQTT] Starting: {command_name}")
            print(f"[PMS MQTT] Expected ID: {request_id}")
            print("=" * 55)

            # self.publish_json(payload)

            try:
                save_pms_payload(payload, command_name)
            except Exception as e:
                print(f"[PMS PAYLOAD] Could not save {command_name}: {e}")

            self.publish_json(payload)

            _, server_response_timeout = get_pms_timeouts()
            deadline = time.monotonic() + server_response_timeout

            while time.monotonic() < deadline:
                remaining = deadline - time.monotonic()

                try:
                    msg = self.messages.get(timeout=max(0.1, remaining))
                except queue.Empty:
                    break

                try:
                    response = json.loads(msg["payload"])
                except (json.JSONDecodeError, TypeError):
                    print("[PMS MQTT] Ignoring non-JSON response.")
                    continue

                response_type = str(response.get("CmdType", "")).strip()

                if response_type.upper() != "RESPONSEFROMSERVER":
                    print(f"[PMS MQTT] Ignoring unexpected CmdType: {response_type}")
                    continue

                response_id = str(response.get("UtcRequest_ID", "")).strip()

                if response_id != request_id:
                    print(
                        "[PMS MQTT] Ignoring response with "
                        f"mismatched ID: {response_id}"
                    )
                    continue

                status = str(response.get("RequestStatus", "")).strip()

                print(f"[PMS MQTT] Matching response received for {command_name}")
                print(f"[PMS MQTT] RequestStatus: {status}")

                if status.upper() == "CONFIG SUCCESSFUL":
                    print(f"[PMS MQTT] {command_name}: SUCCESS")
                    return response

                raise RuntimeError(
                    f"{command_name} failed. "
                    f"Server status: {status or 'Missing status'}"
                )

            raise TimeoutError(
                f"No matching response for "
                f"{command_name} within "
                f"{server_response_timeout:g} seconds (server timeout reached)."
            )

    # SEQUENTIAL VALIDATION WORKFLOW
    def run_startup_validation(
        self,
        device_serial_no=None,
        apo_number_id=None,
    ):
        """
        Run PMS validations in sequence.
        Inspection is authorized only if all required validations succeed.

        Device serial number and APO number are mandatory.
        No automatic identity defaults are permitted.
        """

        config = load_or_create_config()
        mac_id = get_pc_mac_address()

        # STEP 0: PARSE QR CODE IF A COMPLETE QR STRING IS PROVIDED

        # if device_serial_no and any(
        #     key in str(device_serial_no).lower()
        #     for key in ["ld:", "id:", "sr:"]
        # ):
        #     parsed_apo, parsed_serial = parse_sticker(device_serial_no)

        #     apo_number_id = parsed_apo
        #     device_serial_no = parsed_serial

        # STEP 0.1: VALIDATE REQUIRED IDENTITY FIELDS
  
        if (
            device_serial_no is None
            or not str(device_serial_no).strip()
            or str(device_serial_no).strip().upper() in ("NONE", "N/A")
        ):
            raise ValueError("Device serial number is required.")

        if (
            apo_number_id is None
            or not str(apo_number_id).strip()
            or str(apo_number_id).strip().upper() in ("NONE", "N/A")
        ):
            raise ValueError("APO number is required.")

        # Normalize identity values.
        device_serial_no = str(device_serial_no).strip()
        apo_number_id = str(apo_number_id).strip()

        print("[PMS MQTT] Device serial number:", device_serial_no)
        print("[PMS MQTT] APO number:", apo_number_id)

        # STEP 0.2: CONNECT TO PMS MQTT BROKER

        self.connect()

        print("\n")
        print("#" * 60)
        print("[PMS MQTT] STARTING VALIDATION SEQUENCE")
        print("#" * 60)

        # STEP 1: DEVICE AUTO WHITELISTING

        _, payload_1 = build_device_autowhitelisting(
            mac_id=mac_id,
        )

        resp_1 = self.validate(
            "DeviceAutoWhitelisting",
            payload_1,
        )

        print(
            "[PMS MQTT] Step 1 passed. "
            "Proceeding to SerialNoValidation."
        )

        # STEP 2: SERIAL NUMBER VALIDATION

        _, payload_2 = build_serial_no_validation(
            device_serial_no=device_serial_no,
            apo_number_id=apo_number_id,
            mac_id=mac_id,
        )

        resp_2 = self.validate(
            "SerialNoValidation",
            payload_2,
        )

        print(
            "[PMS MQTT] Step 2 passed. "
            "Proceeding to StatusValidation."
        )

        # STEP 3: STATUS VALIDATION

        cfg = load_or_create_config()

        ValidationStatus = int(cfg["ValidationStatus"])

        print(
            f"[PMS MQTT] ValidationStatus = {ValidationStatus}"
        )

        payload_3 = None
        resp_3 = None

        if ValidationStatus == 0:

            _, payload_3 = build_status_validation(
                device_serial_no=device_serial_no,
                apo_number_id=apo_number_id,
                mac_id=mac_id,
            )

            resp_3 = self.validate(
                "StatusValidation",
                payload_3,
            )

            print("[PMS MQTT] Step 3 passed.")

        else:
            print(
                "[PMS MQTT] Status Validation skipped "
                "(ValidationStatus=1)."
            )

        # STEP 4: PREPARE EMPTY REPORT STORE
        payload_4 = build_empty_report_store(
            device_serial_no=device_serial_no,
            apo_number_id=apo_number_id,
            mac_id=mac_id,
        )


        # FINAL RESULT
        print("\n")
        print("#" * 60)

        if ValidationStatus == 0:
            print("[PMS MQTT] ALL THREE VALIDATIONS SUCCESSFUL")
            message = "All three PMS validations successful."

        else:
            print("[PMS MQTT] DEVICE AND SERIAL VALIDATIONS SUCCESSFUL")
            print("[PMS MQTT] Status Validation skipped.")
            message = (
                "Device and Serial validations successful. "
                "Status Validation skipped."
            )

        print("[PMS MQTT] Inspection is authorized to start.")
        print("#" * 60)

        return {
            "success": True,
            "message": message,
            "payloads": {
                "DeviceAutoWhitelisting": payload_1,
                "SerialNoValidation": payload_2,
                "StatusValidation": payload_3,
                "ReportStore": payload_4,
            },
            "server_responses": {
                "DeviceAutoWhitelisting": resp_1,
                "SerialNoValidation": resp_2,
                "StatusValidation": resp_3,
            },
        }

    # PUBLISH FINAL INSPECTION REPORT

    def publish_report(self, payload):
        """
        Publish ReportStore and wait for a matching ResponseFromServer.

        Retries up to 3 total publish attempts if no matching response
        is received. A matching rejection is returned immediately.
        """

        MAX_ATTEMPTS = 3

        with self.lock:
            self.connect()
            self._clear_pending_messages()

            request_id = str(payload.get("UtcRequest_ID", "")).strip()

            if not request_id:
                raise ValueError("ReportStore payload has no UtcRequest_ID.")

            # _, _, report_timeout = get_pms_timeouts()
            _, server_response_timeout = get_pms_timeouts()

            try:
                save_pms_payload(payload, "ReportStore")
            except Exception as e:
                print(f"[PMS PAYLOAD] Could not save ReportStore: {e}")

            for attempt in range(1, MAX_ATTEMPTS + 1):
                print(
                    f"[PMS MQTT] ReportStore attempt "
                    f"{attempt}/{MAX_ATTEMPTS}; "
                    f"Request ID: {request_id}"
                )

                # Republish the same payload with the same request ID.
                self.publish_json(payload)

                deadline = time.monotonic() + server_response_timeout

                while time.monotonic() < deadline:
                    remaining = deadline - time.monotonic()

                    try:
                        msg = self.messages.get(timeout=max(0.1, remaining))
                    except queue.Empty:
                        break

                    try:
                        response = json.loads(msg["payload"])
                    except (json.JSONDecodeError, TypeError):
                        print("[PMS MQTT] Ignoring non-JSON ReportStore response.")
                        continue

                    response_type = str(response.get("CmdType", "")).strip()

                    if response_type.upper() != "RESPONSEFROMSERVER":
                        print(
                            "[PMS MQTT] Ignoring unrelated response "
                            f"CmdType: {response_type}"
                        )
                        continue

                    response_id = str(response.get("UtcRequest_ID", "")).strip()

                    if response_id != request_id:
                        print(
                            "[PMS MQTT] Ignoring response with "
                            f"mismatched Request ID: {response_id}"
                        )
                        continue

                    status = str(response.get("RequestStatus", "")).strip()

                    if status.upper() in {
                        "CONFIG SUCCESSFUL",
                        "DATA SAVED SUCCESSFULLY",
                    }:
                        print("[PMS MQTT] ReportStore accepted by PMS.")
                        return {
                            "received": True,
                            "accepted": True,
                            "request_id": request_id,
                            "request_status": status,
                            "topic": msg["topic"],
                            "payload": response,
                            "attempts": attempt,
                        }

                    # A matching response arrived, but it did not
                    # confirm success. Treat it as a rejection.
                    reason = next(
                        (
                            str(response[key]).strip()
                            for key in (
                                "Reason",
                                "Message",
                                "ErrorMessage",
                                "Error",
                                "Description",
                                "ResponseMessage",
                            )
                            if response.get(key) not in (None, "")
                        ),
                        status or "PMS did not confirm ReportStore success.",
                    )

                    print(
                        "[PMS MQTT] ReportStore was not accepted. "
                        f"Status: {status}; Reason: {reason}"
                    )

                    return {
                        "received": True,
                        "accepted": False,
                        "request_id": request_id,
                        "request_status": status,
                        "reason": reason,
                        "topic": msg["topic"],
                        "payload": response,
                        "attempts": attempt,
                    }

                print(
                    f"[PMS MQTT] No matching ReportStore response "
                    f"during attempt {attempt}/{MAX_ATTEMPTS}."
                )

            return {
                "received": False,
                "accepted": False,
                "request_id": request_id,
                "message": (
                    "No matching ReportStore response received "
                    f"after {MAX_ATTEMPTS} attempts."
                ),
                "attempts": MAX_ATTEMPTS,
            }


# One shared client for the Flask process
pms_mqtt = PMSMQTTClient()