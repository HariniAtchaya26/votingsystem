# Biometric Voting System - Development Roadmap

## Feature-Dev Structured Roadmap

This roadmap is organized as a structured sequence of feature development tasks, designed to be executed using the Feature-Dev methodology. Each feature is self-contained with clear inputs, outputs, and acceptance criteria.

---

## Phase 1: Foundation & System Setup

### Feature 1.1: Project Scaffolding
```
Type: Setup
Priority: P0 (Blocker)
Dependencies: None
```
**Description**: Create the full project directory structure, virtual environment, requirements.txt, and configuration files.

**Deliverables**:
- Directory tree as defined in architecture doc (gui/, core/, biometrics/, device/, security/, blockchain/, database/, audit/, config/, tests/, assets/, data/, logs/)
- `requirements.txt` with pinned versions
- `config/settings.py` with all configurable parameters
- `config/constants.py` with thresholds and limits
- `main.py` entry point (skeleton)

**Acceptance Criteria**:
- [ ] All directories created
- [ ] `pip install -r requirements.txt` succeeds
- [ ] `python main.py` runs without import errors (shows empty window)

---

### Feature 1.2: ADB Communication Layer & Webcam Setup
```
Type: Core Infrastructure
Priority: P0 (Blocker)
Dependencies: 1.1
```
**Description**: Implement ADB device detection for fingerprint sensor, booth token management, and laptop webcam initialization for face recognition.

**Deliverables**:
- `device/adb_manager.py` — ADB command wrapper (fingerprint sensor focus)
- `device/device_health.py` — Connection monitoring (ADB + webcam)
- `device/unique_id_manager.py` — Per-voter Unique ID cross-device linkage
- Laptop webcam detection and validation
- Unit tests for ADB communication and webcam

**Acceptance Criteria**:
- [ ] `ADBManager.check_connection()` returns connected device info
- [ ] `ADBManager.execute_command("shell getprop ro.product.model")` returns phone model
- [ ] Fingerprint sensor accessible via ADB
- [ ] Laptop webcam detected and frame capture works
- [ ] Booth token generation and sharing between devices works
- [ ] Connection loss detected within 5 seconds

---

### Feature 1.3: Database Layer
```
Type: Core Infrastructure
Priority: P0 (Blocker)
Dependencies: 1.1
```
**Description**: Implement SQLite database initialization, schema creation, and DAO classes for all tables.

**Deliverables**:
- `database/db_manager.py` — Connection management, schema init, WAL mode
- `database/voter_dao.py` — Voter CRUD operations
- `database/vote_dao.py` — Vote storage and retrieval
- `database/audit_dao.py` — Audit log storage
- `setup_database.py` — Database initialization script
- Unit tests for all DAOs

**Acceptance Criteria**:
- [ ] `setup_database.py` creates all 7 tables with correct schema
- [ ] WAL mode enabled for crash recovery
- [ ] CRUD operations work for voters, votes, sessions, devices, audit logs
- [ ] Foreign key constraints enforced

---

### Feature 1.4: Cryptography Foundation
```
Type: Core Infrastructure
Priority: P0 (Blocker)
Dependencies: 1.1
```
**Description**: Implement AES-256 encryption/decryption for biometric data, SHA-256 hashing for votes and audit logs, and key management.

**Deliverables**:
- `security/encryption.py` — CryptoService class
- `security/hashing.py` — SHA-256 utilities
- Master key generation and secure storage
- Unit tests for encryption round-trip and hash consistency

**Acceptance Criteria**:
- [ ] Encrypt → Decrypt round-trip produces identical data
- [ ] SHA-256 hash is deterministic for same input
- [ ] Master key stored in protected file (not in database)
- [ ] Different plaintexts produce different ciphertexts

---

### Feature 1.5: GUI Application Shell
```
Type: UI Framework
Priority: P0 (Blocker)
Dependencies: 1.1
```
**Description**: Create the main Tkinter application window with screen navigation framework and operator dashboard skeleton.

**Deliverables**:
- `gui/app.py` — Main VotingApp class (Tk root), screen manager
- `gui/admin_screen.py` — Dashboard with navigation buttons
- Screen transition system (show/hide frames)
- Application styling/theme configuration

**Acceptance Criteria**:
- [ ] Application launches with full-screen window
- [ ] Dashboard shows navigation buttons (Register, Verify, Results, Status)
- [ ] Screen transitions work without flickering
- [ ] Application closes cleanly

---

