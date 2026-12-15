from pathlib import Path
from cryptography.exceptions import InvalidTag, UnsupportedAlgorithm

from mlkem_utils import (
    generate_mlkem_keys,
    save_mlkem_keys,
    load_public_key,
    load_private_key
)

from vault import encrypt_file, decrypt_file
from ui.config import KEY_DIRECTORY

PUBLIC_KEY_PATH = KEY_DIRECTORY / "public_key.pem"
PRIVATE_KEY_PATH = KEY_DIRECTORY / "private_key.pem"

def display_banner():
    print("\n" + "=" * 45)
    print("          WELCOME TO PQ-VAULT")
    print("     Hybrid Post-Quantum File Vault")
    print("=" * 45)

def display_menu():
    print("\nPlease select an operation:")
    print("---------------------------------------------")
    print("1. Generate Cryptographic Keys")
    print("2. Encrypt a File")
    print("3. Decrypt a File")
    print("4. Exit")
    print("---------------------------------------------")

def confirm_overwrite(path):
    """Ask before replacing an existing file."""

    if not path.exists():
        return True

    answer = input(
        f"{path} already exists. Overwrite? (y/n): "
    ).strip().lower()

    return answer == "y"

def generate_keys():
    print("\n[INFO] Generating ML-KEM-768 keys...")

    if not confirm_overwrite(PUBLIC_KEY_PATH):
        print("[INFO] Key generation cancelled.")
        return

    if not confirm_overwrite(PRIVATE_KEY_PATH):
        print("[INFO] Key generation cancelled.")
        return

    private_key, public_key = generate_mlkem_keys()

    save_mlkem_keys(
        private_key,
        public_key,
        KEY_DIRECTORY
    )

    print("[SUCCESS] Public key saved:", PUBLIC_KEY_PATH)
    print("[SUCCESS] Private key saved:", PRIVATE_KEY_PATH)
    print("[WARNING] Keep your private key secret!")
    print("[SUCCESS] Key generation completed.")

def encrypt_file_cli():
    print("\n[INFO] File encryption")

    if not PUBLIC_KEY_PATH.exists():
        print("[ERROR] Public key not found.")
        print("[INFO] Please generate keys first.")
        return

    input_name = input("Enter the file to encrypt: ").strip()
    output_name = input("Enter the encrypted output path: ").strip()

    if not input_name or not output_name:
        print("[ERROR] File paths cannot be empty.")
        return

    input_path = Path(input_name)
    output_path = Path(output_name)

    if not input_path.is_file():
        print("[ERROR] Input file does not exist.")
        return

    if input_path.resolve() == output_path.resolve():
        print("[ERROR] Input and output paths must be different.")
        return

    if not confirm_overwrite(output_path):
        print("[INFO] Encryption cancelled.")
        return

    public_key = load_public_key(PUBLIC_KEY_PATH)

    encrypt_file(
        input_path,
        output_path,
        public_key
    )

    print("[SUCCESS] File encrypted successfully.")
    print("[INFO] Encrypted file:", output_path)

def decrypt_file_cli():
    print("\n[INFO] File decryption")

    if not PRIVATE_KEY_PATH.exists():
        print("[ERROR] Private key not found.")
        print("[INFO] Please generate or restore your keys first.")
        return

    input_name = input("Enter the .pq file to decrypt: ").strip()
    output_name = input("Enter the decrypted output path: ").strip()

    if not input_name or not output_name:
        print("[ERROR] File paths cannot be empty.")
        return

    input_path = Path(input_name)
    output_path = Path(output_name)

    if not input_path.is_file():
        print("[ERROR] Encrypted file does not exist.")
        return

    if input_path.resolve() == output_path.resolve():
        print("[ERROR] Input and output paths must be different.")
        return

    if not confirm_overwrite(output_path):
        print("[INFO] Decryption cancelled.")
        return

    private_key = load_private_key(PRIVATE_KEY_PATH)

    decrypt_file(
        input_path,
        output_path,
        private_key
    )

    print("[SUCCESS] File decrypted successfully.")
    print("[INFO] Decrypted file:", output_path)

def main():
    display_banner()

    while True:
        display_menu()

        choice = input("Enter your choice (1-4): ").strip()

        try:
            if choice == "1":
                generate_keys()

            elif choice == "2":
                encrypt_file_cli()

            elif choice == "3":
                decrypt_file_cli()

            elif choice == "4":
                print("\nThank you for using PQ-Vault!")
                print("Exiting application...")
                break

            else:
                print("\n[ERROR] Invalid choice.")
                print("Please enter a number between 1 and 4.")

        except InvalidTag:
            print("\n[ERROR] Authentication failed.")
            print("[INFO] The file may be modified, or the wrong key was used.")

        except UnsupportedAlgorithm as error:
            print("\n[ERROR] Required cryptographic algorithm is unsupported.")
            print("Details:", error)

        except (ValueError, OSError) as error:
            print("\n[ERROR]", error)

if __name__ == "__main__":
    main()