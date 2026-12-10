from pathlib import Path
from cryptography.hazmat.primitives.asymmetric import mlkem
from cryptography.hazmat.primitives.serialization import (
    Encoding,
    PublicFormat,
    PrivateFormat,
    NoEncryption,
    load_pem_public_key,
    load_pem_private_key
)

def generate_mlkem_keys():
    """Generate an ML-KEM-768 key pair."""

    private_key = mlkem.MLKEM768PrivateKey.generate()
    public_key = private_key.public_key()

    return private_key, public_key

def encapsulate_secret(public_key):
    """Generate a shared secret and encapsulation ciphertext."""

    shared_secret, ciphertext = public_key.encapsulate()

    return shared_secret, ciphertext

def decapsulate_secret(private_key, ciphertext):
    """Recover the shared secret."""

    return private_key.decapsulate(ciphertext)

def save_mlkem_keys(private_key, public_key, key_directory="keys"):
    """
    Save the public and private keys in PEM format.

    The private key is stored unencrypted for this learning version.
    Protect the keys directory and never commit the private key.
    """

    key_directory = Path(key_directory)
    key_directory.mkdir(parents=True, exist_ok=True)

    public_path = key_directory / "public_key.pem"
    private_path = key_directory / "private_key.pem"

    public_pem = public_key.public_bytes(
        Encoding.PEM,
        PublicFormat.SubjectPublicKeyInfo
    )

    private_pem = private_key.private_bytes(
        Encoding.PEM,
        PrivateFormat.PKCS8,
        NoEncryption()
    )

    #save the public key
    public_path.write_bytes(public_pem)

    #save the private key
    private_path.write_bytes(private_pem)

    return public_path, private_path

def load_public_key(public_path="keys/public_key.pem"):
    """Load an ML-KEM public key from a PEM file."""

    public_pem = Path(public_path).read_bytes()

    return load_pem_public_key(public_pem)

def load_private_key(private_path="keys/private_key.pem"):
    """Load an ML-KEM private key from a PEM file."""

    private_pem = Path(private_path).read_bytes()

    return load_pem_private_key(
        private_pem,
        password=None
    )