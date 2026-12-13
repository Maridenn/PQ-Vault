import tkinter as tk
from tkinter import filedialog, messagebox
from pathlib import Path

from cryptography.exceptions import InvalidTag, UnsupportedAlgorithm

from mlkem_utils import load_public_key, load_private_key
from vault import encrypt_file, decrypt_file

from key_manager import (
    generate_my_keys,
    regenerate_my_keys
)

#key storage location
KEY_DIRECTORY = Path("keys/my_keys")
PUBLIC_KEY_PATH = KEY_DIRECTORY / "public_key.pem"
PRIVATE_KEY_PATH = KEY_DIRECTORY / "private_key.pem"

#key management
def generate_keys():
    try:
        public_path, private_path = generate_my_keys(
            KEY_DIRECTORY
        )

        messagebox.showinfo(
            "Keys generated",
            "Your ML-KEM-768 key pair was generated successfully!\n\n"
            f"Public key:\n{public_path}\n\n"
            f"Private key:\n{private_path}\n\n"
            "Keep your private key secure."
        )

    except FileExistsError as error:
        messagebox.showwarning(
            "Keys already exist",
            str(error) + "\n\n"
            "Use Regenerate Keys if you intentionally want a new pair."
        )

    except (ValueError, OSError, UnsupportedAlgorithm) as error:
        messagebox.showerror("Key generation failed", str(error))

def regenerate_keys():
    confirmation = messagebox.askyesno(
        "Confirm key regeneration",
        "Are you sure you want to regenerate your keys?\n\n"
        "Your existing key files will be archived first.\n"
        "Files encrypted for your old public key will still require "
        "the matching old private key.\n\n"
        "Continue?"
    )

    if not confirmation:
        return

    try:
        archive_path, public_path, private_path = (
            regenerate_my_keys(KEY_DIRECTORY)
        )

        archive_message = (
            f"Old keys archived at:\n{archive_path}"
            if archive_path
            else "No previous keys needed archiving."
        )

        messagebox.showinfo(
            "Keys regenerated",
            "A new key pair was generated successfully!\n\n"
            f"{archive_message}\n\n"
            f"New public key:\n{public_path}\n\n"
            f"New private key:\n{private_path}"
        )

    except (ValueError, OSError, UnsupportedAlgorithm) as error:
        messagebox.showerror(
            "Key regeneration failed",
            str(error)
        )

#file encryption
def encrypt_selected_file():
    input_path = filedialog.askopenfilename(
        title="Select a file to encrypt"
    )

    if not input_path:
        return

    output_path = filedialog.asksaveasfilename(
        title="Save encrypted file",
        defaultextension=".pq",
        initialfile=Path(input_path).name + ".pq",
        filetypes=[("PQ-Vault encrypted files", "*.pq")]
    )

    if not output_path:
        return

    try:
        if not PUBLIC_KEY_PATH.exists():
            raise FileNotFoundError(
                "Your public key was not found. Generate keys first."
            )

        public_key = load_public_key(PUBLIC_KEY_PATH)

        encrypt_file(input_path, output_path, public_key)

        messagebox.showinfo(
            "Encryption successful",
            f"Your file was encrypted successfully!\n\n"
            f"Saved to:\n{output_path}"
        )

    except (ValueError, OSError, UnsupportedAlgorithm) as error:
        messagebox.showerror("Encryption failed", str(error))

#file decryption
def decrypt_selected_file():
    input_path = filedialog.askopenfilename(
        title="Select a PQ-Vault file",
        filetypes=[("PQ-Vault encrypted files", "*.pq")]
    )

    if not input_path:
        return

    default_name = Path(input_path).stem + "_decrypted.txt"

    output_path = filedialog.asksaveasfilename(
        title="Save decrypted file",
        initialfile=default_name,
        filetypes=[("All files", "*.*")]
    )

    if not output_path:
        return

    try:
        if not PRIVATE_KEY_PATH.exists():
            raise FileNotFoundError(
                "Your private key was not found. Generate keys first."
            )

        private_key = load_private_key(PRIVATE_KEY_PATH)

        decrypt_file(input_path, output_path, private_key)

        messagebox.showinfo(
            "Decryption successful",
            f"Your file was decrypted successfully!\n\n"
            f"Saved to:\n{output_path}"
        )

    except InvalidTag:
        messagebox.showerror(
            "Decryption failed",
            "Authentication failed. The file may have been modified "
            "or the wrong private key was used."
        )

    except (ValueError, OSError, UnsupportedAlgorithm) as error:
        messagebox.showerror("Decryption failed", str(error))

#main window
root = tk.Tk()
root.title("PQ-Vault | Post-Quantum File Vault")
root.geometry("520x510")
root.resizable(False, False)

#app heading
heading = tk.Label(
    root,
    text="PQ-VAULT",
    font=("Arial", 24, "bold")
)
heading.pack(pady=(20, 5))

subtitle = tk.Label(
    root,
    text="Hybrid Post-Quantum File Encryption",
    font=("Arial", 11)
)
subtitle.pack(pady=5)

instructions = tk.Label(
    root,
    text="Manage your keys or select a file operation.",
    font=("Arial", 10)
)
instructions.pack(pady=10)

#key management section
key_heading = tk.Label(
    root,
    text="KEY MANAGEMENT",
    font=("Arial", 10, "bold")
)
key_heading.pack(pady=(5, 2))

generate_button = tk.Button(
    root,
    text="Generate Keys",
    font=("Arial", 11),
    width=25,
    command=generate_keys
)
generate_button.pack(pady=4)

regenerate_button = tk.Button(
    root,
    text="Regenerate Keys",
    font=("Arial", 11),
    width=25,
    command=regenerate_keys
)
regenerate_button.pack(pady=4)

#file operations section
file_heading = tk.Label(
    root,
    text="FILE OPERATIONS",
    font=("Arial", 10, "bold")
)
file_heading.pack(pady=(12, 2))

encrypt_button = tk.Button(
    root,
    text="Encrypt File",
    font=("Arial", 12, "bold"),
    width=25,
    command=encrypt_selected_file
)
encrypt_button.pack(pady=5)

decrypt_button = tk.Button(
    root,
    text="Decrypt File",
    font=("Arial", 12, "bold"),
    width=25,
    command=decrypt_selected_file
)
decrypt_button.pack(pady=5)

#exit button
exit_button = tk.Button(
    root,
    text="Exit",
    width=15,
    command=root.destroy
)
exit_button.pack(pady=12)

#start the application
root.mainloop()