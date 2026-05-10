# Biometric Voting System - API & Module Interface Specification

## 1. Overview

This document defines the internal Python module interfaces. Since the system is an offline desktop application, all interfaces are in-process Python method calls (no REST/HTTP APIs).

---

## 2. Core Service Interfaces

### 2.1 RegistrationService (`core/registration.py`)

```python
class RegistrationResult:
    success: bool
    voter_code: str | None
    error: str | None

class RegistrationService:
    def __init__(self, db: DatabaseManager, biometric_engine: BiometricEngine,
                 crypto: CryptoService, audit: AuditLogger)

    def register_voter(self, name: str, voter_id: str, age: int,
                       phone: str, address: str) -> RegistrationResult:
        """
        Full registration workflow:
        1. Validate input fields (age ≥ 18, voter_id not duplicate)
        2. Capture face via laptop webcam → encode face (128-dim)
        3. Trigger fingerprint capture via ADB on mobile → extract minutiae
        4. Encrypt biometric data (AES-256)
        5. Generate unique voter_code
        6. Store all data in voters table
        7. Create audit log entry (VOTER_REGISTERED)
        8. Return voter_code on success
        """

    def validate_registration_input(self, name: str, voter_id: str,
                                     age: int, phone: str, address: str) -> ValidationResult:
        """Validate all form fields before biometric capture."""

    def check_duplicate_voter(self, voter_id: str) -> bool:
        """Check if voter_id already exists in database."""
```

### 2.2 AuthenticationService (`core/authentication.py`)

```python
class MatchResult:
    matched: bool
    similarity_score: float
    threshold: float

class ValidationResult:
    valid: bool
    voter_exists: bool
    already_voted: bool
    is_eligible: bool
    error: str | None

class AuthenticationService:
    def __init__(self, db: DatabaseManager, biometric_engine: BiometricEngine,
                 crypto: CryptoService, token_manager: TokenManager,
                 unique_id_manager: UniqueIDManager, audit: AuditLogger)

    def validate_unique_id(self, unique_id: str, booth_token: str) -> UniqueIDResult:
        """
        Cross-device Unique ID validation:
        1. Verify unique_id entered on laptop
        2. Query mobile (via ADB) for unique_id entered there
        3. Validate both match via booth token binding
        4. Log result (UNIQUE_ID_VALIDATED or UNIQUE_ID_MISMATCH)
        """

    def validate_voter_id(self, voter_id: str) -> ValidationResult:
        """
        Check voter eligibility:
        1. voter_id exists in database
        2. voting_status == 'not_voted'
        3. is_eligible == 1
        Returns detailed validation result.
        """

    def verify_face(self, voter_id: str) -> MatchResult:
        """
        Face verification workflow (LAPTOP WEBCAM):
        1. Activate laptop built-in webcam
        2. Capture live face image from webcam
        3. Encode live face (128-dim vector)
        4. Decrypt stored face encoding from database
        5. Calculate Euclidean distance
        6. Compare against threshold (≥ 85%)
        7. Log result (AUTH_FACE_SUCCESS or AUTH_FACE_FAILURE)
        """

    def verify_fingerprint(self, voter_id: str) -> MatchResult:
        """
        Fingerprint verification workflow (MOBILE SENSOR):
        1. Activate fingerprint sensor on mobile via ADB
        2. Voter Unique ID already entered on mobile (links to session)
        3. Capture fingerprint scan
        4. Extract minutiae points
        5. Decrypt stored minutiae from database
        6. Compare minutiae sets
        7. Compare against threshold (≥ 90%)
        8. Log result (AUTH_FP_SUCCESS or AUTH_FP_FAILURE)
        """

    def full_authentication(self, voter_id: str, unique_id: str) -> AuthResult:
        """
        Complete authentication pipeline:
        1. validate_unique_id() — entered on both devices
        2. validate_voter_id()
        3. verify_face() via laptop webcam — fail → terminate
        4. verify_fingerprint() via mobile — fail → terminate
        5. Both match → success message on laptop
        6. Issue session token on success
        Returns AuthResult with token if all passed.
        Ballot is only shown AFTER this returns successfully.
        """
```

