import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Database
DATABASE_PATH = os.path.join(BASE_DIR, "data", "voting_system.db")

# Encryption
MASTER_KEY_PATH = os.path.join(BASE_DIR, "data", "master.key")

# R307 Fingerprint Sensor
R307_BAUD_RATE = 57600
R307_ADDRESS = 0xFFFFFFFF
R307_PASSWORD = 0x00000000
R307_PORT = None  # None = auto-detect COM port

# Booth (now entered dynamically via booth_login_screen)
# BOOTH_ID removed — set at runtime per voting session

# Biometric thresholds
FACE_MATCH_THRESHOLD = 0.80
FINGERPRINT_MATCH_THRESHOLD = 0.90

# Fingerprint simulation noise (Gaussian sigma values)
FP_NOISE_DISTANCE_SIGMA = 3.0   # pixels of spatial jitter
FP_NOISE_ANGLE_SIGMA = 5.0      # degrees of angle jitter

# Session
SESSION_TIMEOUT_MINUTES = 5

# GUI
APP_TITLE = "Biometric Voting System"
WINDOW_WIDTH = 1200
WINDOW_HEIGHT = 800

# Webcam
WEBCAM_INDEX = 0

# Candidate symbols directory
SYMBOLS_DIR = os.path.join(BASE_DIR, "assets", "candidate_symbols")

# Logs
LOG_DIR = os.path.join(BASE_DIR, "logs")
LOG_FILE = os.path.join(LOG_DIR, "system.log")
