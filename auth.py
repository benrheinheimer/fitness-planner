"""Simple username/password auth backed by a local JSON file.

Passwords are stored as PBKDF2-SHA256 hashes with a per-user salt. This is
plenty for a local single-machine app — do not reuse this for anything
internet-facing without further hardening.
"""

import hashlib
import json
import secrets
from datetime import datetime
from pathlib import Path

DATA_DIR = Path("data")
USERS_FILE = DATA_DIR / "users.json"

PBKDF2_ITERATIONS = 200_000


def _ensure() -> None:
    DATA_DIR.mkdir(exist_ok=True)
    if not USERS_FILE.exists():
        USERS_FILE.write_text("{}")


def _load() -> dict:
    _ensure()
    return json.loads(USERS_FILE.read_text() or "{}")


def _save(users: dict) -> None:
    _ensure()
    USERS_FILE.write_text(json.dumps(users, indent=2))


def _hash(password: str, salt: str) -> str:
    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        PBKDF2_ITERATIONS,
    ).hex()


def normalize_username(username: str) -> str:
    return username.lower().strip()


def user_exists(username: str) -> bool:
    return normalize_username(username) in _load()


def register(username: str, password: str) -> tuple[bool, str]:
    """Create a new account. Returns (ok, error_message)."""
    username = normalize_username(username)
    if not username:
        return False, "Username cannot be empty."
    if not username.replace("_", "").isalnum():
        return False, "Username can only contain letters, numbers, and underscores."
    if len(password) < 6:
        return False, "Password must be at least 6 characters."

    users = _load()
    if username in users:
        return False, "That username is already taken."

    salt = secrets.token_hex(16)
    users[username] = {
        "password_hash": _hash(password, salt),
        "salt": salt,
        "created_at": datetime.utcnow().isoformat(),
    }
    _save(users)
    return True, ""


def login(username: str, password: str) -> tuple[bool, str]:
    """Verify credentials. Returns (ok, error_message)."""
    username = normalize_username(username)
    users = _load()
    if username not in users:
        return False, "No account with that username."

    user = users[username]
    if _hash(password, user["salt"]) != user["password_hash"]:
        return False, "Incorrect password."
    return True, ""