### 2.3 VotingService (`core/voting.py`)

```python
class VoteResult:
    success: bool
    vote_id: str | None
    vote_hash: str | None
    block_index: int | None
    timestamp: str | None
    error: str | None

class VotingService:
    def __init__(self, db: DatabaseManager, crypto: CryptoService,
                 blockchain: BlockchainService, token_manager: TokenManager,
                 audit: AuditLogger)

    def get_candidates(self) -> list[Candidate]:
        """Return all candidates including NOTA option."""

    def cast_vote(self, voter_id: str, candidate_id: int,
                  session_token: str) -> VoteResult:
        """
        Vote casting workflow (must complete in ≤ 500ms):
        1. Validate session token (exists, not expired, not used, booth match)
        2. Re-verify voter status (not already voted — race condition guard)
        3. Create vote payload
        4. Hash vote with SHA-256
        5. Confirm hashing on laptop (display confirmation)
        6. Store vote as smart contract on local blockchain
        7. Store vote in votes table
        8. Update voter status to 'already_voted' (atomic transaction)
        9. Mark session token as used
        10. Create audit log entry (VOTE_CAST)
        11. Return VoteResult with vote_id and confirmation
        """

    def get_results(self, admin_key: str) -> ElectionResults:
        """
        Tally votes (admin-only access):
        1. Verify admin authorization
        2. Count votes per candidate
        3. Include total voters, total votes, abstentions
        """
```

### 2.4 SessionManager (`core/session.py`)

```python
class SessionToken:
    token: str          # Raw token (never stored, in-memory only)
    session_id: str     # UUID
    voter_id: str
    booth_id: str
    issued_at: datetime
    expires_at: datetime

class SessionManager:
    def __init__(self, db: DatabaseManager, audit: AuditLogger)

    def create_session(self, voter_id: str, booth_id: str) -> SessionToken:
        """Generate single-use, time-bound, booth-specific token."""

    def validate_token(self, token: str, booth_id: str) -> bool:
        """Check token hash exists, not expired, not used, booth matches."""

    def consume_token(self, token: str) -> bool:
        """Mark token as used (is_used = 1). Returns False if already used."""

    def cleanup_expired(self) -> int:
        """Remove expired tokens. Returns count of cleaned tokens."""
```

---

## 3. Biometric Module Interfaces

### 3.1 BiometricEngine (`biometrics/`)

```python
class FaceCapture:
    """Controls laptop's built-in webcam for face image capture."""
    def activate_webcam(self) -> bool        # Opens laptop webcam
    def capture_frame(self) -> np.ndarray    # Returns BGR image from webcam
    def detect_faces(self, frame: np.ndarray) -> list[FaceLocation]
    def stop_webcam(self) -> None

class FaceEncoder:
    """Handles face encoding and comparison."""
    def encode_face(self, image: np.ndarray) -> np.ndarray  # 128-dim vector
    def compare_faces(self, known: np.ndarray, live: np.ndarray) -> float  # 0.0-1.0 similarity
    def meets_threshold(self, similarity: float) -> bool  # ≥ 0.85

class FingerprintCapture:
    """Controls fingerprint sensor on mobile device via ADB."""
    def activate_sensor(self) -> bool       # Triggers mobile fingerprint sensor via ADB
    def set_voter_unique_id(self, unique_id: str) -> bool  # Links scan to voter session
    def capture_fingerprint(self) -> FingerprintData
    def stop_sensor(self) -> None

class FingerprintMatcher:
    """Handles fingerprint minutiae extraction and comparison."""
    def extract_minutiae(self, fp_data: FingerprintData) -> MinutiaeSet
    def compare_minutiae(self, stored: MinutiaeSet, live: MinutiaeSet) -> float  # 0.0-1.0
    def meets_threshold(self, similarity: float) -> bool  # ≥ 0.90

class FaceMonitor:
    """Real-time face count enforcement during voting via laptop webcam."""
    def start_monitoring(self, callback: Callable[[int], None]) -> None  # Uses laptop webcam
    def stop_monitoring(self) -> None
    def get_face_count(self) -> int
```

