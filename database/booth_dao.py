from datetime import datetime


class BoothDAO:
    def __init__(self, db):
        self.db = db

    def create_booth(self, booth_id, booth_name, location=""):
        self.db.execute(
            """INSERT INTO booths (booth_id, booth_name, location, is_active, created_at)
               VALUES (?, ?, ?, 1, ?)""",
            (booth_id, booth_name, location, datetime.now().isoformat())
        )

    def booth_exists(self, booth_id):
        row = self.db.fetch_one(
            "SELECT 1 FROM booths WHERE booth_id = ?", (booth_id,)
        )
        return row is not None

    def get_booth(self, booth_id):
        return self.db.fetch_one(
            "SELECT * FROM booths WHERE booth_id = ?", (booth_id,)
        )

    def get_all_active_booths(self):
        return self.db.fetch_all(
            "SELECT * FROM booths WHERE is_active = 1 ORDER BY booth_id"
        )

    def get_all_booths(self):
        return self.db.fetch_all(
            "SELECT * FROM booths ORDER BY booth_id"
        )

    def get_booth_count(self):
        row = self.db.fetch_one("SELECT COUNT(*) as count FROM booths WHERE is_active = 1")
        return row["count"] if row else 0

    def deactivate_booth(self, booth_id):
        self.db.execute(
            "UPDATE booths SET is_active = 0 WHERE booth_id = ?",
            (booth_id,)
        )
