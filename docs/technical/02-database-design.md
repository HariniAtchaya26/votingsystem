# Biometric Voting System - Database Design Document

## 1. Database Technology

- **Engine**: SQLite3 (Python built-in, zero-configuration, serverless)
- **Rationale**: Offline-first system requires embedded database with no network dependency
- **File**: `voting_system.db` (single file, easily backed up)

---

## 2. Complete Schema

### 2.1 voters

| Column | Type | Constraints | Description |
|---|---|---|---|
| voter_id | TEXT | PRIMARY KEY | Government-issued voter ID |
| name | TEXT | NOT NULL | Full name of voter |
| age | INTEGER | NOT NULL, CHECK(≥18) | Voter age (must be 18+) |
| phone | TEXT | NOT NULL | Phone number |
| address | TEXT | NOT NULL | Residential address |
| face_encoding | BLOB | NOT NULL | AES-encrypted 128-dimension face vector (captured via laptop webcam) |
| fingerprint_data | BLOB | NOT NULL | AES-encrypted minutiae point data (captured via mobile sensor) |
| voter_code | TEXT | UNIQUE, NOT NULL | System-generated unique voter code |
| voting_status | TEXT | DEFAULT 'not_voted' | 'not_voted' or 'already_voted' |
| is_eligible | INTEGER | DEFAULT 1 | Boolean: eligible to vote |
| registered_at | TEXT | NOT NULL | ISO 8601 timestamp |
| registration_hash | TEXT | NOT NULL | SHA-256 integrity hash |

### 2.2 candidates

| Column | Type | Constraints | Description |
|---|---|---|---|
| candidate_id | INTEGER | PRIMARY KEY AUTOINCREMENT | Auto-generated ID |
| name | TEXT | NOT NULL | Candidate full name |
| party | TEXT | NOT NULL | Political party name |
| symbol_path | TEXT | NULLABLE | File path to party symbol image |
| is_nota | INTEGER | DEFAULT 0 | 1 = NOTA (None of the Above) option |

### 2.3 votes

| Column | Type | Constraints | Description |
|---|---|---|---|
| vote_id | TEXT | PRIMARY KEY | UUID for the vote record |
| voter_id | TEXT | FK → voters | Who cast this vote |
| candidate_id | INTEGER | FK → candidates | Who received this vote |
| vote_hash | TEXT | NOT NULL | SHA-256 hash of vote payload |
| booth_id | TEXT | NOT NULL | Booth where vote was cast |
| timestamp | TEXT | NOT NULL | ISO 8601 timestamp |
| block_index | INTEGER | NULLABLE | Blockchain block reference |

### 2.4 voting_sessions

| Column | Type | Constraints | Description |
|---|---|---|---|
| session_id | TEXT | PRIMARY KEY | UUID session identifier |
| voter_id | TEXT | FK → voters | Authenticated voter |
| token_hash | TEXT | NOT NULL | SHA-256 hash of session token |
| issued_at | TEXT | NOT NULL | Token creation time |
| expires_at | TEXT | NOT NULL | Token expiration time |
| is_used | INTEGER | DEFAULT 0 | 1 = token has been consumed |
| booth_id | TEXT | NOT NULL | Booth binding |

### 2.5 device_registry

| Column | Type | Constraints | Description |
|---|---|---|---|
| device_id | TEXT | PRIMARY KEY | SHA-256 of hardware identifiers |
| device_type | TEXT | CHECK('laptop','mobile') | Device category |
| hardware_hash | TEXT | NOT NULL | Raw hardware fingerprint |
| booth_id | TEXT | NOT NULL | Assigned booth |
| paired_device_id | TEXT | NULLABLE | Cryptographically paired partner |
| public_key | BLOB | NULLABLE | Device public key for pairing |
| is_authorized | INTEGER | DEFAULT 0 | Whitelist status |
| paired_at | TEXT | NULLABLE | Pairing timestamp |

### 2.6 audit_logs

| Column | Type | Constraints | Description |
|---|---|---|---|
| log_id | INTEGER | PRIMARY KEY AUTOINCREMENT | Sequential log ID |
| event_type | TEXT | NOT NULL | Event category (see 3.1) |
| voter_id | TEXT | FK → voters (nullable) | Associated voter if applicable |
| booth_id | TEXT | NOT NULL | Originating booth |
| device_id | TEXT | NULLABLE | Originating device |
| details | TEXT | NULLABLE | JSON-encoded event details |
| timestamp | TEXT | NOT NULL | ISO 8601 timestamp |
| log_hash | TEXT | NOT NULL | SHA-256 hash of this entry |
| prev_log_hash | TEXT | NULLABLE | Hash of previous entry (chain) |

### 2.7 blockchain_blocks

| Column | Type | Constraints | Description |
|---|---|---|---|
| block_index | INTEGER | PRIMARY KEY | Sequential block number |
| timestamp | TEXT | NOT NULL | Block creation time |
| vote_hash | TEXT | NOT NULL | Hash of vote(s) in this block |
| prev_block_hash | TEXT | NOT NULL | Hash of previous block |
| nonce | INTEGER | NOT NULL | Proof-of-work nonce |
| booth_id | TEXT | NOT NULL | Originating booth |
| is_synced | INTEGER | DEFAULT 0 | 1 = synced to central blockchain |

