# CHAPTER 9

# 9. SAMPLE CODE

This chapter presents the most important source files of the biometric voting system in the order in which they are exercised at runtime, namely the main entry point, the database schema bootstrap, the cryptographic service, the hashing helpers, the R307 fingerprint driver, the face encoder, the registration service, the blockchain ledger and the vote casting screen. Each source file is preceded by a short explanation of its role inside the finished application.

## 9.1 Application Entry Point (main.py)

The `main.py` script is the first file that is executed when the user double clicks the `run.bat` batch file or types `python main.py` at the command line. It is responsible for creating every service, wiring them together and launching the Tkinter main loop.

    """Biometric Voting System - Main Entry Point"""
    import os
    import sys

    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

    from database.db_manager import DatabaseManager
    from database.officer_dao import OfficerDAO
    from security.encryption import CryptoService
    from device.r307_sensor import R307Sensor
    from biometrics.face_capture import FaceCapture
    from biometrics.face_encoder import FaceEncoder
    from biometrics.fingerprint_capture import FingerprintCapture
    from biometrics.fingerprint_matcher import FingerprintMatcher
    from gui.app import VotingApp
    from gui.login_screen import LoginScreen
    from gui.registration_dashboard import RegistrationDashboard
    from gui.counting_dashboard import CountingDashboard
    from gui.booth_login_screen import BoothLoginScreen
    from gui.registration_screen import RegistrationScreen
    from gui.verification_screen import VerificationScreen
    from gui.authentication_screen import AuthenticationScreen
    from gui.voting_screen import VotingScreen
    from gui.candidates_screen import CandidatesScreen
    from gui.results_screen import ResultsScreen
    from gui.booth_registration_screen import BoothRegistrationScreen
    from gui.voter_list_screen import VoterListScreen
    from config.constants import (ROLE_REGISTRATION_OFFICER,
                                  ROLE_COUNTING_OFFICER)


    def main():
        db = DatabaseManager()
        db.init_schema()

        existing = db.fetch_one(
            "SELECT 1 FROM candidates WHERE is_nota = 1")
        if not existing:
            db.execute(
                "INSERT INTO candidates (name, party, is_nota) "
                "VALUES (?, ?, ?)",
                ("NOTA", "None of the Above", 1))

        officer_dao = OfficerDAO(db)
        if not officer_dao.officer_exists("admin1"):
            officer_dao.create_officer(
                "admin1", "admin123",
                "Registration Officer", ROLE_REGISTRATION_OFFICER)
        if not officer_dao.officer_exists("admin2"):
            officer_dao.create_officer(
                "admin2", "admin456",
                "Counting Officer", ROLE_COUNTING_OFFICER)

        crypto = CryptoService()

        r307 = R307Sensor()
        r307.connect()

        face_capture = FaceCapture()
        face_encoder = FaceEncoder()
        fp_capture = FingerprintCapture(r307_sensor=r307)
        fp_matcher = FingerprintMatcher()

        app = VotingApp(db, crypto, face_capture, face_encoder,
                        fp_capture, fp_matcher, r307)

        app.register_screen("login", LoginScreen)
        app.register_screen("reg_dashboard", RegistrationDashboard)
        app.register_screen("count_dashboard", CountingDashboard)
        app.register_screen("booth_registration", BoothRegistrationScreen)
        app.register_screen("voter_list", VoterListScreen)
        app.register_screen("booth_login", BoothLoginScreen)
        app.register_screen("registration", RegistrationScreen)
        app.register_screen("verification", VerificationScreen)
        app.register_screen("authentication", AuthenticationScreen)
        app.register_screen("voting", VotingScreen)
        app.register_screen("candidates", CandidatesScreen)
        app.register_screen("results", ResultsScreen)

        app.show_screen("login")
        app.protocol("WM_DELETE_WINDOW", app.on_close)
        app.mainloop()


    if __name__ == "__main__":
        main()

## 9.2 Database Schema Bootstrap (database/db_manager.py)

