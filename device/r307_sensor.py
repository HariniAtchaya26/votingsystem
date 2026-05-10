"""
R307 Optical Fingerprint Sensor Driver

Communicates with the R307 module over USB serial (virtual COM port).
Uses the pyfingerprint library for the ZhianTec/Grow UART protocol.

FLOW (Enrollment):
  1. Auto-detect R307 on available COM ports
  2. Capture finger image (user places finger)
  3. Convert image to characteristics (slot 1)
  4. User lifts and re-places finger
  5. Capture second image, convert to characteristics (slot 2)
  6. Create template from both characteristic buffers
  7. Store template on sensor → returns position ID (0-999)

FLOW (Search / Verify):
  1. Capture finger image
  2. Convert to characteristics
  3. Sensor searches all stored templates internally
  4. Returns matching position + confidence score
"""
import time
import serial
import serial.tools.list_ports
from config.settings import R307_BAUD_RATE, R307_ADDRESS, R307_PASSWORD, R307_PORT
from config.constants import R307_MAX_TEMPLATES, R307_SCAN_TIMEOUT

try:
    from pyfingerprint.pyfingerprint import PyFingerprint as _PyFingerprint
    HAS_PYFINGERPRINT = True
except ImportError:
    _PyFingerprint = None
    HAS_PYFINGERPRINT = False


def _create_sensor(port, baud, address, password):
    """Create PyFingerprint instance with Windows workaround.

    The upstream PyFingerprint.__init__ opens the port, closes it, then
    re-opens — which causes 'Access Denied' on Windows due to a race
    condition.  We pre-open the serial port ourselves and patch it in."""
    ser = serial.Serial(port=port, baudrate=baud,
                        bytesize=serial.EIGHTBITS, timeout=2)
    # Build the object without triggering __init__'s serial open
    obj = object.__new__(_PyFingerprint)
    obj._PyFingerprint__address = address
    obj._PyFingerprint__password = password
    obj._PyFingerprint__serial = ser
    return obj


