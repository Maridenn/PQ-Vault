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

**PQ-Vault** is a python based command line application designed to explore this threat through hybrid post-quantum file encryption.

It combines:

- **ML-KEM-768 (FIPS 203):** A NIST-standardized post-quantum key encapsulation mechanism.
- **AES-256-GCM:** An authenticated symmetric encryption algorithm for protecting file contents.
- **HKDF-SHA256:** A key derivation function used to derive an AES encryption key from the ML-KEM shared secret.

The objective is to create a simple file vault that allows users to generate cryptographic keys, encrypt files, and recover their original contents securely.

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
2. The sender uses the recipient's public key to encapsulate a shared secret.
3. ML-KEM produces a shared secret and an encapsulation ciphertext.
4. HKDF-SHA256 derives a 256-bit AES encryption key from the shared secret.
5. AES-256-GCM encrypts the original file.
6. The application combines the ML-KEM ciphertext, nonce, and authenticated encrypted payload into a `.pq` file.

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

The authentication tag is included in the encrypted payload produced by the cryptographic library. The AES secret key is not stored in the .pq file.

## Project Features

| Feature | Description | Status |
|---|---|---|
| Key Generation | Generate ML-KEM-768 public/private keys | Implemented in CLI |
| Key Storage | Save and load ML-KEM keys | Implemented |
| File Encryption | Encrypt files using AES-256-GCM | Implemented in CLI |
| File Decryption | Recover encrypted files using the private key | Implemented in CLI |
| Hybrid Key Establishment | Combine ML-KEM with HKDF and AES | Implemented |
| `.pq` File Format | Store encryption metadata and payload | Implemented |
| Error Handling | Handle invalid keys and corrupted files | In development |
| Security Testing | Test tampering and incorrect-key scenarios | In development |
| Graphical Interface | Select files and perform encryption/decryption | In development |
| File Selection | Browse for input and output files | In development |

## Graphical User Interface

**PQ-Vault** uses Python's Tkinter library to provide a desktop graphical interface.

The GUI is designed to make encryption and decryption accessible without requiring users to enter file paths manually in the terminal.

### GUI Features

- **Encrypt File:** Select a file and choose where to save the encrypted .pq output.
- **Decrypt File:** Select an encrypted .pq file and choose where to save the recovered file.
- **Status Messages:** Display success or error messages after operations.
- **File Browser:** Use the operating system's file selection dialogs.

### Running the GUI

After installing the project dependencies and generating the required keys, run:

```bash
python app.py
```

The PQ-Vault desktop window will open.

### Using the GUI

1. Generate the cryptographic keys using the command-line application.
2. Open the graphical interface.
3. Select Encrypt File to choose a file for encryption.
4. Choose the destination for the encrypted .pq file.
5. Select Decrypt File to recover an encrypted file.
6. Choose the destination for the decrypted output.

**Note:** The current GUI uses the public and private keys stored in the local keys/ directory. Key generation and key management are currently handled separately through the CLI.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.12+ | Main programming language |
| cryptography | AES-256-GCM and HKDF-SHA256 |
| ML-KEM implementation | Post-quantum key encapsulation |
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
├── keys/                   # Generated cryptographic keys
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
Choose an operation and follow the prompts

### Option 2: Graphical User Interface

First, generate the required keys using the CLI:
```bash
python main.py
```
Select option 1 to generate the key pair. Then launch the GUI:
```bash
python gui.py
```
Use the Encrypt File and Decrypt File buttons to select files and their output locations

**Planned operations:**

| Command | Purpose |
|---|---|
| `keygen` | Generate the ML-KEM-768 key pair |
| `encrypt` | Encrypt a file into `.pq` format |
| `decrypt` | Decrypt a `.pq` file |

## Limitations

PQ-Vault is an educational cryptography project and prototype, not a production-ready file security product.

Important considerations include:

- The project uses established cryptographic algorithms through the Python cryptography library.
- AES-GCM requires a unique nonce for each encryption under the same key.
- AES-GCM authentication helps detect modified encrypted data.
- Private keys are currently stored locally as unencrypted PEM files.
- The application does not yet provide password-protected private-key storage.
- Users must protect their private keys and avoid uploading them to public repositories.
- The application does not currently authenticate the identity or ownership of a recipient's public key.
- Python does not guarantee secure erasure of secret data from memory.
- The initial implementation focuses on local file encryption and does not provide multi-user key management or network-based key exchange.
- Large files are currently read into memory rather than processed using streaming encryption.

## Future Improvements

Possible extensions beyond the initial project scope include:

- Password-protected private-key storage.
- GUI-based key generation and key management.
- Improved encrypted-file history and storage management.
- Packaging the GUI into standalone executables for easier distribution.
- Multi-user encryption with different recipient public keys.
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