The `DatabaseManager` class is the central point of access to the SQLite database file. It opens the file in Write Ahead Logging mode, enables foreign key enforcement and on the very first run creates all eight tables of the schema including the blockchain ledger.

    import sqlite3
    import os
    from config.settings import DATABASE_PATH


    class DatabaseManager:
        def __init__(self, db_path=None):
            self.db_path = db_path or DATABASE_PATH
            os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
            self._connection = None

        def get_connection(self):
            if self._connection is None:
                self._connection = sqlite3.connect(self.db_path)
                self._connection.row_factory = sqlite3.Row
                self._connection.execute("PRAGMA journal_mode=WAL")
                self._connection.execute("PRAGMA foreign_keys=ON")
            return self._connection

        def execute(self, query, params=None):
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute(query, params or ())
            conn.commit()
            return cursor

        def fetch_one(self, query, params=None):
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute(query, params or ())
            return cursor.fetchone()

        def fetch_all(self, query, params=None):
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute(query, params or ())
            return cursor.fetchall()

        def init_schema(self):
            conn = self.get_connection()
            cursor = conn.cursor()

            cursor.executescript("""
                CREATE TABLE IF NOT EXISTS voters (
                    voter_id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    age INTEGER NOT NULL CHECK(age >= 18),
                    phone TEXT NOT NULL,
                    address TEXT NOT NULL,
                    booth_id TEXT NOT NULL DEFAULT '',
                    face_photo BLOB,
                    face_encoding BLOB NOT NULL,
                    fingerprint_data BLOB NOT NULL,
                    voting_status TEXT DEFAULT 'not_voted',
                    is_eligible INTEGER DEFAULT 1,
                    registered_at TEXT NOT NULL,
                    registration_hash TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS booths (
                    booth_id TEXT PRIMARY KEY,
                    booth_name TEXT NOT NULL,
                    location TEXT DEFAULT '',
                    is_active INTEGER DEFAULT 1,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS candidates (
                    candidate_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    party TEXT NOT NULL,
                    symbol_path TEXT,
                    is_nota INTEGER DEFAULT 0
                );

                CREATE TABLE IF NOT EXISTS votes (
                    vote_id TEXT PRIMARY KEY,
                    voter_id TEXT NOT NULL,
                    candidate_id INTEGER NOT NULL,
                    vote_hash TEXT NOT NULL,
                    booth_id TEXT NOT NULL,
                    timestamp TEXT NOT NULL,
                    block_index INTEGER,
                    FOREIGN KEY (voter_id) REFERENCES voters(voter_id),
                    FOREIGN KEY (candidate_id)
                        REFERENCES candidates(candidate_id)
                );

                CREATE TABLE IF NOT EXISTS officers (
                    officer_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    full_name TEXT NOT NULL,
                    role TEXT NOT NULL CHECK(role IN
                        ('registration_officer','counting_officer')),
                    is_active INTEGER DEFAULT 1,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS audit_logs (
                    log_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    event_type TEXT NOT NULL,
                    voter_id TEXT,
                    booth_id TEXT NOT NULL,
                    device_id TEXT,
                    details TEXT,
                    timestamp TEXT NOT NULL,
                    log_hash TEXT NOT NULL,
                    prev_log_hash TEXT
                );

                CREATE TABLE IF NOT EXISTS blockchain_blocks (
                    block_index INTEGER PRIMARY KEY,
                    timestamp TEXT NOT NULL,
                    vote_hash TEXT NOT NULL,
                    prev_block_hash TEXT NOT NULL,
                    nonce INTEGER NOT NULL,
                    booth_id TEXT NOT NULL,
                    is_synced INTEGER DEFAULT 0
                );
            """)
            conn.commit()

        def close(self):
            if self._connection:
                self._connection.close()
                self._connection = None

## 9.3 Cryptographic Service (security/encryption.py)

