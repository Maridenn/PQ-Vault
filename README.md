# PQ-Vault
### Hybrid post-quantum file encryption

![Python](https://img.shields.io/badge/Python-3.12%2B-3776AB?style=flat-square&logo=python&logoColor=white)
![Cryptography](https://img.shields.io/badge/Cryptography-AES--256--GCM-2563EB?style=flat-square)
![PQC](https://img.shields.io/badge/Post--Quantum-ML--KEM--768-7C3AED?style=flat-square)
![Standard](https://img.shields.io/badge/NIST-FIPS%20203-0F766E?style=flat-square)
![Status](https://img.shields.io/badge/Status-In%20Development-E5A000?style=flat-square)

---

## Project Overview

The advancement of quantum computing introduces new challenges to modern cryptography. Public-key algorithms such as RSA and Elliptic Curve Cryptography (ECC) are vulnerable to sufficiently capable quantum computers.

One emerging concern is known as **Harvest Now, Decrypt Later (HNDL)**, where attackers collect encrypted information today with the intention of decrypting it when quantum technology becomes powerful enough.

**PQ-Vault** is a Python-based file encryption application designed to explore this threat through hybrid post-quantum file encryption.

It combines:

- **ML-KEM-768 (FIPS 203):** A NIST-standardized post-quantum key encapsulation mechanism.
- **AES-256-GCM:** An authenticated symmetric encryption algorithm for protecting file contents.
- **HKDF-SHA256:** A key derivation function used to derive an AES encryption key from the ML-KEM shared secret.

The objective is to create a simple file vault that allows users to generate cryptographic keys, encrypt files for intended recipients, and recover encrypted files through a graphical interface.

## Cryptographic Architecture

PQ-Vault separates key establishment from file encryption. Each algorithm has a specific responsibility.

| Component | Algorithm | Responsibility |
|---|---|---|
| Key Encapsulation | ML-KEM-768 | Establishes a shared secret |
| Key Derivation | HKDF-SHA256 | Derives a 256-bit encryption key |
| File Encryption | AES-256-GCM | Encrypts and authenticates file contents |
| Output Format | `.pq` | Stores the encrypted file and required metadata |

### Encryption Process

1. The recipient generates an ML-KEM-768 public/private key pair.
2. The sender obtains the recipient's public key.
3. The sender uses the recipient's public key to encapsulate a shared secret.
4. ML-KEM produces a shared secret and an encapsulation ciphertext.
5. HKDF-SHA256 derives a 256-bit AES encryption key from the shared secret.
6. AES-256-GCM encrypts the original file.
7. The application combines the ML-KEM ciphertext, nonce, and authenticated encrypted payload into a `.pq` file.

### Decryption Process

1. The recipient opens the `.pq` encrypted file.
2. The application extracts the ML-KEM ciphertext and AES-GCM nonce.
3. The recipient's private key decapsulates the ML-KEM ciphertext to recover the shared secret.
4. HKDF-SHA256 derives the same AES encryption key.
5. AES-256-GCM verifies the authentication tag and decrypts the file.
6. The original file is recovered if authentication succeeds.

## Encrypted File Format

PQ-Vault uses a custom `.pq` file format to combine the information required for decryption.

The proposed initial format is:

```text
+--------------------------------------+
| Magic Bytes: PQVAULT (7 bytes)       |
+--------------------------------------+
| Format Version (1 byte)              |
+--------------------------------------+
| HKDF Salt (16 bytes)                 |
+--------------------------------------+
| ML-KEM-768 Ciphertext (1088 bytes)   |
+--------------------------------------+
| AES-GCM Nonce (12 bytes)             |
+--------------------------------------+
| AES-GCM Encrypted Payload            |
| (Ciphertext + Authentication Tag)   |
+--------------------------------------+
```

The file header (magic bytes, version, salt, and ML-KEM ciphertext) is also authenticated as AES-GCM associated data.

The authentication tag is included in the encrypted payload produced by the cryptographic library. The AES secret key is not stored in the `.pq` file.

## Project Features

| Feature | Description | Status |
|---|---|---|
| Key Generation | Generate ML-KEM-768 public/private keys | Implemented in development code |
| Key Storage | Save and load ML-KEM keys | Implemented |
| File Encryption | Encrypt files using AES-256-GCM | Implemented in development code |
| File Decryption | Recover encrypted files using the private key | Implemented in development code |
| Hybrid Key Establishment | Combine ML-KEM with HKDF and AES | Implemented |
| `.pq` File Format | Store encryption metadata and payload | Implemented |
| Error Handling | Handle invalid keys and corrupted files | In development |
| Security Testing | Test tampering and incorrect-key scenarios | In development |
| Graphical Interface | Perform encryption and decryption through Tkinter | In development |
| File Selection | Browse for input and output files | In development |
| Key Management | Generate and manage the user's own keys | In development |
| Contact Management | Import and manage recipients' public keys | Planned |
| Public-Key Fingerprints | Calculate and compare SHA-256 public-key fingerprints | Planned |

## Graphical User Interface

**PQ-Vault** uses Python's Tkinter library to provide a desktop graphical interface.

The GUI is the primary way users interact with the application. It is designed to make file encryption, decryption, and key management accessible without requiring users to enter commands in a terminal.

### Planned GUI Features

- **My Keys:** Generate and manage the user's own ML-KEM-768 key pair.
- **Manage Contacts:** Import and manage other people's public keys.
- **Public-Key Fingerprints:** Calculate SHA-256 fingerprints to help users verify public keys through a trusted, separate communication channel.
- **Encrypt File:** Select a file and choose a verified recipient.
- **Decrypt File:** Select an encrypted `.pq` file and recover it using the user's private key.
- **Status Messages:** Display success or error messages after operations.
- **File Browser:** Use operating system file selection dialogs.

### Key Generation and Protection

PQ-Vault is designed to prevent accidental replacement of existing cryptographic keys.

The key-generation workflow follows these rules:

1. When no key pair exists, the user can generate a new ML-KEM-768 key pair.
2. When a key pair already exists, selecting Generate Keys displays a message explaining that keys already exist.
3. The application does not automatically overwrite an existing key pair.
4. A separate Regenerate Keys option allows intentional key replacement after a warning and explicit confirmation.
5. Previous key pairs should be preserved so users can still decrypt files encrypted using their older public keys.

**Important:** Losing a private key may result in permanent loss of access to files encrypted using its matching public key. Users should keep secure backups of their private keys.

### Running the GUI

After installing the project dependencies, run:

```bash
python gui.py
```

The PQ-Vault desktop window will open.

### Basic Usage

1. Open PQ-Vault using the graphical interface.
2. Generate your own cryptographic key pair if one does not already exist.
3. Import a recipient's public key when you want to send them an encrypted file.
4. Verify the recipient's public-key fingerprint through a trusted, separate communication channel.
5. Select Encrypt File and choose the intended recipient.
6. Choose the destination for the encrypted `.pq` file.
7. Share the encrypted file with the recipient.
8. The recipient selects Decrypt File and uses their matching private key to recover the original file.

**Note:** Public keys can be shared, but private keys must remain secret. A public-key fingerprint comparison helps verify that an imported public key belongs to the intended recipient only when the comparison takes place through a trusted, independent channel.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.12+ | Main programming language |
| Tkinter | Graphical user interface |
| cryptography | AES-256-GCM and HKDF-SHA256 |
| ML-KEM implementation | Post-quantum key encapsulation |
| Git | Version control |
| GitHub | Source code hosting and project documentation |

## Project Structure

The planned repository structure is:

```text
PQ-Vault/
│
├── gui.py                  # Main graphical interface
│
├── crypto_utils.py         # AES-256-GCM operations
├── mlkem_utils.py          # ML-KEM key generation and storage
├── kdf_utils.py            # HKDF-SHA256 key derivation
├── vault.py                # File encryption and decryption
├── key_manager.py          # Key and contact management
│
├── keys/
│   ├── my_keys/             # User's own public/private keys
│   └── contacts/
│       ├── contacts.json    # Contact information
│       └── public_keys/     # Imported public keys
│
├── encrypted/               # Encrypted .pq files
├── decrypted/               # Recovered files
│
├── tests/                   # Testing and validation
│
├── requirements.txt         # Project dependencies
├── README.md                # Project documentation
├── .gitignore               # Excluded files
│
└── docs/                    # Project documentation and report
```

## Installation

### Prerequisites

- Python 3.12 or newer
- Git
- pip (Python package manager)

### 1. Clone the repository

```bash
git clone https://github.com/Maridenn/PQ-Vault.git

cd PQ-Vault
```

### 2. Create a virtual environment

**Windows:**

```bash
python -m venv .venv

.venv\Scripts\activate
```

**Linux / macOS:**

```bash
python3 -m venv .venv

source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

## Usage

PQ-Vault is designed to be operated through its graphical interface.

Launch the application from the project directory:

```bash
python gui.py
```

Use the available GUI features to generate keys, manage contacts, encrypt files, and decrypt received files.

## Limitations

PQ-Vault is an educational cryptography project and prototype, not a production-ready file security product.

Important considerations include:

- The project uses established cryptographic algorithms through the Python cryptography library.
- AES-GCM requires a unique nonce for each encryption under the same key.
- AES-GCM authentication helps detect modified encrypted data.
- Private keys are currently stored locally as unencrypted PEM files.
- The application does not yet provide password-protected private-key storage.
- Users must protect their private keys and avoid uploading them to public repositories.
- Public-key fingerprints require independent verification through a trusted channel; a fingerprint alone does not establish identity.
- Python does not guarantee secure erasure of secret data from memory.
- The initial implementation focuses on local file encryption and does not provide network-based key exchange.
- The initial file format is designed for one recipient per encrypted `.pq` file.
- Large files are currently read into memory rather than processed using streaming encryption.

## Future Improvements

Possible extensions beyond the initial project scope include:

- Password-protected private-key storage.
- Digital signatures for stronger sender authentication.
- Public Key Infrastructure (PKI) and certificate-based identity verification.
- Multi-recipient encryption.
- Improved encrypted-file history and storage management.
- Packaging the GUI into standalone executables for easier distribution.
- Performance benchmarking against traditional key-establishment approaches.
- Integration with network-based file transfer.
- Additional post-quantum cryptographic experimentation.

## References

1. NIST. (2024). FIPS 203: Module-Lattice-Based Key-Encapsulation Mechanism Standard (ML-KEM).  
   https://csrc.nist.gov/pubs/fips/203/final
2. NIST. (2001). FIPS 197: Advanced Encryption Standard (AES).  
   https://csrc.nist.gov/pubs/fips/197/final
3. NIST. (2010). SP 800-56C Rev. 2: Recommendation for Key-Derivation Methods in Key-Establishment Schemes.  
   https://csrc.nist.gov/pubs/sp/800/56/c/r2/final
4. Python Cryptographic Authority. Cryptography Documentation.  
   https://cryptography.io/
5. Python Software Foundation. Tkinter — Python Interface to Tcl/Tk.  
   https://docs.python.org/3/library/tkinter.html