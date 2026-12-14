from tkinter import messagebox
from cryptography.exceptions import UnsupportedAlgorithm

from key_manager import generate_my_keys, regenerate_my_keys
from ui.config import KEY_DIRECTORY

def generate_keys():
    try:
        public_path, private_path = generate_my_keys(KEY_DIRECTORY)

        messagebox.showinfo(
            "Keys generated",
            "Your ML-KEM-768 key pair was generated successfully!\n\n"
            f"Public key:\n{public_path}\n\n"
            f"Private key:\n{private_path}\n\n"
            "Keep your private key secure.",
        )

    except FileExistsError as error:
        messagebox.showwarning(
            "Keys already exist",
            str(error) + "\n\n"
            "Use Regenerate Keys if you intentionally want a new pair.",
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
        "Continue?",
    )

    if not confirmation:
        return

    try:
        archive_path, public_path, private_path = regenerate_my_keys(
            KEY_DIRECTORY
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
            f"New private key:\n{private_path}",
        )

    except (ValueError, OSError, UnsupportedAlgorithm) as error:
        messagebox.showerror("Key regeneration failed", str(error))