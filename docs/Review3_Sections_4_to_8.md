# Secure Offline Biometric Voting System
## Third Review Document - Sections 4 to 8

**Department:** Computer Science and Engineering
**Academic Year:** 2025-2026 (Even Semester)
**Review Date:** 17.03.2026

---

## 4. System Requirements

### 4.1 Hardware Requirements

| Component | Specification |
|-----------|--------------|
| Processor | Intel Core i3 or higher (64-bit) |
| RAM | 4 GB minimum (8 GB recommended) |
| Storage | 500 MB free disk space |
| Webcam | Built-in or USB webcam (640x480 minimum) |
| Android Phone | Android 6.0+ with fingerprint sensor (for biometric capture via ADB) |
| USB Cable | USB debugging cable for ADB connection |
| Display | 1024x768 minimum resolution |

### 4.2 Software Requirements

| Software | Version / Details |
|----------|------------------|
| Operating System | Windows 10 / 11 (64-bit) |
| Python | 3.14.3 |
| SQLite | 3.x (bundled with Python) |
| Android Debug Bridge (ADB) | Latest, via Android SDK Platform Tools |
| Android Companion App | `com.voting.companion` (custom app on phone) |

### 4.3 Python Dependencies

| Library | Version | Purpose |
|---------|---------|---------|
| opencv-python | 4.9.0.80 | Face detection (Haar cascade), image processing, HOG/LBP/Gabor feature extraction |
| numpy | 1.26.4 | Numerical computation for biometric encoding and comparison |
| Pillow | 10.2.0 | Image format conversion for Tkinter display |
| cryptography | 42.0.5 | AES-256 encryption (Fernet) for biometric data at rest |
| face-recognition | 1.3.0 | Optional dlib-based face encoding (falls back to OpenCV if unavailable) |
| dlib | 19.24.2 | Optional C++ face recognition backend (requires CMake to build) |
| tkinter | Built-in | GUI framework (ships with Python) |
| sqlite3 | Built-in | Database engine (ships with Python) |

### 4.4 Functional Requirements

| ID | Requirement | Status |
|----|-------------|--------|
| FR-01 | System shall register voters with personal details and dual biometric data | Implemented |
| FR-02 | System shall capture face images via laptop webcam using OpenCV | Implemented |
| FR-03 | System shall capture fingerprints via Android phone sensor over ADB | Implemented |
| FR-04 | System shall encrypt all biometric data before storage using AES-256 | Implemented |
| FR-05 | System shall verify voter identity by checking Voter ID against the database | Implemented |
| FR-06 | System shall authenticate voters using face recognition (80% threshold) | Implemented |
| FR-07 | System shall authenticate voters using fingerprint matching (90% threshold) | Implemented |
| FR-08 | System shall display candidates with NOTA option on a digital ballot | Implemented |
| FR-09 | System shall record votes with SHA-256 hash and generate a receipt | Implemented |
| FR-10 | System shall prevent duplicate voting by updating voter status | Implemented |
| FR-11 | System shall provide an admin dashboard with real-time status indicators | Implemented |
| FR-12 | System shall allow candidate management (add/view) | Implemented |
| FR-13 | System shall maintain an audit log of all operations | Schema ready, logging deferred |
| FR-14 | System shall support a local blockchain for vote integrity | Schema ready, logic deferred |

### 4.5 Non-Functional Requirements

| ID | Requirement | Details |
|----|-------------|---------|
| NFR-01 | Security | AES-256 (Fernet) encryption for biometric data; SHA-256 hashing for votes and registrations |
| NFR-02 | Offline Operation | Entire system operates without internet; SQLite local database with WAL journaling |
| NFR-03 | Usability | Dark "Secure Terminal" themed GUI; step-by-step guided workflow |
| NFR-04 | Performance | Vote processing timeout set to 500ms; webcam feed at ~30 FPS |
| NFR-05 | Reliability | Foreign key constraints, schema validation, duplicate vote prevention |
| NFR-06 | Privacy | Biometric data encrypted at rest; never stored in plaintext |
| NFR-07 | Portability | Runs on any Windows 10/11 machine with Python 3.x installed |

