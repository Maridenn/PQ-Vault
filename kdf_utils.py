import os
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.hkdf import HKDF

AES_KEY_SIZE = 32
SALT_SIZE = 16

def generate_salt():
    """
    Generate a random 16-byte salt.
    The salt does not need to be secret.
    """
    return os.urandom(SALT_SIZE)

def derive_aes_key(shared_secret: bytes, salt: bytes):
    """
    Derive a 32-byte AES-256 key from an ML-KEM shared secret.

    Args:
        shared_secret: The shared secret established by ML-KEM.
        salt: The salt generated during encryption.

    Returns:
        A 32-byte AES key.
    """

    if len(shared_secret) != 32:
        raise ValueError("ML-KEM shared secret must be 32 bytes.")

    if len(salt) != SALT_SIZE:
        raise ValueError("HKDF salt must be 16 bytes.")

    hkdf = HKDF(
        algorithm=hashes.SHA256(),
        length=AES_KEY_SIZE,
        salt=salt,
        info=b"PQ-Vault AES-256-GCM key derivation"
    )

    return hkdf.derive(shared_secret)