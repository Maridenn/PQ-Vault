import os

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

AES_KEY_SIZE = 32
NONCE_SIZE = 12

def generate_test_key():
    """
    Generate a temporary AES-256 key for testing.

    In the final PQ-Vault design, this key will instead
    be derived from the ML-KEM shared secret using HKDF.
    """
    return AESGCM.generate_key(bit_length=256)

def encrypt_data(plaintext: bytes, key: bytes, associated_data=None):
    """
    Encrypt data using AES-256-GCM.
    Returns the nonce and ciphertext with authentication tag.
    """

    if len(key) != AES_KEY_SIZE:
        raise ValueError("AES-256 requires a 32-byte key.")

    nonce = os.urandom(NONCE_SIZE)
    aesgcm = AESGCM(key)

    ciphertext = aesgcm.encrypt(
        nonce,
        plaintext,
        associated_data
    )

    return nonce, ciphertext

def decrypt_data(nonce: bytes, ciphertext: bytes, key: bytes, associated_data=None):
    """
    Decrypt data and verify its authentication tag.
    """

    if len(key) != AES_KEY_SIZE:
        raise ValueError("AES-256 requires a 32-byte key.")

    if len(nonce) != NONCE_SIZE:
        raise ValueError("AES-GCM requires a 12-byte nonce.")

    aesgcm = AESGCM(key)

    plaintext = aesgcm.decrypt(
        nonce,
        ciphertext,
        associated_data
    )

    return plaintext