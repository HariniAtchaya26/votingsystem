import cv2
import numpy as np
from config.settings import WEBCAM_INDEX

# Cache cascade — avoid reloading every frame
_CASCADE = None

def _get_cascade():
    global _CASCADE
    if _CASCADE is None:
        _CASCADE = cv2.CascadeClassifier(
            cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
        )
    return _CASCADE


class FaceCapture:
    def __init__(self, webcam_index=None):
        self.webcam_index = webcam_index if webcam_index is not None else WEBCAM_INDEX
        self.cap = None

    def activate_webcam(self):
        self.cap = cv2.VideoCapture(self.webcam_index)
        if not self.cap.isOpened():
            return False
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        return True

    def capture_frame(self):
        if self.cap is None or not self.cap.isOpened():
            return None
        ret, frame = self.cap.read()
        return frame if ret else None

    def detect_faces(self, frame):
        """Detect faces using OpenCV Haar cascade. Returns list of (x, y, w, h)."""
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        cascade = _get_cascade()
        faces = cascade.detectMultiScale(gray, scaleFactor=1.1,
                                          minNeighbors=5, minSize=(80, 80))
        return faces

    def draw_face_boxes(self, frame, faces):
        """Draw rectangles around detected faces. Returns annotated frame."""
        annotated = frame.copy()
        for (x, y, w, h) in faces:
            cv2.rectangle(annotated, (x, y), (x + w, y + h), (0, 255, 0), 2)
        return annotated

    def stop_webcam(self):
        if self.cap is not None:
            self.cap.release()
            self.cap = None
