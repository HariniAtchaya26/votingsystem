"""Generate PPT and PDF for Third Review - Sections 4 to 8."""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from fpdf import FPDF
import os

OUT_DIR = os.path.dirname(os.path.abspath(__file__))

# ── Colors ──────────────────────────────────────────────────────
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BLACK = RGBColor(0x00, 0x00, 0x00)
DARK_BG = RGBColor(0x0F, 0x16, 0x28)
ACCENT = RGBColor(0x00, 0xB4, 0xD8)
LIGHT_GRAY = RGBColor(0x88, 0x99, 0xBB)
HEADING_BG = RGBColor(0x00, 0x3F, 0x72)
GREEN = RGBColor(0x2D, 0xC6, 0x53)
RED = RGBColor(0xE6, 0x39, 0x46)
AMBER = RGBColor(0xF4, 0xA2, 0x61)


# ================================================================
#  PPT GENERATION
# ================================================================

def add_bg(slide, color=DARK_BG):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_title_slide(prs, title, subtitle=""):
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # blank
    add_bg(slide)
    # Title
    txBox = slide.shapes.add_textbox(Inches(0.8), Inches(2.0), Inches(8.4), Inches(1.5))
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(36)
    p.font.bold = True
    p.font.color.rgb = ACCENT
    p.alignment = PP_ALIGN.CENTER
    if subtitle:
        p2 = tf.add_paragraph()
        p2.text = subtitle
        p2.font.size = Pt(16)
        p2.font.color.rgb = LIGHT_GRAY
        p2.alignment = PP_ALIGN.CENTER
    # Accent line
    slide.shapes.add_shape(1, Inches(2.5), Inches(3.6), Inches(5), Pt(3)).fill.solid()
    slide.shapes[-1].fill.fore_color.rgb = ACCENT
    slide.shapes[-1].line.fill.background()
    return slide


def add_section_slide(prs, section_num, section_title):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_bg(slide)
    # Number
    txBox = slide.shapes.add_textbox(Inches(0.8), Inches(1.5), Inches(8.4), Inches(1.2))
    tf = txBox.text_frame
    p = tf.paragraphs[0]
    p.text = section_num
    p.font.size = Pt(60)
    p.font.bold = True
    p.font.color.rgb = ACCENT
    p.alignment = PP_ALIGN.CENTER
    # Title
    txBox2 = slide.shapes.add_textbox(Inches(0.8), Inches(3.0), Inches(8.4), Inches(1.0))
    tf2 = txBox2.text_frame
    p2 = tf2.paragraphs[0]
    p2.text = section_title
    p2.font.size = Pt(32)
    p2.font.bold = True
    p2.font.color.rgb = WHITE
    p2.alignment = PP_ALIGN.CENTER
    return slide