class R307Sensor:
    """Driver for the R307 optical fingerprint sensor over USB serial."""

    def __init__(self, port=None, baud=None, address=None, password=None):
        self._port = port or R307_PORT
        self._baud = baud or R307_BAUD_RATE
        self._address = address if address is not None else R307_ADDRESS
        self._password = password if password is not None else R307_PASSWORD
        self._sensor = None

    # ── Connection ──────────────────────────────────────────

    @staticmethod
    def _detect_and_connect(baud, address, password):
        """Scan COM ports and return (port, sensor) for the first R307 found.
        Returns (None, None) if no sensor is found."""
        if not HAS_PYFINGERPRINT:
            return None, None

        ports = list(serial.tools.list_ports.comports())

        known_chips = ["cp210", "ch340", "ch341", "ftdi", "usb serial",
                       "usb-serial", "prolific"]
        prioritized = []
        others = []
        for p in ports:
            desc = (p.description or "").lower()
            hwid = (p.hwid or "").lower()
            if any(chip in desc or chip in hwid for chip in known_chips):
                prioritized.append(p.device)
            else:
                others.append(p.device)

        for port in prioritized + others:
            try:
                sensor = _create_sensor(port, baud, address, password)
                if sensor.verifyPassword():
                    return port, sensor
                sensor._PyFingerprint__serial.close()
            except Exception:
                try:
                    sensor._PyFingerprint__serial.close()
                except Exception:
                    pass
                continue

        return None, None

    @staticmethod
    def auto_detect():
        """Scan COM ports to find the R307 sensor. Returns port name or None."""
        port, sensor = R307Sensor._detect_and_connect(
            R307_BAUD_RATE, R307_ADDRESS, R307_PASSWORD)
        if sensor:
            try:
                sensor._PyFingerprint__serial.close()
            except Exception:
                pass
        return port

    def connect(self):
        """Connect to the R307 sensor. Auto-detects port if not specified."""
        if not HAS_PYFINGERPRINT:
            return False

        if self._port:
            # Direct connection to specified port
            try:
                self._sensor = _create_sensor(self._port, self._baud,
                                             self._address, self._password)
                if not self._sensor.verifyPassword():
                    self._sensor = None
                    return False
                return True
            except Exception:
                self._sensor = None
                return False

        # Auto-detect: find and keep the connection open (no double-open)
        port, sensor = self._detect_and_connect(
            self._baud, self._address, self._password)
        if port and sensor:
            self._port = port
            self._sensor = sensor
            return True

        return False

    def disconnect(self):
        """Close the serial connection."""
        if self._sensor is not None:
            try:
                self._sensor = None
            except Exception:
                pass

    def is_connected(self):
        """Check if sensor is currently connected and responsive."""
        if self._sensor is None:
            return False
        try:
            return self._sensor.verifyPassword()
        except Exception:
            # Don't kill the connection on a transient serial error.
            # The sensor may still be physically connected — let the
            # actual operation (enroll/search) handle retries.
            return self._sensor is not None

    @property
    def port(self):
        return self._port

    # ── Enrollment ──────────────────────────────────────────

    def enroll_finger(self, on_status=None):
        """Enroll a new fingerprint. Requires two scans of the same finger.

        Args:
            on_status: Optional callback(message: str) for UI updates.

        Returns:
            Template position ID (0-999) on success, or None on failure.
        """
        print(f"[R307] enroll_finger called, sensor={self._sensor is not None}")
        if self._sensor is None:
            print("[R307] enroll_finger: sensor is None, aborting")
            return None

        def status(msg):
            print(f"[R307] enroll: {msg}")
            if on_status:
                on_status(msg)

        max_retries = 3

        for attempt in range(1, max_retries + 1):
            try:
                # --- First scan ---
                status("Place finger firmly on sensor...")
                if not self._wait_for_finger(timeout=R307_SCAN_TIMEOUT):
                    status("Timeout — no finger detected")
                    return None

                self._sensor.convertImage(0x01)
                print(f"[R307] First scan OK (attempt {attempt})")

                status("Remove finger...")
                if not self._wait_for_finger_remove(timeout=R307_SCAN_TIMEOUT):
                    status("Timeout — please remove finger")
                    return None

                # --- Second scan (with retries for bad image) ---
                for scan2 in range(3):
                    status("Place same finger again (press firmly)...")
                    if not self._wait_for_finger(timeout=R307_SCAN_TIMEOUT):
                        status("Timeout — no finger detected")
                        return None

                    try:
                        self._sensor.convertImage(0x02)
                        print(f"[R307] Second scan OK")
                        break
                    except Exception as e2:
                        print(f"[R307] Second scan failed ({scan2+1}/3): {e2}")
                        if scan2 < 2:
                            status("Bad scan — remove finger and try again...")
                            self._wait_for_finger_remove(timeout=5)
                        else:
                            raise
                else:
                    continue

                # --- Create template from both buffers ---
                self._sensor.createTemplate()
                print("[R307] Template created")

                # --- Store template at next free position ---
                position = self._sensor.storeTemplate()
                status(f"Enrolled at position {position}")
                print(f"[R307] Stored at position {position}")
                return position

            except Exception as e:
                print(f"[R307] enroll EXCEPTION (attempt {attempt}): {type(e).__name__}: {e}")
                if attempt < max_retries:
                    status(f"Failed — retrying ({attempt}/{max_retries})...")
                    self._wait_for_finger_remove(timeout=5)
                else:
                    status(f"Enrollment failed after {max_retries} attempts: {e}")
                    return None

        return None

    # ── Verification / Search ───────────────────────────────

    def search_finger(self, on_status=None):
        """Search for a finger match against all stored templates.

        Args:
            on_status: Optional callback(message: str) for UI updates.

        Returns:
            Tuple (position, confidence) on match, or None if no match.
        """
        if self._sensor is None:
            return None

        def status(msg):
            if on_status:
                on_status(msg)

        try:
            status("Place finger on sensor...")
            if not self._wait_for_finger(timeout=R307_SCAN_TIMEOUT):
                status("Timeout — no finger detected")
                return None

            self._sensor.convertImage(0x01)

            result = self._sensor.searchTemplate()
            position = result[0]
            confidence = result[1]

            if position == -1:
                status("No match found")
                return None

            status(f"Match at position {position} (confidence: {confidence})")
            return (position, confidence)

        except Exception as e:
            status(f"Search failed: {e}")
            return None

    def verify_finger(self, position, on_status=None):
        """Verify a finger against a specific stored template (1:1 match).

        Args:
            position: The template slot to compare against.
            on_status: Optional callback(message: str) for UI updates.

        Returns:
            Tuple (matched: bool, confidence: int).
        """
        if self._sensor is None:
            return (False, 0)

        def status(msg):
            if on_status:
                on_status(msg)

        try:
            status("Place finger on sensor...")
            if not self._wait_for_finger(timeout=R307_SCAN_TIMEOUT):
                status("Timeout — no finger detected")
                return (False, 0)

            self._sensor.convertImage(0x01)

            # Load the stored template into char buffer 2
            self._sensor.loadTemplate(position, 0x02)

            # Compare char buffer 1 (live) with char buffer 2 (stored)
            confidence = self._sensor.compareCharacteristics()

            matched = confidence > 0
            status(f"{'Match' if matched else 'No match'} (confidence: {confidence})")
            return (matched, confidence)

        except Exception as e:
            status(f"Verification failed: {e}")
            return (False, 0)

    # ── Template Management ─────────────────────────────────

    def delete_template(self, position):
        """Delete a stored template by position."""
        if self._sensor is None:
            return False
        try:
            self._sensor.deleteTemplate(position)
            return True
        except Exception:
            return False

    def get_template_count(self):
        """Get the number of stored templates on the sensor."""
        if self._sensor is None:
            return 0
        try:
            return self._sensor.getTemplateCount()
        except Exception:
            return 0

    def get_sensor_info(self):
        """Get sensor information for diagnostics."""
        if self._sensor is None:
            return {"connected": False}

        try:
            return {
                "connected": True,
                "port": self._port,
                "template_count": self._sensor.getTemplateCount(),
                "storage_capacity": R307_MAX_TEMPLATES,
            }
        except Exception:
            return {"connected": False}

    # ── Helpers ─────────────────────────────────────────────

    def _wait_for_finger(self, timeout=None):
        """Wait until a finger is placed on the sensor."""
        timeout = timeout or R307_SCAN_TIMEOUT
        start = time.time()
        while time.time() - start < timeout:
            try:
                if self._sensor.readImage():
                    return True
            except Exception:
                pass
            time.sleep(0.3)
        return False

    def _wait_for_finger_remove(self, timeout=None):
        """Wait until the finger is removed from the sensor."""
        timeout = timeout or R307_SCAN_TIMEOUT
        start = time.time()
        while time.time() - start < timeout:
            try:
                if not self._sensor.readImage():
                    return True
            except Exception:
                pass
            time.sleep(0.3)
        return False
