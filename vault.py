from pathlib import Path
from mlkem_utils import (
    encapsulate_secret,
    decapsulate_secret
)

from kdf_utils import (
    generate_salt,
    derive_aes_key
)

from crypto_utils import (
    encrypt_data,
    decrypt_data
)


#PQ-Vault file format information
MAGIC = b"PQVAULT"
VERSION = b"\x01"

SALT_SIZE = 16
KEM_CIPHERTEXT_SIZE = 1088
NONCE_SIZE = 12

HEADER_SIZE = (
    len(MAGIC)
    + len(VERSION)
    + SALT_SIZE
    + KEM_CIPHERTEXT_SIZE
)

def encrypt_file(input_path, output_path, recipient_public_key):
    """
    Encrypt a file using ML-KEM-768, HKDF-SHA256,
    and AES-256-GCM.
    """

    input_path = Path(input_path)
    output_path = Path(output_path)

    if input_path.resolve() == output_path.resolve():
        raise ValueError("Input and output paths must be different.")

    #read the original file
    plaintext = input_path.read_bytes()

    #establish a shared secret using ML-KEM
    shared_secret, kem_ciphertext = encapsulate_secret(
        recipient_public_key
    )

    #generate a salt and derive the AES key
    salt = generate_salt()
    aes_key = derive_aes_key(shared_secret, salt)

    #build the authenticated file header
    header = (
        MAGIC
        + VERSION
        + salt
        + kem_ciphertext
    )

    #encrypt the original file contents
    nonce, ciphertext = encrypt_data(
        plaintext,
        aes_key,
        associated_data=header
    )

    #combine all components into the .pq file
    encrypted_file = header + nonce + ciphertext

    output_path.write_bytes(encrypted_file)

    return output_path

def decrypt_file(input_path, output_path, recipient_private_key):
    """
    Decrypt a PQ-Vault file using the recipient's private key.
    """

    input_path = Path(input_path)
    output_path = Path(output_path)

    if input_path.resolve() == output_path.resolve():
        raise ValueError("Input and output paths must be different.")

    #read the encrypted file
    encrypted_file = input_path.read_bytes()

    #check the minimum file size
    minimum_size = HEADER_SIZE + NONCE_SIZE + 16

    if len(encrypted_file) < minimum_size:
        raise ValueError("Invalid or incomplete PQ-Vault file.")

    #check the file identifier
    if encrypted_file[:len(MAGIC)] != MAGIC:
        raise ValueError("This is not a valid PQ-Vault file.")

    #check the format version
    version_start = len(MAGIC)
    version_end = version_start + len(VERSION)

    if encrypted_file[version_start:version_end] != VERSION:
        raise ValueError("Unsupported PQ-Vault file version.")

    #extract the salt
    salt_start = version_end
    salt_end = salt_start + SALT_SIZE
    salt = encrypted_file[salt_start:salt_end]

    #extract the ML-KEM ciphertext
    kem_start = salt_end
    kem_end = kem_start + KEM_CIPHERTEXT_SIZE
    kem_ciphertext = encrypted_file[kem_start:kem_end]

    #extract the AES-GCM nonce
    nonce_end = kem_end + NONCE_SIZE
    nonce = encrypted_file[kem_end:nonce_end]

    #everything remaining is encrypted data + authentication tag
    ciphertext = encrypted_file[nonce_end:]

    #header is authenticated during AES-GCM decryption
    header = encrypted_file[:kem_end]

    #recover the shared secret using ML-KEM
    shared_secret = decapsulate_secret(
        recipient_private_key,
        kem_ciphertext
    )

    #eerive the same AES key
    aes_key = derive_aes_key(shared_secret, salt)

    #decrypt and authenticate the file
    plaintext = decrypt_data(
        nonce,
        ciphertext,
        aes_key,
        associated_data=header
    )

    #save only after authentication succeeds
    output_path.write_bytes(plaintext)

    return output_path