The `CryptoService` class wraps a single Fernet instance and provides the two primary operations of the security layer, namely encryption of biometric templates and computation of SHA two hundred and fifty six hashes. The master key is generated once and stored in a protected file on the local disk.

    import os
    import hashlib
    import secrets
    import json
    from cryptography.fernet import Fernet
    from config.settings import MASTER_KEY_PATH


    class CryptoService:
        def __init__(self, master_key_path=None):
            self.key_path = master_key_path or MASTER_KEY_PATH
            self._fernet = None
            self._load_or_create_key()

        def _load_or_create_key(self):
            os.makedirs(os.path.dirname(self.key_path), exist_ok=True)
            if os.path.exists(self.key_path):
                with open(self.key_path, "rb") as f:
                    key = f.read()
            else:
                key = Fernet.generate_key()
                with open(self.key_path, "wb") as f:
                    f.write(key)
            self._fernet = Fernet(key)

        def encrypt(self, plaintext):
            if isinstance(plaintext, str):
                plaintext = plaintext.encode("utf-8")
            return self._fernet.encrypt(plaintext)

        def decrypt(self, ciphertext):
            return self._fernet.decrypt(ciphertext)

        def hash_sha256(self, data):
            if isinstance(data, str):
                data = data.encode("utf-8")
            return hashlib.sha256(data).hexdigest()

        def generate_vote_hash(self, vote_payload):
            payload_str = json.dumps(vote_payload, sort_keys=True)
            return self.hash_sha256(payload_str)

## 9.4 Hashing Helpers (security/hashing.py)

The hashing helpers produce the SHA two hundred and fifty six digests that protect voter registration records and cast votes. Both helpers serialise their input as a JSON dictionary with sorted keys so that the hashes are reproducible across operating systems.

    import hashlib
    import json


    def sha256_hash(data):
        if isinstance(data, str):
            data = data.encode("utf-8")
        return hashlib.sha256(data).hexdigest()


    def hash_registration(voter_id, name, age, phone, address):
        payload = json.dumps({
            "voter_id": voter_id,
            "name": name,
            "age": age,
            "phone": phone,
            "address": address,
        }, sort_keys=True)
        return sha256_hash(payload)


    def hash_vote(voter_id, candidate_id, booth_id, timestamp):
        payload = json.dumps({
            "voter_id": voter_id,
            "candidate_id": candidate_id,
            "booth_id": booth_id,
            "timestamp": timestamp,
        }, sort_keys=True)
        return sha256_hash(payload)

## 9.5 R307 Fingerprint Driver (device/r307_sensor.py)

