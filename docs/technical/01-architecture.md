# Biometric Voting System - Technical Architecture Document

## 1. System Architecture Overview

### 1.1 High-Level Architecture

```
+============================+         USB (ADB)        +========================+
|       LAPTOP (Server)      | <======================> |   ANDROID MOBILE       |
|                            |                          |   (Fingerprint Device) |
|  +----------------------+  |                          |  +------------------+  |
|  |   Tkinter GUI Layer  |  |                          |  | Fingerprint Snsr |  |
|  +----------------------+  |                          |  +------------------+  |
|  |  Application Logic   |  |                          |  |  ADB Daemon      |  |
|  +----------------------+  |                          |  +------------------+  |
|  |  Biometric Engine    |  |                          +========================+
|  +----------------------+  |
|  |  Webcam (Face Recog) |  |
|  +----------------------+  |
|  |  Crypto & Security   |  |
|  +----------------------+  |
|  |  Blockchain Layer    |  |
|  +----------------------+  |
|  |  SQLite Database     |  |
|  +----------------------+  |
|  |  Audit Logger        |  |
|  +----------------------+  |
+============================+

Both devices share a UNIQUE BOOTH TOKEN for session binding.
Per-voter UNIQUE ID is entered on BOTH laptop and mobile to link the voter session across devices.
```

### 1.2 Architecture Style
- **Offline-first monolithic desktop application** with a paired mobile fingerprint peripheral
- Two-device architecture: Laptop (processing hub + webcam for face recognition) + Android phone (fingerprint sensor)
- Communication via USB using Android Debug Bridge (ADB) for fingerprint operations
- Face recognition uses laptop's built-in webcam (no mobile camera dependency)
- Both devices linked by a **unique booth token** and per-voter **Unique ID** entered on both
- No network/cloud dependency during operation

### 1.3 Core Design Principles
- **Air-gapped security**: Fully offline operation eliminates network attack vectors
- **Dual biometric verification**: Both face (laptop webcam) and fingerprint (mobile sensor) required (no fallback to single factor)
- **Dual-device voter linkage**: Unique ID entered on both laptop and mobile ensures cross-device session integrity
- **Immutable audit trail**: Every system event is cryptographically logged
- **One-person-one-vote enforcement**: Multi-layered duplication prevention
- **Cryptographic device binding**: Only authorized hardware pairs can operate (shared booth token)

---

## 2. Component Architecture

### 2.1 Laptop Application Components

| Component | Responsibility | Key Libraries |
|---|---|---|
| **GUI Layer** | User interface, operator screens, voter screens | Tkinter, Pillow |
| **Registration Module** | Voter enrollment, data capture, face/fingerprint enrollment | OpenCV, face_recognition |
| **Authentication Module** | Voter identity verification via dual biometrics | face_recognition, NumPy |
| **Voting Module** | Ballot display, vote capture, confirmation | Tkinter |
| **ADB Communication** | USB device management, command relay to Android for fingerprint | ADB (subprocess) |
| **Webcam Module** | Laptop webcam control for face capture and recognition | OpenCV, face_recognition |
| **Biometric Engine** | Face encoding (128-dim via webcam), fingerprint minutiae extraction (via mobile) | face_recognition, OpenCV |
| **Crypto Module** | SHA-256 hashing, data encryption, key management | hashlib, cryptography |
| **Token Manager** | Session token generation, validation, expiry | secrets, hashlib |
| **Unique ID Manager** | Per-voter ID linkage across laptop and mobile, booth token binding | hashlib, secrets |
| **Blockchain Layer** | Local ledger, block creation, chain validation, smart contracts | Custom implementation |
| **Database Layer** | Voter records, vote storage, configuration | SQLite3 |
| **Audit Logger** | Event logging, tamper-evident log chain | logging, hashlib |
| **Device Pairing** | Cryptographic laptop-mobile binding via shared booth token | hashlib, cryptography |
| **Face Count Monitor** | Real-time single-face enforcement via laptop webcam | OpenCV, face_recognition |

### 2.2 Android Mobile Role
The Android phone is a **passive fingerprint sensor**, not an application host:
- Fingerprint sensor triggered via ADB intent broadcasts
- Voter's Unique ID is entered on the mobile to link the fingerprint scan to the correct voter session
- No custom Android app required (ADB-based control)
- Camera is **NOT** used on mobile — face recognition uses the laptop's built-in webcam