---

## 5. System Design

### 5.1 System Architecture

The system follows a **layered architecture** with clear separation of concerns:

```
+---------------------------------------------------------------+
|                       PRESENTATION LAYER                       |
|   gui/app.py  |  gui/admin_screen.py  |  gui/theme.py  | ...  |
+---------------------------------------------------------------+
|                       BUSINESS LOGIC LAYER                     |
|     core/registration.py  |  biometrics/*  |  security/*       |
+---------------------------------------------------------------+
|                       DATA ACCESS LAYER                        |
|   database/db_manager.py | database/voter_dao.py | vote_dao.py |
+---------------------------------------------------------------+
|                       DEVICE LAYER                             |
|               device/adb_manager.py (ADB over USB)             |
+---------------------------------------------------------------+
|                       STORAGE                                  |
|        SQLite3 (data/voting_system.db) | data/master.key       |
+---------------------------------------------------------------+
```

### 5.2 Directory Structure

```
Voting-system/
|-- main.py                     # Entry point
|-- setup_database.py           # DB initialization script
|-- requirements.txt            # Python dependencies
|-- config/
|   |-- settings.py             # Configurable paths, thresholds, dimensions
|   |-- constants.py            # Fixed constants (age limits, minutiae bounds)
|-- gui/
|   |-- app.py                  # VotingApp (Tk root, screen manager)
|   |-- theme.py                # Centralized colors, fonts, widget helpers
|   |-- admin_screen.py         # Operator dashboard
|   |-- registration_screen.py  # Voter registration form + biometric capture
|   |-- verification_screen.py  # Voter ID verification prompt
|   |-- authentication_screen.py # Dual biometric authentication
|   |-- voting_screen.py        # Ballot display + vote casting + receipt
|   |-- candidates_screen.py    # Candidate management (add/view)
|-- core/
|   |-- registration.py         # RegistrationService (validation + storage)
|-- biometrics/
|   |-- face_capture.py         # Webcam control, Haar cascade face detection
|   |-- face_encoder.py         # Face encoding (dlib or OpenCV LBP+HOG+Gabor)
|   |-- fingerprint_capture.py  # Fingerprint via ADB or simulation
|   |-- fingerprint_matcher.py  # Minutiae-based fingerprint comparison
|-- security/
|   |-- encryption.py           # CryptoService (AES-256 Fernet, SHA-256)
|   |-- hashing.py              # Standalone hash functions for votes/registration
|-- database/
|   |-- db_manager.py           # DatabaseManager (SQLite connection, schema init)
|   |-- voter_dao.py            # VoterDAO (CRUD for voters table)
|   |-- vote_dao.py             # VoteDAO (CRUD for votes table, results query)
|   |-- audit_dao.py            # AuditDAO (CRUD for audit_logs table)
|-- device/
|   |-- adb_manager.py          # ADBManager (phone communication, fingerprint scan)
|-- blockchain/                 # Placeholder for blockchain module (deferred)
|-- audit/                      # Placeholder for audit logging module (deferred)
|-- tests/                      # Placeholder for test suite (deferred)
|-- data/                       # Runtime data (created automatically)
|   |-- voting_system.db        # SQLite database
|   |-- master.key              # AES-256 master encryption key
|-- assets/
|   |-- candidate_symbols/      # Candidate party symbol images
|-- logs/                       # System log files
```

### 5.3 Database Design (ER Schema)

The database contains **7 tables** in SQLite3 with WAL journaling mode:

```
+------------------+        +------------------+        +---------------------+
|     voters       |        |   candidates     |        |       votes         |
+------------------+        +------------------+        +---------------------+
| voter_id (PK)    |<------>| candidate_id (PK)|<------>| vote_id (PK)        |
| name             |        | name             |        | voter_id (FK)       |
| age              |        | party            |        | candidate_id (FK)   |
| phone            |        | symbol_path      |        | vote_hash           |
| address          |        | is_nota          |        | booth_id            |
| face_encoding    |        +------------------+        | timestamp           |
| fingerprint_data |                                    | block_index         |
| voter_code       |                                    +---------------------+
| voting_status    |
| is_eligible      |        +---------------------+    +---------------------+
| registered_at    |        |  voting_sessions    |    |   audit_logs        |
| registration_hash|        +---------------------+    +---------------------+
+------------------+        | session_id (PK)     |    | log_id (PK)         |
                            | voter_id (FK)       |    | event_type          |
+------------------+        | token_hash          |    | voter_id            |
| device_registry  |        | issued_at           |    | booth_id            |
+------------------+        | expires_at          |    | device_id           |
| device_id (PK)   |        | is_used             |    | details             |
| device_type      |        | booth_id            |    | timestamp           |
| hardware_hash    |        +---------------------+    | log_hash            |
| booth_id         |                                    | prev_log_hash       |
| paired_device_id |        +---------------------+    +---------------------+
| public_key       |        | blockchain_blocks   |
| is_authorized    |        +---------------------+
| paired_at        |        | block_index (PK)    |
+------------------+        | timestamp           |
                            | vote_hash           |
                            | prev_block_hash     |
                            | nonce               |
                            | booth_id            |
                            | is_synced           |
                            +---------------------+
```

### 5.4 Data Flow Diagram

**Level 0 - Context Diagram:**

```
                    +----------------------------+
  Voter ---------->|  Biometric Voting System    |--------> Vote Receipt
 (ID, face, FP)    |                            |--------> Encrypted DB
                    +----------------------------+
  Admin ---------->|                              |--------> Status Dashboard
 (candidates)      +----------------------------+
```

**Level 1 - Major Processes:**

```
Voter --[ID, Name, Age, Phone, Address]-->  [1.0 Registration]
Voter --[Face Image via Webcam]----------->  [1.0 Registration] ---> Encrypted DB
Voter --[Fingerprint via ADB/Phone]------->  [1.0 Registration]

Voter --[Voter ID]------------------------> [2.0 Verification] ---> Checks DB
                                                    |
                                             [3.0 Authentication]
                                              |              |
                                         Face Match     FP Match
                                         (>=80%)       (>=90%)
                                                    |
                                             [4.0 Vote Casting]
                                              |              |
                                         Ballot Display  SHA-256 Hash
                                              |
                                         Vote Record + Receipt
```

### 5.5 Sequence Diagram - Complete Voting Flow

```
Admin       System        Voter       Webcam      Phone(ADB)     Database
  |            |            |            |            |              |
  |--Start-->  |            |            |            |              |
  |            |--Show Dashboard-------->|            |              |
  |            |            |            |            |              |
  === REGISTRATION PHASE ===
  |            |<--Enter Details---------|            |              |
  |            |--Activate Webcam------->|--Stream--->|              |
  |            |<--Capture Face---------|<--Frame----|              |
  |            |--Encode Face (LBP+HOG+Gabor)------->|              |
  |            |--Trigger FP Scan------>|            |--Scan------->|
  |            |<--Minutiae Data--------|            |<--Result-----|
  |            |--Encrypt (AES-256)---->|            |              |
  |            |--Store Registration--->|            |           -->|
  |            |--Show Voter Code------>|            |              |
  |            |            |            |            |              |
  === VOTING PHASE ===
  |            |<--Enter Voter ID-------|            |              |
  |            |--Check Existence------>|            |           -->|
  |            |--Check Eligibility---->|            |           -->|
  |            |--Check Voted Status--->|            |           -->|
  |            |--Start Face Auth------>|--Stream--->|              |
  |            |<--Capture & Compare----|<--Frame----|              |
  |            |--Decrypt Stored Face-->|            |           <--|
  |            |--Compare (Cosine Sim)->|   >=80%    |              |
  |            |--Start FP Auth-------->|            |--Scan------->|
  |            |<--Compare Minutiae-----|            |<--Result-----|
  |            |--Decrypt Stored FP---->|            |           <--|
  |            |--Match Minutiae------->|   >=90%    |              |
  |            |--Show Ballot---------->|            |              |
  |            |<--Select Candidate-----|            |              |
  |            |--Confirm Vote--------->|            |              |
  |            |--Hash (SHA-256)------->|            |              |
  |            |--Store Vote----------->|            |           -->|
  |            |--Update Status-------->|            |           -->|
  |            |--Show Receipt--------->|            |              |
```