The `R307Sensor` class auto detects the USB virtual COM port on which the R307 sensor appears, opens the serial connection at the correct baud rate, and exposes a clean object oriented interface for enrolment, search and template management. Only the most important methods are shown below.

    import time
    import serial
    import serial.tools.list_ports
    from config.settings import (R307_BAUD_RATE, R307_ADDRESS,
                                 R307_PASSWORD, R307_PORT)
    from config.constants import R307_MAX_TEMPLATES, R307_SCAN_TIMEOUT

    try:
        from pyfingerprint.pyfingerprint import (
            PyFingerprint as _PyFingerprint)
        HAS_PYFINGERPRINT = True
    except ImportError:
        _PyFingerprint = None
        HAS_PYFINGERPRINT = False


    def _create_sensor(port, baud, address, password):
        ser = serial.Serial(port=port, baudrate=baud,
                            bytesize=serial.EIGHTBITS, timeout=2)
        obj = object.__new__(_PyFingerprint)
        obj._PyFingerprint__address = address
        obj._PyFingerprint__password = password
        obj._PyFingerprint__serial = ser
        return obj


    class R307Sensor:
        def __init__(self, port=None, baud=None,
                     address=None, password=None):
            self._port = port or R307_PORT
            self._baud = baud or R307_BAUD_RATE
            self._address = (address if address is not None
                             else R307_ADDRESS)
            self._password = (password if password is not None
                              else R307_PASSWORD)
            self._sensor = None

        def connect(self):
            if not HAS_PYFINGERPRINT:
                return False
            port, sensor = self._detect_and_connect(
                self._baud, self._address, self._password)
            if port and sensor:
                self._port = port
                self._sensor = sensor
                return True
            return False

        @staticmethod
        def _detect_and_connect(baud, address, password):
            if not HAS_PYFINGERPRINT:
                return None, None
            ports = list(serial.tools.list_ports.comports())
            known = ["cp210", "ch340", "ch341", "ftdi",
                     "usb serial", "usb-serial", "prolific"]
            prioritized, others = [], []
            for p in ports:
                desc = (p.description or "").lower()
                hwid = (p.hwid or "").lower()
                if any(chip in desc or chip in hwid for chip in known):
                    prioritized.append(p.device)
                else:
                    others.append(p.device)
            for port in prioritized + others:
                try:
                    sensor = _create_sensor(port, baud, address, password)
                    if sensor.verifyPassword():
                        return port, sensor
                    sensor._PyFingerprint__serial.close()
                except Exception:
                    continue
            return None, None

        def enroll_finger(self, on_status=None):
            if self._sensor is None:
                return None

            def status(msg):
                if on_status:
                    on_status(msg)

            status("Place finger firmly on sensor...")
            if not self._wait_for_finger(timeout=R307_SCAN_TIMEOUT):
                return None
            self._sensor.convertImage(0x01)

            status("Remove finger...")
            self._wait_for_finger_remove(timeout=R307_SCAN_TIMEOUT)

            status("Place same finger again...")
            if not self._wait_for_finger(timeout=R307_SCAN_TIMEOUT):
                return None
            self._sensor.convertImage(0x02)

            self._sensor.createTemplate()
            position = self._sensor.storeTemplate()
            status(f"Enrolled at position {position}")
            return position

        def search_finger(self, on_status=None):
            if self._sensor is None:
                return None

            def status(msg):
                if on_status:
                    on_status(msg)

            status("Place finger on sensor...")
            if not self._wait_for_finger(timeout=R307_SCAN_TIMEOUT):
                return None
            self._sensor.convertImage(0x01)
            position, confidence = self._sensor.searchTemplate()
            if position == -1:
                return None
            return (position, confidence)

        def _wait_for_finger(self, timeout=None):
            timeout = timeout or R307_SCAN_TIMEOUT
            start = time.time()
            while time.time() - start < timeout:
                try:
                    if self._sensor.readImage():
                        return True
                except Exception:
                    pass
                time.sleep(0.3)
            return False

        def _wait_for_finger_remove(self, timeout=None):
            timeout = timeout or R307_SCAN_TIMEOUT
            start = time.time()
            while time.time() - start < timeout:
                try:
                    if not self._sensor.readImage():
                        return True
                except Exception:
                    pass
                time.sleep(0.3)
            return False

## 9.6 Registration Service (core/registration.py)

The `RegistrationService` class encapsulates the entire voter enrolment workflow, including the duplicate face check, the duplicate fingerprint check, the encryption of biometric templates and the computation of the registration hash.

    import numpy as np
    from database.voter_dao import VoterDAO
    from security.hashing import hash_registration
    from config.constants import (MIN_VOTER_AGE, MAX_VOTER_AGE,
                                  VOTER_ID_MIN_LENGTH,
                                  PHONE_MIN_LENGTH, PHONE_MAX_LENGTH)


    class RegistrationService:
        def __init__(self, db, crypto, face_encoder=None, r307_sensor=None):
            self.db = db
            self.crypto = crypto
            self.voter_dao = VoterDAO(db)
            self._face_encoder = face_encoder
            self._r307 = r307_sensor

        def register_voter(self, voter_id, name, age, phone, address,
                           booth_id, face_photo, face_encoding,
                           fingerprint_data):
            if self.voter_dao.voter_exists(voter_id):
                return {"success": False,
                        "error": "Voter ID already registered."}

            error = self._validate(voter_id, name, age, phone, address)
            if error:
                return {"success": False, "error": error}

            dup = self._check_duplicate_face(face_encoding)
            if dup:
                return {"success": False,
                        "error": f"Face already registered under {dup}"}

            dup = self._check_duplicate_fingerprint(fingerprint_data)
            if dup:
                return {"success": False,
                        "error": f"Fingerprint already registered "
                                 f"under {dup}"}

            face_bytes = face_encoding.tobytes()
            encrypted_face = self.crypto.encrypt(face_bytes)

            fp_bytes = fingerprint_data.to_bytes()
            encrypted_fp = self.crypto.encrypt(fp_bytes)

            reg_hash = hash_registration(
                voter_id, name, age, phone, address)

            self.voter_dao.create_voter(
                voter_id, name, age, phone, address, booth_id,
                face_photo, encrypted_face, encrypted_fp, reg_hash)

            return {"success": True}

        def _validate(self, voter_id, name, age, phone, address):
            if not voter_id or len(voter_id) < VOTER_ID_MIN_LENGTH:
                return (f"Voter ID must be at least "
                        f"{VOTER_ID_MIN_LENGTH} characters.")
            if not name:
                return "Name is required."
            if age < MIN_VOTER_AGE:
                return (f"Voter must be at least "
                        f"{MIN_VOTER_AGE} years old.")
            if age > MAX_VOTER_AGE:
                return f"Age cannot exceed {MAX_VOTER_AGE}."
            if not phone or not phone.isdigit():
                return "Phone must contain only digits."
            if len(phone) < PHONE_MIN_LENGTH:
                return (f"Phone must be at least "
                        f"{PHONE_MIN_LENGTH} digits.")
            if len(phone) > PHONE_MAX_LENGTH:
                return (f"Phone cannot exceed "
                        f"{PHONE_MAX_LENGTH} digits.")
            if not address:
                return "Address is required."
            return None