### 2.3 Unique ID & Booth Token Concept
- Each booth is assigned a **unique booth token** shared between the laptop and mobile device
- The booth token cryptographically binds the two devices for the election session
- For each voter, a **Unique ID** is entered on **both** the laptop and the mobile device
- This dual-entry ensures the fingerprint captured on mobile is linked to the correct voter session on laptop
- The system validates that the Unique ID matches across both devices before proceeding

### 2.4 Data Flow Architecture

```
REGISTRATION FLOW:
  Operator Input → GUI Form → Validation
    → Laptop Webcam → Face Image → Laptop
    → Face Encoding (128-dim vector) → Encryption → DB
    → ADB → Mobile Fingerprint Sensor → Minutiae → Laptop
    → Minutiae Extraction → Encryption → DB
    → Generate Voter Code → Set Status "Not Voted"

VOTING FLOW:
  Unique ID Entry on BOTH Laptop + Mobile (linked via booth token)
    → Voter ID Input (Laptop) → DB Lookup → Eligibility Check
    → Face Verification via Laptop Webcam (threshold ≥ 85%) → Pass/Fail
    → Fingerprint Verification via Mobile Sensor (threshold ≥ 90%) → Pass/Fail
    → Face + Fingerprint Match → Success Message (Laptop)
    → Session Token Generation (single-use, time-bound)
    → Ballot Screen (with real-time face count monitoring via webcam)
    → Vote Selection → Confirmation
    → Token Validation → Vote Hashing (SHA-256)
    → Confirm Hashing & Store as Smart Contract → Blockchain Block Creation
    → Status Update "Already Voted" → Audit Log → Token Destroy
```

---

## 3. Technology Stack

### 3.1 Core Stack

| Layer | Technology | Version | Purpose |
|---|---|---|---|
| Language | Python | 3.8+ | Primary development language |
| GUI | Tkinter | Built-in | Desktop user interface |
| Face Recognition | face_recognition (dlib) | Latest | 128-dim face encoding & matching |
| Computer Vision | OpenCV (cv2) | 4.x | Camera feed, image processing |
| Math/Arrays | NumPy | Latest | Numerical operations, distance calculations |
| Image Processing | Pillow (PIL) | Latest | Image format handling for GUI |
| Database | SQLite3 | Built-in | Local persistent storage |
| Hashing | hashlib | Built-in | SHA-256 for vote & data hashing |
| Device Comm | ADB | Latest | USB communication with Android |
| IDE | VS Code / PyCharm | Latest | Development environment |

### 3.2 Additional Libraries (Recommended)

| Library | Purpose |
|---|---|
| `cryptography` (Fernet) | AES encryption for biometric data at rest |
| `secrets` | Cryptographically secure token generation |
| `logging` | Structured audit logging |
| `json` | Configuration and data serialization |
| `datetime` | Timestamps for audit trail |
| `subprocess` | ADB command execution |
| `threading` | Background face monitoring during voting |
| `unittest` / `pytest` | Testing framework |

---

## 4. Module Architecture (Detailed)

### 4.1 Module Dependency Graph

```
main.py
  ├── gui/
  │   ├── app.py                  (Main application window)
  │   ├── registration_screen.py  (Voter registration UI)
  │   ├── verification_screen.py  (Voter ID entry & validation)
  │   ├── authentication_screen.py(Biometric verification UI)
  │   ├── voting_screen.py        (Ballot & vote casting UI)
  │   ├── admin_screen.py         (Operator dashboard)
  │   └── results_screen.py       (Vote tally display)
  ├── core/
  │   ├── registration.py         (Registration business logic)
  │   ├── authentication.py       (Biometric matching logic)
  │   ├── voting.py               (Vote processing logic)
  │   └── session.py              (Token-based session management)
  ├── biometrics/
  │   ├── face_capture.py         (Laptop webcam control, face detection)
  │   ├── face_encoder.py         (128-dim encoding, comparison)
  │   ├── fingerprint_capture.py  (Mobile sensor control via ADB, scan trigger)
  │   ├── fingerprint_matcher.py  (Minutiae extraction & matching)
  │   └── face_monitor.py         (Real-time face count enforcement via laptop webcam)
  ├── device/
  │   ├── adb_manager.py          (ADB connection, command relay for fingerprint)
  │   ├── device_pairing.py       (Cryptographic device binding, booth token)
  │   ├── device_health.py        (Connection verification, status)
  │   └── unique_id_manager.py    (Per-voter Unique ID linkage across devices)
  ├── security/
  │   ├── encryption.py           (AES encryption/decryption)
  │   ├── hashing.py              (SHA-256 vote hashing)
  │   ├── token_manager.py        (Session token lifecycle)
  │   └── device_auth.py          (Device whitelist, booth binding)
  ├── blockchain/
  │   ├── block.py                (Block data structure)
  │   ├── chain.py                (Blockchain operations)
  │   ├── ledger.py               (Local encrypted ledger)
  │   └── sync.py                 (Blockchain synchronization)
  ├── database/
  │   ├── db_manager.py           (Connection pooling, migrations)
  │   ├── voter_dao.py            (Voter CRUD operations)
  │   ├── vote_dao.py             (Vote storage operations)
  │   └── audit_dao.py            (Audit log storage)
  ├── audit/
  │   ├── logger.py               (Tamper-evident logging)
  │   └── event_types.py          (Event type constants)
  └── config/
      ├── settings.py             (Application configuration)
      └── constants.py            (Thresholds, timeouts, etc.)
```