### Feature 1.6: Audit Logging System
```
Type: Core Infrastructure
Priority: P1 (High)
Dependencies: 1.3, 1.4
```
**Description**: Implement tamper-evident chained audit logging.

**Deliverables**:
- `audit/logger.py` — AuditLogger with hash-chained entries
- `audit/event_types.py` — Event type constants
- `validate_audit.py` — Chain validation utility
- Unit tests for chain integrity

**Acceptance Criteria**:
- [ ] Each log entry contains hash of previous entry
- [ ] Modifying any entry breaks the chain (validation detects it)
- [ ] All event types from specification are defined
- [ ] `validate_audit.py` reports chain status

---

## Phase 2: Voter Registration Module

### Feature 2.1: Registration Form UI
```
Type: UI Feature
Priority: P0 (Blocker)
Dependencies: 1.5
```
**Description**: Build the voter registration form with input validation.

**Deliverables**:
- `gui/registration_screen.py` — Form with all fields
- Input validation (name non-empty, age ≥ 18, voter ID format, phone format)
- Error display for invalid inputs
- "Capture Face" and "Capture Fingerprint" buttons

**Acceptance Criteria**:
- [ ] All fields rendered with labels
- [ ] Validation rejects invalid input with clear messages
- [ ] Buttons trigger callbacks (not yet wired to biometrics)

---

### Feature 2.2: Face Capture & Encoding (Laptop Webcam)
```
Type: Biometric Feature
Priority: P0 (Blocker)
Dependencies: 1.2, 1.4
```
**Description**: Capture face via laptop's built-in webcam, display live feed, detect face, encode as 128-dimension vector, encrypt and store.

**Deliverables**:
- `biometrics/face_capture.py` — Laptop webcam control, face detection
- `biometrics/face_encoder.py` — 128-dim encoding, comparison
- Live webcam feed display in registration screen
- Auto-detection of face in frame

**Acceptance Criteria**:
- [ ] Laptop webcam activates via OpenCV
- [ ] Live webcam feed displays in Tkinter window
- [ ] Face automatically detected and highlighted
- [ ] 128-dim encoding generated
- [ ] Encoding encrypts and stores successfully

---

### Feature 2.3: Fingerprint Capture & Storage (Mobile Sensor)
```
Type: Biometric Feature
Priority: P0 (Blocker)
Dependencies: 1.2, 1.4
```
**Description**: Capture fingerprint via mobile phone's fingerprint sensor (ADB), extract minutiae points, encrypt and store. Voter's Unique ID links the mobile scan to the laptop session.

**Deliverables**:
- `biometrics/fingerprint_capture.py` — Mobile sensor control via ADB
- `biometrics/fingerprint_matcher.py` — Minutiae extraction
- Visual feedback during capture (waiting → captured → processed)

**Acceptance Criteria**:
- [ ] Mobile fingerprint sensor activates via ADB
- [ ] Scan captured and transferred to laptop via USB
- [ ] Minutiae points extracted
- [ ] Data encrypted and stored in database

---

### Feature 2.4: Registration Business Logic
```
Type: Business Logic
Priority: P0 (Blocker)
Dependencies: 2.1, 2.2, 2.3, 1.3, 1.6
```
**Description**: Wire registration form to biometric capture, database storage, and audit logging. Generate unique voter code.

**Deliverables**:
- `core/registration.py` — RegistrationService class
- Duplicate voter ID check
- Voter code generation
- Registration audit log entry
- Success/failure feedback to UI

**Acceptance Criteria**:
- [ ] Complete registration flow: form → face → fingerprint → save → confirm
- [ ] Duplicate voter ID rejected
- [ ] Voter code displayed on success
- [ ] Voter status initialized to "Not Voted"
- [ ] Audit log entry created (VOTER_REGISTERED)

---

## Phase 3: Authentication & Voting Module

### Feature 3.0: Unique ID & Booth Token System
```
Type: Security Feature
Priority: P0 (Blocker)
Dependencies: 1.2, 1.3, 1.5
```
**Description**: Implement the Unique ID entry system where the voter's Unique ID is entered on both the laptop and mobile device, validated via the shared booth token.

**Deliverables**:
- `gui/unique_id_screen.py` — Unique ID entry screen on laptop
- `device/unique_id_manager.py` — Cross-device Unique ID validation
- ADB commands to push/query Unique ID on mobile
- Booth token validation during Unique ID check