## 9.7 Blockchain Ledger (blockchain/ledger.py)

The `BlockchainLedger` class is the tamper evident backbone of the cast vote store. Every successful vote is sealed into a new block that carries the hash of the previous block, a proof of work nonce and the SHA two hundred and fifty six hash of the vote payload.

    import hashlib
    import json
    from datetime import datetime

    GENESIS_PREV_HASH = "0" * 64
    DIFFICULTY_PREFIX = ""  # raise to "0000" for proof of work


    class BlockchainLedger:
        def __init__(self, db):
            self.db = db

        def _hash_block(self, index, timestamp, vote_hash,
                        prev_hash, nonce, booth_id):
            payload = json.dumps({
                "index": index,
                "timestamp": timestamp,
                "vote_hash": vote_hash,
                "prev_hash": prev_hash,
                "nonce": nonce,
                "booth_id": booth_id,
            }, sort_keys=True)
            return hashlib.sha256(payload.encode("utf-8")).hexdigest()

        def _tip(self):
            row = self.db.fetch_one(
                "SELECT * FROM blockchain_blocks "
                "ORDER BY block_index DESC LIMIT 1")
            return row

        def append_block(self, vote_hash, booth_id):
            tip = self._tip()
            if tip is None:
                index = 1
                prev_hash = GENESIS_PREV_HASH
            else:
                index = tip["block_index"] + 1
                prev_hash = self._hash_block(
                    tip["block_index"], tip["timestamp"],
                    tip["vote_hash"], tip["prev_block_hash"],
                    tip["nonce"], tip["booth_id"])

            timestamp = datetime.now().isoformat()
            nonce = 0
            while True:
                candidate = self._hash_block(
                    index, timestamp, vote_hash,
                    prev_hash, nonce, booth_id)
                if candidate.startswith(DIFFICULTY_PREFIX):
                    break
                nonce += 1

            self.db.execute(
                "INSERT INTO blockchain_blocks "
                "(block_index, timestamp, vote_hash, "
                " prev_block_hash, nonce, booth_id, is_synced) "
                "VALUES (?, ?, ?, ?, ?, ?, 0)",
                (index, timestamp, vote_hash,
                 prev_hash, nonce, booth_id))
            return index

        def verify_chain(self):
            rows = self.db.fetch_all(
                "SELECT * FROM blockchain_blocks "
                "ORDER BY block_index ASC")
            expected_prev = GENESIS_PREV_HASH
            for row in rows:
                if row["prev_block_hash"] != expected_prev:
                    raise ValueError(
                        f"Chain broken at block {row['block_index']}")
                expected_prev = self._hash_block(
                    row["block_index"], row["timestamp"],
                    row["vote_hash"], row["prev_block_hash"],
                    row["nonce"], row["booth_id"])
            return True

## 9.8 Vote Casting Screen (gui/voting_screen.py)

