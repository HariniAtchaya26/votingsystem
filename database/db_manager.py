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
                FOREIGN KEY (candidate_id) REFERENCES candidates(candidate_id)
            );

            CREATE TABLE IF NOT EXISTS voting_sessions (
                session_id TEXT PRIMARY KEY,
                voter_id TEXT NOT NULL,
                token_hash TEXT NOT NULL,
                issued_at TEXT NOT NULL,
                expires_at TEXT NOT NULL,
                is_used INTEGER DEFAULT 0,
                booth_id TEXT NOT NULL,
                FOREIGN KEY (voter_id) REFERENCES voters(voter_id)
            );

            CREATE TABLE IF NOT EXISTS device_registry (
                device_id TEXT PRIMARY KEY,
                device_type TEXT CHECK(device_type IN ('laptop', 'mobile')),
                hardware_hash TEXT NOT NULL,
                booth_id TEXT NOT NULL,
                paired_device_id TEXT,
                public_key BLOB,
                is_authorized INTEGER DEFAULT 0,
                paired_at TEXT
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

            CREATE TABLE IF NOT EXISTS officers (
                officer_id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                full_name TEXT NOT NULL,
                role TEXT NOT NULL CHECK(role IN ('registration_officer', 'counting_officer')),
                is_active INTEGER DEFAULT 1,
                created_at TEXT NOT NULL
            );
        """)
        conn.commit()

        # Migrations for existing databases
        self._migrate_voters_table(conn)

    def _migrate_voters_table(self, conn):
        cursor = conn.cursor()
        cursor.execute("PRAGMA table_info(voters)")
        columns = [col[1] for col in cursor.fetchall()]

        needs_migration = ("voter_code" in columns or
                           "booth_id" not in columns or
                           "face_photo" not in columns)
        if not needs_migration:
            return

        cursor.execute("PRAGMA foreign_keys=OFF")
        cursor.executescript("""
            CREATE TABLE IF NOT EXISTS voters_backup (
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
            INSERT OR IGNORE INTO voters_backup
                (voter_id, name, age, phone, address, booth_id,
                 face_photo, face_encoding, fingerprint_data,
                 voting_status, is_eligible,
                 registered_at, registration_hash)
                SELECT voter_id, name, age, phone, address,
                       COALESCE(booth_id, ''), NULL,
                       face_encoding, fingerprint_data,
                       voting_status, is_eligible,
                       registered_at, registration_hash
                FROM voters;
            DROP TABLE voters;
            ALTER TABLE voters_backup RENAME TO voters;
        """)
        cursor.execute("PRAGMA foreign_keys=ON")
        conn.commit()

    def close(self):
        if self._connection:
            self._connection.close()
            self._connection = None
