"""
Lightweight blockchain ledger for votes.

Persists to the existing `blockchain_blocks` table (already in schema).
Each block links to the previous via SHA-256 hash. Proof-of-work is a
small nonce search producing a hash prefixed with the difficulty chars.
"""
import hashlib
import json
from datetime import datetime

DIFFICULTY_PREFIX = "00"  # small PoW — keeps block creation fast
GENESIS_BOOTH = "SYSTEM"
GENESIS_VOTE_HASH = "GENESIS_BLOCK"


def _sha256(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _compute_hash(index, timestamp, vote_hash, prev_hash, booth_id, nonce):
    payload = json.dumps({
        "index": index,
        "timestamp": timestamp,
        "vote_hash": vote_hash,
        "prev_hash": prev_hash,
        "booth_id": booth_id,
        "nonce": nonce,
    }, sort_keys=True)
    return _sha256(payload)


class BlockchainLedger:
    def __init__(self, db):
        self.db = db

    # ── Initialization ──────────────────────────────────────

    def ensure_genesis(self):
        row = self.db.fetch_one(
            "SELECT 1 FROM blockchain_blocks WHERE block_index = 0")
        if row:
            return
        ts = datetime.now().isoformat()
        prev = "0" * 64
        nonce = 0
        block_hash = _compute_hash(0, ts, GENESIS_VOTE_HASH, prev,
                                   GENESIS_BOOTH, nonce)
        self.db.execute(
            """INSERT INTO blockchain_blocks
               (block_index, timestamp, vote_hash, prev_block_hash, nonce,
                booth_id, is_synced)
               VALUES (?, ?, ?, ?, ?, ?, 0)""",
            (0, ts, GENESIS_VOTE_HASH, prev, nonce, GENESIS_BOOTH)
        )

    # ── Block creation ──────────────────────────────────────

    def add_vote_block(self, vote_hash, booth_id):
        """Mine and append a new block for the given vote hash."""
        self.ensure_genesis()

        last = self.db.fetch_one(
            "SELECT * FROM blockchain_blocks ORDER BY block_index DESC LIMIT 1")
        prev_index = last["block_index"] if last else -1
        prev_hash = self._block_hash_from_row(last) if last else "0" * 64

        index = prev_index + 1
        ts = datetime.now().isoformat()

        nonce = 0
        while True:
            h = _compute_hash(index, ts, vote_hash, prev_hash, booth_id, nonce)
            if h.startswith(DIFFICULTY_PREFIX):
                break
            nonce += 1
            if nonce > 500000:  # safety cap
                break

        self.db.execute(
            """INSERT INTO blockchain_blocks
               (block_index, timestamp, vote_hash, prev_block_hash, nonce,
                booth_id, is_synced)
               VALUES (?, ?, ?, ?, ?, ?, 0)""",
            (index, ts, vote_hash, prev_hash, nonce, booth_id)
        )

        return {
            "index": index,
            "timestamp": ts,
            "vote_hash": vote_hash,
            "prev_hash": prev_hash,
            "hash": h,
            "nonce": nonce,
            "booth_id": booth_id,
        }

    # ── Queries ─────────────────────────────────────────────

    def get_all_blocks(self):
        rows = self.db.fetch_all(
            "SELECT * FROM blockchain_blocks ORDER BY block_index ASC")
        return [self._row_to_dict(r) for r in rows]

    def get_block(self, index):
        row = self.db.fetch_one(
            "SELECT * FROM blockchain_blocks WHERE block_index = ?", (index,))
        return self._row_to_dict(row) if row else None

    def get_block_count(self):
        row = self.db.fetch_one(
            "SELECT COUNT(*) as c FROM blockchain_blocks")
        return row["c"] if row else 0

    def verify_chain(self):
        """Walk the chain, check every prev_hash link. Returns (ok, bad_index)."""
        rows = self.db.fetch_all(
            "SELECT * FROM blockchain_blocks ORDER BY block_index ASC")
        prev_hash = "0" * 64
        for r in rows:
            expected = self._block_hash_from_row(r)
            if r["prev_block_hash"] != prev_hash:
                return (False, r["block_index"])
            prev_hash = expected
        return (True, -1)

    # ── Helpers ─────────────────────────────────────────────

    def _block_hash_from_row(self, row):
        return _compute_hash(
            row["block_index"], row["timestamp"], row["vote_hash"],
            row["prev_block_hash"], row["booth_id"], row["nonce"])

    def _row_to_dict(self, row):
        if row is None:
            return None
        return {
            "index": row["block_index"],
            "timestamp": row["timestamp"],
            "vote_hash": row["vote_hash"],
            "prev_hash": row["prev_block_hash"],
            "hash": self._block_hash_from_row(row),
            "nonce": row["nonce"],
            "booth_id": row["booth_id"],
        }