---

## 6. User Interface

### 6.1 Design Philosophy

The GUI adopts a **"Secure Terminal"** aesthetic - a dark, authoritative, government-grade interface designed to convey security and trust. The visual design choices include:

- **Color Palette:** Deep navy backgrounds (`#0a0e1a`, `#0f1628`), electric cyan accent (`#00b4d8`), with semantic colors for success (green), error (red), and warning (amber)
- **Typography:** Segoe UI for readability, Consolas monospace for IDs/hashes/codes
- **Layout:** Card-based panels with subtle borders, status indicator dots, accent divider lines
- **Interaction:** Hover effects on all interactive elements, cursor changes, disabled state styling

### 6.2 Screen Descriptions

#### Screen 1: Admin Dashboard (`admin_screen.py`)
- **Purpose:** Central operator command center
- **Components:**
  - Title bar with "BIOMETRIC VOTING SYSTEM" heading and SECURE status badge
  - Real-time status row showing: Phone connection, Registered voter count, Votes cast count, Booth ID
  - REFRESH button to poll ADB device status and database counts
  - Three operation cards in a grid:
    - **01 - REGISTER VOTER**: Navigate to voter enrollment
    - **02 - START VOTING**: Navigate to voter verification
    - **03 - CANDIDATES**: Navigate to candidate management
  - Cards have hover effects, accent color bars, and click-to-launch behavior

#### Screen 2: Voter Registration (`registration_screen.py`)
- **Purpose:** Enroll new voters with personal details and biometric capture
- **Layout:** Split panel - form on the left, camera preview on the right
- **Components:**
  - Step indicator (STEP 1/3 - FILL FORM / STEP 2/3 - CAPTURE FACE / STEP 3/3 - CAPTURE FINGERPRINT)
  - Form fields: Voter ID, Full Name, Age, Phone, Address
  - CAPTURE FACE button (activates webcam, shows live feed with face detection boxes)
  - CAPTURE & ENCODE FACE button (snaps current frame, runs encoding pipeline)
  - CAPTURE PRINT button (triggers ADB fingerprint scan or simulation)
  - Status indicators with colored dots for face and fingerprint capture status
  - REGISTER VOTER button (validates form + biometrics, encrypts, stores)
  - Camera viewport (420x320 fixed size) with live Haar cascade face detection overlay

#### Screen 3: Voter Verification (`verification_screen.py`)
- **Purpose:** Verify voter eligibility before biometric authentication
- **Layout:** Centered terminal-style prompt
- **Components:**
  - Large monospace Voter ID input field (22-character width, centered)
  - VERIFY button (checks: voter exists, is eligible, has not yet voted)
  - Status messages: VOTER NOT FOUND (red), NOT ELIGIBLE (red), ALREADY VOTED (red), VERIFIED (green)
  - Auto-proceeds to authentication screen on success after 1-second delay

#### Screen 4: Biometric Authentication (`authentication_screen.py`)
- **Purpose:** Dual biometric verification (face + fingerprint)
- **Layout:** Dual-panel with progress pipeline at top
- **Components:**
  - Progress pipeline: 1. FACE SCAN -> 2. FINGERPRINT -> 3. AUTHORIZED (with colored status dots)
  - Voter ID badge displayed in header
  - Left panel - Face Verification:
    - Live webcam feed (380x280 viewport)
    - START FACE SCAN / VERIFY NOW button
    - Match score display (e.g., "MATCH: 92.3%")
    - Threshold indicator (80%)
  - Right panel - Fingerprint Verification:
    - Enabled only after face verification passes
    - SCAN FINGERPRINT button (triggers ADB or simulation)
    - Match score display with threshold (90%)
    - Visual feedback icons for scanning/verified/failed states
  - Auto-proceeds to ballot on dual authentication success

