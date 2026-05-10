"""
Face encoding and comparison.

Priority order:
  1. face_recognition (dlib) — best accuracy, requires dlib install
  2. OpenCV DNN SFace — deep learning model, good accuracy, no extra deps
  3. OpenCV Haar + LBP — fallback, lower accuracy
"""
import os
import numpy as np
import cv2
from config.settings import FACE_MATCH_THRESHOLD

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS_DIR = os.path.join(BASE_DIR, "models")
SFACE_MODEL = os.path.join(MODELS_DIR, "face_recognition_sface_2021dec.onnx")
YUNET_MODEL = os.path.join(MODELS_DIR, "face_detection_yunet_2023mar.onnx")

try:
    import face_recognition
    _USE_DLIB = True
except ImportError:
    _USE_DLIB = False

_HAS_DNN = (os.path.exists(SFACE_MODEL) and os.path.exists(YUNET_MODEL)
            and hasattr(cv2, "FaceRecognizerSF"))


class FaceEncoder:
    def __init__(self):
        if _USE_DLIB:
            self._backend = "dlib"
            print("[FaceEncoder] Using dlib/face_recognition backend")
        elif _HAS_DNN:
            self._backend = "dnn"
            self._detector = cv2.FaceDetectorYN.create(YUNET_MODEL, "", (320, 320))
            self._recognizer = cv2.FaceRecognizerSF.create(SFACE_MODEL, "")
            print("[FaceEncoder] Using OpenCV DNN SFace backend")
        else:
            self._backend = "haar"
            self._cascade = cv2.CascadeClassifier(
                cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
            print("[FaceEncoder] Using basic OpenCV Haar backend (low accuracy)")

    def encode_face(self, image):
        if self._backend == "dlib":
            return self._encode_dlib(image)
        if self._backend == "dnn":
            return self._encode_dnn(image)
        return self._encode_haar(image)

    def compare_faces(self, known_encoding, live_encoding):
        if self._backend == "dlib":
            distance = np.linalg.norm(known_encoding - live_encoding)
            return max(0.0, 1.0 - distance)
        if self._backend == "dnn":
            return self._compare_dnn(known_encoding, live_encoding)
        return self._compare_haar(known_encoding, live_encoding)

    def meets_threshold(self, similarity):
        if self._backend == "dlib":
            return similarity >= FACE_MATCH_THRESHOLD
        if self._backend == "dnn":
            # SFace cosine similarity: same person > 0.363 (OpenCV docs)
            # Our mapping puts this at ~0.55+
            return similarity >= 0.40
        # Haar fallback — very unreliable, use low threshold
        return similarity >= 0.30

    # ── dlib backend ──────────────────────────────────────────

    def _encode_dlib(self, image):
        rgb = image[:, :, ::-1]
        encodings = face_recognition.face_encodings(rgb)
        if len(encodings) == 0:
            return None
        return encodings[0]

    # ── OpenCV DNN SFace backend ─────────────────────────────

    def _encode_dnn(self, image):
        h, w = image.shape[:2]
        self._detector.setInputSize((w, h))
        _, faces = self._detector.detect(image)

        if faces is None or len(faces) == 0:
            return None

        # Take the face with highest confidence
        best = max(faces, key=lambda f: f[-1])
        aligned = self._recognizer.alignCrop(image, best)
        feature = self._recognizer.feature(aligned)
        return feature.flatten().astype(np.float64)

    def _compare_dnn(self, known, live):
        # SFace cosine score: >0.363 = same person (per OpenCV docs)
        # Range is typically -1 to 1
        known_f = known.astype(np.float32).reshape(1, -1)
        live_f = live.astype(np.float32).reshape(1, -1)
        score = self._recognizer.match(known_f, live_f,
                                       cv2.FaceRecognizerSF_FR_COSINE)
        # Map: 0.363+ (same person) → 0.55+, 0.0 (different) → 0.0
        mapped = max(0.0, score) ** 0.5  # sqrt stretches low values up
        print(f"[FACE] SFace cosine={score:.4f}, mapped={mapped:.4f}")
        return mapped

    # ── Haar fallback (basic, kept for compatibility) ────────

    def _encode_haar(self, image):
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        faces = self._cascade.detectMultiScale(
            gray, scaleFactor=1.1, minNeighbors=5, minSize=(80, 80))
        if len(faces) == 0:
            return None

        x, y, w, h = max(faces, key=lambda f: f[2] * f[3])
        margin = int(min(w, h) * 0.15)
        x1 = max(0, x - margin)
        y1 = max(0, y - margin)
        x2 = min(gray.shape[1], x + w + margin)
        y2 = min(gray.shape[0], y + h + margin)
        face_roi = gray[y1:y2, x1:x2]

        face_std = cv2.resize(face_roi, (100, 100))
        encoding = face_std.flatten().astype(np.float64) / 255.0
        return encoding

    def _compare_haar(self, known, live):
        dot = np.dot(known, live)
        norm_k = np.linalg.norm(known)
        norm_l = np.linalg.norm(live)
        if norm_k == 0 or norm_l == 0:
            return 0.0
        cosine_sim = dot / (norm_k * norm_l)
        score = max(0.0, cosine_sim) ** 8
        return score
