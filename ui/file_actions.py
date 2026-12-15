from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox

from cryptography.exceptions import InvalidTag, UnsupportedAlgorithm

from contact_manager import get_contact_public_key, get_verified_contacts
from mlkem_utils import load_private_key
from ui.config import FONT_FAMILY, PRIVATE_KEY_PATH
from vault import decrypt_file, encrypt_file, get_original_filename

def encrypt_selected_file(root):
    """Encrypt multiple files for one verified contact."""

    try:
        verified_contacts = get_verified_contacts()
    except (ValueError, OSError) as error:
        messagebox.showerror("Contact Error", str(error))
        return

    if not verified_contacts:
        messagebox.showwarning(
            "No Verified Contacts",
            "You don't have any verified contacts yet.\n\n"
            "Please import and verify a contact before encrypting "
            "files for them.",
        )
        return

    receiver_window = tk.Toplevel(root)
    receiver_window.title("Select Receiver")
    receiver_window.geometry("400x400")
    receiver_window.resizable(False, False)

    tk.Label(
        receiver_window,
        text="SELECT RECEIVER",
        font=(FONT_FAMILY, 16, "bold"),
    ).pack(pady=(20, 5))

    tk.Label(
        receiver_window,
        text="Choose who will receive your encrypted files.",
        font=(FONT_FAMILY, 10),
    ).pack(pady=5)

    receiver_list = tk.Listbox(
        receiver_window,
        width=40,
        height=10,
        font=(FONT_FAMILY, 11),
    )
    receiver_list.pack(padx=20, pady=15)

    for contact in verified_contacts:
        receiver_list.insert(tk.END, contact["name"])

    def select_receiver():
        selection = receiver_list.curselection()

        if not selection:
            messagebox.showwarning(
                "No Receiver Selected",
                "Please select a receiver.",
                parent=receiver_window,
            )
            return

        selected_contact = verified_contacts[selection[0]]
        receiver_window.destroy()

        input_paths = filedialog.askopenfilenames(
            title="Select files to encrypt",
            filetypes=[("All files", "*.*")],
        )

        if not input_paths:
            return

        output_directory = filedialog.askdirectory(
            title="Choose where to save encrypted files"
        )

        if not output_directory:
            return

        try:
            receiver_public_key = get_contact_public_key(
                selected_contact["id"]
            )
        except (ValueError, OSError, UnsupportedAlgorithm) as error:
            messagebox.showerror("Encryption Failed", str(error))
            return

        successful_files = []
        failed_files = []

        for input_path in input_paths:
            input_file = Path(input_path)
            output_path = Path(output_directory) / (
                input_file.stem + ".pq"
            )

            if output_path.exists():
                failed_files.append(
                    f"{input_file.name}: Output file already exists."
                )
                continue

            try:
                encrypt_file(
                    input_path,
                    str(output_path),
                    receiver_public_key,
                )
                successful_files.append(input_file.name)

            except (ValueError, OSError, UnsupportedAlgorithm) as error:
                failed_files.append(
                    f"{input_file.name}: {error}"
                )

        show_batch_results(
            "Encryption Results",
            successful_files,
            failed_files,
            output_directory,
        )

    tk.Button(
        receiver_window,
        text="Select Receiver",
        width=20,
        command=select_receiver,
    ).pack(pady=5)

    tk.Button(
        receiver_window,
        text="Cancel",
        width=20,
        command=receiver_window.destroy,
    ).pack(pady=5)

def decrypt_selected_file():
    """Decrypt multiple PQ-Vault files."""

    input_paths = filedialog.askopenfilenames(
        title="Select PQ-Vault files to decrypt",
        filetypes=[("PQ-Vault encrypted files", "*.pq")],
    )

    if not input_paths:
        return

    if not PRIVATE_KEY_PATH.exists():
        messagebox.showerror(
            "Private Key Not Found",
            "Your private key was not found. Generate keys first.",
        )
        return

    output_directory = filedialog.askdirectory(
        title="Choose where to save decrypted files"
    )

    if not output_directory:
        return

    try:
        private_key = load_private_key(PRIVATE_KEY_PATH)
    except (ValueError, OSError, UnsupportedAlgorithm) as error:
        messagebox.showerror("Private Key Error", str(error))
        return

    successful_files = []
    failed_files = []

    for input_path in input_paths:
        input_file = Path(input_path)

        try:
            original_name = get_original_filename(input_path)

            #use only the filename, never a path from file metadata
            safe_name = Path(original_name).name

            if safe_name != original_name or safe_name in ("", ".", ".."):
                raise ValueError("Invalid original filename.")

            output_path = Path(output_directory) / safe_name

            if output_path.exists():
                failed_files.append(
                    f"{input_file.name}: Output file already exists."
                )
                continue

            decrypt_file(
                input_path,
                str(output_path),
                private_key,
            )

            successful_files.append(input_file.name)

        except InvalidTag:
            failed_files.append(
                f"{input_file.name}: Authentication failed. "
                "Wrong private key or modified file."
            )

        except (ValueError, OSError, UnsupportedAlgorithm) as error:
            failed_files.append(
                f"{input_file.name}: {error}"
            )

    show_batch_results(
        "Decryption Results",
        successful_files,
        failed_files,
        output_directory,
    )

def show_batch_results(title, successful_files, failed_files, output_directory):
    """Display a summary after batch processing."""

    result_message = (
        f"Successful: {len(successful_files)}\n"
        f"Failed: {len(failed_files)}\n\n"
        f"Output folder:\n{output_directory}"
    )

    if failed_files:
        result_message += "\n\nFailed files:\n" + "\n".join(failed_files)

    if successful_files:
        messagebox.showinfo(title, result_message)
    else:
        messagebox.showwarning(title, result_message)