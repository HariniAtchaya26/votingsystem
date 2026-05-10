# Voter registration
MIN_VOTER_AGE = 18
MAX_VOTER_AGE = 120
VOTER_ID_MIN_LENGTH = 3
VOTER_ID_MAX_LENGTH = 20
PHONE_MIN_LENGTH = 10
PHONE_MAX_LENGTH = 15

# Face encoding
FACE_ENCODING_DIMENSIONS = 128

# Voting
VOTE_PROCESSING_TIMEOUT_MS = 500

# Voting status
STATUS_NOT_VOTED = "not_voted"
STATUS_ALREADY_VOTED = "already_voted"

# Fingerprint minutiae generation bounds
FP_MINUTIAE_COUNT_MIN = 10
FP_MINUTIAE_COUNT_MAX = 14
FP_MINUTIAE_X_MIN = 10
FP_MINUTIAE_X_MAX = 150
FP_MINUTIAE_Y_MIN = 10
FP_MINUTIAE_Y_MAX = 200

# Fingerprint operation modes
FP_MODE_REGISTER = "register"
FP_MODE_VERIFY = "verify"

# R307 sensor
R307_MAX_TEMPLATES = 1000
R307_SCAN_TIMEOUT = 10  # seconds to wait for finger placement
R307_CONFIDENCE_THRESHOLD = 50  # minimum confidence score for a match

# Officer roles
ROLE_REGISTRATION_OFFICER = "registration_officer"
ROLE_COUNTING_OFFICER = "counting_officer"
