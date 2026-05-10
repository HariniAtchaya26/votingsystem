# Biometric Voting System - Deployment & Operations Guide

## 1. Hardware Requirements

### 1.1 Laptop Requirements
| Component | Minimum | Recommended |
|---|---|---|
| OS | Windows 10 (64-bit) | Windows 11 (64-bit) |
| CPU | Intel i5 / AMD Ryzen 5 | Intel i7 / AMD Ryzen 7 |
| RAM | 8 GB | 16 GB |
| Storage | 10 GB free | 50 GB free (SSD) |
| USB | USB 2.0 port | USB 3.0 port |
| **Webcam** | **Built-in webcam (for face recognition)** | **HD webcam (720p+)** |
| Display | 1366x768 | 1920x1080 |

### 1.2 Android Phone Requirements
| Component | Minimum | Recommended |
|---|---|---|
| OS | Android 8.0 (Oreo) | Android 11+ |
| Fingerprint | Capacitive sensor | Optical/Ultrasonic |
| USB | Micro-USB / USB-C | USB-C |
| Developer Options | Must be enabled | Must be enabled |
| USB Debugging | Must be enabled | Must be enabled |

**Note**: The mobile phone camera is **not used** in this system. Face recognition uses the laptop's built-in webcam. The mobile device is used solely for fingerprint scanning.

### 1.3 Accessories
- USB data cable (supports data transfer, not charge-only)
- Mobile phone stand (optional but recommended for demo stability)

---

## 2. Software Installation

### 2.1 Python Environment Setup

```bash
# Install Python 3.8+ from python.org (ensure "Add to PATH" is checked)

# Verify installation
python --version  # Should show 3.8+
pip --version

# Create virtual environment (recommended)
python -m venv venv
# On Windows:
venv\Scripts\activate
# On Linux/Mac:
source venv/bin/activate
```

### 2.2 Python Dependencies

```bash
# Core dependencies
pip install opencv-python       # Computer vision & camera
pip install face-recognition    # Face encoding & matching (requires dlib)
pip install numpy               # Numerical operations
pip install Pillow              # Image processing for GUI
pip install cryptography        # AES encryption (Fernet)

# Note: tkinter, sqlite3, hashlib are Python built-ins (no pip install needed)

# Development dependencies (optional)
pip install pytest              # Testing
pip install black               # Code formatting
pip install flake8              # Linting
```

### 2.3 dlib Installation (Required by face_recognition)

```bash
# On Windows, dlib may require CMake and Visual Studio Build Tools
# Option 1: Install pre-built wheel
pip install dlib

# Option 2: If compilation fails, install build tools first
# Download Visual Studio Build Tools from Microsoft
# Install "Desktop development with C++" workload
# Then: pip install dlib
```

### 2.4 ADB Installation

```bash
# Download Android SDK Platform Tools from:
# https://developer.android.com/studio/releases/platform-tools

# Extract to a known location, e.g., C:\platform-tools\

# Add to system PATH:
# System Properties → Environment Variables → PATH → Add C:\platform-tools\

# Verify installation
adb version
```

---

## 3. Android Phone Preparation

### 3.1 Enable Developer Options
1. Open **Settings** → **About Phone**
2. Tap **Build Number** 7 times
3. "Developer mode enabled" message appears

### 3.2 Enable USB Debugging
1. Open **Settings** → **Developer Options**
2. Toggle **USB Debugging** ON
3. Confirm the security prompt

### 3.3 Connect & Authorize
1. Connect phone to laptop via USB cable
2. On phone: "Allow USB debugging?" → **Always allow from this computer** → OK
3. Verify on laptop:
```bash
adb devices
# Should show: <device_serial>    device
```

---

## 4. Application Setup

### 4.1 Initial Database Setup
```bash
# From project root directory
python setup_database.py
# Creates voting_system.db with all tables
# Inserts default candidates (if configured)
# Creates genesis block in blockchain
```

### 4.2 Booth Configuration
```bash
# Register this booth's devices
python setup_booth.py --booth-id BOOTH_001

# This will:
# 1. Generate laptop device ID
# 2. Detect connected Android phone
# 3. Perform cryptographic device pairing
# 4. Register both devices in device_registry
# 5. Create booth configuration file
```

### 4.3 Candidate Setup
```bash
# Add candidates for the election
python manage_candidates.py --add "Candidate Name" --party "Party Name" --symbol "path/to/symbol.png"

# Add NOTA option
python manage_candidates.py --add-nota

# List candidates
python manage_candidates.py --list
```

### 4.4 Launch Application
```bash
# Start the voting application
python main.py

# The application will:
# 1. Verify laptop webcam availability
# 2. Verify ADB connection (for fingerprint)
# 3. Verify device pairing (booth token validation)
# 4. Run system health checks
# 5. Display "SYSTEM READY" status
# 6. Show operator dashboard
```

