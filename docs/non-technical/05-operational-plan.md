# Biometric Voting System - Operational Plan

## 1. Operational Overview

This document defines how the Biometric Voting System is operated across three phases: **Pre-Election** (setup), **Election Day** (operations), and **Post-Election** (audit & teardown).

---

## 2. Pre-Election Phase

### 2.1 Booth Hardware Setup
| Step | Action | Responsible | Verification |
|---|---|---|---|
| 1 | Unpack and position laptop at booth | Booth Operator | Laptop powers on, display visible |
| 2 | Position Android phone on stand (for fingerprint) | Booth Operator | Phone fingerprint sensor accessible to voter |
| 3 | Connect USB cable (phone to laptop) | Booth Operator | Cable firmly seated both ends |
| 4 | Power on both devices | Booth Operator | Both devices show home screens |

### 2.2 Software Setup
| Step | Action | Responsible | Verification |
|---|---|---|---|
| 1 | Open terminal on laptop | System Admin | Command prompt accessible |
| 2 | Activate Python virtual environment | System Admin | `(venv)` prefix in terminal |
| 3 | Verify ADB connection | System Admin | `adb devices` shows device |
| 4 | Run booth setup script | System Admin | Device pairing confirmed |
| 5 | Launch voting application | System Admin | Dashboard displays "READY" |
| 6 | Verify candidate list | Booth Operator | All candidates shown correctly |

### 2.3 Voter Registration Period
During the registration period (days/weeks before election):

1. **Operator opens Registration screen**
2. **For each voter:**
   - Enters name, voter ID, age, phone, address
   - Initiates face capture (laptop webcam)
   - Initiates fingerprint capture (mobile sensor via ADB)
   - System displays voter code on success
   - Voter receives confirmation of registration
3. **After all registrations:**
   - Operator reviews voter count
   - Database backed up
   - Registration period closed (admin action)

### 2.4 Pre-Election Dry Run
| Test | Expected Result | Pass/Fail |
|---|---|---|
| Register test voter | Voter code generated, data encrypted | |
| Enter Unique ID on both devices | Cross-device Unique ID validated | |
| Authenticate test voter (face via webcam) | Match ≥85% confirmed | |
| Authenticate test voter (fingerprint via mobile) | Match ≥90% confirmed | |
| Biometric match success message | Both biometrics confirmed, success shown | |
| Cast test vote | Vote hash generated, smart contract stored, blockchain block created | |
| Attempt duplicate vote | "Already Voted" rejection | |
| View results | Test vote counted correctly | |
| Validate blockchain | Chain integrity confirmed | |
| Validate audit logs | Hash chain intact | |

---

## 3. Election Day Operations

### 3.1 Booth Opening Procedure
1. Power on laptop and phone
2. Connect USB cable
3. Launch application
4. Verify system status: **READY**
5. Verify device pairing: **PAIRED**
6. Operator signs in to dashboard
7. Booth declared **OPEN** for voting

### 3.2 Voter Voting Flow (Operator Guide)

```
Step 1: VOTER APPROACHES BOOTH
  → Operator welcomes voter
  → Operator opens Unique ID screen

Step 2: UNIQUE ID ENTRY (BOTH DEVICES)
  → Voter's Unique ID entered on LAPTOP by operator
  → Voter's Unique ID entered on MOBILE DEVICE (for fingerprint linkage)
  → System validates Unique ID matches on both devices (via booth token)
  → If mismatch → Re-enter, log event

Step 3: VOTER ID ENTRY
  → Voter provides Voter ID (verbal or card)
  → Operator enters Voter ID on laptop
  → System validates:
    ✓ ID exists
    ✓ Status = "Not Voted"
    ✓ Eligible = Yes
  → If invalid → Inform voter, log event, next voter

Step 4: FACE VERIFICATION (LAPTOP WEBCAM)
  → Operator instructs voter to face the laptop webcam
  → System activates laptop's built-in webcam
  → Live feed shown on laptop screen
  → System auto-captures when face detected
  → Encoding compared with stored data
  → Threshold: ≥ 85%
  → If FAIL → Voting terminated, inform voter

Step 5: FINGERPRINT VERIFICATION (MOBILE)
  → Operator instructs voter to place finger on mobile phone sensor
  → System activates fingerprint sensor via ADB
  → Unique ID already entered on mobile (links scan to voter)
  → Fingerprint scanned
  → Minutiae compared with stored data
  → Threshold: ≥ 90%
  → If FAIL → Voting terminated, inform voter

Step 6: BIOMETRIC MATCH SUCCESS
  → Face + Fingerprint both matched → SUCCESS MESSAGE displayed on laptop
  → "Biometric Verification Successful" message
  → Session token generated (single-use, time-bound)

Step 7: BALLOT & VOTE CASTING
  → Ballot screen displayed on laptop
  → Face monitoring begins via webcam (exactly 1 face enforced)
  → Voter selects candidate (or NOTA)
  → Confirmation screen: "You selected [Candidate]. Confirm?"
  → Voter clicks "Confirm & Cast Vote"

Step 8: HASH CONFIRMATION & SMART CONTRACT
  → System processes vote (≤ 0.5 seconds):
    - Token validated
    - Vote hashed (SHA-256)
    - Hash confirmation displayed on laptop
    - Vote stored as smart contract on local blockchain
    - Blockchain block created
    - Voter status → "Already Voted"
    - Audit log entry created
    - Token destroyed
  → "Vote Successfully Cast" message
  → Vote ID, hash, and timestamp displayed

Step 9: NEXT VOTER
  → Operator clicks "Next Voter" or system auto-resets
  → Unique ID cleared from both devices
  → Return to Step 1
```