### 4.2 Key Configuration Constants

```python
# Biometric thresholds
FACE_MATCH_THRESHOLD = 0.85        # 85% similarity required
FINGERPRINT_MATCH_THRESHOLD = 0.90 # 90% similarity required

# Session management
TOKEN_EXPIRY_SECONDS = 300         # 5-minute session timeout
VOTE_PROCESSING_MAX_MS = 500       # ≤ 0.5 second processing

# Face monitoring
MAX_FACES_ALLOWED = 1              # Exactly one face in frame
FACE_CHECK_INTERVAL_MS = 200       # Face count check frequency

# Encryption
HASH_ALGORITHM = "sha256"
ENCRYPTION_METHOD = "AES-256-CBC"  # For biometric data at rest

# ADB
ADB_TIMEOUT_SECONDS = 10
ADB_DEVICE_CHECK_INTERVAL = 5
```

---

## 5. Database Design

### 5.1 Entity Relationship Diagram

```
+------------------+       +------------------+       +------------------+
|     voters       |       |      votes       |       |   candidates     |
+------------------+       +------------------+       +------------------+
| voter_id (PK)    |──┐    | vote_id (PK)     |    ┌──| candidate_id(PK) |
| name             |  │    | voter_id (FK)    |────┘  | name             |
| age              |  └───>| candidate_id(FK) |       | party            |
| phone            |       | vote_hash        |       | symbol_path      |
| address          |       | booth_id         |       | is_nota          |
| face_encoding    |       | timestamp        |       +------------------+
| fingerprint_data |       | block_index      |
| voter_code       |       +------------------+       +------------------+
| voting_status    |                                  |   audit_logs     |
| registered_at    |                                  +------------------+
| is_eligible      |                                  | log_id (PK)      |
+------------------+                                  | event_type       |
                                                      | voter_id (FK)    |
+------------------+       +------------------+       | booth_id         |
| device_registry  |       | voting_sessions  |       | device_id        |
+------------------+       +------------------+       | details (JSON)   |
| device_id (PK)   |       | session_id (PK)  |       | timestamp        |
| device_type      |       | voter_id (FK)    |       | log_hash         |
| hardware_hash    |       | token_hash       |       | prev_log_hash    |
| booth_id         |       | issued_at        |       +------------------+
| paired_device_id |       | expires_at       |
| public_key       |       | is_used          |       +------------------+
| is_authorized    |       | booth_id         |       | blockchain_blocks|
| paired_at        |       +------------------+       +------------------+
+------------------+                                  | block_index (PK) |
                                                      | timestamp        |
                                                      | vote_hash        |
                                                      | prev_block_hash  |
                                                      | nonce            |
                                                      | booth_id         |
                                                      +------------------+
```

### 5.2 Table Definitions

