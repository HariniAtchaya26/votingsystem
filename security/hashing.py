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
        "address": address
    }, sort_keys=True)
    return sha256_hash(payload)


def hash_vote(voter_id, candidate_id, booth_id, timestamp):
    payload = json.dumps({
        "voter_id": voter_id,
        "candidate_id": candidate_id,
        "booth_id": booth_id,
        "timestamp": timestamp
    }, sort_keys=True)
    return sha256_hash(payload)
