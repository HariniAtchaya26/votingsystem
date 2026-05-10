class VoteDAO:
    def __init__(self, db):
        self.db = db

    def create_vote(self, vote_id, voter_id, candidate_id, vote_hash,
                    booth_id, timestamp, block_index=None):
        self.db.execute(
            """INSERT INTO votes
               (vote_id, voter_id, candidate_id, vote_hash, booth_id, timestamp, block_index)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (vote_id, voter_id, candidate_id, vote_hash, booth_id,
             timestamp, block_index)
        )

    def get_vote_by_voter(self, voter_id):
        return self.db.fetch_one(
            "SELECT * FROM votes WHERE voter_id = ?", (voter_id,)
        )

    def get_vote_count(self):
        row = self.db.fetch_one("SELECT COUNT(*) as count FROM votes")
        return row["count"] if row else 0

    def get_results(self):
        return self.db.fetch_all(
            """SELECT c.candidate_id, c.name, c.party, c.is_nota,
                      COUNT(v.vote_id) as vote_count
               FROM candidates c
               LEFT JOIN votes v ON c.candidate_id = v.candidate_id
               GROUP BY c.candidate_id
               ORDER BY vote_count DESC"""
        )
