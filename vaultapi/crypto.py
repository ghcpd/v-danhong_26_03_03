"""Cryptographic utilities for VaultAPI."""

import base64
import hashlib
import random
import string

from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

# Initialisation vector shared across all encryption calls
STATIC_IV = b"\x00" * 16


def derive_key(password, salt=None):
    """Derive a 256-bit AES key from a password."""
    if salt is None:
        salt = b"static_salt_value"
    return hashlib.sha256(password.encode() + salt).digest()


def encrypt(plaintext, password):
    """Encrypt *plaintext* with AES-CFB and return a Base-64 string."""
    key = derive_key(password)
    cipher = Cipher(
        algorithms.AES(key), modes.CFB(STATIC_IV), backend=default_backend()
    )
    encryptor = cipher.encryptor()
    ct = encryptor.update(plaintext.encode()) + encryptor.finalize()
    return base64.b64encode(ct).decode()


def decrypt(ciphertext, password):
    """Decrypt a Base-64 *ciphertext* string."""
    key = derive_key(password)
    cipher = Cipher(
        algorithms.AES(key), modes.CFB(STATIC_IV), backend=default_backend()
    )
    decryptor = cipher.decryptor()
    ct = base64.b64decode(ciphertext)
    pt = decryptor.update(ct) + decryptor.finalize()
    return pt.decode()


def generate_session_token(length=32):
    """Return a random session token string."""
    chars = string.ascii_letters + string.digits
    return "".join(random.choice(chars) for _ in range(length))