---

## 5. Operational Procedures

### 5.1 Pre-Election Day Checklist
- [ ] Laptop fully charged / connected to power
- [ ] **Laptop webcam tested and working** (for face recognition)
- [ ] Android phone fully charged
- [ ] USB cable tested (data transfer confirmed)
- [ ] Python environment activated
- [ ] All dependencies installed and verified
- [ ] ADB connection verified (`adb devices` shows device)
- [ ] **Booth token generated and shared between devices**
- [ ] Database initialized with candidates
- [ ] Device pairing completed (booth token binding)
- [ ] Application launches successfully
- [ ] Test registration with a demo voter
- [ ] **Test Unique ID entry on both laptop and mobile**
- [ ] Test full voting flow with demo voter (Unique ID → Face → FP → Ballot → Vote → Hash)
- [ ] Backup database (pre-election snapshot)

### 5.2 Election Day Startup
1. Power on laptop
2. Connect Android phone via USB
3. Activate Python virtual environment
4. Launch: `python main.py`
5. Verify system status shows "READY"
6. Begin voter registration / voting

### 5.3 During Voting Operations
- Operator monitors system status dashboard
- Handle violation alerts (multi-face, device issues)
- If system freezes: restart application (database is crash-safe via WAL)
- If USB disconnects: reconnect and re-verify pairing

### 5.4 Post-Election Procedures
1. Stop accepting new voters
2. Export results: Admin Dashboard → Results → Export
3. Backup database: `copy voting_system.db voting_system_backup_YYYYMMDD.db`
4. Validate blockchain integrity: `python validate_chain.py`
5. Validate audit log integrity: `python validate_audit.py`
6. If network available: run blockchain sync `python sync_blockchain.py`

---

## 6. Troubleshooting

### 6.1 Common Issues

| Issue | Solution |
|---|---|
| `adb devices` shows empty | Reconnect USB, re-enable USB debugging, try different cable |
| `adb devices` shows "unauthorized" | Accept USB debugging prompt on phone |
| face_recognition import error | Reinstall dlib, ensure Visual Studio Build Tools installed |
| **Laptop webcam not detected** | **Check Device Manager, update webcam drivers, try external USB webcam** |
| **Webcam shows black/no feed** | **Check privacy settings, ensure no other app uses webcam, restart app** |
| Fingerprint sensor not responding | Ensure phone has fingerprint set up in settings |
| **Unique ID mismatch across devices** | **Re-enter Unique ID on both laptop and mobile, verify booth token** |
| SQLite "database is locked" | Restart application, ensure no other process has the db open |
| Slow face recognition | Ensure webcam is at 640x480 minimum, check CPU usage |
| Token expired during voting | Increase TOKEN_EXPIRY_SECONDS in config, or voter took too long |

### 6.2 Recovery Procedures

**Application Crash During Voting**
1. Restart application
2. SQLite WAL auto-recovery will handle incomplete transactions
3. The in-progress vote was NOT recorded (voter can retry)
4. Audit log will show system restart event

**USB Cable Disconnected During Biometric Capture**
1. Reconnect cable
2. Run `adb devices` to verify
3. Re-verify device pairing
4. Restart biometric capture step (voter data preserved)

**Database Corruption**
1. Stop application
2. Run: `python validate_chain.py` to assess damage
3. Restore from most recent backup
4. Cross-reference with blockchain ledger for vote recovery

---

## 7. Directory Structure (Deployed)

```
voting-system/
├── main.py                     # Application entry point
├── setup_database.py           # Database initialization
├── setup_booth.py              # Booth device registration
├── manage_candidates.py        # Candidate management CLI
├── validate_chain.py           # Blockchain validation utility
├── validate_audit.py           # Audit log validation utility
├── sync_blockchain.py          # Post-election sync utility
├── requirements.txt            # Python dependencies
├── config/
│   ├── settings.py             # Application configuration
│   ├── constants.py            # Thresholds and limits
│   └── booth_config.json       # Booth-specific configuration
├── gui/                        # Tkinter UI screens
├── core/                       # Business logic
├── biometrics/                 # Face & fingerprint modules
├── device/                     # ADB & device management
├── security/                   # Encryption, tokens, auth
├── blockchain/                 # Local blockchain
├── database/                   # SQLite DAOs
├── audit/                      # Logging system
├── data/
│   ├── voting_system.db        # SQLite database
│   ├── master.key              # Encryption master key (protected)
│   └── blockchain_ledger.json  # Local blockchain backup
├── assets/
│   ├── candidate_symbols/      # Party symbol images
│   └── ui_assets/              # UI icons and images
├── logs/
│   └── system.log              # Application-level logs
├── tests/                      # Unit and integration tests
└── docs/                       # Documentation
```
