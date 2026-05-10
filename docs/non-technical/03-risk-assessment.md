# Biometric Voting System - Risk Assessment

## 1. Risk Matrix

Risks are rated on **Likelihood** (1-5) and **Impact** (1-5). Risk Score = Likelihood x Impact.

| Score Range | Risk Level | Action Required |
|---|---|---|
| 1-4 | Low | Monitor |
| 5-9 | Medium | Mitigation plan required |
| 10-15 | High | Active mitigation, contingency plan |
| 16-25 | Critical | Immediate action, escalation |

---

## 2. Technical Risks

| ID | Risk | L | I | Score | Mitigation | Contingency |
|---|---|---|---|---|---|---|
| T1 | dlib/face_recognition compilation fails on Windows | 4 | 5 | **20** | Pre-validate in Phase 1. Use pre-built wheels. Keep VS Build Tools installer ready. | Use alternative face detection (OpenCV Haar/DNN) with reduced accuracy |
| T2 | ADB fingerprint access varies by phone model | 4 | 4 | **16** | Test with multiple phone models early. Document supported models. | Simulate fingerprint via alternative biometric or PIN fallback for demo |
| T2b | Laptop webcam quality varies by model | 3 | 4 | **12** | Require minimum 720p webcam. Test with target laptop model. | Support external USB webcam as fallback. |
| T2c | Unique ID cross-device sync failure | 2 | 4 | **8** | Validate booth token binding. Test with multiple USB connections. | Allow manual re-entry. Operator verification. |
| T3 | Real-time face counting via laptop webcam causes lag | 3 | 3 | **9** | Profile early. Reduce check frequency. Use lower-res webcam frames. | Increase check interval to 500ms. Use simpler face detection (Haar cascade) |
| T4 | SQLite database corruption during power failure | 2 | 5 | **10** | Enable WAL mode. Regular backups. | Restore from backup + blockchain ledger cross-reference |
| T5 | USB cable disconnection during voting | 3 | 3 | **9** | Use high-quality cable. Secure connection physically. | Auto-detect disconnect, pause session, allow reconnection and resume |
| T6 | Face recognition false positives (wrong match) | 2 | 5 | **10** | Set conservative threshold (85%). Test with diverse faces. | Raise threshold. Add manual operator override requirement. |
| T7 | Face recognition false negatives (correct person rejected) | 3 | 3 | **9** | Allow up to 3 retry attempts. Ensure good lighting. | Operator-assisted manual verification with audit log |
| T8 | Blockchain implementation complexity | 3 | 3 | **9** | Use simplified proof-of-work. Reference well-documented implementations. | Implement basic hash-chain without full blockchain if time-constrained |
| T9 | Laptop webcam quality insufficient for face encoding | 3 | 4 | **12** | Require minimum 720p laptop webcam. Test in voting booth lighting conditions. | Support external USB webcam. Add lighting recommendations to setup guide. Allow image retake. |
| T10 | Python dependency conflicts | 2 | 3 | **6** | Use virtual environment. Pin dependency versions in requirements.txt. | Provide pre-built virtual environment package |

---

## 3. Security Risks

| ID | Risk | L | I | Score | Mitigation | Contingency |
|---|---|---|---|---|---|---|
| S1 | Spoofing with photograph (face) | 2 | 5 | **10** | Real-time face detection requires live movement. Face count monitor detects static images. | Add liveness detection (blink detection). |
| S2 | Spoofing with printed fingerprint | 2 | 5 | **10** | Capacitive sensors require real skin contact. | Upgrade to ultrasonic sensor that detects subsurface patterns. |
| S3 | Physical access to SQLite database file | 3 | 4 | **12** | All biometric data encrypted with AES-256. Database file permissions restricted. | Add full-disk encryption requirement for booth laptops. |
| S4 | Operator collusion/misuse | 2 | 5 | **10** | All operator actions logged. Dual-operator requirement for admin functions. | Post-election audit cross-references logs with expected voter flow. |
| S5 | Encryption key compromise | 1 | 5 | **5** | Key stored in protected file with restricted permissions. Separate from database. | Key rotation protocol. Re-encrypt database with new key. |
| S6 | Audit log manipulation | 1 | 5 | **5** | Chained hash logs — modifying any entry breaks the chain. | Blockchain stores parallel audit records for cross-verification. |
| S7 | Fingerprint data interception during ADB transfer | 2 | 4 | **8** | USB is a physical connection (not wireless). ADB data stays on local cable. | Add ADB stream encryption layer. |
| S8 | Unique ID spoofing across devices | 2 | 4 | **8** | Booth token cryptographically validates device binding. Unique ID cross-checked. | Add operator visual confirmation of Unique ID on both devices. |

