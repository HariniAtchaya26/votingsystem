class AuditDAO:
    def __init__(self, db):
        self.db = db

    def create_log(self, event_type, booth_id, voter_id=None,
                   device_id=None, details=None, timestamp=None,
                   log_hash="", prev_log_hash=None):
        cursor = self.db.execute(
            """INSERT INTO audit_logs
               (event_type, voter_id, booth_id, device_id, details,
                timestamp, log_hash, prev_log_hash)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (event_type, voter_id, booth_id, device_id, details,
             timestamp, log_hash, prev_log_hash)
        )
        return cursor.lastrowid

    def get_last_log(self):
        return self.db.fetch_one(
            "SELECT * FROM audit_logs ORDER BY log_id DESC LIMIT 1"
        )

    def get_all_logs(self):
        return self.db.fetch_all(
            "SELECT * FROM audit_logs ORDER BY log_id ASC"
        )
