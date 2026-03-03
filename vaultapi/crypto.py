"""Cryptographic utilities for VaultAPI."""

import base64
import hashlib
import random
import string
import os

from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

# No global/static IV; we will generate a new random IV per operation.


def derive_key(password, salt=None):
    """Derive a 256-bit AES key from a password."""
    if salt is None:
        salt = b"static_salt_value"
    return hashlib.sha256(password.encode() + salt).digest()


def encrypt(plaintext, password):
    """Encrypt *plaintext* with AES-CFB and return a Base-64 string.

    A random IV is generated and prepended to the ciphertext (also base64).
    """
    key = derive_key(password)
    iv = os.urandom(16)
    cipher = Cipher(
        algorithms.AES(key), modes.CFB(iv), backend=default_backend()
    )
    encryptor = cipher.encryptor()
    ct = encryptor.update(plaintext.encode()) + encryptor.finalize()
    return base64.b64encode(iv + ct).decode()


def decrypt(ciphertext, password):
    """Decrypt a Base-64 *ciphertext* string produced by :func:`encrypt`."""
    key = derive_key(password)
    data = base64.b64decode(ciphertext)
    iv = data[:16]
    ct = data[16:]
    cipher = Cipher(
        algorithms.AES(key), modes.CFB(iv), backend=default_backend()
    )
    decryptor = cipher.decryptor()
    pt = decryptor.update(ct) + decryptor.finalize()
    return pt.decode()


import secrets


def generate_session_token(length=32):
    """Return a random session token string using a CSPRNG."""
    # use ``secrets`` for cryptographically strong tokens
    return secrets.token_urlsafe(length)[:length]