---

## 4. Device Module Interfaces

### 4.1 ADBManager (`device/adb_manager.py`)

```python
class DeviceStatus:
    connected: bool
    device_id: str | None
    device_model: str | None

class ADBManager:
    def __init__(self, adb_path: str = "adb")

    def check_connection(self) -> DeviceStatus
    def list_devices(self) -> list[DeviceStatus]
    def execute_command(self, command: str) -> str
    def push_file(self, local_path: str, remote_path: str) -> bool
    def pull_file(self, remote_path: str, local_path: str) -> bool
    def send_unique_id(self, unique_id: str) -> bool  # Push voter Unique ID to mobile
    def verify_booth_token(self, booth_token: str) -> bool  # Verify booth token on mobile
    def trigger_fingerprint_scan(self) -> FingerprintRawData  # Primary ADB biometric function
```

### 4.2 DevicePairing (`device/device_pairing.py`)

```python
class PairingResult:
    success: bool
    device_id: str | None
    booth_id: str | None
    error: str | None

class DevicePairing:
    def __init__(self, db: DatabaseManager, audit: AuditLogger)

    def generate_device_id(self) -> str:
        """SHA-256(hardware_identifiers + OS_parameters)"""

    def initiate_pairing(self, mobile_device_id: str, booth_id: str) -> PairingResult:
        """
        1. Generate pairing token (256-bit random)
        2. Transfer to mobile via USB
        3. Mobile signs with private key
        4. Verify signature with mobile's public key
        5. Register pairing in device_registry
        """

    def verify_pairing(self, device_id: str) -> bool:
        """Check if device is in whitelist and currently paired."""

    def revoke_pairing(self, device_id: str) -> bool:
        """Remove device from authorized list."""
```

### 4.3 UniqueIDManager (`device/unique_id_manager.py`)

```python
class UniqueIDResult:
    valid: bool
    unique_id: str | None
    laptop_match: bool
    mobile_match: bool
    error: str | None

class UniqueIDManager:
    def __init__(self, adb: ADBManager, audit: AuditLogger)

    def set_unique_id_laptop(self, unique_id: str) -> bool:
        """Store the voter's Unique ID on the laptop side."""

    def send_unique_id_to_mobile(self, unique_id: str) -> bool:
        """Push the voter's Unique ID to the mobile device via ADB."""

    def validate_cross_device(self, unique_id: str, booth_token: str) -> UniqueIDResult:
        """
        Validate Unique ID matches on both devices:
        1. Check laptop has the Unique ID
        2. Query mobile (via ADB) for the Unique ID entered there
        3. Verify booth token binding
        4. Return validation result
        """

    def clear_session(self) -> None:
        """Clear Unique ID from both devices after voter completes."""
```

---

## 5. Security Module Interfaces

### 5.1 CryptoService (`security/encryption.py`)

```python
class CryptoService:
    def __init__(self, master_key_path: str)

    def encrypt(self, plaintext: bytes) -> bytes:
        """AES-256 encrypt data."""

    def decrypt(self, ciphertext: bytes) -> bytes:
        """AES-256 decrypt data."""

    def hash_sha256(self, data: str) -> str:
        """Generate SHA-256 hex digest."""

    def generate_voter_code(self) -> str:
        """Generate unique voter identification code."""

    def generate_vote_hash(self, vote_payload: dict) -> str:
        """Hash vote data for integrity verification."""
```

### 5.2 TokenManager (`security/token_manager.py`)

```python
class TokenManager:
    def generate_token(self) -> str:
        """Generate 256-bit cryptographically random token."""

    def hash_token(self, token: str) -> str:
        """SHA-256 hash of raw token for storage."""

    def validate(self, token: str, booth_id: str) -> TokenValidation:
        """Full token validation (existence, expiry, usage, booth)."""

    def invalidate(self, token: str) -> bool:
        """Mark token as consumed."""
```

---