---

## 3. Audit Event Types

### 3.1 Event Type Enumeration

| Event Type | Description | Logged Data |
|---|---|---|
| `SYSTEM_START` | Application launched | booth_id, device_ids, booth_token, timestamp |
| `DEVICE_PAIRED` | Mobile paired with laptop via booth token | device_ids, booth_id, booth_token |
| `DEVICE_REJECTED` | Unauthorized device detected | device_id, rejection_reason |
| `UNIQUE_ID_VALIDATED` | Voter Unique ID matched on both devices | voter_id, unique_id |
| `UNIQUE_ID_MISMATCH` | Unique ID mismatch between laptop and mobile | unique_id_laptop, unique_id_mobile |
| `VOTER_REGISTERED` | New voter enrolled | voter_id, voter_code |
| `REGISTRATION_FAILED` | Registration error | voter_id, error_reason |
| `AUTH_FACE_SUCCESS` | Face verification passed (laptop webcam) | voter_id, similarity_score |
| `AUTH_FACE_FAILURE` | Face verification failed (laptop webcam) | voter_id, similarity_score |
| `AUTH_FP_SUCCESS` | Fingerprint verification passed (mobile) | voter_id, similarity_score |
| `AUTH_FP_FAILURE` | Fingerprint verification failed (mobile) | voter_id, similarity_score |
| `BIOMETRIC_MATCH_SUCCESS` | Both face + fingerprint matched | voter_id, face_score, fp_score |
| `SESSION_CREATED` | Voting session token issued | voter_id, session_id, expiry |
| `SESSION_EXPIRED` | Token timed out | session_id |
| `SESSION_USED` | Token consumed by vote | session_id, vote_id |
| `VOTE_CAST` | Vote successfully recorded | vote_id, booth_id, block_index |
| `VOTE_HASH_CONFIRMED` | Vote hash confirmed before smart contract | vote_id, vote_hash |
| `SMART_CONTRACT_STORED` | Vote stored as smart contract | vote_id, block_index |
| `VOTE_REJECTED` | Vote rejected (invalid token) | voter_id, rejection_reason |
| `DUPLICATE_VOTE_ATTEMPT` | Already-voted voter tried again | voter_id |
| `MULTI_FACE_DETECTED` | Multiple faces in laptop webcam | voter_id, face_count |
| `VOTING_SUSPENDED` | Session suspended due to violation | voter_id, reason |
| `BLOCKCHAIN_BLOCK_ADDED` | New block added to chain | block_index, vote_hash |
| `BLOCKCHAIN_SYNC_START` | Sync process initiated | booth_id |
| `BLOCKCHAIN_SYNC_COMPLETE` | Sync completed successfully | booth_id, blocks_synced |
| `BLOCKCHAIN_SYNC_ERROR` | Sync encountered inconsistency | booth_id, error_details |
| `SYSTEM_SHUTDOWN` | Application closed | booth_id, total_votes_cast |

---

## 4. Data Integrity Mechanisms

### 4.1 Chained Audit Logs
Each audit log entry contains a `log_hash` (SHA-256 of the entry's data) and `prev_log_hash` (the hash of the previous entry). This creates a tamper-evident chain — altering any historical log entry breaks the hash chain.

```python
# Pseudo-code for chained audit logging
new_hash = sha256(event_type + voter_id + booth_id + details + timestamp + prev_log_hash)
```

### 4.2 Registration Integrity
Each voter record includes a `registration_hash` computed from all registration fields. This detects any unauthorized modification of voter records post-registration.

### 4.3 Vote Integrity
Each vote is hashed with SHA-256 and stored both in the `votes` table and as a blockchain block, providing dual integrity verification.

---

## 5. Data Encryption Strategy

| Data | At Rest | In Transit |
|---|---|---|
| Face encoding (128-dim vector) | AES-256 encrypted BLOB | N/A (USB direct) |
| Fingerprint minutiae | AES-256 encrypted BLOB | N/A (USB direct) |
| Vote records | SHA-256 hashed | N/A (offline) |
| Session tokens | SHA-256 hashed (only hash stored) | N/A (in-memory only) |
| Audit logs | SHA-256 chained hashes | N/A (local) |
| Blockchain blocks | SHA-256 chained hashes | Encrypted during sync |

---

## 6. Backup & Recovery

### 6.1 Backup Strategy
- **Pre-election**: Full database backup before booth deployment
- **During voting**: WAL (Write-Ahead Logging) mode for crash recovery
- **Post-election**: Full database + blockchain ledger backup before sync

### 6.2 Recovery Procedure
1. SQLite WAL auto-recovery on restart
2. Blockchain chain validation to detect corruption
3. Audit log chain verification to detect tampering
4. If corruption detected: restore from pre-corruption backup + replay blockchain
