# Biometric Voting System - Security Specification

## 1. Security Architecture Overview

The system implements **six layers of defense-in-depth** security, designed for an air-gapped offline voting environment.

---

## 2. Layer 1: Physical & Device Security

### 2.1 Booth-Level Device Identification
- Each laptop and Android phone receives a **unique cryptographic Device ID**
- Device ID = SHA-256(hardware_identifiers + OS_parameters)
- Device IDs registered during booth setup phase
- Both devices share a **unique booth token** generated during setup
- **Unauthorized devices are rejected automatically** with audit log entry

### 2.2 Cryptographic Device Pairing (Booth Token)
```
Pairing Protocol:
  1. Laptop generates a unique booth token (256-bit random)
  2. Booth token transferred to mobile via USB (ADB push)
  3. Mobile signs token using its private key (RSA-2048 or Ed25519)
  4. Signed token returned to laptop via USB
  5. Laptop verifies signature using mobile's registered public key
  6. Pairing confirmed → devices bound by shared booth token
  7. Booth token stored on both devices for session validation
```

- Only paired devices with matching booth token can operate
- **Unpaired device → System Locked** (requires operator intervention)

### 2.3 Per-Voter Unique ID Linkage
- For each voter, a **Unique ID** is entered on **both** the laptop and the mobile device
- This ensures the fingerprint captured on mobile is linked to the correct voter session on laptop
- System validates: Unique ID on laptop == Unique ID on mobile (matched via booth token)
- Mismatch → Voting rejected + Audit log entry

### 2.4 Device Binding & Authorization
- Laptop maintains a **whitelist** of authorized device IDs
- Every fingerprint request includes: Device ID, Booth Token, Voter Unique ID
- Any mismatch triggers: Immediate rejection + Audit log entry + Operator alert

---

## 3. Layer 2: Biometric Authentication

### 3.1 Face Verification
| Parameter | Value |
|---|---|
| Capture device | **Laptop built-in webcam** |
| Encoding dimensions | 128 |
| Matching algorithm | Euclidean distance on face_recognition encodings |
| Similarity threshold | ≥ 85% |
| Failure action | Voting terminated, event logged |
| Anti-spoofing | Real-time face count enforcement (exactly 1 face via webcam) |

### 3.2 Fingerprint Verification
| Parameter | Value |
|---|---|
| Capture device | **Android mobile fingerprint sensor (via ADB)** |
| Feature type | Minutiae points |
| Matching algorithm | Minutiae-based comparison |
| Similarity threshold | ≥ 90% |
| Failure action | Voting terminated, event logged |
| Voter linkage | Unique ID entered on mobile links scan to voter session |

### 3.3 Dual Biometric Enforcement
- **Both** face AND fingerprint must pass — no fallback to single factor
- Sequential verification: Face (laptop webcam) first, then fingerprint (mobile sensor)
- Both must match before ballot is shown → success message displayed on laptop
- Failure at any step terminates the voting attempt entirely

---

## 4. Layer 3: Session Security (Token-Based)

### 4.1 Token Properties
| Property | Detail |
|---|---|
| Generation | `secrets.token_hex(32)` — 256-bit cryptographically random |
| Storage | Only SHA-256 hash stored in database; raw token in memory only |
| Scope | Bound to specific voter_id + booth_id |
| Lifetime | Time-bound (default 5 minutes) |
| Usage | **Single-use** — destroyed immediately after vote cast |
| Reuse prevention | `is_used` flag checked before vote submission |

### 4.2 Token Lifecycle
```
1. Unique ID validated on both devices
2. Face verification (laptop webcam) succeeds
3. Fingerprint verification (mobile sensor) succeeds
4. Both biometrics match → success message on laptop
5. Session token generated (random 256-bit)
6. Token hash stored in voting_sessions table
7. Raw token passed to voting screen (in-memory)
8. Ballot shown → voter selects candidate
9. Before vote submission: token validated (exists, not expired, not used)
10. Vote cast → hashing confirmed → stored as smart contract
11. Token marked as used (is_used = 1)
12. Token reference cleared from memory
```

### 4.3 Token Rejection Scenarios
- Token not found in database → **Vote rejected**
- Token already used → **Vote rejected**
- Token expired (past expires_at) → **Vote rejected**
- Token booth_id mismatch → **Vote rejected + security alert**

---

## 5. Layer 4: Data Encryption

### 5.1 Biometric Data Encryption
```python
# Encryption approach for biometric data at rest
from cryptography.fernet import Fernet

# Key derived from booth-specific master key
key = Fernet.generate_key()  # Stored securely, not in database
cipher = Fernet(key)

# Encrypt before storage
encrypted_face = cipher.encrypt(face_encoding_bytes)
encrypted_fingerprint = cipher.encrypt(fingerprint_data_bytes)

# Decrypt for verification
face_encoding = cipher.decrypt(encrypted_face)
```

