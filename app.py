#make an application for easier use by using python tkinter
import tkinter as tk
from tkinter import filedialog, messagebox
from pathlib import Path

from cryptography.exceptions import InvalidTag, UnsupportedAlgorithm

from mlkem_utils import load_public_key, load_private_key
from vault import encrypt_file, decrypt_file

KEY_DIRECTORY = Path("keys")
PUBLIC_KEY_PATH = KEY_DIRECTORY / "public_key.pem"
PRIVATE_KEY_PATH = KEY_DIRECTORY / "private_key.pem"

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
                "Public key not found. Generate keys first."
            )

        public_key = load_public_key(PUBLIC_KEY_PATH)

        encrypt_file(input_path, output_path, public_key)

        messagebox.showinfo(
            "Encryption successful",
            f"Your file was encrypted successfully!\n\nSaved to:\n{output_path}"
        )

    except (ValueError, OSError, UnsupportedAlgorithm) as error:
        messagebox.showerror("Encryption failed", str(error))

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
                "Private key not found. Generate keys first."
            )

        private_key = load_private_key(PRIVATE_KEY_PATH)

        decrypt_file(input_path, output_path, private_key)

        messagebox.showinfo(
            "Decryption successful",
            f"Your file was decrypted successfully!\n\nSaved to:\n{output_path}"
        )

    except InvalidTag:
        messagebox.showerror(
            "Decryption failed",
            "Authentication failed. The file may have been modified "
            "or the wrong private key was used."
        )

    except (ValueError, OSError, UnsupportedAlgorithm) as error:
        messagebox.showerror("Decryption failed", str(error))

#create main window
root = tk.Tk()
root.title("PQ-Vault | Post-Quantum File Vault")
root.geometry("520x350")
root.resizable(False, False)

#app heading
heading = tk.Label(
    root,
    text="PQ-VAULT",
    font=("Arial", 24, "bold")
)
heading.pack(pady=(30, 5))

subtitle = tk.Label(
    root,
    text="Hybrid Post-Quantum File Encryption",
    font=("Arial", 11)
)
subtitle.pack(pady=5)

#instructions
instructions = tk.Label(
    root,
    text="Select an operation to protect or recover your files.",
    font=("Arial", 10)
)
instructions.pack(pady=15)

#encrypt button
encrypt_button = tk.Button(
    root,
    text="Encrypt File",
    font=("Arial", 12, "bold"),
    width=25,
    command=encrypt_selected_file
)
encrypt_button.pack(pady=10)

#decrypt button
decrypt_button = tk.Button(
    root,
    text="Decrypt File",
    font=("Arial", 12, "bold"),
    width=25,
    command=decrypt_selected_file
)
decrypt_button.pack(pady=10)

#exit button
exit_button = tk.Button(
    root,
    text="Exit",
    width=15,
    command=root.destroy
)
exit_button.pack(pady=15)

#start the application
root.mainloop()