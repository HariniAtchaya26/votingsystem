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

    def generate_voter_code(self):
        return "VC-" + secrets.token_hex(6).upper()

    def generate_vote_hash(self, vote_payload):
        payload_str = json.dumps(vote_payload, sort_keys=True)
        return self.hash_sha256(payload_str)