**Acceptance Criteria**:
- [ ] Unique ID can be entered on laptop
- [ ] Unique ID can be sent to mobile via ADB
- [ ] System validates Unique ID matches on both devices
- [ ] Mismatch → rejection with clear error message
- [ ] Audit log entry created (UNIQUE_ID_VALIDATED or UNIQUE_ID_MISMATCH)

---

### Feature 3.1: Voter ID Verification Screen
```
Type: UI + Business Logic
Priority: P0 (Blocker)
Dependencies: 3.0, 1.5, 1.3
```
**Description**: Build voter ID input screen with validation against database. Requires Unique ID to be validated first.

**Deliverables**:
- `gui/verification_screen.py` — ID input and validation display
- `core/authentication.py` — AuthenticationService.validate_voter_id()
- Check: ID exists, voting_status == "not_voted", is_eligible == 1

**Acceptance Criteria**:
- [ ] Unique ID must be validated before Voter ID entry
- [ ] Voter enters ID → system validates in ≤1 second
- [ ] Invalid ID → "Voter not found" message
- [ ] Already voted → "Already Voted" block message
- [ ] Not eligible → "Not Eligible" block message
- [ ] Valid → proceed to authentication

---

### Feature 3.2: Face Verification (Laptop Webcam)
```
Type: Biometric Feature
Priority: P0 (Blocker)
Dependencies: 2.2, 3.1
```
**Description**: Live face capture via laptop webcam, encoding comparison against stored data, 85% threshold enforcement.

**Deliverables**:
- Face verification in `core/authentication.py` — verify_face()
- Live laptop webcam feed during verification
- Similarity score calculation (Euclidean distance → percentage)
- Pass/fail determination against 85% threshold
- Audit logging (AUTH_FACE_SUCCESS / AUTH_FACE_FAILURE)

**Acceptance Criteria**:
- [ ] Laptop webcam activates for face capture
- [ ] Correct voter's face → match ≥ 85% → PASS
- [ ] Different person's face → match < 85% → FAIL
- [ ] Failure terminates voting attempt
- [ ] Audit log records similarity score

---

### Feature 3.3: Fingerprint Verification (Mobile Sensor)
```
Type: Biometric Feature
Priority: P0 (Blocker)
Dependencies: 2.3, 3.2
```
**Description**: Fingerprint scan via mobile sensor (ADB), minutiae comparison against stored data, 90% threshold enforcement. Unique ID on mobile links scan to voter session.

**Deliverables**:
- Fingerprint verification in `core/authentication.py` — verify_fingerprint()
- Mobile sensor activation via ADB with Unique ID linkage
- Similarity score calculation
- Pass/fail determination against 90% threshold
- Audit logging (AUTH_FP_SUCCESS / AUTH_FP_FAILURE)
- Both biometrics pass → success message on laptop (BIOMETRIC_MATCH_SUCCESS)

**Acceptance Criteria**:
- [ ] Mobile fingerprint sensor activates via ADB
- [ ] Correct voter's fingerprint → match ≥ 90% → PASS
- [ ] Different person's fingerprint → match < 90% → FAIL
- [ ] Failure terminates voting attempt (even if face passed)
- [ ] Both face + fingerprint pass → success message displayed on laptop
- [ ] Ballot shown ONLY after both biometrics match
- [ ] Audit log records similarity score

---

### Feature 3.4: Ballot Screen & Vote Casting
```
Type: UI + Business Logic
Priority: P0 (Blocker)
Dependencies: 3.3, 1.3
```
**Description**: Display candidates (only after both biometrics pass), allow selection, show confirmation, process vote with hash confirmation and smart contract storage.

**Deliverables**:
- `gui/voting_screen.py` — Candidate display, selection, confirmation
- `gui/hash_confirm_screen.py` — Vote hash confirmation display
- `core/voting.py` — VotingService.cast_vote()
- Candidate display with party symbols and NOTA
- Confirmation dialog: "You selected [X]. Confirm?"
- Vote processing: hash → confirm hash on screen → store as smart contract → blockchain block → status update → audit log
- Success message with Vote ID, hash, and timestamp

**Acceptance Criteria**:
- [ ] Ballot shown ONLY after both biometrics match and success message displayed
- [ ] All candidates displayed with symbols
- [ ] NOTA option available
- [ ] Confirmation screen prevents accidental votes
- [ ] Vote hash displayed and confirmed on laptop before storage
- [ ] Vote stored as smart contract on local blockchain
- [ ] Vote processing ≤ 500ms
- [ ] Voter status updated to "Already Voted"
- [ ] Audit log entries created (VOTE_CAST, VOTE_HASH_CONFIRMED, SMART_CONTRACT_STORED)
- [ ] Unique ID cleared from both devices after completion
- [ ] System resets for next voter

