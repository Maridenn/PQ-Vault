 <div align="center">

<img src="https://t4.ftcdn.net/jpg/07/19/26/97/360_F_719269705_L0sglwWqLgB5qs8zM0X4geXGCimf57el.jpg" width="480" alt="PQ-Vault Banner"/>

# PQ-Vault
### Hybrid post-quantum file encryption

![Python](https://img.shields.io/badge/Python-3.12%2B-3776AB?style=flat-square&logo=python&logoColor=white)
![Cryptography](https://img.shields.io/badge/Cryptography-AES--256--GCM-2563EB?style=flat-square)
![PQC](https://img.shields.io/badge/Post--Quantum-ML--KEM--768-7C3AED?style=flat-square)
![Standard](https://img.shields.io/badge/NIST-FIPS%20203-0F766E?style=flat-square)
![Status](https://img.shields.io/badge/Status-In%20Development-E5A000?style=flat-square)

</div>

---

## Project Overview

The advancement of quantum computing introduces new challenges to modern cryptography. Public-key algorithms such as RSA and Elliptic Curve Cryptography (ECC) are vulnerable to sufficiently capable quantum computers.

One emerging concern is known as **Harvest Now, Decrypt Later (HNDL)**, where attackers collect encrypted information today with the intention of decrypting it when quantum technology becomes powerful enough.

**PQ-Vault** is a Python-based file encryption application designed to explore this threat through hybrid post-quantum file encryption.

It combines:

- **ML-KEM-768 (FIPS 203):** A NIST-standardized post-quantum key encapsulation mechanism.
- **AES-256-GCM:** An authenticated symmetric encryption algorithm for protecting file contents.
- **HKDF-SHA256:** A key derivation function used to derive an AES encryption key from the ML-KEM shared secret.

The objective is to create a file encryption application that allows users to generate cryptographic keys, encrypt files for intended recipients, and recover encrypted files using the corresponding private keys.

PQ-Vault provides a command-line interface (CLI) and a planned graphical user interface (GUI) to make these operations easier to use.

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
2. The recipient securely shares their public key with the sender.
3. The sender uses the recipient's public key to encapsulate a shared secret.
4. ML-KEM produces a shared secret and an encapsulation ciphertext.
5. HKDF-SHA256 derives a 256-bit AES encryption key from the shared secret.
6. AES-256-GCM encrypts the original file.
7. The application combines the ML-KEM ciphertext, nonce, salt, and authenticated encrypted payload into a `.pq` file.
8. The sender transfers the encrypted file to the recipient.

### Decryption Process

1. The recipient receives the `.pq` encrypted file.
2. The application extracts the ML-KEM ciphertext, salt, and AES-GCM nonce.
3. The recipient's matching private key decapsulates the ML-KEM ciphertext to recover the shared secret.
4. HKDF-SHA256 derives the same AES encryption key.
5. AES-256-GCM verifies the authentication tag and decrypts the file.
6. The original file is recovered if authentication succeeds.

**Important:** The sender uses the recipient's public key for encryption. The recipient uses their matching private key for decryption. The sender's own key pair is not required for this basic one-recipient encryption process.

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

Each `.pq` file is currently designed for one recipient.

## Project Features

| Feature | Description | Status |
|---|---|---|
| Key Generation | Generate ML-KEM-768 public/private keys | Implemented in CLI |
| Key Storage | Save and load ML-KEM keys | Implemented |
| File Encryption | Encrypt files using AES-256-GCM | Implemented in CLI |
| File Decryption | Recover encrypted files using the matching private key | Implemented in CLI |
| Hybrid Key Establishment | Combine ML-KEM with HKDF and AES | Implemented |
| `.pq` File Format | Store encryption metadata and payload | Implemented |
| Error Handling | Handle invalid keys and corrupted files | In development |
| Security Testing | Test tampering and incorrect-key scenarios | In development |
| GUI Key Generation | Generate the user's key pair through the GUI | In development |
| Contact Management | Import and organize recipient public keys | Planned |
| Public-Key Fingerprints | Calculate and display SHA-256 public-key fingerprints | Planned |
| Fingerprint Verification | Manually verify recipient public keys | Planned |
| Recipient-Based Encryption | Select a recipient when encrypting a file | In development |
| Graphical Interface | Manage keys and perform file operations | In development |

## Graphical User Interface

**PQ-Vault** uses Python's Tkinter library to provide a desktop graphical interface.

The GUI is designed to make encryption and decryption accessible without requiring users to enter file paths manually in the terminal.

### Planned GUI Features

- **My Keys:** Generate and manage the user's own ML-KEM-768 key pair.
- **Manage Contacts:** Import other people's public keys and assign contact names.
- **Public-Key Verification:** Display SHA-256 fingerprints to help users verify public keys through a separate trusted communication channel.
- **Encrypt File:** Select a file and choose a verified recipient's public key.
- **Decrypt File:** Select an encrypted `.pq` file and decrypt it using the user's own private key.
- **Status Messages:** Display success or error messages after operations.
- **File Browser:** Use the operating system's file selection dialogs.

### Public-Key Verification

Before encrypting a file for someone, users should verify that the imported public key actually belongs to the intended recipient.

PQ-Vault plans to calculate a SHA-256 fingerprint from the public key's canonical DER-encoded representation.

The sender can compare this fingerprint with the fingerprint independently provided by the recipient through a trusted communication channel.

A fingerprint comparison helps detect public-key substitution, but it does not independently prove identity. Users must verify the fingerprint through a trusted channel before trusting the key.

### Running the GUI

After installing the project dependencies, run:

```bash
python gui.py
```

The PQ-Vault desktop window will open.

### Using the GUI

The intended workflow is:

1. Open **My Keys** and generate your own ML-KEM-768 key pair.
2. Keep your private key secret and securely share your public key with others.
3. Open **Manage Contacts** to import another person's public key.
4. Verify the imported public key's fingerprint through a trusted communication channel.
5. Select **Encrypt File** and choose the intended recipient.
6. Select the file and choose where to save the encrypted `.pq` file.
7. Send the encrypted file to the recipient.
8. The recipient selects **Decrypt File** and uses their matching private key to recover the original file.

**Note:** The contact management and fingerprint verification workflow is planned and should not be considered available until implemented and tested.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.12+ | Main programming language |
| cryptography | AES-256-GCM, HKDF-SHA256, and ML-KEM-768 |
| Tkinter | Desktop graphical interface |
| Git | Version control |
| GitHub | Source code hosting and project documentation |

## Project Structure

The planned repository structure is:

```text
PQ-Vault/
│
├── main.py                 # Command-line interface
├── gui.py                  # Graphical user interface
│
├── crypto_utils.py         # AES-256-GCM operations
├── mlkem_utils.py          # ML-KEM key generation and storage
├── kdf_utils.py            # HKDF-SHA256 key derivation
├── vault.py                # File encryption and decryption
│
├── keys/
│   ├── my_keys/            # User's own key pair
│   └── contacts/           # Imported recipient public keys
│
├── encrypted/              # Encrypted .pq files
├── decrypted/              # Recovered files
│
├── tests/                  # Testing and validation
│
├── requirements.txt        # Project dependencies
├── README.md               # Project documentation
├── .gitignore              # Excluded files
│
└── docs/                   # Project documentation and report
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

PQ-Vault provides two ways to interact with the application.

### Option 1: Command-Line Interface

Run:

```bash
python main.py
```

The CLI provides the following operations:

```text
=============================================
             WELCOME TO PQ-VAULT
       Hybrid Post-Quantum File Vault
=============================================

1. Generate Cryptographic Keys
2. Encrypt a File
3. Decrypt a File
4. Exit

Enter your choice:
```

Choose an operation and follow the prompts.

### Option 2: Graphical User Interface

Run:

```bash
python app.py
```

The GUI is intended to provide access to key generation, contact management, encryption, and decryption through a desktop interface.

For recipient-based encryption, the sender selects the recipient's verified public key. For decryption, the recipient uses their own matching private key.

**Note:** Contact management and fingerprint verification are still planned features and must be implemented before this complete workflow is available.

## Limitations

PQ-Vault is an educational cryptography project and prototype, not a production-ready file security product.

Important considerations include:

- The project uses established cryptographic algorithms through the Python cryptography library.
- AES-GCM requires a unique nonce for each encryption under the same key.
- AES-GCM authentication helps detect modified encrypted data.
- Private keys are currently stored locally as unencrypted PEM files.
- The application does not yet provide password-protected private-key storage.
- Users must protect their private keys and avoid uploading them to public repositories.
- The application does not yet provide a complete public-key identity verification system.
- Public-key fingerprints require independent verification through a trusted communication channel.
- ML-KEM alone does not authenticate the identity or ownership of a recipient's public key.
- Python does not guarantee secure erasure of secret data in memory.
- Multi-recipient encryption is not currently supported; each `.pq` file is designed for one recipient.
- Large files are currently read into memory rather than processed using streaming encryption.

## Future Improvements

Possible extensions beyond the initial project scope include:

- Password-protected private-key storage.
- Digital signatures for stronger public-key identity verification.
- Certificate authority or public-key infrastructure (PKI) integration.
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