import numpy as np
from config.settings import FINGERPRINT_MATCH_THRESHOLD
from config.constants import R307_CONFIDENCE_THRESHOLD
from biometrics.fingerprint_capture import FingerprintData


class FingerprintMatcher:
    def compare(self, stored_data, live_data):
        """Compare fingerprints using the appropriate method.

        For R307 sensor data: uses sensor-reported confidence.
        For simulation data: uses minutiae point comparison.

        Returns a similarity score between 0.0 and 1.0.
        """
        if live_data.is_r307:
            return self.compare_r307(stored_data, live_data)
        return self.compare_minutiae(stored_data, live_data)

    def compare_r307(self, stored_data, live_data):
        """Compare using R307 sensor results.

        The sensor already matched on-device. We verify the matched
        position matches the stored position, and normalize the
        confidence score to 0.0-1.0 range.
        """
        if live_data.template_position is None:
            return 0.0

        # If we have a stored position, verify it matches
        if (stored_data.template_position is not None and
                live_data.template_position != stored_data.template_position):
            return 0.0

        # Normalize confidence: R307 returns 0-300+
        # Typical match scores: 50-150 for genuine matches
        # Map so that score >= R307_CONFIDENCE_THRESHOLD (50) gives a
        # high normalized value that passes FINGERPRINT_MATCH_THRESHOLD
        confidence = live_data.confidence or 0
        if confidence >= R307_CONFIDENCE_THRESHOLD:
            # Sensor confirmed match — scale 50-200 range to 0.90-1.0
            return min(0.90 + (confidence - R307_CONFIDENCE_THRESHOLD) / 1500.0, 1.0)
        return confidence / (R307_CONFIDENCE_THRESHOLD * 2.0)

    def compare_minutiae(self, stored_data, live_data):
        """
        Compare two sets of minutiae points (simulation mode).
        Returns a similarity score between 0.0 and 1.0.
        """
        stored_pts = stored_data.minutiae_points
        live_pts = live_data.minutiae_points

        if not stored_pts or not live_pts:
            return 0.0

        matched = 0
        used = set()

        for sp in stored_pts:
            best_dist = float("inf")
            best_idx = -1
            for i, lp in enumerate(live_pts):
                if i in used:
                    continue
                dist = np.sqrt(
                    (sp["x"] - lp["x"]) ** 2 +
                    (sp["y"] - lp["y"]) ** 2
                )
                angle_diff = abs(sp.get("angle", 0) - lp.get("angle", 0))
                combined = dist + angle_diff * 0.5
                if combined < best_dist:
                    best_dist = combined
                    best_idx = i

            # Threshold for a single minutiae match
            if best_dist < 20.0 and best_idx >= 0:
                matched += 1
                used.add(best_idx)

        total = max(len(stored_pts), len(live_pts))
        return matched / total if total > 0 else 0.0

    def meets_threshold(self, similarity):
        return similarity >= FINGERPRINT_MATCH_THRESHOLD
