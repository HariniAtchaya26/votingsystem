# Biometric Voting System - Project Scope & Overview

## 1. Project Summary

| Item | Detail |
|---|---|
| **Project Name** | Biometric Voting System |
| **Project Type** | Secure offline electronic voting platform |
| **Category** | Desktop application with mobile biometric peripheral |
| **Primary Goal** | Demonstrate a tamper-proof, biometric-authenticated voting system |
| **Deployment Model** | Per-booth offline installation (laptop + Android phone) |

---

## 2. Problem Statement

Traditional paper-based voting and basic electronic voting systems face critical challenges:
- **Identity fraud**: Voter impersonation is difficult to detect
- **Double voting**: Manual checks are error-prone
- **Audit gaps**: Paper trails can be lost, damaged, or tampered with
- **Processing speed**: Manual verification creates long queues
- **Data integrity**: Vote tallies are vulnerable to human error and manipulation

---

## 3. Proposed Solution

An **offline biometric voting system** that uses a laptop (with built-in webcam for face recognition) as the central processing unit and an Android smartphone as a fingerprint input device. The system enforces voter identity through **dual biometric authentication** — face via laptop webcam and fingerprint via mobile sensor — and ensures vote integrity through **encryption, hashing confirmation, and blockchain/smart contract technology**. Both devices are linked by a **shared booth token**, and a per-voter **Unique ID** is entered on both devices to bind each voting session.

### 3.1 Key Differentiators
- **Fully offline**: No internet required during voting — eliminates network-based attacks
- **Dual biometrics on split devices**: Face recognition via laptop webcam + fingerprint via mobile sensor
- **Dual-device voter linkage**: Unique ID entered on both laptop and mobile ensures session integrity
- **Booth token binding**: Shared cryptographic token pairs laptop and mobile per booth
- **Blockchain/smart contract audit**: Immutable record of every vote with hash confirmation
- **Simple hardware**: Uses commodity laptop (with webcam) + any Android phone with fingerprint sensor
- **USB-based**: No Wi-Fi/Bluetooth — communication via secure USB/ADB for fingerprint only

---

## 4. Project Scope

### 4.1 In Scope

| Feature | Description |
|---|---|
| Voter Registration | Name, ID, age, phone, address + face (webcam) + fingerprint (mobile) enrollment |
| Unique ID & Booth Token | Per-voter Unique ID on both devices + shared booth token for device binding |
| Face Verification | 128-dimension encoding via laptop webcam, ≥85% match threshold |
| Fingerprint Verification | Minutiae extraction via mobile sensor, ≥90% match threshold |
| Biometric Match Confirmation | Both face + fingerprint must pass → success message before ballot |
| Vote Casting | Candidate selection, confirmation, hash confirmation, smart contract storage |
| One-Person-One-Vote | Multi-layered duplication prevention |
| Session Tokens | Single-use, time-bound voting authorization (issued after both biometrics pass) |
| Device Pairing | Cryptographic laptop-mobile binding via shared booth token |
| Face Count Monitoring | Real-time single-face enforcement via laptop webcam during voting |
| Blockchain/Smart Contract Ledger | Local blockchain for immutable vote storage with smart contract rules |
| Audit Logging | Tamper-evident chained logs for all system events |
| Encryption | AES-256 for biometric data, SHA-256 for vote hashing |
| Results Display | Admin-authenticated vote tally view |
| Offline-to-Blockchain Sync | Post-election synchronization when connectivity available |

### 4.2 Out of Scope (for initial release)

| Item | Reason |
|---|---|
| Online/cloud voting | Project is specifically offline-first |
| Multi-booth real-time networking | Booths operate independently offline |
| Custom Android application | ADB-based control is used (no app installation) |
| Voter self-service kiosk | Operator-assisted model |
| SMS/email notifications | No network during voting |
| Accessibility features (screen reader, etc.) | Can be added in future iterations |
| Multi-language support | English only for initial release |
| Voter roll import from government database | Manual registration for demo |

---

## 5. Stakeholder Overview

### 5.1 Stakeholder Map

| Stakeholder | Role | Interest |
|---|---|---|
| **Election Commission** | Governing authority | System integrity, compliance, auditability |
| **Booth Operators** | System operators at each booth | Ease of use, reliability, clear error messages |
| **Voters** | End users who cast votes | Quick, private, trustworthy process |
| **Candidates/Parties** | Election participants | Fair, tamper-proof counting |
| **System Administrators** | IT staff for setup & maintenance | Simple deployment, troubleshooting tools |
| **Auditors** | Post-election verification | Complete audit trails, blockchain validation |
| **Project Team** | Developers and testers | Clear requirements, modular architecture |

### 5.2 RACI Matrix

| Activity | Election Commission | Booth Operator | System Admin | Project Team |
|---|---|---|---|---|
| Requirements definition | **A** | C | C | **R** |
| System development | I | - | C | **R** |
| Booth hardware setup | A | **R** | **R** | C |
| Software deployment | A | I | **R** | C |
| Voter registration | A | **R** | I | - |
| Voting day operations | **A** | **R** | C | I |
| Post-election audit | **R** | I | C | C |
| Results certification | **R** | I | I | I |

*R = Responsible, A = Accountable, C = Consulted, I = Informed*

---

## 6. Success Criteria

### 6.1 Functional Success
- [ ] Voter can register with biometric data in under 3 minutes
- [ ] Dual biometric authentication completes in under 30 seconds
- [ ] Vote casting (from selection to confirmation) completes in under 5 seconds
- [ ] Vote processing latency ≤ 500 milliseconds
- [ ] Zero false positives in duplicate vote prevention
- [ ] System operates continuously for 12+ hours without restart

### 6.2 Security Success
- [ ] No unauthorized voter can cast a vote
- [ ] No voter can cast more than one vote
- [ ] All biometric data encrypted at rest
- [ ] All votes cryptographically hashed and blockchain-recorded
- [ ] Complete audit trail for every system event
- [ ] Device pairing prevents unauthorized hardware

### 6.3 Usability Success
- [ ] Booth operator can learn the system in under 30 minutes of training
- [ ] Voter interaction requires no technical knowledge
- [ ] Clear error messages guide operators through all failure scenarios
- [ ] System status always visible to operator

---

## 7. Assumptions & Constraints

### 7.1 Assumptions
- Laptop with built-in webcam and Android phone will be provided per booth
- Laptop webcam is sufficient quality for face recognition (720p+ recommended)
- Booth will have stable power supply
- USB cable supports data transfer
- Voters have government-issued ID with photo
- Operators are trained before election day
- Phone has a working fingerprint sensor (camera not required on mobile)
- Voters can enter their Unique ID on both devices

### 7.2 Constraints
- **Offline-only**: No internet during voting operations
- **Single booth**: Each installation serves one booth independently
- **Python-based**: Technology stack locked to Python ecosystem
- **Windows**: Laptop must run Windows 10/11
- **Android**: Mobile device must be Android with USB debugging capability
- **Demo context**: System designed for demonstration/proof-of-concept
