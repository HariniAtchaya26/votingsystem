# Biometric Voting System - Project Timeline & Milestones

## 1. Phase Overview

The project is structured into **6 development phases** aligned with the system's operational flow.

```
Phase 1 ──── Phase 2 ──── Phase 3 ──── Phase 4 ──── Phase 5 ──── Phase 6
Foundation    Registration  Auth &       Blockchain   Integration  Testing &
& Setup       Module        Voting       & Security   & Polish     Demo
```

---

## 2. Detailed Phase Breakdown

### Phase 1: Foundation & System Setup
**Objective**: Establish project structure, ADB communication, database, and base GUI shell.

| Milestone | Deliverables |
|---|---|
| M1.1 Project Scaffolding | Directory structure, virtual environment, dependency installation |
| M1.2 ADB Communication | ADB device detection, command execution, connection health monitoring |
| M1.3 Database Layer | SQLite schema creation, DAO classes, migration scripts |
| M1.4 GUI Shell | Main Tkinter window, screen navigation framework, operator dashboard |
| M1.5 Configuration | Settings module, constants, booth configuration system |
| M1.6 Crypto Foundation | AES encryption service, SHA-256 hashing utilities, key management |

**Exit Criteria**: Application launches, detects Android phone via ADB, displays dashboard, database initialized.

---

### Phase 2: Voter Registration Module
**Objective**: Complete voter enrollment with biometric capture and encrypted storage.

| Milestone | Deliverables |
|---|---|
| M2.1 Registration Form | Tkinter form for name, voter ID, age, phone, address |
| M2.2 Face Capture | Laptop webcam activation, live feed display, auto face detection |
| M2.3 Face Encoding | 128-dim encoding via face_recognition (webcam), encryption, database storage |
| M2.4 Fingerprint Capture | ADB mobile fingerprint sensor activation, scan capture |
| M2.5 Fingerprint Storage | Minutiae extraction, encryption, database storage |
| M2.6 Registration Finalization | Voter code generation, status initialization, audit log entry |

**Exit Criteria**: Operator can register a voter with all fields + face + fingerprint. Data encrypted in database. Voter code displayed.

---

### Phase 3: Authentication & Voting Module
**Objective**: Implement voter ID verification, dual biometric authentication, and vote casting.

| Milestone | Deliverables |
|---|---|
| M3.0 Unique ID & Booth Token | Unique ID entry on both devices, cross-device validation, booth token binding |
| M3.1 Voter ID Verification | ID input screen, existence check, status validation, eligibility check |
| M3.2 Face Verification | Live capture via laptop webcam, encoding comparison, 85% threshold, pass/fail flow |
| M3.3 Fingerprint Verification | Mobile sensor activation via ADB, minutiae comparison, 90% threshold, pass/fail flow |
| M3.3b Biometric Match Success | Both biometrics pass → success message on laptop → proceed to ballot |
| M3.4 Candidate Ballot Screen | Candidate display with party symbols, NOTA option, selection UI |
| M3.5 Vote Casting | Confirmation screen, SHA-256 hashing, hash confirmation, smart contract storage, status update |
| M3.6 Vote Confirmation | Vote ID, hash, timestamp display, system reset for next voter |

**Exit Criteria**: Unique ID validated on both devices. Voter can authenticate via face (webcam) + fingerprint (mobile). Both match → success. Can select candidate. Vote is hashed, confirmed, stored as smart contract. System resets for next voter.

---

### Phase 4: Blockchain & Advanced Security
**Objective**: Add blockchain ledger, session tokens, device pairing, and face monitoring.

| Milestone | Deliverables |
|---|---|
| M4.1 Local Blockchain | Block structure, genesis block, chain operations, integrity validation |
| M4.2 Vote-to-Blockchain | Each vote creates a blockchain block, chain validation on every addition |
| M4.3 Session Tokens | Token generation, single-use/time-bound/booth-specific, token lifecycle |
| M4.4 Device Pairing | Cryptographic pairing protocol, device whitelist, authorization checks |
| M4.5 Face Count Monitor | Real-time face counting, single-face enforcement, violation detection |
| M4.6 Tamper-Evident Audit | Chained hash audit logs, integrity validation utility |

