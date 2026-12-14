from pathlib import Path

from mlkem_utils import encapsulate_secret, decapsulate_secret
from kdf_utils import generate_salt, derive_aes_key
from crypto_utils import encrypt_data, decrypt_data


#PQ-vault file format information
MAGIC = b"PQVAULT"
VERSION = b"\x01"

SALT_SIZE = 16
KEM_CIPHERTEXT_SIZE = 1088
NONCE_SIZE = 12
FILENAME_LENGTH_SIZE = 2
TAG_SIZE = 16

def validate_filename(filename):
    """Ensure the filename is safe to use."""
    if (
        not filename
        or filename in (".", "..")
        or "/" in filename
        or "\\" in filename
        or "\x00" in filename
    ):
        raise ValueError("Invalid filename in PQ-Vault file.")

    return filename

def get_original_filename(input_path):
    """Read the original filename stored in a PQ-Vault file."""

    encrypted_file = Path(input_path).read_bytes()

    minimum_size = (
        len(MAGIC)
        + len(VERSION)
        + SALT_SIZE
        + FILENAME_LENGTH_SIZE
    )

    if len(encrypted_file) < minimum_size:
        raise ValueError("Invalid or incomplete PQ-Vault file.")

    if encrypted_file[:len(MAGIC)] != MAGIC:
        raise ValueError("This is not a valid PQ-Vault file.")

    version_start = len(MAGIC)
    version_end = version_start + len(VERSION)

    if encrypted_file[version_start:version_end] != VERSION:
        raise ValueError("Unsupported PQ-Vault file version.")

    length_start = version_end + SALT_SIZE
    length_end = length_start + FILENAME_LENGTH_SIZE

    filename_length = int.from_bytes(
        encrypted_file[length_start:length_end],
        "big"
    )

    filename_start = length_end
    filename_end = filename_start + filename_length

    if filename_length == 0 or filename_end > len(encrypted_file):
        raise ValueError("Invalid filename metadata.")

    try:
        filename = encrypted_file[filename_start:filename_end].decode("utf-8")
    except UnicodeDecodeError:
        raise ValueError("Invalid filename encoding.")

    return validate_filename(filename)

def encrypt_file(input_path, output_path, recipient_public_key):
    """Encrypt a file using ML-KEM-768, HKDF-SHA256 and AES-256-GCM."""

    input_path = Path(input_path)
    output_path = Path(output_path)

    if input_path.resolve() == output_path.resolve():
        raise ValueError("Input and output paths must be different.")

    #read original file as bytes
    plaintext = input_path.read_bytes()

    #store original filename
    filename = validate_filename(input_path.name)
    filename_bytes = filename.encode("utf-8")

    if len(filename_bytes) > 65535:
        raise ValueError("Filename is too long.")

    filename_length = len(filename_bytes).to_bytes(
        FILENAME_LENGTH_SIZE,
        "big"
    )

    #establish shared secret using ML-KEM
    shared_secret, kem_ciphertext = encapsulate_secret(
        recipient_public_key
    )

    #generate salt and derive AES key
    salt = generate_salt()
    aes_key = derive_aes_key(shared_secret, salt)

    #build authenticated header
    header = (
        MAGIC
        + VERSION
        + salt
        + filename_length
        + filename_bytes
        + kem_ciphertext
    )

    #encrypt original file contents
    nonce, ciphertext = encrypt_data(
        plaintext,
        aes_key,
        associated_data=header
    )

    #combine all components
    encrypted_file = header + nonce + ciphertext

    output_path.write_bytes(encrypted_file)

    return output_path

def decrypt_file(input_path, output_path, recipient_private_key):
    """Decrypt a PQ-Vault encrypted file."""

    input_path = Path(input_path)
    output_path = Path(output_path)

    if input_path.resolve() == output_path.resolve():
        raise ValueError("Input and output paths must be different.")

    #read encrypted file
    encrypted_file = input_path.read_bytes()

    #check minimum file size
    minimum_size = (
        len(MAGIC)
        + len(VERSION)
        + SALT_SIZE
        + FILENAME_LENGTH_SIZE
        + KEM_CIPHERTEXT_SIZE
        + NONCE_SIZE
        + TAG_SIZE
    )

    if len(encrypted_file) < minimum_size:
        raise ValueError("Invalid or incomplete PQ-Vault file.")

    #check file identifier
    if encrypted_file[:len(MAGIC)] != MAGIC:
        raise ValueError("This is not a valid PQ-Vault file.")

    #check version
    version_start = len(MAGIC)
    version_end = version_start + len(VERSION)

    if encrypted_file[version_start:version_end] != VERSION:
        raise ValueError("Unsupported PQ-Vault file version.")

    #extract salt
    salt_start = version_end
    salt_end = salt_start + SALT_SIZE
    salt = encrypted_file[salt_start:salt_end]

    #extract filename metadata
    length_start = salt_end
    length_end = length_start + FILENAME_LENGTH_SIZE

    filename_length = int.from_bytes(
        encrypted_file[length_start:length_end],
        "big"
    )

    filename_start = length_end
    filename_end = filename_start + filename_length

    if filename_length == 0 or filename_end > len(encrypted_file):
        raise ValueError("Invalid filename metadata.")

    try:
        filename = encrypted_file[filename_start:filename_end].decode("utf-8")
    except UnicodeDecodeError:
        raise ValueError("Invalid filename encoding.")

    validate_filename(filename)

    #extract ML-KEM ciphertext
    kem_start = filename_end
    kem_end = kem_start + KEM_CIPHERTEXT_SIZE
    kem_ciphertext = encrypted_file[kem_start:kem_end]

    #extract AES-GCM nonce
    nonce_end = kem_end + NONCE_SIZE
    nonce = encrypted_file[kem_end:nonce_end]

    #extract encrypted contents
    ciphertext = encrypted_file[nonce_end:]

    #entire header is authenticated
    header = encrypted_file[:kem_end]

    #recover shared secret
    shared_secret = decapsulate_secret(
        recipient_private_key,
        kem_ciphertext
    )

    #derive AES key
    aes_key = derive_aes_key(shared_secret, salt)

    #decrypt and authenticate
    plaintext = decrypt_data(
        nonce,
        ciphertext,
        aes_key,
        associated_data=header
    )

    #save only after authentication succeed
    output_path.write_bytes(plaintext)

    return output_path