---

## 4. Operational Risks

| ID | Risk | L | I | Score | Mitigation | Contingency |
|---|---|---|---|---|---|---|
| O1 | Power outage at voting booth | 3 | 4 | **12** | Use laptop battery (minimum 4-hour battery life). Phone on battery. | UPS backup. SQLite WAL ensures data integrity on abrupt shutdown. |
| O2 | Booth operator makes errors | 3 | 3 | **9** | Comprehensive training. Clear UI error messages. Step-by-step workflow. | On-call support. Detailed troubleshooting guide. |
| O3 | High voter volume overwhelms system | 2 | 3 | **6** | Optimize vote processing (≤500ms). Fast biometric matching. | Additional booths for high-traffic areas. |
| O4 | Android phone hardware failure | 2 | 5 | **10** | Keep backup phone pre-configured per booth. | Swap phone, re-pair with laptop, continue operations. |
| O5 | Laptop hardware failure | 1 | 5 | **5** | Keep backup laptop with pre-installed software. | Deploy backup, restore from database backup. |
| O6 | Election day software bug discovered | 2 | 5 | **10** | Thorough testing in Phase 6. Full demo dry-run before election day. | Hotfix procedure documented. Rollback to last stable version. |

---

## 5. Project Risks

| ID | Risk | L | I | Score | Mitigation | Contingency |
|---|---|---|---|---|---|---|
| P1 | Scope creep (additional features requested) | 3 | 3 | **9** | Clear scope document. Change request process. | Prioritize core features. Defer non-essential features to future release. |
| P2 | Dependency on specific Android phone model | 3 | 3 | **9** | Test with 3+ phone models. Document compatibility list. | Provide recommended phone model. |
| P3 | Insufficient testing before demo | 3 | 4 | **12** | Dedicated testing phase. Automated tests where possible. | Extended testing period. Reduce feature scope if needed. |
| P4 | Team unfamiliarity with face_recognition library | 3 | 3 | **9** | Prototyping in Phase 1. Study documentation and examples. | Use simpler OpenCV face detection if full library proves too complex. |

---

## 6. Risk Heat Map

```
Impact  5 │ S5,O5 │ T1    │         │ S1,S2,│         │
        4 │       │ T5,T7 │ S3,O1,  │ T2    │         │
          │       │ T3,T8 │ S4,T9   │       │         │
        3 │       │ T10   │ O2,P1,  │       │         │
          │       │       │ P2,P4   │       │         │
        2 │       │       │ O3      │       │         │
        1 │       │       │         │       │         │
          └───────┴───────┴─────────┴───────┴─────────┘
             1       2        3        4        5
                        Likelihood
```

---

## 7. Top 5 Risks Summary (Sorted by Score)

| Rank | ID | Risk | Score | Priority Action |
|---|---|---|---|---|
| 1 | T1 | dlib compilation failure on Windows | 20 | Validate in first task of Phase 1 |
| 2 | T2 | ADB fingerprint access varies by phone | 16 | Test with target phone model immediately |
| 3 | T9 | Camera quality insufficient | 12 | Define minimum camera spec, test in booth lighting |
| 4 | S3 | Physical access to database file | 12 | Implement file permissions + full-disk encryption recommendation |
| 5 | O1 | Power outage during voting | 12 | Require minimum battery life, document WAL recovery |