---

## Phase 4: Blockchain & Advanced Security

### Feature 4.1: Local Blockchain Implementation
```
Type: Security Feature
Priority: P1 (High)
Dependencies: 1.4, 3.4
```
**Description**: Implement a local blockchain where each vote creates a new block.

**Deliverables**:
- `blockchain/block.py` — Block data structure
- `blockchain/chain.py` — BlockchainService (add, validate, query)
- `blockchain/ledger.py` — Encrypted local ledger backup
- Genesis block creation in setup_database.py
- `validate_chain.py` — Chain validation utility

**Acceptance Criteria**:
- [ ] Genesis block created on database init
- [ ] Each vote adds a block (vote_hash, prev_block_hash, timestamp, booth_id)
- [ ] Chain validation detects any modified block
- [ ] `validate_chain.py` reports chain integrity status

---

### Feature 4.2: Session Token System
```
Type: Security Feature
Priority: P1 (High)
Dependencies: 3.3
```
**Description**: Generate single-use, time-bound, booth-specific session tokens after biometric authentication.

**Deliverables**:
- `security/token_manager.py` — TokenManager class
- `core/session.py` — Session lifecycle management
- Token generation, validation, consumption, cleanup
- Token required before vote can be cast

**Acceptance Criteria**:
- [ ] Token generated only after both biometrics pass
- [ ] Token is single-use (rejected on second use)
- [ ] Token expires after configured timeout (5 min)
- [ ] Token is booth-specific
- [ ] Invalid/expired/reused token → vote rejected

---

### Feature 4.3: Cryptographic Device Pairing
```
Type: Security Feature
Priority: P1 (High)
Dependencies: 1.2
```
**Description**: Implement cryptographic pairing protocol between laptop and Android phone.

**Deliverables**:
- `device/device_pairing.py` — DevicePairing class
- `security/device_auth.py` — Device whitelist and authorization
- `setup_booth.py` — Booth device registration utility
- Pairing protocol: token generation → USB transfer → signature → verification

**Acceptance Criteria**:
- [ ] Paired devices can access camera and fingerprint sensor
- [ ] Unpaired device → System Locked
- [ ] Device ID verified on every biometric request
- [ ] Unauthorized device rejection logged in audit

---

### Feature 4.4: Real-Time Face Count Monitor (Laptop Webcam)
```
Type: Security Feature
Priority: P1 (High)
Dependencies: 2.2
```
**Description**: Continuous laptop webcam monitoring during voting to enforce exactly one face in frame.

**Deliverables**:
- `biometrics/face_monitor.py` — FaceMonitor class (background thread, uses laptop webcam)
- Face count check every 200ms via laptop webcam
- Screen lock on multi-face detection
- Visual warning display
- Violation logging

**Acceptance Criteria**:
- [ ] Laptop webcam used for face monitoring (not mobile camera)
- [ ] Exactly 1 face → normal operation
- [ ] 0 faces → warning message (non-blocking)
- [ ] 2+ faces → voting screen locked → visual warning → audit log
- [ ] Repeated violations → operator alert
- [ ] Monitoring runs without significant UI lag

---

### Feature 4.5: Blockchain Sync Utility
```
Type: Utility
Priority: P2 (Medium)
Dependencies: 4.1
```
**Description**: Post-election tool to sync local blockchain to central network.

**Deliverables**:
- `blockchain/sync.py` — Sync service
- `sync_blockchain.py` — CLI sync utility
- Validation of each block before sync
- Inconsistency detection and reporting

**Acceptance Criteria**:
- [ ] Unsynced blocks identified and transferred
- [ ] Smart contract rules validated during sync
- [ ] Inconsistencies flagged (not silently ignored)
- [ ] Sync completion logged in audit trail

---

## Phase 5: Integration & Polish

### Feature 5.1: End-to-End Flow Integration
```
Type: Integration
Priority: P0 (Blocker)
Dependencies: All Phase 1-4 features
```
**Description**: Wire all modules into a seamless registration → authentication → voting → confirmation pipeline.

**Deliverables**:
- Complete screen flow in `gui/app.py`
- All module callbacks properly connected
- Error handling at every transition point
- System auto-reset after each voter completes