**Exit Criteria**: Votes recorded on blockchain. Session tokens enforced. Devices cryptographically paired. Face monitoring active during voting. Audit chain validates.

---

### Phase 5: Integration & Polish
**Objective**: Integrate all modules, refine UI, build admin tools, and add sync capability.

| Milestone | Deliverables |
|---|---|
| M5.1 End-to-End Flow | Full registration → Unique ID → face (webcam) → fingerprint (mobile) → success → ballot → vote → hash confirm → smart contract pipeline |
| M5.2 Admin Dashboard | System status, device health, voter count, vote count display |
| M5.3 Results Screen | Admin-authenticated vote tally with candidate breakdown |
| M5.4 Blockchain Sync | Post-election synchronization utility, smart contract validation |
| M5.5 Error Handling | Graceful failures, operator-friendly error messages, recovery flows |
| M5.6 UI Polish | Consistent styling, responsive layout, status indicators, animations |

**Exit Criteria**: Complete end-to-end flow works seamlessly. Admin can view results. System handles all error scenarios gracefully.

---

### Phase 6: Testing, Validation & Demo
**Objective**: Comprehensive testing, security validation, and demonstration preparation.

| Milestone | Deliverables |
|---|---|
| M6.1 Unit Tests | Tests for all core services, biometric engine, crypto, blockchain |
| M6.2 Integration Tests | End-to-end flow tests, database transaction tests |
| M6.3 Security Tests | Penetration testing checklist, attack scenario validation |
| M6.4 Performance Tests | Vote processing ≤500ms, face recognition speed, system endurance |
| M6.5 Demo Preparation | Demo script, test voters, presentation materials |
| M6.6 Documentation | User manual, operator guide, troubleshooting reference |

**Exit Criteria**: All tests pass. Security checklist verified. Demo runs successfully end-to-end. Documentation complete.

---

## 3. Milestone Dependency Map

```
M1.1 ──→ M1.2 ──→ M2.4 (ADB needed for fingerprint)
  │         │
  │         └──→ M3.0 (Booth token needed for Unique ID)
  │
  ├──→ M1.3 ──→ M2.1 (DB needed for registration)
  │         │
  │         └──→ M3.1 (DB needed for voter lookup)
  │
  ├──→ M1.4 ──→ M2.1 (GUI framework needed for forms)
  │
  └──→ M1.6 ──→ M2.3 (Crypto needed for encryption)
                  │
                  └──→ M3.5 (Crypto needed for vote hashing)
                         │
                         └──→ M4.1 (Votes needed for blockchain)
                                │
                                └──→ M5.1 (All modules needed for integration)
                                       │
                                       └──→ M6.1 (Integration needed for testing)
```

---

## 4. Risk-Adjusted Timeline Notes

### High-Risk Items (may require more time)
- **Face recognition library (dlib) installation** on Windows — known compilation challenges
- **ADB fingerprint sensor access** — varies significantly by Android phone model
- **Laptop webcam compatibility** — quality and driver support varies by laptop model
- **Cross-device Unique ID synchronization** — requires reliable ADB communication
- **Blockchain implementation** — first-time implementation requires careful design
- **Real-time face counting via laptop webcam** — performance-sensitive, requires optimization

### Mitigation Strategies
- Pre-validate dlib installation early (Phase 1)
- Test with multiple Android phone models
- Use simplified proof-of-work for blockchain (speed over mining difficulty)
- Profile face counting performance and optimize threshold (check interval)

---

## 5. Phase Completion Tracking

| Phase | Status | Milestones Complete |
|---|---|---|
| Phase 1: Foundation & Setup | Not Started | 0/6 |
| Phase 2: Registration Module | Not Started | 0/6 |
| Phase 3: Auth & Voting | Not Started | 0/6 |
| Phase 4: Blockchain & Security | Not Started | 0/6 |
| Phase 5: Integration & Polish | Not Started | 0/6 |
| Phase 6: Testing & Demo | Not Started | 0/6 |
| **Overall** | **Not Started** | **0/36** |