The `VotingScreen` class is the Tkinter frame on which the voter actually picks a candidate and commits the vote. The `_cast_vote` method is the one that triggers the insertion of a new row into the `votes` table, the append of a new block to the blockchain ledger and the update of the voter's `voting_status` column.

    import tkinter as tk
    from tkinter import messagebox
    import uuid
    from datetime import datetime

    from gui.theme import COLORS, FONTS, PAD, make_hover_button
    from database.voter_dao import VoterDAO
    from database.vote_dao import VoteDAO
    from security.hashing import hash_vote
    from config.constants import STATUS_ALREADY_VOTED
    from blockchain.ledger import BlockchainLedger


    class VotingScreen(tk.Frame):
        def __init__(self, parent, app):
            super().__init__(parent, bg=COLORS["bg_deep"])
            self.app = app
            self._voter_id = None
            self._selected_candidate = None
            self._candidate_widgets = []
            self._build_ui()

        def _confirm_vote(self):
            if self._selected_candidate is None:
                return
            sel = self.lbl_selection.cget("text")
            if not messagebox.askyesno(
                    "Confirm Your Vote",
                    f"{sel}\n\n"
                    "This action is FINAL and cannot be reversed.\n\n"
                    "Do you confirm?"):
                return
            self._cast_vote()

        def _cast_vote(self):
            vote_id = str(uuid.uuid4())
            timestamp = datetime.now().isoformat()
            booth_id = self.app.current_booth_id or "UNKNOWN"

            vote_hash_val = hash_vote(
                self._voter_id, self._selected_candidate,
                booth_id, timestamp)

            VoteDAO(self.app.db).create_vote(
                vote_id, self._voter_id, self._selected_candidate,
                vote_hash_val, booth_id, timestamp)

            ledger = BlockchainLedger(self.app.db)
            block_index = ledger.append_block(vote_hash_val, booth_id)

            self.app.db.execute(
                "UPDATE votes SET block_index = ? WHERE vote_id = ?",
                (block_index, vote_id))

            VoterDAO(self.app.db).update_voting_status(
                self._voter_id, STATUS_ALREADY_VOTED)

            self._show_receipt(vote_id, vote_hash_val,
                               timestamp, block_index)

        def _show_receipt(self, vote_id, vote_hash,
                          timestamp, block_index):
            for widget in self.winfo_children():
                widget.destroy()

            receipt = tk.Frame(self, bg=COLORS["bg_deep"])
            receipt.place(relx=0.5, rely=0.45, anchor="center")

            tk.Label(receipt, text="\u2714",
                     font=("Segoe UI", 56), fg=COLORS["success"],
                     bg=COLORS["bg_deep"]).pack()

            tk.Label(receipt, text="Vote Recorded",
                     font=FONTS["display_bold"],
                     fg=COLORS["success"],
                     bg=COLORS["bg_deep"]).pack(pady=(0, PAD["xs"]))

            tk.Label(receipt,
                     text="Your vote has been sealed into the blockchain",
                     font=FONTS["body"], fg=COLORS["text_secondary"],
                     bg=COLORS["bg_deep"]).pack(pady=(0, PAD["xl"]))

            details = [
                ("Vote ID", vote_id[:20] + "..."),
                ("Vote Hash", vote_hash[:28] + "..."),
                ("Block #", str(block_index)),
                ("Time", timestamp),
                ("Booth", self.app.current_booth_id or "UNKNOWN"),
            ]
            card = tk.Frame(receipt, bg=COLORS["bg_base"],
                            padx=PAD["xl"], pady=PAD["lg"])
            card.pack()
            for label, value in details:
                row = tk.Frame(card, bg=COLORS["bg_base"])
                row.pack(fill="x", pady=2)
                tk.Label(row, text=label, font=FONTS["body_bold"],
                         fg=COLORS["text_secondary"],
                         bg=COLORS["bg_base"],
                         width=10, anchor="e").pack(side="left")
                tk.Label(row, text=value, font=FONTS["mono"],
                         fg=COLORS["text_primary"],
                         bg=COLORS["bg_base"]).pack(
                             side="left", padx=(PAD["sm"], 0))

            btn = tk.Button(receipt, text="Done - Next Voter",
                            font=FONTS["button_lg"],
                            bg=COLORS["accent"], fg="#FFFFFF",
                            relief="flat", cursor="hand2",
                            width=22, pady=10,
                            command=self._done)
            btn.pack(pady=PAD["xl"])

        def _done(self):
            self.app.reset_for_next_voter()
