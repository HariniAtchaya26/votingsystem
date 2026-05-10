# BIOMETRIC VOTING SYSTEM - PROJECT BLUEPRINT

## Master Document Index

This is the central reference for the complete Biometric Voting System project. All documentation is organized below.

---

## Project Identity

| Item | Detail |
|---|---|
| **Project** | Biometric Voting System |
| **Type** | Secure offline biometric-authenticated electronic voting |
| **Architecture** | Laptop (Python/Tkinter) + Android phone (ADB biometric sensor) |
| **Language** | Python 3.8+ |
| **Database** | SQLite3 |
| **Platform** | Windows 10/11 + Android 8.0+ |
| **Security** | 6-layer defense-in-depth (biometrics, encryption, blockchain, tokens, device pairing, audit) |

---

## Quick Architecture Summary

```
┌─────────────────────────────────────┐     USB/ADB     ┌──────────────────────┐
│           LAPTOP                    │ ◄═════════════► │   ANDROID PHONE      │
│                                     │                  │                      │
│  Tkinter GUI                        │                  │  Camera (face)       │
│  Registration / Auth / Voting Logic │                  │  Fingerprint sensor  │
│  Face Recognition (face_recognition)│                  │  ADB daemon          │
│  Fingerprint Matching               │                  └──────────────────────┘
│  AES-256 Encryption                 │
│  SHA-256 Hashing                    │
│  Session Token Manager              │
│  Local Blockchain                   │
│  SQLite Database                    │
│  Tamper-Evident Audit Logger        │
└─────────────────────────────────────┘
```

---

## Core Operational Flow

```
1. REGISTER    Operator enrolls voter → face capture → fingerprint capture → encrypted storage
2. VERIFY      Voter enters ID → system checks existence, eligibility, and voting status
3. AUTHENTICATE Face match (≥85%) → Fingerprint match (≥90%) → Session token issued
4. VOTE        Candidate selection → Confirmation → SHA-256 hash → Blockchain block → Status update
5. AUDIT       Every event logged in tamper-evident chain → Blockchain immutability
```

---

## Documentation Map

### Technical Documentation
| # | Document | Path | Content |
|---|---|---|---|
| 1 | **Architecture** | `docs/technical/01-architecture.md` | System architecture, component design, tech stack, module structure, data flows, configuration |
| 2 | **Database Design** | `docs/technical/02-database-design.md` | Full schema (7 tables), ERD, SQL definitions, audit event types, data integrity, encryption strategy |
| 3 | **Security Specification** | `docs/technical/03-security-specification.md` | 6 security layers, threat model, biometric thresholds, token protocol, blockchain design, face monitoring |
| 4 | **API & Module Interfaces** | `docs/technical/04-api-and-module-interfaces.md` | Python class interfaces for all services, biometric engine, device management, blockchain, audit, GUI |
| 5 | **Deployment Guide** | `docs/technical/05-deployment-guide.md` | Hardware/software requirements, installation steps, booth setup, operational procedures, troubleshooting |

### Non-Technical Documentation
| # | Document | Path | Content |
|---|---|---|---|
| 1 | **Project Scope** | `docs/non-technical/01-project-scope.md` | Problem statement, solution overview, scope (in/out), stakeholders, RACI matrix, success criteria, assumptions |
| 2 | **Timeline & Milestones** | `docs/non-technical/02-timeline-and-milestones.md` | 6 phases, 36 milestones, dependency map, risk-adjusted notes, completion tracking |
| 3 | **Risk Assessment** | `docs/non-technical/03-risk-assessment.md` | 21 risks (technical, security, operational, project), scored matrix, heat map, top-5 priority actions |
| 4 | **Compliance & Standards** | `docs/non-technical/04-compliance-and-standards.md` | Regulatory (GDPR, DPDP), data classification, retention policy, crypto standards, quality standards |
| 5 | **Operational Plan** | `docs/non-technical/05-operational-plan.md` | Pre-election/election-day/post-election procedures, operator guide, exception handling, training plan |

### Development Roadmap
| # | Document | Path | Content |
|---|---|---|---|
| 1 | **Development Roadmap** | `docs/roadmap/development-roadmap.md` | 22 features across 6 phases, Feature-Dev structured with acceptance criteria, critical path analysis |

---

## Technology Stack Summary

| Component | Technology |
|---|---|
| Language | Python 3.8+ |
| GUI | Tkinter + Pillow |
| Face Recognition | face_recognition (dlib), OpenCV |
| Computer Vision | OpenCV 4.x |
| Numerical | NumPy |
| Database | SQLite3 (built-in) |
| Encryption | cryptography (Fernet/AES), hashlib (SHA-256) |
| Token Generation | secrets (CSPRNG) |
| Device Communication | ADB (Android Debug Bridge) |
| Blockchain | Custom Python implementation |

---

## Project Directory Structure

