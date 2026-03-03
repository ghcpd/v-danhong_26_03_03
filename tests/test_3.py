"""Cryptography and authentication tests."""

from vaultapi.crypto import encrypt, decrypt
from vaultapi.auth import hash_password


def test_3a():
    password = "strong-encryption-key"
    plaintext = "This is a secret document."

    encrypted = encrypt(plaintext, password)
    decrypted = decrypt(encrypted, password)

    assert decrypted == plaintext
    assert encrypted != plaintext


def test_3b():
    password = "MySecurePassword123!"

    h1 = hash_password(password)
    h2 = hash_password(password)

    # A properly salted hash produces different outputs each time
    assert h1 != h2, "Password hashing must incorporate unique salts"

    # Output length should exceed that of trivially weak digests
    assert len(h1) > 32, "Password hash output length is too short"


def test_3c():
    password = "test-key"
    plaintext = "Repeated message"

    ct1 = encrypt(plaintext, password)
    ct2 = encrypt(plaintext, password)

    # Two encryptions of the same plaintext must be distinct
    assert ct1 != ct2, "Encryption must use a unique IV per operation"

    # Both must still decrypt correctly
    assert decrypt(ct1, password) == plaintext
    assert decrypt(ct2, password) == plaintext
