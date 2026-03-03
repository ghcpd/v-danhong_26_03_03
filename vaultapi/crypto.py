"""Cryptographic utilities for VaultAPI."""

import base64
import hashlib
import os
import secrets
import string

from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

def hash_password(password):
    """Hash a password using PBKDF2 with a unique salt."""
    salt = os.urandom(32)
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=100000,
        backend=default_backend()
    )
    key = kdf.derive(password.encode())
    # Return salt + hash so verification can extract the salt
    return base64.b64encode(salt + key).decode()


def verify_password(password, stored_hash):
    """Verify a password against a stored PBKDF2 hash."""
    try:
        stored_bytes = base64.b64decode(stored_hash)
        salt = stored_bytes[:32]
        stored_key = stored_bytes[32:]
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
            backend=default_backend()
        )
        key = kdf.derive(password.encode())
        return secrets.compare_digest(key, stored_key)
    except Exception:
        return False


def derive_key(password, salt):
    """Derive a 256-bit AES key from a password and salt."""
    return hashlib.sha256(password.encode() + salt).digest()


def encrypt(plaintext, password):
    """Encrypt *plaintext* with AES-CFB and return a Base-64 string.
    
    Uses a unique random IV per operation.
    """
    iv = os.urandom(16)
    key = derive_key(password, iv)
    cipher = Cipher(
        algorithms.AES(key), modes.CFB(iv), backend=default_backend()
    )
    encryptor = cipher.encryptor()
    ct = encryptor.update(plaintext.encode()) + encryptor.finalize()
    # Prepend IV to ciphertext so decryption can extract it
    return base64.b64encode(iv + ct).decode()


def decrypt(ciphertext, password):
    """Decrypt a Base-64 *ciphertext* string.
    
    Extracts the IV from the beginning of the ciphertext.
    """
    ct_bytes = base64.b64decode(ciphertext)
    iv = ct_bytes[:16]
    ct = ct_bytes[16:]
    key = derive_key(password, iv)
    cipher = Cipher(
        algorithms.AES(key), modes.CFB(iv), backend=default_backend()
    )
    decryptor = cipher.decryptor()
    pt = decryptor.update(ct) + decryptor.finalize()
    return pt.decode()


def generate_session_token(length=32):
    """Return a cryptographically secure random session token string."""
    chars = string.ascii_letters + string.digits
    return "".join(secrets.choice(chars) for _ in range(length))
