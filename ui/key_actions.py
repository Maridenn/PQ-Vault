from tkinter import messagebox
from cryptography.exceptions import UnsupportedAlgorithm

from key_manager import generate_my_keys, regenerate_my_keys
from ui.config import KEY_DIRECTORY

def generate_keys():
    try:
        #try generating a new key pair normally
        public_path, private_path = generate_my_keys(KEY_DIRECTORY)

        messagebox.showinfo(
            "Keys Generated",
            "Your ML-KEM-768 key pair was generated successfully!\n\n"
            f"Public key:\n{public_path}\n\n"
            f"Private key:\n{private_path}\n\n"
            "Keep your private key secure.",
        )

    except FileExistsError:
        #keys already exist then ask whether the user wants to replace them.
        confirmation = messagebox.askyesno(
            "Keys Already Exist",
            "You already have a key pair.\n\n"
            "Generating a new pair will archive your existing keys "
            "before creating the new ones.\n\n"
            "Previously encrypted files may still require your "
            "old private key to decrypt.\n\n"
            "Make sure you keep your archived keys safe.\n\n"
            "Do you want to continue?",
        )

        if not confirmation:
            return

        try:
            archive_path, public_path, private_path = regenerate_my_keys(
                KEY_DIRECTORY
            )

            archive_message = (
                f"Your old keys were archived at:\n{archive_path}"
                if archive_path
                else "No previous keys needed archiving."
            )

            messagebox.showinfo(
                "New Keys Generated",
                "Your new ML-KEM-768 key pair was generated successfully!\n\n"
                f"{archive_message}\n\n"
                f"New public key:\n{public_path}\n\n"
                f"New private key:\n{private_path}\n\n"
                "Keep your private key secure.",
            )

        except (ValueError, OSError, UnsupportedAlgorithm) as error:
            messagebox.showerror(
                "Key Generation Failed",
                str(error),
            )

    except (ValueError, OSError, UnsupportedAlgorithm) as error:
        messagebox.showerror(
            "Key Generation Failed",
            str(error),
        )