### 3.3 Exception Handling During Voting

| Situation | Operator Action |
|---|---|
| Unique ID mismatch | Re-enter Unique ID on both laptop and mobile. Verify booth token. |
| Voter ID not found | Inform voter they are not registered. Direct to registration (if open). |
| Voter already voted | Inform voter. Show "Already Voted" status. Log duplicate attempt. |
| Face verification fails (webcam) | Allow up to 2 retries. Ensure good lighting for webcam. If persistent, escalate to supervisor. |
| Fingerprint verification fails (mobile) | Allow up to 2 retries. Clean sensor. If persistent, escalate to supervisor. |
| Multiple faces detected (webcam) | Screen locks automatically. Ask extra person(s) to step back. Resume. |
| Laptop webcam not working | Check webcam drivers. Try external USB webcam. Restart application. |
| Session token expires | Inform voter. Restart authentication process from Unique ID. |
| USB disconnection (fingerprint) | Pause voting. Reconnect cable. Verify booth token. Resume. |
| Application crashes | Restart application. In-progress vote NOT recorded. Voter retries from Unique ID. |
| Power outage | Wait for power/battery. Restart. Database safe (WAL mode). |

### 3.4 Booth Closing Procedure
1. Announce "Voting closed" at scheduled time
2. Complete any voter currently in process
3. No new voters admitted
4. Operator accesses Admin Dashboard
5. Review voting statistics:
   - Total registered voters
   - Total votes cast
   - Total rejected attempts
6. Lock system (admin action)

---

## 4. Post-Election Phase

### 4.1 Immediate Post-Election
| Step | Action | Responsible |
|---|---|---|
| 1 | Export voting statistics | Booth Operator |
| 2 | Run blockchain validation | System Admin |
| 3 | Run audit log validation | System Admin |
| 4 | Create database backup | System Admin |
| 5 | Seal booth (no further changes) | Supervisor |

### 4.2 Results Tabulation
1. Admin authenticates to Results screen
2. System displays:
   - Total registered voters
   - Total votes cast
   - Voter turnout percentage
   - Votes per candidate (count + percentage)
   - NOTA votes
3. Results exported to file (CSV/PDF)
4. Results signed by booth operator and supervisor

### 4.3 Blockchain Synchronization (When Network Available)
1. Connect booth laptop to secure network
2. Run `python sync_blockchain.py`
3. Local blockchain synced to central ledger
4. Smart contracts validate:
   - One-person-one-vote consistency
   - Vote immutability
   - Timestamp sequencing
5. Inconsistencies flagged for manual review
6. Sync completion logged in audit trail

### 4.4 Post-Election Audit
| Audit Check | Method | Auditor |
|---|---|---|
| Total votes = total "Already Voted" voters | Database query comparison | Election Auditor |
| Blockchain chain integrity | `python validate_chain.py` | System Admin |
| Audit log chain integrity | `python validate_audit.py` | System Admin |
| No unauthorized device access | Review device_registry + audit logs | Security Auditor |
| No multi-face violation unresolved | Review violation logs | Election Auditor |
| Vote count matches blockchain block count | Database vs blockchain comparison | System Admin |

### 4.5 Data Retention & Destruction
1. Archive database and blockchain ledger per retention policy
2. After retention period expires:
   - Securely delete biometric data (encrypted BLOB overwrite + deletion)
   - Archive audit logs to read-only media
   - Blockchain ledger archived to cold storage
3. Destruction verified and documented

---

## 5. Training Plan

### 5.1 Booth Operator Training
| Module | Duration | Content |
|---|---|---|
| System Overview | 15 min | Architecture, components, booth token, Unique ID concept |
| Booth Setup | 20 min | Hardware setup, webcam check, software launch, booth token pairing |
| Voter Registration | 20 min | Form entry, face capture (webcam), fingerprint capture (mobile) |
| Voting Day Operations | 30 min | Full voter flow: Unique ID → Face → FP → Success → Ballot → Vote → Hash |
| Exception Handling | 20 min | All error scenarios including webcam/Unique ID issues |
| Closing & Post-Election | 15 min | Closing procedure, results export, backup |
| **Total** | **2 hours** | |

### 5.2 System Administrator Training
| Module | Duration | Content |
|---|---|---|
| Installation & Configuration | 30 min | Python setup, ADB, dependencies, booth config |
| Database Management | 20 min | Schema, backups, validation utilities |
| Security Configuration | 20 min | Encryption keys, device pairing, permissions |
| Troubleshooting | 30 min | Common issues, recovery procedures |
| Post-Election Tools | 20 min | Blockchain validation, sync, audit verification |
| **Total** | **2 hours** | |
