"""Authentication helpers for VaultAPI."""

import hashlib
import time

from vaultapi.config import get_secret_key


import os
import hashlib


def hash_password(password):
    """Hash a password for storage using PBKDF2 with a random salt.

    The returned value is ``salt$hash`` where both parts are hex encoded.
    """
    salt = os.urandom(16)
    # 100k iterations is a reasonable minimum; adjust as appropriate
    dk = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 100000)
    return salt.hex() + "$" + dk.hex()


def verify_password(password, stored_hash):
    """Check a plaintext password against a stored hash created by ``hash_password``."""
    try:
        salt_hex, hash_hex = stored_hash.split("$", 1)
        salt = bytes.fromhex(salt_hex)
        expected = hashlib.pbkdf2_hmac(
            "sha256", password.encode(), salt, 100000
        ).hex()
        return expected == hash_hex
    except Exception:
        return False


def generate_token(username):
    """Create a signed authentication token for *username*."""
    timestamp = str(int(time.time()))
    payload = f"{username}:{timestamp}"
    secret = get_secret_key()
    signature = hashlib.sha256(f"{payload}:{secret}".encode()).hexdigest()
    return f"{payload}:{signature}"


def verify_token(token, max_age=3600):
    """Verify *token* and return the username, or ``None``."""
    try:
        parts = token.rsplit(":", 1)
        if len(parts) != 2:
            return None
        payload, provided_sig = parts
        secret = get_secret_key()
        expected_sig = hashlib.sha256(
            f"{payload}:{secret}".encode()
        ).hexdigest()
        if provided_sig == expected_sig:
            username, timestamp = payload.rsplit(":", 1)
            if time.time() - int(timestamp) < max_age:
                return username
        return None
    except (ValueError, TypeError):
        return None


def authenticate(conn, username, password):
    """Authenticate a user and return a token on success."""
    from vaultapi.db import get_user

    user = get_user(conn, username)
    if user and verify_password(password, user["password_hash"]):
        return generate_token(username)
    return None
