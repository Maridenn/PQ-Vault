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

## Table of Contents

- [Quick Start / Installation](#quick-start--installation)
   - [Option 1: Download a Prebuilt Executable](#option-1-download-a-prebuilt-executable)
      - [Linux Installation](#linux-installation)
      - [Windows Installation](#windows-installation)
   - [Option 2: Run from Source](#option-2-run-from-source)
      - [Linux / macOS Installation](#linux--macos-installation)
      - [Windows Installation](#windows-installation-1)
- [Project Overview](#project-overview)
- [Project Features](#project-features)
- [Graphical User Interface](#graphical-user-interface)
- [Basic Usage](#basic-usage)
- [Cryptographic Architecture](#cryptographic-architecture)
  - [Encryption Process](#encryption-process)
  - [Decryption Process](#decryption-process)
- [Encrypted File Format](#encrypted-file-format)
- [Key Generation and Protection](#key-generation-and-protection)
  - [Key and Data Storage](#key-and-data-storage)
- [Technology Stack](#technology-stack)
- [Project Structure](#project-structure)
- [Limitations](#limitations)
- [Future Improvements](#future-improvements)
- [References](#references)

## Quick Start / Installation

PQ-Vault provides two ways to run the application:

- **Prebuilt executable:** Download a ready-to-run application from the [GitHub Releases](https://github.com/Maridenn/PQ-Vault/releases) page.
- **Run from source:** Clone the repository, install the required dependencies, and launch the application using Python.

### Option 1: Download a Prebuilt Executable

#### Linux Installation

**Recommended: Automatic Installation**

1. Download `PQ-Vault-Linux-x86_64-v0.1.0.zip` from the [latest release](https://github.com/Maridenn/PQ-Vault/releases).
2. Extract the ZIP file.
3. Open a terminal inside the extracted `release-package` directory.
4. Make the installer executable and run it:

```bash
chmod +x install.sh
./install.sh
```

The installer installs PQ-Vault, its application icon, and a desktop launcher. You can then launch PQ-Vault from your application menu.

**Important: Linux Installation Permissions**

The installer places the application, icon, and desktop launcher inside your home directory under `~/.local/`.

Do not run `install.sh` with `sudo`. Using `sudo` may cause the installer to use `/root/.local` instead of your personal installation directory.

If you encounter a permission error, check the ownership of your local installation directories:

```bash
ls -ld ~/.local ~/.local/opt ~/.local/share
```

If these directories are owned by `root` because of a previous installation attempt, you may need to restore ownership of your own `.local` directory:

```bash
sudo chown -R "$USER":"$(id -gn)" "$HOME/.local"
```

Only run this ownership command if you have confirmed that the directory belongs to your user and was accidentally made root-owned.

After correcting the permissions, run the installer normally without `sudo`.

**Alternative: Standalone Executable**

1. Download `PQ-Vault-Linux-x86_64` from the release.
2. Open a terminal in the download directory.
3. Make the executable runnable:

```bash
chmod +x PQ-Vault-Linux-x86_64
```

4. Launch PQ-Vault:

```bash
./PQ-Vault-Linux-x86_64
```

#### Windows Installation

**Recommended: Windows Installer**

1. Download `PQ-Vault-Windows-Setup-x86_64-v0.1.0.exe` from the [latest release](https://github.com/Maridenn/PQ-Vault/releases).
2. Run the downloaded installer.
3. Follow the installation instructions.
4. Launch PQ-Vault from the Windows Start Menu.

The installer installs PQ-Vault for the current Windows user and does not require administrator privileges.

**Alternative: Standalone Executable**

1. Download `PQ-Vault.exe` from the release.
2. Double-click the executable to launch PQ-Vault.

No separate installation is required.

**Important: Windows Antivirus Notice**

Some antivirus engines may flag the Windows executable or installer as suspicious or potentially malicious. These detections have not yet been independently confirmed as false positives.

Most tested antivirus engines did not report detections, but a small number did.

Please review any security warnings carefully before running the application. Do not disable antivirus protection simply to install or run PQ-Vault.

### Option 2: Run from Source

#### Prerequisites

- Python 3.12 or newer
- Git
- pip
- Tkinter and its system dependencies

#### Linux / macOS Installation

**1. Clone the repository**

```bash
git clone https://github.com/Maridenn/PQ-Vault.git
cd PQ-Vault
```

**2. Create a virtual environment**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

**3. Install dependencies**

```bash
pip install -r requirements.txt
```

**4. Launch PQ-Vault**

```bash
python gui.py
```

#### Windows Installation

**1. Clone the repository**

```powershell
git clone https://github.com/Maridenn/PQ-Vault.git
cd PQ-Vault
```

**2. Create a virtual environment**

```powershell
python -m venv .venv
```

**3. Install dependencies**

Run pip directly through the virtual environment's Python executable:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

**4. Run PQ-Vault**

```powershell
.\.venv\Scripts\python.exe gui.py
```

**Alternative: Activate the virtual environment**

If you prefer to activate the environment before running commands, use:

For PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

For Command Prompt (CMD):

```bat
.venv\Scripts\activate.bat
```

If PowerShell blocks script execution, run the following command and activate the environment again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Then install dependencies and run the application:

```powershell
python -m pip install -r requirements.txt
python gui.py
```

## Project Overview

The advancement of quantum computing introduces new challenges to modern cryptography. Public-key algorithms such as RSA and Elliptic Curve Cryptography (ECC) are vulnerable to sufficiently capable quantum computers.

One emerging concern is known as **Harvest Now, Decrypt Later (HNDL)**, where attackers collect encrypted information today with the intention of decrypting it when quantum technology becomes powerful enough.

**PQ-Vault** is a Python-based file encryption application designed to explore this threat through hybrid post-quantum file encryption.

It combines:

- **ML-KEM-768 (FIPS 203):** A NIST-standardized post-quantum key encapsulation mechanism.
- **AES-256-GCM:** An authenticated symmetric encryption algorithm for protecting file contents.
- **HKDF-SHA256:** A key derivation function used to derive an AES encryption key from the ML-KEM shared secret.

The objective is to create a simple file vault that allows users to generate cryptographic keys, encrypt files for intended recipients, and recover encrypted files through a graphical interface.

## Project Features

| Feature | Description | Status |
|---|---|---|
| Key Generation | Generate ML-KEM-768 public/private keys | Implemented |
| Key Storage | Save and load ML-KEM keys | Implemented |
| File Encryption | Encrypt files using AES-256-GCM | Implemented |
| File Decryption | Recover encrypted files using the private key | Implemented |
| Hybrid Key Establishment | Combine ML-KEM with HKDF and AES | Implemented |
| `.pq` File Format | Store encryption metadata and payload | Implemented |
| Error Handling | Handle invalid keys and corrupted files | Implemented |
| Security Testing | Test tampering and incorrect-key scenarios | Implemented |
| Graphical Interface | Desktop interface using modular Tkinter architecture | Implemented |
| File Selection | Browse for input and output files | Implemented |
| Key Management | Generate, archive, and regenerate the user's own keys | Implemented |
| Contact Management | Import, view, verify, and delete recipient contacts | Implemented |
| Public-Key Fingerprints | Calculate and compare SHA-256 public-key fingerprints | Implemented |
| Recipient Selection | Select a verified contact for file encryption | Implemented |
| Batch Encryption | Encrypt multiple files in one operation | Implemented |
| Batch Decryption | Decrypt multiple .pq files in one operation | Implemented |
| Drag and Drop | Drop files anywhere on the main application window | Implemented |
| Automatic Operation Detection | Automatically determine encryption or decryption from file extensions | Implemented |
| Progress Indicator | Display progress during batch operations | Implemented |

## Graphical User Interface

**PQ-Vault** uses Python's Tkinter library to provide a desktop graphical interface.

### Available GUI Features

- **My Identity:** View the user's public key location and SHA-256 fingerprint.
- **Key Management:** Generate and regenerate ML-KEM-768 key pairs while preserving previous keys through archiving.
- **Manage Contacts:** Import, view, verify, and delete other people's public keys.
- **Public-Key Fingerprints:** Calculate SHA-256 fingerprints to help users verify public keys through a trusted, separate communication channel.
- **Encrypt File:** Select a file and choose a verified recipient.
- **Decrypt File:** Select an encrypted `.pq` file and recover it using the matching private key.
- **Status Messages:** Display success or error messages after operations.
- **File Browser:** Use operating system file selection dialogs.
- **Batch File Processing:** Encrypt or decrypt multiple files in a single operation.
- **Drag and Drop:** Drop files directly onto the main application window without using the file browser.
- **Automatic Operation Detection:** Automatically selects encryption for ordinary files and decryption for `.pq` files. Mixed file types are rejected with a warning.
- **Progress Tracking:** Displays processing progress and a summary of successful and failed files.

## Basic Usage

1. Open PQ-Vault using the graphical interface.
2. Generate your own cryptographic key pair if one does not already exist.
3. Import a recipient's public key when you want to send them an encrypted file.
4. Verify the recipient's public-key fingerprint through a trusted, separate communication channel.
5. Select Encrypt File and choose the intended recipient.
6. Choose the destination for the encrypted `.pq` file.
7. Share the encrypted file with the recipient.
8. The recipient selects Decrypt File and uses their matching private key to recover the original file.

**Note:** Public keys can be shared, but private keys must remain secret. A public-key fingerprint comparison helps verify that an imported public key belongs to the intended recipient only when the comparison takes place through a trusted, independent channel.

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
| Filename Length (2 bytes)            |
+--------------------------------------+
| Original Filename (UTF-8)            |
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

## Key Generation and Protection

PQ-Vault is designed to prevent accidental replacement of existing cryptographic keys.

The key generation workflow follows these rules:

1. When no key pair exists, the user can generate a new ML-KEM-768 key pair.
2. When a key pair already exists, selecting Generate Keys prompts the user to confirm whether they want to archive the existing keys and generate a new pair.
3. Existing keys are archived before replacement.
4. Users should preserve their archived private keys because they may be needed to recover older encrypted files.

**Important:** Losing a private key may result in permanent loss of access to files encrypted using its matching public key. Users should keep secure backups of their private keys.

### Key and Data Storage

PQ-Vault stores user data separately from the application executable. This ensures that personal keys and contact information remain available even when the application is updated or reinstalled.

**Linux and macOS**

The application data directory is:

```text
~/.pq-vault/
```

**Windows**

The application data directory is:

```text
%USERPROFILE%\.pq-vault\
```

**Directory Structure**

```text
.pq-vault/
├── keys/
│   ├── my_keys/
│   │   ├── public_key.pem
│   │   └── private_key.pem
│   │
│   └── contacts/
│       ├── public_keys/
│       └── contacts.json
```

- `public_key.pem`: Your ML-KEM-768 public key.
- `private_key.pem`: Your ML-KEM-768 private key.
- `public_keys/`: Public keys imported from your contacts.
- `contacts.json`: Contact information and verification records.

**Important Security Notes**

- Private keys are stored locally as unencrypted PEM files. Protect your computer and restrict access to these files.
- Never share your private key.
- Back up your private key securely. Losing it may result in permanent loss of access to files encrypted for you.
- Uninstalling PQ-Vault using the provided Linux installer does not delete your personal keys or contacts.
- Removing the application executable does not automatically remove the `.pq-vault` data directory.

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

The current repository structure is:

```text
PQ-Vault/
│
├── gui.py                    # Main application launcher
│
├── ui/                       # Modular Tkinter interface
│   ├── __init__.py
│   ├── config.py              # UI configuration and theme constants
│   ├── app.py                 # Main application window
│   ├── key_actions.py         # Key generation and regeneration
│   ├── contacts_window.py     # Contact management window
│   ├── identity_window.py     # My Identity window
│   └── file_actions.py        # File encryption and decryption
│
├── crypto_utils.py            # AES-256-GCM operations
├── mlkem_utils.py             # ML-KEM operations and key storage
├── kdf_utils.py               # HKDF-SHA256 key derivation
├── vault.py                   # File encryption and decryption
├── key_manager.py             # Key generation and archiving
├── contact_manager.py         # Contact and public-key management
├── main.py                    # Command-line interface
│
├── keys/
│   ├── my_keys/               # User's own public/private keys
│   │   └── archive/           # Archived key pairs
│   └── contacts/
│       ├── contacts.json      # Contact information
│       └── public_keys/       # Imported public keys
│
├── encrypted/                 # Encrypted .pq files
├── decrypted/                 # Recovered files
│
├── tests/                     # Testing and validation
│
├── requirements.txt           # Project dependencies
├── README.md                  # Project documentation
├── .gitignore                 # Excluded files
│
└── docs/                      # Project documentation and report
```
**Note:** The `keys/`, `encrypted/`, and `decrypted/` directories shown in older development layouts are not the default locations for user-specific data. Active keys and contacts are stored separately in the user's `.pq-vault` application data directory.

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