**Acceptance Criteria**:
- [ ] Full flow works: Register → Unique ID (both devices) → Verify ID → Face (webcam) → FP (mobile) → Success → Ballot → Vote → Hash Confirm → Smart Contract → Reset
- [ ] All error paths handled gracefully
- [ ] No manual intervention needed between voters (auto-reset)

---

### Feature 5.2: Admin Dashboard & Results
```
Type: UI Feature
Priority: P1 (High)
Dependencies: 5.1
```
**Description**: Build operator dashboard with system status, voter stats, and admin-authenticated results view.

**Deliverables**:
- `gui/admin_screen.py` — Complete dashboard
- `gui/results_screen.py` — Vote tally display
- System status indicators (ADB, pairing, database, voter count)
- Results export functionality

**Acceptance Criteria**:
- [ ] Dashboard shows real-time system status
- [ ] Voter count and vote count displayed
- [ ] Results screen shows per-candidate breakdown
- [ ] Results exportable to file
- [ ] Admin authentication required for results access

---

### Feature 5.3: Error Handling & UX Polish
```
Type: Polish
Priority: P1 (High)
Dependencies: 5.1
```
**Description**: Add comprehensive error handling, user-friendly messages, and UI polish.

**Deliverables**:
- Error handling for all known failure modes
- Operator-friendly error messages (no technical jargon)
- Loading indicators for biometric operations
- Status bar with system health indicators
- Consistent UI styling across all screens

**Acceptance Criteria**:
- [ ] Every error scenario produces a clear, actionable message
- [ ] No unhandled exceptions crash the application
- [ ] All long operations show progress/loading indicators
- [ ] UI is visually consistent across all screens

---

## Phase 6: Testing & Demo Preparation

### Feature 6.1: Unit & Integration Tests
```
Type: Testing
Priority: P1 (High)
Dependencies: 5.1
```
**Description**: Write comprehensive tests for all core modules.

**Deliverables**:
- Unit tests for: RegistrationService, AuthenticationService, VotingService
- Unit tests for: CryptoService, TokenManager, BlockchainService, AuditLogger
- Integration tests for end-to-end voter flow
- Test fixtures and mock data

**Acceptance Criteria**:
- [ ] ≥80% code coverage for core/ modules
- [ ] ≥80% code coverage for security/ modules
- [ ] ≥80% code coverage for blockchain/ modules
- [ ] All tests pass on clean database

---

### Feature 6.2: Security Validation
```
Type: Testing
Priority: P1 (High)
Dependencies: 5.1
```
**Description**: Execute security testing checklist from the security specification.

**Deliverables**:
- All 11 security test scenarios executed and documented
- Penetration test report
- Fix any discovered vulnerabilities

**Acceptance Criteria**:
- [ ] All security test scenarios pass
- [ ] No critical/high vulnerabilities remaining
- [ ] Security test results documented

---

### Feature 6.3: Demo Package
```
Type: Delivery
Priority: P0 (Blocker)
Dependencies: 6.1, 6.2
```
**Description**: Prepare complete demo package with test data, demo script, and presentation materials.

**Deliverables**:
- Demo voter data (pre-registered test voters)
- Step-by-step demo script
- `manage_candidates.py` pre-configured with demo candidates
- Quick-start guide for demo setup

**Acceptance Criteria**:
- [ ] Demo runs end-to-end without errors
- [ ] Registration → Authentication → Voting flow demonstrated
- [ ] Security features visibly demonstrated (rejection of invalid voter, duplicate prevention)
- [ ] Results displayed after demo votes
- [ ] Total setup time from cold start ≤ 10 minutes

---

## Roadmap Summary

| Phase | Features | Blockers | Status |
|---|---|---|---|
| **Phase 1**: Foundation | 1.1–1.6 | None | Not Started |
| **Phase 2**: Registration | 2.1–2.4 | Phase 1 core (1.1–1.4) | Not Started |
| **Phase 3**: Auth & Voting | 3.0–3.4 | Phase 2 biometrics (2.2, 2.3) | Not Started |
| **Phase 4**: Blockchain & Security | 4.1–4.5 | Phase 3 voting (3.4) | Not Started |
| **Phase 5**: Integration | 5.1–5.3 | All Phase 1–4 | Not Started |
| **Phase 6**: Testing & Demo | 6.1–6.3 | Phase 5 integration | Not Started |

**Total Features**: 23 (added Feature 3.0: Unique ID & Booth Token)
**Critical Path**: 1.1 → 1.2 → 2.2 → 3.0 → 3.2 → 3.3 → 3.4 → 4.1 → 5.1 → 6.3