def add_content_slide(prs, title, bullets, sub_bullets=None):
    """bullets: list of strings. sub_bullets: dict {index: [sub items]}"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_bg(slide)
    # Title bar
    rect = slide.shapes.add_shape(1, Inches(0), Inches(0), Inches(10), Inches(0.9))
    rect.fill.solid()
    rect.fill.fore_color.rgb = HEADING_BG
    rect.line.fill.background()
    txBox = slide.shapes.add_textbox(Inches(0.6), Inches(0.15), Inches(8.8), Inches(0.6))
    tf = txBox.text_frame
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(22)
    p.font.bold = True
    p.font.color.rgb = ACCENT
    # Bullets
    txBox2 = slide.shapes.add_textbox(Inches(0.6), Inches(1.1), Inches(8.8), Inches(5.8))
    tf2 = txBox2.text_frame
    tf2.word_wrap = True
    sub_bullets = sub_bullets or {}
    for i, bullet in enumerate(bullets):
        if i == 0:
            p = tf2.paragraphs[0]
        else:
            p = tf2.add_paragraph()
        p.text = bullet
        p.font.size = Pt(14)
        p.font.color.rgb = WHITE
        p.space_after = Pt(4)
        p.level = 0
        # Sub-bullets
        if i in sub_bullets:
            for sb in sub_bullets[i]:
                sp = tf2.add_paragraph()
                sp.text = sb
                sp.font.size = Pt(12)
                sp.font.color.rgb = LIGHT_GRAY
                sp.space_after = Pt(2)
                sp.level = 1
    return slide


def add_table_slide(prs, title, headers, rows, col_widths=None):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_bg(slide)
    # Title bar
    rect = slide.shapes.add_shape(1, Inches(0), Inches(0), Inches(10), Inches(0.9))
    rect.fill.solid()
    rect.fill.fore_color.rgb = HEADING_BG
    rect.line.fill.background()
    txBox = slide.shapes.add_textbox(Inches(0.6), Inches(0.15), Inches(8.8), Inches(0.6))
    tf = txBox.text_frame
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(22)
    p.font.bold = True
    p.font.color.rgb = ACCENT

    n_rows = len(rows) + 1
    n_cols = len(headers)
    left = Inches(0.4)
    top = Inches(1.1)
    width = Inches(9.2)
    row_h = Inches(0.35)
    height = row_h * n_rows

    table_shape = slide.shapes.add_table(n_rows, n_cols, left, top, width, height)
    table = table_shape.table

    if col_widths:
        for i, w in enumerate(col_widths):
            table.columns[i].width = Inches(w)

    # Header row
    for j, h in enumerate(headers):
        cell = table.cell(0, j)
        cell.text = h
        cell.fill.solid()
        cell.fill.fore_color.rgb = ACCENT
        for p in cell.text_frame.paragraphs:
            p.font.size = Pt(11)
            p.font.bold = True
            p.font.color.rgb = WHITE

    # Data rows
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            cell = table.cell(i + 1, j)
            cell.text = str(val)
            cell.fill.solid()
            cell.fill.fore_color.rgb = RGBColor(0x16, 0x20, 0x40) if i % 2 == 0 else RGBColor(0x1C, 0x29, 0x51)
            for p in cell.text_frame.paragraphs:
                p.font.size = Pt(10)
                p.font.color.rgb = WHITE

    return slide


def build_ppt():
    prs = Presentation()
    prs.slide_width = Inches(10)
    prs.slide_height = Inches(7.5)

    # ── Slide 1: Title ──
    add_title_slide(prs,
        "Secure Offline Biometric\nVoting System",
        "Third Review - Sections 4 to 8\nArasu Engineering College | CSE | 2025-2026")

    # ── SECTION 4: System Requirements ──
    add_section_slide(prs, "04", "SYSTEM REQUIREMENTS")

    add_table_slide(prs, "4.1 Hardware Requirements",
        ["Component", "Specification"],
        [
            ["Processor", "Intel Core i3 or higher (64-bit)"],
            ["RAM", "4 GB minimum (8 GB recommended)"],
            ["Storage", "500 MB free disk space"],
            ["Webcam", "Built-in or USB (640x480 min)"],
            ["R307 Sensor", "R307 optical fingerprint module"],
            ["CP2102 Adapter", "USB-to-TTL serial adapter"],
            ["Display", "1024x768 minimum resolution"],
        ],
        col_widths=[2.5, 6.7])

    add_table_slide(prs, "4.2 Software Requirements",
        ["Software", "Version", "Purpose"],
        [
            ["OS", "Windows 10/11 (64-bit)", "Host platform"],
            ["Python", "3.14.3", "Core runtime"],
            ["SQLite", "3.x (bundled)", "Local database"],
            ["pyfingerprint", ">=1.5", "R307 sensor communication"],
            ["opencv-python", "4.9.0.80", "Face detection & encoding"],
            ["numpy", "1.26.4", "Numerical computation"],
            ["Pillow", "10.2.0", "Image conversion for GUI"],
            ["cryptography", "42.0.5", "AES-256 encryption (Fernet)"],
            ["face-recognition", "1.3.0", "Optional dlib face backend"],
            ["tkinter", "Built-in", "GUI framework"],
        ],
        col_widths=[2.2, 2.5, 4.5])

    add_content_slide(prs, "4.3 Functional Requirements (Implemented)",
        [
            "FR-01: Register voters with personal details + dual biometrics",
            "FR-02: Capture face images via laptop webcam (OpenCV)",
            "FR-03: Capture fingerprints via R307 USB sensor (pyfingerprint)",
            "FR-04: Encrypt all biometric data with AES-256 before storage",
            "FR-05: Verify voter ID against database (existence, eligibility, voted status)",
            "FR-06: Authenticate via face recognition (80% threshold)",
            "FR-07: Authenticate via fingerprint matching (90% threshold)",
            "FR-08: Display candidates with NOTA option on digital ballot",
            "FR-09: Record votes with SHA-256 hash and generate receipt",
            "FR-10: Prevent duplicate voting by updating voter status",
            "FR-11: Admin dashboard with real-time status indicators",
            "FR-12: Candidate management (add/view)",
        ])

    add_content_slide(prs, "4.4 Non-Functional Requirements",
        [
            "NFR-01  Security: AES-256 encryption for biometrics; SHA-256 hashing for votes",
            "NFR-02  Offline: Entire system operates without internet; SQLite + WAL mode",
            "NFR-03  Usability: Dark 'Secure Terminal' themed GUI; step-by-step workflow",
            "NFR-04  Performance: Vote processing < 500ms; webcam at ~30 FPS",
            "NFR-05  Reliability: Foreign key constraints, schema validation, duplicate prevention",
            "NFR-06  Privacy: Biometric data encrypted at rest; never stored in plaintext",
            "NFR-07  Portability: Runs on any Windows 10/11 with Python 3.x",
        ])

    # ── SECTION 5: System Design ──
    add_section_slide(prs, "05", "SYSTEM DESIGN")

    add_content_slide(prs, "5.1 Layered Architecture",
        [
            "Layer 1 - PRESENTATION:  Tkinter GUI (app.py, 6 screens, theme.py)",
            "Layer 2 - BUSINESS LOGIC:  Registration, Biometrics, Security services",
            "Layer 3 - DATA ACCESS:  DatabaseManager, VoterDAO, VoteDAO, AuditDAO",
            "Layer 4 - DEVICE:  R307Sensor (fingerprint sensor over USB serial)",
            "Layer 5 - STORAGE:  SQLite3 (voting_system.db) + master.key",
            "",
            "Design Principles:",
        ],
        sub_bullets={
            6: [
                "Separation of concerns across 9 Python packages",
                "Dependency injection - all services passed to VotingApp at startup",
                "DAO pattern for database operations",
                "Screen navigation via place() stacking + tkraise()",
            ]
        })

    add_content_slide(prs, "5.2 Project Directory Structure",
        [
            "main.py                  - Application entry point",
            "config/settings.py       - Paths, thresholds, dimensions",
            "config/constants.py      - Fixed constants (age, minutiae bounds)",
            "gui/app.py               - VotingApp root window + screen manager",
            "gui/theme.py             - Colors, fonts, widget helpers",
            "gui/admin_screen.py      - Operator dashboard",
            "gui/registration_screen.py   - Voter enrollment + biometric capture",
            "gui/verification_screen.py   - Voter ID verification",
            "gui/authentication_screen.py - Dual biometric authentication",
            "gui/voting_screen.py     - Ballot display + vote casting + receipt",
            "gui/candidates_screen.py - Candidate management",
            "core/registration.py     - RegistrationService",
            "biometrics/              - face_capture, face_encoder, fp_capture, fp_matcher",
            "security/                - encryption.py (AES-256), hashing.py (SHA-256)",
            "database/                - db_manager, voter_dao, vote_dao, audit_dao",
            "device/r307_sensor.py    - R307 fingerprint sensor driver",
        ])

    add_content_slide(prs, "5.3 Database Design - 7 Tables",
        [
            "voters - voter_id(PK), name, age, phone, address, face_encoding(encrypted), fingerprint_data(encrypted), voter_code, voting_status, is_eligible, registered_at, registration_hash",
            "candidates - candidate_id(PK), name, party, symbol_path, is_nota",
            "votes - vote_id(PK), voter_id(FK), candidate_id(FK), vote_hash, booth_id, timestamp, block_index",
            "voting_sessions - session_id(PK), voter_id(FK), token_hash, issued_at, expires_at, is_used, booth_id",
            "device_registry - device_id(PK), device_type, hardware_hash, booth_id, paired_device_id, public_key, is_authorized",
            "audit_logs - log_id(PK), event_type, voter_id, booth_id, device_id, details, timestamp, log_hash, prev_log_hash",
            "blockchain_blocks - block_index(PK), timestamp, vote_hash, prev_block_hash, nonce, booth_id, is_synced",
        ])

    add_content_slide(prs, "5.4 Data Flow - Voting Process",
        [
            "REGISTRATION FLOW:",
        ],
        sub_bullets={
            0: [
                "Voter enters details -> Webcam captures face -> R307 sensor captures fingerprint",
                "Face encoded (LBP+HOG+Gabor) -> Fingerprint as minutiae JSON",
                "Both encrypted with AES-256 -> Stored in SQLite with SHA-256 reg hash",
            ],
            -1: []
        })
    # Add voting flow on same slide - we'll make a separate one
    add_content_slide(prs, "5.4 Data Flow - Voting Process (contd.)",
        [
            "VOTING FLOW:",
        ],
        sub_bullets={
            0: [
                "Voter ID entered -> Check: exists? eligible? not voted?",
                "Face scanned via webcam -> Compared with stored (cosine similarity >= 80%)",
                "Fingerprint scanned via R307 sensor -> Compared with stored (minutiae matching >= 90%)",
                "Ballot displayed -> Candidate selected -> Confirmation dialog",
                "Vote hashed (SHA-256) -> Stored in DB -> Voter status updated",
                "Receipt shown: Vote ID, Hash, Timestamp, Booth ID",
            ]
        })

    # ── SECTION 6: User Interface ──
    add_section_slide(prs, "06", "USER INTERFACE")

    add_content_slide(prs, "6.1 Design Philosophy - 'Secure Terminal' Theme",
        [
            "Dark, authoritative, government-grade interface design",
            "",
            "Color Palette:",
        ],
        sub_bullets={
            2: [
                "Backgrounds: Deep navy (#0a0e1a, #0f1628, #162040)",
                "Primary Accent: Electric cyan (#00b4d8)",
                "Success: Green (#2dc653)  |  Error: Red (#e63946)  |  Warning: Amber (#f4a261)",
                "Text: Off-white (#e8edf5) primary, muted blue-gray (#506080) disabled",
            ],
            -1: []
        })
    add_content_slide(prs, "6.1 Design Philosophy (contd.)",
        [
            "Typography: Segoe UI (body) + Consolas (monospace for IDs/hashes)",
            "Layout: Card-based panels with subtle 1px borders",
            "Interaction: Hover effects, cursor changes, colored status dots",
            "Navigation: Screen stacking with tkraise(); on_show() for state reset",
        ])

    add_content_slide(prs, "6.2 Screen 1: Admin Dashboard",
        [
            "Purpose: Central operator command center",
            "Header: 'BIOMETRIC VOTING SYSTEM' with SECURE status badge",
            "Status Row: Sensor status, Registered count, Votes cast, Booth ID",
            "REFRESH button polls sensor status and database counts live",
            "Three operation cards in grid layout:",
        ],
        sub_bullets={
            4: [
                "01 - REGISTER VOTER: Navigate to enrollment",
                "02 - START VOTING: Navigate to voter verification",
                "03 - CANDIDATES: Navigate to candidate management",
            ]
        })

    add_content_slide(prs, "6.2 Screen 2: Voter Registration",
        [
            "Purpose: Enroll voters with personal details + biometric capture",
            "Layout: Split panel - form (left) + camera preview (right)",
            "Step indicator: STEP 1/3 FILL FORM -> 2/3 FACE -> 3/3 FINGERPRINT",
            "Left panel: Voter ID, Name, Age, Phone, Address fields",
            "Biometric buttons: CAPTURE FACE (webcam) + CAPTURE PRINT (R307 sensor)",
            "Right panel: Live webcam feed (420x320) with face detection boxes",
            "CAPTURE & ENCODE FACE button snaps frame and runs encoding",
            "Status dots show capture state (green=done, yellow=in-progress, red=failed)",
            "REGISTER VOTER button validates all data and stores encrypted",
        ])

    add_content_slide(prs, "6.2 Screen 3: Voter Verification",
        [
            "Purpose: Verify voter eligibility before biometric authentication",
            "Layout: Centered terminal-style prompt (minimal, focused)",
            "Large monospace input field for Voter ID entry",
            "VERIFY button runs three checks:",
        ],
        sub_bullets={
            3: [
                "Voter exists in database?",
                "is_eligible = 1?",
                "voting_status = 'not_voted'?",
            ],
            -1: []
        })
    add_content_slide(prs, "6.2 Screen 3: Voter Verification (contd.)",
        [
            "Status messages shown in color:",
        ],
        sub_bullets={
            0: [
                "VOTER NOT FOUND (red)",
                "NOT ELIGIBLE TO VOTE (red)",
                "ALREADY VOTED - ACCESS DENIED (red)",
                "VERIFIED (green) -> auto-navigates to authentication after 1 second",
            ]
        })

    add_content_slide(prs, "6.2 Screen 4: Biometric Authentication",
        [
            "Purpose: Dual biometric verification (face + fingerprint)",
            "Progress pipeline at top: 1.FACE SCAN -> 2.FINGERPRINT -> 3.AUTHORIZED",
            "Left Panel - Face Verification:",
        ],
        sub_bullets={
            2: [
                "Live webcam feed (380x280 viewport)",
                "START FACE SCAN -> VERIFY NOW button",
                "Shows match score (e.g., 'MATCH: 92.3%') with 80% threshold",
            ],
            -1: []
        })
    add_content_slide(prs, "6.2 Screen 4: Biometric Authentication (contd.)",
        [
            "Right Panel - Fingerprint Verification:",
        ],
        sub_bullets={
            0: [
                "Enabled only after face passes",
                "SCAN FINGERPRINT triggers R307 sensor capture",
                "Shows match score with 90% threshold",
                "Visual feedback: scanning / verified / failed icons",
            ],
            -1: []
        })
    add_content_slide(prs, "6.2 Screen 4 (contd.)",
        [
            "On dual success: 'Authentication Successful' dialog -> proceeds to ballot",
            "On any failure: 'Authentication Failed' -> returns to dashboard",
        ])

    add_content_slide(prs, "6.2 Screen 5: Ballot & Vote Casting",
        [
            "Purpose: Display candidates and cast vote",
            "'OFFICIAL BALLOT' header with authenticated voter badge",
            "Candidates shown in 2-column card grid with party name and number",
            "NOTA option displayed with muted styling",
            "Click to select: card highlights green, radio indicator fills",
            "Bottom bar: selected candidate name + CONFIRM & CAST VOTE button",
            "Confirmation dialog: 'This action is FINAL and cannot be reversed'",
            "Vote Receipt after casting:",
        ],
        sub_bullets={
            7: [
                "Green checkmark + 'VOTE RECORDED' message",
                "Receipt card: Vote ID, SHA-256 Hash, Timestamp, Booth ID",
                "DONE - NEXT VOTER resets system to dashboard",
            ]
        })

    add_content_slide(prs, "6.2 Screen 6: Candidate Management",
        [
            "Purpose: Add and view election candidates",
            "Inline add form: Name + Party fields with + ADD button",
            "Table view: ID, Name, Party, Type (CANDIDATE / NOTA)",
            "Alternating row colors for readability",
            "NOTA candidate auto-inserted on first system run",
        ])

    add_content_slide(prs, "6.3 Navigation Flow",
        [
            "Admin Dashboard (home)",
            "   |-> Registration Screen -> (back to Dashboard)",
            "   |-> Verification Screen -> Authentication Screen -> Ballot -> Receipt -> Dashboard",
            "   |-> Candidates Screen -> (back to Dashboard)",
            "",
            "All screens return to Admin Dashboard after completion",
            "reset_for_next_voter() clears state between voters",
        ])

    # ── SECTION 7: List of Modules ──
    add_section_slide(prs, "07", "LIST OF MODULES")

    add_table_slide(prs, "7.1 Module Summary",
        ["#", "Module", "Key Files", "Status"],
        [
            ["1", "Configuration", "settings.py, constants.py", "Done"],
            ["2", "Database", "db_manager, voter_dao, vote_dao, audit_dao", "Done"],
            ["3", "Security", "encryption.py, hashing.py", "Done"],
            ["4", "Device Comm.", "r307_sensor.py", "Done"],
            ["5", "Biometrics", "face_capture, face_encoder, fp_capture, fp_matcher", "Done"],
            ["6", "Core Logic", "registration.py", "Done"],
            ["7", "GUI", "app.py, theme.py, 6 screen files", "Done"],
            ["8", "Blockchain", "(blockchain/)", "Deferred"],
            ["9", "Audit", "(audit/)", "Deferred"],
        ],
        col_widths=[0.5, 1.8, 4.5, 1.2])

    add_content_slide(prs, "7.2 Module Details (1/2)",
        [
            "Module 1 - Configuration: Thresholds (face 80%, FP 90%), paths, GUI size (1024x768), booth ID",
            "Module 2 - Database: SQLite3 + WAL mode, 7 tables, DAO pattern for CRUD",
            "Module 3 - Security: AES-256 Fernet encryption, SHA-256 hashing, voter code generation (VC-XXXX)",
            "Module 4 - Device Communication: R307 sensor over USB serial via CP2102, auto-detect COM port, enroll/search/delete",
            "Module 5 - Biometrics: Webcam face capture, multi-feature encoding (LBP+HOG+Gabor+Intensity), R307 sensor fingerprint enrollment and matching",
        ])

    add_content_slide(prs, "7.2 Module Details (2/2)",
        [
            "Module 6 - Core Logic: RegistrationService orchestrates validation, encryption, storage",
            "Module 7 - GUI: VotingApp (Tk root), 6 screen classes, centralized theme with 40+ color/font constants",
            "Module 8 - Blockchain (Deferred): DB schema ready (blockchain_blocks table), mining logic planned",
            "Module 9 - Audit (Deferred): DB schema + DAO ready (audit_logs table), event logging planned",
        ])

    # ── SECTION 8: Backend Processes ──
    add_section_slide(prs, "08", "BACKEND PROCESSES\nOF COMPLETED MODULES")

    add_content_slide(prs, "8.1 Application Initialization (main.py)",
        [
            "1. DatabaseManager connects to data/voting_system.db",
            "2. init_schema() creates 7 tables with constraints (IF NOT EXISTS)",
            "3. NOTA candidate auto-inserted if candidates table is empty",
            "4. Services instantiated: CryptoService, R307Sensor, FaceCapture, FaceEncoder, FingerprintCapture",
            "5. VotingApp created with all services via dependency injection",
            "6. Six screens registered via register_screen() - stacked with place()",
            "7. Admin dashboard shown; Tkinter mainloop starts",
        ])

    add_content_slide(prs, "8.2 Database Layer (db_manager.py)",
        [
            "Single persistent SQLite3 connection with Row factory",
            "PRAGMA journal_mode=WAL for concurrent reads",
            "PRAGMA foreign_keys=ON for referential integrity",
            "Methods: execute(), fetch_one(), fetch_all() with auto-commit",
            "Schema constraints:",
        ],
        sub_bullets={
            4: [
                "voters.age CHECK(age >= 18)",
                "device_registry.device_type CHECK IN ('laptop','mobile')",
                "Foreign keys: votes -> voters, votes -> candidates",
            ]
        })

    add_content_slide(prs, "8.3 Encryption & Hashing (security/)",
        [
            "AES-256 Encryption (CryptoService):",
        ],
        sub_bullets={
            0: [
                "First run: generates Fernet key -> saves to data/master.key",
                "encrypt() - encrypts face bytes + fingerprint JSON before DB storage",
                "decrypt() - decrypts biometrics during authentication",
                "generate_voter_code() - 'VC-' + secrets.token_hex(6) (12 hex chars)",
            ],
            -1: []
        })
    add_content_slide(prs, "8.3 Encryption & Hashing (contd.)",
        [
            "SHA-256 Hashing:",
        ],
        sub_bullets={
            0: [
                "hash_registration() - JSON(voter_id, name, age, phone, address) -> SHA-256",
                "hash_vote() - JSON(voter_id, candidate_id, booth_id, timestamp) -> SHA-256",
                "Provides tamper detection for stored registrations and votes",
            ]
        })

    add_content_slide(prs, "8.4 R307 Sensor Communication (r307_sensor.py)",
        [
            "Connection: Auto-detect CP2102 COM port via pyserial, 57600 baud",
            "Enrollment (Registration):",
        ],
        sub_bullets={
            1: [
                "1. First scan: capture image -> convert to char buffer 1",
                "2. User removes and re-places finger",
                "3. Second scan: capture image -> convert to char buffer 2",
                "4. Create template from both buffers",
                "5. Store template on sensor at next free position (0-999)",
            ],
            -1: []
        })
    add_content_slide(prs, "8.4 R307 Sensor Communication (contd.)",
        [
            "Verification (1:N Search):",
        ],
        sub_bullets={
            0: [
                "Capture finger -> convert to characteristics",
                "Sensor searches all stored templates internally",
                "Returns position + confidence score, or -1 if no match",
                "Duplicate detection before enrollment prevents double-registration",
                "delete_template(position) removes stored template from sensor",
            ]
        })

    add_content_slide(prs, "8.5 Face Capture & Encoding",
        [
            "Face Capture (face_capture.py):",
        ],
        sub_bullets={
            0: [
                "cv2.VideoCapture(0) at 640x480, ~30 FPS via Tkinter after() loop",
                "Haar cascade (haarcascade_frontalface_default.xml) detects faces each frame",
                "Green rectangles drawn for visual feedback",
            ],
            -1: []
        })
    add_content_slide(prs, "8.5 Face Encoding Pipeline (face_encoder.py)",
        [
            "When dlib unavailable, uses enhanced OpenCV multi-feature pipeline:",
            "1. Detect largest face via Haar cascade + add 15% margin",
            "2. CLAHE for lighting normalization, resize to 200x200",
            "3. LBP (Local Binary Pattern) - 10x10 grid, 32-bin histograms -> 3200 features",
            "4. HOG (Histogram of Oriented Gradients) - 8x8 grid, 9 bins -> 576 features",
            "5. Gabor Filters - 24 kernels (6 angles x 2 sigmas x 2 wavelengths), 4x4 grid stats -> 768 features",
            "6. Intensity Profile - multi-scale (50x50, 25x25, 10x10) -> 3225 features",
            "7. Each feature set L2-normalized, then concatenated",
            "Comparison: Cosine similarity mapped to [0,1]; threshold = 80%",
        ])

    add_content_slide(prs, "8.6 Fingerprint Capture & Matching",
        [
            "Fingerprint Capture (fingerprint_capture.py):",
        ],
        sub_bullets={
            0: [
                "R307 connected: triggers real enrollment/search on sensor hardware",
                "No sensor (simulation fallback): SHA-256-seeded RNG from voter_id",
                "Registration: deterministic minutiae (10-14 points: x, y, angle, type)",
                "Verification: same base + Gaussian noise (3px spatial, 5 degrees angular)",
            ],
            -1: []
        })
    add_content_slide(prs, "8.6 Fingerprint Matching (fingerprint_matcher.py)",
        [
            "Minutiae Comparison Algorithm:",
        ],
        sub_bullets={
            0: [
                "For each stored point, find nearest live point (Euclidean + angular distance)",
                "Match if combined distance < 20.0 (greedy matching with 'used' set)",
                "Score = matched / max(stored_count, live_count)",
                "Threshold: 90%",
            ]
        })

    add_content_slide(prs, "8.7 Voter Registration (core/registration.py)",
        [
            "1. Duplicate check - voter_id must not already exist in DB",
            "2. Validation - ID length >= 3, name required, age >= 18, phone >= 10 digits, address required",
            "3. Face encoding -> tobytes() -> AES-256 Fernet encrypt",
            "4. Fingerprint data -> to_bytes() (JSON) -> AES-256 Fernet encrypt",
            "5. Voter code generated: VC- + 12 hex chars (cryptographically secure)",
            "6. Registration hash: SHA-256 of JSON(voter details)",
            "7. All data inserted into voters table (status='not_voted', eligible=1)",
            "8. Returns voter code on success or error message on failure",
        ])

    add_content_slide(prs, "8.8 Voter Verification Process",
        [
            "1. Voter enters ID in centered terminal prompt",
            "2. VoterDAO.get_voter(voter_id) queries database",
            "3. Three checks in sequence:",
        ],
        sub_bullets={
            2: [
                "Exists? -> 'VOTER NOT FOUND' (red) if missing",
                "is_eligible == 1? -> 'NOT ELIGIBLE' (red) if false",
                "voting_status == 'not_voted'? -> 'ALREADY VOTED' (red) if voted",
            ],
            -1: []
        })
    add_content_slide(prs, "8.8 Voter Verification (contd.)",
        [
            "4. All checks pass -> 'VERIFIED' (green)",
            "5. Voter ID stored in app state (app._current_voter_id)",
            "6. Auto-navigates to Authentication screen after 1-second delay",
        ])

    add_content_slide(prs, "8.9 Biometric Authentication Process",
        [
            "Face Authentication:",
        ],
        sub_bullets={
            0: [
                "Webcam activated -> live feed shown",
                "VERIFY NOW -> encode current frame",
                "Decrypt stored face from DB -> reconstruct numpy array",
                "Compare: cosine similarity (OpenCV) or L2 distance (dlib)",
                "Pass if >= 80% -> enable fingerprint panel",
                "Fail -> terminate, return to dashboard",
            ],
            -1: []
        })
    add_content_slide(prs, "8.9 Biometric Authentication (contd.)",
        [
            "Fingerprint Authentication (after face passes):",
        ],
        sub_bullets={
            0: [
                "Capture in background thread (avoids GUI freeze)",
                "Decrypt stored fingerprint from DB -> deserialize FingerprintData",
                "Compare minutiae via FingerprintMatcher",
                "Pass if >= 90% -> pipeline shows 'AUTHORIZED'",
                "Fail -> terminate, return to dashboard",
            ],
            -1: []
        })
    add_content_slide(prs, "8.9 Biometric Authentication (contd.)",
        [
            "On dual success:",
        ],
        sub_bullets={
            0: [
                "'Authentication Successful' dialog shown",
                "Navigates to ballot screen with voter_id",
            ]
        })

    add_content_slide(prs, "8.10 Vote Casting Process",
        [
            "1. Load candidates from DB (sorted: regular first, NOTA last)",
            "2. Display in 2-column card grid with selection interaction",
            "3. Click selects candidate (green highlight, radio fill)",
            "4. CONFIRM -> Yes/No dialog ('This action is FINAL')",
            "5. Generate UUID v4 as vote_id",
            "6. Capture ISO timestamp",
            "7. SHA-256 hash of (voter_id, candidate_id, booth_id, timestamp)",
            "8. VoteDAO.create_vote() stores record",
            "9. VoterDAO.update_voting_status() -> 'already_voted'",
            "10. Receipt: Vote ID, Hash, Timestamp, Booth ID",
            "11. DONE -> reset_for_next_voter() -> Admin Dashboard",
        ])

    add_content_slide(prs, "8.11 Screen Management (gui/app.py)",
        [
            "Navigation: All screens stacked at same position with place(relwidth=1, relheight=1)",
            "show_screen(name): calls tkraise() to bring target frame to front",
            "Each screen has on_show(**kwargs) for state reset + parameter passing",
            "reset_for_next_voter(): clears voter state, returns to dashboard",
            "",
            "Service Dependency Injection:",
        ],
        sub_bullets={
            5: [
                "VotingApp holds services: db, crypto, r307, face_capture, face_encoder, fp_capture",
                "Screens access via self.app.db, self.app.crypto, etc.",
                "Centralized cleanup on window close (webcam release, DB connection close)",
            ]
        })

    # ── Thank You Slide ──
    add_title_slide(prs,
        "Thank You",
        "Secure Offline Biometric Voting System\nThird Review | 50% Implementation Complete")

    ppt_path = os.path.join(OUT_DIR, "Review3_Sections_4_to_8.pptx")
    prs.save(ppt_path)
    print(f"PPT saved: {ppt_path}")
    return ppt_path


# ================================================================
#  PDF GENERATION
# ================================================================

class ReviewPDF(FPDF):
    def header(self):
        if self.page_no() > 1:
            self.set_font("Helvetica", "I", 8)
            self.set_text_color(100, 100, 100)
            self.cell(0, 8, "Secure Offline Biometric Voting System - Third Review (Sections 4-8)", align="C")
            self.ln(4)
            self.set_draw_color(0, 180, 216)
            self.line(10, 12, 200, 12)
            self.ln(4)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(100, 100, 100)
        self.cell(0, 10, f"Page {self.page_no()}/{{nb}}", align="C")

    def section_title(self, num, title):
        self.add_page()
        self.ln(10)
        self.set_font("Helvetica", "B", 28)
        self.set_text_color(0, 180, 216)
        self.cell(0, 15, num, align="C", new_x="LMARGIN", new_y="NEXT")
        self.set_font("Helvetica", "B", 20)
        self.set_text_color(0, 0, 0)
        self.cell(0, 12, title, align="C", new_x="LMARGIN", new_y="NEXT")
        self.ln(5)
        self.set_draw_color(0, 180, 216)
        self.line(60, self.get_y(), 150, self.get_y())
        self.ln(8)

    def heading(self, text):
        self.set_font("Helvetica", "B", 13)
        self.set_text_color(0, 63, 114)
        self.cell(0, 8, text, new_x="LMARGIN", new_y="NEXT")
        self.ln(2)

    def body_text(self, text):
        self.set_font("Helvetica", "", 10)
        self.set_text_color(30, 30, 30)
        self.multi_cell(0, 5, text)
        self.ln(2)

    def bullet(self, text, indent=10):
        self.set_font("Helvetica", "", 10)
        self.set_text_color(30, 30, 30)
        x = self.get_x()
        self.set_x(x + indent)
        self.cell(4, 5, "-")
        self.multi_cell(0, 5, text)
        self.ln(1)

    def sub_bullet(self, text, indent=18):
        self.set_font("Helvetica", "", 9)
        self.set_text_color(80, 80, 80)
        x = self.get_x()
        self.set_x(x + indent)
        self.cell(4, 5, "-")
        self.multi_cell(0, 5, text)
        self.ln(0.5)

    def add_table(self, headers, rows, col_widths=None):
        if col_widths is None:
            col_widths = [190 / len(headers)] * len(headers)
        # Header
        self.set_font("Helvetica", "B", 9)
        self.set_fill_color(0, 180, 216)
        self.set_text_color(255, 255, 255)
        for i, h in enumerate(headers):
            self.cell(col_widths[i], 7, h, border=1, fill=True, align="C")
        self.ln()
        # Rows
        self.set_font("Helvetica", "", 9)
        self.set_text_color(30, 30, 30)
        for ri, row in enumerate(rows):
            if ri % 2 == 0:
                self.set_fill_color(240, 245, 250)
            else:
                self.set_fill_color(255, 255, 255)
            for i, val in enumerate(row):
                self.cell(col_widths[i], 6, str(val), border=1, fill=True)
            self.ln()
        self.ln(4)


def build_pdf():
    pdf = ReviewPDF()
    pdf.alias_nb_pages()
    pdf.set_auto_page_break(auto=True, margin=20)

    # ══════════════════════════════════════════════════════════════
    #  SECTION 4
    # ══════════════════════════════════════════════════════════════
    pdf.section_title("4", "SYSTEM REQUIREMENTS")

    pdf.heading("4.1 Hardware Requirements")
    pdf.add_table(
        ["Component", "Specification"],
        [
            ["Processor", "Intel Core i3 or higher (64-bit)"],
            ["RAM", "4 GB minimum (8 GB recommended)"],
            ["Storage", "500 MB free disk space"],
            ["Webcam", "Built-in or USB webcam (640x480 min)"],
            ["R307 Sensor", "R307 optical fingerprint module"],
            ["CP2102 Adapter", "USB-to-TTL serial adapter"],
            ["Display", "1024x768 minimum resolution"],
        ],
        col_widths=[45, 145])

    pdf.heading("4.2 Software Requirements")
    pdf.add_table(
        ["Software", "Version", "Purpose"],
        [
            ["OS", "Windows 10/11 (64-bit)", "Host platform"],
            ["Python", "3.14.3", "Core runtime"],
            ["SQLite", "3.x (bundled)", "Local database"],
            ["pyfingerprint", ">=1.5", "R307 sensor communication"],
            ["opencv-python", "4.9.0.80", "Face detection & encoding"],
            ["numpy", "1.26.4", "Numerical computation"],
            ["Pillow", "10.2.0", "Image conversion for GUI"],
            ["cryptography", "42.0.5", "AES-256 encryption (Fernet)"],
            ["face-recognition", "1.3.0 (optional)", "dlib face encoding backend"],
            ["tkinter", "Built-in", "GUI framework"],
        ],
        col_widths=[40, 45, 105])

    pdf.heading("4.3 Functional Requirements")
    frs = [
        ("FR-01", "Register voters with personal details and dual biometric data", "Done"),
        ("FR-02", "Capture face images via laptop webcam using OpenCV", "Done"),
        ("FR-03", "Capture fingerprints via R307 USB sensor over serial", "Done"),
        ("FR-04", "Encrypt all biometric data with AES-256 before storage", "Done"),
        ("FR-05", "Verify voter ID (existence, eligibility, voted status)", "Done"),
        ("FR-06", "Authenticate via face recognition (80% threshold)", "Done"),
        ("FR-07", "Authenticate via fingerprint matching (90% threshold)", "Done"),
        ("FR-08", "Display candidates with NOTA option on digital ballot", "Done"),
        ("FR-09", "Record votes with SHA-256 hash and generate receipt", "Done"),
        ("FR-10", "Prevent duplicate voting by updating voter status", "Done"),
        ("FR-11", "Admin dashboard with real-time status indicators", "Done"),
        ("FR-12", "Candidate management (add/view)", "Done"),
        ("FR-13", "Audit logging of all operations", "Deferred"),
        ("FR-14", "Local blockchain for vote integrity", "Deferred"),
    ]
    pdf.add_table(["ID", "Requirement", "Status"], frs, col_widths=[15, 150, 25])

    pdf.heading("4.4 Non-Functional Requirements")
    nfrs = [
        ("NFR-01", "Security", "AES-256 encryption; SHA-256 hashing"),
        ("NFR-02", "Offline", "No internet needed; SQLite + WAL mode"),
        ("NFR-03", "Usability", "Dark 'Secure Terminal' GUI; guided workflow"),
        ("NFR-04", "Performance", "Vote < 500ms; webcam ~30 FPS"),
        ("NFR-05", "Reliability", "FK constraints; duplicate prevention"),
        ("NFR-06", "Privacy", "Biometrics encrypted at rest"),
        ("NFR-07", "Portability", "Windows 10/11 with Python 3.x"),
    ]
    pdf.add_table(["ID", "Category", "Details"], nfrs, col_widths=[20, 30, 140])

    # ══════════════════════════════════════════════════════════════
    #  SECTION 5
    # ══════════════════════════════════════════════════════════════
    pdf.section_title("5", "SYSTEM DESIGN")

    pdf.heading("5.1 Layered Architecture")
    layers = [
        "Layer 1 - PRESENTATION: Tkinter GUI (app.py, 6 screens, theme.py)",
        "Layer 2 - BUSINESS LOGIC: Registration, Biometrics, Security services",
        "Layer 3 - DATA ACCESS: DatabaseManager, VoterDAO, VoteDAO, AuditDAO",
        "Layer 4 - DEVICE: R307Sensor (fingerprint sensor over USB serial)",
        "Layer 5 - STORAGE: SQLite3 (voting_system.db) + master.key",
    ]
    for l in layers:
        pdf.bullet(l)
    pdf.ln(2)
    pdf.body_text("Design Principles: Separation of concerns across 9 packages, dependency injection, DAO pattern, screen stacking via place() + tkraise().")

    pdf.heading("5.2 Project Structure")
    files = [
        "main.py - Application entry point",
        "config/ - settings.py (paths, thresholds), constants.py (fixed values)",
        "gui/ - app.py, theme.py, 6 screen files (admin, registration, verification, authentication, voting, candidates)",
        "core/ - registration.py (RegistrationService)",
        "biometrics/ - face_capture.py, face_encoder.py, fingerprint_capture.py, fingerprint_matcher.py",
        "security/ - encryption.py (AES-256 Fernet), hashing.py (SHA-256)",
        "database/ - db_manager.py, voter_dao.py, vote_dao.py, audit_dao.py",
        "device/ - r307_sensor.py (R307 fingerprint sensor driver)",
        "data/ - voting_system.db, master.key (created at runtime)",
    ]
    for f in files:
        pdf.bullet(f)

    pdf.heading("5.3 Database Design - 7 Tables")
    tables_info = [
        ("voters", "voter_id(PK), name, age, phone, address, face_encoding, fingerprint_data, voter_code, voting_status, is_eligible, registered_at, registration_hash"),
        ("candidates", "candidate_id(PK), name, party, symbol_path, is_nota"),
        ("votes", "vote_id(PK), voter_id(FK), candidate_id(FK), vote_hash, booth_id, timestamp, block_index"),
        ("voting_sessions", "session_id(PK), voter_id(FK), token_hash, issued_at, expires_at, is_used, booth_id"),
        ("device_registry", "device_id(PK), device_type, hardware_hash, booth_id, paired_device_id, public_key, is_authorized"),
        ("audit_logs", "log_id(PK), event_type, voter_id, booth_id, device_id, details, timestamp, log_hash, prev_log_hash"),
        ("blockchain_blocks", "block_index(PK), timestamp, vote_hash, prev_block_hash, nonce, booth_id, is_synced"),
    ]
    for tname, cols in tables_info:
        pdf.bullet(f"{tname}: {cols}")

    pdf.heading("5.4 Data Flow")
    pdf.body_text("Registration: Voter enters details -> Webcam captures face -> R307 sensor captures fingerprint -> Face encoded (LBP+HOG+Gabor) -> Both encrypted (AES-256) -> Stored in SQLite with SHA-256 hash.")
    pdf.body_text("Voting: Voter ID entered -> 3 checks (exists, eligible, not voted) -> Face auth (>=80%) -> FP auth (>=90%) -> Ballot shown -> Vote selected and confirmed -> SHA-256 hash generated -> Stored in DB -> Status updated -> Receipt shown.")

    # ══════════════════════════════════════════════════════════════
    #  SECTION 6
    # ══════════════════════════════════════════════════════════════
    pdf.section_title("6", "USER INTERFACE")

    pdf.heading("6.1 Design Philosophy")
    pdf.body_text("The GUI uses a 'Secure Terminal' aesthetic - a dark, authoritative, government-grade interface. Deep navy backgrounds (#0a0e1a, #0f1628), electric cyan accent (#00b4d8), semantic colors (green/red/amber). Typography: Segoe UI for body, Consolas for monospace. Card-based panels with hover effects and status indicator dots.")

    pdf.heading("6.2 Screen 1: Admin Dashboard")
    pdf.bullet("Central operator command center")
    pdf.bullet("Header with 'BIOMETRIC VOTING SYSTEM' title and SECURE status badge")
    pdf.bullet("Status row: Sensor status, Registered count, Votes cast, Booth ID")
    pdf.bullet("Three operation cards: 01-Register Voter, 02-Start Voting, 03-Candidates")
    pdf.bullet("REFRESH button polls sensor and database counts live")

    pdf.heading("6.2 Screen 2: Voter Registration")
    pdf.bullet("Split panel layout: form (left) + camera preview (right)")
    pdf.bullet("Step indicator: STEP 1/3 FILL FORM -> 2/3 FACE -> 3/3 FINGERPRINT")
    pdf.bullet("Form fields: Voter ID, Full Name, Age, Phone, Address")
    pdf.bullet("CAPTURE FACE activates webcam with live face detection boxes")
    pdf.bullet("CAPTURE PRINT triggers R307 sensor fingerprint scan")
    pdf.bullet("Status dots: green=captured, yellow=in-progress, red=failed")
    pdf.bullet("REGISTER VOTER validates, encrypts biometrics, and stores")

    pdf.heading("6.2 Screen 3: Voter Verification")
    pdf.bullet("Centered terminal-style prompt for Voter ID entry")
    pdf.bullet("Three-step validation: exists? eligible? not voted?")
    pdf.bullet("Color-coded messages: red for errors, green for verified")
    pdf.bullet("Auto-navigates to authentication on success (1s delay)")

    pdf.heading("6.2 Screen 4: Biometric Authentication")
    pdf.bullet("Progress pipeline: 1.FACE SCAN -> 2.FINGERPRINT -> 3.AUTHORIZED")
    pdf.bullet("Left panel: Live webcam feed, face comparison with 80% threshold")
    pdf.bullet("Right panel: Fingerprint scan (enabled after face passes), 90% threshold")
    pdf.bullet("On dual success: proceeds to ballot screen")
    pdf.bullet("On failure: terminates, returns to dashboard")

    pdf.heading("6.2 Screen 5: Ballot & Vote Casting")
    pdf.bullet("'OFFICIAL BALLOT' header with authenticated voter badge")
    pdf.bullet("2-column candidate cards with NOTA option")
    pdf.bullet("Click to select: green highlight + filled radio indicator")
    pdf.bullet("CONFIRM & CAST VOTE with 'action is FINAL' confirmation dialog")
    pdf.bullet("Vote Receipt: Vote ID, SHA-256 Hash, Timestamp, Booth ID")

    pdf.heading("6.2 Screen 6: Candidate Management")
    pdf.bullet("Inline add form: Name + Party fields with ADD button")
    pdf.bullet("Table view: ID, Name, Party, Type (CANDIDATE/NOTA)")
    pdf.bullet("NOTA auto-inserted on first system run")

    pdf.heading("6.3 Navigation Flow")
    pdf.body_text("Dashboard -> Registration (back to Dashboard) | Dashboard -> Verification -> Authentication -> Ballot -> Receipt -> Dashboard | Dashboard -> Candidates (back to Dashboard)")

    # ══════════════════════════════════════════════════════════════
    #  SECTION 7
    # ══════════════════════════════════════════════════════════════
    pdf.section_title("7", "LIST OF MODULES")

    pdf.heading("7.1 Module Summary")
    modules = [
        ("1", "Configuration", "settings.py, constants.py", "Done"),
        ("2", "Database", "db_manager, voter_dao, vote_dao, audit_dao", "Done"),
        ("3", "Security", "encryption.py, hashing.py", "Done"),
        ("4", "Device Comm.", "r307_sensor.py", "Done"),
        ("5", "Biometrics", "face_capture, face_encoder, fp_capture, fp_matcher", "Done"),
        ("6", "Core Logic", "registration.py", "Done"),
        ("7", "GUI", "app.py, theme.py, 6 screen files", "Done"),
        ("8", "Blockchain", "(blockchain/) - schema ready", "Deferred"),
        ("9", "Audit", "(audit/) - DAO ready", "Deferred"),
    ]
    pdf.add_table(["#", "Module", "Key Files", "Status"], modules, col_widths=[10, 30, 120, 30])

    pdf.heading("7.2 Module Details")
    details = [
        ("Module 1 - Configuration", "Thresholds (face 80%, FP 90%), DB/key paths, GUI size (1024x768), Booth ID, webcam index, session timeout."),
        ("Module 2 - Database", "SQLite3 with WAL mode, 7 tables, DAO pattern. Foreign keys, CHECK constraints. VoterDAO, VoteDAO, AuditDAO."),
        ("Module 3 - Security", "AES-256 Fernet encryption for biometrics. SHA-256 hashing for votes and registrations. Voter code generation (VC-XXXXXXXXXXXX)."),
        ("Module 4 - Device Communication", "R307 sensor over USB serial via CP2102 adapter. Auto-detect COM port, enroll/search/delete templates, pyfingerprint library."),
        ("Module 5 - Biometrics", "Face: webcam capture, Haar cascade detection, multi-feature encoding (LBP+HOG+Gabor+Intensity), cosine similarity. Fingerprint: R307 sensor enrollment and 1:N search."),
        ("Module 6 - Core Logic", "RegistrationService: validation, biometric encryption, voter code generation, database storage."),
        ("Module 7 - GUI", "VotingApp root window, 6 screen classes, centralized theme (40+ constants), screen navigation via place()/tkraise()."),
        ("Module 8 - Blockchain (Deferred)", "blockchain_blocks table schema ready. Mining and chain validation planned for next phase."),
        ("Module 9 - Audit (Deferred)", "audit_logs table and AuditDAO ready. Hash-chained event logging planned for next phase."),
    ]
    for name, desc in details:
        pdf.set_font("Helvetica", "B", 10)
        pdf.set_text_color(0, 63, 114)
        pdf.cell(0, 6, name, new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 10)
        pdf.set_text_color(30, 30, 30)
        pdf.multi_cell(0, 5, desc)
        pdf.ln(2)

    # ══════════════════════════════════════════════════════════════
    #  SECTION 8
    # ══════════════════════════════════════════════════════════════
    pdf.section_title("8", "BACKEND PROCESSES OF COMPLETED MODULES")

    pdf.heading("8.1 Application Initialization")
    steps = [
        "DatabaseManager connects to data/voting_system.db, creates data/ directory.",
        "init_schema() creates 7 tables with constraints (IF NOT EXISTS).",
        "NOTA candidate auto-inserted if candidates table is empty.",
        "All services instantiated: CryptoService, R307Sensor, FaceCapture, FaceEncoder, FingerprintCapture.",
        "VotingApp created with all services via dependency injection.",
        "Six screens registered via register_screen() - stacked with place().",
        "Admin dashboard shown; Tkinter mainloop starts.",
    ]
    for i, s in enumerate(steps):
        pdf.bullet(f"{i+1}. {s}")

    pdf.heading("8.2 Database Layer")
    pdf.bullet("Single persistent SQLite3 connection with Row factory for dict-style access.")
    pdf.bullet("PRAGMA journal_mode=WAL for concurrent read performance.")
    pdf.bullet("PRAGMA foreign_keys=ON for referential integrity.")
    pdf.bullet("Methods: execute(), fetch_one(), fetch_all() with auto-commit.")
    pdf.bullet("Constraints: voters.age CHECK(age >= 18), device_type CHECK enum, foreign keys on votes.")

    pdf.heading("8.3 Encryption & Hashing")
    pdf.body_text("AES-256 Encryption (CryptoService):")
    pdf.bullet("First run: generates Fernet key, saves to data/master.key.")
    pdf.bullet("encrypt(): encrypts face encoding bytes + fingerprint JSON before DB storage.")
    pdf.bullet("decrypt(): decrypts stored biometrics during authentication.")
    pdf.bullet("generate_voter_code(): 'VC-' + secrets.token_hex(6) (12 hex chars).")
    pdf.ln(2)
    pdf.body_text("SHA-256 Hashing:")
    pdf.bullet("hash_registration(): SHA-256 of JSON(voter_id, name, age, phone, address).")
    pdf.bullet("hash_vote(): SHA-256 of JSON(voter_id, candidate_id, booth_id, timestamp).")

    pdf.heading("8.4 R307 Sensor Communication")
    pdf.body_text("Connection: Auto-detect CP2102 COM port via pyserial, 57600 baud, password verification.")
    pdf.body_text("Enrollment (Registration):")
    pdf.bullet("1. Capture finger image, convert to char buffer 1")
    pdf.bullet("2. User removes and re-places finger")
    pdf.bullet("3. Second capture, convert to char buffer 2")
    pdf.bullet("4. Create template from both buffers")
    pdf.bullet("5. Store template at next free sensor position (0-999)")
    pdf.body_text("Verification: Capture finger, sensor searches all templates, returns position + confidence.")
    pdf.bullet("Duplicate detection before enrollment prevents double-registration.")
    pdf.bullet("delete_template(position) removes stored template from sensor.")

    pdf.heading("8.5 Face Capture & Encoding")
    pdf.body_text("Face Capture: cv2.VideoCapture(0) at 640x480, ~30 FPS. Haar cascade detects faces each frame. Green rectangles for visual feedback.")
    pdf.body_text("Face Encoding Pipeline (OpenCV backend):")
    pdf.bullet("1. Detect largest face (Haar cascade) + add 15% margin")
    pdf.bullet("2. CLAHE for lighting normalization, resize to 200x200")
    pdf.bullet("3. LBP: 10x10 grid, 32-bin histograms = 3200 features")
    pdf.bullet("4. HOG: 8x8 grid, 9 orientation bins = 576 features")
    pdf.bullet("5. Gabor: 24 kernels, 4x4 grid mean/std = 768 features")
    pdf.bullet("6. Intensity: multi-scale (50x50, 25x25, 10x10) = 3225 features")
    pdf.bullet("7. Each set L2-normalized, then concatenated")
    pdf.bullet("Comparison: cosine similarity mapped to [0,1]; threshold = 80%")

    pdf.heading("8.6 Fingerprint Capture & Matching")
    pdf.body_text("Capture:")
    pdf.bullet("R307 connected: real enrollment/search on sensor hardware.")
    pdf.bullet("No sensor (simulation fallback): SHA-256-seeded RNG from voter_id generates deterministic minutiae (10-14 points with x, y, angle, type).")
    pdf.bullet("Verification adds Gaussian noise (3px spatial, 5 deg angular).")
    pdf.ln(1)
    pdf.body_text("Matching:")
    pdf.bullet("Greedy nearest-neighbor: Euclidean + angular distance for each minutiae.")
    pdf.bullet("Match if combined distance < 20.0. Score = matched / max(counts). Threshold = 90%.")

    pdf.heading("8.7 Voter Registration")
    pdf.bullet("1. Duplicate check: voter_id must not exist in DB.")
    pdf.bullet("2. Validation: ID >= 3 chars, name required, age >= 18, phone >= 10 digits, address required.")
    pdf.bullet("3. Face encoding -> tobytes() -> AES-256 Fernet encrypt.")
    pdf.bullet("4. Fingerprint -> to_bytes() (JSON) -> AES-256 Fernet encrypt.")
    pdf.bullet("5. Voter code: VC- + 12 hex chars (cryptographically secure).")
    pdf.bullet("6. Registration hash: SHA-256 of voter details JSON.")
    pdf.bullet("7. Insert into voters table (status='not_voted', eligible=1).")

    pdf.heading("8.8 Voter Verification")
    pdf.bullet("1. Voter enters ID in centered terminal prompt.")
    pdf.bullet("2. VoterDAO.get_voter() queries database.")
    pdf.bullet("3. Three checks: exists -> eligible -> not voted.")
    pdf.bullet("4. All pass: 'VERIFIED' (green), auto-navigate to auth after 1 second.")
    pdf.bullet("5. Any fail: color-coded error message displayed.")

    pdf.heading("8.9 Biometric Authentication")
    pdf.body_text("Face Authentication:")
    pdf.bullet("Webcam activated, live feed shown. VERIFY NOW encodes current frame.")
    pdf.bullet("Stored face decrypted from DB, reconstructed as numpy array.")
    pdf.bullet("Cosine similarity computed. Pass if >= 80%, fail terminates.")
    pdf.ln(1)
    pdf.body_text("Fingerprint Authentication (after face passes):")
    pdf.bullet("Capture runs in background thread (avoids GUI freeze).")
    pdf.bullet("Stored fingerprint decrypted, deserialized to FingerprintData.")
    pdf.bullet("Minutiae comparison via FingerprintMatcher. Pass if >= 90%.")
    pdf.bullet("Dual success: 'Authentication Successful' dialog, proceed to ballot.")

    pdf.heading("8.10 Vote Casting")
    pdf.bullet("1. Candidates loaded from DB (regular first, NOTA last).")
    pdf.bullet("2. Displayed in 2-column card grid with click-to-select.")
    pdf.bullet("3. CONFIRM with 'This action is FINAL' dialog.")
    pdf.bullet("4. UUID v4 vote_id + ISO timestamp generated.")
    pdf.bullet("5. SHA-256 hash of vote payload computed.")
    pdf.bullet("6. VoteDAO.create_vote() stores the record.")
    pdf.bullet("7. VoterDAO.update_voting_status() -> 'already_voted'.")
    pdf.bullet("8. Receipt shown: Vote ID, Hash, Timestamp, Booth ID.")
    pdf.bullet("9. DONE resets system for next voter.")

    pdf.heading("8.11 Screen Management")
    pdf.bullet("All screens stacked at same position with place(relwidth=1, relheight=1).")
    pdf.bullet("show_screen(name) calls tkraise() to bring target to front.")
    pdf.bullet("on_show(**kwargs) resets state and receives parameters (e.g., voter_id).")
    pdf.bullet("VotingApp holds 7 services; screens access via self.app reference.")
    pdf.bullet("On close: webcam released, DB connection closed.")

    pdf_path = os.path.join(OUT_DIR, "Review3_Sections_4_to_8.pdf")
    pdf.output(pdf_path)
    print(f"PDF saved: {pdf_path}")
    return pdf_path


if __name__ == "__main__":
    build_ppt()
    build_pdf()
    print("\nDone! Both files generated in docs/ folder.")