#### Screen 5: Ballot & Vote Casting (`voting_screen.py`)
- **Purpose:** Display candidates and cast vote
- **Layout:** Candidate grid with confirmation bar at bottom
- **Components:**
  - OFFICIAL BALLOT header with authenticated voter badge
  - Instruction text ("Select one candidate. This action is final.")
  - Candidate cards in a 2-column grid:
    - Each card shows: candidate number, name, party, accent color bar
    - Click to select (highlighted border, filled radio indicator)
    - NOTA option displayed with muted styling
  - Bottom confirmation bar:
    - Selected candidate display
    - CONFIRM & CAST VOTE button (enabled only after selection)
    - Confirmation dialog before final submission
  - Vote Receipt screen (post-vote):
    - Large green checkmark and "VOTE RECORDED" message
    - Receipt card with: Vote ID, SHA-256 Hash, Timestamp, Booth ID
    - DONE - NEXT VOTER button to reset system

#### Screen 6: Candidate Management (`candidates_screen.py`)
- **Purpose:** Add and view election candidates
- **Components:**
  - Inline add form (Name + Party fields with + ADD button)
  - Table view with columns: ID, Name, Party, Type (CANDIDATE / NOTA)
  - Alternating row colors for readability
  - NOTA candidate auto-inserted on first run

### 6.3 Navigation Flow

```
                    +-------------------+
                    |  Admin Dashboard  |
                    +-------------------+
                   /         |           \
                  v          v            v
     +-------------+  +-----------+  +------------+
     | Registration |  |Verification|  | Candidates |
     +-------------+  +-----------+  +------------+
                             |
                             v
                    +----------------+
                    |Authentication  |
                    |(Face + FP)     |
                    +----------------+
                             |
                             v
                    +----------------+
                    | Ballot / Vote  |
                    +----------------+
                             |
                             v
                    +----------------+
                    | Vote Receipt   |
                    +----------------+
                             |
                             v
                    (Back to Dashboard)
```

---

## 7. List of Modules

### Module 1: Configuration Module (`config/`)
- **Files:** `settings.py`, `constants.py`
- **Purpose:** Centralized configuration for database paths, ADB paths, biometric thresholds, GUI dimensions, session timeouts, and fixed constants like minimum voter age
- **Key Parameters:** Face threshold (80%), Fingerprint threshold (90%), Window size (1024x768), Booth ID

### Module 2: Database Module (`database/`)
- **Files:** `db_manager.py`, `voter_dao.py`, `vote_dao.py`, `audit_dao.py`
- **Purpose:** SQLite3 database management with WAL journaling, schema initialization for 7 tables, and Data Access Objects (DAO) for voters, votes, and audit logs
- **Key Classes:** `DatabaseManager`, `VoterDAO`, `VoteDAO`, `AuditDAO`

### Module 3: Security Module (`security/`)
- **Files:** `encryption.py`, `hashing.py`
- **Purpose:** Cryptographic operations including AES-256 encryption (Fernet) for biometric data, SHA-256 hashing for vote integrity and registration verification, voter code generation
- **Key Classes:** `CryptoService`
- **Key Functions:** `sha256_hash()`, `hash_registration()`, `hash_vote()`

### Module 4: Device Communication Module (`device/`)
- **Files:** `adb_manager.py`
- **Purpose:** Android Debug Bridge communication for fingerprint capture via the companion phone app. Handles device detection, command execution, file transfer, and fingerprint scan triggering with JSON result polling
- **Key Classes:** `ADBManager`, `DeviceStatus`

### Module 5: Biometrics Module (`biometrics/`)
- **Files:** `face_capture.py`, `face_encoder.py`, `fingerprint_capture.py`, `fingerprint_matcher.py`
- **Purpose:** Complete biometric pipeline - webcam control, face detection (Haar cascade), face encoding (multi-feature: LBP + HOG + Gabor + Intensity), fingerprint capture (ADB or simulation), and minutiae-based fingerprint matching
- **Key Classes:** `FaceCapture`, `FaceEncoder`, `FingerprintCapture`, `FingerprintData`, `FingerprintMatcher`

### Module 6: Core Business Logic Module (`core/`)
- **Files:** `registration.py`
- **Purpose:** Voter registration workflow orchestration - form validation, biometric encryption, voter code generation, database storage coordination
- **Key Classes:** `RegistrationService`