```sql
-- Voters table
CREATE TABLE voters (
    voter_id        TEXT PRIMARY KEY,
    name            TEXT NOT NULL,
    age             INTEGER NOT NULL CHECK(age >= 18),
    phone           TEXT NOT NULL,
    address         TEXT NOT NULL,
    face_encoding   BLOB NOT NULL,          -- Encrypted 128-dim vector
    fingerprint_data BLOB NOT NULL,         -- Encrypted minutiae data
    voter_code      TEXT UNIQUE NOT NULL,    -- System-generated unique code
    voting_status   TEXT DEFAULT 'not_voted' CHECK(voting_status IN ('not_voted', 'already_voted')),
    is_eligible     INTEGER DEFAULT 1,
    registered_at   TEXT NOT NULL,
    registration_hash TEXT NOT NULL          -- Integrity hash of registration data
);

-- Candidates table
CREATE TABLE candidates (
    candidate_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    name            TEXT NOT NULL,
    party           TEXT NOT NULL,
    symbol_path     TEXT,                    -- Path to party symbol image
    is_nota         INTEGER DEFAULT 0       -- 1 = NOTA option
);

-- Votes table
CREATE TABLE votes (
    vote_id         TEXT PRIMARY KEY,
    voter_id        TEXT NOT NULL,
    candidate_id    INTEGER NOT NULL,
    vote_hash       TEXT NOT NULL,           -- SHA-256 hash of vote data
    booth_id        TEXT NOT NULL,
    timestamp       TEXT NOT NULL,
    block_index     INTEGER,                 -- Reference to blockchain block
    FOREIGN KEY (voter_id) REFERENCES voters(voter_id),
    FOREIGN KEY (candidate_id) REFERENCES candidates(candidate_id)
);

-- Voting sessions table
CREATE TABLE voting_sessions (
    session_id      TEXT PRIMARY KEY,
    voter_id        TEXT NOT NULL,
    token_hash      TEXT NOT NULL,           -- SHA-256 hash of session token
    issued_at       TEXT NOT NULL,
    expires_at      TEXT NOT NULL,
    is_used         INTEGER DEFAULT 0,
    booth_id        TEXT NOT NULL,
    FOREIGN KEY (voter_id) REFERENCES voters(voter_id)
);

-- Device registry table
CREATE TABLE device_registry (
    device_id       TEXT PRIMARY KEY,
    device_type     TEXT NOT NULL CHECK(device_type IN ('laptop', 'mobile')),
    hardware_hash   TEXT NOT NULL,
    booth_id        TEXT NOT NULL,
    paired_device_id TEXT,
    public_key      BLOB,
    is_authorized   INTEGER DEFAULT 0,
    paired_at       TEXT
);

-- Audit logs table
CREATE TABLE audit_logs (
    log_id          INTEGER PRIMARY KEY AUTOINCREMENT,
    event_type      TEXT NOT NULL,
    voter_id        TEXT,
    booth_id        TEXT NOT NULL,
    device_id       TEXT,
    details         TEXT,                    -- JSON string of event details
    timestamp       TEXT NOT NULL,
    log_hash        TEXT NOT NULL,           -- Hash of this log entry
    prev_log_hash   TEXT,                    -- Hash of previous entry (chain)
    FOREIGN KEY (voter_id) REFERENCES voters(voter_id)
);

-- Blockchain blocks table
CREATE TABLE blockchain_blocks (
    block_index     INTEGER PRIMARY KEY,
    timestamp       TEXT NOT NULL,
    vote_hash       TEXT NOT NULL,
    prev_block_hash TEXT NOT NULL,
    nonce           INTEGER NOT NULL,
    booth_id        TEXT NOT NULL,
    is_synced       INTEGER DEFAULT 0
);

-- Indices for performance
CREATE INDEX idx_voters_status ON voters(voting_status);
CREATE INDEX idx_voters_eligible ON voters(is_eligible);
CREATE INDEX idx_votes_voter ON votes(voter_id);
CREATE INDEX idx_votes_booth ON votes(booth_id);
CREATE INDEX idx_audit_type ON audit_logs(event_type);
CREATE INDEX idx_audit_timestamp ON audit_logs(timestamp);
CREATE INDEX idx_sessions_voter ON voting_sessions(voter_id);
CREATE INDEX idx_blocks_synced ON blockchain_blocks(is_synced);
```

---

## 6. API / Interface Design (Internal Module APIs)

Since this is an offline desktop application, "APIs" are internal Python module interfaces.

### 6.1 Registration API

```python
class RegistrationService:
    def register_voter(self, name, voter_id, age, phone, address) -> RegistrationResult
    def capture_face(self, voter_id) -> FaceEncodingResult
    def capture_fingerprint(self, voter_id) -> FingerprintResult
    def finalize_registration(self, voter_id) -> VoterCode
```

### 6.2 Authentication API

```python
class AuthenticationService:
    def validate_unique_id(self, unique_id, booth_token) -> UniqueIDResult  # Cross-device validation
    def validate_voter_id(self, voter_id) -> ValidationResult
    def verify_face(self, voter_id) -> MatchResult     # Laptop webcam, threshold ≥ 85%
    def verify_fingerprint(self, voter_id) -> MatchResult  # Mobile sensor, threshold ≥ 90%
    def confirm_biometric_match(self, voter_id) -> BiometricResult  # Both pass → success
    def issue_session_token(self, voter_id, booth_id) -> SessionToken
```

### 6.3 Voting API

```python
class VotingService:
    def get_candidates(self) -> List[Candidate]
    def cast_vote(self, voter_id, candidate_id, session_token) -> VoteResult
    def validate_token(self, token) -> bool
    def get_results(self, admin_key) -> ElectionResults
```

