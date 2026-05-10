from datetime import datetime


class VoterDAO:
    def __init__(self, db):
        self.db = db

    def create_voter(self, voter_id, name, age, phone, address, booth_id,
                     face_photo, face_encoding, fingerprint_data,
                     registration_hash):
        self.db.execute(
            """INSERT INTO voters
               (voter_id, name, age, phone, address, booth_id, face_photo,
                face_encoding, fingerprint_data, voting_status, is_eligible,
                registered_at, registration_hash)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'not_voted', 1, ?, ?)""",
            (voter_id, name, age, phone, address, booth_id, face_photo,
             face_encoding, fingerprint_data, datetime.now().isoformat(),
             registration_hash)
        )

    def get_voter(self, voter_id):
        return self.db.fetch_one(
            "SELECT * FROM voters WHERE voter_id = ?", (voter_id,)
        )

    def voter_exists(self, voter_id):
        row = self.db.fetch_one(
            "SELECT 1 FROM voters WHERE voter_id = ?", (voter_id,)
        )
        return row is not None

    def update_voting_status(self, voter_id, status):
        self.db.execute(
            "UPDATE voters SET voting_status = ? WHERE voter_id = ?",
            (status, voter_id)
        )

    def get_all_voters(self):
        return self.db.fetch_all("SELECT * FROM voters")

    def get_voter_count(self):
        row = self.db.fetch_one("SELECT COUNT(*) as count FROM voters")
        return row["count"] if row else 0

    def delete_voter(self, voter_id):
        self.db.execute(
            "DELETE FROM voters WHERE voter_id = ?", (voter_id,)
        )

    def get_next_voter_number(self):
        rows = self.db.fetch_all(
            "SELECT voter_id FROM voters WHERE voter_id LIKE 'V-%'")
        max_num = 0
        for row in rows:
            try:
                num = int(row["voter_id"].split("-")[1])
                max_num = max(max_num, num)
            except (ValueError, IndexError):
                continue
        return max_num + 1