### Module 7: GUI Module (`gui/`)
- **Files:** `app.py`, `theme.py`, `admin_screen.py`, `registration_screen.py`, `verification_screen.py`, `authentication_screen.py`, `voting_screen.py`, `candidates_screen.py`
- **Purpose:** Complete Tkinter-based graphical interface with "Secure Terminal" dark theme, screen navigation via `place()` stacking and `tkraise()`, centralized theming, and all user interaction screens
- **Key Classes:** `VotingApp`, `AdminScreen`, `RegistrationScreen`, `VerificationScreen`, `AuthenticationScreen`, `VotingScreen`, `CandidatesScreen`

### Module 8: Blockchain Module (`blockchain/`) - *Deferred*
- **Purpose:** Local blockchain for vote immutability. Database schema (blockchain_blocks table) is ready; mining and chain validation logic is planned for the next phase

### Module 9: Audit Module (`audit/`) - *Deferred*
- **Purpose:** Tamper-evident audit logging with hash chains. Database schema (audit_logs table) and DAO are ready; event logging integration is planned for the next phase

---

## 8. Backend Processes of Completed Modules

### 8.1 Application Initialization (`main.py`)

**Process Flow:**
1. `DatabaseManager` is instantiated; it creates the `data/` directory and connects to `voting_system.db`
2. `db.init_schema()` executes DDL to create all 7 tables if they do not exist (voters, candidates, votes, voting_sessions, device_registry, audit_logs, blockchain_blocks)
3. NOTA candidate is auto-inserted if the candidates table is empty
4. All services are instantiated: `CryptoService`, `ADBManager`, `FaceCapture`, `FaceEncoder`, `FingerprintCapture`, `FingerprintMatcher`
5. `VotingApp` (Tkinter root) is created and receives all services via dependency injection
6. All 6 screens are registered via `app.register_screen()` which instantiates each frame and stacks them using `place(relwidth=1, relheight=1)`
7. Admin dashboard is shown and the Tkinter main loop starts

### 8.2 Database Layer (`database/db_manager.py`)

**Process:**
- Opens a single persistent SQLite3 connection with `row_factory=sqlite3.Row` for dictionary-style access
- Enables WAL (Write-Ahead Logging) journal mode for concurrent read performance
- Enables foreign key constraints for referential integrity
- Provides `execute()`, `fetch_one()`, `fetch_all()` methods that auto-commit
- Schema initialization creates all 7 tables with appropriate constraints:
  - `voters.age CHECK(age >= 18)` - enforces minimum age at DB level
  - `device_registry.device_type CHECK(device_type IN ('laptop', 'mobile'))` - enum validation
  - Foreign keys link votes to voters and candidates

### 8.3 Encryption & Hashing (`security/encryption.py`, `security/hashing.py`)

**AES-256 Encryption (CryptoService):**
1. On first run, generates a Fernet key (AES-256-CBC) and saves to `data/master.key`
2. On subsequent runs, loads the existing key from disk
3. `encrypt(plaintext)` - encrypts biometric data (face encoding bytes, fingerprint JSON) before database storage
4. `decrypt(ciphertext)` - decrypts stored biometric data during authentication
5. `generate_voter_code()` - creates unique voter codes in format `VC-XXXXXXXXXXXX` using `secrets.token_hex(6)`

**SHA-256 Hashing:**
- `hash_registration()` - hashes voter details (voter_id, name, age, phone, address) as a JSON payload to create a tamper-detection registration hash
- `hash_vote()` - hashes vote payload (voter_id, candidate_id, booth_id, timestamp) to create a unique, verifiable vote hash stored with each vote record

### 8.4 ADB Communication (`device/adb_manager.py`)

**Device Connection Check:**
1. Executes `adb devices` and parses output for connected devices
2. If device found, queries `ro.product.model` property for device name
3. Returns `DeviceStatus` object with connection state, device ID, and model name