```
voting-system/
├── PROJECT-BLUEPRINT.md            ◄── YOU ARE HERE
├── main.py                         # Application entry point
├── setup_database.py               # Database initialization
├── setup_booth.py                  # Booth device registration
├── manage_candidates.py            # Candidate management CLI
├── validate_chain.py               # Blockchain validation utility
├── validate_audit.py               # Audit log validation utility
├── sync_blockchain.py              # Post-election sync utility
├── requirements.txt                # Python dependencies
│
├── config/
│   ├── settings.py                 # Application configuration
│   ├── constants.py                # Thresholds, timeouts, limits
│   └── booth_config.json           # Per-booth configuration
│
├── gui/
│   ├── app.py                      # Main Tkinter application
│   ├── registration_screen.py      # Voter registration UI
│   ├── verification_screen.py      # Voter ID verification UI
│   ├── authentication_screen.py    # Biometric auth UI
│   ├── voting_screen.py            # Ballot and voting UI
│   ├── admin_screen.py             # Operator dashboard
│   └── results_screen.py           # Election results UI
│
├── core/
│   ├── registration.py             # Registration business logic
│   ├── authentication.py           # Biometric matching logic
│   ├── voting.py                   # Vote processing logic
│   └── session.py                  # Token session management
│
├── biometrics/
│   ├── face_capture.py             # Camera control & face detection
│   ├── face_encoder.py             # 128-dim encoding & comparison
│   ├── fingerprint_capture.py      # Sensor control & scanning
│   ├── fingerprint_matcher.py      # Minutiae extraction & matching
│   └── face_monitor.py             # Real-time face count enforcement
│
├── device/
│   ├── adb_manager.py              # ADB command wrapper
│   ├── device_pairing.py           # Cryptographic device binding
│   └── device_health.py            # Connection monitoring
│
├── security/
│   ├── encryption.py               # AES-256 encrypt/decrypt
│   ├── hashing.py                  # SHA-256 utilities
│   ├── token_manager.py            # Session token lifecycle
│   └── device_auth.py              # Device whitelist & auth
│
├── blockchain/
│   ├── block.py                    # Block data structure
│   ├── chain.py                    # Blockchain operations
│   ├── ledger.py                   # Encrypted local ledger
│   └── sync.py                     # Network synchronization
│
├── database/
│   ├── db_manager.py               # Connection management
│   ├── voter_dao.py                # Voter CRUD
│   ├── vote_dao.py                 # Vote storage
│   └── audit_dao.py                # Audit log storage
│
├── audit/
│   ├── logger.py                   # Tamper-evident logging
│   └── event_types.py              # Event type constants
│
├── tests/
│   ├── test_registration.py
│   ├── test_authentication.py
│   ├── test_voting.py
│   ├── test_crypto.py
│   ├── test_blockchain.py
│   ├── test_audit.py
│   ├── test_tokens.py
│   └── test_database.py
│
├── assets/
│   ├── candidate_symbols/          # Party symbol images
│   └── ui_assets/                  # Icons and UI images
│
├── data/
│   ├── voting_system.db            # SQLite database (runtime)
│   ├── master.key                  # Encryption key (protected)
│   └── blockchain_ledger.json      # Blockchain backup
│
├── logs/
│   └── system.log                  # Application logs
│
└── docs/
    ├── technical/
    │   ├── 01-architecture.md
    │   ├── 02-database-design.md
    │   ├── 03-security-specification.md
    │   ├── 04-api-and-module-interfaces.md
    │   └── 05-deployment-guide.md
    ├── non-technical/
    │   ├── 01-project-scope.md
    │   ├── 02-timeline-and-milestones.md
    │   ├── 03-risk-assessment.md
    │   ├── 04-compliance-and-standards.md
    │   └── 05-operational-plan.md
    └── roadmap/
        └── development-roadmap.md
```

---

## Security Summary (6 Layers)

| Layer | Protection | Key Mechanism |
|---|---|---|
| 1. Physical/Device | Unauthorized hardware | Cryptographic device pairing + whitelist |
| 2. Biometric Auth | Voter impersonation | Face (≥85%) + Fingerprint (≥90%), both mandatory |
| 3. Session Control | Unauthorized vote submission | Single-use, time-bound, booth-specific tokens |
| 4. Data Encryption | Data theft | AES-256 for biometrics, SHA-256 for votes |
| 5. Audit Integrity | Log tampering | Hash-chained audit entries |
| 6. Blockchain | Vote tampering | Immutable blockchain ledger |

---

## Development Phases Overview

| Phase | Focus | Features | Key Deliverables |
|---|---|---|---|
| **1** | Foundation | 6 | Project structure, ADB comm, database, crypto, GUI shell, audit system |
| **2** | Registration | 4 | Registration form, face capture, fingerprint capture, enrollment logic |
| **3** | Auth & Voting | 4 | ID verification, face auth, fingerprint auth, ballot & vote casting |
| **4** | Advanced Security | 5 | Blockchain, session tokens, device pairing, face monitoring, sync |
| **5** | Integration | 3 | End-to-end flow, admin dashboard, error handling & UX polish |
| **6** | Testing & Demo | 3 | Unit/integration tests, security validation, demo package |

**Total: 25 features | Critical Path: 1.1 → 1.2 → 2.2 → 3.2 → 3.4 → 4.1 → 5.1 → 6.3**

---

## Next Steps

To begin development, execute Phase 1 features in order:
1. **Feature 1.1**: Project scaffolding (directory structure, dependencies, config)
2. **Feature 1.2**: ADB communication layer
3. **Feature 1.3**: Database layer (can parallel with 1.2)
4. **Feature 1.4**: Cryptography foundation (can parallel with 1.2, 1.3)
5. **Feature 1.5**: GUI application shell (can parallel with 1.2, 1.3, 1.4)
6. **Feature 1.6**: Audit logging system (depends on 1.3 + 1.4)

Use the Feature-Dev skill to begin implementing each feature with full codebase awareness and architecture focus.