## 6. Blockchain Module Interfaces

### 6.1 BlockchainService (`blockchain/`)

```python
class Block:
    index: int
    timestamp: str
    vote_hash: str
    prev_block_hash: str
    nonce: int
    booth_id: str

class BlockchainService:
    def __init__(self, db: DatabaseManager, audit: AuditLogger)

    def create_genesis_block(self) -> Block:
        """Create the first block in the chain."""

    def add_block(self, vote_hash: str, booth_id: str) -> Block:
        """Mine and add a new block containing the vote hash."""

    def validate_chain(self) -> tuple[bool, str | None]:
        """Validate entire blockchain integrity. Returns (valid, error_msg)."""

    def get_latest_block(self) -> Block:
        """Return the most recent block."""

    def get_unsynced_blocks(self) -> list[Block]:
        """Return blocks not yet synced to central blockchain."""

    def mark_synced(self, block_indices: list[int]) -> None:
        """Mark blocks as successfully synced."""
```

---

## 7. Audit Module Interface

### 7.1 AuditLogger (`audit/logger.py`)

```python
class AuditLogger:
    def __init__(self, db: DatabaseManager, booth_id: str)

    def log_event(self, event_type: str, voter_id: str = None,
                  device_id: str = None, details: dict = None) -> int:
        """
        Create a tamper-evident audit log entry:
        1. Serialize event data
        2. Get hash of previous log entry
        3. Compute hash: SHA-256(data + prev_hash)
        4. Store entry with hash chain
        5. Return log_id
        """

    def validate_chain(self) -> tuple[bool, int | None]:
        """Validate entire audit log hash chain. Returns (valid, broken_at_id)."""

    def get_logs_by_type(self, event_type: str) -> list[AuditEntry]:
        """Query logs filtered by event type."""

    def get_logs_by_voter(self, voter_id: str) -> list[AuditEntry]:
        """Query all logs related to a specific voter."""

    def get_logs_in_range(self, start: str, end: str) -> list[AuditEntry]:
        """Query logs within a time range (ISO 8601)."""
```

---

## 8. GUI Layer Interfaces

### 8.1 Screen Navigation

```python
class VotingApp(tk.Tk):
    """Main application window managing screen transitions."""

    def show_admin_dashboard(self) -> None
    def show_registration_screen(self) -> None
    def show_unique_id_screen(self) -> None         # NEW: Unique ID entry (both devices)
    def show_verification_screen(self) -> None
    def show_authentication_screen(self, voter_id: str, unique_id: str) -> None
    def show_biometric_success_screen(self, voter_id: str) -> None  # NEW: Success after both biometrics
    def show_voting_screen(self, voter_id: str, token: SessionToken) -> None
    def show_hash_confirmation_screen(self, vote_result: VoteResult) -> None  # NEW: Hash/smart contract confirm
    def show_results_screen(self) -> None
    def show_system_status(self) -> None
    def reset_for_next_voter(self) -> None
```

### 8.2 Screen Responsibilities

| Screen | Purpose | Key Interactions |
|---|---|---|
| AdminDashboard | Operator home screen | Navigate to registration, results, system status |
| RegistrationScreen | Voter enrollment form | Form input → face capture (webcam) → fingerprint capture (mobile) → save |
| UniqueIDScreen | Unique ID entry | Voter enters Unique ID on laptop, also entered on mobile → cross-validate |
| VerificationScreen | Voter ID entry | ID input → validate → proceed to authentication |
| AuthenticationScreen | Dual biometric verification | Face verify (webcam) → fingerprint verify (mobile) → both match → success |
| BiometricSuccessScreen | Success confirmation | Display "Biometric Match Successful" → proceed to ballot |
| VotingScreen | Ballot display & vote | Candidate selection → confirm → cast vote |
| HashConfirmScreen | Hashing & smart contract | Display vote hash → confirm storage as smart contract → blockchain block |
| ResultsScreen | Vote tally display | Admin-authenticated view of election results |
| SystemStatusScreen | Device & system health | ADB status, booth token, device pairing, webcam, database health |
