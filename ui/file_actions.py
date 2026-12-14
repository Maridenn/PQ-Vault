from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox

from cryptography.exceptions import InvalidTag, UnsupportedAlgorithm

from contact_manager import get_contact_public_key, get_verified_contacts
from mlkem_utils import load_private_key
from ui.config import FONT_FAMILY, PRIVATE_KEY_PATH
from vault import decrypt_file, encrypt_file, get_original_filename

def encrypt_selected_file(root):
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
            "a file for them.",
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
        text="Choose who will receive your encrypted file.",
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

        input_path = filedialog.askopenfilename(title="Select a file to encrypt")
        if not input_path:
            return

        output_path = filedialog.asksaveasfilename(
            title="Save encrypted file",
            defaultextension=".pq",
            initialfile=Path(input_path).stem + ".pq",
            filetypes=[("PQ-Vault encrypted files", "*.pq")],
        )
        if not output_path:
            return

        try:
            receiver_public_key = get_contact_public_key(
                selected_contact["id"]
            )
            encrypt_file(input_path, output_path, receiver_public_key)

            messagebox.showinfo(
                "Encryption Successful",
                f"Your file was encrypted successfully!\n\n"
                f"Receiver: {selected_contact['name']}\n\n"
                f"Saved to:\n{output_path}",
            )

        except (ValueError, OSError, UnsupportedAlgorithm) as error:
            messagebox.showerror("Encryption Failed", str(error))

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
    input_path = filedialog.askopenfilename(
        title="Select a PQ-Vault file",
        filetypes=[("PQ-Vault encrypted files", "*.pq")],
    )
    if not input_path:
        return

    try:
        default_name = get_original_filename(input_path)
    except (ValueError, OSError) as error:
        messagebox.showerror("Invalid File", str(error))
        return
    
    output_path = filedialog.asksaveasfilename(
        title="Save decrypted file",
        initialfile=default_name,
        filetypes=[("All files", "*.*")],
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
            f"Saved to:\n{output_path}",
        )

    except InvalidTag:
        messagebox.showerror(
            "Decryption failed",
            "Authentication failed. The file may have been modified "
            "or the wrong private key was used.",
        )

    except (ValueError, OSError, UnsupportedAlgorithm) as error:
        messagebox.showerror("Decryption failed", str(error))