**Fingerprint Scan Trigger:**
1. Deletes any old result file from the companion app's internal storage using `run-as`
2. Launches `com.voting.companion/.FingerprintActivity` via ADB `am start` with intent extras (voter_id, mode)
3. Input sanitization: voter_id is validated against regex `^[A-Za-z0-9_\-]{1,50}$` to prevent ADB command injection
4. Polls for result file using `run-as com.voting.companion cat files/fp_scan.json` every 1 second for up to 30 seconds
5. On success, parses JSON result containing minutiae data; on timeout, returns None
6. Cleans up result file after reading

**Additional Checks:**
- `check_fingerprint_sensor()` - queries `pm list features` for `android.hardware.fingerprint`
- `check_companion_app()` - queries `pm list packages` for `com.voting.companion`

### 8.5 Face Capture & Encoding (`biometrics/face_capture.py`, `biometrics/face_encoder.py`)

**Face Capture Process:**
1. Opens webcam via `cv2.VideoCapture(0)` at 640x480 resolution
2. Captures frames at ~30 FPS in a Tkinter `after()` loop
3. Runs Haar cascade face detection (`haarcascade_frontalface_default.xml`) on each frame
4. Draws green rectangles around detected faces for visual feedback
5. On "snap", the current frame is sent to the encoder

**Face Encoding Pipeline (OpenCV backend - when dlib is unavailable):**
1. **Detection:** Haar cascade detects face region; selects largest face
2. **Preprocessing:** Adds 15% margin around face, applies CLAHE (Contrast Limited Adaptive Histogram Equalization) for lighting normalization, resizes to 200x200
3. **LBP (Local Binary Pattern):** Computes 8-neighbor LBP using vectorized numpy operations over a 10x10 grid, producing 32-bin histograms per cell (3200 features)
4. **HOG (Histogram of Oriented Gradients):** Computes Sobel gradients, magnitude, and orientation; bins into 9 orientation bins over an 8x8 grid (576 features)
5. **Gabor Filters:** Applies a bank of 24 Gabor kernels (6 orientations x 2 sigmas x 2 wavelengths) and extracts mean/std statistics over a 4x4 grid (768 features)
6. **Intensity Profile:** Multi-resolution downsampling at 50x50, 25x25, 10x10 scales (3225 features)
7. **Normalization:** Each feature set is L2-normalized independently, then concatenated into a single high-dimensional vector

**Face Comparison:**
- Uses cosine similarity between encoding vectors
- Maps from [-1, 1] to [0, 1] range
- Threshold: 80% (configurable in `settings.py`)

### 8.6 Fingerprint Capture & Matching (`biometrics/fingerprint_capture.py`, `biometrics/fingerprint_matcher.py`)

**Fingerprint Capture:**
1. If phone is connected via ADB: triggers real fingerprint scan through companion app (see section 8.4)
2. If no phone connected (simulation mode):
   - **Registration:** Generates deterministic minutiae using a SHA-256-seeded RNG from voter_id, ensuring the same ID always produces the same template (10-14 minutiae points with x, y, angle, type)
   - **Verification:** Regenerates the base template from voter_id, then adds controlled Gaussian noise (sigma=3px spatial, sigma=5 degrees angular) to simulate natural sensor variance

**Fingerprint Matching (Minutiae Comparison):**
1. For each stored minutiae point, finds the nearest live minutiae point using Euclidean distance + angular difference (weighted at 0.5)
2. A minutiae pair is considered "matched" if combined distance < 20.0
3. Uses greedy matching with a "used" set to prevent duplicate matches
4. Similarity score = matched count / max(stored count, live count)
5. Threshold: 90% (configurable in `settings.py`)

### 8.7 Voter Registration (`core/registration.py`)

**Process Flow:**
1. **Duplicate Check:** Queries database to ensure voter_id does not already exist
2. **Validation:** Checks voter_id length (>=3), name not empty, age >= 18, phone length (>=10), address not empty
3. **Biometric Encryption:**
   - Face encoding (numpy array) is converted to raw bytes via `tobytes()`, then encrypted with AES-256 Fernet
   - Fingerprint data (minutiae JSON) is serialized via `to_bytes()`, then encrypted with AES-256 Fernet
