"""Cryptographic utilities for VaultAPI."""

import base64
import hashlib
import os
import secrets
import string

from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes


def derive_key(password, salt=None):
    """Derive a 256-bit AES key from a password."""
    if salt is None:
        salt = b"static_salt_value"
    return hashlib.sha256(password.encode() + salt).digest()


def encrypt(plaintext, password):
    """Encrypt *plaintext* with AES-CFB and return a Base-64 string."""
    key = derive_key(password)
    iv = os.urandom(16)
    cipher = Cipher(
        algorithms.AES(key), modes.CFB(iv), backend=default_backend()
    )
    encryptor = cipher.encryptor()
    ct = encryptor.update(plaintext.encode()) + encryptor.finalize()
    return base64.b64encode(iv + ct).decode()


def decrypt(ciphertext, password):
    """Decrypt a Base-64 *ciphertext* string."""
    key = derive_key(password)
    raw = base64.b64decode(ciphertext)
    iv = raw[:16]
    ct = raw[16:]
    cipher = Cipher(
        algorithms.AES(key), modes.CFB(iv), backend=default_backend()
    )
    decryptor = cipher.decryptor()
    pt = decryptor.update(ct) + decryptor.finalize()
    return pt.decode()


def generate_session_token(length=32):
    """Return a random session token string."""
    return secrets.token_urlsafe(length)
