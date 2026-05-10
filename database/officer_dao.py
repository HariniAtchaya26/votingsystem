from datetime import datetime
from security.hashing import sha256_hash


class OfficerDAO:
    def __init__(self, db):
        self.db = db

    def create_officer(self, username, password, full_name, role):
        password_hash = sha256_hash(password)
        self.db.execute(
            """INSERT INTO officers (username, password_hash, full_name, role, created_at)
               VALUES (?, ?, ?, ?, ?)""",
            (username, password_hash, full_name, role, datetime.now().isoformat())
        )

    def authenticate(self, username, password):
        password_hash = sha256_hash(password)
        row = self.db.fetch_one(
            """SELECT * FROM officers
               WHERE username = ? AND password_hash = ? AND is_active = 1""",
            (username, password_hash)
        )
        if row:
            return dict(row)
        return None

    def get_officer(self, officer_id):
        row = self.db.fetch_one(
            "SELECT * FROM officers WHERE officer_id = ?", (officer_id,))
        return dict(row) if row else None

    def get_all_officers(self):
        return self.db.fetch_all(
            "SELECT * FROM officers ORDER BY officer_id")

    def officer_exists(self, username):
        row = self.db.fetch_one(
            "SELECT 1 FROM officers WHERE username = ?", (username,))
        return row is not None