### 5.2 Vote Hashing
```python
import hashlib, json

vote_payload = json.dumps({
    "vote_id": vote_id,
    "voter_id": voter_id,
    "candidate_id": candidate_id,
    "booth_id": booth_id,
    "timestamp": timestamp
}, sort_keys=True)

vote_hash = hashlib.sha256(vote_payload.encode()).hexdigest()
```

### 5.3 Key Management
- Master encryption key generated per booth during setup
- Key stored in a separate protected file (not in the database)
- Key file permissions restricted to application user only
- Key rotation possible between election cycles

---

## 6. Layer 5: Audit Trail Integrity

### 6.1 Tamper-Evident Chained Logs
Each audit log entry forms a hash chain:

```
Log Entry N:
  log_hash = SHA-256(event_type + voter_id + booth_id + details + timestamp + prev_log_hash)
  prev_log_hash = log_hash of Entry N-1

Log Entry N+1:
  prev_log_hash = log_hash of Entry N
```

- Breaking any entry in the chain invalidates all subsequent hashes
- Chain validation can detect tampering at any point

### 6.2 Audit Categories
1. **Registration logs**: All voter enrollment events
2. **Authentication logs**: All biometric verification attempts (pass/fail with scores)
3. **Voting logs**: All vote casting events
4. **System event logs**: Startup, shutdown, device pairing, errors
5. **Violation logs**: Multi-face detection, duplicate vote attempts, device mismatches

---

## 7. Layer 6: Blockchain Immutability

### 7.1 Private Permissioned Blockchain
- Each vote creates a new block in a local blockchain
- Block structure:
  ```
  Block {
      index: sequential integer
      timestamp: ISO 8601
      vote_hash: SHA-256 of vote data
      prev_block_hash: SHA-256 of previous block
      nonce: proof-of-work value
      booth_id: originating booth
  }
  ```

### 7.2 Smart Contract Rules (Enforced in Code)
- **One-person-one-vote**: Reject block if voter_id already has a vote in the chain
- **Vote immutability**: No block modification after creation
- **Automatic validation**: Chain integrity verified on every block addition

### 7.3 Offline-to-Blockchain Synchronization
```
During Voting (Offline):
  Votes → Encrypted Local Ledger → Local Blockchain

Post-Voting (When Connected):
  Local Blockchain → Central Blockchain Network
  Smart Contracts validate each entry
  Inconsistencies flagged for manual review
```

---

## 8. Real-Time Face Count Security

### 8.1 One-Person-Only Detection
- Continuous **laptop webcam** monitoring during voting session
- Face detection algorithm runs at regular intervals (~200ms)
- Enforces: **Exactly one face in webcam frame** + proper alignment

### 8.2 Violation Response
| Condition | Response |
|---|---|
| 0 faces detected | Warning: "Please face the camera" |
| 1 face detected | Normal operation |
| 2+ faces detected | **Voting Suspended** → Screen locked → Warning displayed → Event logged |
| Repeated violations | Operator intervention triggered |

---

## 9. One-Person-One-Vote Enforcement

### 9.1 Multi-Point Prevention
```
Check 0: Unique ID cross-device validation
  → Unique ID must be entered on BOTH laptop and mobile
  → Both must match (validated via booth token binding)

Check 1: Voter ID validation
  → voter_id must exist in database
  → voting_status must be 'not_voted'
  → is_eligible must be 1

Check 2: Dual biometric verification
  → Face via laptop webcam (≥ 85%) — prevents impersonation
  → Fingerprint via mobile sensor (≥ 90%) — physical confirmation
  → Both must pass before ballot is shown

Check 3: Pre-vote status recheck
  → Re-verify status immediately before vote submission
  → Race condition protection via database transaction lock

Check 4: Immediate post-vote update
  → voting_status set to 'already_voted' atomically with vote insertion
  → Single SQLite transaction ensures consistency

Check 5: Smart contract / Blockchain verification
  → Vote hashed and confirmed before blockchain storage
  → Before adding block, verify no existing block for this voter_id
```

---

## 10. Security Testing Checklist

- [ ] Attempt voting with unregistered voter ID → should be rejected
- [ ] Attempt voting with already-voted status → should be blocked
- [ ] Enter mismatched Unique ID on laptop vs mobile → should be rejected
- [ ] Attempt face verification (laptop webcam) with wrong person → should fail (< 85%)
- [ ] Attempt fingerprint verification (mobile) with wrong person → should fail (< 90%)
- [ ] Connect unauthorized USB device (wrong booth token) → should be rejected
- [ ] Attempt to reuse session token → should be rejected
- [ ] Attempt to use expired session token → should be rejected
- [ ] Place multiple faces in laptop webcam frame → should suspend voting
- [ ] Modify audit log entry → chain validation should detect tampering
- [ ] Modify blockchain block → chain validation should detect corruption
- [ ] Attempt to vote without both biometric auths passing → should lack valid token
- [ ] Attempt to view ballot before fingerprint confirmation → should be blocked
