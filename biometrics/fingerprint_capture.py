import json
import random
import hashlib
from config.constants import (
    FP_MINUTIAE_COUNT_MIN, FP_MINUTIAE_COUNT_MAX,
    FP_MINUTIAE_X_MIN, FP_MINUTIAE_X_MAX,
    FP_MINUTIAE_Y_MIN, FP_MINUTIAE_Y_MAX,
    FP_MODE_REGISTER, FP_MODE_VERIFY,
    R307_CONFIDENCE_THRESHOLD
)
from config.settings import FP_NOISE_DISTANCE_SIGMA, FP_NOISE_ANGLE_SIGMA


class FingerprintData:
    def __init__(self, minutiae_points=None, raw_data=None,
                 template_position=None, confidence=None):
        self.minutiae_points = minutiae_points or []
        self.raw_data = raw_data
        self.template_position = template_position
        self.confidence = confidence

    def to_bytes(self):
        data = {}
        if self.template_position is not None:
            data["template_position"] = self.template_position
        if self.confidence is not None:
            data["confidence"] = self.confidence
        if self.minutiae_points:
            data["minutiae"] = self.minutiae_points
        return json.dumps(data).encode("utf-8")

    @classmethod
    def from_bytes(cls, data):
        parsed = json.loads(data.decode("utf-8"))
        return cls(
            minutiae_points=parsed.get("minutiae", []),
            template_position=parsed.get("template_position"),
            confidence=parsed.get("confidence")
        )

    @property
    def is_r307(self):
        """True if this data came from a real R307 sensor."""
        return self.template_position is not None


class FingerprintCapture:
    def __init__(self, r307_sensor=None):
        self._r307 = r307_sensor

    def is_sensor_connected(self):
        """Check if the R307 USB sensor is connected."""
        if self._r307 is None:
            return False
        return self._r307.is_connected()

    def activate_sensor(self):
        """Try to connect to the R307 sensor."""
        if self._r307 is None:
            return False
        if self._r307.is_connected():
            return True
        return self._r307.connect()

    def capture_fingerprint(self, voter_id=None, mode="register",
                            on_status=None):
        """
        Capture fingerprint using the R307 sensor (real hardware only).

        Args:
            voter_id: The voter's ID.
            mode: "register" to enroll, "verify" to search/match.
            on_status: Optional callback(message: str) for UI updates.

        Returns:
            FingerprintData or None on failure.
        """
        # Try to ensure sensor is available; attempt reconnect if needed
        connected = self.is_sensor_connected()
        print(f"[FP] is_sensor_connected: {connected}")
        if not connected:
            print("[FP] Attempting reconnect...")
            if on_status:
                on_status("Reconnecting to sensor...")
            activated = self.activate_sensor()
            print(f"[FP] activate_sensor: {activated}")
            if not activated:
                print("[FP] FAILED — sensor not available")
                if on_status:
                    on_status("R307 sensor not connected — plug in the sensor")
                return None

        print(f"[FP] Starting capture, mode={mode}")
        if mode == FP_MODE_REGISTER:
            result = self._r307_register(on_status)
        else:
            result = self._r307_verify(on_status)
        print(f"[FP] Capture result: {result}")
        return result

    # ── R307 Sensor Methods ─────────────────────────────────

    def _r307_register(self, on_status=None):
        """Enroll a fingerprint on the R307 sensor.
        First checks if the finger is already enrolled (duplicate check)."""

        def status(msg):
            print(f"[FP] register: {msg}")
            if on_status:
                on_status(msg)

        # Step 1: Check for duplicate — scan finger and search existing templates
        if self._r307.get_template_count() > 0:
            status("Checking for duplicate — place finger...")
            match = self._r307.search_finger(on_status=on_status)
            if match is not None:
                position, confidence = match
                status(f"Fingerprint already registered (position {position})")
                return FingerprintData(
                    template_position=position,
                    confidence=confidence,
                    raw_data={"success": False, "status": "duplicate",
                              "position": position}
                )
            status("No duplicate found — proceeding to enroll")

        # Step 2: Enroll
        position = self._r307.enroll_finger(on_status=on_status)
        if position is None:
            return None

        return FingerprintData(
            template_position=position,
            raw_data={"success": True, "status": "r307_register",
                      "position": position}
        )

    def _r307_verify(self, on_status=None):
        """Search for a matching fingerprint on the R307 sensor."""
        result = self._r307.search_finger(on_status=on_status)
        if result is None:
            return None

        position, confidence = result
        return FingerprintData(
            template_position=position,
            confidence=confidence,
            raw_data={"success": True, "status": "r307_verify",
                      "position": position, "confidence": confidence}
        )

    # ── Simulation Methods (unchanged) ──────────────────────

    def _voter_seed(self, voter_id):
        """Derive a deterministic seed from voter_id so same ID = same minutiae."""
        if not voter_id:
            raise ValueError("voter_id is required for fingerprint capture")
        digest = hashlib.sha256(voter_id.encode("utf-8")).hexdigest()
        return int(digest, 16) % (2**32)

    def _random_minutia(self, rng):
        """Generate a single random minutiae point using the given RNG."""
        return {
            "x": rng.randint(FP_MINUTIAE_X_MIN, FP_MINUTIAE_X_MAX),
            "y": rng.randint(FP_MINUTIAE_Y_MIN, FP_MINUTIAE_Y_MAX),
            "angle": rng.randint(0, 359),
            "type": rng.choice(["ending", "bifurcation"])
        }

    def _simulate_registration(self, voter_id):
        """Simulate fingerprint capture for registration."""
        rng = random.Random(self._voter_seed(voter_id))
        count = rng.randint(FP_MINUTIAE_COUNT_MIN, FP_MINUTIAE_COUNT_MAX)
        minutiae = [self._random_minutia(rng) for _ in range(count)]

        return FingerprintData(
            minutiae_points=minutiae,
            raw_data={"success": True, "status": "simulated_register"}
        )

    def _simulate_verification(self, voter_id):
        """Simulate fingerprint capture for verification."""
        rng = random.Random(self._voter_seed(voter_id))
        count = rng.randint(FP_MINUTIAE_COUNT_MIN, FP_MINUTIAE_COUNT_MAX)
        base = [self._random_minutia(rng) for _ in range(count)]
        noisy = self._add_noise(base)

        return FingerprintData(
            minutiae_points=noisy,
            raw_data={"success": True, "status": "simulated_verify"}
        )

    def _add_noise(self, minutiae):
        """Add controlled Gaussian noise to minutiae to simulate sensor variance."""
        noise_rng = random.Random()  # non-seeded, fresh each call
        result = []
        for m in minutiae:
            noisy = {
                "x": max(0, int(round(
                    m["x"] + noise_rng.gauss(0, FP_NOISE_DISTANCE_SIGMA)
                ))),
                "y": max(0, int(round(
                    m["y"] + noise_rng.gauss(0, FP_NOISE_DISTANCE_SIGMA)
                ))),
                "angle": int(round(
                    m["angle"] + noise_rng.gauss(0, FP_NOISE_ANGLE_SIGMA)
                )) % 360,
                "type": m["type"]
            }
            result.append(noisy)
        return result