### 6.4 Device Management API

```python
class DeviceManager:
    def detect_device(self) -> DeviceStatus
    def pair_device(self, device_id) -> PairingResult
    def verify_pairing(self) -> bool
    def get_device_health(self) -> HealthReport
```

### 6.5 Blockchain API

```python
class BlockchainService:
    def add_vote_block(self, vote_hash, booth_id) -> Block
    def validate_chain(self) -> ChainValidationResult
    def get_chain_length(self) -> int
    def sync_to_network(self) -> SyncResult  # When connectivity available
```

---

## 7. Security Architecture

### 7.1 Security Layers (Defense in Depth)

```
Layer 1: Physical Security & Device Binding
  └─ USB-only connection for fingerprint (no wireless attack surface)
  └─ Cryptographic device pairing via shared booth token
  └─ Unique ID entered on both devices for per-voter session linkage
  └─ Booth-level device binding

Layer 2: Biometric Authentication
  └─ Face verification ≥ 85% via laptop webcam (128-dim encoding comparison)
  └─ Fingerprint verification ≥ 90% via mobile sensor (minutiae matching)
  └─ Both mandatory — no single-factor bypass
  └─ Both must match before ballot is shown
  └─ Real-time single-face enforcement via laptop webcam

Layer 3: Session Security
  └─ Single-use tokens
  └─ Time-bound expiry (5 min)
  └─ Booth + voter-specific binding
  └─ Token destroyed after vote cast

Layer 4: Data Security
  └─ AES-256 encryption for biometric data at rest
  └─ SHA-256 hashing for votes
  └─ Encrypted local ledger for offline vote buffer
  └─ No plaintext sensitive data in database

Layer 5: Integrity & Audit
  └─ Tamper-evident chained audit logs (each entry hashes previous)
  └─ Blockchain-backed immutable vote record
  └─ One-person-one-vote enforcement (pre + post-vote checks)
  └─ All violations logged with operator alerts

Layer 6: Blockchain Immutability
  └─ Private permissioned blockchain
  └─ Smart contract enforcement of vote rules
  └─ Offline ledger → blockchain sync with validation
```

### 7.2 Threat Model Summary

| Threat | Mitigation |
|---|---|
| Unauthorized device | Cryptographic device pairing via booth token, whitelist, device ID verification |
| Voter impersonation | Dual biometric: face (laptop webcam) + fingerprint (mobile sensor) |
| Cross-device session mismatch | Unique ID entered on both devices, validated before biometrics proceed |
| Double voting | Pre-vote status check + immediate post-vote status update |
| Vote tampering | SHA-256 hashing, blockchain/smart contract immutability |
| Data theft | AES-256 encryption of all biometric data |
| Booth intrusion | Real-time face count monitoring via laptop webcam, multi-person detection |
| Session hijacking | Single-use, time-bound, booth-specific tokens |
| Log tampering | Chained hash audit logs (each entry references previous hash) |
| Network attacks | Fully offline operation — no network attack surface |

---

## 8. Deployment Architecture

### 8.1 Booth Deployment Topology

```
Per Voting Booth:
  1x Laptop (Windows 10/11)
    ├── Python 3.8+ runtime
    ├── Built-in webcam (for face recognition)
    ├── Voting application (installed locally)
    ├── SQLite database (local file)
    ├── Local blockchain ledger
    └── ADB installed
  1x Android Phone
    ├── Fingerprint sensor (capacitive/optical/ultrasonic)
    ├── Developer options enabled
    ├── USB debugging enabled
    └── Connected via USB cable
  1x USB Cable
  1x Shared Booth Token (generated during setup, binds both devices)
  1x Mobile Stand (optional)
```

### 8.2 Installation Steps

```bash
# 1. Clone/copy application to booth laptop
# 2. Install Python dependencies
pip install opencv-python face-recognition numpy pillow cryptography

# 3. Install ADB (part of Android SDK Platform Tools)
# Download and add to PATH

# 4. Connect Android phone via USB
adb devices  # Verify connection

# 5. Initialize database
python setup_database.py

# 6. Register booth devices
python setup_booth.py --booth-id BOOTH_001

# 7. Launch application
python main.py
```

### 8.3 Post-Election Data Sync
When network connectivity is available after voting concludes:
1. Connect booth laptop to secure network
2. Run blockchain sync: `python sync_blockchain.py`
3. Smart contracts validate all entries
4. Inconsistencies flagged for manual review
5. Central aggregation of results across booths
