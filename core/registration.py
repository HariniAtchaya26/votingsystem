import numpy as np
from database.voter_dao import VoterDAO
from security.hashing import hash_registration
from config.constants import (MIN_VOTER_AGE, MAX_VOTER_AGE, VOTER_ID_MIN_LENGTH,
                              PHONE_MIN_LENGTH, PHONE_MAX_LENGTH)


class RegistrationService:
    def __init__(self, db, crypto, face_encoder=None, r307_sensor=None):
        self.db = db
        self.crypto = crypto
        self.voter_dao = VoterDAO(db)
        self._face_encoder = face_encoder
        self._r307 = r307_sensor

    def register_voter(self, voter_id, name, age, phone, address, booth_id,
                       face_photo, face_encoding, fingerprint_data):
        # Check duplicate voter ID
        if self.voter_dao.voter_exists(voter_id):
            return {"success": False, "error": "Voter ID already registered."}

        # Validate
        error = self._validate(voter_id, name, age, phone, address)
        if error:
            return {"success": False, "error": error}

        # Check duplicate face
        dup = self._check_duplicate_face(face_encoding)
        if dup:
            return {"success": False,
                    "error": f"Face already registered under Voter ID: {dup}"}

        # Check duplicate fingerprint
        dup = self._check_duplicate_fingerprint(fingerprint_data)
        if dup:
            return {"success": False,
                    "error": f"Fingerprint already registered under Voter ID: {dup}"}

        # Encrypt biometrics
        face_bytes = face_encoding.tobytes()
        encrypted_face = self.crypto.encrypt(face_bytes)

        fp_bytes = fingerprint_data.to_bytes()
        encrypted_fp = self.crypto.encrypt(fp_bytes)

        # Generate registration hash
        reg_hash = hash_registration(voter_id, name, age, phone, address)

        # Store
        self.voter_dao.create_voter(
            voter_id, name, age, phone, address, booth_id,
            face_photo, encrypted_face, encrypted_fp, reg_hash
        )

        return {"success": True}

    def _check_duplicate_face(self, new_encoding):
        """Compare new face against all registered faces. Returns voter_id if duplicate."""
        if self._face_encoder is None:
            return None

        all_voters = self.voter_dao.get_all_voters()
        for voter in all_voters:
            try:
                stored_bytes = self.crypto.decrypt(voter["face_encoding"])
                stored_encoding = np.frombuffer(stored_bytes, dtype=np.float64)
                similarity = self._face_encoder.compare_faces(
                    stored_encoding, new_encoding)
                if self._face_encoder.meets_threshold(similarity):
                    print(f"[REG] Duplicate face: {voter['voter_id']} "
                          f"(similarity={similarity:.3f})")
                    return voter["voter_id"]
            except Exception:
                continue
        return None

    def _check_duplicate_fingerprint(self, new_fp_data):
        """Check if fingerprint template already exists. Returns voter_id if duplicate."""
        if not new_fp_data.is_r307 or new_fp_data.template_position is None:
            return None

        # Check all voters for matching template position
        all_voters = self.voter_dao.get_all_voters()
        for voter in all_voters:
            try:
                stored_bytes = self.crypto.decrypt(voter["fingerprint_data"])
                from biometrics.fingerprint_capture import FingerprintData
                stored_fp = FingerprintData.from_bytes(stored_bytes)
                if (stored_fp.template_position is not None and
                        stored_fp.template_position == new_fp_data.template_position):
                    # Same template slot — shouldn't happen, but catch it
                    return voter["voter_id"]
            except Exception:
                continue

        # Also use sensor search to check if finger was already enrolled
        if self._r307 and self._r307.is_connected():
            # The finger was just enrolled, so search would find it.
            # Instead, check if the template position was already in use
            # before this enrollment. This is handled by the DB check above.
            pass

        return None

    def _validate(self, voter_id, name, age, phone, address):
        if not voter_id or len(voter_id) < VOTER_ID_MIN_LENGTH:
            return f"Voter ID must be at least {VOTER_ID_MIN_LENGTH} characters."
        if not name:
            return "Name is required."
        if age < MIN_VOTER_AGE:
            return f"Voter must be at least {MIN_VOTER_AGE} years old."
        if age > MAX_VOTER_AGE:
            return f"Age cannot exceed {MAX_VOTER_AGE}."
        if not phone or not phone.isdigit():
            return "Phone must contain only digits."
        if len(phone) < PHONE_MIN_LENGTH:
            return f"Phone must be at least {PHONE_MIN_LENGTH} digits."
        if len(phone) > PHONE_MAX_LENGTH:
            return f"Phone cannot exceed {PHONE_MAX_LENGTH} digits."
        if not address:
            return "Address is required."
        return None