4. **Voter Code Generation:** Creates a unique code in format `VC-XXXXXXXXXXXX` using cryptographically secure random bytes
5. **Registration Hash:** SHA-256 hash of voter details JSON for integrity verification
6. **Database Storage:** Inserts all data into the voters table with `voting_status='not_voted'` and `is_eligible=1`
7. **Result:** Returns success with voter code, or error message on failure

### 8.8 Voter Verification (`gui/verification_screen.py`)

**Process Flow:**
1. Operator or voter enters Voter ID in the centered terminal prompt
2. System queries `VoterDAO.get_voter(voter_id)` to check existence
3. **Three-step validation:**
   - Voter exists in database? (if not: "VOTER NOT FOUND")
   - `is_eligible == 1`? (if not: "NOT ELIGIBLE TO VOTE")
   - `voting_status == 'not_voted'`? (if not: "ALREADY VOTED - ACCESS DENIED")
4. On all checks passing: displays "VERIFIED" in green, sets voter_id in app state, and navigates to authentication screen after 1 second

### 8.9 Biometric Authentication (`gui/authentication_screen.py`)

**Process Flow:**
1. **Pipeline visualization** shows 3 steps: FACE SCAN -> FINGERPRINT -> AUTHORIZED
2. **Face Authentication:**
   - Activates webcam and shows live feed with face detection overlay
   - On "VERIFY NOW" click, encodes the current frame
   - Decrypts stored face encoding from database using `CryptoService.decrypt()`
   - Reconstructs numpy array from decrypted bytes
   - Compares using cosine similarity (OpenCV backend) or L2 distance (dlib backend)
   - If similarity >= 80%: face passes, fingerprint panel is enabled
   - If similarity < 80%: authentication fails, voter is returned to dashboard
3. **Fingerprint Authentication (only after face passes):**
   - Triggers fingerprint capture via ADB or simulation (runs in background thread to avoid GUI freeze)
   - Decrypts stored fingerprint data from database
   - Deserializes into `FingerprintData` object
   - Compares minutiae using `FingerprintMatcher.compare_minutiae()`
   - If similarity >= 90%: fingerprint passes, pipeline shows "AUTHORIZED"
   - If similarity < 90%: authentication fails
4. **On dual success:** Shows success dialog, navigates to ballot screen

### 8.10 Vote Casting (`gui/voting_screen.py`)

**Process Flow:**
1. Loads all candidates from database, sorted with NOTA last
2. Displays candidates in a 2-column card grid with selection interaction
3. On candidate selection: highlights card, updates selection label, enables confirm button
4. **Confirmation:** Shows a Yes/No dialog warning that the action is final and irreversible
5. **Vote Recording:**
   - Generates UUID v4 as `vote_id`
   - Captures current ISO timestamp
   - Computes SHA-256 hash of vote payload (voter_id, candidate_id, booth_id, timestamp)
   - Inserts vote record via `VoteDAO.create_vote()` with the hash and booth ID
   - Updates voter's status to `'already_voted'` via `VoterDAO.update_voting_status()`
6. **Receipt Display:**
   - Replaces ballot screen with a receipt showing: truncated Vote ID, truncated SHA-256 hash, timestamp, and booth ID
   - "DONE - NEXT VOTER" button resets system to admin dashboard for the next voter

### 8.11 Screen Management (`gui/app.py`)

**Navigation Mechanism:**
- All screens are `tk.Frame` subclasses stacked at the same position using `place(relx=0, rely=0, relwidth=1, relheight=1)`
- `show_screen(name)` calls `tkraise()` on the target frame to bring it to the front
- Each screen has an `on_show(**kwargs)` method called before raising, used to reset state and receive parameters (e.g., voter_id)
- `reset_for_next_voter()` clears voter state and returns to admin dashboard

**Service Dependency Injection:**
- `VotingApp` holds references to all 7 services (db, crypto, adb, face_capture, face_encoder, fp_capture, fp_matcher)
- Each screen receives `self.app` reference and accesses services via `self.app.db`, `self.app.crypto`, etc.
- This centralizes resource management and ensures proper cleanup on window close

---

*Document prepared for Third Review - Arasu Engineering College, Department of CSE*
*Project: Secure Offline Biometric Voting System (50% Implementation)*
